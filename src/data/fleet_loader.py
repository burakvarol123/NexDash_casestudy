"""Functions for loading and saving fleet data from/to CSV files."""

import csv
from pathlib import Path
from typing import List, Dict

from ..config import (
    E_batt, eta_ch, eta_dis, P_ch, P_v2g,
    soc_init, soc_target
)


def default_truck() -> Dict[str, float]:
    """Return a default homogeneous truck spec as a dict.
    
    Returns:
        Dictionary with default truck parameters.
    """
    return {
        "E_batt": E_batt,
        "eta_ch": eta_ch,
        "eta_dis": eta_dis,
        "P_ch": P_ch,
        "P_v2g": P_v2g,
        "soc_init": soc_init,
        "soc_target": soc_target,
        "arrival_slot": 0,
    }


def load_fleet_from_csv(filepath: str) -> List[Dict[str, float]]:
    """Load fleet data from a CSV file.
    
    CSV columns expected:
        E_batt, eta_ch, eta_dis, P_ch, P_v2g, soc_init, soc_target, arrival_slot
    
    Args:
        filepath: Path to the CSV file.
        
    Returns:
        List of truck dictionaries.
    """
    fleet = []
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"Fleet CSV file not found: {filepath}")
    
    with open(filepath, 'r', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            truck = {
                "E_batt": float(row.get("E_batt", E_batt)),
                "eta_ch": float(row.get("eta_ch", eta_ch)),
                "eta_dis": float(row.get("eta_dis", eta_dis)),
                "P_ch": float(row.get("P_ch", P_ch)),
                "P_v2g": float(row.get("P_v2g", P_v2g)),
                "soc_init": float(row.get("soc_init", soc_init)),
                "soc_target": float(row.get("soc_target", soc_target)),
                "arrival_slot": int(row.get("arrival_slot", 0)),
            }
            fleet.append(truck)
    
    return fleet


def save_fleet_to_csv(fleet: List[Dict[str, float]], filepath: str) -> None:
    """Save fleet data to a CSV file.
    
    Args:
        fleet: List of truck dictionaries.
        filepath: Path to save the CSV file.
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    fieldnames = [
        "E_batt", "eta_ch", "eta_dis", "P_ch", "P_v2g",
        "soc_init", "soc_target", "arrival_slot"
    ]
    
    with open(filepath, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for truck in fleet:
            writer.writerow({key: truck.get(key, "") for key in fieldnames})


def make_homogeneous_fleet(n_trucks: int) -> List[Dict[str, float]]:
    """Create a fleet of N identical trucks.
    
    Args:
        n_trucks: Number of trucks in the fleet.
        
    Returns:
        List of truck dictionaries with default parameters.
    """
    return [default_truck() for _ in range(n_trucks)]


def make_heterogeneous_fleet(
    n_trucks: int,
    arrival_slots: List[int] = None
) -> List[Dict[str, float]]:
    """Create a heterogeneous fleet with varying battery and power specs.
    
    Args:
        n_trucks: Number of trucks in the fleet.
        arrival_slots: List of arrival slot indices (0=18:00, 6=00:00).
                      If None, uses predefined pattern.
        
    Returns:
        List of truck dictionaries with varying parameters.
    """
    if arrival_slots is None:
        arrival_slots = [0, 2, 5, 1, 3, 4, 6, 0, 3, 2]
    
    fleet = []
    for i in range(n_trucks):
        truck = default_truck().copy()
        
        # Heterogeneous battery + charging power
        truck["E_batt"] = 200 + 10 * i      # 200 → 290 kWh
        truck["P_ch"] = 70 + 5 * i          # 70  → 115 kW
        truck["P_v2g"] = truck["P_ch"] * 0.4
        
        # Same SoC window for simplicity
        truck["soc_init"] = 0.15
        truck["soc_target"] = 0.80
        
        # Store arrival slot
        truck["arrival_slot"] = arrival_slots[i] if i < len(arrival_slots) else 0
        
        fleet.append(truck)
    
    return fleet
