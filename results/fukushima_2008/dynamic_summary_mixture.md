# Dynamic (optimal stopping) analysis: Fukushima Daiichi, decision point 2008

Hazard model: **hazard model uncertain (prior P(renewal | X) = 0.5)**

Central values: q1 = 0.075, q0 = 0.003, L = 40 trillion JPY; horizon T = 30 years; discount rate r = 0.02.

Renewal: mean recurrence 800 yr, aperiodicity 0.24, elapsed 1139 yr, site fraction 0.5.

P(site-hitting hazard within the horizon | X) at t0: 0.092

Measures: Seawall per 2008 estimate (B = 0.15, e = 0.35); Power protection + watertightness (B = 0.05, e = 0.7)

## Thresholds at t = 0

p*: install the measure at t = 0 iff the belief p ≥ p* (given the other measures are in place). 'none' = never optimal at t = 0.

| measure | mu | dynamic p*(t=0) | static p* (now or never) |
|---|---|---|---|
| Seawall per 2008 estimate | 0 | 0.492 | 0.492 |
| Power protection + watertightness | 0 | 0.007 | 0.007 |
| Seawall per 2008 estimate | 0.1 | 0.655 | 0.492 |
| Power protection + watertightness | 0.1 | 0.018 | 0.007 |
| Seawall per 2008 estimate | 0.33 | 0.830 | 0.492 |
| Power protection + watertightness | 0.33 | 0.049 | 0.007 |
| Seawall per 2008 estimate | 1.0 | 0.934 | 0.492 |
| Power protection + watertightness | 1.0 | 0.129 | 0.007 |

## Policies and regrets at t = 0

| mu | p0 | optimal first action | V0 (optimal) | regret: do nothing | regret: static (prior) | regret: static (ignore X) |
|---|---|---|---|---|---|---|
| 0 | 0.2 | Power protection + watertightness | 0.240 | 0.394 | 0.000 | 0.000 |
| 0 | 0.5 | Seawall per 2008 estimate + Power protection + watertightness | 0.483 | 0.967 | 0.000 | 0.002 |
| 0 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.642 | 1.623 | 0.000 | 0.088 |
| 0.1 | 0.2 | Power protection + watertightness | 0.226 | 0.408 | 0.014 | 0.014 |
| 0.1 | 0.5 | Power protection + watertightness | 0.450 | 1.000 | 0.033 | 0.035 |
| 0.1 | 0.8 | Seawall per 2008 estimate + Power protection + watertightness | 0.642 | 1.623 | 0.000 | 0.088 |
| 0.33 | 0.2 | Power protection + watertightness | 0.217 | 0.417 | 0.023 | 0.023 |
| 0.33 | 0.5 | Power protection + watertightness | 0.427 | 1.023 | 0.056 | 0.058 |
| 0.33 | 0.8 | Power protection + watertightness | 0.637 | 1.628 | 0.005 | 0.093 |
| 1.0 | 0.2 | Power protection + watertightness | 0.213 | 0.421 | 0.027 | 0.027 |
| 1.0 | 0.5 | Power protection + watertightness | 0.417 | 1.032 | 0.065 | 0.067 |
| 1.0 | 0.8 | Power protection + watertightness | 0.621 | 1.643 | 0.020 | 0.108 |

## Simulation: X true, p0 = 0.5

Probability that each measure has been installed by year 2 under the optimal policy (construction time not modelled). 'truth' = the hazard model that actually generates events.

| mu | truth | Seawall per 2008 estimate | Power protection + watertightness |
|---|---|---|---|
| 0 | poisson | 100% | 100% |
| 0 | renewal | 100% | 100% |
| 0.1 | poisson | 19% | 100% |
| 0.1 | renewal | 19% | 100% |
| 0.33 | poisson | 55% | 100% |
| 0.33 | renewal | 55% | 100% |
| 1.0 | poisson | 100% | 100% |
| 1.0 | renewal | 100% | 100% |
