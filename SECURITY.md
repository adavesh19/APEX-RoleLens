# Security Policy

## Scope & Limitations
RoleLens is a static analysis and IAM simulation developer tool. It is **not** a replacement for a full security audit, penetration test, or AWS IAM Access Analyzer review.

## Core Security Controls
1. **No Code Execution:** Scanned Python files are parsed using `ast.parse` and are never imported or executed.
2. **Safe YAML Parsing:** `rolelens.yaml` is loaded with `yaml.safe_load` and validated via strict Pydantic schemas.
3. **Secret Redaction:** AWS access key patterns (`AKIA...`, `ASIA...`) are redacted from JSON and Markdown reports.
4. **Fork PR Isolation:** `.github/workflows/rolelens-pr.yml` uses `contents: read` and never exposes AWS credentials to forked pull requests.
5. **AI Guardrails:** Amazon Bedrock explanations are validated against a strict JSON schema, cannot override IAM simulator decisions, and treat scanned source identifiers as untrusted data.

## Reporting a Vulnerability
Please open a private security advisory on GitHub (`adavesh19/APEX-RoleLens`) rather than filing a public issue with exploit details.
