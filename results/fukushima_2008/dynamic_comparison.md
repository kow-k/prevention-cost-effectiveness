# Hazard-model comparison: Fukushima Daiichi, decision point 2008

poisson = memoryless; renewal = quasi-periodic (BPT); mixture = model uncertain, learnt over time.

## P(site-hitting hazard within the horizon | X) at t0

| poisson | renewal | mixture |
|---|---|---|
| 0.075 | 0.109 | 0.092 |

## Dynamic thresholds p* at t = 0 (given the other measure is in place)

**Seawall per 2008 estimate**

| mu | poisson | renewal | mixture |
|---|---|---|---|
| 0 | 0.608 | 0.414 | 0.492 |
| 0.1 | 0.729 | 0.597 | 0.655 |
| 0.33 | 0.866 | 0.796 | 0.830 |
| 1.0 | 0.949 | 0.919 | 0.934 |
| static | 0.607 | 0.414 | 0.492 |

**Power protection + watertightness**

| mu | poisson | renewal | mixture |
|---|---|---|---|
| 0 | 0.009 | 0.006 | 0.007 |
| 0.1 | 0.022 | 0.015 | 0.018 |
| 0.33 | 0.060 | 0.042 | 0.049 |
| 1.0 | 0.154 | 0.111 | 0.129 |
| static | 0.008 | 0.006 | 0.007 |

Installed immediately from nothing at every belief p (all mu):

- Seawall per 2008 estimate: poisson = no, renewal = no, mixture = no
- Power protection + watertightness: poisson = yes, renewal = yes, mixture = yes

## Regret of doing nothing (optimal policy as benchmark)

| mu | p0 | poisson | renewal | mixture |
|---|---|---|---|---|
| 0 | 0.2 | 0.322 | 0.466 | 0.394 |
| 0 | 0.5 | 0.785 | 1.174 | 0.967 |
| 0 | 0.8 | 1.292 | 1.954 | 1.623 |
| 0.1 | 0.2 | 0.330 | 0.487 | 0.408 |
| 0.1 | 0.5 | 0.804 | 1.197 | 1.000 |
| 0.1 | 0.8 | 1.292 | 1.954 | 1.623 |
| 0.33 | 0.2 | 0.336 | 0.499 | 0.417 |
| 0.33 | 0.5 | 0.819 | 1.226 | 1.023 |
| 0.33 | 0.8 | 1.302 | 1.954 | 1.628 |
| 1.0 | 0.2 | 0.339 | 0.504 | 0.421 |
| 1.0 | 0.5 | 0.826 | 1.238 | 1.032 |
| 1.0 | 0.8 | 1.314 | 1.973 | 1.643 |

## Simulation: P(installed by year 2), X true, p0 = 0.5

**Seawall per 2008 estimate**

| mu | poisson (truth: poisson) | renewal (truth: renewal) | mixture (truth: poisson) | mixture (truth: renewal) |
|---|---|---|---|---|
| 0 | 0% | 100% | 100% | 100% |
| 0.1 | 19% | 19% | 19% | 19% |
| 0.33 | 55% | 55% | 55% | 55% |
| 1.0 | 100% | 100% | 100% | 100% |

**Power protection + watertightness**

| mu | poisson (truth: poisson) | renewal (truth: renewal) | mixture (truth: poisson) | mixture (truth: renewal) |
|---|---|---|---|---|
| 0 | 100% | 100% | 100% | 100% |
| 0.1 | 100% | 100% | 100% | 100% |
| 0.33 | 100% | 100% | 100% | 100% |
| 1.0 | 100% | 100% | 100% | 100% |


## Sensitivity of the renewal model

Threshold p* at t = 0 for **Seawall per 2008 estimate** (given the other measures), and the regret of doing nothing at p0 = 0.5.

| renewal parameters | P(hazard in horizon \| X) | p*, mu=0 | p*, mu=0.33 | regret do-nothing, mu=0 | regret do-nothing, mu=0.33 |
|---|---|---|---|---|---|
| central | 0.109 | 0.414 | 0.796 | 1.174 | 1.226 |
| mean_recurrence = 600 | 0.167 | 0.266 | 0.694 | 1.903 | 1.942 |
| mean_recurrence = 1100 | 0.054 | 0.867 | 0.926 | 0.554 | 0.559 |
| aperiodicity = 0.5 | 0.040 | none | none | 0.413 | 0.413 |
| site_fraction = 0.25 | 0.056 | 0.830 | 0.916 | 0.578 | 0.586 |
| site_fraction = 1.0 | 0.206 | 0.214 | 0.638 | 2.385 | 2.415 |
