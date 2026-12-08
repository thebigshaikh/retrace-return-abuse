"""
Causal Heterogeneous Temporal Graph & Longitudinal Behavioral Drift Encoder.

Computes inductive graph and sequence features strictly forward in time:
  - Enforces a realistic warehouse label-maturation delay (default: 14 days)
    so recent unconfirmed returns NEVER leak ground-truth labels into graph
    neighborhood statistics.
  - Connects {Account <-> Device <-> Normalized Address <-> Dropoff Hub}
    to surface multi-account refund rings.
  - Tracks exponentially weighted longitudinal order-value & category drift
    to detect Account Takeover (ATO) on dormant legitimate accounts.
"""

from collections import defaultdict, deque
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd


class CausalTemporalGraphSequenceEncoder:
    def __init__(self, label_delay_days: int = 14, ewma_alpha: float = 0.35):
        self.label_delay_days = label_delay_days
        self.ewma_alpha = ewma_alpha

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Single chronological pass over `df` (must be sorted by `order_date`).
        Returns a DataFrame of causal graph + sequence features aligned to `df.index`.
        """
        df = df.sort_values("order_date").reset_index(drop=True)
        n = len(df)

        # Output arrays
        dev_distinct_accts = np.zeros(n, dtype=np.float32)
        addr_distinct_accts = np.zeros(n, dtype=np.float32)
        hub_distinct_accts_30d = np.zeros(n, dtype=np.float32)
        graph_matured_abuse_rate = np.zeros(n, dtype=np.float32)
        graph_ring_risk_score = np.zeros(n, dtype=np.float32)

        seq_value_zscore_drift = np.zeros(n, dtype=np.float32)
        seq_category_novelty = np.zeros(n, dtype=np.float32)
        seq_days_since_prev_order = np.zeros(n, dtype=np.float32)
        seq_return_velocity_30d = np.zeros(n, dtype=np.float32)

        # Entity state trackers
        dev_to_accts: Dict[str, set] = defaultdict(set)
        addr_to_accts: Dict[str, set] = defaultdict(set)
        hub_events: Dict[str, deque] = defaultdict(deque)  # (ts_days, acct_id)

        # Matured label counters (only updated after ts + label_delay_days)
        pending_labels: deque = deque()  # (mature_ts_days, dev, addr, hub, is_abuse)
        entity_matured_total: Dict[str, int] = defaultdict(int)
        entity_matured_abuse: Dict[str, int] = defaultdict(int)

        # Per-account longitudinal sequence state
        acct_ewma_val: Dict[str, float] = {}
        acct_ewma_var: Dict[str, float] = {}
        acct_cats_seen: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        acct_last_ts: Dict[str, float] = {}
        acct_recent_ts: Dict[str, deque] = defaultdict(deque)

        ts_days_arr = (df["order_date"] - df["order_date"].iloc[0]).dt.total_seconds().values / 86400.0
        accts = df["customer_id"].astype(str).values
        devs = df["device_hash"].astype(str).values if "device_hash" in df.columns else accts
        addrs = df["address_norm"].astype(str).values if "address_norm" in df.columns else accts
        hubs = df["dropoff_hub_id"].astype(str).values if "dropoff_hub_id" in df.columns else np.full(n, "HUB_0")
        vals = df["order_value"].values.astype(np.float64)
        cats = df["product_category"].astype(str).values
        labels = df["is_abuse"].values.astype(int)

        for i in range(n):
            t = ts_days_arr[i]
            acct = accts[i]
            dev = devs[i]
            addr = addrs[i]
            hub = hubs[i]
            val = vals[i]
            cat = cats[i]

            # 1. Release matured labels whose warehouse inspection window has elapsed
            while pending_labels and pending_labels[0][0] <= t:
                _, p_dev, p_addr, p_hub, p_lbl = pending_labels.popleft()
                for key in (f"D:{p_dev}", f"A:{p_addr}", f"H:{p_hub}"):
                    entity_matured_total[key] += 1
                    entity_matured_abuse[key] += p_lbl

            # 2. Extract CAUSAL graph features BEFORE updating current event
            d_accts = len(dev_to_accts[dev] - {acct})
            a_accts = len(addr_to_accts[addr] - {acct})
            dev_distinct_accts[i] = d_accts
            addr_distinct_accts[i] = a_accts

            # Rolling 30-day unique accounts using same dropoff hub
            hq = hub_events[hub]
            while hq and (t - hq[0][0]) > 30.0:
                hq.popleft()
            hub_distinct_accts_30d[i] = len({a for _, a in hq if a != acct})

            # Bayesian-smoothed matured neighborhood abuse rate across Device + Address + Hub
            tot_m = (
                entity_matured_total[f"D:{dev}"]
                + entity_matured_total[f"A:{addr}"]
                + 0.25 * entity_matured_total[f"H:{hub}"]
            )
            ab_m = (
                entity_matured_abuse[f"D:{dev}"]
                + entity_matured_abuse[f"A:{addr}"]
                + 0.25 * entity_matured_abuse[f"H:{hub}"]
            )
            # Prior = 0.08 with pseudocount 4.0
            smoothed_rate = (ab_m + 0.08 * 4.0) / (tot_m + 4.0)
            graph_matured_abuse_rate[i] = smoothed_rate
            graph_ring_risk_score[i] = (
                np.log1p(d_accts) * 0.45
                + np.log1p(a_accts) * 0.40
                + np.log1p(hub_distinct_accts_30d[i]) * 0.15
            ) * (0.5 + smoothed_rate)

            # 3. Extract CAUSAL longitudinal sequence / ATO drift features
            if acct in acct_ewma_val:
                mu = acct_ewma_val[acct]
                std = np.sqrt(max(acct_ewma_var[acct], 25.0))
                seq_value_zscore_drift[i] = np.clip((val - mu) / std, -4.0, 8.0)

                total_cat_orders = sum(acct_cats_seen[acct].values())
                seen_this_cat = acct_cats_seen[acct].get(cat, 0)
                seq_category_novelty[i] = 1.0 - (seen_this_cat / max(total_cat_orders, 1))
                seq_days_since_prev_order[i] = t - acct_last_ts[acct]
            else:
                seq_value_zscore_drift[i] = 0.0
                seq_category_novelty[i] = 0.5
                seq_days_since_prev_order[i] = -1.0

            rq = acct_recent_ts[acct]
            while rq and (t - rq[0]) > 30.0:
                rq.popleft()
            seq_return_velocity_30d[i] = len(rq)

            # 4. Update state AFTER feature extraction
            dev_to_accts[dev].add(acct)
            addr_to_accts[addr].add(acct)
            hq.append((t, acct))
            rq.append(t)
            acct_last_ts[acct] = t
            acct_cats_seen[acct][cat] += 1

            if acct not in acct_ewma_val:
                acct_ewma_val[acct] = val
                acct_ewma_var[acct] = (val * 0.25) ** 2
            else:
                diff = val - acct_ewma_val[acct]
                acct_ewma_val[acct] += self.ewma_alpha * diff
                acct_ewma_var[acct] = (1.0 - self.ewma_alpha) * (
                    acct_ewma_var[acct] + self.ewma_alpha * diff * diff
                )

            # Queue label for future maturation (strictly causal)
            pending_labels.append((t + self.label_delay_days, dev, addr, hub, labels[i]))

        return pd.DataFrame({
            "graph_dev_shared_accts": dev_distinct_accts,
            "graph_addr_shared_accts": addr_distinct_accts,
            "graph_hub_shared_accts_30d": hub_distinct_accts_30d,
            "graph_matured_abuse_rate": graph_matured_abuse_rate,
            "graph_ring_risk_score": graph_ring_risk_score,
            "seq_value_zscore_drift": seq_value_zscore_drift,
            "seq_category_novelty": seq_category_novelty,
            "seq_days_since_prev_order": seq_days_since_prev_order,
            "seq_return_velocity_30d": seq_return_velocity_30d,
        }, index=df.index)
