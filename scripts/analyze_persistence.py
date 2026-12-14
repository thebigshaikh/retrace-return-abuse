#!/usr/bin/env python3
"""Summarize results/robustness/persistence_sweep.json (see persistence_sweep.py)."""

import argparse
import json
import numpy as np
from scipy import stats


def tci(x):
    x = np.asarray(x, float)
    return x.mean(), stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def fmt(x, s=1.0, d=2):
    m, h = tci(np.asarray(x) * s)
    return f"{m:.{d}f} ± {h:.{d}f}"


def cp(k, n):
    lo = stats.beta.ppf(0.025, k, n - k + 1) if k else 0.0
    hi = stats.beta.ppf(0.975, k + 1, n - k)
    return f"{k}/{n} = {100*k/n:.3f}% [{100*lo:.3f}, {100*hi:.3f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/robustness/persistence_sweep.json")
    ap.add_argument("--out", default="results/robustness/persistence_summary.md")
    a = ap.parse_args()
    D = json.load(open(a.runs))
    runs = D["runs"]
    W = ["T1", "T2", "T3", "T4"]
    rate = lambda st, k: (lambda x: x["stages"][st][k][0] / max(x["stages"][st][k][1], 1))
    ps = lambda rho, f: [np.mean([f(r["rho"][rho][w]) for w in W]) for r in runs]
    L = [f"# Abuse-persistence sweep ({len(runs)} seeds, time-only T1–T4, gamma = {D['config']['gamma']}, history-aware Mondrian)\n",
         "rho = 1: default generator (abuse tied to account archetype); rho = 0: labels independent of account "
         "(same prevalence and abuse-type mix). Mean ± 95% t-CI across seeds; Δ are paired S1g − S1 "
         "(graph/history features added to base).\n",
         "| rho | prevalence | S1 PR-AUC | S1g PR-AUC | Δ PR-AUC (pts) | Δ recall at conformal point (pts) | Δ net $/10k | S1g honest FPR (pooled) |",
         "|---|---|---|---|---|---|---|---|"]
    for rho in [str(r) for r in D["rhos"]]:
        pr = lambda st: (lambda x: x["stages"][st]["pr_auc"])
        k = sum(r["rho"][rho][w]["stages"]["S1g_base_plus_graph"]["mondrianH_fp_honest_kn"][0] for r in runs for w in W)
        n = sum(r["rho"][rho][w]["stages"]["S1g_base_plus_graph"]["mondrianH_fp_honest_kn"][1] for r in runs for w in W)
        L.append(
            f"| {rho} | {np.mean(ps(rho, lambda x: x['prevalence'])):.3f} | {fmt(ps(rho, pr('S1_base')), 1, 4)} | "
            f"{fmt(ps(rho, pr('S1g_base_plus_graph')), 1, 4)} | "
            f"{fmt(ps(rho, lambda x: pr('S1g_base_plus_graph')(x) - pr('S1_base')(x)), 100)} | "
            f"{fmt(ps(rho, lambda x: rate('S1g_base_plus_graph', 'mondrianH_tp_kn')(x) - rate('S1_base', 'mondrianH_tp_kn')(x)), 100)} | "
            f"{fmt(ps(rho, lambda x: x['stages']['S1g_base_plus_graph']['policyH_net_per_10k'] - x['stages']['S1_base']['policyH_net_per_10k']), 1, 0)} | "
            f"{cp(k, n)} |")
    txt = "\n".join(L) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
