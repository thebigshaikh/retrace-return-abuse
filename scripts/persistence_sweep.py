#!/usr/bin/env python3
"""
Abuse-persistence sweep: how much of the history/graph gain is a consequence of
the generator making abuse persistent per account?

abuse_persistence rho in {0, 0.25, 0.5, 0.75, 1.0} (1.0 = default generator;
0.0 = labels independent of account, same prevalence and abuse-type mix).
Primary time-only protocol (T1..T4), gamma = 0.65, stages S1 (base), S1g
(base + graph/sequence) and S5 (full), history-aware Mondrian controller.

Usage:
    python scripts/persistence_sweep.py --seeds 20 --jobs 4
"""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
import robustness_eval as R
from retrace.data import load_or_generate_dataset, augment_multi_signal_telemetry
from retrace.graph_seq import CausalTemporalGraphSequenceEncoder

RHOS = (0.0, 0.25, 0.5, 0.75, 1.0)
KEEP = ("pr_auc", "mondrianH_tp_kn", "mondrianH_fp_honest_kn", "policyH_net_per_10k")


def run_seed(seed, n_rows, alpha, gamma):
    rec = {"seed": seed, "rho": {}}
    for rho in RHOS:
        base_df = load_or_generate_dataset(n_rows=n_rows, seed=seed, abuse_persistence=rho)
        base_cols = [c for c in R.BASE_COLS if c in base_df.columns]
        aug = augment_multi_signal_telemetry(base_df, signal_strength=gamma, seed=seed)
        gs = CausalTemporalGraphSequenceEncoder(label_delay_days=14).transform(aug)
        full = pd.concat([aug.reset_index(drop=True), gs.reset_index(drop=True)], axis=1)
        gcols = list(gs.columns)
        stages = {
            "S1_base": base_cols,
            "S1g_base_plus_graph": base_cols + gcols,
            "S5_full": base_cols + R.LOGISTICS_COLS + R.SESSION_TEXT_COLS + gcols + R.EXON_COLS,
        }
        splits = {}
        for w, (a, b) in R.ROLLING_WINDOWS.items():
            tr, ca, te, _ = R.time_only_split(full, a, b)
            out = R._eval_split(tr, ca, te, stages, alpha, seed, fin_stages=())
            splits["T" + w[1:]] = {
                "prevalence": out["stages"]["S1_base"]["prevalence"],
                "stages": {k: {m: v[m] for m in KEEP} for k, v in out["stages"].items()},
            }
        rec["rho"][str(rho)] = splits
    print(f"[seed {seed}] done", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--rows", type=int, default=30000)
    ap.add_argument("--alpha", type=float, default=0.005)
    ap.add_argument("--gamma", type=float, default=0.65)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default="results/robustness/persistence_sweep.json")
    a = ap.parse_args()
    seeds = list(range(a.seed_offset, a.seed_offset + a.seeds))
    n = len(seeds)
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        recs = list(ex.map(run_seed, seeds, [a.rows] * n, [a.alpha] * n, [a.gamma] * n))
    json.dump({"config": vars(a), "rhos": RHOS, "runs": recs}, open(a.out, "w"))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
