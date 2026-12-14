# RETRACE robustness: 20 generator seeds (0–19), alpha = 0.005

Operating point and manual-hold gating: **history-aware Mondrian {apparel, general} x {has prior order, first order}**.

Continuous metrics: mean ± 95% t-CI half-width across seeds (paired per-seed for Δ). Rates: pooled k/n with exact Clopper–Pearson 95% CI. Δ PR-AUC and Δ recall in percentage points.

## Split sizes (gamma = 0.65, mean across seeds)

| split | train | cal | test | test honest | test abuse | test returning customers | cal honest | cal honest apparel |
|---|---|---|---|---|---|---|---|---|
| T1 | 4154 | 2948 | 4607 | 4120 | 487 | 1920 (42%) | 2668 | 927 |
| T2 | 8184 | 3526 | 5372 | 4705 | 667 | 2998 (56%) | 3148 | 1092 |
| T3 | 12985 | 4097 | 6141 | 5344 | 796 | 3899 (63%) | 3585 | 1251 |
| T4 | 18541 | 4681 | 6777 | 5898 | 880 | 4736 (70%) | 4076 | 1409 |
| W1 | 4154 | 1481 | 1816 | 1628 | 188 | 0 (0%) | 1346 | 468 |
| W2 | 8184 | 1233 | 1615 | 1429 | 186 | 0 (0%) | 1109 | 378 |
| W3 | 12985 | 1114 | 1531 | 1350 | 182 | 0 (0%) | 986 | 340 |
| W4 | 18541 | 1062 | 1359 | 1202 | 157 | 0 (0%) | 938 | 329 |
| orig | 19500 | 989 | 1144 | 1014 | 130 | 0 (0%) | 875 | 306 |

## Ablation (gamma = 0.65)

PR-AUC:

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S1_base | 0.5118 ± 0.0086 | 0.4604 ± 0.0101 | 0.5118 ± 0.0262 | 0.3434 ± 0.0138 | 0.5133 ± 0.0152 | 0.5745 ± 0.0093 | 0.6160 ± 0.0086 |
| S2_logistics | 0.5256 ± 0.0088 | 0.4746 ± 0.0100 | 0.5317 ± 0.0260 | 0.3603 ± 0.0167 | 0.5253 ± 0.0143 | 0.5870 ± 0.0099 | 0.6298 ± 0.0075 |
| S3_session_text | 0.5324 ± 0.0093 | 0.4803 ± 0.0112 | 0.5363 ± 0.0255 | 0.3681 ± 0.0149 | 0.5335 ± 0.0138 | 0.5937 ± 0.0115 | 0.6344 ± 0.0082 |
| S4_graph_seq | 0.6356 ± 0.0067 | 0.4902 ± 0.0093 | 0.5307 ± 0.0236 | 0.5108 ± 0.0146 | 0.6108 ± 0.0122 | 0.6889 ± 0.0090 | 0.7319 ± 0.0073 |
| S5_full | 0.6360 ± 0.0072 | 0.4908 ± 0.0089 | 0.5335 ± 0.0224 | 0.5150 ± 0.0156 | 0.6083 ± 0.0130 | 0.6896 ± 0.0094 | 0.7312 ± 0.0071 |
| S1g_base_plus_graph | 0.6214 ± 0.0066 | 0.4771 ± 0.0092 | 0.5238 ± 0.0205 | 0.4915 ± 0.0140 | 0.5972 ± 0.0124 | 0.6762 ± 0.0083 | 0.7205 ± 0.0071 |

Δ PR-AUC (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | 1.38 ± 0.24 | 1.42 ± 0.49 | 1.99 ± 0.84 | 1.69 ± 0.61 | 1.19 ± 0.49 | 1.24 ± 0.38 | 1.38 ± 0.30 |
| S3_session_text − S2_logistics | 0.69 ± 0.26 | 0.57 ± 0.37 | 0.46 ± 0.87 | 0.78 ± 0.68 | 0.82 ± 0.46 | 0.68 ± 0.42 | 0.46 ± 0.31 |
| S4_graph_seq − S3_session_text | 10.32 ± 0.55 | 0.98 ± 0.64 | -0.56 ± 1.23 | 14.27 ± 1.16 | 7.73 ± 0.84 | 9.52 ± 0.59 | 9.75 ± 0.64 |
| S5_full − S4_graph_seq | 0.04 ± 0.14 | 0.06 ± 0.25 | 0.27 ± 0.68 | 0.42 ± 0.43 | -0.25 ± 0.26 | 0.07 ± 0.24 | -0.07 ± 0.19 |
| S1g_base_plus_graph − S1_base | 10.95 ± 0.55 | 1.67 ± 0.66 | 1.20 ± 1.17 | 14.81 ± 1.31 | 8.38 ± 1.04 | 10.17 ± 0.58 | 10.45 ± 0.59 |
| S5_full − S1_base | 12.42 ± 0.52 | 3.04 ± 0.76 | 2.16 ± 1.50 | 17.15 ± 1.52 | 9.50 ± 0.96 | 11.51 ± 0.41 | 11.52 ± 0.64 |

Δ recall at Mondrian conformal operating point (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.76 ± 0.34 | -0.94 ± 0.67 | -0.83 ± 1.10 | -0.33 ± 0.84 | -1.43 ± 0.71 | -0.89 ± 0.86 | -0.40 ± 0.66 |
| S3_session_text − S2_logistics | -0.41 ± 0.40 | -0.70 ± 0.58 | 0.79 ± 1.12 | -0.12 ± 0.61 | -1.17 ± 1.05 | -0.91 ± 0.78 | 0.55 ± 0.97 |
| S4_graph_seq − S3_session_text | 5.93 ± 0.76 | 1.65 ± 0.85 | 0.45 ± 1.41 | 7.40 ± 1.58 | 5.60 ± 1.10 | 5.20 ± 1.45 | 5.54 ± 1.31 |
| S5_full − S4_graph_seq | -0.57 ± 0.48 | 0.06 ± 0.67 | 0.60 ± 1.30 | -0.65 ± 1.14 | -1.31 ± 0.91 | -0.41 ± 0.69 | 0.08 ± 0.62 |
| S1g_base_plus_graph − S1_base | 4.76 ± 0.63 | 1.06 ± 1.08 | 1.38 ± 1.31 | 6.16 ± 1.78 | 3.28 ± 1.49 | 3.97 ± 1.36 | 5.61 ± 1.14 |
| S5_full − S1_base | 4.19 ± 0.85 | 0.07 ± 1.01 | 1.01 ± 1.65 | 6.29 ± 1.54 | 1.69 ± 1.78 | 2.99 ± 1.71 | 5.77 ± 1.11 |

Δ net $/10k, LTV+conformal policy:

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | 616 ± 354 | 391 ± 654 | 1002 ± 1244 | -606 ± 668 | 949 ± 958 | 1015 ± 632 | 1105 ± 478 |
| S3_session_text − S2_logistics | -173 ± 350 | -564 ± 710 | 1026 ± 1260 | -1610 ± 1087 | 197 ± 744 | 166 ± 649 | 553 ± 660 |
| S4_graph_seq − S3_session_text | 8646 ± 655 | -18 ± 841 | -1083 ± 1231 | 12121 ± 1071 | 4431 ± 1665 | 8609 ± 968 | 9422 ± 742 |
| S5_full − S4_graph_seq | -177 ± 244 | 102 ± 471 | 642 ± 1214 | 19 ± 485 | -547 ± 702 | -215 ± 497 | 36 ± 524 |
| S1g_base_plus_graph − S1_base | 8677 ± 715 | -13 ± 940 | 726 ± 1159 | 10853 ± 1480 | 4994 ± 1441 | 8932 ± 950 | 9928 ± 676 |
| S5_full − S1_base | 8912 ± 754 | -89 ± 995 | 1588 ± 1687 | 9924 ± 1640 | 5031 ± 1646 | 9575 ± 999 | 11116 ± 797 |

Recall at Mondrian conformal operating point (pooled):

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S1_base | 14714/56603 = 26.00% [25.63, 26.36] | 2938/14263 = 20.60% [19.94, 21.27] | 645/2606 = 24.75% [23.10, 26.45] |
| S4_graph_seq | 17345/56603 = 30.64% [30.26, 31.02] | 2941/14263 = 20.62% [19.96, 21.29] | 656/2606 = 25.17% [23.52, 26.89] |
| S5_full | 17055/56603 = 30.13% [29.75, 30.51] | 2952/14263 = 20.70% [20.03, 21.37] | 671/2606 = 25.75% [24.08, 27.47] |
| S1g_base_plus_graph | 17379/56603 = 30.70% [30.32, 31.09] | 3093/14263 = 21.69% [21.01, 22.37] | 681/2606 = 26.13% [24.45, 27.86] |

## Ablation (gamma = 0.0 — PLACEBO: telemetry is pure noise)

PR-AUC:

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S1_base | 0.5118 ± 0.0086 | 0.4604 ± 0.0101 | 0.5118 ± 0.0262 | 0.3434 ± 0.0138 | 0.5133 ± 0.0152 | 0.5745 ± 0.0093 | 0.6160 ± 0.0086 |
| S2_logistics | 0.5071 ± 0.0083 | 0.4535 ± 0.0096 | 0.5044 ± 0.0254 | 0.3328 ± 0.0140 | 0.5098 ± 0.0134 | 0.5717 ± 0.0097 | 0.6140 ± 0.0081 |
| S3_session_text | 0.5029 ± 0.0088 | 0.4492 ± 0.0092 | 0.5032 ± 0.0263 | 0.3271 ± 0.0163 | 0.5018 ± 0.0150 | 0.5694 ± 0.0105 | 0.6131 ± 0.0081 |
| S4_graph_seq | 0.6180 ± 0.0067 | 0.4614 ± 0.0093 | 0.5114 ± 0.0232 | 0.4899 ± 0.0173 | 0.5868 ± 0.0126 | 0.6731 ± 0.0085 | 0.7220 ± 0.0066 |
| S5_full | 0.6166 ± 0.0067 | 0.4624 ± 0.0086 | 0.5074 ± 0.0249 | 0.4849 ± 0.0171 | 0.5855 ± 0.0111 | 0.6737 ± 0.0090 | 0.7224 ± 0.0073 |
| S1g_base_plus_graph | 0.6232 ± 0.0066 | 0.4726 ± 0.0094 | 0.5176 ± 0.0234 | 0.4933 ± 0.0156 | 0.5945 ± 0.0123 | 0.6785 ± 0.0075 | 0.7266 ± 0.0063 |

Δ PR-AUC (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.47 ± 0.13 | -0.68 ± 0.23 | -0.74 ± 0.44 | -1.06 ± 0.49 | -0.35 ± 0.50 | -0.28 ± 0.31 | -0.20 ± 0.19 |
| S3_session_text − S2_logistics | -0.42 ± 0.19 | -0.44 ± 0.23 | -0.11 ± 0.50 | -0.57 ± 0.63 | -0.81 ± 0.54 | -0.23 ± 0.33 | -0.09 ± 0.27 |
| S4_graph_seq − S3_session_text | 11.51 ± 0.58 | 1.22 ± 0.64 | 0.82 ± 1.31 | 16.28 ± 1.59 | 8.50 ± 1.11 | 10.37 ± 0.61 | 10.89 ± 0.59 |
| S5_full − S4_graph_seq | -0.13 ± 0.14 | 0.09 ± 0.31 | -0.40 ± 0.51 | -0.50 ± 0.29 | -0.13 ± 0.40 | 0.06 ± 0.23 | 0.04 ± 0.18 |
| S1g_base_plus_graph − S1_base | 11.14 ± 0.60 | 1.22 ± 0.64 | 0.58 ± 1.15 | 14.99 ± 1.56 | 8.12 ± 0.95 | 10.40 ± 0.56 | 11.06 ± 0.53 |
| S5_full − S1_base | 10.48 ± 0.62 | 0.20 ± 0.75 | -0.44 ± 1.16 | 14.15 ± 1.77 | 7.21 ± 1.01 | 9.92 ± 0.58 | 10.64 ± 0.56 |

Δ recall at Mondrian conformal operating point (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.19 ± 0.26 | -0.70 ± 0.49 | -0.41 ± 0.66 | 0.00 ± 0.62 | -0.13 ± 0.66 | -0.57 ± 0.55 | -0.06 ± 0.46 |
| S3_session_text − S2_logistics | -0.56 ± 0.38 | -0.48 ± 0.70 | -0.00 ± 0.82 | -0.46 ± 0.64 | -0.63 ± 0.95 | -0.75 ± 0.67 | -0.40 ± 0.70 |
| S4_graph_seq − S3_session_text | 4.34 ± 0.80 | 1.81 ± 0.81 | 0.57 ± 1.83 | 5.55 ± 1.73 | 2.08 ± 1.57 | 4.24 ± 1.49 | 5.49 ± 0.92 |
| S5_full − S4_graph_seq | -0.02 ± 0.48 | -0.08 ± 0.61 | 0.17 ± 1.16 | 0.58 ± 0.96 | -0.47 ± 1.07 | -0.37 ± 0.98 | 0.19 ± 0.49 |
| S1g_base_plus_graph − S1_base | 4.48 ± 0.77 | 1.69 ± 0.98 | 1.60 ± 1.50 | 6.37 ± 2.15 | 2.64 ± 1.42 | 3.61 ± 1.59 | 5.29 ± 0.85 |
| S5_full − S1_base | 3.57 ± 0.68 | 0.56 ± 0.94 | 0.33 ± 1.95 | 5.67 ± 1.70 | 0.84 ± 1.42 | 2.54 ± 1.68 | 5.21 ± 0.91 |

Δ net $/10k, LTV+conformal policy:

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -730 ± 413 | -1018 ± 498 | -1001 ± 907 | -2769 ± 1083 | 130 ± 1052 | -44 ± 499 | -237 ± 308 |
| S3_session_text − S2_logistics | -981 ± 365 | -1025 ± 558 | -582 ± 852 | -2508 ± 1103 | -996 ± 848 | -242 ± 516 | -179 ± 313 |
| S4_graph_seq − S3_session_text | 9302 ± 920 | 181 ± 962 | 936 ± 1079 | 13729 ± 2578 | 4108 ± 1740 | 8722 ± 730 | 10648 ± 529 |
| S5_full − S4_graph_seq | -208 ± 291 | -473 ± 515 | 640 ± 670 | -667 ± 592 | -256 ± 754 | -258 ± 503 | 349 ± 300 |
| S1g_base_plus_graph − S1_base | 8633 ± 819 | -268 ± 905 | 311 ± 1172 | 10560 ± 2118 | 4078 ± 1323 | 9127 ± 886 | 10768 ± 530 |
| S5_full − S1_base | 7383 ± 883 | -2334 ± 936 | -7 ± 1157 | 7785 ± 2173 | 2987 ± 1681 | 8179 ± 885 | 10582 ± 635 |

Recall at Mondrian conformal operating point (pooled):

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S1_base | 14701/56603 = 25.97% [25.61, 26.34] | 2932/14263 = 20.56% [19.90, 21.23] | 640/2606 = 24.56% [22.92, 26.26] |
| S4_graph_seq | 16716/56603 = 29.53% [29.16, 29.91] | 3026/14263 = 21.22% [20.55, 21.90] | 644/2606 = 24.71% [23.07, 26.42] |
| S5_full | 16694/56603 = 29.49% [29.12, 29.87] | 3018/14263 = 21.16% [20.49, 21.84] | 650/2606 = 24.94% [23.29, 26.65] |
| S1g_base_plus_graph | 17186/56603 = 30.36% [29.98, 30.74] | 3183/14263 = 22.32% [21.64, 23.01] | 680/2606 = 26.09% [24.42, 27.83] |

## Returning customers vs new accounts (time-only T1–T4, gamma = 0.65)

| stage | subpopulation | PR-AUC | controller | recall at conformal point (pooled) | honest FPR (pooled) | runs>α |
|---|---|---|---|---|---|---|
| S1_base | returning | 0.4852 ± 0.0093 | apparel2 | 8504/31502 = 27.00% [26.51, 27.49] | 1009/239562 = 0.421% [0.396, 0.448] | 23/80 |
| S1_base | returning | 0.4852 ± 0.0093 | history | 8395/31502 = 26.65% [26.16, 27.14] | 933/239562 = 0.389% [0.365, 0.415] | 18/80 |
| S1_base | new | 0.5418 ± 0.0098 | apparel2 | 6823/25101 = 27.18% [26.63, 27.74] | 723/161777 = 0.447% [0.415, 0.481] | 28/80 |
| S1_base | new | 0.5418 ± 0.0098 | history | 6319/25101 = 25.17% [24.64, 25.72] | 559/161777 = 0.346% [0.318, 0.375] | 16/80 |
| S4_graph_seq | returning | 0.6398 ± 0.0077 | apparel2 | 10332/31502 = 32.80% [32.28, 33.32] | 1292/239562 = 0.539% [0.510, 0.569] | 42/80 |
| S4_graph_seq | returning | 0.6398 ± 0.0077 | history | 9913/31502 = 31.47% [30.96, 31.98] | 1081/239562 = 0.451% [0.425, 0.479] | 28/80 |
| S4_graph_seq | new | 0.6283 ± 0.0087 | apparel2 | 7991/25101 = 31.84% [31.26, 32.42] | 779/161777 = 0.482% [0.448, 0.516] | 34/80 |
| S4_graph_seq | new | 0.6283 ± 0.0087 | history | 7432/25101 = 29.61% [29.04, 30.18] | 717/161777 = 0.443% [0.411, 0.477] | 29/80 |
| S5_full | returning | 0.6414 ± 0.0082 | apparel2 | 10165/31502 = 32.27% [31.75, 32.79] | 1228/239562 = 0.513% [0.484, 0.542] | 38/80 |
| S5_full | returning | 0.6414 ± 0.0082 | history | 9770/31502 = 31.01% [30.50, 31.53] | 1019/239562 = 0.425% [0.400, 0.452] | 23/80 |
| S5_full | new | 0.6280 ± 0.0091 | apparel2 | 7825/25101 = 31.17% [30.60, 31.75] | 760/161777 = 0.470% [0.437, 0.504] | 30/80 |
| S5_full | new | 0.6280 ± 0.0091 | history | 7285/25101 = 29.02% [28.46, 29.59] | 686/161777 = 0.424% [0.393, 0.457] | 23/80 |

Δ PR-AUC S5 − S1 on returning: 15.62 ± 0.81 pts

Δ PR-AUC S5 − S1 on new: 8.62 ± 0.64 pts

## Signal-strength sensitivity

| gamma | protocol | S5 PR-AUC | Δ PR-AUC S5−S1 | Δ PR-AUC S5−S4 (telemetry beyond graph) | Δ recall@conformal S5−S1 | Δ net $/10k S5−S1 |
|---|---|---|---|---|---|---|
| 0.0 | time-only T1–T4 (PRIMARY) | 0.6166 ± 0.0067 | 10.48 ± 0.62 | -0.66 ± 0.16 | 3.57 ± 0.68 | 7383 ± 883 |
| 0.0 | entity-disjoint W1–W4 (cold start) | 0.4624 ± 0.0086 | 0.20 ± 0.75 | -1.02 ± 0.30 | 0.56 ± 0.94 | -2334 ± 936 |
| 0.35 | time-only T1–T4 (PRIMARY) | 0.6222 ± 0.0065 | 11.03 ± 0.53 | -0.19 ± 0.15 | 3.99 ± 0.75 | 7632 ± 773 |
| 0.35 | entity-disjoint W1–W4 (cold start) | 0.4695 ± 0.0082 | 0.92 ± 0.59 | -0.66 ± 0.39 | 0.20 ± 0.78 | -2238 ± 762 |
| 0.65 | time-only T1–T4 (PRIMARY) | 0.6360 ± 0.0072 | 12.42 ± 0.52 | 1.47 ± 0.27 | 4.19 ± 0.85 | 8912 ± 754 |
| 0.65 | entity-disjoint W1–W4 (cold start) | 0.4908 ± 0.0089 | 3.04 ± 0.76 | 1.36 ± 0.50 | 0.07 ± 1.01 | -89 ± 995 |
| 1.0 | time-only T1–T4 (PRIMARY) | 0.6611 ± 0.0059 | 14.93 ± 0.49 | 3.88 ± 0.31 | 4.99 ± 0.97 | 11028 ± 801 |
| 1.0 | entity-disjoint W1–W4 (cold start) | 0.5306 ± 0.0090 | 7.02 ± 0.64 | 4.90 ± 0.66 | -0.02 ± 0.81 | 2734 ± 908 |

(The 'beyond graph' column compares S5 with base + graph features only, isolating the synthetic telemetry's contribution.)

## Leakage diagnostic (gamma = 0.65): random 80/20 vs original strict split

- **leakage_base**: random PR-AUC 0.5556 ± 0.0101, strict 0.5143 ± 0.0248, gap 4.13 ± 2.85 pts; ROC random 0.7994 ± 0.0065, strict 0.7768 ± 0.0146
- **leakage_full**: random PR-AUC 0.6715 ± 0.0091, strict 0.5380 ± 0.0217, gap 13.35 ± 2.39 pts; ROC random 0.8776 ± 0.0043, strict 0.8080 ± 0.0134

## Honest-shopper FPR as counts (gamma = 0.65); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S1_base | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 1732/401339 = 0.432% [0.412, 0.452] | 26/80 |
| S1_base | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 382/112178 = 0.341% [0.307, 0.376] | 17/80 |
| S1_base | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 70/20274 = 0.345% [0.269, 0.436] | 4/20 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 587/139116 = 0.422% [0.389, 0.457] | 27/80 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 119/38890 = 0.306% [0.254, 0.366] | 17/80 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 35/7120 = 0.492% [0.343, 0.683] | 6/20 |
| S1_base | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1145/262223 = 0.437% [0.412, 0.463] | 26/80 |
| S1_base | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 263/73288 = 0.359% [0.317, 0.405] | 19/80 |
| S1_base | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 35/13154 = 0.266% [0.185, 0.370] | 4/20 |
| S1_base | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1339/317413 = 0.422% [0.400, 0.445] | 24/80 |
| S1_base | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 89/29448 = 0.302% [0.243, 0.372] | 22/80 |
| S1_base | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 14/4989 = 0.281% [0.153, 0.470] | 3/20 |
| S1_base | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 393/83926 = 0.468% [0.423, 0.517] | 33/80 |
| S1_base | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 293/82730 = 0.354% [0.315, 0.397] | 20/80 |
| S1_base | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 56/15285 = 0.366% [0.277, 0.476] | 3/20 |
| S1_base | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1492/401339 = 0.372% [0.353, 0.391] | 14/80 |
| S1_base | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 362/112178 = 0.323% [0.290, 0.358] | 18/80 |
| S1_base | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 78/20274 = 0.385% [0.304, 0.480] | 5/20 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 515/139116 = 0.370% [0.339, 0.404] | 23/80 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 142/38890 = 0.365% [0.308, 0.430] | 22/80 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 35/7120 = 0.492% [0.343, 0.683] | 6/20 |
| S1_base | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 977/262223 = 0.373% [0.350, 0.397] | 17/80 |
| S1_base | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 220/73288 = 0.300% [0.262, 0.343] | 14/80 |
| S1_base | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 43/13154 = 0.327% [0.237, 0.440] | 5/20 |
| S1_base | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1234/317413 = 0.389% [0.367, 0.411] | 19/80 |
| S1_base | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 90/29448 = 0.306% [0.246, 0.376] | 22/80 |
| S1_base | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 14/4989 = 0.281% [0.153, 0.470] | 3/20 |
| S1_base | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 258/83926 = 0.307% [0.271, 0.347] | 17/80 |
| S1_base | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 272/82730 = 0.329% [0.291, 0.370] | 20/80 |
| S1_base | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 64/15285 = 0.419% [0.323, 0.534] | 4/20 |
| S1_base | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1960/401339 = 0.488% [0.467, 0.510] | 24/80 |
| S1_base | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 508/112178 = 0.453% [0.414, 0.494] | 21/80 |
| S1_base | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 95/20274 = 0.469% [0.379, 0.573] | 8/20 |
| S1_base | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2482/401339 = 0.618% [0.594, 0.643] | 64/80 |
| S1_base | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 513/112178 = 0.457% [0.419, 0.499] | 32/80 |
| S1_base | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 91/20274 = 0.449% [0.362, 0.551] | 5/20 |
| S1_base | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2262/401339 = 0.564% [0.541, 0.587] | 51/80 |
| S1_base | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 744/112178 = 0.663% [0.617, 0.712] | 51/80 |
| S1_base | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 141/20274 = 0.695% [0.586, 0.820] | 15/20 |
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 1988/401339 = 0.495% [0.474, 0.518] | 35/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 476/112178 = 0.424% [0.387, 0.464] | 26/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 63/20274 = 0.311% [0.239, 0.397] | 4/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 585/139116 = 0.421% [0.387, 0.456] | 20/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 136/38890 = 0.350% [0.293, 0.414] | 20/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 15/7120 = 0.211% [0.118, 0.347] | 4/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1403/262223 = 0.535% [0.507, 0.564] | 44/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 340/73288 = 0.464% [0.416, 0.516] | 29/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 48/13154 = 0.365% [0.269, 0.484] | 5/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1699/317413 = 0.535% [0.510, 0.561] | 39/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 179/29448 = 0.608% [0.522, 0.703] | 41/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 22/4989 = 0.441% [0.277, 0.667] | 8/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 289/83926 = 0.344% [0.306, 0.386] | 15/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 297/82730 = 0.359% [0.319, 0.402] | 18/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 41/15285 = 0.268% [0.193, 0.364] | 4/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1705/401339 = 0.425% [0.405, 0.445] | 20/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 480/112178 = 0.428% [0.391, 0.468] | 27/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 80/20274 = 0.395% [0.313, 0.491] | 7/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 467/139116 = 0.336% [0.306, 0.368] | 16/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 166/38890 = 0.427% [0.364, 0.497] | 25/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 25/7120 = 0.351% [0.227, 0.518] | 6/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1238/262223 = 0.472% [0.446, 0.499] | 32/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 314/73288 = 0.428% [0.382, 0.478] | 27/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 55/13154 = 0.418% [0.315, 0.544] | 5/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1406/317413 = 0.443% [0.420, 0.467] | 24/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 186/29448 = 0.632% [0.544, 0.729] | 41/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 22/4989 = 0.441% [0.277, 0.667] | 8/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 299/83926 = 0.356% [0.317, 0.399] | 20/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 294/82730 = 0.355% [0.316, 0.398] | 19/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 58/15285 = 0.379% [0.288, 0.490] | 7/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1950/401339 = 0.486% [0.465, 0.508] | 19/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 549/112178 = 0.489% [0.449, 0.532] | 37/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 97/20274 = 0.478% [0.388, 0.583] | 5/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2395/401339 = 0.597% [0.573, 0.621] | 60/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 665/112178 = 0.593% [0.549, 0.639] | 52/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 103/20274 = 0.508% [0.415, 0.616] | 10/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2657/401339 = 0.662% [0.637, 0.688] | 64/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 880/112178 = 0.784% [0.734, 0.838] | 67/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 162/20274 = 0.799% [0.681, 0.931] | 12/20 |

## Honest-shopper FPR as counts (gamma = 0.0); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 2055/401339 = 0.512% [0.490, 0.535] | 37/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 431/112178 = 0.384% [0.349, 0.422] | 21/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 74/20274 = 0.365% [0.287, 0.458] | 4/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 598/139033 = 0.430% [0.396, 0.466] | 30/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 100/38731 = 0.258% [0.210, 0.314] | 13/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 28/7070 = 0.396% [0.263, 0.572] | 9/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1457/262306 = 0.555% [0.527, 0.585] | 46/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 331/73447 = 0.451% [0.404, 0.502] | 26/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 46/13204 = 0.348% [0.255, 0.464] | 3/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1750/317413 = 0.551% [0.526, 0.578] | 43/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 192/29448 = 0.652% [0.563, 0.751] | 43/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 30/4989 = 0.601% [0.406, 0.857] | 8/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 305/83926 = 0.363% [0.324, 0.406] | 14/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 239/82730 = 0.289% [0.253, 0.328] | 15/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 44/15285 = 0.288% [0.209, 0.386] | 4/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1718/401339 = 0.428% [0.408, 0.449] | 21/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 490/112178 = 0.437% [0.399, 0.477] | 29/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 86/20274 = 0.424% [0.339, 0.524] | 5/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 510/139033 = 0.367% [0.336, 0.400] | 19/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 148/38731 = 0.382% [0.323, 0.449] | 25/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 42/7070 = 0.594% [0.428, 0.802] | 12/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1208/262306 = 0.461% [0.435, 0.487] | 33/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 342/73447 = 0.466% [0.418, 0.518] | 26/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 44/13204 = 0.333% [0.242, 0.447] | 3/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1392/317413 = 0.439% [0.416, 0.462] | 28/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 190/29448 = 0.645% [0.557, 0.743] | 42/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 30/4989 = 0.601% [0.406, 0.857] | 8/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 326/83926 = 0.388% [0.347, 0.433] | 23/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 300/82730 = 0.363% [0.323, 0.406] | 27/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 56/15285 = 0.366% [0.277, 0.476] | 7/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1960/401339 = 0.488% [0.467, 0.510] | 19/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 562/112178 = 0.501% [0.461, 0.544] | 40/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 101/20274 = 0.498% [0.406, 0.605] | 9/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2542/401339 = 0.633% [0.609, 0.658] | 68/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 656/112178 = 0.585% [0.541, 0.631] | 50/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 111/20274 = 0.547% [0.451, 0.659] | 11/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2612/401339 = 0.651% [0.626, 0.676] | 61/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 820/112178 = 0.731% [0.682, 0.783] | 56/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 161/20274 = 0.794% [0.677, 0.926] | 15/20 |

## Honest-shopper FPR as counts (gamma = 1.0); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 2035/401339 = 0.507% [0.485, 0.530] | 33/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 425/112178 = 0.379% [0.344, 0.417] | 20/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 76/20274 = 0.375% [0.295, 0.469] | 6/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 589/139248 = 0.423% [0.390, 0.458] | 29/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 124/38990 = 0.318% [0.265, 0.379] | 13/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 38/7051 = 0.539% [0.382, 0.739] | 8/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1446/262091 = 0.552% [0.524, 0.581] | 47/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 301/73188 = 0.411% [0.366, 0.460] | 28/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 38/13223 = 0.287% [0.203, 0.394] | 4/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1712/317413 = 0.539% [0.514, 0.565] | 41/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 143/29448 = 0.486% [0.409, 0.572] | 32/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 20/4989 = 0.401% [0.245, 0.618] | 5/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 323/83926 = 0.385% [0.344, 0.429] | 22/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 282/82730 = 0.341% [0.302, 0.383] | 19/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 56/15285 = 0.366% [0.277, 0.476] | 7/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1710/401339 = 0.426% [0.406, 0.447] | 23/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 434/112178 = 0.387% [0.351, 0.425] | 19/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 80/20274 = 0.395% [0.313, 0.491] | 5/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 501/139248 = 0.360% [0.329, 0.393] | 20/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 162/38990 = 0.415% [0.354, 0.484] | 18/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 41/7051 = 0.581% [0.418, 0.788] | 10/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1209/262091 = 0.461% [0.436, 0.488] | 31/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 272/73188 = 0.372% [0.329, 0.418] | 22/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 39/13223 = 0.295% [0.210, 0.403] | 3/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1443/317413 = 0.455% [0.432, 0.479] | 26/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 145/29448 = 0.492% [0.416, 0.579] | 33/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 20/4989 = 0.401% [0.245, 0.618] | 5/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 267/83926 = 0.318% [0.281, 0.359] | 16/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 289/82730 = 0.349% [0.310, 0.392] | 19/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 60/15285 = 0.393% [0.300, 0.505] | 5/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1937/401339 = 0.483% [0.461, 0.505] | 15/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 536/112178 = 0.478% [0.438, 0.520] | 31/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 91/20274 = 0.449% [0.362, 0.551] | 5/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2470/401339 = 0.615% [0.591, 0.640] | 65/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 636/112178 = 0.567% [0.524, 0.613] | 44/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 100/20274 = 0.493% [0.401, 0.600] | 8/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2682/401339 = 0.668% [0.643, 0.694] | 64/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 872/112178 = 0.777% [0.727, 0.830] | 61/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 189/20274 = 0.932% [0.805, 1.074] | 12/20 |

Per-window detail, primary protocol, S5_full, gamma = 0.65:

| method | population | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| Mondrian conformal | honest (all) | 422/82397 = 0.512% [0.465, 0.563] | 490/94103 = 0.521% [0.476, 0.569] | 522/106887 = 0.488% [0.447, 0.532] | 554/117952 = 0.470% [0.431, 0.510] |
| Mondrian conformal | honest APPAREL_BRACKET | 127/28594 = 0.444% [0.370, 0.528] | 151/32721 = 0.461% [0.391, 0.541] | 160/37022 = 0.432% [0.368, 0.504] | 147/40779 = 0.360% [0.305, 0.424] |
| Mondrian conformal | honest GENERAL | 295/53803 = 0.548% [0.488, 0.614] | 339/61382 = 0.552% [0.495, 0.614] | 362/69865 = 0.518% [0.466, 0.574] | 407/77173 = 0.527% [0.478, 0.581] |
| Mondrian conformal | honest with prior orders | 309/58105 = 0.532% [0.474, 0.594] | 409/72632 = 0.563% [0.510, 0.620] | 466/86629 = 0.538% [0.490, 0.589] | 515/100047 = 0.515% [0.471, 0.561] |
| Mondrian conformal | honest first order | 113/24292 = 0.465% [0.384, 0.559] | 81/21471 = 0.377% [0.300, 0.469] | 56/20258 = 0.276% [0.209, 0.359] | 39/17905 = 0.218% [0.155, 0.298] |
| History-aware Mondrian | honest (all) | 328/82397 = 0.398% [0.356, 0.443] | 400/94103 = 0.425% [0.385, 0.469] | 466/106887 = 0.436% [0.397, 0.477] | 511/117952 = 0.433% [0.397, 0.472] |
| History-aware Mondrian | honest APPAREL_BRACKET | 79/28594 = 0.276% [0.219, 0.344] | 115/32721 = 0.351% [0.290, 0.422] | 142/37022 = 0.384% [0.323, 0.452] | 131/40779 = 0.321% [0.269, 0.381] |
| History-aware Mondrian | honest GENERAL | 249/53803 = 0.463% [0.407, 0.524] | 285/61382 = 0.464% [0.412, 0.521] | 324/69865 = 0.464% [0.415, 0.517] | 380/77173 = 0.492% [0.444, 0.544] |
| History-aware Mondrian | honest with prior orders | 220/58105 = 0.379% [0.330, 0.432] | 331/72632 = 0.456% [0.408, 0.507] | 400/86629 = 0.462% [0.418, 0.509] | 455/100047 = 0.455% [0.414, 0.498] |
| History-aware Mondrian | honest first order | 108/24292 = 0.445% [0.365, 0.537] | 69/21471 = 0.321% [0.250, 0.407] | 66/20258 = 0.326% [0.252, 0.414] | 56/17905 = 0.313% [0.236, 0.406] |
| ACI, immediate labels | honest (all) | 396/82397 = 0.481% [0.435, 0.530] | 458/94103 = 0.487% [0.443, 0.533] | 515/106887 = 0.482% [0.441, 0.525] | 581/117952 = 0.493% [0.453, 0.534] |
| ACI, 14-day delayed labels | honest (all) | 524/82397 = 0.636% [0.583, 0.693] | 538/94103 = 0.572% [0.525, 0.622] | 634/106887 = 0.593% [0.548, 0.641] | 699/117952 = 0.593% [0.550, 0.638] |
| uncorrected global cal quantile | honest (all) | 591/82397 = 0.717% [0.661, 0.777] | 639/94103 = 0.679% [0.628, 0.734] | 684/106887 = 0.640% [0.593, 0.690] | 743/117952 = 0.630% [0.586, 0.677] |

## Financial: net $ saved per 10k returns (gamma = 0.65, default cost constants)

| policy | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| static rules → manual hold (naive baseline) | 11669 ± 1391 | 6775 ± 1683 | 6644 ± 5160 |
| static rules → best single action (chosen on cal) | 27964 ± 1191 | 11939 ± 1216 | 12378 ± 3569 |
| binary ML p≥0.5 → manual hold (naive baseline) | 55374 ± 2157 | 45950 ± 2053 | 52824 ± 5918 |
| S1 base: best threshold + single action (cal) | 73225 ± 2347 | 57128 ± 2988 | 60678 ± 5582 |
| S1 base: LTV + conformal 4-action policy | 106770 ± 2384 | 91567 ± 3314 | 93811 ± 7599 |
| S5 full: best threshold + single action (cal) | 91663 ± 2266 | 61637 ± 2617 | 63970 ± 6470 |
| S5 full: LTV + conformal 4-action policy | 115682 ± 2371 | 91478 ± 2981 | 95399 ± 7296 |
| S5 full: same policy gated by the other Mondrian controller | 115982 ± 2361 | 91589 ± 3045 | 95431 ± 7358 |

Paired differences:

| comparison | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S5 policy − S5 best single action (policy value, same model) | 24019 ± 661 | 29840 ± 1440 | 31429 ± 2843 |
| S1 policy − S1 best single action (policy value, same model) | 33545 ± 703 | 34439 ± 1247 | 33133 ± 3770 |
| S5 policy − S1 policy (feature value under the policy) | 8912 ± 754 | -89 ± 995 | 1588 ± 1687 |
| S5 best single − S1 best single (feature value, fair baseline) | 18438 ± 1139 | 4510 ± 1562 | 3292 ± 2778 |
| S1 best single − binary p≥0.5 manual hold (strawman gap) | 17851 ± 1611 | 11178 ± 2228 | 7855 ± 3525 |
| S5 policy − rules best single action | 87718 ± 1782 | 79538 ± 2461 | 83021 ± 5655 |

Best single action chosen on cal (S5, primary protocol): {'WAREHOUSE_SCAN_HOLD': 9, 'PHOTO_ID_STEP_UP': 71}

## Cost-constant sensitivity (gamma = 0.65, primary protocol T1–T4)

Every policy and baseline is re-optimized under the scenario's constants and evaluated under the same constants.

| scenario | S5 policy | S5 best single action | Δ policy − best single (S5) | Δ policy − best single (S1) | Δ S5 − S1 policy | Δ S5 − S1 best single |
|---|---|---|---|---|---|---|
| default | 115682 ± 2371 | 91663 ± 2266 | 24019 ± 661 | 33545 ± 703 | 8912 ± 754 | 18438 ± 1139 |
| churn_x0.5 | 122847 ± 2317 | 102225 ± 2375 | 20622 ± 713 | 28720 ± 556 | 7316 ± 627 | 15414 ± 1170 |
| churn_x2 | 106623 ± 2350 | 79965 ± 2257 | 26658 ± 486 | 35820 ± 1316 | 10625 ± 886 | 19787 ± 1388 |
| ops_x2 | 108130 ± 2302 | 87216 ± 2054 | 20913 ± 688 | 29642 ± 882 | 9423 ± 846 | 18151 ± 880 |
| recovery_x0.75 | 82208 ± 1766 | 64085 ± 1591 | 18122 ± 532 | 25189 ± 698 | 7236 ± 644 | 14303 ± 707 |
