"""End-to-end finding models linking AST, Config, IAM, and Bedrock."""

from pydantic import BaseModel, Field

from rolelens.analyzer.models import DetectedOperation, ParseErrorInfo
from rolelens.aws.iam_simulator import SimulationResult
from rolelens.bedrock.explainer import BedrockExplanation
from rolelens.resolver.resource_resolver import ResolvedResource


class Finding(BaseModel):
    """Complete traceable evidence chain for a single AWS SDK operation."""

    operation: DetectedOperation
    resolved_resource: ResolvedResource | None = None
    simulation: SimulationResult | None = None
    explanation: BedrockExplanation | None = None


class ScanReport(BaseModel):
    """Complete RoleLens scan/check report."""

    files_scanned: list[str] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)
    parse_errors: list[ParseErrorInfo] = Field(default_factory=list)
    config_loaded: bool = False
    live_iam_evaluated: bool = False
    ai_explanations_enabled: bool = False
