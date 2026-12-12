# Fukushima Daiichi, decision point 2008

N = 200000, seed = 0, units: trillion JPY

| measure | act if ignore | act if prior | benefit/cost (median) | Omega median | Omega mean | Omega p10–p90 | P(Omega>0) | inaction regret (median) | realized saving (median) |
|---|---|---|---|---|---|---|---|---|---|
| Seawall per 2008 estimate | 13% | 93% | 3.6 | 0.35 | 0.47 | 0.00–1.07 | 87% | 0.47 | 15.9 |
| Power protection + watertightness | 78% | 100% | 24.9 | 0.00 | 0.23 | 0.00–0.95 | 22% | 1.20 | 35.0 |
| Both | 27% | 100% | 6.3 | 0.76 | 0.90 | 0.00–2.05 | 73% | 1.17 | 37.5 |

## Robust sweep over p in [0.2, 0.8] (central values for other parameters)

| measure | Omega min | Omega max | blameworthy (max-min) | inaction regret min | inaction regret max |
|---|---|---|---|---|---|
| Seawall per 2008 estimate | 0.18 | 0.72 | yes | 0.18 | 0.72 |
| Power protection + watertightness | 0.00 | 0.00 | no | 0.44 | 1.65 |
| Both | 0.41 | 1.64 | yes | 0.41 | 1.64 |
