"""Amazon Bedrock explanation engine."""

from rolelens.bedrock.explainer import (
    BedrockExplanation,
    build_deterministic_fallback,
    explain_finding,
)

__all__ = [
    "BedrockExplanation",
    "build_deterministic_fallback",
    "explain_finding",
]
