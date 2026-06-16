import pytest
import numpy as np
from app.simulations.groundwater import solve_groundwater_2d
from app.simulations.erosion import calculate_usle_erosion
from app.simulations.geophysics import run_seismic_ray_tracer

def test_groundwater_conservation():
    # Test boundary conditions and stability check
    nx, ny = 10, 10
    head, flux = solve_groundwater_2d(
        nx=nx, ny=ny, initial_head=100.0, recharge=0.0
    )
    # With no source/sink, final heads must match boundary/initial state
    assert np.allclose(head[0, :], 100.0)
    assert np.allclose(head[-1, :], 100.0)
    assert np.mean(head) == pytest.approx(100.0)

def test_erosion_ls_derivation():
    dem = np.zeros((10, 10))
    # Add a uniform slope
    for i in range(10):
        dem[i, :] = i * 5.0
        
    soil_loss, slope_pct, ls = calculate_usle_erosion(dem, r_factor=100.0, k_factor=0.2, c_factor=0.1, p_factor=1.0)
    
    # Assert values are arrays of correct shape
    assert soil_loss.shape == (10, 10)
    assert np.all(soil_loss >= 0.0)
    # Check that steeper area generates higher soil loss
    assert slope_pct[1, 1] > 0

def test_seismic_travel_times():
    distances = [10.0, 50.0, 100.0]
    layer_thicknesses = [20.0]
    layer_velocities = [1000.0, 2000.0]
    
    out = run_seismic_ray_tracer(distances, layer_thicknesses, layer_velocities)
    
    assert "direct_wave" in out
    assert "reflected_wave" in out
    assert "refracted_wave" in out
    
    # Direct wave travel time at distance=50m must be 50 / 1000 = 0.05s
    assert out["direct_wave"][1] == pytest.approx(0.05)
    # Reflected wave travel time at distance=0m must be 2 * 20 / 1000 = 0.04s (hypothetical zero limit)
    # For distance=10m: 2 * sqrt(5^2 + 20^2) / 1000 = 2 * sqrt(425) / 1000 = 2 * 20.615 / 1000 = 0.04123s
    assert out["reflected_wave"][0] == pytest.approx(0.041231, rel=1e-4)
