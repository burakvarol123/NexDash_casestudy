# NexDash Fleet Optimization

Electric vehicle fleet charging optimization tool that minimizes energy costs while meeting truck charging requirements.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application

**Default optimization (10 trucks, no EMS, no V2G):**
```bash
python3 -m src.main
```

**Run specific tasks:**
```bash
# Task 1.1: Single truck
python3 -m src.main --task 1.1

# Task 1.2: Multiple trucks (default 10)
python3 -m src.main --task 1.2 --n-trucks 5

# Task 1.3: With Energy Management System (EMS)
python3 -m src.main --task 1.3

# Task 1.4: With Vehicle-to-Grid (V2G)
python3 -m src.main --task 1.4

# Heterogeneous fleet
python3 -m src.main --task hetero
```

**Load fleet from CSV:**
```bash
python3 -m src.main --fleet-csv truck_data/fleet.csv
```

**Generate sample fleet CSV:**
```bash
python3 -m src.main --generate-sample-csv truck_data/my_fleet.csv
```

### 3. Use as a Python Module

See `example_usage.py` for detailed examples:

```python
from src.data.fleet_loader import make_homogeneous_fleet
from src.optimization.solver import solve_fleet
from src.visualization.plotting import plot_fleet_solution

# Create fleet
fleet = make_homogeneous_fleet(n_trucks=10)

# Optimize charging schedule
p_opt, s_opt, result = solve_fleet(
    fleet,
    use_v2g=False,
    use_ems=False,
    verbose=True
)

# Visualize results
plot_fleet_solution(p_opt, s_opt)
```

## Testing

### Run Basic Tests
The project includes a simple test script to verify all modules work correctly:

```bash
python3 test_modular.py
```

This will test:
- Fleet creation (homogeneous fleets)
- Loading fleets from CSV files
- All module imports and basic functionality
- Configuration settings


## Features

- **Task 1.1**: Single truck optimization
- **Task 1.2**: Multi-truck fleet optimization
- **Task 1.3**: Energy Management System (EMS) integration
- **Task 1.4**: Vehicle-to-Grid (V2G) capabilities
- **Custom fleets**: Load heterogeneous fleets from CSV files
- **Visualization**: Automatic plotting of charging schedules and SOC curves

## Requirements

- Python 3.7+
- numpy
- scipy
- matplotlib