# RETRACE claims after multi-seed, rolling-window re-evaluation (v2)

**Data.** Everything below comes from the synthetic generator (`retrace/data.py`). That includes the base features and the labels, not only the telemetry. No result here has been checked on real merchant data.

**Protocol.** 20 generator seeds (0–19); each seed sets the generator, the telemetry and the model. α = 0.005. Primary γ = 0.65.

Three evaluation protocols, each using 4 rolling windows (60-day tests starting on days 125, 185, 245 and 305; 45-day calibration windows immediately before each; expanding training sets):

- **Time-only, T1–T4 (PRIMARY, production).** Splits by time only. Returning customers stay in test (42–70% of test rows), as do new accounts linked to known devices or addresses. Features are causal, graph labels mature after 14 days, and no entity IDs are model inputs.
- **Entity-disjoint, W1–W4 (cold start).** Every account, device, address and payment token in test is unseen. This is a stress test, not the production setting.
- **orig.** The published single 65/15/20 entity-disjoint split.

**Statistics.**
- Continuous metrics: mean ± 95% t-CI over seeds, with the seed as the unit (each seed first averaged over its windows).
- Comparisons: paired per-seed differences.
- FPRs and recalls: pooled k/n with exact Clopper–Pearson 95% intervals, plus how many of the 80 (seed, window) runs exceeded α.

**Reproduce:**
```
python scripts/robustness_eval.py --seeds 20 --jobs 4
python scripts/analyze_robustness.py
python scripts/mondrian_groups_eval.py --seeds 20 --jobs 4
```
Full tables are in `summary.md`. Seed 42's orig split reproduces `retrace_results.json` exactly.

---

## Claims that survive

**1. History and graph features are the largest real gain, and they don't depend on the synthetic telemetry.**
- Primary protocol, base + graph/sequence features vs base:
  - PR-AUC: **+11.0 ± 0.6 pts**
  - Recall at the conformal operating point: **+5.4 ± 0.6 pts**
  - LTV-policy net: **+$8.7k ± 0.7k per 10k returns**
- With the telemetry replaced by pure noise (γ = 0) the gain is unchanged: +11.1 ± 0.6 PR-AUC, +5.1 ± 0.7 recall.
- The gain holds in every window and for both subpopulations: S5 − S1 PR-AUC is +15.6 ± 0.8 for returning customers and +8.6 ± 0.6 for new accounts.
- *Scope.* It disappears in the cold-start protocol (+1.7 ± 0.7 PR-AUC; recall +0.9 ± 1.0, not significant). The signal is account history and shared infrastructure, which the cold-start protocol removes by construction.
- *Caveat.* How big the gain is depends on how persistent abuse is per account in the generator (45–68% of orders for abusive archetypes). Real repeat-abuse rates have to be measured.

**2. Conformal calibration is needed, and an uncorrected calibration quantile does not hold α under temporal shift.**
- Uncorrected global quantile: 0.66% [0.64, 0.69] (time-only) and 0.78% [0.73, 0.84] (cold start).

**3. Mondrian conformal control with history-aware groups keeps honest-shopper FPR ≤ α in every subpopulation tested (primary protocol, γ = 0.65).**
- Groups are {apparel-bracket, general} × {has prior order, first order}, all available at scoring time.
- Full model:

  | population | FPR, pooled [CP95] |
  |---|---|
  | all honest | 1705/401339 = 0.425% [0.405, 0.445] |
  | honest returning | 0.425% [0.400, 0.452] |
  | honest new | 0.424% [0.393, 0.457] |
  | honest with history | 0.443% [0.420, 0.467] |
  | honest first order | 0.356% [0.317, 0.399] |

- Cost: recall falls from 31.8% to 30.1% (still +4.1 pts over the base model under the same groups).
- *Qualifiers.*
  - This holds in expectation, not per deployment: 20 of 80 runs exceeded α.
  - This fix was only tested at γ = 0.65.

**4. In the cold-start setting the published apparel/general Mondrian groups also hold α.**
- Full model, all honest: 0.424% [0.387, 0.464]. Apparel group: 0.350% [0.293, 0.414].
- In the original split: 0.311% [0.239, 0.397].

**5. The LTV-aware four-action policy beats a fair single-action baseline.**
- The fair baseline picks its threshold and single action on the calibration window to maximise net dollars. The policy uses the same model.
- Primary protocol, full model: **+$24.3k ± 0.6k per 10k returns**. Base model: +$33.8k ± 0.7k.
- This holds under every cost scenario tried (churn ×0.5 or ×2, ops ×2, recovery ×0.75): +$18k to +$27k.
- *Qualifiers.*
  - The published comparison (rules or p ≥ 0.5 forced onto manual hold) overstated the advantage: about $45k vs about $24–34k.
  - The dollar figures come from assumed action costs and recovery rates.

**6. A random split reports higher PR-AUC than the original strict split.**
- Base features: +4.1 ± 2.9 pts. Full features: +13.4 ± 2.4 pts.
- The strict test set also changes the population (new entities only), so the gap is not purely leakage.

**7. The synthetic telemetry adds PR-AUC in proportion to γ, by construction, but adds nothing at the operating point.**
- S5 vs base + graph, PR-AUC: −0.7 (γ = 0), −0.2 (0.35), +1.5 (0.65), +3.9 (1.0) pts.
- S5 − S4 recall at the conformal point: −0.6 ± 0.4 pts at γ = 0.65.
- Each telemetry feature is a noisy copy of one latent `z ~ N(γy, 1)`. Even knowing `z` exactly gives about 2.7% recall at 0.5% FPR when γ = 0.65.

## Claims that do not survive

| Claim | Evidence (20 seeds) |
|---|---|
| ACI holds honest FPR ≤ α under drift | With immediate labels it lands on α: 0.486% [0.465, 0.508]. With a realistic **14-day label delay it breaks α: 0.597% [0.573, 0.621]**, 60 of 80 runs above α. Static Mondrian conformal does better. |
| Published apparel/general Mondrian groups protect every group (production setting) | Time-only, full model: GENERAL group 0.535% [0.507, 0.564]; honest customers with history 0.535% [0.510, 0.561]. Fixed by claim 3. |
| Telemetry improves recall at 0.5% / 1% FPR (published 33.6 → 38.3%) | No gain in any protocol. At the conformal point, S2 − S1 is −0.8 ± 0.3 pts (primary). |
| Physical logistics deltas are the largest detection lift | +1.4 ± 0.2 PR-AUC, against +10.3 ± 0.6 for graph/history (primary). |
| Exoneration signals help | S5 − S4 PR-AUC +0.04 ± 0.14 pts; recall −0.6 ± 0.4 pts. |
| Apparel-bracket FPR = 0.00% | Never zero once pooled (0.31–0.42% depending on protocol). |
| Single-seed numbers (0.194% FPR, $113k, 5.6× rules, +43.2%) | Draws from a wide distribution. Per-seed honest flags in orig range from 0/1008 to 11/1000. |

## Not evaluated

- The neuro-symbolic verifier: a deterministic rule engine with no statistical claim.
- The Kaggle path: `_standardize_columns` makes up random dates and customer IDs when they're missing, so the temporal and entity protocols would be meaningless on it as written.
