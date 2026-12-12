# Dynamic (optimal stopping) analysis: Fukushima Daiichi, decision point 2008

Hazard model: **memoryless (Poisson) hazard**

Central values: q1 = 0.075, q0 = 0.003, L = 40 trillion JPY; horizon T = 30 years; discount rate r = 0.02.

P(site-hitting hazard within the horizon | X) at t0: 0.075

Measures: Seawall per 2008 estimate (B = 0.15, e = 0.35); Power protection + watertightness (B = 0.05, e = 0.7)

## Thresholds at t = 0

p*: install the measure at t = 0 iff the belief p ≥ p* (given the other measures are in place). 'none' = never optimal at t = 0.

| measure | mu | dynamic p*(t=0) | static p* (now or never) |
|---|---|---|---|
| Seawall per 2008 estimate | 0 | 0.608 | 0.607 |
| Power protection + watertightness | 0 | 0.009 | 0.008 |
| Seawall per 2008 estimate | 0.1 | 0.729 | 0.607 |
| Power protection + watertightness | 0.1 | 0.022 | 0.008 |
| Seawall per 2008 estimate | 0.33 | 0.866 | 0.607 |
| Power protection + watertightness | 0.33 | 0.060 | 0.008 |
| Seawall per 2008 estimate | 1.0 | 0.949 | 0.607 |
| Power protection + watertightness | 1.0 | 0.154 | 0.008 |

## Policies and regrets at t = 0

| mu | p0 | optimal first action | V0 (optimal) | regret: do nothing | regret: static (prior) | regret: static (ignore X) |
|---|---|---|---|---|---|---|
| 0 | 0.2 | Power protection + watertightness | 0.210 | 0.322 | 0.000 | 0.000 |
| 0 | 0.5 | Power protection + watertightness | 0.408 | 0.785 | 0.000 | 0.000 |
| 0 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.561 | 1.292 | 0.000 | 0.045 |
| 0.1 | 0.2 | Power protection + watertightness | 0.202 | 0.330 | 0.008 | 0.008 |
| 0.1 | 0.5 | Power protection + watertightness | 0.388 | 0.804 | 0.019 | 0.019 |
| 0.1 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.561 | 1.292 | 0.000 | 0.045 |
| 0.33 | 0.2 | Power protection + watertightness | 0.196 | 0.336 | 0.014 | 0.014 |
| 0.33 | 0.5 | Power protection + watertightness | 0.373 | 0.819 | 0.034 | 0.034 |
| 0.33 | 0.8 | Power protection + watertightness | 0.551 | 1.302 | 0.011 | 0.055 |
| 1.0 | 0.2 | Power protection + watertightness | 0.193 | 0.339 | 0.017 | 0.017 |
| 1.0 | 0.5 | Power protection + watertightness | 0.366 | 0.826 | 0.042 | 0.042 |
| 1.0 | 0.8 | Power protection + watertightness | 0.539 | 1.314 | 0.022 | 0.067 |

## Simulation: X true, p0 = 0.5

Probability that each measure has been installed by year 2 under the optimal policy (construction time not modelled). 'truth' = the hazard model that actually generates events.

| mu | truth | Seawall per 2008 estimate | Power protection + watertightness |
|---|---|---|---|
| 0 | poisson | 0% | 100% |
| 0.1 | poisson | 19% | 100% |
| 0.33 | poisson | 55% | 100% |
| 1.0 | poisson | 100% | 100% |
