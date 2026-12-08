"""
RETRACE: Multi-Signal Longitudinal Detection, Conformal Risk Control,
LTV-Aware Multi-Action Policy, and Neuro-Symbolic Auditing for E-Commerce Return Abuse.
"""

from .data import load_or_generate_dataset, augment_multi_signal_telemetry
from .splits import temporal_entity_disjoint_split, run_leakage_diagnostic
from .graph_seq import CausalTemporalGraphSequenceEncoder
from .conformal import MondrianConformalRiskController, AdaptiveConformalTracker
from .policy import LTVAwareDecisionPolicy, ActionSpec
from .verifier import NeuroSymbolicVerifier

__version__ = "0.1.0"
__all__ = [
    "load_or_generate_dataset",
    "augment_multi_signal_telemetry",
    "temporal_entity_disjoint_split",
    "run_leakage_diagnostic",
    "CausalTemporalGraphSequenceEncoder",
    "MondrianConformalRiskController",
    "AdaptiveConformalTracker",
    "LTVAwareDecisionPolicy",
    "ActionSpec",
    "NeuroSymbolicVerifier",
]
