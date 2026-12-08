"""
LTV-Aware Multi-Action Expected Net-Margin Decision Policy.

Moves beyond binary classification (Abuse vs. Legit) by optimizing expected
net profit across four realistic e-commerce return actions:
  A0: INSTANT_REFUND           ($0 ops cost, 0.0% honest churn, 0% abuse recovery)
  A1: WAREHOUSE_SCAN_HOLD      ($1.25 ops,   1.5% honest churn, 62% abuse recovery)
  A2: PHOTO_ID_STEP_UP         ($2.50 ops,   4.0% honest churn, 78% abuse recovery)
  A3: MANUAL_INVESTIGATOR_HOLD ($9.50 ops,  12.0% honest churn, 92% abuse recovery)
"""

from dataclasses import dataclass
from typing import Dict, List
import numpy as np


@dataclass(frozen=True)
class ActionSpec:
    name: str
    ops_cost: float
    honest_churn_prob: float
    abuse_recovery_rate: float


DEFAULT_ACTIONS: List[ActionSpec] = [
    ActionSpec("INSTANT_REFUND", ops_cost=0.00, honest_churn_prob=0.000, abuse_recovery_rate=0.00),
    ActionSpec("WAREHOUSE_SCAN_HOLD", ops_cost=1.25, honest_churn_prob=0.015, abuse_recovery_rate=0.62),
    ActionSpec("PHOTO_ID_STEP_UP", ops_cost=2.50, honest_churn_prob=0.040, abuse_recovery_rate=0.78),
    ActionSpec("MANUAL_INVESTIGATOR_HOLD", ops_cost=9.50, honest_churn_prob=0.120, abuse_recovery_rate=0.92),
]


class LTVAwareDecisionPolicy:
    def __init__(self, actions: List[ActionSpec] = None):
        self.actions = actions or DEFAULT_ACTIONS

    def select_actions(
        self,
        abuse_probs: np.ndarray,
        order_values: np.ndarray,
        predicted_ltv: np.ndarray,
        conformal_high_risk_mask: np.ndarray = None,
    ) -> np.ndarray:
        """
        Choose a* = argmax_a [ p_abuse * V * rec(a) - ops(a) - (1 - p_abuse) * churn(a) * LTV ]
        If `conformal_high_risk_mask` is provided, hard manual holds (A3) are restricted
        to cases certified by the Conformal Risk Controller to protect honest-shopper SLAs.
        """
        n = len(abuse_probs)
        n_actions = len(self.actions)
        utilities = np.zeros((n, n_actions), dtype=np.float64)

        for j, act in enumerate(self.actions):
            exp_saved = abuse_probs * order_values * act.abuse_recovery_rate
            exp_churn_cost = (1.0 - abuse_probs) * act.honest_churn_prob * predicted_ltv
            utilities[:, j] = exp_saved - act.ops_cost - exp_churn_cost

        if conformal_high_risk_mask is not None:
            # Disallow A3 (hard manual hold) unless certified by conformal controller
            utilities[~conformal_high_risk_mask.astype(bool), 3] = -1e9

        return np.argmax(utilities, axis=1)

    def evaluate_financial_impact(
        self,
        chosen_actions: np.ndarray,
        y_true: np.ndarray,
        order_values: np.ndarray,
        predicted_ltv: np.ndarray,
    ) -> Dict[str, float]:
        """
        Compute realized net dollars saved per 10,000 returns relative to
        auto-approving all returns (A0 baseline).
        """
        n = len(y_true)
        total_saved = 0.0
        total_ops = 0.0
        total_churn_loss = 0.0
        action_counts = {a.name: 0 for a in self.actions}

        for j, act in enumerate(self.actions):
            mask = chosen_actions == j
            action_counts[act.name] = int(mask.sum())
            if not mask.any():
                continue
            abuse_m = mask & (y_true == 1)
            honest_m = mask & (y_true == 0)

            total_saved += float((order_values[abuse_m] * act.abuse_recovery_rate).sum())
            total_ops += float(mask.sum() * act.ops_cost)
            total_churn_loss += float((predicted_ltv[honest_m] * act.honest_churn_prob).sum())

        net_total = total_saved - total_ops - total_churn_loss
        scale_10k = 10000.0 / max(n, 1)

        return {
            "gross_fraud_recovered_per_10k": round(total_saved * scale_10k, 2),
            "ops_cost_per_10k": round(total_ops * scale_10k, 2),
            "honest_churn_cost_per_10k": round(total_churn_loss * scale_10k, 2),
            "net_dollars_saved_per_10k": round(net_total * scale_10k, 2),
            "action_distribution": action_counts,
        }
