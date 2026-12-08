"""
Leakage-Free Temporal & Connected-Component Entity-Disjoint Splitting.

Directly addresses benchmark inflation caused by:
  1. Temporal leakage (future outcomes/velocities bleeding into training)
  2. Entity-cluster leakage (multi-account rings split across train & test)
"""

from collections import defaultdict
from typing import Dict, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score


class _UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def assign_entity_components(
    df: pd.DataFrame,
    entity_cols=("customer_id", "device_hash", "address_norm", "payment_token"),
) -> np.ndarray:
    """
    Group rows into connected components across shared accounts, devices,
    normalized shipping addresses, and payment tokens.
    """
    n = len(df)
    uf = _UnionFind(n)
    available = [c for c in entity_cols if c in df.columns]

    for col in available:
        first_seen = {}
        vals = df[col].astype(str).values
        for idx, val in enumerate(vals):
            if val in ("nan", "None", ""):
                continue
            if val in first_seen:
                uf.union(first_seen[val], idx)
            else:
                first_seen[val] = idx

    return np.array([uf.find(i) for i in range(n)], dtype=np.int64)


def temporal_entity_disjoint_split(
    df: pd.DataFrame,
    train_frac: float = 0.65,
    cal_frac: float = 0.15,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, int]]:
    """
    Strict 3-way split:
      - Train: earliest `train_frac` chronologically
      - Calibration (for Conformal Risk Control): next `cal_frac`
      - Test: final `1 - train_frac - cal_frac`

    Enforces connected-component disjointness so NO account, device, address,
    or payment token appearing in Train can appear in Test (and optionally Cal).
    """
    df = df.sort_values("order_date").reset_index(drop=True)
    comp_ids = assign_entity_components(df)
    df = df.copy()
    df["_entity_component"] = comp_ids

    n = len(df)
    t1 = int(n * train_frac)
    t2 = int(n * (train_frac + cal_frac))

    train_df = df.iloc[:t1].copy()
    cal_raw = df.iloc[t1:t2].copy()
    test_raw = df.iloc[t2:].copy()

    train_comps = set(train_df["_entity_component"].unique())
    cal_df = cal_raw[~cal_raw["_entity_component"].isin(train_comps)].copy()

    seen_comps = train_comps | set(cal_df["_entity_component"].unique())
    test_df = test_raw[~test_raw["_entity_component"].isin(seen_comps)].copy()

    stats = {
        "total_rows": n,
        "train_rows": len(train_df),
        "cal_rows": len(cal_df),
        "test_rows": len(test_df),
        "cal_leaked_removed": len(cal_raw) - len(cal_df),
        "test_leaked_removed": len(test_raw) - len(test_df),
    }
    return train_df, cal_df, test_df, stats


def run_leakage_diagnostic(
    df: pd.DataFrame,
    feature_cols: list,
    model_factory,
    target_col: str = "is_abuse",
    seed: int = 42,
) -> Dict[str, float]:
    """
    Quantify benchmark inflation by comparing:
      (A) Naive Random 80/20 Split (leaky across time & rings)
      (B) Strict Temporal + Entity-Disjoint Split
    """
    # (A) Naive random split
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(df))
    cut = int(len(df) * 0.80)
    r_train = df.iloc[perm[:cut]]
    r_test = df.iloc[perm[cut:]]

    X_rt, y_rt = _prep_matrix(r_train, feature_cols), r_train[target_col].values
    X_re, y_re = _prep_matrix(r_test, feature_cols), r_test[target_col].values
    m_rand = model_factory()
    m_rand.fit(X_rt, y_rt)
    p_rand = m_rand.predict_proba(X_re)[:, 1]

    # (B) Strict split
    s_train, s_cal, s_test, _ = temporal_entity_disjoint_split(df)
    s_train_full = pd.concat([s_train, s_cal], ignore_index=True)
    X_st, y_st = _prep_matrix(s_train_full, feature_cols), s_train_full[target_col].values
    X_se, y_se = _prep_matrix(s_test, feature_cols), s_test[target_col].values
    m_strict = model_factory()
    m_strict.fit(X_st, y_st)
    p_strict = m_strict.predict_proba(X_se)[:, 1]

    rand_prauc = float(average_precision_score(y_re, p_rand))
    strict_prauc = float(average_precision_score(y_se, p_strict))
    return {
        "random_split_pr_auc": round(rand_prauc, 4),
        "strict_split_pr_auc": round(strict_prauc, 4),
        "pr_auc_inflation_pts": round((rand_prauc - strict_prauc) * 100.0, 2),
        "random_split_roc_auc": round(float(roc_auc_score(y_re, p_rand)), 4),
        "strict_split_roc_auc": round(float(roc_auc_score(y_se, p_strict)), 4),
    }


def _prep_matrix(df: pd.DataFrame, feature_cols: list) -> pd.DataFrame:
    X = df[feature_cols].copy()
    for c in X.select_dtypes(include=["object", "category"]).columns:
        X[c] = X[c].astype("category")
    return X
