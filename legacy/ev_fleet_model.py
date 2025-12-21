import numpy as np
import csv
import glob
import os
from scipy.optimize import minimize, NonlinearConstraint, Bounds

###############################################
#  CSV LOADERS
###############################################


def load_fleet_from_csv(path):
    fleet = []
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            fleet.append({
                'id': row.get('truck_id', None),
                'soc_init': float(row['soc_init']),
                'soc_target': float(row['soc_target']),
                'soc_min': float(row['soc_min']),
                'P_ch': float(row['P_ch']),
                'P_v2g': float(row['P_v2g']),
                'arrival_h': float(row['arrival_hour']),
                'departure_h': float(row['departure_hour']),
            })
    return fleet




###############################################
#  PRICE HELPERS
###############################################

def default_hourly_prices():
    """German hourly prices 18:00–08:00 (14h)"""
    return np.array([
        0.089, 0.077, 0.069, 0.059,
        0.049, 0.029, 0.075, 0.071,
        0.066, 0.063, 0.062, 0.062,
        0.075, 0.086
    ])


def expand_prices(hourly_prices, dt):
    """Expand hourly profile to match dt resolution"""
    repeat = int(round(1.0 / dt))
    return np.repeat(hourly_prices, repeat)


def time_steps(dt, start_hour=18.0, end_hour=8.0+24.0):
    T = int(round((end_hour - start_hour) / dt))
    return T


###############################################
#  NONLINEAR CHARGING CURVE (CC-CV LIKE)
###############################################

def Pmax(s, P_ch,  
         P_plateau_frac=0.95,
         P_min_frac=0.05,
         s0=0.05,
         s_mid=0.90,
         k=15.0):
    P_plateau = P_plateau_frac * P_ch
    P_min = P_min_frac * P_ch
    if s <= s0:
        return P_plateau * (s / s0)
    return P_min + (P_plateau - P_min) / (1 + np.exp(k * (s - s_mid)))


###############################################
#  AVAILABILITY MASK
###############################################

def availability_mask(fleet, cfg, T, start_hour=18.0):
    """1 if truck present at depot, 0 otherwise"""
    dt = cfg['dt']
    mask = np.zeros((len(fleet), T))
    for i, truck in enumerate(fleet):
        t_arr = int((truck['arrival_h'] - start_hour) / dt)
        t_dep = int((truck['departure_h'] - start_hour) / dt)
        t_arr = max(0, t_arr)
        t_dep = min(T, t_dep)
        mask[i, t_arr:t_dep] = 1
    return mask


###############################################
#  SOC DYNAMICS
###############################################

def soc_all(p_flat, fleet, cfg, T):
    N = len(fleet)
    p = p_flat.reshape(N, T)

    s = np.zeros((N, T+1))
    for i, truck in enumerate(fleet):
        s[i,0] = truck['soc_init']

    for t in range(T):
        for i, truck in enumerate(fleet):
            if p[i,t] >= 0:
                s[i,t+1] = s[i,t] + cfg['eta_ch'] * p[i,t] * cfg['dt'] / cfg['E_batt']
            else:
                s[i,t+1] = s[i,t] + cfg['eta_dis'] * p[i,t] * cfg['dt'] / cfg['E_batt']

    return s


###############################################
#  OBJECTIVE
###############################################

def objective(p_flat, fleet, cfg, prices, T):
    p = p_flat.reshape(len(fleet), T)
    grid_power = np.sum(p, axis=0)
    return float(np.sum(prices * grid_power * cfg['dt']))


###############################################
#  BUILD CONSTRAINTS
###############################################

def build_constraints(fleet, cfg, prices, T, ems=None, use_v2g=False):
    N = len(fleet)

    # EMS masks
    if ems is not None and ems.get('pi_wtp', None) is not None:
        alpha = (prices <= ems['pi_wtp']).astype(float)
        beta  = (prices >= ems['pi_wtp']).astype(float)
    else:
        alpha = np.ones_like(prices)
        beta  = np.ones_like(prices)

    # Availability
    avail = availability_mask(fleet, cfg, T)

    ##########################
    # Final SoC constraint
    ##########################
    def final_soc(p_flat):
        s = soc_all(p_flat, fleet, cfg, T)
        g = []
        for i, truck in enumerate(fleet):
            g.append(s[i, -1] - truck['soc_target'])
        return np.array(g)

    final_soc = NonlinearConstraint(final_soc,
                                    lb=np.zeros(N),
                                    ub=np.inf*np.ones(N))

    ##########################
    # Taper + EMS + availability
    ##########################
    def taper_constraint(p_flat):
        p = p_flat.reshape(N, T)
        s = soc_all(p_flat, fleet, cfg, T)
        g = []
        for i, truck in enumerate(fleet):
            for t in range(T):
                Pmax_it = Pmax(s[i,t], truck['P_ch'])
                # availability → p <= 0 if not present
                g.append(p[i,t] - (avail[i,t] * alpha[t] * Pmax_it))
        return np.array(g)

    taper = NonlinearConstraint(taper_constraint,
                                lb=-np.inf*np.ones(N*T),
                                ub=np.zeros(N*T))

    ##########################
    # SoC lower bound
    ##########################
    def soc_lower(p_flat):
        s = soc_all(p_flat, fleet, cfg, T)
        g = []
        for i, truck in enumerate(fleet):
            for t in range(T+1):
                g.append(s[i,t] - truck['soc_min'])
        return np.array(g)

    soc_low = NonlinearConstraint(soc_lower,
                                  lb=np.zeros(N*(T+1)),
                                  ub=np.inf*np.ones(N*(T+1)))

    ##########################
    # SoC upper bound
    ##########################
    def soc_upper(p_flat):
        s = soc_all(p_flat, fleet, cfg, T)
        return (s - 1.0).ravel()

    soc_up = NonlinearConstraint(soc_upper,
                                 lb=-np.inf*np.ones(N*(T+1)),
                                 ub=np.zeros(N*(T+1)))

    ##########################
    # Shared grid limit
    ##########################
    def grid_limit(p_flat):
        p = p_flat.reshape(N, T)
        grid = np.sum(p, axis=0)
        return grid

    shared = NonlinearConstraint(grid_limit,
                                 lb=-cfg['P_grid_max']*np.ones(T),
                                 ub= cfg['P_grid_max']*np.ones(T))


    constraints = [final_soc, taper, soc_low, soc_up, shared]

    ##########################
    # V2G lower bound (only if enabled)
    ##########################
    if use_v2g:
        def v2g_constraint(p_flat):
            p = p_flat.reshape(N, T)
            g = []
            for i, truck in enumerate(fleet):
                for t in range(T):
                    g.append(p[i,t] + beta[t] * truck['P_v2g'])
            return np.array(g)

        v2g = NonlinearConstraint(v2g_constraint,
                                  lb=np.zeros(N*T),
                                  ub=np.inf*np.ones(N*T))
        constraints.append(v2g)

    return constraints


###############################################
#  SOLVER WRAPPER
###############################################

def solve_fleet(fleet, cfg, prices, ems=None, use_v2g=False):
    """
    fleet: list of truck dicts
    cfg: dict of global params
    prices: array of price values per timestep
    """
    T = len(prices)
    N = len(fleet)

    # bounds per truck
    lb = []
    ub = []
    for truck in fleet:
        if use_v2g:
            lb.append(-truck['P_v2g'])
        else:
            lb.append(0.0)
        ub.append(truck['P_ch'])
    lb = np.array(lb * T)  # repeat for each timestep
    ub = np.array(ub * T)

    bounds = Bounds(lb, ub)

    # initial guess
    p0 = np.zeros(N*T)

    constraints = build_constraints(fleet, cfg, prices, T, ems=ems, use_v2g=use_v2g)

    def obj(p_flat):
        return objective(p_flat, fleet, cfg, prices, T)

    res = minimize(obj,
                   x0=p0,
                   method="SLSQP",
                   bounds=bounds,
                   constraints=constraints,
                   options={"maxiter": 2000, "ftol": 1e-6, "disp": False})

    p_opt = res.x.reshape(N, T)
    s_opt = soc_all(res.x, fleet, cfg, T)

    return res, p_opt, s_opt
