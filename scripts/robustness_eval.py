#!/usr/bin/env python3
"""
Multi-seed, rolling-window robustness evaluation of the RETRACE benchmark.

For each generator seed (controls the synthetic generator, telemetry
augmentation and model seed) and each evaluation split, records raw per-run
metrics. FPRs are stored as integer counts (k flagged honest / n honest) so
they can be pooled with exact binomial intervals in analyze_robustness.py.

Splits:
  - "orig"  : the original 65/15/20 row-fraction temporal + entity-disjoint split
  - "W1..W4": rolling-origin (expanding-train) windows with non-overlapping
              60-day test windows, a 45-day calibration window immediately before
              each test window, and training on everything earlier. The same
              connected-component disjointness rule as the original split applies
              (cold-start stress test: every test entity is unseen).
  - "T1..T4": the same windows split by time only (PRIMARY / production protocol):
              returning customers and accounts linked to known devices/addresses
              remain in test. Features are causal; graph labels mature after 14 days.

Also records: a history-aware Mondrian controller ({apparel, general} x {has prior
order, first order}, fixed in advance for validation seeds) and the policy gated by it,
returning-vs-new breakdown, ACI with 14-day delayed labels, a fair
binary baseline (threshold + single action chosen on the calibration window for
net $), rules with their best single action, and a cost-constant sensitivity sweep.

Usage:
    python scripts/robustness_eval.py --seeds 20 --jobs 8 --out results/robustness/runs.json
"""

import os as _os
_os.environ.setdefault("OMP_NUM_THREADS", "1")
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from retrace.data import load_or_generate_dataset, augment_multi_signal_telemetry
from retrace.splits import (
    assign_entity_components,
    temporal_entity_disjoint_split,
    run_leakage_diagnostic,
)
from retrace.graph_seq import CausalTemporalGraphSequenceEncoder
from retrace.conformal import MondrianConformalRiskController
from retrace.policy import LTVAwareDecisionPolicy, ActionSpec, DEFAULT_ACTIONS
from retrace.pipeline import _make_gbdt as _make_gbdt_mt, _prep_X, recall_at_fpr


def _make_gbdt(seed: int = 42):
    # LightGBM>=4 defaults n_jobs to all physical cores (ignores OMP_NUM_THREADS);
    # with several worker processes the OpenMP spin-barriers dominate runtime.
    m = _make_gbdt_mt(seed)
    try:
        m.set_params(n_jobs=1)
    except ValueError:
        pass
    return m

BASE_COLS = [
    "order_value", "account_age_days", "items_in_order", "days_to_return",
    "product_category", "return_reason_code", "refund_channel", "payment_method",
    "is_weekend_order", "is_holiday_season", "prior_order_count",
    "prior_return_value_sum", "avg_prior_order_value",
]
LOGISTICS_COLS = ["carrier_weight_delta_norm", "scan_to_claim_latency_min", "dropoff_geohash_div_km"]
SESSION_TEXT_COLS = [
    "pre_purchase_spec_bypass", "portal_clipboard_paste_flag", "credit_liquidation_hrs",
    "cross_turn_contradiction_score", "template_embedding_sim", "photo_phash_cluster_size",
]
EXON_COLS = ["apparel_size_bracket_ratio", "regional_carrier_exception_idx", "trailing_12m_net_margin"]

# (test_start_day, test_end_day); cal = [test_start - 45, test_start); train = [0, test_start - 45)
ROLLING_WINDOWS = {"W1": (125, 185), "W2": (185, 245), "W3": (245, 305), "W4": (305, 366)}
CAL_DAYS = 45
GAMMAS = (0.0, 0.35, 0.65, 1.0)
PRIMARY_GAMMA = 0.65


def _group_labels(d: pd.DataFrame) -> np.ndarray:
    is_ab = d["product_category"].astype(str).isin(["Apparel", "Footwear"]) & (
        d["apparel_size_bracket_ratio"] >= 0.45
    )
    return np.where(is_ab, "APPAREL_BRACKET", "GENERAL")


def _group_labels_history(d: pd.DataFrame) -> np.ndarray:
    """History-aware Mondrian groups: {APPAREL_BRACKET, GENERAL} x {HIST, FIRST}."""
    hist = np.where(d["prior_order_count"].values > 0, "_HIST", "_FIRST")
    return np.char.add(_group_labels(d).astype(str), hist)


def rolling_split(df: pd.DataFrame, test_start: int, test_end: int):
    """Time-window split with the same component-disjointness rule as the original."""
    df = df.sort_values("order_date").reset_index(drop=True).copy()
    df["_entity_component"] = assign_entity_components(df)
    day = (df["order_date"] - pd.Timestamp("2025-01-01")).dt.total_seconds().values / 86400.0
    cal_start = test_start - CAL_DAYS
    train = df[day < cal_start].copy()
    cal_raw = df[(day >= cal_start) & (day < test_start)]
    test_raw = df[(day >= test_start) & (day < test_end)]
    tc = set(train["_entity_component"].unique())
    cal = cal_raw[~cal_raw["_entity_component"].isin(tc)].copy()
    seen = tc | set(cal["_entity_component"].unique())
    test = test_raw[~test_raw["_entity_component"].isin(seen)].copy()
    stats = {
        "train_rows": len(train), "cal_rows": len(cal), "test_rows": len(test),
        "cal_leaked_removed": len(cal_raw) - len(cal), "test_leaked_removed": len(test_raw) - len(test),
    }
    return train, cal, test, stats


def time_only_split(df: pd.DataFrame, test_start: int, test_end: int):
    """Production protocol: split by time only. Returning customers and entities linked to
    earlier activity stay in cal/test; features are causal and labels mature after 14 days."""
    df = df.sort_values("order_date").reset_index(drop=True)
    day = (df["order_date"] - pd.Timestamp("2025-01-01")).dt.total_seconds().values / 86400.0
    cal_start = test_start - CAL_DAYS
    train = df[day < cal_start].copy()
    cal = df[(day >= cal_start) & (day < test_start)].copy()
    test = df[(day >= test_start) & (day < test_end)].copy()
    stats = {"train_rows": len(train), "cal_rows": len(cal), "test_rows": len(test),
             "cal_leaked_removed": 0, "test_leaked_removed": 0}
    return train, cal, test, stats


def aci_flags(cal_legit_scores, stream_probs, stream_y, alpha_target, gamma=0.002, window=1000):
    """Exact replica of AdaptiveConformalTracker.run_online, returning per-row flags."""
    alpha_t = alpha_target
    buf = list(cal_legit_scores[-window:])
    flags = np.zeros(len(stream_probs), dtype=int)
    for i in range(len(stream_probs)):
        n = len(buf)
        level = min(1.0, np.ceil((n + 1) * (1.0 - alpha_t)) / max(n, 1))
        tau = float(np.quantile(buf, level, method="higher")) if n > 0 else 1.0
        flags[i] = int(stream_probs[i] >= tau)
        if stream_y[i] == 0:
            alpha_t = float(np.clip(alpha_t + gamma * (alpha_target - flags[i]), 0.0005, 0.15))
            buf.append(float(stream_probs[i]))
            if len(buf) > window:
                buf.pop(0)
    return flags


def aci_flags_delayed(cal_legit_scores, stream_probs, stream_y, stream_t_days, alpha_target,
                      delay_days=14.0, gamma=0.002, window=1000):
    """ACI where an honest label (and its score) only feeds the update after `delay_days`."""
    alpha_t = alpha_target
    buf = list(cal_legit_scores[-window:])
    flags = np.zeros(len(stream_probs), dtype=int)
    pending = []  # (release_time, flag, score, y), in stream order -> release times non-decreasing
    j = 0
    for i in range(len(stream_probs)):
        t = stream_t_days[i]
        while j < len(pending) and pending[j][0] <= t:
            _, f_old, s_old, y_old = pending[j]
            j += 1
            if y_old == 0:
                alpha_t = float(np.clip(alpha_t + gamma * (alpha_target - f_old), 0.0005, 0.15))
                buf.append(s_old)
                if len(buf) > window:
                    buf.pop(0)
        n = len(buf)
        level = min(1.0, np.ceil((n + 1) * (1.0 - alpha_t)) / max(n, 1))
        tau = float(np.quantile(buf, level, method="higher")) if n > 0 else 1.0
        flags[i] = int(stream_probs[i] >= tau)
        pending.append((t + delay_days, flags[i], float(stream_probs[i]), int(stream_y[i])))
    return flags


def _scenario_actions(churn_mult=1.0, ops_mult=1.0, rec_mult=1.0):
    return [ActionSpec(a.name, a.ops_cost * ops_mult, a.honest_churn_prob * churn_mult,
                       min(1.0, a.abuse_recovery_rate * rec_mult)) for a in DEFAULT_ACTIONS]


COST_SCENARIOS = {
    "default": {},
    "churn_x0.5": {"churn_mult": 0.5},
    "churn_x2": {"churn_mult": 2.0},
    "ops_x2": {"ops_mult": 2.0},
    "recovery_x0.75": {"rec_mult": 0.75},
}


def _net_per_10k(actions_spec, chosen, y, ov, ltv):
    return LTVAwareDecisionPolicy(actions_spec).evaluate_financial_impact(chosen, y, ov, ltv)["net_dollars_saved_per_10k"]


def _fit_single_action_threshold(actions_spec, cal_p, y_cal, ov_cal, ltv_cal):
    """Fair binary baseline: choose (threshold, single action) maximizing net $ on the calibration window."""
    qs = np.unique(np.quantile(cal_p, np.linspace(0.5, 0.999, 120)))
    best = (-np.inf, 1.1, 0)
    for a in range(1, len(actions_spec)):
        for tau in qs:
            v = _net_per_10k(actions_spec, np.where(cal_p >= tau, a, 0), y_cal, ov_cal, ltv_cal)
            if v > best[0]:
                best = (v, float(tau), a)
    return best[1], best[2]


def _fit_rule_action(actions_spec, rule_cal, y_cal, ov_cal, ltv_cal):
    vals = [_net_per_10k(actions_spec, np.where(rule_cal, a, 0), y_cal, ov_cal, ltv_cal)
            for a in range(len(actions_spec))]
    return int(np.argmax(vals))


def _rule_flag(d):
    return (
        ((d["return_reason_code"] == "INR") & (d["order_value"] > 150))
        | ((d["prior_order_count"] >= 3) & (d["order_value"] > 200))
    ).values


def _kn(flags, mask):
    return [int(flags[mask].sum()), int(mask.sum())]


def _eval_split(train, cal, test, cols_by_stage, alpha, seed, full_only=False, fin_stages=("S1_base", "S5_full")):
    y_tr, y_cal, y_te = (d["is_abuse"].values for d in (train, cal, test))
    t_te = (test["order_date"] - pd.Timestamp("2025-01-01")).dt.total_seconds().values / 86400.0
    returning = test["customer_id"].isin(set(train["customer_id"])).values
    ov_cal, ltv_cal = cal["order_value"].values, cal["predicted_ltv"].values
    g_cal, g_te = _group_labels(cal), _group_labels(test)
    gH_cal, gH_te = _group_labels_history(cal), _group_labels_history(test)
    has_hist = test["prior_order_count"].values > 0
    honest = y_te == 0
    abuse = y_te == 1
    app_h = honest & (g_te == "APPAREL_BRACKET")
    gen_h = honest & (g_te == "GENERAL")
    ov = test["order_value"].values
    ltv = test["predicted_ltv"].values
    policy = LTVAwareDecisionPolicy()

    out = {
        "n_test": int(len(test)), "n_honest": int(honest.sum()), "n_abuse": int(abuse.sum()),
        "n_cal_honest": int((y_cal == 0).sum()),
        "n_cal_honest_apparel": int(((y_cal == 0) & (g_cal == "APPAREL_BRACKET")).sum()),
        "n_test_honest_apparel": int(app_h.sum()),
        "n_test_returning": int(returning.sum()),
        "stages": {},
    }
    stages = list(cols_by_stage.items())
    if full_only:
        stages = stages[-1:]
    probs = {}
    for name, cols in stages:
        m = _make_gbdt(seed)
        m.fit(_prep_X(train, cols), y_tr)
        cp = m.predict_proba(_prep_X(cal, cols))[:, 1]
        tp = m.predict_proba(_prep_X(test, cols))[:, 1]
        probs[name] = (cp, tp)
        tau = np.quantile(cp[y_cal == 0], 1.0 - alpha)  # global cal-quantile (as in pipeline ablation)
        f_tau = (tp >= tau).astype(int)
        mond = MondrianConformalRiskController(alpha=alpha).fit(cp, y_cal, g_cal)
        f_m = mond.predict_flag(tp, g_te)
        f_h = MondrianConformalRiskController(alpha=alpha).fit(cp, y_cal, gH_cal, parent_groups=g_cal).predict_flag(tp, gH_te)
        f_aci = aci_flags(cp[y_cal == 0], tp, y_te, alpha)
        f_aci_d = aci_flags_delayed(cp[y_cal == 0], tp, y_te, t_te, alpha)
        acts = policy.select_actions(tp, ov, ltv, conformal_high_risk_mask=f_m)
        fin = policy.evaluate_financial_impact(acts, y_te, ov, ltv)
        out["stages"][name] = {
            "pr_auc": float(average_precision_score(y_te, tp)),
            "roc_auc": float(roc_auc_score(y_te, tp)),
            "prevalence": float(y_te.mean()),
            "oracle_recall_at_0_5_fpr": recall_at_fpr(y_te, tp, 0.005),
            "oracle_recall_at_1_0_fpr": recall_at_fpr(y_te, tp, 0.010),
            "calq_fp_honest_kn": _kn(f_tau, honest),
            "calq_fp_apparel_kn": _kn(f_tau, app_h),
            "calq_tp_kn": _kn(f_tau, abuse),
            "mondrian_fp_honest_kn": _kn(f_m, honest),
            "mondrian_fp_apparel_kn": _kn(f_m, app_h),
            "mondrian_fp_general_kn": _kn(f_m, gen_h),
            "mondrian_tp_kn": _kn(f_m, abuse),
            "aci_fp_honest_kn": _kn(f_aci, honest),
            "aci_tp_kn": _kn(f_aci, abuse),
            "policy_net_per_10k": fin["net_dollars_saved_per_10k"],
            "policy_gross_per_10k": fin["gross_fraud_recovered_per_10k"],
            "policy_ops_per_10k": fin["ops_cost_per_10k"],
            "policy_churn_per_10k": fin["honest_churn_cost_per_10k"],
            "aci_delayed_fp_honest_kn": _kn(f_aci_d, honest),
            "aci_delayed_tp_kn": _kn(f_aci_d, abuse),
        }
        st = out["stages"][name]
        actsH = policy.select_actions(tp, ov, ltv, conformal_high_risk_mask=f_h)
        st["policyH_net_per_10k"] = policy.evaluate_financial_impact(actsH, y_te, ov, ltv)["net_dollars_saved_per_10k"]
        st["mondrianH_fp_honest_kn"] = _kn(f_h, honest)
        st["mondrianH_fp_apparel_kn"] = _kn(f_h, app_h)
        st["mondrianH_fp_general_kn"] = _kn(f_h, gen_h)
        st["mondrianH_tp_kn"] = _kn(f_h, abuse)
        for ctl, ff in (("mondrian", f_m), ("mondrianH", f_h)):
            st[f"{ctl}_fp_hist_kn"] = _kn(ff, honest & has_hist)
            st[f"{ctl}_fp_first_kn"] = _kn(ff, honest & ~has_hist)
        for sub, msk in (("returning", returning), ("new", ~returning)):
            yy = y_te[msk]
            st[f"pr_auc_{sub}"] = float(average_precision_score(yy, tp[msk])) if 0 < yy.sum() < len(yy) else None
            st[f"mondrian_fp_honest_{sub}_kn"] = _kn(f_m, honest & msk)
            st[f"mondrian_tp_{sub}_kn"] = _kn(f_m, abuse & msk)
            st[f"mondrianH_fp_honest_{sub}_kn"] = _kn(f_h, honest & msk)
            st[f"mondrianH_tp_{sub}_kn"] = _kn(f_h, abuse & msk)
        if name in fin_stages:
            costs = {}
            for sc, kw in COST_SCENARIOS.items():
                spec = _scenario_actions(**kw)
                pol = LTVAwareDecisionPolicy(spec)
                a_pol = pol.select_actions(tp, ov, ltv, conformal_high_risk_mask=f_m)
                a_polH = pol.select_actions(tp, ov, ltv, conformal_high_risk_mask=f_h)
                tau_b, a_b = _fit_single_action_threshold(spec, cp, y_cal, ov_cal, ltv_cal)
                costs[sc] = {
                    "policy": _net_per_10k(spec, a_pol, y_te, ov, ltv),
                    "policyH": _net_per_10k(spec, a_polH, y_te, ov, ltv),
                    "best_single_action_threshold": _net_per_10k(spec, np.where(tp >= tau_b, a_b, 0), y_te, ov, ltv),
                    "best_single_action": DEFAULT_ACTIONS[a_b].name,
                }
            st["fin_scenarios"] = costs
    if not full_only:
        base_tp = probs[stages[0][0]][1]
        rule = (
            ((test["return_reason_code"] == "INR") & (test["order_value"] > 150))
            | ((test["prior_order_count"] >= 3) & (test["order_value"] > 200))
        ).values
        out["rules_net_per_10k"] = policy.evaluate_financial_impact(
            np.where(rule, 3, 0), y_te, ov, ltv)["net_dollars_saved_per_10k"]
        out["binary_p50_net_per_10k"] = policy.evaluate_financial_impact(
            np.where(base_tp >= 0.5, 3, 0), y_te, ov, ltv)["net_dollars_saved_per_10k"]
        out["rules_fp_honest_kn"] = _kn(rule.astype(int), honest)
        rule_cal = _rule_flag(cal)
        out["rules_best_action_scenarios"] = {}
        for sc, kw in COST_SCENARIOS.items():
            spec = _scenario_actions(**kw)
            a_r = _fit_rule_action(spec, rule_cal, y_cal, ov_cal, ltv_cal)
            out["rules_best_action_scenarios"][sc] = {
                "net": _net_per_10k(spec, np.where(rule, a_r, 0), y_te, ov, ltv),
                "action": DEFAULT_ACTIONS[a_r].name,
            }
    return out


def run_seed(seed: int, n_rows: int, alpha: float):
    base_df = load_or_generate_dataset(n_rows=n_rows, seed=seed)
    base_cols = [c for c in BASE_COLS if c in base_df.columns]
    rec = {"seed": seed, "gammas": {}}
    for g in GAMMAS:
        aug = augment_multi_signal_telemetry(base_df, signal_strength=g, seed=seed)
        gs = CausalTemporalGraphSequenceEncoder(label_delay_days=14).transform(aug)
        full = pd.concat([aug.reset_index(drop=True), gs.reset_index(drop=True)], axis=1)
        gcols = list(gs.columns)
        cols_by_stage = {
            "S1_base": base_cols,
            "S2_logistics": base_cols + LOGISTICS_COLS,
            "S3_session_text": base_cols + LOGISTICS_COLS + SESSION_TEXT_COLS,
            "S4_graph_seq": base_cols + LOGISTICS_COLS + SESSION_TEXT_COLS + gcols,
            "S5_full": base_cols + LOGISTICS_COLS + SESSION_TEXT_COLS + gcols + EXON_COLS,
            "S1g_base_plus_graph": base_cols + gcols,
        }
        primary = g == PRIMARY_GAMMA
        grec = {"splits": {}}
        tr, ca, te, st = temporal_entity_disjoint_split(full)
        grec["splits"]["orig"] = {"stats": st, **_eval_split(tr, ca, te, cols_by_stage, alpha, seed, full_only=False)}
        for w, (a, b) in ROLLING_WINDOWS.items():
            tr, ca, te, st = rolling_split(full, a, b)
            grec["splits"][w] = {"stats": st, **_eval_split(tr, ca, te, cols_by_stage, alpha, seed, full_only=False)}
        for w, (a, b) in ROLLING_WINDOWS.items():
            tr, ca, te, st = time_only_split(full, a, b)
            grec["splits"]["T" + w[1:]] = {"stats": st, **_eval_split(tr, ca, te, cols_by_stage, alpha, seed, full_only=False)}
        if primary:
            grec["leakage_base"] = run_leakage_diagnostic(full, base_cols, lambda: _make_gbdt(seed), seed=seed)
            grec["leakage_full"] = run_leakage_diagnostic(full, cols_by_stage["S5_full"], lambda: _make_gbdt(seed), seed=seed)
        rec["gammas"][str(g)] = grec
    print(f"[seed {seed}] done", flush=True)
    return rec


def _seed_job(seed, n_rows, alpha, ckpt_dir):
    path = os.path.join(ckpt_dir, f"seed_{seed:03d}.json")
    if os.path.exists(path):
        return path
    rec = run_seed(seed, n_rows, alpha)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(rec, f)
    os.replace(tmp, path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--rows", type=int, default=30000)
    ap.add_argument("--alpha", type=float, default=0.005)
    ap.add_argument("--jobs", type=int, default=3, help="Keep low on 8 GB machines (memory)")
    ap.add_argument("--out", type=str, default="results/robustness/runs.json")
    args = ap.parse_args()
    seeds = list(range(args.seed_offset, args.seed_offset + args.seeds))
    ckpt_dir = os.path.join(os.path.dirname(args.out) or ".", "seeds")
    os.makedirs(ckpt_dir, exist_ok=True)
    n = len(seeds)
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        paths = list(ex.map(_seed_job, seeds, [args.rows] * n, [args.alpha] * n, [ckpt_dir] * n))
    recs = [json.load(open(p)) for p in paths]
    with open(args.out, "w") as f:
        json.dump({"config": vars(args), "windows": ROLLING_WINDOWS, "cal_days": CAL_DAYS, "runs": recs}, f)
    print(f"wrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
