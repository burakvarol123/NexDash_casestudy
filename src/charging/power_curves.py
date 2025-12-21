"""Nonlinear charging curve models Pmax(s) for battery charging."""

import numpy as np
from typing import Dict

from ..config import (
    plateau_frac, min_frac, s0, s_mid, k,
    P_low_frac, s_ramp_end, s_taper_start
)


def Pmax_logistic(s: float, truck: Dict[str, float]) -> float:
    """Max charging power (kW) at SoC s using logistic taper model.
    
    Args:
        s: State of charge (0..1).
        truck: Truck dictionary with 'P_ch' key.
        
    Returns:
        Maximum charging power in kW.
    """
    s = float(s)
    P_ch_local = truck["P_ch"]
    P_plateau = plateau_frac * P_ch_local
    P_min = min_frac * P_ch_local

    if s <= s0:
        return P_plateau * (s / s0)
    return P_min + (P_plateau - P_min) / (1.0 + np.exp(k * (s - s_mid)))


def Pmax_piecewise(s: float, truck: Dict[str, float]) -> float:
    """Max charging power (kW) at SoC s using piecewise-linear model.
    
    Args:
        s: State of charge (0..1).
        truck: Truck dictionary with 'P_ch' key.
        
    Returns:
        Maximum charging power in kW.
    """
    s = float(s)
    P_ch_local = truck["P_ch"]

    P_low = P_low_frac * P_ch_local
    P_plateau = plateau_frac * P_ch_local
    P_min = min_frac * P_ch_local

    # 1) Ramp up
    if s <= s_ramp_end:
        return P_low + (P_plateau - P_low) * (s / s_ramp_end)

    # 2) Plateau
    if s <= s_taper_start:
        return P_plateau

    # 3) Taper
    slope = (P_plateau - P_min) / (1 - s_taper_start)
    return P_plateau - slope * (s - s_taper_start)


def Pmax(s: float, truck: Dict[str, float], use_piecewise: bool = False) -> float:
    """Select between smooth logistic and piecewise-linear charging curve.
    
    Args:
        s: State of charge (0..1).
        truck: Truck dictionary with 'P_ch' key.
        use_piecewise: If True, use piecewise-linear model.
        
    Returns:
        Maximum charging power in kW.
    """
    if use_piecewise:
        return Pmax_piecewise(s, truck)
    return Pmax_logistic(s, truck)
