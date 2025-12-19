# EV Fleet Smart Charging & V2G Optimization

This project provides a complete optimization framework for electric truck depot charging. It minimizes energy cost while respecting real-world physical, economic, and operational constraints.

---

## 📌 Key Capabilities

- Optimal charging schedule for individual trucks
- Fleet-wide charging under shared grid limits
- Support for heterogeneous trucks (different SoC, chargers, schedules)
- Non-linear CC–CV charging curve modeling
- Time-varying electricity price input
- EMS willingness-to-pay throttling
- Vehicle-to-Grid (V2G) bidirectional power flow
- Data-driven via a single CSV fleet file

---

## ⚡ Core Idea

We determine **when and how fast to charge** each vehicle such that:

- required state of charge (SoC) is achieved before departure
- the depot grid connection (e.g., 300 kW) is never exceeded
- electricity costs are minimized
- optional EMS logic avoids expensive hours
- optional V2G enables arbitrage in profitable windows

All trucks share the same depot but may differ in:

- arrival time
- departure time
- SoC targets
- minimum reserves
- charger power
- V2G limits

---

## 🔋 Battery & Charging Model

### State of Charge Dynamics

For truck \( i \) and timestep \( t \):

\[
s_{i,t+1} = s_{i,t} +
\begin{cases}
\eta_\text{ch} \cdot \frac{P_{i,t} \Delta t}{E_\text{batt}}, & P_{i,t} \ge 0 \\
\eta_\text{dis} \cdot \frac{P_{i,t} \Delta t}{E_\text{batt}}, & P_{i,t} < 0
\end{cases}
\]

### Non-linear CC–CV charging curve

Charging power decreases with SoC:

\[
P_\max(s) = P_\text{min} + \frac{P_\text{plateau} - P_\text{min}}{1 + e^{k(s - s_\text{mid})}}
\]

This captures:

- constant-current phase
- constant-voltage taper near high SoC
- negligible charging at 100%

---

## 🧠 Optimization Problem

### Decision variable

\[
P_{i,t} \quad \text{charging (+) or discharging (−)}
\]

### Objective

\[
\min \sum_{t=1}^{T} \pi_t \cdot \Delta t \cdot \left( \sum_{i=1}^{N} P_{i,t} \right)
\]

### Constraints

- SoC dynamics
- SoC bounds \([s_\text{min}, 1]\)
- final SoC target per truck
- CC–CV charging limit \( P_{i,t} \le P_\max(s_{i,t}) \)
- depot grid constraint:
  \[
  \sum_{i} P_{i,t} \le P_\text{grid,max}
  \]
- availability windows
- EMS:
  \[
  P_{i,t} = 0 \quad \text{if } \pi_t > \pi_\text{wtp}
  \]
- V2G:
  \[
  P_{i,t} \ge -P_{v2g,i}
  \]

Solved via `scipy.optimize.minimize` (SLSQP).

---

## 📁 Input Data — `fleet.csv`

One row per truck:

```csv
truck_id,soc_init,soc_target,soc_min,P_ch,P_v2g,arrival_hour,departure_hour
1,0.10,0.90,0.10,300,150,18.0,32.0
2,0.20,0.95,0.12,250,150,19.0,31.5
3,0.30,0.85,0.15,200,100,20.0,33.0
