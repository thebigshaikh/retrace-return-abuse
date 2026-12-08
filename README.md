# RETRACE: Multi-Signal Longitudinal Detection, Conformal Risk Control, and Neuro-Symbolic Auditing for E-Commerce Return Abuse

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-green.svg)](https://www.python.org/)

**RETRACE** is an open, production-oriented research framework for separating e-commerce return and refund abuse (false "Item Not Received" claims, empty-box/swapped-item returns, wardrobing, and multi-account refund rings) from legitimate customer friction—without penalizing high-value honest shoppers.

---

## Why RETRACE? (4 Core Technical Contributions)

Most return-fraud systems rely on static rules (`>3 returns in 30 days`) or flat tabular classifiers evaluated on leaky random splits. RETRACE addresses the four hardest failure modes in production retail defense:

1. **Causal Heterogeneous Temporal Graph & Sequence Drift (`retrace/graph_seq.py`)**
   - Links `{Account <-> Device <-> Normalized Address <-> Carrier Drop-Off Hub}` strictly forward in time.
   - Enforces a realistic **14-day warehouse label-maturation delay** so unconfirmed recent returns never leak ground truth into graph features.
   - Tracks exponentially weighted order-value and category-novelty drift to catch **Account Takeover (ATO)** on previously honest accounts.
2. **Mondrian Conformal Risk Control & Online ACI (`retrace/conformal.py`)**
   - Replaces brittle probability thresholds with distribution-free, finite-sample statistical guarantees on Honest-Shopper Friction:
     $$\mathbb{P}(\text{Honest Shopper Falsely Held} \mid G = g) \le \alpha$$
   - Protects both the global population and high-return **Apparel Size-Bracketing** shoppers, with online Adaptive Conformal Inference (ACI) for holiday distribution shifts.
3. **LTV-Aware Multi-Action Net-Margin Policy (`retrace/policy.py`)**
   - Replaces binary classification with expected net-margin optimization across four real e-commerce actions: `INSTANT_REFUND`, `WAREHOUSE_SCAN_HOLD`, `PHOTO_ID_STEP_UP`, and `MANUAL_INVESTIGATOR_HOLD`.
   - Balances expected fraud recovery against operational review costs and honest-shopper churn LTV.
4. **Zero-Hallucination Neuro-Symbolic Evidence Verifier (`retrace/verifier.py`)**
   - Cross-checks neural predicates (chat contradictions, duplicate damage photo perceptual hashes) against deterministic physical telemetry (warehouse outbound vs. carrier inbound weight deltas, delivery-scan-to-claim latency).
   - Outputs SHA-256 fingerprinted JSON **Audit Proof Traces** suitable for investigator triage and chargeback representment.

---

## Repository Structure

```text
retrace/
├── retrace/
│   ├── data.py          # Kaggle dataset loader + multi-signal telemetry augmentation
│   ├── splits.py        # Strict temporal + connected-component disjoint split & leakage diagnostic
│   ├── graph_seq.py     # Causal temporal entity graph (with 14d label delay) + ATO drift encoder
│   ├── conformal.py     # Mondrian Conformal Risk Controller + Online ACI tracker
│   ├── policy.py        # 4-action LTV-aware expected net-margin optimizer
│   ├── verifier.py      # Deterministic Neuro-Symbolic contradiction & exoneration prover
│   └── pipeline.py      # End-to-end 5-stage ablation & financial benchmark runner
├── scripts/
│   ├── run_benchmark.py # CLI entry point
│   └── warehouse_joins.sql # Production SQL template (Snowflake / BigQuery)
└── tests/
    └── test_retrace.py  # Automated leakage, conformal bound, and symbolic proof tests
```

---

## Quickstart

```bash
git clone https://github.com/<your-username>/retrace-return-abuse.git
cd retrace-return-abuse
pip install -r requirements.txt

# Run the full 5-stage ablation, leakage diagnostic, conformal audit & LTV financial benchmark
python scripts/run_benchmark.py --rows 30000 --alpha 0.005

# Or run directly on top of the public Kaggle dataset:
# sarveshchhetri/e-commerce-return-abuse-detection-dataset
python scripts/run_benchmark.py --kaggle --alpha 0.005

# Run unit tests (verifies zero temporal/entity leakage & conformal guarantees)
pytest -v
```

---

## Adapting to Your Production Data Warehouse
See `scripts/warehouse_joins.sql` for a ready-to-adapt Snowflake/BigQuery SQL template that materializes `carrier_weight_delta_norm`, `scan_to_claim_latency_min`, `dropoff_geohash_div_km`, and `apparel_size_bracket_ratio` directly from standard `orders`, `returns`, and `carrier_scans` tables.

## Citation
If you use RETRACE or its leakage-free evaluation protocol in your research or production risk stack, please cite:
```bibtex
@article{retrace2026,
  title={RETRACE: Multi-Signal Longitudinal Detection, Conformal Risk Control, and Neuro-Symbolic Auditing for E-Commerce Return Abuse},
  author={[Your Full Name]},
  year={2026},
  journal={SSRN / Preprint}
}
```
