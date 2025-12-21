# NexDash Case Study

For task 1, two solutions are provided. 
 1) An explanatory Jupyter Notebook, task1.ipynb, which explains all of the modelling and functions in detail. You can play with the arguments easily and experiment.Please go through this first to understand the modeling.#

  2) A structured code under src with seperate modules and quick tests for the modules under test_modular.py. This has the extra feature that the incoming truck initial conditions are read from csv files. 

- You can define your own fleet as an csv or use the mock data under \truck_data.

- You can change the initial values of the similation under src/config.py

For task 2, only a Jupyter Notebook, task2.ipynb, is implemented.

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

