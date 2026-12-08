"""Unit tests verifying zero entity leakage, conformal bounds, and symbolic proofs."""

import numpy as np
from retrace.data import load_or_generate_dataset, augment_multi_signal_telemetry
from retrace.splits import temporal_entity_disjoint_split
from retrace.conformal import MondrianConformalRiskController
from retrace.verifier import NeuroSymbolicVerifier


def test_zero_entity_leakage():
    df = augment_multi_signal_telemetry(load_or_generate_dataset(n_rows=4000, seed=7), seed=7)
    train_df, cal_df, test_df, _ = temporal_entity_disjoint_split(df)

    # Assert strict chronological ordering
    assert train_df["order_date"].max() <= test_df["order_date"].min()
    # Assert zero shared customers, devices, or addresses across train and test
    for col in ["customer_id", "device_hash", "address_norm"]:
        overlap = set(train_df[col]).intersection(set(test_df[col]))
        assert len(overlap) == 0, f"Leakage detected in {col}: {len(overlap)} shared entities"


def test_conformal_finite_sample_bound():
    rng = np.random.default_rng(123)
    cal_y = np.zeros(2000, dtype=int)
    cal_probs = rng.beta(1.5, 8.0, size=2000)
    test_probs = rng.beta(1.5, 8.0, size=2000)

    ctrl = MondrianConformalRiskController(alpha=0.01).fit(cal_probs, cal_y)
    flags = ctrl.predict_flag(test_probs)
    # Empirical FPR on exchangeable test set should stay close to alpha=0.01
    assert flags.mean() <= 0.025


def test_neuro_symbolic_weight_contradiction():
    verifier = NeuroSymbolicVerifier()
    proof = verifier.verify_case(
        row={
            "order_id": "ORD_TEST_1",
            "return_reason_code": "INR",
            "warehouse_manifest_kg": 2.0,
            "carrier_inbound_kg": 0.4,
            "carrier_weight_delta_norm": -0.80,
            "scan_to_claim_latency_min": 6.0,
            "apparel_size_bracket_ratio": 0.0,
        },
        abuse_prob=0.94,
        recommended_action="MANUAL_INVESTIGATOR_HOLD",
    )
    rule_ids = [c["rule_id"] for c in proof["symbolic_contradictions"]]
    assert "SYM-PHY-01" in rule_ids
    assert "SYM-LOG-02" in rule_ids
    assert proof["audit_metadata"]["zero_hallucination_verified"] is True
