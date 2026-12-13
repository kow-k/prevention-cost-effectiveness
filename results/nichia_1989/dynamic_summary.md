# Dynamic (optimal stopping) analysis: Nichia blue LED (GaN), decision point 1989

Hazard model: **memoryless (Poisson) hazard**

Central values: q1 = 0.8, q0 = 0.005, L = 1200 100 million JPY (oku-en); horizon T = 20 years; discount rate r = 0.05.

P(site-hitting hazard within the horizon | X) at t0: 0.800

Measures: Full GaN programme (B = 30, e = 0.4)

## Thresholds at t = 0

p*: install the measure at t = 0 iff the belief p ≥ p* (given the other measures are in place). 'none' = never optimal at t = 0.

| measure | mu | dynamic p*(t=0) | static p* (now or never) |
|---|---|---|---|
| Full GaN programme | 0 | 0.102 | 0.101 |
| Full GaN programme | 0.2 | 0.202 | 0.101 |
| Full GaN programme | 0.5 | 0.323 | 0.101 |

## Policies and regrets at t = 0

| mu | p0 | optimal first action | V0 (optimal) | regret: do nothing | regret: static (prior) | regret: static (ignore X) |
|---|---|---|---|---|---|---|
| 0 | 0.05 | (none) | 39.106 | 0.000 | 0.000 | 0.000 |
| 0 | 0.15 | Full GaN programme | 95.678 | 13.785 | 0.000 | 13.785 |
| 0 | 0.3 | Full GaN programme | 159.000 | 56.000 | 0.000 | 56.000 |
| 0.2 | 0.05 | (none) | 32.085 | 7.021 | 7.021 | 7.021 |
| 0.2 | 0.15 | (none) | 88.400 | 21.063 | 7.278 | 21.063 |
| 0.2 | 0.3 | Full GaN programme | 159.000 | 56.000 | 0.000 | 56.000 |
| 0.5 | 0.05 | (none) | 29.441 | 9.665 | 9.665 | 9.665 |
| 0.5 | 0.15 | (none) | 80.470 | 28.994 | 15.208 | 28.994 |
| 0.5 | 0.3 | (none) | 157.013 | 57.987 | 1.987 | 57.987 |

## Simulation: X true, p0 = 0.15

Probability that each measure has been installed by year 2 under the optimal policy (construction time not modelled). 'truth' = the hazard model that actually generates events.

| mu | truth | Full GaN programme |
|---|---|---|
| 0 | poisson | 100% |
| 0.2 | poisson | 32% |
| 0.5 | poisson | 68% |
