"""Helper utility functions."""

import numpy as np
from typing import Tuple

from ..config import dt


def compute_energy_stats(
    p_opt: np.ndarray,
    use_v2g: bool = False
) -> Tuple[float, float]:
    """Compute energy drawn from and fed to grid.
    
    Args:
        p_opt: Optimized power schedule of shape (N, T).
        use_v2g: If True, compute V2G energy.
        
    Returns:
        Tuple of (energy_from_grid, energy_to_grid) in kWh.
    """
    n_local = p_opt.shape[0]
    energy_from_grid = 0.0
    energy_to_grid = 0.0
    
    for i in range(n_local):
        p = p_opt[i]
        energy_from_grid += np.sum(np.maximum(p, 0.0) * dt)
        if use_v2g:
            energy_to_grid += np.sum(np.maximum(-p, 0.0) * dt)
    
    return energy_from_grid, energy_to_grid
