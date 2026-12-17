# RoleLens

**Evidence-First AWS Permission Intelligence for Developers**  
**Team APEX** | **Winter Hacks 2026**

RoleLens is a static analysis, AWS IAM policy simulation, and evidence-backed explanation tool for Python applications. It traces AWS SDK calls in your code to their required IAM actions, resolves configured target resource ARNs, evaluates permissions with the AWS IAM Policy Simulator, and produces clear, least-privilege findings in the CLI and GitHub Actions.

---

## Architecture

```mermaid
flowchart LR
    A[Python Source Code] --> B[AST Analyzer]
    B --> C[IAM Action Mapping]
    D[rolelens.yaml] --> E[Resource ARN Resolver]
    C --> E
    E --> F[AWS IAM Policy Simulator]
    F --> G{Bedrock Available?}
    G -- Yes --> H[Bedrock Converse JSON]
    G -- No --> I[Deterministic Fallback]
    H --> J[Markdown & JSON Reports]
    I --> J
    J --> K[CLI & GitHub PR Summary]
```

### How Each Layer Works
1. **Static Permission Detection (`rolelens scan`)**: Uses Python's `ast` module (never executing scanned code) to detect `boto3.client(...)` bindings and supported operations (`s3.put_object`, `dynamodb.put_item`, `sqs.send_message`).
2. **Resource ARN Resolution (`rolelens check`)**: Validates `rolelens.yaml` via Pydantic and resolves literal arguments to configured S3, DynamoDB, and SQS ARNs. Dynamic or missing arguments are marked `INDETERMINATE`—never guessed.
3. **Live IAM Policy Simulation (`--live-aws`)**: Calls `iam:SimulatePrincipalPolicy` to return `ALLOWED`, `EXPLICIT_DENY`, `IMPLICIT_DENY`, or `INDETERMINATE`. Missing credentials or API errors are never misreported as denials.
4. **Deterministic Fallback & Optional Bedrock AI**: When Amazon Bedrock (`BEDROCK_MODEL_ID`) is unavailable or blocked by account entitlement, RoleLens automatically produces a deterministic, least-privilege explanation. When Bedrock is enabled, its output is strictly schema-validated and cannot override IAM simulator decisions.

---

## Winter Hacks 2026 Demo: Winter Relief Distribution

To demonstrate RoleLens in a seasonal context, `examples/demo-app/winter_relief.py` models a fictional **Winter Relief Distribution Service** that:
- Uploads distribution summaries to **Amazon S3** (`s3:PutObject`)
- Records supply inventory in **Amazon DynamoDB** (`dynamodb:PutItem`)
- Dispatches delivery alerts via **Amazon SQS** (`sqs:SendMessage`)

*(Note: This is a fictional sample application for demonstrating developer permission security, not a live aid-distribution system.)*

---

## Installation

```powershell
uv venv --python 3.12 .venv
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[dev]"
```

## CLI Usage

```powershell
# Static AST scan (no AWS credentials required)
rolelens scan examples/demo-app/winter_relief.py

# Full check with rolelens.yaml resource resolution (offline/deterministic)
rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml

# Live AWS IAM simulation (requires configured AWS profile/OIDC)
rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml --live-aws

# Generate Markdown and JSON reports
rolelens report examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml --out-md report.md --out-json report.json
```

---

## Documentation
- [Architecture](docs/architecture.md)
- [AWS Setup Guide](docs/aws-setup.md)
- [Security Policy](SECURITY.md)
- [Threat Model](docs/threat-model.md)
- [Demo Guide (< 3 min)](docs/demo-guide.md)
- [Project Status](STATUS.md)

## Known Limitations
- Currently supports `s3:PutObject`, `dynamodb:PutItem`, and `sqs:SendMessage`.
- IAM Policy Simulator evaluates identity-based policies and does not execute live AWS service APIs, SCPs, or all runtime condition keys.
- Live Amazon Bedrock Converse invocation depends on AWS account/region model entitlement; RoleLens defaults to deterministic explanations when Bedrock is unavailable.
- RoleLens is not a replacement for a full security audit.

## License
MIT — see [LICENSE](LICENSE).
