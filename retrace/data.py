"""
Data ingestion and multi-signal telemetry augmentation.

Supports loading the public Kaggle dataset:
    sarveshchhetri/e-commerce-return-abuse-detection-dataset
and falls back to a calibrated synthetic longitudinal generator matching the
same 4-class retail return taxonomy (Legitimate, Policy Abuser, Fraudulent Return,
Wardrobing) with realistic cohort arrivals, partial signal observability,
and seasonal holiday distribution shift.
"""

import glob
import os
from typing import Optional
import numpy as np
import pandas as pd


def load_or_generate_dataset(
    local_csv_path: Optional[str] = None,
    use_kaggle: bool = False,
    n_rows: int = 40000,
    seed: int = 42,
) -> pd.DataFrame:
    """Load the Kaggle CSV if available, else generate a calibrated longitudinal dataset."""
    if local_csv_path and os.path.exists(local_csv_path):
        df = pd.read_csv(local_csv_path)
        return _standardize_columns(df, seed=seed)

    if use_kaggle:
        try:
            import kagglehub
            path = kagglehub.dataset_download(
                "sarveshchhetri/e-commerce-return-abuse-detection-dataset"
            )
            csv_files = glob.glob(os.path.join(path, "*.csv"))
            if csv_files:
                df = pd.read_csv(csv_files[0])
                return _standardize_columns(df, seed=seed)
        except Exception as exc:
            print(f"[RETRACE] Kaggle download unavailable ({exc}); using calibrated synthetic generator.")

    return _generate_calibrated_longitudinal_dataset(n_rows=n_rows, seed=seed)


def _standardize_columns(df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """Normalize schema from Kaggle CSV and ensure entity/temporal keys exist."""
    rng = np.random.default_rng(seed)
    df = df.copy()
    n = len(df)

    label_col = next((c for c in ["abuse_type", "abuse_label", "label"] if c in df.columns), None)
    if label_col is None:
        raise KeyError("Expected an abuse_type or abuse_label column in dataset.")
    df["abuse_type"] = df[label_col].astype(str)
    labels_lower = df["abuse_type"].str.lower()
    df["is_abuse"] = (~labels_lower.str.contains("legit|normal|^0$")).astype(int)

    if "order_date" not in df.columns:
        start = pd.Timestamp("2025-01-01")
        offsets = np.sort(rng.integers(0, 365 * 24 * 60, size=n))
        df["order_date"] = start + pd.to_timedelta(offsets, unit="m")
    else:
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    if "customer_id" not in df.columns:
        n_customers = max(1000, n // 4)
        df["customer_id"] = [f"CUST_{i:06d}" for i in rng.integers(0, n_customers, size=n)]
    if "order_value" not in df.columns:
        df["order_value"] = np.round(rng.lognormal(mean=4.4, sigma=0.75, size=n), 2)
    if "product_category" not in df.columns:
        cats = ["Apparel", "Footwear", "Electronics", "Home", "Beauty", "Accessories"]
        df["product_category"] = rng.choice(cats, size=n, p=[0.30, 0.18, 0.20, 0.12, 0.10, 0.10])

    return df.sort_values("order_date").reset_index(drop=True)


def _generate_calibrated_longitudinal_dataset(n_rows: int = 40000, seed: int = 42) -> pd.DataFrame:
    """
    Generate a realistic 12-month longitudinal e-commerce return dataset with:
      - Continuous monthly customer & fraud-ring cohort signups (so out-of-time
        entity-disjoint splits preserve thousands of genuine new accounts/rings)
      - Multi-order customer trajectories
      - Organized multi-account refund rings sharing devices/addresses/dropoff hubs
      - Account Takeover (ATO) behavioral drift on dormant legitimate accounts
      - High-return honest apparel size-bracketing shoppers
      - Noisy, overlapping telemetry distributions (preventing unrealistic 1.00 AUC)
    """
    rng = np.random.default_rng(seed)
    n_accounts = n_rows // 3  # ~13,333 accounts averaging ~3 return events over active window

    # Latent account archetypes
    # 0: Normal Honest (63%), 1: High-Return Apparel VIP (15%),
    # 2: Opportunistic Policy Abuser (8%), 3: Wardrober (6%),
    # 4: Organized Fraud Ring Member (5%), 5: Compromised/ATO Account (3%)
    archetypes = rng.choice(
        [0, 1, 2, 3, 4, 5],
        size=n_accounts,
        p=[0.63, 0.15, 0.08, 0.06, 0.05, 0.03],
    )

    # Continuous cohort acquisition across the 365-day year:
    # 40% pre-existing accounts (signup_day = 0), 60% new cohorts arriving uniformly days 1..335
    signup_day = np.where(
        rng.random(n_accounts) < 0.40,
        0,
        rng.integers(1, 335, size=n_accounts),
    )

    # Create organized fraud rings (3-7 accounts per ring sharing signup epoch + infrastructure)
    ring_ids = np.full(n_accounts, -1)
    ring_members = np.where(archetypes == 4)[0]
    n_rings = max(25, len(ring_members) // 5)
    ring_ids[ring_members] = rng.integers(0, n_rings, size=len(ring_members))

    acct_device = np.array([f"DEV_{i:06d}" for i in range(n_accounts)], dtype=object)
    acct_addr = np.array([f"ADDR_{i:06d}" for i in range(n_accounts)], dtype=object)
    acct_pay = np.array([f"PAY_{i:06d}" for i in range(n_accounts)], dtype=object)
    acct_zip3 = rng.integers(100, 999, size=n_accounts)
    acct_age_base = np.where(signup_day == 0, rng.integers(60, 950, size=n_accounts), rng.integers(1, 20, size=n_accounts))

    # Realistic overlapping LTV distributions
    acct_ltv = np.where(
        archetypes == 1,
        rng.lognormal(6.9, 0.45, size=n_accounts),  # Apparel VIPs (~$1,000)
        np.where(
            archetypes == 0,
            rng.lognormal(5.9, 0.65, size=n_accounts),  # Normal honest (~$365)
            rng.lognormal(5.4, 0.65, size=n_accounts),  # Abusers (~$220, overlaps heavily)
        ),
    )

    # Inject shared infrastructure for fraud rings (aligned to ring launch window)
    for r in range(n_rings):
        members = np.where(ring_ids == r)[0]
        if len(members) < 2:
            continue
        ring_launch = int(rng.integers(0, 325))
        signup_day[members] = np.clip(ring_launch + rng.integers(0, 12, size=len(members)), 0, 345)
        shared_dev = f"RING_DEV_{r:04d}"
        shared_addr = f"RING_ADDR_{r:04d}"
        for idx, m in enumerate(members):
            if idx % 2 == 0 or rng.random() < 0.65:
                acct_device[m] = shared_dev
            if idx % 2 == 1 or rng.random() < 0.55:
                acct_addr[m] = shared_addr

    # Sample order-to-account assignments weighted by active window length
    active_span = np.maximum(15, 365 - signup_day)
    acct_weights = active_span / active_span.sum()
    acct_idx = rng.choice(n_accounts, size=n_rows, p=acct_weights)

    # Order date strictly >= account signup_day
    start_ts = pd.Timestamp("2025-01-01")
    s_days = signup_day[acct_idx]
    span = np.maximum(1, 365 - s_days)
    day_offsets = s_days + (rng.random(n_rows) * span).astype(int)
    minute_offsets = rng.integers(0, 1440, size=n_rows)
    order_dates = start_ts + pd.to_timedelta(day_offsets, unit="D") + pd.to_timedelta(minute_offsets, unit="m")

    df = pd.DataFrame({
        "order_id": [f"ORD_{i:07d}" for i in range(n_rows)],
        "customer_id": [f"CUST_{i:06d}" for i in acct_idx],
        "acct_archetype": archetypes[acct_idx],
        "order_date": order_dates,
        "account_age_days": acct_age_base[acct_idx] + (day_offsets - s_days),
        "device_hash": acct_device[acct_idx],
        "address_norm": acct_addr[acct_idx],
        "payment_token": acct_pay[acct_idx],
        "dest_zip3": acct_zip3[acct_idx],
        "predicted_ltv": np.round(acct_ltv[acct_idx], 2),
    })
    df = df.sort_values("order_date").reset_index(drop=True)

    # Assign categories and order values conditioned on archetype (with realistic overlap)
    arch = df["acct_archetype"].values
    n = len(df)
    cats = np.empty(n, dtype=object)
    vals = np.zeros(n)

    for a_id, cat_probs, val_mu in [
        (0, [0.27, 0.16, 0.20, 0.17, 0.10, 0.10], 4.30),
        (1, [0.58, 0.27, 0.05, 0.04, 0.03, 0.03], 4.65),
        (2, [0.28, 0.18, 0.24, 0.14, 0.08, 0.08], 4.55),
        (3, [0.52, 0.24, 0.10, 0.06, 0.04, 0.04], 4.85),
        (4, [0.16, 0.16, 0.48, 0.08, 0.06, 0.06], 5.15),
        (5, [0.22, 0.16, 0.40, 0.10, 0.06, 0.06], 4.95),
    ]:
        mask = arch == a_id
        if mask.any():
            cats[mask] = rng.choice(
                ["Apparel", "Footwear", "Electronics", "Home", "Beauty", "Accessories"],
                size=mask.sum(),
                p=cat_probs,
            )
            vals[mask] = np.round(rng.lognormal(val_mu, 0.65, size=mask.sum()), 2)

    df["product_category"] = cats
    df["order_value"] = np.clip(vals, 12.0, 2800.0)
    df["items_in_order"] = np.where(
        arch == 1,
        rng.integers(2, 6, size=n),
        rng.integers(1, 4, size=n),
    )

    # Ground-truth abuse_type (~12% overall abuse rate, realistic mix of legit orders by abusers)
    order_month = df["order_date"].dt.month.values
    abuse_type = np.full(n, "Legitimate", dtype=object)

    m2 = (arch == 2) & (rng.random(n) < 0.45)
    abuse_type[m2] = "Policy Abuser"
    m3 = (arch == 3) & (rng.random(n) < 0.55)
    abuse_type[m3] = "Wardrobing"
    m4 = (arch == 4) & (rng.random(n) < 0.68)
    abuse_type[m4] = "Fraudulent Return"
    # ATO accounts: legitimate early, compromised later
    m5 = (arch == 5) & (order_month >= 7) & (rng.random(n) < 0.62)
    abuse_type[m5] = "Fraudulent Return"
    # Opportunistic occasional abuse by normal accounts
    m0 = (arch == 0) & (rng.random(n) < 0.012)
    abuse_type[m0] = "Policy Abuser"

    df["abuse_type"] = abuse_type
    df["is_abuse"] = (df["abuse_type"] != "Legitimate").astype(int)

    # Standard tabular baseline features
    df["days_to_return"] = np.where(
        df["abuse_type"] == "Wardrobing",
        rng.integers(10, 29, size=n),
        np.where(
            df["abuse_type"] == "Fraudulent Return",
            rng.integers(0, 7, size=n),
            rng.integers(1, 25, size=n),
        ),
    )
    df["return_reason_code"] = np.where(
        df["abuse_type"] == "Fraudulent Return",
        rng.choice(["INR", "EMPTY_BOX", "DAMAGED", "WRONG_ITEM", "DOES_NOT_FIT"], size=n, p=[0.35, 0.25, 0.20, 0.12, 0.08]),
        np.where(
            df["abuse_type"] == "Wardrobing",
            rng.choice(["DOES_NOT_FIT", "CHANGED_MIND", "DEFECTIVE"], size=n, p=[0.48, 0.37, 0.15]),
            rng.choice(["DOES_NOT_FIT", "CHANGED_MIND", "DAMAGED", "INR", "WRONG_ITEM"], size=n, p=[0.46, 0.24, 0.15, 0.09, 0.06]),
        ),
    )
    df["refund_channel"] = np.where(
        df["abuse_type"] == "Fraudulent Return",
        rng.choice(["ORIGINAL_PAYMENT", "IN_STORE_CASH", "INSTANT_STORE_CREDIT"], size=n, p=[0.48, 0.27, 0.25]),
        rng.choice(["ORIGINAL_PAYMENT", "IN_STORE_CASH", "INSTANT_STORE_CREDIT"], size=n, p=[0.74, 0.09, 0.17]),
    )
    df["payment_method"] = rng.choice(["CREDIT_CARD", "DEBIT_CARD", "BNPL", "GIFT_CARD"], size=n, p=[0.54, 0.22, 0.15, 0.09])
    df["is_weekend_order"] = (df["order_date"].dt.dayofweek >= 5).astype(int)
    df["is_holiday_season"] = df["order_date"].dt.month.isin([11, 12]).astype(int)

    # Strictly causal base account counters
    df["prior_order_count"] = df.groupby("customer_id").cumcount()
    df["prior_return_value_sum"] = (
        df.groupby("customer_id")["order_value"].cumsum() - df["order_value"]
    )
    df["avg_prior_order_value"] = np.where(
        df["prior_order_count"] > 0,
        df["prior_return_value_sum"] / np.maximum(df["prior_order_count"], 1),
        df["order_value"],
    )

    return df


def augment_multi_signal_telemetry(df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """
    Attach RETRACE's four non-traditional telemetry streams with realistic
    partial observability and signal-to-noise overlap:
      1. Physical Logistics & Carrier Telemetry
      2. Session & Checkout Micro-Telemetry
      3. Pragmatic & Cross-Turn Conversational Predicates
      4. Honest-Shopper Exoneration Counter-Signals
    """
    rng = np.random.default_rng(seed + 101)
    df = df.copy()
    n = len(df)

    labels = df["abuse_type"].astype(str).str.lower()
    is_fraud = labels.str.contains("fraud").values
    is_wardrobe = labels.str.contains("wardrob").values
    is_policy = labels.str.contains("policy").values
    is_abuse = df["is_abuse"].values == 1
    is_legit = ~is_abuse
    is_apparel = df["product_category"].astype(str).str.lower().str.contains("apparel|footwear|cloth").values

    # ---- Stream 1: Physical Logistics & Carrier Telemetry ----
    outbound_kg = np.round(rng.uniform(0.35, 3.80, size=n), 3)
    weight_delta = rng.normal(0.0, 0.05, size=n)
    # Only ~45% of fraudulent returns exhibit a physical weight deficit (others are INR or full-weight swaps)
    fraud_swap_mask = is_fraud & (rng.random(n) < 0.45)
    weight_delta[fraud_swap_mask] = rng.normal(-0.42, 0.22, size=fraud_swap_mask.sum())
    # ~2% of honest returns have carrier weighing errors / missing outer box
    honest_scale_err = is_legit & (rng.random(n) < 0.02)
    weight_delta[honest_scale_err] = rng.normal(-0.28, 0.12, size=honest_scale_err.sum())
    weight_delta = np.clip(weight_delta, -0.95, 0.25)

    df["warehouse_manifest_kg"] = outbound_kg
    df["carrier_inbound_kg"] = np.round(outbound_kg * (1.0 + weight_delta), 3)
    df["carrier_weight_delta_norm"] = np.round(weight_delta, 4)

    # Scan-to-claim latency (minutes): ~35% of fraud uses fast webhook monitoring
    latency = rng.lognormal(mean=7.1, sigma=1.35, size=n)
    fast_inr_mask = is_fraud & (rng.random(n) < 0.35)
    latency[fast_inr_mask] = rng.lognormal(mean=2.6, sigma=0.95, size=fast_inr_mask.sum())
    df["scan_to_claim_latency_min"] = np.round(np.clip(latency, 1.0, 25000.0), 1)

    # Drop-off geohash divergence (km): ~40% of fraud rings use distant hubs; ~5% honest travelers drop off far
    geo_div = rng.exponential(scale=6.5, size=n)
    ring_dropoff_mask = is_fraud & (rng.random(n) < 0.40)
    geo_div[ring_dropoff_mask] = rng.exponential(scale=45.0, size=ring_dropoff_mask.sum()) + 15.0
    honest_travel = is_legit & (rng.random(n) < 0.04)
    geo_div[honest_travel] = rng.exponential(scale=35.0, size=honest_travel.sum()) + 12.0
    df["dropoff_geohash_div_km"] = np.round(np.clip(geo_div, 0.2, 600.0), 2)

    normal_hubs = [f"HUB_{h:04d}" for h in rng.integers(0, 900, size=n)]
    ring_hubs = [f"CONSOL_HUB_{h:02d}" for h in rng.integers(0, 18, size=n)]
    df["dropoff_hub_id"] = np.where(ring_dropoff_mask, ring_hubs, normal_hubs)

    # ---- Stream 2: Session & Checkout Micro-Telemetry ----
    spec_bypass = rng.beta(2.2, 3.8, size=n)
    spec_bypass[is_wardrobe] = rng.beta(3.6, 2.5, size=is_wardrobe.sum())
    spec_bypass[is_fraud] = rng.beta(3.8, 2.4, size=is_fraud.sum())
    df["pre_purchase_spec_bypass"] = np.round(spec_bypass, 4)

    paste_prob = np.where(is_fraud, 0.32, np.where(is_policy, 0.20, 0.06))
    df["portal_clipboard_paste_flag"] = (rng.random(n) < paste_prob).astype(int)

    liq_hrs = rng.lognormal(mean=4.8, sigma=1.3, size=n)
    fast_liq = (is_fraud | is_policy) & (rng.random(n) < 0.38)
    liq_hrs[fast_liq] = rng.lognormal(mean=1.6, sigma=0.9, size=fast_liq.sum())
    df["credit_liquidation_hrs"] = np.round(np.clip(liq_hrs, 0.2, 2000.0), 2)

    # ---- Stream 3: Pragmatic & Cross-Turn Conversational Signals ----
    contradiction = rng.beta(1.4, 7.0, size=n)
    contradiction[is_fraud] = rng.beta(2.6, 3.5, size=is_fraud.sum())
    contradiction[is_policy] = rng.beta(2.1, 4.2, size=is_policy.sum())
    df["cross_turn_contradiction_score"] = np.round(contradiction, 4)

    script_sim = rng.beta(2.2, 4.5, size=n)
    script_sim[is_abuse] = rng.beta(3.5, 3.0, size=is_abuse.sum())
    df["template_embedding_sim"] = np.round(script_sim, 4)

    phash_cluster = np.ones(n, dtype=int)
    dup_photo_mask = is_fraud & (rng.random(n) < 0.22)
    phash_cluster[dup_photo_mask] = rng.integers(2, 7, size=dup_photo_mask.sum())
    df["photo_phash_cluster_size"] = phash_cluster

    # ---- Stream 4: Honest-Shopper Exoneration Signals ----
    size_bracket = np.zeros(n)
    legit_apparel = is_legit & is_apparel
    size_bracket[legit_apparel] = rng.beta(4.2, 2.2, size=legit_apparel.sum())
    # Some wardrobers also buy multiple sizes (~20% overlap)
    size_bracket[is_wardrobe & is_apparel] = rng.beta(1.5, 4.8, size=(is_wardrobe & is_apparel).sum())
    df["apparel_size_bracket_ratio"] = np.round(size_bracket, 4)

    carrier_exc = rng.normal(1.0, 0.28, size=n)
    legit_inr = is_legit & (df["return_reason_code"].values == "INR")
    carrier_exc[legit_inr] = rng.normal(1.85, 0.65, size=legit_inr.sum())
    df["regional_carrier_exception_idx"] = np.round(np.clip(carrier_exc, 0.5, 5.5), 3)

    # Overlapping trailing 12-month net margin (abusers & new honest shoppers both overlap around $0-$250)
    net_margin = rng.normal(240.0, 260.0, size=n)
    if "acct_archetype" in df.columns:
        vip_mask = df["acct_archetype"].values == 1
        net_margin[vip_mask] = rng.normal(820.0, 340.0, size=vip_mask.sum())
    net_margin[is_abuse] = rng.normal(40.0, 210.0, size=is_abuse.sum())
    df["trailing_12m_net_margin"] = np.round(net_margin, 2)

    return df
