"""Task runner functions for different optimization scenarios."""

from typing import List, Dict, Tuple
import numpy as np

from .data.fleet_loader import (
    load_fleet_from_csv,
    make_homogeneous_fleet,
    make_heterogeneous_fleet
)
from .optimization.solver import solve_fleet
from .visualization.plotting import plot_fleet_solution


def run_task_11(fleet_csv: str = None) -> Tuple[List[Dict], np.ndarray, np.ndarray, object]:
    """Task 1.1 – Single truck, no EMS, no V2G.
    
    Args:
        fleet_csv: Optional path to CSV file. If None, uses default truck.
        
    Returns:
        Tuple of (fleet, p_opt, s_opt, result).
    """
    if fleet_csv:
        fleet = load_fleet_from_csv(fleet_csv)
    else:
        fleet = make_homogeneous_fleet(1)
    
    p_opt, s_opt, res = solve_fleet(
        fleet,
        use_v2g=False,
        use_ems=False,
        use_piecewise=False,
        verbose=True
    )
    plot_fleet_solution(p_opt, s_opt, title_suffix=" (Task 1.1)")
    return fleet, p_opt, s_opt, res


def run_task_12(
    n_fleet: int = 10,
    fleet_csv: str = None
) -> Tuple[List[Dict], np.ndarray, np.ndarray, object]:
    """Task 1.2 – Fleet with N trucks, no EMS, no V2G.
    
    Args:
        n_fleet: Number of trucks if not loading from CSV.
        fleet_csv: Optional path to CSV file.
        
    Returns:
        Tuple of (fleet, p_opt, s_opt, result).
    """
    if fleet_csv:
        fleet = load_fleet_from_csv(fleet_csv)
    else:
        fleet = make_homogeneous_fleet(n_fleet)
    
    p_opt, s_opt, res = solve_fleet(
        fleet,
        use_v2g=False,
        use_ems=False,
        use_piecewise=False,
        verbose=True
    )
    suffix = f" (Task 1.2, N={len(fleet)})"
    plot_fleet_solution(p_opt, s_opt, title_suffix=suffix)
    return fleet, p_opt, s_opt, res


def run_task_13(
    n_fleet: int = 10,
    fleet_csv: str = None
) -> Tuple[List[Dict], np.ndarray, np.ndarray, object]:
    """Task 1.3 – EMS enabled, no V2G.
    
    Args:
        n_fleet: Number of trucks if not loading from CSV.
        fleet_csv: Optional path to CSV file.
        
    Returns:
        Tuple of (fleet, p_opt, s_opt, result).
    """
    if fleet_csv:
        fleet = load_fleet_from_csv(fleet_csv)
    else:
        fleet = make_homogeneous_fleet(n_fleet)
    
    p_opt, s_opt, res = solve_fleet(
        fleet,
        use_v2g=False,
        use_ems=True,
        use_piecewise=False,
        verbose=True
    )
    suffix = f" (Task 1.3 EMS, N={len(fleet)})"
    plot_fleet_solution(p_opt, s_opt, title_suffix=suffix)
    return fleet, p_opt, s_opt, res


def run_task_14(fleet_csv: str = None) -> Tuple[List[Dict], np.ndarray, np.ndarray, object]:
    """Task 1.4 – V2G arbitrage (typically N=1).
    
    Args:
        fleet_csv: Optional path to CSV file.
        
    Returns:
        Tuple of (fleet, p_opt, s_opt, result).
    """
    if fleet_csv:
        fleet = load_fleet_from_csv(fleet_csv)
    else:
        fleet = make_homogeneous_fleet(1)
    
    p_opt, s_opt, res = solve_fleet(
        fleet,
        use_v2g=True,
        use_ems=False,
        use_piecewise=False,
        verbose=True
    )
    plot_fleet_solution(p_opt, s_opt, title_suffix=" (Task 1.4 V2G)")
    return fleet, p_opt, s_opt, res


def run_heterogeneous_fleet(
    n_fleet: int = 10,
    arrival_slots: List[int] = None,
    fleet_csv: str = None
) -> Tuple[List[Dict], np.ndarray, np.ndarray, object]:
    """Run optimization with heterogeneous fleet and random arrivals.
    
    Args:
        n_fleet: Number of trucks if not loading from CSV.
        arrival_slots: List of arrival slot indices.
        fleet_csv: Optional path to CSV file.
        
    Returns:
        Tuple of (fleet, p_opt, s_opt, result).
    """
    if fleet_csv:
        fleet = load_fleet_from_csv(fleet_csv)
    else:
        if arrival_slots is None:
            arrival_slots = [0, 2, 5, 1, 3, 4, 6, 0, 3, 2]
        fleet = make_heterogeneous_fleet(n_fleet, arrival_slots)
    
    p_opt, s_opt, res = solve_fleet(
        fleet,
        use_v2g=False,
        use_ems=False,
        use_piecewise=False,
        verbose=True
    )
    suffix = " (Heterogeneous + Random arrivals)"
    plot_fleet_solution(p_opt, s_opt, title_suffix=suffix)
    return fleet, p_opt, s_opt, res
