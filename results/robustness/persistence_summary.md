# Abuse-persistence sweep (20 seeds, time-only T1–T4, gamma = 0.65, history-aware Mondrian)

rho = 1: default generator (abuse tied to account archetype); rho = 0: labels independent of account (same prevalence and abuse-type mix). Mean ± 95% t-CI across seeds; Δ are paired S1g − S1 (graph/history features added to base).

| rho | prevalence | S1 PR-AUC | S1g PR-AUC | Δ PR-AUC (pts) | Δ recall at conformal point (pts) | Δ net $/10k | S1g honest FPR (pooled) |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.116 | 0.4333 ± 0.0075 | 0.4328 ± 0.0083 | -0.05 ± 0.23 | -0.26 ± 0.38 | -275 ± 404 | 1495/404794 = 0.369% [0.351, 0.388] |
| 0.25 | 0.117 | 0.4399 ± 0.0067 | 0.4444 ± 0.0072 | 0.45 ± 0.22 | -0.08 ± 0.34 | -110 ± 382 | 1424/404342 = 0.352% [0.334, 0.371] |
| 0.5 | 0.119 | 0.4568 ± 0.0053 | 0.4739 ± 0.0065 | 1.71 ± 0.24 | 1.44 ± 0.49 | 778 ± 398 | 1600/403294 = 0.397% [0.378, 0.417] |
| 0.75 | 0.121 | 0.4808 ± 0.0066 | 0.5336 ± 0.0063 | 5.28 ± 0.30 | 3.01 ± 0.66 | 4138 ± 379 | 1638/402284 = 0.407% [0.388, 0.427] |
| 1.0 | 0.122 | 0.5118 ± 0.0086 | 0.6214 ± 0.0066 | 10.95 ± 0.55 | 4.76 ± 0.63 | 8677 ± 715 | 1753/401339 = 0.437% [0.417, 0.458] |
