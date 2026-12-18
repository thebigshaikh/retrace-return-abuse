# RETRACE

Detection and response for e-commerce return and refund abuse: false "item not received" claims, empty-box and swapped-item returns, wardrobing, and multi-account refund rings.

RETRACE scores each return, caps how often honest customers are sent to manual investigation, picks one of four responses by expected net value, and attaches a rule-based evidence record to every return it holds. It ships with a synthetic data generator, so the whole pipeline runs without any private data.

## What it does

| Component | File | Purpose |
|---|---|---|
| Data | `retrace/data.py` | Loads a CSV, or generates 12 months of synthetic orders and returns from six customer types (normal, high-return apparel shopper, policy abuser, wardrober, ring member, account-takeover victim). |
| Splits | `retrace/splits.py` | Time-ordered train / calibration / test split that also keeps accounts linked by device, address or payment token on one side. Includes a leakage check against a random split. |
| Graph & history features | `retrace/graph_seq.py` | One chronological pass over accounts, devices, addresses and drop-off hubs. Confirmed abuse labels become visible to features only 14 days after the return, to mimic warehouse inspection time. |
| Friction control | `retrace/conformal.py` | Split-conformal threshold per customer group that keeps the share of honest returns flagged at or below α (default 0.5%). Small groups fall back to a parent group rather than to an uncertified threshold. |
| Action policy | `retrace/policy.py` | Chooses instant refund, warehouse scan hold, photo/ID step-up or manual hold by expected recovery minus operating cost minus expected churn of honest customers. Manual hold needs the friction-control flag. |
| Evidence | `retrace/verifier.py` | Ten deterministic rules (weight deficit, fast INR claim, shared device/address, shared damage-photo hash, …) that produce a JSON record with a SHA-256 digest of the inputs. The rules explain why a return was held; they are not proof of abuse. |
| Pipeline | `retrace/pipeline.py` | Runs the five feature-stage ablation, conformal audit, policy comparison and a sample evidence record. |

## Setup

Python 3.9 or later.

```bash
git clone https://github.com/thebigshaikh/retrace-return-abuse.git
cd retrace-return-abuse
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

On macOS, LightGBM needs OpenMP: `brew install libomp`.

## Run on synthetic data

```bash
python scripts/run_benchmark.py --rows 30000 --alpha 0.005
```

This takes about a minute and writes `retrace_results.json`. Options:

- `--rows`: number of synthetic orders (default 30000)
- `--alpha`: target share of honest returns flagged for manual hold (default 0.005)
- `--seed`: generator and model seed (default 42)
- `--out`: output path

The committed `retrace_results.json` was produced with the defaults and is reproducible bit for bit.

Run the tests:

```bash
pytest -v
```

## Run on your own data

```bash
python scripts/run_benchmark.py --csv path/to/returns.csv --alpha 0.005
```

One row per return. Columns:

| Column | Required | Notes |
|---|---|---|
| `is_abuse` *or* `abuse_type` | yes | `is_abuse`: 1 or 0. `abuse_type`: any text; values containing "legit" or "normal" count as honest. |
| `order_date` | yes | Any format pandas can parse. Splits are by time. |
| `customer_id` | yes | Needed for history and graph features. |
| `order_value` | yes | In your currency. |
| `product_category` | yes | Values `Apparel` and `Footwear` enable the apparel group in friction control. |
| `order_id` | recommended | Shown in evidence records. |
| `device_hash`, `address_norm`, `payment_token` | recommended | Link accounts for the graph features and the leak-free split. Without them, accounts are only linked by `customer_id`. |
| `items_in_order`, `days_to_return`, `return_reason_code`, `refund_channel`, `payment_method`, `account_age_days`, `prior_order_count`, `prior_return_value_sum`, `avg_prior_order_value`, `is_weekend_order`, `is_holiday_season` | optional | Base features, used when present. `return_reason_code = "INR"` marks item-not-received claims for the rules baseline. |
| `predicted_ltv` | optional | Customer lifetime value for the policy; 450 is assumed otherwise. |
| `carrier_weight_delta_norm`, `scan_to_claim_latency_min`, `dropoff_geohash_div_km`, `dropoff_hub_id` | optional | Logistics telemetry. See `scripts/warehouse_joins.sql`. |
| `cross_turn_contradiction_score`, `template_embedding_sim`, `photo_phash_cluster_size`, `pre_purchase_spec_bypass`, `portal_clipboard_paste_flag`, `credit_liquidation_hrs` | optional | Session, text and media signals. |
| `apparel_size_bracket_ratio`, `regional_carrier_exception_idx`, `trailing_12m_net_margin` | optional | Signals that point toward an honest customer. |

When you pass a CSV, only the columns present are used. Stages whose features are missing produce the same numbers as the stage before them.

**Do not use `--synthetic-telemetry` with real data.** The simulated telemetry columns are generated from the label, so adding them to real data leaks the answer into the features. The flag exists only to demo the full pipeline on a public labelled dataset.

### Building the telemetry columns

`scripts/warehouse_joins.sql` is a Snowflake/BigQuery template that computes `carrier_weight_delta_norm`, `scan_to_claim_latency_min`, `dropoff_geohash_div_km` and `apparel_size_bracket_ratio` from standard `orders`, `returns` and `carrier_scans` tables. Export the result to CSV and pass it with `--csv`.

### Things to check on real data

- **Labels.** In production, "honest" usually means "not caught". Honest-customer friction measured against those labels is a lower bound, unless you audit a random sample.
- **Group sizes.** At α = 0.005, each friction-control group needs at least 199 honest returns in the calibration window. Smaller groups use their parent group's threshold.
- **Costs.** Operating cost, churn probability and recovery rate for each action are set in `retrace/policy.py`. The defaults are assumptions; replace them with your own figures before reading dollar results.

## Evaluation scripts

These reproduce the multi-seed results in `results/`. They use synthetic data only.

```bash
# 20 seeds x 4 rolling windows, all feature stages, controllers and baselines
# (per-seed checkpoints in <out dir>/seeds/ let an interrupted run resume)
python scripts/robustness_eval.py --seeds 20 --jobs 4 --out results/robustness/runs.json
python scripts/analyze_robustness.py                     # writes results/robustness/summary.md

# held-out seeds 21-40
python scripts/robustness_eval.py --seeds 20 --seed-offset 21 --jobs 4 --out results/validation/runs.json
python scripts/analyze_robustness.py --runs results/validation/runs.json --out results/validation/summary.md

# effect of how persistently accounts abuse
python scripts/persistence_sweep.py --seeds 20 --jobs 4
python scripts/analyze_persistence.py

# evidence-rule firing rates on held returns
python scripts/verifier_eval.py --seeds 20 --jobs 4
```

Each LightGBM model runs on one thread, and parallelism comes from `--jobs`. On a machine with 8 GB of memory, keep `--jobs` at 4 or below.

## Repository layout

```text
retrace/            library code (see table above)
scripts/
  run_benchmark.py      single run, synthetic or CSV
  robustness_eval.py    multi-seed, multi-window evaluation
  analyze_*.py          summaries with confidence intervals
  persistence_sweep.py  abuse-persistence sweep
  verifier_eval.py      evidence-rule evaluation
  warehouse_joins.sql   feature SQL template
tests/              leakage, conformal bound and rule tests
results/            multi-seed outputs and summaries
```

## Limitations
- The graph and history features help only when the same accounts or devices abuse repeatedly.
- Friction control limits manual holds only. Scan holds and photo/ID requests are priced by the policy but not capped.

## Provenance

See [PROVENANCE.md](PROVENANCE.md) for the public sources behind RETRACE's fraud patterns, signals, and methods, as well as the author's own modelling assumptions.
