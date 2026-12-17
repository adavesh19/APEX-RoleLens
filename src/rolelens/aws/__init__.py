"""AWS integration modules."""

from rolelens.aws.iam_simulator import (
    DEFAULT_SIMULATOR_LIMITATIONS,
    SimulationDecision,
    SimulationResult,
    simulate_iam_permission,
)

__all__ = [
    "DEFAULT_SIMULATOR_LIMITATIONS",
    "SimulationDecision",
    "SimulationResult",
    "simulate_iam_permission",
]
