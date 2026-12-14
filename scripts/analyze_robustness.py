#!/usr/bin/env python3
"""
Summarize results/robustness/runs.json produced by robustness_eval.py.

Protocols
  PRIMARY    time-only rolling windows T1..T4 (production scoring population)
  COLD-START entity-disjoint rolling windows W1..W4 (every test entity unseen)
  ORIG       the original single 65/15/20 entity-disjoint split

Continuous metrics: the independent unit is the generator seed. For a
multi-window protocol each seed's value is the mean over its windows. Reported
as mean ± 95% t-interval half-width across seeds; comparisons are paired
per-seed differences.

FPRs and recalls: pooled counts k/n (summed over seeds and windows) with exact
Clopper–Pearson 95% intervals, plus the number of individual (seed, window)
runs whose empirical FPR exceeds alpha.
"""

import argparse
import json
import numpy as np
from scipy import stats

PROTOCOLS = {
    "time-only T1–T4 (PRIMARY)": ["T1", "T2", "T3", "T4"],
    "entity-disjoint W1–W4 (cold start)": ["W1", "W2", "W3", "W4"],
    "orig 65/15/20 (entity-disjoint)": ["orig"],
}
PRIMARY = PROTOCOLS["time-only T1–T4 (PRIMARY)"]
STAGES = ["S1_base", "S2_logistics", "S3_session_text", "S4_graph_seq", "S5_full", "S1g_base_plus_graph"]
DELTAS = [("S2_logistics", "S1_base"), ("S3_session_text", "S2_logistics"),
          ("S4_graph_seq", "S3_session_text"), ("S5_full", "S4_graph_seq"),
          ("S1g_base_plus_graph", "S1_base"), ("S5_full", "S1_base")]
GAMMAS = ["0.0", "0.35", "0.65", "1.0"]


def tci(x):
    x = np.asarray([v for v in x if v is not None and not np.isnan(v)], float)
    n = len(x)
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n) if n > 1 else float("nan")
    return x.mean(), h


def fmt(x, scale=1.0, d=4):
    m, h = tci(np.asarray(x, float) * scale)
    return f"{m:.{d}f} ± {h:.{d}f}"


def cp(k, n):
    if n == 0:
        return float("nan"), float("nan")
    lo = stats.beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return lo, hi


def fmt_kn(k, n, d=3):
    lo, hi = cp(k, n)
    return f"{k}/{n} = {100*k/max(n,1):.{d}f}% [{100*lo:.{d}f}, {100*hi:.{d}f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/robustness/runs.json")
    ap.add_argument("--out", default="results/robustness/summary.md")
    ap.add_argument("--controller", choices=["history", "apparel2"], default="history",
                    help="Mondrian controller that defines the operating point and gates manual holds")
    args = ap.parse_args()
    REC = "mondrianH_tp_kn" if args.controller == "history" else "mondrian_tp_kn"
    NET = "policyH_net_per_10k" if args.controller == "history" else "policy_net_per_10k"
    SCP = "policyH" if args.controller == "history" else "policy"
    CTL = ("history-aware Mondrian {apparel, general} x {has prior order, first order}"
           if args.controller == "history" else "Mondrian {apparel, general}")
    D = json.load(open(args.runs))
    runs, alpha = D["runs"], D["config"]["alpha"]
    L = []
    P = L.append

    def sp(r, g, s):
        return r["gammas"][g]["splits"][s]

    def per_seed(g, splits, fn):
        out = []
        for r in runs:
            v = [fn(sp(r, g, s)) for s in splits]
            v = [x for x in v if x is not None]
            out.append(np.mean(v) if v else np.nan)
        return out

    def pooled(g, splits, stage, key):
        k = n = ex = rn = 0
        for r in runs:
            for s in splits:
                kk, nn = sp(r, g, s)["stages"][stage][key]
                k += kk; n += nn
                if nn:
                    rn += 1; ex += (kk / nn) > alpha
        return k, n, ex, rn

    def rate(stage, key):
        return lambda x: x["stages"][stage][key][0] / max(x["stages"][stage][key][1], 1)

    P(f"# RETRACE robustness: {len(runs)} generator seeds ({runs[0]['seed']}–{runs[-1]['seed']}), alpha = {alpha}\n")
    P(f"Operating point and manual-hold gating: **{CTL}**.\n")
    P("Continuous metrics: mean ± 95% t-CI half-width across seeds (paired per-seed for Δ). "
      "Rates: pooled k/n with exact Clopper–Pearson 95% CI. Δ PR-AUC and Δ recall in percentage points.\n")

    # ---------------- split sizes
    P("## Split sizes (gamma = 0.65, mean across seeds)\n")
    P("| split | train | cal | test | test honest | test abuse | test returning customers | cal honest | cal honest apparel |")
    P("|---|---|---|---|---|---|---|---|---|")
    for s in ["T1", "T2", "T3", "T4", "W1", "W2", "W3", "W4", "orig"]:
        g = [sp(r, "0.65", s) for r in runs]
        m = lambda f: np.mean([f(x) for x in g])
        P(f"| {s} | {m(lambda x: x['stats']['train_rows']):.0f} | {m(lambda x: x['stats']['cal_rows']):.0f} | "
          f"{m(lambda x: x['n_test']):.0f} | {m(lambda x: x['n_honest']):.0f} | {m(lambda x: x['n_abuse']):.0f} | "
          f"{m(lambda x: x['n_test_returning']):.0f} ({100*m(lambda x: x['n_test_returning']/x['n_test']):.0f}%) | "
          f"{m(lambda x: x['n_cal_honest']):.0f} | {m(lambda x: x['n_cal_honest_apparel']):.0f} |")

    # ---------------- ablation
    for g in ["0.65", "0.0"]:
        tag = " — PLACEBO: telemetry is pure noise" if g == "0.0" else ""
        P(f"\n## Ablation (gamma = {g}{tag})\n")
        P("PR-AUC:\n")
        P("| stage | " + " | ".join(PROTOCOLS) + " | " + " | ".join(PRIMARY) + " |")
        P("|---|" + "---|" * (len(PROTOCOLS) + len(PRIMARY)))
        for st in STAGES:
            f = lambda x, st=st: x["stages"][st]["pr_auc"]
            P(f"| {st} | " + " | ".join(fmt(per_seed(g, ss, f)) for ss in PROTOCOLS.values())
              + " | " + " | ".join(fmt(per_seed(g, [w], f)) for w in PRIMARY) + " |")
        for metric, lab, f_of in [
            ("pr_auc", "Δ PR-AUC (pts)", lambda a, b: (lambda x: x["stages"][a]["pr_auc"] - x["stages"][b]["pr_auc"])),
            ("rec", "Δ recall at Mondrian conformal operating point (pts)",
             lambda a, b: (lambda x: rate(a, REC)(x) - rate(b, REC)(x))),
            ("net", "Δ net $/10k, LTV+conformal policy",
             lambda a, b: (lambda x: x["stages"][a][NET] - x["stages"][b][NET])),
        ]:
            P(f"\n{lab}:\n")
            P("| delta | " + " | ".join(PROTOCOLS) + " | " + " | ".join(PRIMARY) + " |")
            P("|---|" + "---|" * (len(PROTOCOLS) + len(PRIMARY)))
            sc, d = (1, 0) if metric == "net" else (100, 2)
            for a, b in DELTAS:
                f = f_of(a, b)
                P(f"| {a} − {b} | " + " | ".join(fmt(per_seed(g, ss, f), sc, d) for ss in PROTOCOLS.values())
                  + " | " + " | ".join(fmt(per_seed(g, [w], f), sc, d) for w in PRIMARY) + " |")
        P("\nRecall at Mondrian conformal operating point (pooled):\n")
        P("| stage | " + " | ".join(PROTOCOLS) + " |")
        P("|---|" + "---|" * len(PROTOCOLS))
        for st in ["S1_base", "S4_graph_seq", "S5_full", "S1g_base_plus_graph"]:
            cells = []
            for ss in PROTOCOLS.values():
                k, n, _, _ = pooled(g, ss, st, REC)
                cells.append(fmt_kn(k, n, 2))
            P(f"| {st} | " + " | ".join(cells) + " |")

    # ---------------- returning vs new
    P("\n## Returning customers vs new accounts (time-only T1–T4, gamma = 0.65)\n")
    P("| stage | subpopulation | PR-AUC | controller | recall at conformal point (pooled) | honest FPR (pooled) | runs>α |")
    P("|---|---|---|---|---|---|---|")
    for st in ["S1_base", "S4_graph_seq", "S5_full"]:
        for sub in ["returning", "new"]:
            for ctl, pre in (("apparel2", "mondrian"), ("history", "mondrianH")):
                k, n, _, _ = pooled("0.65", PRIMARY, st, f"{pre}_tp_{sub}_kn")
                kf, nf, ex, rn = pooled("0.65", PRIMARY, st, f"{pre}_fp_honest_{sub}_kn")
                P(f"| {st} | {sub} | {fmt(per_seed('0.65', PRIMARY, lambda x, st=st, sub=sub: x['stages'][st][f'pr_auc_{sub}']))} | {ctl} | "
                  f"{fmt_kn(k, n, 2)} | {fmt_kn(kf, nf)} | {ex}/{rn} |")
    for sub in ["returning", "new"]:
        f = lambda x, sub=sub: (x["stages"]["S5_full"][f"pr_auc_{sub}"] or np.nan) - (x["stages"]["S1_base"][f"pr_auc_{sub}"] or np.nan)
        P(f"\nΔ PR-AUC S5 − S1 on {sub}: {fmt(per_seed('0.65', PRIMARY, f), 100, 2)} pts")

    # ---------------- sensitivity
    P("\n## Signal-strength sensitivity\n")
    P("| gamma | protocol | S5 PR-AUC | Δ PR-AUC S5−S1 | Δ PR-AUC S5−S4 (telemetry beyond graph) | Δ recall@conformal S5−S1 | Δ net $/10k S5−S1 |")
    P("|---|---|---|---|---|---|---|")
    for g in GAMMAS:
        for pn, ss in PROTOCOLS.items():
            if pn.startswith("orig"):
                continue
            P(f"| {g} | {pn} | {fmt(per_seed(g, ss, lambda x: x['stages']['S5_full']['pr_auc']))} | "
              f"{fmt(per_seed(g, ss, lambda x: x['stages']['S5_full']['pr_auc'] - x['stages']['S1_base']['pr_auc']), 100, 2)} | "
              f"{fmt(per_seed(g, ss, lambda x: x['stages']['S5_full']['pr_auc'] - x['stages']['S1g_base_plus_graph']['pr_auc']), 100, 2)} | "
              f"{fmt(per_seed(g, ss, lambda x: rate('S5_full', REC)(x) - rate('S1_base', REC)(x)), 100, 2)} | "
              f"{fmt(per_seed(g, ss, lambda x: x['stages']['S5_full'][NET] - x['stages']['S1_base'][NET]), 1, 0)} |")
    P("\n(The 'beyond graph' column compares S5 with base + graph features only, isolating the synthetic telemetry's contribution.)")

    # ---------------- leakage
    P("\n## Leakage diagnostic (gamma = 0.65): random 80/20 vs original strict split\n")
    for k in ["leakage_base", "leakage_full"]:
        v = lambda f: [r["gammas"]["0.65"][k][f] for r in runs]
        P(f"- **{k}**: random PR-AUC {fmt(v('random_split_pr_auc'))}, strict {fmt(v('strict_split_pr_auc'))}, "
          f"gap {fmt(v('pr_auc_inflation_pts'), 1, 2)} pts; ROC random {fmt(v('random_split_roc_auc'))}, strict {fmt(v('strict_split_roc_auc'))}")

    # ---------------- FPR
    methods = [
        ("Mondrian conformal", "honest (all)", "mondrian_fp_honest_kn"),
        ("Mondrian conformal", "honest APPAREL_BRACKET", "mondrian_fp_apparel_kn"),
        ("Mondrian conformal", "honest GENERAL", "mondrian_fp_general_kn"),
        ("Mondrian conformal", "honest with prior orders", "mondrian_fp_hist_kn"),
        ("Mondrian conformal", "honest first order", "mondrian_fp_first_kn"),
        ("History-aware Mondrian", "honest (all)", "mondrianH_fp_honest_kn"),
        ("History-aware Mondrian", "honest APPAREL_BRACKET", "mondrianH_fp_apparel_kn"),
        ("History-aware Mondrian", "honest GENERAL", "mondrianH_fp_general_kn"),
        ("History-aware Mondrian", "honest with prior orders", "mondrianH_fp_hist_kn"),
        ("History-aware Mondrian", "honest first order", "mondrianH_fp_first_kn"),
        ("ACI, immediate labels", "honest (all)", "aci_fp_honest_kn"),
        ("ACI, 14-day delayed labels", "honest (all)", "aci_delayed_fp_honest_kn"),
        ("uncorrected global cal quantile", "honest (all)", "calq_fp_honest_kn"),
    ]
    for g in ["0.65", "0.0", "1.0"]:
        P(f"\n## Honest-shopper FPR as counts (gamma = {g}); target alpha = {100*alpha:.2f}%\n")
        P("| model | method | population | protocol | pooled k/n (%) [CP95] | runs>α |")
        P("|---|---|---|---|---|---|")
        for stage in (["S1_base", "S5_full"] if g == "0.65" else ["S5_full"]):
            for meth, pop, key in methods:
                for pn, ss in PROTOCOLS.items():
                    k, n, ex, rn = pooled(g, ss, stage, key)
                    P(f"| {stage} | {meth} | {pop} | {pn} | {fmt_kn(k, n)} | {ex}/{rn} |")
    P("\nPer-window detail, primary protocol, S5_full, gamma = 0.65:\n")
    P("| method | population | " + " | ".join(PRIMARY) + " |")
    P("|---|---|" + "---|" * len(PRIMARY))
    for meth, pop, key in methods:
        P(f"| {meth} | {pop} | " + " | ".join(fmt_kn(*pooled("0.65", [w], "S5_full", key)[:2]) for w in PRIMARY) + " |")

    # ---------------- financial
    P("\n## Financial: net $ saved per 10k returns (gamma = 0.65, default cost constants)\n")
    fins = {
        "static rules → manual hold (naive baseline)": lambda x: x["rules_net_per_10k"],
        "static rules → best single action (chosen on cal)": lambda x: x["rules_best_action_scenarios"]["default"]["net"],
        "binary ML p≥0.5 → manual hold (naive baseline)": lambda x: x["binary_p50_net_per_10k"],
        "S1 base: best threshold + single action (cal)": lambda x: x["stages"]["S1_base"]["fin_scenarios"]["default"]["best_single_action_threshold"],
        "S1 base: LTV + conformal 4-action policy": lambda x: x["stages"]["S1_base"][NET],
        "S5 full: best threshold + single action (cal)": lambda x: x["stages"]["S5_full"]["fin_scenarios"]["default"]["best_single_action_threshold"],
        "S5 full: LTV + conformal 4-action policy": lambda x: x["stages"]["S5_full"][NET],
        "S5 full: same policy gated by the other Mondrian controller": lambda x: x["stages"]["S5_full"]["policy_net_per_10k" if NET == "policyH_net_per_10k" else "policyH_net_per_10k"],
    }
    P("| policy | " + " | ".join(PROTOCOLS) + " |")
    P("|---|" + "---|" * len(PROTOCOLS))
    for name, f in fins.items():
        P(f"| {name} | " + " | ".join(fmt(per_seed("0.65", ss, f), 1, 0) for ss in PROTOCOLS.values()) + " |")
    P("\nPaired differences:\n")
    P("| comparison | " + " | ".join(PROTOCOLS) + " |")
    P("|---|" + "---|" * len(PROTOCOLS))
    comps = [
        ("S5 policy − S5 best single action (policy value, same model)", "S5 full: LTV + conformal 4-action policy", "S5 full: best threshold + single action (cal)"),
        ("S1 policy − S1 best single action (policy value, same model)", "S1 base: LTV + conformal 4-action policy", "S1 base: best threshold + single action (cal)"),
        ("S5 policy − S1 policy (feature value under the policy)", "S5 full: LTV + conformal 4-action policy", "S1 base: LTV + conformal 4-action policy"),
        ("S5 best single − S1 best single (feature value, fair baseline)", "S5 full: best threshold + single action (cal)", "S1 base: best threshold + single action (cal)"),
        ("S1 best single − binary p≥0.5 manual hold (strawman gap)", "S1 base: best threshold + single action (cal)", "binary ML p≥0.5 → manual hold (naive baseline)"),
        ("S5 policy − rules best single action", "S5 full: LTV + conformal 4-action policy", "static rules → best single action (chosen on cal)"),
    ]
    for lab, a, b in comps:
        f = lambda x, a=a, b=b: fins[a](x) - fins[b](x)
        P(f"| {lab} | " + " | ".join(fmt(per_seed("0.65", ss, f), 1, 0) for ss in PROTOCOLS.values()) + " |")
    from collections import Counter
    acts = Counter(sp(r, "0.65", s)["stages"]["S5_full"]["fin_scenarios"]["default"]["best_single_action"] for r in runs for s in PRIMARY)
    P(f"\nBest single action chosen on cal (S5, primary protocol): {dict(acts)}")

    P("\n## Cost-constant sensitivity (gamma = 0.65, primary protocol T1–T4)\n")
    P("Every policy and baseline is re-optimized under the scenario's constants and evaluated under the same constants.\n")
    P("| scenario | S5 policy | S5 best single action | Δ policy − best single (S5) | Δ policy − best single (S1) | Δ S5 − S1 policy | Δ S5 − S1 best single |")
    P("|---|---|---|---|---|---|---|")
    for sc in sp(runs[0], "0.65", "T1")["stages"]["S5_full"]["fin_scenarios"]:
        F = lambda st, key, sc=sc: (lambda x: x["stages"][st]["fin_scenarios"][sc][key])
        P(f"| {sc} | {fmt(per_seed('0.65', PRIMARY, F('S5_full', SCP)), 1, 0)} | "
          f"{fmt(per_seed('0.65', PRIMARY, F('S5_full', 'best_single_action_threshold')), 1, 0)} | "
          f"{fmt(per_seed('0.65', PRIMARY, lambda x: F('S5_full', SCP)(x) - F('S5_full', 'best_single_action_threshold')(x)), 1, 0)} | "
          f"{fmt(per_seed('0.65', PRIMARY, lambda x: F('S1_base', SCP)(x) - F('S1_base', 'best_single_action_threshold')(x)), 1, 0)} | "
          f"{fmt(per_seed('0.65', PRIMARY, lambda x: F('S5_full', SCP)(x) - F('S1_base', SCP)(x)), 1, 0)} | "
          f"{fmt(per_seed('0.65', PRIMARY, lambda x: F('S5_full', 'best_single_action_threshold')(x) - F('S1_base', 'best_single_action_threshold')(x)), 1, 0)} |")

    txt = "\n".join(L) + "\n"
    open(args.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
