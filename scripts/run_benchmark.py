#!/usr/bin/env python3
"""
CLI runner for the RETRACE benchmark suite.
Usage:
    python scripts/run_benchmark.py --rows 30000 --alpha 0.005
    python scripts/run_benchmark.py --csv /path/to/kaggle_return_abuse.csv
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from retrace.pipeline import run_full_benchmark


def main():
    parser = argparse.ArgumentParser(description="Run RETRACE Return Abuse Benchmark")
    parser.add_argument("--csv", type=str, default=None, help="Path to local Kaggle CSV")
    parser.add_argument("--kaggle", action="store_true", help="Download dataset via kagglehub")
    parser.add_argument("--rows", type=int, default=30000, help="Synthetic rows if CSV not provided")
    parser.add_argument("--alpha", type=float, default=0.005, help="Conformal honest-shopper FPR bound")
    parser.add_argument("--out", type=str, default="retrace_results.json", help="Output JSON path")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--synthetic-telemetry", action="store_true",
        help="Add simulated telemetry to a CSV (demo only: it is generated from the label)",
    )
    args = parser.parse_args()

    results = run_full_benchmark(
        local_csv_path=args.csv,
        use_kaggle=args.kaggle,
        n_rows=args.rows,
        alpha=args.alpha,
        seed=args.seed,
        synthetic_telemetry=True if args.synthetic_telemetry else None,
    )
    print(f"Data source: {results['data_source']} | synthetic telemetry: {results['synthetic_telemetry']}")

    print("\n=== 1. STRICT TEMPORAL + ENTITY-DISJOINT SPLIT ===")
    print(json.dumps(results["split_stats"], indent=2))

    print("\n=== 2. LEAKAGE INFLATION DIAGNOSTIC ===")
    print(json.dumps(results["leakage_diagnostic"], indent=2))

    print("\n=== 3. FIVE-STAGE ABLATION TABLE ===")
    print("| Stage | PR-AUC | Recall @ 0.5% FPR | Recall @ 1.0% FPR | Apparel Bracket FPR |")
    print("| :--- | :---: | :---: | :---: | :---: |")
    for r in results["ablation_table"]:
        print(
            f"| {r['stage']} | {r['pr_auc']:.4f} | {r['recall_at_0_5_fpr']:.2f}% | "
            f"{r['recall_at_1_0_fpr']:.2f}% | {r['apparel_bracket_fpr_pct']:.2f}% |"
        )

    print("\n=== 4. MONDRIAN CONFORMAL RISK CONTROL AUDIT ===")
    print(json.dumps(results["conformal_audit"], indent=2))
    print("\n=== 5. ADAPTIVE CONFORMAL INFERENCE (ONLINE DRIFT) ===")
    print(json.dumps(results["adaptive_conformal_online"], indent=2))

    print("\n=== 6. LTV-AWARE FINANCIAL IMPACT (NET $ SAVED PER 10,000 RETURNS) ===")
    for k, v in results["financial_comparison_per_10k"].items():
        print(f"  {k}: Net Saved = ${v['net_dollars_saved_per_10k']:,.2f} | Ops = ${v['ops_cost_per_10k']:,.2f} | Churn = ${v['honest_churn_cost_per_10k']:,.2f}")

    print("\n=== 7. SAMPLE NEURO-SYMBOLIC AUDIT PROOF TRACE ===")
    print(json.dumps(results["sample_neuro_symbolic_proof"], indent=2))

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved full benchmark results to {args.out}")


if __name__ == "__main__":
    main()
