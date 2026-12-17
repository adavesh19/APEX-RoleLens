"""JSON and Markdown report formatters for RoleLens."""

from rolelens.findings.models import ScanReport
from rolelens.security.redaction import redact_secrets


def format_json(report: ScanReport) -> str:
    """Serialize a ScanReport to formatted JSON with secret redaction."""
    return redact_secrets(report.model_dump_json(indent=2))


def format_markdown(report: ScanReport) -> str:
    """Render a ScanReport as a Markdown summary for CLI or GitHub Actions."""
    ai_label = "Bedrock" if report.ai_explanations_enabled else "Deterministic fallback"
    lines: list[str] = [
        "# RoleLens Permission Intelligence Report",
        "",
        f"- **Files scanned:** {len(report.files_scanned)}",
        f"- **Operations detected:** {len(report.findings)}",
        f"- **Config loaded:** {'Yes' if report.config_loaded else 'No'}",
        f"- **Live IAM evaluated:** {'Yes' if report.live_iam_evaluated else 'No'}",
        f"- **AI explanations:** {ai_label}",
        "",
    ]

    if not report.findings:
        lines.append("No supported AWS SDK operations detected.")
        return "\n".join(lines)

    lines.extend(
        [
            "## Findings",
            "",
            "| Source | SDK Call | IAM Action | Resource ARN | Role | Decision |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )

    for finding in report.findings:
        op = finding.operation
        src = f"`{op.file_path}:{op.line}`"
        sdk = f"`{op.service}.{op.method}`"
        action = f"`{op.iam_action}`"
        res_arn = (
            f"`{finding.resolved_resource.resource_arn}`"
            if finding.resolved_resource and finding.resolved_resource.resource_arn
            else "`UNRESOLVED`"
        )
        role = (
            f"`{finding.resolved_resource.role_arn}`"
            if finding.resolved_resource
            else "`N/A`"
        )
        decision = (
            finding.simulation.decision if finding.simulation else "STATIC_ONLY"
        )
        lines.append(
            f"| {src} | {sdk} | {action} | {res_arn} | {role} | **{decision}** |"
        )

    lines.extend(["", "## Evidence & Explanations", ""])
    for idx, finding in enumerate(report.findings, start=1):
        op = finding.operation
        lines.append(f"### {idx}. `{op.iam_action}` at `{op.file_path}:{op.line}`")
        if finding.resolved_resource and finding.resolved_resource.reason:
            lines.append(
                f"- **Resolution note:** {finding.resolved_resource.reason}"
            )
        if finding.simulation and finding.simulation.error_message:
            lines.append(
                f"- **IAM simulator note:** {finding.simulation.error_message}"
            )
        if finding.explanation:
            exp = finding.explanation
            lines.append(f"- **Summary:** {exp.summary}")
            lines.append(f"- **Security implication:** {exp.security_implication}")
            lines.append(f"- **Human review required:** {exp.human_review_required}")
        lines.append("")

    lines.extend(
        [
            "## Evaluation Limitations",
            "- Static AST analysis does not execute scanned code.",
            (
                "- IAM Policy Simulator does not execute live AWS service APIs "
                "or evaluate all runtime conditions."
            ),
            "- RoleLens is not a replacement for a full security audit.",
        ]
    )
    return redact_secrets("\n".join(lines))
