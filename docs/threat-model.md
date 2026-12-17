# RoleLens Threat Model

## Assets
- Scanned Python source code (untrusted input)
- `rolelens.yaml` configuration (untrusted input)
- AWS IAM credentials (OIDC temporary credentials in trusted CI)
- Amazon Bedrock Converse API responses (untrusted LLM output)

## Threats & Mitigations
| Threat | Mitigation |
| --- | --- |
| Arbitrary code execution via scanned repo | Use `ast.parse` only; never `import` or `exec` scanned files. |
| YAML deserialization attack | Use `yaml.safe_load` + Pydantic schema validation. |
| Credential leakage in forked PRs | `rolelens-pr.yml` uses `contents: read` and skips live AWS calls on forks. |
| Prompt injection via source/comments | Bedrock prompt isolates evidence JSON and validates output schema; AI cannot alter `decision`. |
| Secret leakage in reports/logs | `redact_secrets()` strips `AKIA`/`ASIA` key patterns before output. |
