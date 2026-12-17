"""Static AST source code analyzer for AWS SDK operations."""

from rolelens.analyzer.models import AnalysisResult, ClientBinding, DetectedOperation
from rolelens.analyzer.parser import analyze_path, analyze_source

__all__ = [
    "AnalysisResult",
    "ClientBinding",
    "DetectedOperation",
    "analyze_path",
    "analyze_source",
]
