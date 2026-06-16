import numpy as np
from typing import Tuple

def calculate_usle_erosion(
    dem_grid: np.ndarray,
    dx: float = 30.0,
    dy: float = 30.0,
    r_factor: float = 150.0,  # Rainfall erosivity (MJ.mm/(ha.h.year))
    k_factor: float = 0.28,   # Soil erodibility
    c_factor: float = 0.15,   # Cover-management (forest vs crops)
    p_factor: float = 0.5     # Support practices (contouring, terraces)
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Computes soil loss A (tons/ha/year) = R * K * LS * C * P
    Where LS is derived from elevation gradients (slope).
    """
    nx, ny = dem_grid.shape
    
    # Calculate gradients
    dz_dx, dz_dy = np.gradient(dem_grid, dx, dy)
    
    # Slope (radians)
    slope = np.arctan(np.sqrt(dz_dx**2 + dz_dy**2))
    slope_pct = np.tan(slope) * 100.0
    
    # Derive LS factor using the Morgan-Morgan-Finney/Wischmeier-Smith formulation
    # S = (slope_pct / 9)^1.3 if slope_pct < 9 else (slope_pct / 9)^1.0 (approx)
    # L = (flow_accumulation * dx / 22.13)^m
    # We mock flow accumulation or use slope length approximated by grid cell flow path length
    # Here we use a standard slope-dependent approximation for LS:
    s_factor = np.where(
        slope_pct < 9,
        10.8 * np.sin(slope) + 0.03,
        16.8 * np.sin(slope) - 0.50
    )
    
    # Approximate slope length parameter L (typical length of 22.13 meters standard plot)
    # Here we assume average slope length of 50m across cells
    l_factor = (50.0 / 22.13) ** 0.5
    
    ls_factor = l_factor * s_factor
    ls_factor = np.clip(ls_factor, 0.1, 20.0)  # Bound realistic limits
    
    # USLE calculation: tons/hectare/year
    soil_loss = r_factor * k_factor * ls_factor * c_factor * p_factor
    
    return soil_loss, slope_pct, ls_factor
