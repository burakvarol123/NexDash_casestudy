"""Solver for fleet optimization problem."""

import numpy as np
from typing import List, Dict, Tuple
from scipy.optimize import minimize, Bounds

from ..config import T, dt, E_grid_need
from ..utils.soc import unflatten, soc_all
from ..utils.helpers import compute_energy_stats
from .objective import objective
from .constraints import build_constraints_fleet


def create_initial_guess(
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> np.ndarray:
    """Create initial guess for optimization.
    
    Args:
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G.
        
    Returns:
        Initial power schedule as flat array.
    """
    n_local = len(fleet)
    p0 = np.zeros(n_local * T)
    idx = 0
    
    for truck in fleet:
        arr = truck.get("arrival_slot", 0)
        
        # Rough energy requirement estimate
        e_need = (truck["soc_target"] - truck["soc_init"]) * truck["E_batt"]
        e_grid = e_need / truck["eta_ch"]
        available_slots = max(1, T - arr)
        avg_p = e_grid / (available_slots * dt)
        
        for t in range(T):
            if t < arr:
                p0[idx] = 0.0
            else:
                p0[idx] = min(avg_p, truck["P_ch"])
            idx += 1
    
    return p0


def create_bounds(
    fleet: List[Dict[str, float]],
    use_v2g: bool = False
) -> Bounds:
    """Create bounds for optimization variables.
    
    Args:
        fleet: List of truck dictionaries.
        use_v2g: If True, allow negative power (V2G).
        
    Returns:
        Bounds object for the optimizer.
    """
    lb_list = []
    ub_list = []
    
    for truck in fleet:
        if use_v2g:
            lb_list.extend([-truck["P_v2g"]] * T)
            ub_list.extend([truck["P_ch"]] * T)
        else:
            lb_list.extend([0.0] * T)
            ub_list.extend([truck["P_ch"]] * T)
    
    return Bounds(np.array(lb_list), np.array(ub_list))


def solve_fleet(
    fleet: List[Dict[str, float]],
    use_v2g: bool = False,
    use_ems: bool = False,
    use_piecewise: bool = False,
    verbose: bool = True
) -> Tuple[np.ndarray, np.ndarray, object]:
    """Solve the optimization problem for a fleet of trucks.
    
    Args:
        fleet: List of truck dictionaries.
        use_v2g: If True, allow V2G (discharging).
        use_ems: If True, apply EMS throttling.
        use_piecewise: If True, use piecewise charging curve.
        verbose: If True, print optimization summary.
        
    Returns:
        Tuple of (p_opt, s_opt, result) where:
            - p_opt: Optimized power schedule of shape (N, T)
            - s_opt: SoC trajectories of shape (N, T+1)
            - result: scipy optimization result object
    """
    n_local = len(fleet)
    
    bounds = create_bounds(fleet, use_v2g)
    p0 = create_initial_guess(fleet, use_v2g)
    
    # Clip initial guess to bounds
    p0 = np.clip(p0, bounds.lb, bounds.ub)
    
    cons = build_constraints_fleet(fleet, use_v2g, use_ems, use_piecewise)
    
    res = minimize(
        lambda x: objective(x, fleet),
        x0=p0,
        method="SLSQP",
        bounds=bounds,
        constraints=cons,
        options={"maxiter": 2000, "ftol": 1e-6, "disp": verbose}
    )

    p_opt = unflatten(res.x, fleet)
    s_opt = soc_all(res.x, fleet, use_v2g)
    
    # Zero out power before arrival for clarity
    for i, truck in enumerate(fleet):
        arr = truck.get("arrival_slot", 0)
        p_opt[i, :arr] = 0.0

    if verbose:
        print("\n========== Optimization Summary ==========")
        print(f"Fleet size N: {n_local}")
        print("Success:", res.success)
        print("Final State of Charge (per truck):")
        for i in range(n_local):
            print(f"  Truck {i+1}: {s_opt[i, -1]:.3f} SoC")

        total_cost = objective(res.x, fleet)
        print(f"\nNet Total Cost: {total_cost:.3f} EUR")

        if use_v2g:
            energy_from_grid, energy_to_grid = compute_energy_stats(
                p_opt, use_v2g
            )
            print(f"\nEnergy Drawn from Grid: {energy_from_grid:.2f} kWh")
            print(f"Energy Fed to Grid (V2G): {energy_to_grid:.2f} kWh")

        print("==========================================\n")

    return p_opt, s_opt, res
