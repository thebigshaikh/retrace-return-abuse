#!/usr/bin/env python3
"""
How discriminative is the deterministic evidence verifier?

For every return the LTV policy routes to a non-instant action (scan hold,
photo/ID step-up, manual hold) under the primary time-only protocol, run
NeuroSymbolicVerifier.verify_case and record which rules fire, split by the
true label. Reports, per rule and per evidence class, the firing rate on held
abusive returns vs held honest returns, i.e. how often an honest customer
receives an evidence packet that looks incriminating.

Model: S5 (full features); operating point and manual-hold gating: history-aware
Mondrian controller. gamma in {0.0, 0.65, 1.0}.

Usage:
    python scripts/verifier_eval.py --seeds 20 --jobs 4
"""

import argparse
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np
import pandas as pd
import robustness_eval as R
from retrace.conformal import MondrianConformalRiskController
from retrace.data import load_or_generate_dataset, augment_multi_signal_telemetry
from retrace.graph_seq import CausalTemporalGraphSequenceEncoder
from retrace.pipeline import _prep_X
from retrace.policy import LTVAwareDecisionPolicy
from retrace.verifier import NeuroSymbolicVerifier

GAMMAS = (0.0, 0.65, 1.0)


def run_seed(seed, n_rows, alpha):
    base_df = load_or_generate_dataset(n_rows=n_rows, seed=seed)
    base_cols = [c for c in R.BASE_COLS if c in base_df.columns]
    ver = NeuroSymbolicVerifier()
    pol = LTVAwareDecisionPolicy()
    rec = {"seed": seed, "gammas": {}}
    for g in GAMMAS:
        aug = augment_multi_signal_telemetry(base_df, signal_strength=g, seed=seed)
        gs = CausalTemporalGraphSequenceEncoder(label_delay_days=14).transform(aug)
        full = pd.concat([aug.reset_index(drop=True), gs.reset_index(drop=True)], axis=1)
        cols = base_cols + R.LOGISTICS_COLS + R.SESSION_TEXT_COLS + list(gs.columns) + R.EXON_COLS
        counts = {"abuse": Counter(), "honest": Counter()}
        totals = Counter()
        for w, (a, b) in R.ROLLING_WINDOWS.items():
            tr, ca, te, _ = R.time_only_split(full, a, b)
            m = R._make_gbdt(seed)
            m.fit(_prep_X(tr, cols), tr["is_abuse"].values)
            cp = m.predict_proba(_prep_X(ca, cols))[:, 1]
            tp = m.predict_proba(_prep_X(te, cols))[:, 1]
            f_h = MondrianConformalRiskController(alpha=alpha).fit(
                cp, ca["is_abuse"].values, R._group_labels_history(ca), parent_groups=R._group_labels(ca)
            ).predict_flag(tp, R._group_labels_history(te))
            acts = pol.select_actions(tp, te["order_value"].values, te["predicted_ltv"].values,
                                      conformal_high_risk_mask=f_h)
            totals["n_test"] += len(te)
            totals["n_test_abuse"] += int(te["is_abuse"].sum())
            totals["n_test_honest"] += int((te["is_abuse"] == 0).sum())
            for j, act in enumerate(pol.actions):
                totals[f"all_{act.name}"] += int((acts == j).sum())
            rows = te.to_dict("records")
            for i in np.where(acts > 0)[0]:
                lab = "abuse" if rows[i]["is_abuse"] == 1 else "honest"
                p = ver.verify_case(rows[i], float(tp[i]), pol.actions[int(acts[i])].name)
                totals[lab] += 1
                totals[f"{lab}_{pol.actions[int(acts[i])].name}"] += 1
                fired = [r["rule_id"] for k in ("symbolic_contradictions", "corroborating_risk_proofs",
                                                  "honest_shopper_exonerations") for r in p[k]]
                for rid in set(fired):
                    counts[lab][rid] += 1
                classes = {
                    "any_contradiction": bool(p["symbolic_contradictions"]),
                    "any_risk_proof": bool(p["corroborating_risk_proofs"]),
                    "any_incriminating": bool(p["symbolic_contradictions"] or p["corroborating_risk_proofs"]),
                    "any_exoneration": bool(p["honest_shopper_exonerations"]),
                }
                for k, v in classes.items():
                    counts[lab][k] += int(v)
        rec["gammas"][str(g)] = {"totals": dict(totals), "abuse": dict(counts["abuse"]),
                                 "honest": dict(counts["honest"])}
    print(f"[seed {seed}] done", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--rows", type=int, default=30000)
    ap.add_argument("--alpha", type=float, default=0.005)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default="results/robustness/verifier_eval.json")
    a = ap.parse_args()
    seeds = list(range(a.seeds))
    n = len(seeds)
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        recs = list(ex.map(run_seed, seeds, [a.rows] * n, [a.alpha] * n))
    json.dump({"config": vars(a), "runs": recs}, open(a.out, "w"))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
