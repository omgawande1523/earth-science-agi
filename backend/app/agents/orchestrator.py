from sqlalchemy.orm import Session
from app.db.models import ResearchJob, Hypothesis, FieldExperiment
from app.pipelines.satellite_pipeline import satellite_pipeline
from app.agents.remote_sensing import remote_sensing_agent
from app.agents.literature import literature_agent
from app.agents.reasoning import debate_engine
from app.agents.hypothesis import hypothesis_engine
from app.agents.experiments import experiment_planner
from app.simulations.engine import SimulationEngine
import logging
import asyncio

logger = logging.getLogger("EarthScienceAGI")

class AGIOrchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.sim_engine = SimulationEngine(db)

    async def execute_job(self, job_id: int):
        logger.info(f"Starting execution of Research Job {job_id}")
        
        # Load Job
        job = self.db.query(ResearchJob).filter(ResearchJob.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found.")
            return
            
        try:
            # 1. Update status to 'running'
            job.status = "running"
            self.db.commit()
            
            # 2. Trigger Satellite Imagery Download & Ingestion Pipeline
            # Use region or fallback name
            region_name = job.region_geojson.get("name", "ROI_Region") if job.region_geojson else "Region_Alpha"
            tiff_path = satellite_pipeline.trigger_ingestion(job_id, region_name)
            
            # 3. Analyze Remote Sensing Imagery
            rs_results = remote_sensing_agent.analyze_satellite_image(tiff_path)
            
            # 4. Search and Retrieve Literature Context
            # Use query terms from the scientific question
            context = literature_agent.retrieve_scientific_context(job.scientific_question)
            
            # 5. Debate Stage
            job.status = "debate"
            self.db.commit()
            debate_history = debate_engine.execute_debate(job.scientific_question, context, rounds=2)
            
            # 6. Simulations Stage
            # Run Groundwater model and Erosion model based on regional parameters
            job.status = "simulating"
            self.db.commit()
            
            # Run simulations concurrently
            loop = asyncio.get_event_loop()
            groundwater_task = loop.run_in_executor(
                None, 
                self.sim_engine.run_groundwater_simulation, 
                job_id, 
                {"nx": 30, "ny": 30, "transmissivity": 0.04, "pumping_wells": [{"x": 15, "y": 15, "rate": 0.02}]}
            )
            erosion_task = loop.run_in_executor(
                None,
                self.sim_engine.run_erosion_simulation,
                job_id,
                {"nx": 30, "ny": 30, "r_factor": 140.0}
            )
            
            gw_out, er_out = await asyncio.gather(groundwater_task, erosion_task)
            
            # 7. Hypothesis Generation
            job.status = "synthesis"
            self.db.commit()
            hypotheses_list = hypothesis_engine.generate_hypotheses(
                job.scientific_question, debate_history, context
            )
            
            # Save Hypotheses and plan Field Experiments
            saved_hypotheses_count = 0
            for idx, h in enumerate(hypotheses_list):
                # Save Hypothesis to database
                db_hypothesis = Hypothesis(
                    job_id=job_id,
                    title=h["title"],
                    description=h["description"],
                    domain=h["domain"],
                    supporting_evidence=h["supporting_evidence"],
                    contradictory_evidence=h["contradictory_evidence"],
                    confidence_score=h["confidence_score"],
                    assumptions=h["assumptions"],
                    experiments_needed=h["experiments_needed"],
                    data_gaps=h["data_gaps"],
                    citations=h["citations"]
                )
                self.db.add(db_hypothesis)
                self.db.commit()
                self.db.refresh(db_hypothesis)
                
                # Design Field Experiment for this hypothesis
                bounds = rs_results.get("bounds", {"west": -122.0, "east": -121.9, "south": 37.0, "north": 37.1})
                exp_design = experiment_planner.design_experiment(job_id, h, bounds)
                
                db_experiment = FieldExperiment(
                    job_id=job_id,
                    hypothesis_id=db_hypothesis.id,
                    title=exp_design["title"],
                    targets_geojson=exp_design["gps_targets"],
                    equipment=exp_design["equipment_list"],
                    sampling_frequency=exp_design["sampling_frequency"],
                    budget_usd=exp_design["budget_usd"],
                    risk_assessment=exp_design["risk_assessment"]
                )
                self.db.add(db_experiment)
                self.db.commit()
                saved_hypotheses_count += 1
                
            # Compile final results summary
            results_payload = {
                "remote_sensing": rs_results,
                "debate_steps": len(debate_history),
                "hypotheses_formulated": saved_hypotheses_count,
                "simulations_executed": ["groundwater", "erosion"],
                "summary": (
                    f"Successfully parsed remote sensing layers (Mean NDVI: {rs_results['mean_ndvi']:.2f}). "
                    f"Completed 2 rounds of multi-agent expert debates resolving geological/hydrological conditions. "
                    f"Generated {saved_hypotheses_count} hypotheses with corresponding field validation plans."
                )
            }
            
            # 8. Complete Job
            job.status = "completed"
            job.results = results_payload
            self.db.commit()
            logger.info(f"Research Job {job_id} successfully completed.")
            
        except Exception as e:
            logger.error(f"Error executing Research Job {job_id}: {e}", exc_info=True)
            job.status = "failed"
            job.results = {"error": str(e)}
            self.db.commit()
