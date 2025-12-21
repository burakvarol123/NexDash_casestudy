"""State of Charge (SoC) calculation utilities."""

import numpy as np
from typing import List, Dict

from ..config import T, dt


def unflatten(p_flat: np.ndarray, fleet: List[Dict[str, float]]) -> np.ndarray:
    """Reshape a flat vector of length N*T into (N, T) based on fleet size.
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        
    Returns:
        2D array of shape (N, T).
    """
    n_local = len(fleet)
    return p_flat.reshape(n_local, T)


def soc_all(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> np.ndarray:
    """Compute SoC trajectories for all trucks in a fleet.
    
    Args:
        p_flat: Flat array of power values (length N*T).
        fleet: List of truck dicts with required keys.
        use_v2g: If True, allow negative power (discharging).
        
    Returns:
        Array of shape (N, T+1) with SoC values.
    """
    n_local = len(fleet)
    s = np.zeros((n_local, T + 1))
    p = unflatten(p_flat, fleet)

    # Initial SoC per truck
    for i, truck in enumerate(fleet):
        s[i, 0] = truck["soc_init"]

    for t in range(T):
        if use_v2g:
            for i, truck in enumerate(fleet):
                p_it = p[i, t]
                p_ch = max(p_it, 0.0)
                p_dis = max(-p_it, 0.0)
                s[i, t + 1] = s[i, t] + (
                    truck["eta_ch"] * p_ch - p_dis / truck["eta_dis"]
                ) * dt / truck["E_batt"]
        else:
            for i, truck in enumerate(fleet):
                p_it = p[i, t]
                s[i, t + 1] = s[i, t] + (
                    truck["eta_ch"] * p_it
                ) * dt / truck["E_batt"]

    return s
