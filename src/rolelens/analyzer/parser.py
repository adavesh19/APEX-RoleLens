"""Safe static Python AST parser for RoleLens."""

import ast
from pathlib import Path

from rolelens.analyzer.client_detector import ClientDetector
from rolelens.analyzer.models import AnalysisResult, ParseErrorInfo
from rolelens.analyzer.operation_detector import OperationDetector

DEFAULT_IGNORED_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "dist",
        "build",
    }
)


def analyze_source(source: str, file_path: str = "<string>") -> AnalysisResult:
    """Parse Python source code statically without executing it."""
    result = AnalysisResult(files_scanned=[file_path])
    try:
        tree = ast.parse(source, filename=file_path)
    except SyntaxError as exc:
        result.parse_errors.append(
            ParseErrorInfo(
                file_path=file_path,
                error=f"SyntaxError: {exc.msg}",
                line=exc.lineno,
            )
        )
        return result

    client_detector = ClientDetector()
    client_detector.visit(tree)

    op_detector = OperationDetector(
        file_path=file_path, client_detector=client_detector
    )
    op_detector.visit(tree)
    result.operations.extend(op_detector.operations)
    return result


def analyze_path(target: Path) -> AnalysisResult:
    """Scan a Python file or directory recursively."""
    aggregated = AnalysisResult()
    if target.is_file():
        files = [target] if target.suffix == ".py" else []
    else:
        files = sorted(
            p
            for p in target.rglob("*.py")
            if not any(part in DEFAULT_IGNORED_DIRS for part in p.parts)
        )

    for file_path in files:
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError as exc:
            aggregated.parse_errors.append(
                ParseErrorInfo(file_path=str(file_path), error=str(exc))
            )
            continue

        file_result = analyze_source(content, file_path=str(file_path))
        aggregated.files_scanned.extend(file_result.files_scanned)
        aggregated.operations.extend(file_result.operations)
        aggregated.parse_errors.extend(file_result.parse_errors)

    return aggregated
