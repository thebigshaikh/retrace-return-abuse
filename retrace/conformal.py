"""
Mondrian (Group-Conditional) Conformal Risk Control & Adaptive Conformal Inference.

Provides finite-sample mathematical guarantees on Honest-Shopper Friction:
    P(Flagged | Y = Legitimate, Group = g) <= alpha

Protects both the global customer population AND high-return legitimate
subgroups (e.g., Apparel Size-Bracketing buyers) against threshold drift.
"""

from typing import Dict, Optional
import numpy as np


class MondrianConformalRiskController:
    """
    Split Mondrian Conformal Controller calibrated on legitimate (Y=0) returns.
    Computes exact finite-sample quantile thresholds:
        q_hat(g) = Quantile_{ceil((n_g + 1)*(1 - alpha)) / n_g}(scores_{Y=0, G=g})
    """

    def __init__(self, alpha: float = 0.005):
        self.alpha = alpha
        self.global_threshold_: float = 1.0
        self.group_thresholds_: Dict[str, float] = {}

    @staticmethod
    def min_calibration_size(alpha: float) -> int:
        """Smallest n for which ceil((n + 1)(1 - alpha)) <= n, i.e. a finite threshold
        with the finite-sample guarantee exists (199 for alpha = 0.005)."""
        return int(np.ceil((1.0 - alpha) / alpha - 1e-9))

    @staticmethod
    def _conformal_quantile(scores: np.ndarray, alpha: float) -> float:
        """Split-conformal threshold. Returns +inf when the calibration set is too small
        for any finite threshold to guarantee FPR <= alpha. (Clipping the quantile level
        to 1.0 and using the maximum score instead gives FPR up to 1/(n+1) > alpha.)"""
        n = len(scores)
        k = int(np.ceil((n + 1) * (1.0 - alpha) - 1e-9))
        if n == 0 or k > n:
            return float("inf")
        level = k / n
        return float(np.quantile(scores, level, method="higher"))

    def fit(
        self,
        cal_probs: np.ndarray,
        cal_y: np.ndarray,
        cal_groups: Optional[np.ndarray] = None,
        parent_groups: Optional[np.ndarray] = None,
    ) -> "MondrianConformalRiskController":
        """Fit per-group thresholds on legitimate calibration returns.

        A group with fewer than `min_calibration_size(alpha)` legitimate calibration
        examples cannot be certified on its own. It falls back to its parent group's
        threshold (`parent_groups`, aligned with `cal_groups`) when the parent is large
        enough, otherwise to the global threshold. Fallbacks are listed in
        `fallback_groups_`.
        """
        legit_mask = cal_y == 0
        n_min = self.min_calibration_size(self.alpha)
        self.global_threshold_ = self._conformal_quantile(cal_probs[legit_mask], self.alpha)

        self.group_thresholds_ = {}
        self.fallback_groups_ = {}
        if cal_groups is not None:
            cal_groups = np.asarray(cal_groups).astype(str)
            parent_thr = {}
            parent_of = {}
            if parent_groups is not None:
                parent_groups = np.asarray(parent_groups).astype(str)
                for p in np.unique(parent_groups):
                    p_mask = legit_mask & (parent_groups == p)
                    parent_thr[p] = (
                        self._conformal_quantile(cal_probs[p_mask], self.alpha)
                        if p_mask.sum() >= n_min else self.global_threshold_
                    )
                for g, p in zip(cal_groups, parent_groups):
                    parent_of.setdefault(g, p)
            for g in np.unique(cal_groups):
                g_mask = legit_mask & (cal_groups == g)
                if g_mask.sum() >= n_min:
                    self.group_thresholds_[g] = self._conformal_quantile(cal_probs[g_mask], self.alpha)
                elif g in parent_of:
                    self.group_thresholds_[g] = parent_thr[parent_of[g]]
                    self.fallback_groups_[g] = f"parent:{parent_of[g]}"
                else:
                    self.group_thresholds_[g] = self.global_threshold_
                    self.fallback_groups_[g] = "global"
        return self

    def get_thresholds(self, groups: Optional[np.ndarray] = None) -> np.ndarray:
        if groups is None or not self.group_thresholds_:
            return np.full(1, self.global_threshold_)
        return np.array(
            [self.group_thresholds_.get(str(g), self.global_threshold_) for g in groups],
            dtype=np.float64,
        )

    def predict_flag(
        self,
        probs: np.ndarray,
        groups: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        if groups is None or not self.group_thresholds_:
            return (probs >= self.global_threshold_).astype(int)
        tau = self.get_thresholds(groups)
        return (probs >= tau).astype(int)


class AdaptiveConformalTracker:
    """
    Online Adaptive Conformal Inference (ACI) for seasonal distribution shifts
    (e.g., Black Friday / holiday return surges).

    Updates effective miscoverage target online:
        alpha_{t+1} = clip(alpha_t + gamma * (alpha_target - err_t), 0.0005, 0.15)
    """

    def __init__(self, alpha_target: float = 0.005, gamma: float = 0.002, window: int = 1000):
        self.alpha_target = alpha_target
        self.alpha_t = alpha_target
        self.gamma = gamma
        self.window = window

    def run_online(
        self,
        cal_legit_scores: np.ndarray,
        stream_probs: np.ndarray,
        stream_y: np.ndarray,
    ) -> Dict[str, float]:
        buf = list(cal_legit_scores[-self.window:])
        flags = np.zeros(len(stream_probs), dtype=int)

        for i in range(len(stream_probs)):
            n = len(buf)
            level = min(1.0, np.ceil((n + 1) * (1.0 - self.alpha_t)) / max(n, 1))
            tau = float(np.quantile(buf, level, method="higher")) if n > 0 else 1.0
            flag = int(stream_probs[i] >= tau)
            flags[i] = flag

            # Update online only when ground truth is legitimate (honest shopper)
            if stream_y[i] == 0:
                err_t = float(flag)
                self.alpha_t = float(np.clip(
                    self.alpha_t + self.gamma * (self.alpha_target - err_t),
                    0.0005,
                    0.15,
                ))
                buf.append(float(stream_probs[i]))
                if len(buf) > self.window:
                    buf.pop(0)

        honest_fpr = float(flags[stream_y == 0].mean()) if (stream_y == 0).any() else 0.0
        abuse_recall = float(flags[stream_y == 1].mean()) if (stream_y == 1).any() else 0.0
        return {
            "target_alpha": self.alpha_target,
            "empirical_honest_fpr": round(honest_fpr, 5),
            "abuse_recall": round(abuse_recall, 4),
            "final_alpha_t": round(self.alpha_t, 5),
        }
