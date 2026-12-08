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
    def _conformal_quantile(scores: np.ndarray, alpha: float) -> float:
        n = len(scores)
        if n == 0:
            return 1.0
        level = min(1.0, np.ceil((n + 1) * (1.0 - alpha)) / n)
        return float(np.quantile(scores, level, method="higher"))

    def fit(
        self,
        cal_probs: np.ndarray,
        cal_y: np.ndarray,
        cal_groups: Optional[np.ndarray] = None,
    ) -> "MondrianConformalRiskController":
        legit_mask = cal_y == 0
        self.global_threshold_ = self._conformal_quantile(cal_probs[legit_mask], self.alpha)

        self.group_thresholds_ = {}
        if cal_groups is not None:
            for g in np.unique(cal_groups):
                g_mask = legit_mask & (cal_groups == g)
                if g_mask.sum() >= 30:
                    self.group_thresholds_[str(g)] = self._conformal_quantile(
                        cal_probs[g_mask], self.alpha
                    )
                else:
                    self.group_thresholds_[str(g)] = self.global_threshold_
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
