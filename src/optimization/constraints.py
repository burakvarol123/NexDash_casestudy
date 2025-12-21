"""Constraint functions for fleet optimization."""

import numpy as np
from typing import List, Dict
from scipy.optimize import NonlinearConstraint

from ..config import T, P_grid_max, prices, pi_wtp
from ..utils.soc import soc_all, unflatten
from ..charging.power_curves import Pmax


def final_soc_constraint(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> np.ndarray:
    """Final SoC for each truck must reach its own target.
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        
    Returns:
        Array of constraint values (should be >= 0).
    """
    s = soc_all(p_flat, fleet, use_v2g)
    return np.array([
        s[i, -1] - truck["soc_target"]
        for i, truck in enumerate(fleet)
    ])


def taper_constraint(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]],
    use_v2g: bool = False,
    use_ems: bool = False,
    use_piecewise: bool = False
) -> np.ndarray:
    """Charging taper: P[i,t] <= alpha[t] * Pmax(s[i,t], truck_i).
    
    For V2G we only constrain the charging part max(P[i,t], 0).
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        use_ems: If True, apply EMS throttling.
        use_piecewise: If True, use piecewise charging curve.
        
    Returns:
        Array of constraint values (should be <= 0).
    """
    alpha = (prices <= pi_wtp).astype(float) if use_ems else np.ones(len(prices))
    p = unflatten(p_flat, fleet)
    s = soc_all(p_flat, fleet, use_v2g)
    g = []
    
    for i, truck in enumerate(fleet):
        for t in range(T):
            p_ch = max(p[i, t], 0.0) if use_v2g else p[i, t]
            limit = alpha[t] * Pmax(s[i, t], truck, use_piecewise)
            g.append(p_ch - limit)
    
    return np.array(g)


def soc_upper_constraint(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> np.ndarray:
    """SoC <= 1 for all trucks and all times.
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        
    Returns:
        Array of constraint values (should be <= 0).
    """
    s = soc_all(p_flat, fleet, use_v2g).ravel()
    return s - 1.0


def soc_lower_constraint(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> np.ndarray:
    """SoC >= 0 for all trucks and all times.
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        
    Returns:
        Array of constraint values (should be >= 0).
    """
    s = soc_all(p_flat, fleet, use_v2g).ravel()
    return s


def grid_constraint(
    p_flat: np.ndarray,
    fleet: List[Dict[str, float]]
) -> np.ndarray:
    """Total power across all trucks must satisfy the depot grid limit.
    
    Args:
        p_flat: Flat array of power values.
        fleet: List of truck dictionaries.
        
    Returns:
        Array of constraint values (should be <= 0).
    """
    p = unflatten(p_flat, fleet)
    return np.sum(p, axis=0) - P_grid_max


def build_constraints_fleet(
    fleet: List[Dict[str, float]],
    use_v2g: bool = False,
    use_ems: bool = False,
    use_piecewise: bool = False
) -> List[NonlinearConstraint]:
    """Build NonlinearConstraint objects for the optimizer.
    
    Args:
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        use_ems: If True, apply EMS throttling.
        use_piecewise: If True, use piecewise charging curve.
        
    Returns:
        List of NonlinearConstraint objects.
    """
    n_local = len(fleet)

    final_soc_con = NonlinearConstraint(
        lambda x: final_soc_constraint(x, fleet, use_v2g),
        lb=np.zeros(n_local),
        ub=np.inf * np.ones(n_local)
    )

    taper_con = NonlinearConstraint(
        lambda x: taper_constraint(x, fleet, use_v2g, use_ems, use_piecewise),
        lb=-np.inf * np.ones(n_local * T),
        ub=np.zeros(n_local * T)
    )

    soc_upper_con = NonlinearConstraint(
        lambda x: soc_upper_constraint(x, fleet, use_v2g),
        lb=-np.inf * np.ones(n_local * (T + 1)),
        ub=np.zeros(n_local * (T + 1))
    )

    soc_lower_con = NonlinearConstraint(
        lambda x: soc_lower_constraint(x, fleet, use_v2g),
        lb=np.zeros(n_local * (T + 1)),
        ub=np.inf * np.ones(n_local * (T + 1))
    )

    shared_grid_con = NonlinearConstraint(
        lambda x: grid_constraint(x, fleet),
        lb=-np.inf * np.ones(T),
        ub=np.zeros(T)
    )

    return [
        final_soc_con,
        taper_con,
        soc_upper_con,
        soc_lower_con,
        shared_grid_con
    ]
