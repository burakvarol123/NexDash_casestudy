"""Plotting functions for fleet optimization results."""

import numpy as np
import matplotlib.pyplot as plt
from typing import Optional

from ..config import T, prices


def plot_fleet_solution(
    p_opt: np.ndarray,
    s_opt: np.ndarray,
    title_suffix: str = "",
    save_path: Optional[str] = None
) -> None:
    """Plot power schedules and SoC trajectories for the fleet.
    
    Args:
        p_opt: Optimized power schedule of shape (N, T).
        s_opt: SoC trajectories of shape (N, T+1).
        title_suffix: Additional text for plot titles.
        save_path: If provided, save plots to this path prefix.
    """
    n_local = p_opt.shape[0]
    time = np.arange(T)

    # Power schedule plot
    fig1, ax1 = plt.subplots(figsize=(10, 4))
    for i in range(n_local):
        ax1.step(time, p_opt[i], where='post', label=f"Truck {i+1}")
    ax1.set_title(f"Optimal Power Schedule{title_suffix}")
    ax1.set_xlabel("Time step (0 = 18:00-19:00)")
    ax1.set_ylabel("Power (kW)")
    ax1.grid(True)
    if n_local <= 10:
        ax1.legend()
    
    if save_path:
        fig1.savefig(f"{save_path}_power.png", dpi=150, bbox_inches='tight')

    # SoC trajectory plot
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    for i in range(n_local):
        ax2.step(np.arange(T + 1), s_opt[i], where='post', label=f"Truck {i+1}")
    ax2.set_title(f"State of Charge{title_suffix}")
    ax2.set_xlabel("Time step")
    ax2.set_ylabel("SoC")
    ax2.grid(True)
    if n_local <= 10:
        ax2.legend()
    
    if save_path:
        fig2.savefig(f"{save_path}_soc.png", dpi=150, bbox_inches='tight')

    plt.show()


def plot_prices(save_path: Optional[str] = None) -> None:
    """Plot electricity prices over the optimization horizon.
    
    Args:
        save_path: If provided, save plot to this path.
    """
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.step(np.arange(len(prices)), prices, where='post', color='green')
    ax.set_title("Electricity Prices")
    ax.set_xlabel("Time step (0 = 18:00-19:00)")
    ax.set_ylabel("Price (€/kWh)")
    ax.grid(True)
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches='tight')
    
    plt.show()
