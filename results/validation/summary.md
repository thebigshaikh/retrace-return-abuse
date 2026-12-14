# RETRACE robustness: 20 generator seeds (21–40), alpha = 0.005

Operating point and manual-hold gating: **history-aware Mondrian {apparel, general} x {has prior order, first order}**.

Continuous metrics: mean ± 95% t-CI half-width across seeds (paired per-seed for Δ). Rates: pooled k/n with exact Clopper–Pearson 95% CI. Δ PR-AUC and Δ recall in percentage points.

## Split sizes (gamma = 0.65, mean across seeds)

| split | train | cal | test | test honest | test abuse | test returning customers | cal honest | cal honest apparel |
|---|---|---|---|---|---|---|---|---|
| T1 | 4154 | 2961 | 4593 | 4123 | 470 | 1920 (42%) | 2676 | 917 |
| T2 | 8206 | 3502 | 5367 | 4714 | 654 | 2991 (56%) | 3139 | 1070 |
| T3 | 12988 | 4087 | 6110 | 5333 | 776 | 3881 (64%) | 3586 | 1244 |
| T4 | 18523 | 4662 | 6815 | 5930 | 886 | 4760 (70%) | 4069 | 1399 |
| W1 | 4154 | 1484 | 1808 | 1630 | 178 | 0 (0%) | 1346 | 460 |
| W2 | 8206 | 1230 | 1632 | 1441 | 190 | 0 (0%) | 1110 | 375 |
| W3 | 12988 | 1125 | 1520 | 1344 | 176 | 0 (0%) | 997 | 343 |
| W4 | 18523 | 1059 | 1366 | 1203 | 164 | 0 (0%) | 935 | 325 |
| orig | 19500 | 999 | 1125 | 993 | 131 | 0 (0%) | 881 | 306 |

## Ablation (gamma = 0.65)

PR-AUC:

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S1_base | 0.4992 ± 0.0069 | 0.4572 ± 0.0091 | 0.5194 ± 0.0212 | 0.3216 ± 0.0132 | 0.4909 ± 0.0122 | 0.5700 ± 0.0083 | 0.6145 ± 0.0069 |
| S2_logistics | 0.5123 ± 0.0078 | 0.4719 ± 0.0092 | 0.5362 ± 0.0219 | 0.3358 ± 0.0137 | 0.5055 ± 0.0133 | 0.5826 ± 0.0085 | 0.6254 ± 0.0078 |
| S3_session_text | 0.5197 ± 0.0080 | 0.4775 ± 0.0106 | 0.5537 ± 0.0209 | 0.3471 ± 0.0140 | 0.5108 ± 0.0153 | 0.5870 ± 0.0098 | 0.6340 ± 0.0068 |
| S4_graph_seq | 0.6252 ± 0.0069 | 0.4894 ± 0.0102 | 0.5622 ± 0.0208 | 0.4898 ± 0.0142 | 0.5933 ± 0.0125 | 0.6804 ± 0.0066 | 0.7371 ± 0.0064 |
| S5_full | 0.6247 ± 0.0071 | 0.4858 ± 0.0101 | 0.5605 ± 0.0208 | 0.4902 ± 0.0147 | 0.5916 ± 0.0130 | 0.6802 ± 0.0068 | 0.7368 ± 0.0055 |
| S1g_base_plus_graph | 0.6108 ± 0.0064 | 0.4754 ± 0.0094 | 0.5401 ± 0.0209 | 0.4724 ± 0.0144 | 0.5794 ± 0.0128 | 0.6683 ± 0.0061 | 0.7231 ± 0.0063 |

Δ PR-AUC (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | 1.31 ± 0.20 | 1.47 ± 0.35 | 1.68 ± 0.74 | 1.42 ± 0.72 | 1.46 ± 0.66 | 1.26 ± 0.44 | 1.09 ± 0.27 |
| S3_session_text − S2_logistics | 0.74 ± 0.29 | 0.56 ± 0.44 | 1.75 ± 0.76 | 1.13 ± 0.85 | 0.54 ± 0.43 | 0.44 ± 0.51 | 0.87 ± 0.26 |
| S4_graph_seq − S3_session_text | 10.54 ± 0.55 | 1.19 ± 0.68 | 0.86 ± 1.11 | 14.27 ± 1.49 | 8.25 ± 1.02 | 9.34 ± 0.72 | 10.31 ± 0.55 |
| S5_full − S4_graph_seq | -0.04 ± 0.18 | -0.35 ± 0.24 | -0.17 ± 0.38 | 0.04 ± 0.39 | -0.16 ± 0.35 | -0.02 ± 0.27 | -0.03 ± 0.19 |
| S1g_base_plus_graph − S1_base | 11.16 ± 0.45 | 1.82 ± 0.66 | 2.07 ± 1.08 | 15.08 ± 1.68 | 8.85 ± 0.92 | 9.83 ± 0.63 | 10.86 ± 0.56 |
| S5_full − S1_base | 12.55 ± 0.41 | 2.86 ± 0.76 | 4.11 ± 1.06 | 16.86 ± 1.64 | 10.07 ± 0.89 | 11.02 ± 0.79 | 12.23 ± 0.53 |

Δ recall at Mondrian conformal operating point (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.82 ± 0.41 | -0.73 ± 0.70 | -0.82 ± 1.45 | -0.82 ± 0.85 | -0.93 ± 1.23 | -1.33 ± 0.64 | -0.21 ± 0.71 |
| S3_session_text − S2_logistics | -0.34 ± 0.38 | -0.47 ± 0.64 | 0.15 ± 1.14 | 0.08 ± 0.74 | -1.14 ± 0.86 | -0.50 ± 1.03 | 0.20 ± 0.72 |
| S4_graph_seq − S3_session_text | 5.74 ± 0.87 | 1.99 ± 1.21 | 2.22 ± 1.68 | 8.20 ± 1.60 | 3.81 ± 1.86 | 4.78 ± 1.53 | 6.16 ± 0.89 |
| S5_full − S4_graph_seq | -0.52 ± 0.51 | -0.52 ± 0.59 | -0.49 ± 1.15 | -1.14 ± 1.17 | -0.44 ± 1.13 | -0.49 ± 0.97 | -0.01 ± 0.77 |
| S1g_base_plus_graph − S1_base | 4.44 ± 0.89 | 1.45 ± 1.14 | 1.73 ± 1.53 | 7.40 ± 1.59 | 2.26 ± 1.78 | 2.67 ± 1.56 | 5.42 ± 1.10 |
| S5_full − S1_base | 4.06 ± 0.89 | 0.28 ± 1.13 | 1.05 ± 1.55 | 6.33 ± 1.53 | 1.30 ± 1.70 | 2.46 ± 1.44 | 6.14 ± 0.90 |

Δ net $/10k, LTV+conformal policy:

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | 422 ± 367 | 374 ± 662 | 976 ± 916 | -758 ± 926 | 786 ± 735 | 763 ± 482 | 896 ± 510 |
| S3_session_text − S2_logistics | 5 ± 527 | -65 ± 747 | 855 ± 1322 | -1284 ± 1479 | 168 ± 854 | 430 ± 759 | 707 ± 401 |
| S4_graph_seq − S3_session_text | 8957 ± 668 | 374 ± 829 | 492 ± 1493 | 13233 ± 2057 | 4708 ± 1326 | 7822 ± 831 | 10064 ± 683 |
| S5_full − S4_graph_seq | -261 ± 315 | -876 ± 467 | -238 ± 970 | -751 ± 801 | -277 ± 635 | -84 ± 415 | 68 ± 334 |
| S1g_base_plus_graph − S1_base | 8663 ± 533 | 407 ± 832 | 1059 ± 1370 | 11486 ± 1586 | 4323 ± 1238 | 8221 ± 699 | 10624 ± 807 |
| S5_full − S1_base | 9123 ± 553 | -194 ± 1042 | 2085 ± 1334 | 10440 ± 1664 | 5386 ± 1177 | 8931 ± 787 | 11735 ± 739 |

Recall at Mondrian conformal operating point (pooled):

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S1_base | 14183/55706 = 25.46% [25.10, 25.82] | 2812/14146 = 19.88% [19.22, 20.55] | 649/2626 = 24.71% [23.07, 26.41] |
| S4_graph_seq | 16667/55706 = 29.92% [29.54, 30.30] | 2912/14146 = 20.59% [19.92, 21.26] | 689/2626 = 26.24% [24.56, 27.97] |
| S5_full | 16427/55706 = 29.49% [29.11, 29.87] | 2838/14146 = 20.06% [19.40, 20.73] | 677/2626 = 25.78% [24.12, 27.50] |
| S1g_base_plus_graph | 16561/55706 = 29.73% [29.35, 30.11] | 3016/14146 = 21.32% [20.65, 22.00] | 696/2626 = 26.50% [24.82, 28.24] |

## Ablation (gamma = 0.0 — PLACEBO: telemetry is pure noise)

PR-AUC:

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S1_base | 0.4992 ± 0.0069 | 0.4572 ± 0.0091 | 0.5194 ± 0.0212 | 0.3216 ± 0.0132 | 0.4909 ± 0.0122 | 0.5700 ± 0.0083 | 0.6145 ± 0.0069 |
| S2_logistics | 0.4934 ± 0.0083 | 0.4483 ± 0.0094 | 0.5160 ± 0.0225 | 0.3096 ± 0.0132 | 0.4866 ± 0.0149 | 0.5675 ± 0.0092 | 0.6100 ± 0.0078 |
| S3_session_text | 0.4894 ± 0.0094 | 0.4441 ± 0.0096 | 0.5177 ± 0.0238 | 0.3054 ± 0.0163 | 0.4789 ± 0.0152 | 0.5637 ± 0.0089 | 0.6094 ± 0.0068 |
| S4_graph_seq | 0.6069 ± 0.0075 | 0.4603 ± 0.0093 | 0.5315 ± 0.0201 | 0.4662 ± 0.0152 | 0.5714 ± 0.0135 | 0.6669 ± 0.0072 | 0.7233 ± 0.0059 |
| S5_full | 0.6052 ± 0.0079 | 0.4575 ± 0.0101 | 0.5290 ± 0.0206 | 0.4639 ± 0.0157 | 0.5711 ± 0.0140 | 0.6627 ± 0.0072 | 0.7229 ± 0.0065 |
| S1g_base_plus_graph | 0.6123 ± 0.0067 | 0.4718 ± 0.0106 | 0.5381 ± 0.0198 | 0.4719 ± 0.0142 | 0.5763 ± 0.0110 | 0.6728 ± 0.0069 | 0.7283 ± 0.0058 |

Δ PR-AUC (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.58 ± 0.22 | -0.90 ± 0.38 | -0.34 ± 0.48 | -1.20 ± 0.55 | -0.43 ± 0.50 | -0.24 ± 0.21 | -0.45 ± 0.24 |
| S3_session_text − S2_logistics | -0.41 ± 0.23 | -0.41 ± 0.38 | 0.17 ± 0.58 | -0.42 ± 0.75 | -0.77 ± 0.44 | -0.38 ± 0.24 | -0.05 ± 0.29 |
| S4_graph_seq − S3_session_text | 11.76 ± 0.55 | 1.62 ± 0.69 | 1.38 ± 1.20 | 16.08 ± 1.55 | 9.25 ± 1.05 | 10.31 ± 0.62 | 11.39 ± 0.43 |
| S5_full − S4_graph_seq | -0.18 ± 0.15 | -0.28 ± 0.27 | -0.25 ± 0.56 | -0.24 ± 0.40 | -0.02 ± 0.35 | -0.42 ± 0.19 | -0.04 ± 0.19 |
| S1g_base_plus_graph − S1_base | 11.31 ± 0.43 | 1.46 ± 0.64 | 1.88 ± 1.10 | 15.03 ± 1.40 | 8.54 ± 0.96 | 10.28 ± 0.48 | 11.38 ± 0.37 |
| S5_full − S1_base | 10.59 ± 0.48 | 0.03 ± 0.73 | 0.96 ± 1.14 | 14.23 ± 1.55 | 8.02 ± 1.03 | 9.27 ± 0.58 | 10.84 ± 0.47 |

Δ recall at Mondrian conformal operating point (pts):

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -0.45 ± 0.38 | -0.67 ± 0.58 | -0.45 ± 0.94 | -0.80 ± 0.81 | -0.35 ± 0.81 | -0.63 ± 0.88 | -0.01 ± 0.43 |
| S3_session_text − S2_logistics | -0.54 ± 0.29 | -1.14 ± 0.59 | -0.71 ± 1.42 | 0.07 ± 0.64 | -1.19 ± 0.67 | -0.91 ± 0.56 | -0.11 ± 0.46 |
| S4_graph_seq − S3_session_text | 4.50 ± 0.96 | 2.60 ± 1.10 | 2.90 ± 1.54 | 6.26 ± 2.12 | 2.56 ± 1.82 | 3.44 ± 1.28 | 5.73 ± 0.82 |
| S5_full − S4_graph_seq | -0.41 ± 0.42 | -0.13 ± 0.45 | 0.14 ± 1.02 | -1.03 ± 0.81 | 0.01 ± 0.94 | -0.21 ± 0.92 | -0.43 ± 0.55 |
| S1g_base_plus_graph − S1_base | 3.96 ± 0.81 | 1.30 ± 1.11 | 2.61 ± 1.22 | 5.87 ± 1.85 | 1.46 ± 1.84 | 2.46 ± 1.40 | 6.07 ± 0.89 |
| S5_full − S1_base | 3.10 ± 0.90 | 0.66 ± 1.04 | 1.88 ± 1.27 | 4.51 ± 2.24 | 1.03 ± 1.79 | 1.69 ± 1.30 | 5.18 ± 0.86 |

Δ net $/10k, LTV+conformal policy:

| delta | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|---|---|
| S2_logistics − S1_base | -900 ± 332 | -1012 ± 609 | -1050 ± 996 | -2784 ± 920 | -396 ± 702 | -163 ± 569 | -256 ± 385 |
| S3_session_text − S2_logistics | -982 ± 341 | -1554 ± 713 | 294 ± 951 | -2215 ± 1094 | -1217 ± 663 | -424 ± 447 | -72 ± 413 |
| S4_graph_seq − S3_session_text | 9609 ± 707 | 704 ± 783 | 786 ± 1469 | 13303 ± 2177 | 5115 ± 1597 | 8872 ± 497 | 11148 ± 455 |
| S5_full − S4_graph_seq | -501 ± 280 | -716 ± 475 | -386 ± 805 | -1216 ± 809 | -148 ± 629 | -587 ± 437 | -52 ± 374 |
| S1g_base_plus_graph − S1_base | 8625 ± 522 | -115 ± 780 | 576 ± 1130 | 10289 ± 1633 | 3981 ± 1244 | 8912 ± 650 | 11319 ± 506 |
| S5_full − S1_base | 7227 ± 626 | -2578 ± 923 | -356 ± 1372 | 7088 ± 1936 | 3354 ± 1531 | 7698 ± 681 | 10767 ± 581 |

Recall at Mondrian conformal operating point (pooled):

| stage | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S1_base | 14137/55706 = 25.38% [25.02, 25.74] | 2810/14146 = 19.86% [19.21, 20.53] | 655/2626 = 24.94% [23.30, 26.64] |
| S4_graph_seq | 16092/55706 = 28.89% [28.51, 29.27] | 2921/14146 = 20.65% [19.98, 21.33] | 700/2626 = 26.66% [24.97, 28.39] |
| S5_full | 15897/55706 = 28.54% [28.16, 28.91] | 2908/14146 = 20.56% [19.89, 21.23] | 703/2626 = 26.77% [25.08, 28.51] |
| S1g_base_plus_graph | 16346/55706 = 29.34% [28.97, 29.72] | 2995/14146 = 21.17% [20.50, 21.85] | 723/2626 = 27.53% [25.83, 29.28] |

## Returning customers vs new accounts (time-only T1–T4, gamma = 0.65)

| stage | subpopulation | PR-AUC | controller | recall at conformal point (pooled) | honest FPR (pooled) | runs>α |
|---|---|---|---|---|---|---|
| S1_base | returning | 0.4758 ± 0.0105 | apparel2 | 8207/31246 = 26.27% [25.78, 26.76] | 1045/239787 = 0.436% [0.410, 0.463] | 26/80 |
| S1_base | returning | 0.4758 ± 0.0105 | history | 8158/31246 = 26.11% [25.62, 26.60] | 941/239787 = 0.392% [0.368, 0.418] | 18/80 |
| S1_base | new | 0.5299 ± 0.0086 | apparel2 | 6647/24460 = 27.17% [26.62, 27.74] | 737/162205 = 0.454% [0.422, 0.488] | 28/80 |
| S1_base | new | 0.5299 ± 0.0086 | history | 6025/24460 = 24.63% [24.09, 25.18] | 525/162205 = 0.324% [0.297, 0.353] | 14/80 |
| S4_graph_seq | returning | 0.6315 ± 0.0103 | apparel2 | 9928/31246 = 31.77% [31.26, 32.29] | 1232/239787 = 0.514% [0.486, 0.543] | 40/80 |
| S4_graph_seq | returning | 0.6315 ± 0.0103 | history | 9543/31246 = 30.54% [30.03, 31.06] | 1051/239787 = 0.438% [0.412, 0.466] | 25/80 |
| S4_graph_seq | new | 0.6179 ± 0.0076 | apparel2 | 7836/24460 = 32.04% [31.45, 32.62] | 839/162205 = 0.517% [0.483, 0.553] | 33/80 |
| S4_graph_seq | new | 0.6179 ± 0.0076 | history | 7124/24460 = 29.13% [28.56, 29.70] | 723/162205 = 0.446% [0.414, 0.479] | 29/80 |
| S5_full | returning | 0.6333 ± 0.0107 | apparel2 | 9890/31246 = 31.65% [31.14, 32.17] | 1296/239787 = 0.540% [0.512, 0.571] | 41/80 |
| S5_full | returning | 0.6333 ± 0.0107 | history | 9449/31246 = 30.24% [29.73, 30.75] | 1057/239787 = 0.441% [0.415, 0.468] | 27/80 |
| S5_full | new | 0.6156 ± 0.0077 | apparel2 | 7662/24460 = 31.32% [30.74, 31.91] | 830/162205 = 0.512% [0.478, 0.548] | 34/80 |
| S5_full | new | 0.6156 ± 0.0077 | history | 6978/24460 = 28.53% [27.96, 29.10] | 691/162205 = 0.426% [0.395, 0.459] | 21/80 |

Δ PR-AUC S5 − S1 on returning: 15.75 ± 0.83 pts

Δ PR-AUC S5 − S1 on new: 8.57 ± 0.64 pts

## Signal-strength sensitivity

| gamma | protocol | S5 PR-AUC | Δ PR-AUC S5−S1 | Δ PR-AUC S5−S4 (telemetry beyond graph) | Δ recall@conformal S5−S1 | Δ net $/10k S5−S1 |
|---|---|---|---|---|---|---|
| 0.0 | time-only T1–T4 (PRIMARY) | 0.6052 ± 0.0079 | 10.59 ± 0.48 | -0.72 ± 0.24 | 3.10 ± 0.90 | 7227 ± 626 |
| 0.0 | entity-disjoint W1–W4 (cold start) | 0.4575 ± 0.0101 | 0.03 ± 0.73 | -1.43 ± 0.35 | 0.66 ± 1.04 | -2578 ± 923 |
| 0.35 | time-only T1–T4 (PRIMARY) | 0.6091 ± 0.0071 | 10.99 ± 0.44 | -0.17 ± 0.33 | 2.94 ± 0.63 | 7702 ± 627 |
| 0.35 | entity-disjoint W1–W4 (cold start) | 0.4634 ± 0.0104 | 0.62 ± 0.91 | -0.71 ± 0.52 | 0.22 ± 0.93 | -2043 ± 974 |
| 0.65 | time-only T1–T4 (PRIMARY) | 0.6247 ± 0.0071 | 12.55 ± 0.41 | 1.39 ± 0.36 | 4.06 ± 0.89 | 9123 ± 553 |
| 0.65 | entity-disjoint W1–W4 (cold start) | 0.4858 ± 0.0101 | 2.86 ± 0.76 | 1.04 ± 0.60 | 0.28 ± 1.13 | -194 ± 1042 |
| 1.0 | time-only T1–T4 (PRIMARY) | 0.6503 ± 0.0066 | 15.11 ± 0.38 | 3.90 ± 0.27 | 4.75 ± 0.86 | 10870 ± 571 |
| 1.0 | entity-disjoint W1–W4 (cold start) | 0.5282 ± 0.0081 | 7.10 ± 0.62 | 4.87 ± 0.58 | 0.01 ± 0.97 | 2646 ± 808 |

(The 'beyond graph' column compares S5 with base + graph features only, isolating the synthetic telemetry's contribution.)

## Leakage diagnostic (gamma = 0.65): random 80/20 vs original strict split

- **leakage_base**: random PR-AUC 0.5602 ± 0.0098, strict 0.5152 ± 0.0206, gap 4.50 ± 2.33 pts; ROC random 0.8026 ± 0.0057, strict 0.7769 ± 0.0111
- **leakage_full**: random PR-AUC 0.6797 ± 0.0085, strict 0.5622 ± 0.0211, gap 11.75 ± 2.39 pts; ROC random 0.8814 ± 0.0040, strict 0.8175 ± 0.0090

## Honest-shopper FPR as counts (gamma = 0.65); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S1_base | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 1782/401992 = 0.443% [0.423, 0.464] | 23/80 |
| S1_base | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 348/112361 = 0.310% [0.278, 0.344] | 15/80 |
| S1_base | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 67/19868 = 0.337% [0.261, 0.428] | 4/20 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 579/138488 = 0.418% [0.385, 0.453] | 22/80 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 101/38685 = 0.261% [0.213, 0.317] | 19/80 |
| S1_base | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 42/6835 = 0.614% [0.443, 0.830] | 10/20 |
| S1_base | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1203/263504 = 0.457% [0.431, 0.483] | 29/80 |
| S1_base | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 247/73676 = 0.335% [0.295, 0.380] | 15/80 |
| S1_base | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 25/13033 = 0.192% [0.124, 0.283] | 3/20 |
| S1_base | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1360/317638 = 0.428% [0.406, 0.451] | 21/80 |
| S1_base | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 83/29149 = 0.285% [0.227, 0.353] | 16/80 |
| S1_base | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 22/4765 = 0.462% [0.290, 0.698] | 5/20 |
| S1_base | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 422/84354 = 0.500% [0.454, 0.550] | 34/80 |
| S1_base | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 265/83212 = 0.318% [0.281, 0.359] | 16/80 |
| S1_base | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 45/15103 = 0.298% [0.217, 0.398] | 6/20 |
| S1_base | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1466/401992 = 0.365% [0.346, 0.384] | 14/80 |
| S1_base | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 330/112361 = 0.294% [0.263, 0.327] | 11/80 |
| S1_base | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 79/19868 = 0.398% [0.315, 0.495] | 5/20 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 458/138488 = 0.331% [0.301, 0.362] | 14/80 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 131/38685 = 0.339% [0.283, 0.402] | 22/80 |
| S1_base | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 55/6835 = 0.805% [0.607, 1.046] | 11/20 |
| S1_base | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1008/263504 = 0.383% [0.359, 0.407] | 19/80 |
| S1_base | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 199/73676 = 0.270% [0.234, 0.310] | 11/80 |
| S1_base | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 24/13033 = 0.184% [0.118, 0.274] | 2/20 |
| S1_base | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1220/317638 = 0.384% [0.363, 0.406] | 15/80 |
| S1_base | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 95/29149 = 0.326% [0.264, 0.398] | 17/80 |
| S1_base | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 22/4765 = 0.462% [0.290, 0.698] | 5/20 |
| S1_base | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 246/84354 = 0.292% [0.256, 0.330] | 14/80 |
| S1_base | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 235/83212 = 0.282% [0.247, 0.321] | 13/80 |
| S1_base | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 57/15103 = 0.377% [0.286, 0.489] | 6/20 |
| S1_base | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1953/401992 = 0.486% [0.465, 0.508] | 20/80 |
| S1_base | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 507/112361 = 0.451% [0.413, 0.492] | 17/80 |
| S1_base | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 87/19868 = 0.438% [0.351, 0.540] | 6/20 |
| S1_base | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2493/401992 = 0.620% [0.596, 0.645] | 63/80 |
| S1_base | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 527/112361 = 0.469% [0.430, 0.511] | 29/80 |
| S1_base | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 95/19868 = 0.478% [0.387, 0.584] | 10/20 |
| S1_base | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2256/401992 = 0.561% [0.538, 0.585] | 44/80 |
| S1_base | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 669/112361 = 0.595% [0.551, 0.642] | 43/80 |
| S1_base | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 125/19868 = 0.629% [0.524, 0.749] | 11/20 |
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 2126/401992 = 0.529% [0.507, 0.552] | 40/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 454/112361 = 0.404% [0.368, 0.443] | 27/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 41/19868 = 0.206% [0.148, 0.280] | 2/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 617/138488 = 0.446% [0.411, 0.482] | 29/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 137/38685 = 0.354% [0.297, 0.419] | 19/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 22/6835 = 0.322% [0.202, 0.487] | 7/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1509/263504 = 0.573% [0.544, 0.602] | 50/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 317/73676 = 0.430% [0.384, 0.480] | 27/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 19/13033 = 0.146% [0.088, 0.228] | 1/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1791/317638 = 0.564% [0.538, 0.591] | 47/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 168/29149 = 0.576% [0.493, 0.670] | 35/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 16/4765 = 0.336% [0.192, 0.545] | 5/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 335/84354 = 0.397% [0.356, 0.442] | 20/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 286/83212 = 0.344% [0.305, 0.386] | 22/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 25/15103 = 0.166% [0.107, 0.244] | 3/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1748/401992 = 0.435% [0.415, 0.456] | 24/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 458/112361 = 0.408% [0.371, 0.447] | 27/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 52/19868 = 0.262% [0.196, 0.343] | 3/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 500/138488 = 0.361% [0.330, 0.394] | 17/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 175/38685 = 0.452% [0.388, 0.524] | 25/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 29/6835 = 0.424% [0.284, 0.609] | 8/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1248/263504 = 0.474% [0.448, 0.501] | 33/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 283/73676 = 0.384% [0.341, 0.431] | 25/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 23/13033 = 0.176% [0.112, 0.265] | 1/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1454/317638 = 0.458% [0.435, 0.482] | 27/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 169/29149 = 0.580% [0.496, 0.674] | 36/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 16/4765 = 0.336% [0.192, 0.545] | 5/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 294/84354 = 0.349% [0.310, 0.391] | 20/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 289/83212 = 0.347% [0.308, 0.390] | 20/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 36/15103 = 0.238% [0.167, 0.330] | 4/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1982/401992 = 0.493% [0.472, 0.515] | 34/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 558/112361 = 0.497% [0.456, 0.539] | 40/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 91/19868 = 0.458% [0.369, 0.562] | 8/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2524/401992 = 0.628% [0.604, 0.653] | 66/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 634/112361 = 0.564% [0.521, 0.610] | 51/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 97/19868 = 0.488% [0.396, 0.595] | 9/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2629/401992 = 0.654% [0.629, 0.679] | 64/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 883/112361 = 0.786% [0.735, 0.839] | 57/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 151/19868 = 0.760% [0.644, 0.891] | 15/20 |

## Honest-shopper FPR as counts (gamma = 0.0); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 1974/401992 = 0.491% [0.470, 0.513] | 32/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 424/112361 = 0.377% [0.342, 0.415] | 22/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 50/19868 = 0.252% [0.187, 0.332] | 3/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 627/138632 = 0.452% [0.418, 0.489] | 29/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 115/38988 = 0.295% [0.244, 0.354] | 17/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 18/6865 = 0.262% [0.155, 0.414] | 5/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1347/263360 = 0.511% [0.485, 0.539] | 38/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 309/73373 = 0.421% [0.376, 0.471] | 24/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 32/13003 = 0.246% [0.168, 0.347] | 3/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1640/317638 = 0.516% [0.492, 0.542] | 35/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 174/29149 = 0.597% [0.512, 0.692] | 39/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 20/4765 = 0.420% [0.257, 0.647] | 5/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 334/84354 = 0.396% [0.355, 0.441] | 21/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 250/83212 = 0.300% [0.264, 0.340] | 10/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 30/15103 = 0.199% [0.134, 0.283] | 2/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1586/401992 = 0.395% [0.375, 0.414] | 16/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 455/112361 = 0.405% [0.369, 0.444] | 21/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 78/19868 = 0.393% [0.310, 0.490] | 7/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 477/138632 = 0.344% [0.314, 0.376] | 14/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 161/38988 = 0.413% [0.352, 0.482] | 24/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 45/6865 = 0.655% [0.479, 0.876] | 11/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1109/263360 = 0.421% [0.397, 0.447] | 23/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 294/73373 = 0.401% [0.356, 0.449] | 22/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 33/13003 = 0.254% [0.175, 0.356] | 3/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1293/317638 = 0.407% [0.385, 0.430] | 17/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 173/29149 = 0.594% [0.509, 0.689] | 39/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 20/4765 = 0.420% [0.257, 0.647] | 5/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 293/84354 = 0.347% [0.309, 0.389] | 19/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 282/83212 = 0.339% [0.301, 0.381] | 16/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 58/15103 = 0.384% [0.292, 0.496] | 6/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1962/401992 = 0.488% [0.467, 0.510] | 28/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 560/112361 = 0.498% [0.458, 0.541] | 44/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 93/19868 = 0.468% [0.378, 0.573] | 7/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2544/401992 = 0.633% [0.609, 0.658] | 66/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 679/112361 = 0.604% [0.560, 0.651] | 52/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 108/19868 = 0.544% [0.446, 0.656] | 8/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2475/401992 = 0.616% [0.592, 0.640] | 56/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 880/112361 = 0.783% [0.732, 0.836] | 60/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 154/19868 = 0.775% [0.658, 0.907] | 14/20 |

## Honest-shopper FPR as counts (gamma = 1.0); target alpha = 0.50%

| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |
|---|---|---|---|---|---|
| S5_full | Mondrian conformal | honest (all) | time-only T1–T4 (PRIMARY) | 1996/401992 = 0.497% [0.475, 0.519] | 32/80 |
| S5_full | Mondrian conformal | honest (all) | entity-disjoint W1–W4 (cold start) | 382/112361 = 0.340% [0.307, 0.376] | 24/80 |
| S5_full | Mondrian conformal | honest (all) | orig 65/15/20 (entity-disjoint) | 63/19868 = 0.317% [0.244, 0.406] | 5/20 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 589/138501 = 0.425% [0.392, 0.461] | 22/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 126/38607 = 0.326% [0.272, 0.388] | 15/80 |
| S5_full | Mondrian conformal | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 33/6880 = 0.480% [0.330, 0.673] | 10/20 |
| S5_full | Mondrian conformal | honest GENERAL | time-only T1–T4 (PRIMARY) | 1407/263491 = 0.534% [0.507, 0.563] | 39/80 |
| S5_full | Mondrian conformal | honest GENERAL | entity-disjoint W1–W4 (cold start) | 256/73754 = 0.347% [0.306, 0.392] | 20/80 |
| S5_full | Mondrian conformal | honest GENERAL | orig 65/15/20 (entity-disjoint) | 30/12988 = 0.231% [0.156, 0.330] | 3/20 |
| S5_full | Mondrian conformal | honest with prior orders | time-only T1–T4 (PRIMARY) | 1646/317638 = 0.518% [0.494, 0.544] | 38/80 |
| S5_full | Mondrian conformal | honest with prior orders | entity-disjoint W1–W4 (cold start) | 136/29149 = 0.467% [0.392, 0.552] | 32/80 |
| S5_full | Mondrian conformal | honest with prior orders | orig 65/15/20 (entity-disjoint) | 15/4765 = 0.315% [0.176, 0.519] | 4/20 |
| S5_full | Mondrian conformal | honest first order | time-only T1–T4 (PRIMARY) | 350/84354 = 0.415% [0.373, 0.461] | 23/80 |
| S5_full | Mondrian conformal | honest first order | entity-disjoint W1–W4 (cold start) | 246/83212 = 0.296% [0.260, 0.335] | 17/80 |
| S5_full | Mondrian conformal | honest first order | orig 65/15/20 (entity-disjoint) | 48/15103 = 0.318% [0.234, 0.421] | 6/20 |
| S5_full | History-aware Mondrian | honest (all) | time-only T1–T4 (PRIMARY) | 1690/401992 = 0.420% [0.401, 0.441] | 24/80 |
| S5_full | History-aware Mondrian | honest (all) | entity-disjoint W1–W4 (cold start) | 394/112361 = 0.351% [0.317, 0.387] | 24/80 |
| S5_full | History-aware Mondrian | honest (all) | orig 65/15/20 (entity-disjoint) | 74/19868 = 0.372% [0.293, 0.467] | 7/20 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | time-only T1–T4 (PRIMARY) | 467/138501 = 0.337% [0.307, 0.369] | 15/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | entity-disjoint W1–W4 (cold start) | 148/38607 = 0.383% [0.324, 0.450] | 18/80 |
| S5_full | History-aware Mondrian | honest APPAREL_BRACKET | orig 65/15/20 (entity-disjoint) | 44/6880 = 0.640% [0.465, 0.858] | 12/20 |
| S5_full | History-aware Mondrian | honest GENERAL | time-only T1–T4 (PRIMARY) | 1223/263491 = 0.464% [0.439, 0.491] | 33/80 |
| S5_full | History-aware Mondrian | honest GENERAL | entity-disjoint W1–W4 (cold start) | 246/73754 = 0.334% [0.293, 0.378] | 18/80 |
| S5_full | History-aware Mondrian | honest GENERAL | orig 65/15/20 (entity-disjoint) | 30/12988 = 0.231% [0.156, 0.330] | 3/20 |
| S5_full | History-aware Mondrian | honest with prior orders | time-only T1–T4 (PRIMARY) | 1419/317638 = 0.447% [0.424, 0.471] | 30/80 |
| S5_full | History-aware Mondrian | honest with prior orders | entity-disjoint W1–W4 (cold start) | 136/29149 = 0.467% [0.392, 0.552] | 32/80 |
| S5_full | History-aware Mondrian | honest with prior orders | orig 65/15/20 (entity-disjoint) | 15/4765 = 0.315% [0.176, 0.519] | 4/20 |
| S5_full | History-aware Mondrian | honest first order | time-only T1–T4 (PRIMARY) | 271/84354 = 0.321% [0.284, 0.362] | 15/80 |
| S5_full | History-aware Mondrian | honest first order | entity-disjoint W1–W4 (cold start) | 258/83212 = 0.310% [0.273, 0.350] | 17/80 |
| S5_full | History-aware Mondrian | honest first order | orig 65/15/20 (entity-disjoint) | 59/15103 = 0.391% [0.298, 0.504] | 8/20 |
| S5_full | ACI, immediate labels | honest (all) | time-only T1–T4 (PRIMARY) | 1957/401992 = 0.487% [0.466, 0.509] | 23/80 |
| S5_full | ACI, immediate labels | honest (all) | entity-disjoint W1–W4 (cold start) | 556/112361 = 0.495% [0.455, 0.538] | 43/80 |
| S5_full | ACI, immediate labels | honest (all) | orig 65/15/20 (entity-disjoint) | 96/19868 = 0.483% [0.392, 0.590] | 11/20 |
| S5_full | ACI, 14-day delayed labels | honest (all) | time-only T1–T4 (PRIMARY) | 2600/401992 = 0.647% [0.622, 0.672] | 69/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | entity-disjoint W1–W4 (cold start) | 671/112361 = 0.597% [0.553, 0.644] | 50/80 |
| S5_full | ACI, 14-day delayed labels | honest (all) | orig 65/15/20 (entity-disjoint) | 100/19868 = 0.503% [0.410, 0.612] | 11/20 |
| S5_full | uncorrected global cal quantile | honest (all) | time-only T1–T4 (PRIMARY) | 2614/401992 = 0.650% [0.626, 0.676] | 59/80 |
| S5_full | uncorrected global cal quantile | honest (all) | entity-disjoint W1–W4 (cold start) | 782/112361 = 0.696% [0.648, 0.746] | 54/80 |
| S5_full | uncorrected global cal quantile | honest (all) | orig 65/15/20 (entity-disjoint) | 149/19868 = 0.750% [0.635, 0.880] | 13/20 |

Per-window detail, primary protocol, S5_full, gamma = 0.65:

| method | population | T1 | T2 | T3 | T4 |
|---|---|---|---|---|---|
| Mondrian conformal | honest (all) | 493/82458 = 0.598% [0.546, 0.653] | 481/94275 = 0.510% [0.466, 0.558] | 535/106668 = 0.502% [0.460, 0.546] | 617/118591 = 0.520% [0.480, 0.563] |
| Mondrian conformal | honest APPAREL_BRACKET | 133/28157 = 0.472% [0.396, 0.560] | 116/32681 = 0.355% [0.293, 0.426] | 171/36654 = 0.467% [0.399, 0.542] | 197/40996 = 0.481% [0.416, 0.552] |
| Mondrian conformal | honest GENERAL | 360/54301 = 0.663% [0.596, 0.735] | 365/61594 = 0.593% [0.534, 0.656] | 364/70014 = 0.520% [0.468, 0.576] | 420/77595 = 0.541% [0.491, 0.595] |
| Mondrian conformal | honest with prior orders | 371/58051 = 0.639% [0.576, 0.707] | 398/72620 = 0.548% [0.496, 0.604] | 464/86299 = 0.538% [0.490, 0.589] | 558/100668 = 0.554% [0.509, 0.602] |
| Mondrian conformal | honest first order | 122/24407 = 0.500% [0.415, 0.597] | 83/21655 = 0.383% [0.305, 0.475] | 71/20369 = 0.349% [0.272, 0.439] | 59/17923 = 0.329% [0.251, 0.424] |
| History-aware Mondrian | honest (all) | 380/82458 = 0.461% [0.416, 0.509] | 372/94275 = 0.395% [0.356, 0.437] | 470/106668 = 0.441% [0.402, 0.482] | 526/118591 = 0.444% [0.407, 0.483] |
| History-aware Mondrian | honest APPAREL_BRACKET | 85/28157 = 0.302% [0.241, 0.373] | 81/32681 = 0.248% [0.197, 0.308] | 157/36654 = 0.428% [0.364, 0.501] | 177/40996 = 0.432% [0.371, 0.500] |
| History-aware Mondrian | honest GENERAL | 295/54301 = 0.543% [0.483, 0.609] | 291/61594 = 0.472% [0.420, 0.530] | 313/70014 = 0.447% [0.399, 0.499] | 349/77595 = 0.450% [0.404, 0.499] |
| History-aware Mondrian | honest with prior orders | 271/58051 = 0.467% [0.413, 0.526] | 317/72620 = 0.437% [0.390, 0.487] | 401/86299 = 0.465% [0.420, 0.512] | 465/100668 = 0.462% [0.421, 0.506] |
| History-aware Mondrian | honest first order | 109/24407 = 0.447% [0.367, 0.538] | 55/21655 = 0.254% [0.191, 0.330] | 69/20369 = 0.339% [0.264, 0.429] | 61/17923 = 0.340% [0.260, 0.437] |
| ACI, immediate labels | honest (all) | 403/82458 = 0.489% [0.442, 0.539] | 472/94275 = 0.501% [0.457, 0.548] | 520/106668 = 0.487% [0.447, 0.531] | 587/118591 = 0.495% [0.456, 0.537] |
| ACI, 14-day delayed labels | honest (all) | 530/82458 = 0.643% [0.589, 0.700] | 588/94275 = 0.624% [0.574, 0.676] | 634/106668 = 0.594% [0.549, 0.642] | 772/118591 = 0.651% [0.606, 0.698] |
| uncorrected global cal quantile | honest (all) | 618/82458 = 0.749% [0.692, 0.811] | 616/94275 = 0.653% [0.603, 0.707] | 687/106668 = 0.644% [0.597, 0.694] | 708/118591 = 0.597% [0.554, 0.643] |

## Financial: net $ saved per 10k returns (gamma = 0.65, default cost constants)

| policy | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| static rules → manual hold (naive baseline) | 9696 ± 1124 | 5933 ± 1272 | 6923 ± 3316 |
| static rules → best single action (chosen on cal) | 26368 ± 806 | 11183 ± 1212 | 12695 ± 2488 |
| binary ML p≥0.5 → manual hold (naive baseline) | 53419 ± 1956 | 45701 ± 2189 | 55866 ± 5769 |
| S1 base: best threshold + single action (cal) | 70021 ± 1890 | 56650 ± 2676 | 67072 ± 5939 |
| S1 base: LTV + conformal 4-action policy | 103045 ± 1898 | 88496 ± 2741 | 100776 ± 6765 |
| S5 full: best threshold + single action (cal) | 88598 ± 1890 | 59236 ± 2657 | 70345 ± 5979 |
| S5 full: LTV + conformal 4-action policy | 112168 ± 1781 | 88302 ± 2579 | 102861 ± 6641 |
| S5 full: same policy gated by the other Mondrian controller | 112460 ± 1818 | 88391 ± 2560 | 102768 ± 6608 |

Paired differences:

| comparison | time-only T1–T4 (PRIMARY) | entity-disjoint W1–W4 (cold start) | orig 65/15/20 (entity-disjoint) |
|---|---|---|---|
| S5 policy − S5 best single action (policy value, same model) | 23570 ± 645 | 29066 ± 1216 | 32516 ± 3185 |
| S1 policy − S1 best single action (policy value, same model) | 33024 ± 818 | 31846 ± 1205 | 33704 ± 3179 |
| S5 policy − S1 policy (feature value under the policy) | 9123 ± 553 | -194 ± 1042 | 2085 ± 1334 |
| S5 best single − S1 best single (feature value, fair baseline) | 18577 ± 1085 | 2586 ± 1136 | 3273 ± 2868 |
| S1 best single − binary p≥0.5 manual hold (strawman gap) | 16602 ± 1297 | 10950 ± 2042 | 11205 ± 3490 |
| S5 policy − rules best single action | 85800 ± 1399 | 77119 ± 2846 | 90166 ± 6377 |

Best single action chosen on cal (S5, primary protocol): {'WAREHOUSE_SCAN_HOLD': 13, 'PHOTO_ID_STEP_UP': 67}

## Cost-constant sensitivity (gamma = 0.65, primary protocol T1–T4)

Every policy and baseline is re-optimized under the scenario's constants and evaluated under the same constants.

| scenario | S5 policy | S5 best single action | Δ policy − best single (S5) | Δ policy − best single (S1) | Δ S5 − S1 policy | Δ S5 − S1 best single |
|---|---|---|---|---|---|---|
| default | 112168 ± 1781 | 88598 ± 1890 | 23570 ± 645 | 33024 ± 818 | 9123 ± 553 | 18577 ± 1085 |
| churn_x0.5 | 119097 ± 1802 | 98622 ± 1937 | 20474 ± 484 | 28077 ± 541 | 7215 ± 508 | 14818 ± 768 |
| churn_x2 | 103024 ± 1653 | 77511 ± 1767 | 25513 ± 949 | 35095 ± 1041 | 10607 ± 657 | 20189 ± 1210 |
| ops_x2 | 104832 ± 1708 | 84532 ± 1874 | 20300 ± 797 | 28848 ± 816 | 9685 ± 561 | 18232 ± 972 |
| recovery_x0.75 | 79747 ± 1295 | 62101 ± 1392 | 17646 ± 602 | 24921 ± 805 | 7561 ± 480 | 14836 ± 901 |
