"""
End-to-End RETRACE Benchmark & Ablation Orchestrator.
"""

from typing import Dict, List, Tuple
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


def run_full_benchmark(
    local_csv_path: str = None,
    use_kaggle: bool = False,
    n_rows: int = 30000,
    alpha: float = 0.005,
    seed: int = 42,
) -> Dict:
    # 1. Load & augment
    base_df = load_or_generate_dataset(
        local_csv_path=local_csv_path, use_kaggle=use_kaggle, n_rows=n_rows, seed=seed
    )
    aug_df = augment_multi_signal_telemetry(base_df, seed=seed)

    # 2. Causal temporal graph + sequence encoding (strictly forward in time)
    encoder = CausalTemporalGraphSequenceEncoder(label_delay_days=14)
    gs_feats = encoder.transform(aug_df)
    full_df = pd.concat([aug_df.reset_index(drop=True), gs_feats.reset_index(drop=True)], axis=1)

    # Define feature groups
    base_cols = [
        "order_value", "account_age_days", "items_in_order", "days_to_return",
        "product_category", "return_reason_code", "refund_channel", "payment_method",
        "is_weekend_order", "is_holiday_season", "prior_order_count",
        "prior_return_value_sum", "avg_prior_order_value",
    ]
    base_cols = [c for c in base_cols if c in full_df.columns]

    logistics_cols = [
        "carrier_weight_delta_norm", "scan_to_claim_latency_min", "dropoff_geohash_div_km"
    ]
    session_text_cols = [
        "pre_purchase_spec_bypass", "portal_clipboard_paste_flag",
        "credit_liquidation_hrs", "cross_turn_contradiction_score",
        "template_embedding_sim", "photo_phash_cluster_size",
    ]
    graph_seq_cols = list(gs_feats.columns)
    exoneration_cols = [
        "apparel_size_bracket_ratio", "regional_carrier_exception_idx", "trailing_12m_net_margin"
    ]

    all_retrace_cols = (
        base_cols + logistics_cols + session_text_cols + graph_seq_cols + exoneration_cols
    )

    # 3. Leakage diagnostic (Random vs Strict Temporal + Entity-Disjoint)
    leakage_report = run_leakage_diagnostic(
        full_df, all_retrace_cols, model_factory=lambda: _make_gbdt(seed), seed=seed
    )

    # 4. Strict 3-way split (Train / Conformal Cal / Out-of-Time Entity-Disjoint Test)
    train_df, cal_df, test_df, split_stats = temporal_entity_disjoint_split(full_df)
    y_train = train_df["is_abuse"].values
    y_cal = cal_df["is_abuse"].values
    y_test = test_df["is_abuse"].values

    # Subgroup labels for Mondrian Conformal protection
    def _group_labels(d: pd.DataFrame) -> np.ndarray:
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
    final_model = None
    final_cal_probs = None
    final_test_probs = None
    base_test_probs = None

    for idx, (name, cols) in enumerate(ablation_configs):
        model = _make_gbdt(seed)
        model.fit(_prep_X(train_df, cols), y_train)
        cal_probs = model.predict_proba(_prep_X(cal_df, cols))[:, 1]
        test_probs = model.predict_proba(_prep_X(test_df, cols))[:, 1]

        # Global threshold at 0.5% FPR on calibration set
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
            base_test_probs = test_probs
        final_model = model
        final_cal_probs = cal_probs
        final_test_probs = test_probs

    # 6. Mondrian Conformal Risk Control & Online ACI
    conformal = MondrianConformalRiskController(alpha=alpha).fit(
        final_cal_probs, y_cal, cal_groups
    )
    conf_flags = conformal.predict_flag(final_test_probs, test_groups)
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
    aci_report = aci.run_online(
        final_cal_probs[y_cal == 0], final_test_probs, y_test
    )

    # 7. LTV-Aware Multi-Action Financial Policy vs Baselines
    policy = LTVAwareDecisionPolicy()
    order_vals = test_df["order_value"].values
    ltvs = test_df["predicted_ltv"].values if "predicted_ltv" in test_df.columns else np.full(len(test_df), 450.0)

    # Baseline A: Static Rules Engine (hard hold if INR > $150 or prior_orders >= 3 & return)
    rule_flag = (
        ((test_df["return_reason_code"] == "INR") & (test_df["order_value"] > 150))
        | ((test_df["prior_order_count"] >= 3) & (test_df["order_value"] > 200))
    ).values
    rule_actions = np.where(rule_flag, 3, 0)
    fin_rules = policy.evaluate_financial_impact(rule_actions, y_test, order_vals, ltvs)

    # Baseline B: Standard Binary ML (p >= 0.50 -> Manual Hold)
    binary_ml_actions = np.where(base_test_probs >= 0.50, 3, 0)
    fin_binary_ml = policy.evaluate_financial_impact(binary_ml_actions, y_test, order_vals, ltvs)

    # Proposed: RETRACE LTV-Aware 4-Action Policy + Conformal Guardrail
    retrace_actions = policy.select_actions(
        final_test_probs, order_vals, ltvs, conformal_high_risk_mask=conf_flags
    )
    fin_retrace = policy.evaluate_financial_impact(retrace_actions, y_test, order_vals, ltvs)

    # 8. Neuro-Symbolic Verification Sample (highest-risk test case)
    verifier = NeuroSymbolicVerifier()
    top_idx = int(np.argmax(final_test_probs))
    action_name = policy.actions[int(retrace_actions[top_idx])].name
    sample_proof = verifier.verify_case(
        row=test_df.iloc[top_idx].to_dict(),
        abuse_prob=float(final_test_probs[top_idx]),
        recommended_action=action_name,
    )

    return {
        "split_stats": split_stats,
        "leakage_diagnostic": leakage_report,
        "ablation_table": ablation_results,
        "conformal_audit": conformal_audit,
        "adaptive_conformal_online": aci_report,
        "financial_comparison_per_10k": {
            "static_rules_engine": fin_rules,
            "binary_ml_p50": fin_binary_ml,
            "retrace_ltv_conformal_policy": fin_retrace,
        },
        "sample_neuro_symbolic_proof": sample_proof,
    }
