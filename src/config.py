"""Configuration settings and global parameters for the fleet optimization project."""

import numpy as np

# -------------------------------------------
# Time Grid Configuration
# -------------------------------------------
dt = 1.0           # [h] length of a time step (use 0.25 for 15-min steps)
start_hour = 18.0
end_hour = 8.0 + 24.0
T = int((end_hour - start_hour) / dt)
time_slots = np.arange(T)

# -------------------------------------------
# Electricity Prices (€/kWh)
# -------------------------------------------
hourly_prices = np.array([
    0.089,  # 18-19
    0.077,  # 19-20
    0.069,  # 20-21
    0.059,  # 21-22
    0.049,  # 22-23
    0.029,  # 23-24
    0.075,  # 00-01
    0.071,  # 01-02
    0.066,  # 02-03
    0.063,  # 03-04
    0.062,  # 04-05
    0.062,  # 05-06
    0.075,  # 06-07
    0.086   # 07-08
])
prices = np.repeat(hourly_prices, int(1 / dt))

# -------------------------------------------
# Default Battery & Depot Parameters
# -------------------------------------------
E_batt = 600.0          # kWh, battery capacity (per truck)
eta_ch = 0.95           # charging efficiency
eta_dis = 0.90          # discharging efficiency for V2G
P_ch = 300.0            # kW max charging power per truck
P_v2g = 150.0           # kW max discharging power per truck (V2G)
P_grid_max = 300.0      # kW depot connection limit (total)

# -------------------------------------------
# Default SoC Requirements
# -------------------------------------------
soc_init = 0.10
soc_target = 0.90

# -------------------------------------------
# EMS Configuration
# -------------------------------------------
pi_wtp = 0.08   # €/kWh willingness-to-pay threshold

# -------------------------------------------
# Charging Curve Parameters
# -------------------------------------------
# Fractions for plateau and minimum power relative to P_ch
plateau_frac = 0.95
min_frac = 0.05

# Logistic parameters
s0 = 0.05           # SoC where ramp ends
s_mid = 0.90        # logistic knee
k = 15.0            # steepness

# Piecewise parameters
P_low_frac = 0.10
s_ramp_end = 0.10
s_taper_start = 0.85

# -------------------------------------------
# Derived Values
# -------------------------------------------
E_need = (soc_target - soc_init) * E_batt       # kWh added in battery
E_grid_need = E_need / eta_ch                   # kWh drawn from grid (no V2G)
