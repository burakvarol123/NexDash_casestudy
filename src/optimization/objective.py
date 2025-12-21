"""Objective function for fleet optimization."""

import numpy as np
from typing import List, Dict

from ..config import prices, dt
from ..utils.soc import unflatten


def objective(p_flat: np.ndarray, fleet: List[Dict[str, float]]) -> float:
    """Compute total net energy cost for a fleet.
    
    Args:
        p_flat: Flat array of power values (length N*T).
        fleet: List of truck dictionaries.
        
    Returns:
        Total cost in EUR.
    """
    p = unflatten(p_flat, fleet)
    total_power = np.sum(p, axis=0)
    return float(np.sum(prices * total_power * dt))
