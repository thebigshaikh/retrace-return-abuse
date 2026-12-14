"""
End-to-End RETRACE Benchmark, Base-Feature Anchor, and Sensitivity Sweep Orchestrator.
"""

from typing import Dict, List, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from sklearn.ensemble import HistGradientBoostingClassifier

from .data import load_or_generate_dataset, augment_multi_signal_telemetry
from .splits import temporal_entity_disjoint_split, run_leakage_diagnostic
from .graph_seq import CausalTemporalGraphSequenceEncoder
from .conformal import MondrianConformalRiskController, AdaptiveConformalTracker
from .policy import LTVAwareDecisionPolicy
from .verifier import NeuroSymbolicVerifier


def _make_gbdt(seed: int = 42):
    try:
        import lightgbm as lgb
        return lgb.LGBMClassifier(
            n_estimators=260,
            learning_rate=0.05,
            num_leaves=31,
            min_child_samples=30,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=seed,
            verbose=-1,
        )
    except ImportError:
        return HistGradientBoostingClassifier(
            max_iter=200,
            learning_rate=0.05,
            max_leaf_nodes=31,
            categorical_features="from_dtype",
            random_state=seed,
        )


def _prep_X(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    X = df[cols].copy()
    for c in X.select_dtypes(include=["object", "category"]).columns:
        X[c] = X[c].astype("category")
    return X


def recall_at_fpr(y_true: np.ndarray, scores: np.ndarray, max_fpr: float) -> float:
    legit_scores = scores[y_true == 0]
    tau = np.quantile(legit_scores, 1.0 - max_fpr)
    return float((scores[y_true == 1] >= tau).mean())


def _evaluate_conformal_and_policy(
    cal_probs: np.ndarray,
    test_probs: np.ndarray,
    y_cal: np.ndarray,
    y_test: np.ndarray,
    cal_groups: np.ndarray,
    test_groups: np.ndarray,
    order_vals: np.ndarray,
    ltvs: np.ndarray,
    alpha: float,
) -> Tuple[Dict, Dict, Dict, np.ndarray]:
    conformal = MondrianConformalRiskController(alpha=alpha).fit(
        cal_probs, y_cal, cal_groups
    )
    conf_flags = conformal.predict_flag(test_probs, test_groups)
    apparel_legit_mask = (y_test == 0) & (test_groups == "APPAREL_BRACKET")
    conformal_audit = {
        "target_alpha": alpha,
        "test_global_honest_fpr": round(float(conf_flags[y_test == 0].mean()), 5),
        "test_apparel_bracket_fpr": round(
            float(conf_flags[apparel_legit_mask].mean()) if apparel_legit_mask.any() else 0.0, 5
        ),
        "test_conformal_abuse_recall": round(float(conf_flags[y_test == 1].mean()), 4),
        "group_thresholds": {k: round(v, 4) for k, v in conformal.group_thresholds_.items()},
    }

    aci = AdaptiveConformalTracker(alpha_target=alpha, gamma=0.002)
    aci_report = aci.run_online(cal_probs[y_cal == 0], test_probs, y_test)

    policy = LTVAwareDecisionPolicy()
    actions = policy.select_actions(
        test_probs, order_vals, ltvs, conformal_high_risk_mask=conf_flags
    )
    fin_report = policy.evaluate_financial_impact(actions, y_test, order_vals, ltvs)
    return conformal_audit, aci_report, fin_report, actions


def run_full_benchmark(
    local_csv_path: str = None,
    use_kaggle: bool = False,
    n_rows: int = 30000,
    alpha: float = 0.005,
    signal_strength: float = 0.65,
    sensitivity_gammas: Tuple[float, ...] = (0.0, 0.35, 0.65, 1.0),
    seed: int = 42,
    synthetic_telemetry: Optional[bool] = None,
) -> Dict:
    """Run the benchmark.

    synthetic_telemetry: attach the simulated telemetry streams (weight deltas,
    session/text signals, exoneration signals). These are generated FROM THE LABEL
    via a latent z ~ N(gamma * y, 1), so they must never be added to real data that
    you want to evaluate. Default: True for generated data, False for a CSV, in
    which case only the telemetry columns already present in the CSV are used and
    the gamma sensitivity sweep is skipped.
    """
    # 1. Load base dataset once
    base_df = load_or_generate_dataset(
        local_csv_path=local_csv_path, use_kaggle=use_kaggle, n_rows=n_rows, seed=seed
    )
    if synthetic_telemetry is None:
        synthetic_telemetry = base_df.attrs.get("source") == "synthetic"

    base_cols = [
        "order_value", "account_age_days", "items_in_order", "days_to_return",
        "product_category", "return_reason_code", "refund_channel", "payment_method",
        "is_weekend_order", "is_holiday_season", "prior_order_count",
        "prior_return_value_sum", "avg_prior_order_value",
    ]
    base_cols = [c for c in base_cols if c in base_df.columns]

    logistics_cols = [
        "carrier_weight_delta_norm", "scan_to_claim_latency_min", "dropoff_geohash_div_km"
    ]
    session_text_cols = [
        "pre_purchase_spec_bypass", "portal_clipboard_paste_flag",
        "credit_liquidation_hrs", "cross_turn_contradiction_score",
        "template_embedding_sim", "photo_phash_cluster_size",
    ]
    exoneration_cols = [
        "apparel_size_bracket_ratio", "regional_carrier_exception_idx", "trailing_12m_net_margin"
    ]

    if not synthetic_telemetry:
        logistics_cols = [c for c in logistics_cols if c in base_df.columns]
        session_text_cols = [c for c in session_text_cols if c in base_df.columns]
        exoneration_cols = [c for c in exoneration_cols if c in base_df.columns]
        sensitivity_gammas = ()

    def _build_full_df(gamma: float) -> Tuple[pd.DataFrame, List[str]]:
        aug = (
            augment_multi_signal_telemetry(base_df, signal_strength=gamma, seed=seed)
            if synthetic_telemetry else base_df.copy()
        )
        enc = CausalTemporalGraphSequenceEncoder(label_delay_days=14)
        gs = enc.transform(aug)
        full = pd.concat([aug.reset_index(drop=True), gs.reset_index(drop=True)], axis=1)
        return full, list(gs.columns)

    # 2. Primary run at default medium signal_strength (0.65)
    full_df, graph_seq_cols = _build_full_df(signal_strength)
    all_retrace_cols = (
        base_cols + logistics_cols + session_text_cols + graph_seq_cols + exoneration_cols
    )

    # 3. Leakage diagnostic on base features (unmodified) + full features
    leakage_base = run_leakage_diagnostic(
        full_df, base_cols, model_factory=lambda: _make_gbdt(seed), seed=seed
    )
    leakage_report = run_leakage_diagnostic(
        full_df, all_retrace_cols, model_factory=lambda: _make_gbdt(seed), seed=seed
    )

    # 4. Strict 3-way split
    train_df, cal_df, test_df, split_stats = temporal_entity_disjoint_split(full_df)
    y_train = train_df["is_abuse"].values
    y_cal = cal_df["is_abuse"].values
    y_test = test_df["is_abuse"].values
    order_vals = test_df["order_value"].values
    ltvs = test_df["predicted_ltv"].values if "predicted_ltv" in test_df.columns else np.full(len(test_df), 450.0)

    def _group_labels(d: pd.DataFrame) -> np.ndarray:
        if "apparel_size_bracket_ratio" not in d.columns:
            return np.full(len(d), "GENERAL")
        is_apparel_bracket = (
            d["product_category"].astype(str).isin(["Apparel", "Footwear"])
            & (d["apparel_size_bracket_ratio"] >= 0.45)
        )
        return np.where(is_apparel_bracket, "APPAREL_BRACKET", "GENERAL")

    cal_groups = _group_labels(cal_df)
    test_groups = _group_labels(test_df)

    # 5. Five-Stage Ablation Study
    ablation_configs = [
        ("1. Base Tabular GBDT (Order & Velocity Only)", base_cols),
        ("2. + Physical Logistics Deltas", base_cols + logistics_cols),
        ("3. + Session & Cross-Turn Text Signals", base_cols + logistics_cols + session_text_cols),
        ("4. + Causal Temporal Graph & Seq Drift", base_cols + logistics_cols + session_text_cols + graph_seq_cols),
        ("5. Full RETRACE (+ Exoneration Signals)", all_retrace_cols),
    ]

    ablation_results = []
    base_cal_probs = base_test_probs = None
    final_cal_probs = final_test_probs = None

    for idx, (name, cols) in enumerate(ablation_configs):
        model = _make_gbdt(seed)
        model.fit(_prep_X(train_df, cols), y_train)
        cal_probs = model.predict_proba(_prep_X(cal_df, cols))[:, 1]
        test_probs = model.predict_proba(_prep_X(test_df, cols))[:, 1]

        tau_global = np.quantile(cal_probs[y_cal == 0], 1.0 - alpha)
        apparel_legit = (y_test == 0) & (test_groups == "APPAREL_BRACKET")
        apparel_fpr = float((test_probs[apparel_legit] >= tau_global).mean()) if apparel_legit.any() else 0.0

        ablation_results.append({
            "stage": name,
            "pr_auc": round(float(average_precision_score(y_test, test_probs)), 4),
            "recall_at_0_5_fpr": round(recall_at_fpr(y_test, test_probs, 0.005) * 100.0, 2),
            "recall_at_1_0_fpr": round(recall_at_fpr(y_test, test_probs, 0.010) * 100.0, 2),
            "apparel_bracket_fpr_pct": round(apparel_fpr * 100.0, 2),
        })

        if idx == 0:
            base_cal_probs, base_test_probs = cal_probs, test_probs
        final_cal_probs, final_test_probs = cal_probs, test_probs

    # 6. Base-Feature Anchor Results (Conformal + ACI + LTV Policy on Base 35 Features Only)
    base_conf, base_aci, base_fin, _ = _evaluate_conformal_and_policy(
        base_cal_probs, base_test_probs, y_cal, y_test,
        cal_groups, test_groups, order_vals, ltvs, alpha,
    )
    base_anchor_results = {
        "pr_auc": ablation_results[0]["pr_auc"],
        "recall_at_0_5_fpr": ablation_results[0]["recall_at_0_5_fpr"],
        "leakage_diagnostic_base": leakage_base,
        "conformal_audit": base_conf,
        "adaptive_conformal_online": base_aci,
        "ltv_conformal_financial_per_10k": base_fin,
    }

    # 7. Full RETRACE Conformal + ACI + Financial Comparison
    conformal_audit, aci_report, fin_retrace, retrace_actions = _evaluate_conformal_and_policy(
        final_cal_probs, final_test_probs, y_cal, y_test,
        cal_groups, test_groups, order_vals, ltvs, alpha,
    )

    policy = LTVAwareDecisionPolicy()
    rule_flag = (
        ((test_df["return_reason_code"] == "INR") & (test_df["order_value"] > 150))
        | ((test_df["prior_order_count"] >= 3) & (test_df["order_value"] > 200))
    ).values
    fin_rules = policy.evaluate_financial_impact(np.where(rule_flag, 3, 0), y_test, order_vals, ltvs)
    fin_binary_ml = policy.evaluate_financial_impact(np.where(base_test_probs >= 0.50, 3, 0), y_test, order_vals, ltvs)

    # 8. Signal-Strength Sensitivity Sweep (gamma in {0.0, 0.35, 0.65, 1.0})
    sensitivity_sweep = []
    for g in sensitivity_gammas:
        g_df, g_gs_cols = _build_full_df(g)
        g_cols = base_cols + logistics_cols + session_text_cols + g_gs_cols + exoneration_cols
        g_tr, g_cal, g_te, _ = temporal_entity_disjoint_split(g_df)
        m = _make_gbdt(seed)
        m.fit(_prep_X(g_tr, g_cols), g_tr["is_abuse"].values)
        c_p = m.predict_proba(_prep_X(g_cal, g_cols))[:, 1]
        t_p = m.predict_proba(_prep_X(g_te, g_cols))[:, 1]
        _, g_aci, g_fin, _ = _evaluate_conformal_and_policy(
            c_p, t_p, g_cal["is_abuse"].values, g_te["is_abuse"].values,
            _group_labels(g_cal), _group_labels(g_te),
            g_te["order_value"].values,
            g_te["predicted_ltv"].values if "predicted_ltv" in g_te.columns else np.full(len(g_te), 450.0),
            alpha,
        )
        sensitivity_sweep.append({
            "signal_strength_gamma": g,
            "pr_auc": round(float(average_precision_score(g_te["is_abuse"].values, t_p)), 4),
            "recall_at_0_5_fpr": round(recall_at_fpr(g_te["is_abuse"].values, t_p, 0.005) * 100.0, 2),
            "aci_empirical_honest_fpr": g_aci["empirical_honest_fpr"],
            "aci_abuse_recall": g_aci["abuse_recall"],
            "net_dollars_saved_per_10k": g_fin["net_dollars_saved_per_10k"],
        })

    # 9. Neuro-Symbolic Verification Sample
    verifier = NeuroSymbolicVerifier()
    top_idx = int(np.argmax(final_test_probs))
    action_name = policy.actions[int(retrace_actions[top_idx])].name
    sample_proof = verifier.verify_case(
        row=test_df.iloc[top_idx].to_dict(),
        abuse_prob=float(final_test_probs[top_idx]),
        recommended_action=action_name,
    )

    return {
        "data_source": base_df.attrs.get("source", "unknown"),
        "synthetic_telemetry": bool(synthetic_telemetry),
        "split_stats": split_stats,
        "base_anchor_results": base_anchor_results,
        "leakage_diagnostic": leakage_report,
        "ablation_table": ablation_results,
        "sensitivity_sweep": sensitivity_sweep,
        "conformal_audit": conformal_audit,
        "adaptive_conformal_online": aci_report,
        "financial_comparison_per_10k": {
            "static_rules_engine": fin_rules,
            "binary_ml_p50": fin_binary_ml,
            "retrace_ltv_conformal_policy": fin_retrace,
        },
        "sample_neuro_symbolic_proof": sample_proof,
    }
