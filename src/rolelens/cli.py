"""RoleLens CLI built with Typer."""

from pathlib import Path
from typing import Annotated

import typer

from rolelens import __version__
from rolelens.analyzer.parser import analyze_path
from rolelens.aws.iam_simulator import SimulationResult, simulate_iam_permission
from rolelens.bedrock.explainer import explain_finding
from rolelens.findings.models import Finding, ScanReport
from rolelens.reporting.formatter import format_json, format_markdown
from rolelens.resolver.resource_resolver import resolve_operation_resource
from rolelens.resolver.schema import ConfigError, RoleLensConfig, load_rolelens_config

app = typer.Typer(
    name="rolelens",
    help="RoleLens: Evidence-First AWS Permission Intelligence for Developers.",
    no_args_is_help=True,
)


def _run_pipeline(
    target: Path,
    config_path: Path | None,
    live_aws: bool,
) -> ScanReport:
    analysis = analyze_path(target)
    config: RoleLensConfig | None = None
    if config_path is not None and config_path.exists():
        config = load_rolelens_config(config_path)

    findings: list[Finding] = []
    ai_enabled = False
    for op in analysis.operations:
        resolved = (
            resolve_operation_resource(op, config) if config is not None else None
        )
        sim: SimulationResult | None = None
        if resolved is not None:
            if live_aws:
                sim = simulate_iam_permission(
                    principal_arn=resolved.role_arn,
                    action=op.iam_action,
                    resource_arn=resolved.resource_arn,
                )
            else:
                sim = SimulationResult(
                    decision="INDETERMINATE",
                    principal_arn=resolved.role_arn,
                    action=op.iam_action,
                    resource_arn=resolved.resource_arn,
                    error_message="Live AWS simulation skipped (offline/static mode).",
                )
        explanation = explain_finding(op, sim) if sim is not None else None
        if explanation and explanation.ai_available:
            ai_enabled = True
        findings.append(
            Finding(
                operation=op,
                resolved_resource=resolved,
                simulation=sim,
                explanation=explanation,
            )
        )

    return ScanReport(
        files_scanned=analysis.files_scanned,
        findings=findings,
        parse_errors=analysis.parse_errors,
        config_loaded=config is not None,
        live_iam_evaluated=live_aws and config is not None,
        ai_explanations_enabled=ai_enabled,
    )


@app.command()
def version() -> None:
    """Print the RoleLens version."""
    typer.echo(f"rolelens {__version__}")


@app.command()
def scan(
    target: Annotated[Path, typer.Argument(help="File or directory to scan.")] = Path(
        "."
    ),
    json_output: Annotated[
        bool, typer.Option("--json", help="Output JSON instead of Markdown.")
    ] = False,
) -> None:
    """Run static AST analysis on Python source files."""
    report = _run_pipeline(target=target, config_path=None, live_aws=False)
    typer.echo(format_json(report) if json_output else format_markdown(report))


@app.command()
def check(
    target: Annotated[Path, typer.Argument(help="File or directory to check.")] = Path(
        "."
    ),
    config: Annotated[
        Path, typer.Option("--config", "-c", help="Path to rolelens.yaml.")
    ] = Path("rolelens.yaml"),
    live_aws: Annotated[
        bool,
        typer.Option("--live-aws", help="Run live AWS IAM simulation & Bedrock."),
    ] = False,
    json_output: Annotated[
        bool, typer.Option("--json", help="Output JSON instead of Markdown.")
    ] = False,
    fail_on_deny: Annotated[
        bool,
        typer.Option("--fail-on-deny", help="Exit with code 1 if any DENY is found."),
    ] = False,
) -> None:
    """Validate config, resolve resources, and evaluate IAM permissions."""
    try:
        report = _run_pipeline(target=target, config_path=config, live_aws=live_aws)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(format_json(report) if json_output else format_markdown(report))

    if fail_on_deny and any(
        f.simulation and f.simulation.decision in ("EXPLICIT_DENY", "IMPLICIT_DENY")
        for f in report.findings
    ):
        raise typer.Exit(code=1)


@app.command()
def report(
    target: Annotated[Path, typer.Argument(help="File or directory to report.")] = Path(
        "."
    ),
    config: Annotated[
        Path, typer.Option("--config", "-c", help="Path to rolelens.yaml.")
    ] = Path("rolelens.yaml"),
    out_md: Annotated[
        Path | None, typer.Option("--out-md", help="Write Markdown report to file.")
    ] = None,
    out_json: Annotated[
        Path | None, typer.Option("--out-json", help="Write JSON report to file.")
    ] = None,
) -> None:
    """Generate Markdown and/or JSON RoleLens reports."""
    try:
        scan_report = _run_pipeline(target=target, config_path=config, live_aws=False)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    md_text = format_markdown(scan_report)
    json_text = format_json(scan_report)

    if out_md:
        out_md.write_text(md_text, encoding="utf-8")
        typer.echo(f"Wrote Markdown report to {out_md}")
    if out_json:
        out_json.write_text(json_text, encoding="utf-8")
        typer.echo(f"Wrote JSON report to {out_json}")
    if not out_md and not out_json:
        typer.echo(md_text)
