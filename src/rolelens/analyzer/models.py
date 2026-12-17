"""Data models for static AST analysis."""

from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]


class ClientBinding(BaseModel):
    """Represents a detected boto3 client variable binding."""

    var_name: str
    service: str
    line: int
    scope: str = "module"


class DetectedOperation(BaseModel):
    """Represents a detected AWS SDK operation in Python source code."""

    file_path: str
    line: int
    col: int
    client_var: str
    service: str
    method: str
    iam_action: str
    resource_type: str
    resource_arg_name: str
    resource_value: str | None = None
    key_value: str | None = None
    is_dynamic: bool = False
    confidence: Confidence = "high"
    unresolved_reason: str | None = None


class ParseErrorInfo(BaseModel):
    """Represents a syntax or read error encountered during static scanning."""

    file_path: str
    error: str
    line: int | None = None


class AnalysisResult(BaseModel):
    """Aggregated result of scanning one or more Python files."""

    files_scanned: list[str] = Field(default_factory=list)
    operations: list[DetectedOperation] = Field(default_factory=list)
    parse_errors: list[ParseErrorInfo] = Field(default_factory=list)
