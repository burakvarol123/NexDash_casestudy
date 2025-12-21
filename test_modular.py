"""Simple test to verify the modular code works."""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data.fleet_loader import make_homogeneous_fleet, load_fleet_from_csv

print("="*60)
print("Testing NexDash Fleet Optimization Modular Code")
print("="*60)

# Test 1: Create a homogeneous fleet
print("\n[Test 1] Creating homogeneous fleet...")
fleet = make_homogeneous_fleet(3)
print(f"✓ Created fleet with {len(fleet)} trucks")
for i, truck in enumerate(fleet):
    print(f"  Truck {i+1}: E_batt={truck['E_batt']} kWh, P_ch={truck['P_ch']} kW")

# Test 2: Load from CSV
print("\n[Test 2] Loading fleet from CSV...")
try:
    fleet_csv = load_fleet_from_csv('truck_data/sample_heterogeneous_fleet.csv')
    print(f"✓ Loaded {len(fleet_csv)} trucks from CSV")
    for i, truck in enumerate(fleet_csv[:3]):  # Show first 3
        print(f"  Truck {i+1}: E_batt={truck['E_batt']} kWh, "
              f"P_ch={truck['P_ch']} kW, arrival={truck['arrival_slot']}")
except Exception as e:
    print(f"✗ Error loading CSV: {e}")

# Test 3: Test imports from all modules
print("\n[Test 3] Testing all module imports...")
try:
    from src.config import T, prices, E_batt
    print(f"✓ Config: T={T}, len(prices)={len(prices)}, E_batt={E_batt}")
    
    from src.charging.power_curves import Pmax
    test_truck = {'P_ch': 300}
    pmax_val = Pmax(0.5, test_truck)
    print(f"✓ Charging curves: Pmax(0.5)={pmax_val:.2f} kW")
    
    from src.utils.soc import unflatten
    print("✓ Utils imported successfully")
    
    from src.optimization.objective import objective
    from src.optimization.constraints import build_constraints_fleet
    from src.optimization.solver import solve_fleet
    print("✓ Optimization modules imported successfully")
    
    from src.visualization.plotting import plot_fleet_solution
    print("✓ Visualization imported successfully")
    
except Exception as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("All tests completed!")
print("="*60)
print("\nYou can now run optimization tasks using:")
print("  python3 -m src.main --task 1.1")
print("  python3 -m src.main --task 1.2 --n-trucks 10")
print("  python3 -m src.main --task 1.3 --fleet-csv truck_data/fleet.csv")
