import numpy as np
from typing import Dict, Any, Tuple

def solve_groundwater_2d(
    nx: int = 50,
    ny: int = 50,
    dx: float = 10.0,
    dy: float = 10.0,
    nt: int = 100,
    dt: float = 0.1,
    transmissivity: float = 0.05,  # m^2/s
    storage_coeff: float = 0.001,
    initial_head: float = 100.0,
    recharge: float = 0.0001,      # m/s
    pumping_wells: list[dict] = None  # List of {"x": grid_idx, "y": grid_idx, "rate": m^3/s}
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Solves 2D Groundwater Flow Diffusivity Equation:
    S * dh/dt = T * (d^2h/dx^2 + d^2h/dy^2) + W
    Using Explicit Finite Difference Method.
    """
    # Grid initialization
    h = np.full((nx, ny), initial_head, dtype=float)
    
    # Boundary conditions: Constant head on boundaries
    h[0, :] = initial_head
    h[-1, :] = initial_head
    h[:, 0] = initial_head
    h[:, -1] = initial_head
    
    # Sources / Sinks (W)
    W = np.full((nx, ny), recharge, dtype=float)
    if pumping_wells:
        for well in pumping_wells:
            wx, wy = well["x"], well["y"]
            rate = well["rate"]  # volumetric extraction (m^3/s)
            # Convert extraction to flux (m/s) by dividing by grid cell area (dx * dy)
            if 0 < wx < nx - 1 and 0 < wy < ny - 1:
                W[wx, wy] -= rate / (dx * dy)
                
    # Stability condition check
    # dt <= (S * dx^2) / (4 * T)
    max_dt = (storage_coeff * dx * dx) / (4.0 * transmissivity)
    if dt > max_dt:
        dt = max_dt * 0.9  # Automatically adjust dt to ensure numerical stability
        
    # Temporal loop
    h_new = h.copy()
    for _ in range(nt):
        # Center difference for spatial derivatives
        d2h_dx2 = (h[2:, 1:-1] - 2 * h[1:-1, 1:-1] + h[:-2, 1:-1]) / (dx * dx)
        d2h_dy2 = (h[1:-1, 2:] - 2 * h[1:-1, 1:-1] + h[1:-1, :-2]) / (dy * dy)
        
        # Explicit update step
        h_new[1:-1, 1:-1] = h[1:-1, 1:-1] + (dt / storage_coeff) * (
            transmissivity * (d2h_dx2 + d2h_dy2) + W[1:-1, 1:-1]
        )
        
        # Re-apply boundary conditions
        h_new[0, :] = initial_head
        h_new[-1, :] = initial_head
        h_new[:, 0] = initial_head
        h_new[:, -1] = initial_head
        
        h = h_new.copy()
        
    # Return final head grid and water balance discrepancy matrix
    return h, W
