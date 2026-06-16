import numpy as np
from typing import Dict, List, Any

def run_seismic_ray_tracer(
    receiver_distances: List[float],
    layer_thicknesses: List[float],  # [z1, z2] in meters
    layer_velocities: List[float],   # [v1, v2, v3] in m/s (v1 < v2 < v3)
) -> Dict[str, Any]:
    """
    Simulates direct, reflected, and head-wave (refracted) seismic travel times
    for a layered 1D subsurface model.
    Source is located at x = 0.
    """
    x = np.array(receiver_distances, dtype=float)
    v1 = layer_velocities[0]
    z1 = layer_thicknesses[0]
    
    # Direct wave travel times
    t_direct = x / v1
    
    # Reflected wave travel times from layer 1 boundary
    # t = 2 * sqrt((x/2)^2 + z1^2) / v1
    t_reflected = 2.0 * np.sqrt((x / 2.0) ** 2 + z1**2) / v1
    
    results = {
        "distances": x.tolist(),
        "direct_wave": t_direct.tolist(),
        "reflected_wave": t_reflected.tolist(),
        "refracted_wave": []
    }
    
    # Refracted wave (head wave) if v2 exists and v2 > v1
    if len(layer_velocities) > 1:
        v2 = layer_velocities[1]
        if v2 > v1:
            sin_theta_c = v1 / v2
            theta_c = np.arcsin(sin_theta_c)
            critical_distance = 2.0 * z1 * np.tan(theta_c)
            
            t_refracted = []
            for dist in x:
                if dist >= critical_distance:
                    # t = x/v2 + 2 * z1 * cos(theta_c) / v1
                    cos_theta_c = np.cos(theta_c)
                    t_val = dist / v2 + (2.0 * z1 * cos_theta_c) / v1
                    t_refracted.append(float(t_val))
                else:
                    t_refracted.append(None)  # Head wave not yet generated
            results["refracted_wave"] = t_refracted
            results["critical_distance"] = float(critical_distance)
            results["critical_angle_deg"] = float(np.degrees(theta_c))
            
    return results
