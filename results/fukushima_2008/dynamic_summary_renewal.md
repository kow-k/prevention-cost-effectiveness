# Dynamic (optimal stopping) analysis: Fukushima Daiichi, decision point 2008

Hazard model: **quasi-periodic (BPT renewal) hazard**

Central values: q1 = 0.075, q0 = 0.003, L = 40 trillion JPY; horizon T = 30 years; discount rate r = 0.02.

Renewal: mean recurrence 800 yr, aperiodicity 0.24, elapsed 1139 yr, site fraction 0.5.

P(site-hitting hazard within the horizon | X) at t0: 0.109

Measures: Seawall per 2008 estimate (B = 0.15, e = 0.35); Power protection + watertightness (B = 0.05, e = 0.7)

## Thresholds at t = 0

p*: install the measure at t = 0 iff the belief p ≥ p* (given the other measures are in place). 'none' = never optimal at t = 0.

| measure | mu | dynamic p*(t=0) | static p* (now or never) |
|---|---|---|---|
| Seawall per 2008 estimate | 0 | 0.414 | 0.414 |
| Power protection + watertightness | 0 | 0.006 | 0.006 |
| Seawall per 2008 estimate | 0.1 | 0.597 | 0.414 |
| Power protection + watertightness | 0.1 | 0.015 | 0.006 |
| Seawall per 2008 estimate | 0.33 | 0.796 | 0.414 |
| Power protection + watertightness | 0.33 | 0.042 | 0.006 |
| Seawall per 2008 estimate | 1.0 | 0.919 | 0.414 |
| Power protection + watertightness | 1.0 | 0.111 | 0.006 |

## Policies and regrets at t = 0

| mu | p0 | optimal first action | V0 (optimal) | regret: do nothing | regret: static (prior) | regret: static (ignore X) |
|---|---|---|---|---|---|---|
| 0 | 0.2 | Power protection + watertightness | 0.271 | 0.466 | 0.000 | 0.000 |
| 0 | 0.5 | Seawall per 2008 estimate + Power protection + watertightness | 0.533 | 1.174 | 0.000 | 0.029 |
| 0 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.722 | 1.954 | 0.000 | 0.131 |
| 0.1 | 0.2 | Power protection + watertightness | 0.250 | 0.487 | 0.021 | 0.021 |
| 0.1 | 0.5 | Power protection + watertightness | 0.510 | 1.197 | 0.023 | 0.052 |
| 0.1 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.722 | 1.954 | 0.000 | 0.131 |
| 0.33 | 0.2 | Power protection + watertightness | 0.239 | 0.499 | 0.033 | 0.033 |
| 0.33 | 0.5 | Power protection + watertightness | 0.481 | 1.226 | 0.052 | 0.081 |
| 0.33 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.722 | 1.954 | 0.000 | 0.131 |
| 1.0 | 0.2 | Power protection + watertightness | 0.234 | 0.504 | 0.037 | 0.037 |
| 1.0 | 0.5 | Power protection + watertightness | 0.469 | 1.238 | 0.064 | 0.093 |
| 1.0 | 0.8 | Power protection + watertightness | 0.704 | 1.973 | 0.018 | 0.149 |

## Simulation: X true, p0 = 0.5

Probability that each measure has been installed by year 2 under the optimal policy (construction time not modelled). 'truth' = the hazard model that actually generates events.

| mu | truth | Seawall per 2008 estimate | Power protection + watertightness |
|---|---|---|---|
| 0 | renewal | 100% | 100% |
| 0.1 | renewal | 19% | 100% |
| 0.33 | renewal | 55% | 100% |
| 1.0 | renewal | 100% | 100% |
