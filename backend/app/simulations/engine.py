import time
import json
import numpy as np
from sqlalchemy.orm import Session
from app.db.models import SimulationLog
from app.simulations.groundwater import solve_groundwater_2d
from app.simulations.erosion import calculate_usle_erosion
from app.simulations.geophysics import run_seismic_ray_tracer
from app.core.observability import SIMULATION_RUNS, SIMULATION_DURATION
import logging

logger = logging.getLogger("EarthScienceAGI")

class SimulationEngine:
    def __init__(self, db_session: Session = None):
        self.db = db_session

    def run_groundwater_simulation(self, job_id: int, params: dict) -> dict:
        start_time = time.time()
        SIMULATION_RUNS.labels(simulation_type="groundwater").inc()
        
        nx = params.get("nx", 50)
        ny = params.get("ny", 50)
        dx = params.get("dx", 10.0)
        dy = params.get("dy", 10.0)
        nt = params.get("nt", 100)
        dt = params.get("dt", 0.1)
        transmissivity = params.get("transmissivity", 0.05)
        storage_coeff = params.get("storage_coeff", 0.001)
        initial_head = params.get("initial_head", 100.0)
        recharge = params.get("recharge", 0.0001)
        pumping_wells = params.get("pumping_wells", [])
        
        # Execute solver
        head_grid, flux_grid = solve_groundwater_2d(
            nx=nx, ny=ny, dx=dx, dy=dy, nt=nt, dt=dt,
            transmissivity=transmissivity, storage_coeff=storage_coeff,
            initial_head=initial_head, recharge=recharge,
            pumping_wells=pumping_wells
        )
        
        duration = time.time() - start_time
        SIMULATION_DURATION.labels(simulation_type="groundwater").observe(duration)
        
        # Structure outputs (e.g. downsample grid or return min/max/mean + well heads)
        output_summary = {
            "mean_head": float(np.mean(head_grid)),
            "min_head": float(np.min(head_grid)),
            "max_head": float(np.max(head_grid)),
            "head_profile_center_row": head_grid[nx // 2].tolist()
        }
        
        # Save log in database if DB is present
        if self.db:
            sim_log = SimulationLog(
                job_id=job_id,
                type="groundwater",
                parameters=params,
                output_data=output_summary,
                run_time_seconds=duration,
                status="success"
            )
            self.db.add(sim_log)
            self.db.commit()
            
        logger.info(f"Groundwater simulation complete. Duration: {duration:.2f}s")
        return output_summary

    def run_erosion_simulation(self, job_id: int, params: dict) -> dict:
        start_time = time.time()
        SIMULATION_RUNS.labels(simulation_type="erosion").inc()
        
        # Parameters
        nx = params.get("nx", 40)
        ny = params.get("ny", 40)
        r_factor = params.get("r_factor", 150.0)
        k_factor = params.get("k_factor", 0.28)
        c_factor = params.get("c_factor", 0.15)
        p_factor = params.get("p_factor", 0.5)
        
        # Generate simple digital elevation model grid: a sloping hill with valley
        x = np.linspace(-100, 100, nx)
        y = np.linspace(-100, 100, ny)
        X, Y = np.meshgrid(x, y)
        dem = 200 - 0.005 * (X**2 + Y**2) - 0.1 * X  # Slope
        
        # Execute solver
        soil_loss, slope_pct, ls = calculate_usle_erosion(
            dem_grid=dem,
            dx=30.0,
            dy=30.0,
            r_factor=r_factor,
            k_factor=k_factor,
            c_factor=c_factor,
            p_factor=p_factor
        )
        
        duration = time.time() - start_time
        SIMULATION_DURATION.labels(simulation_type="erosion").observe(duration)
        
        output_summary = {
            "mean_soil_loss_tons_ha_year": float(np.mean(soil_loss)),
            "max_soil_loss": float(np.max(soil_loss)),
            "eroded_percentage_high_risk": float(np.sum(soil_loss > 10.0) / soil_loss.size * 100.0),
            "soil_loss_profile_center_row": soil_loss[nx // 2].tolist()
        }
        
        if self.db:
            sim_log = SimulationLog(
                job_id=job_id,
                type="erosion",
                parameters=params,
                output_data=output_summary,
                run_time_seconds=duration,
                status="success"
            )
            self.db.add(sim_log)
            self.db.commit()
            
        logger.info(f"Erosion simulation complete. Duration: {duration:.2f}s")
        return output_summary

    def run_seismic_simulation(self, job_id: int, params: dict) -> dict:
        start_time = time.time()
        SIMULATION_RUNS.labels(simulation_type="geophysics").inc()
        
        receiver_distances = params.get("receiver_distances", [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0])
        layer_thicknesses = params.get("layer_thicknesses", [30.0])
        layer_velocities = params.get("layer_velocities", [1500.0, 3000.0])
        
        output_summary = run_seismic_ray_tracer(
            receiver_distances=receiver_distances,
            layer_thicknesses=layer_thicknesses,
            layer_velocities=layer_velocities
        )
        
        duration = time.time() - start_time
        SIMULATION_DURATION.labels(simulation_type="geophysics").observe(duration)
        
        if self.db:
            sim_log = SimulationLog(
                job_id=job_id,
                type="geophysics",
                parameters=params,
                output_data=output_summary,
                run_time_seconds=duration,
                status="success"
            )
            self.db.add(sim_log)
            self.db.commit()
            
        logger.info(f"Seismic geophysics simulation complete. Duration: {duration:.2f}s")
        return output_summary

    def run_parameter_sweep(self, job_id: int, sim_type: str, base_params: dict, sweep_param: str, sweep_values: list) -> list[dict]:
        results = []
        for val in sweep_values:
            params = base_params.copy()
            params[sweep_param] = val
            logger.info(f"Running sweep {sweep_param}={val} for {sim_type}")
            
            if sim_type == "groundwater":
                out = self.run_groundwater_simulation(job_id, params)
            elif sim_type == "erosion":
                out = self.run_erosion_simulation(job_id, params)
            elif sim_type == "geophysics":
                out = self.run_seismic_simulation(job_id, params)
            else:
                raise ValueError(f"Unknown simulation type: {sim_type}")
                
            results.append({"parameter_value": val, "output": out})
        return results
