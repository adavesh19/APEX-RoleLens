# RoleLens

**Evidence-First AWS Permission Intelligence for Developers**

RoleLens is a **Python AWS security tool** and **Boto3 IAM permission checker** that analyzes your application code before deployment, maps AWS SDK calls to exact IAM actions, resolves configured target resource ARNs, and evaluates permissions using the **AWS IAM Policy Simulator**—delivering traceable, least-privilege findings in your terminal and **GitHub Actions** pull requests.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)

---

## Why RoleLens?

Cloud engineering and DevSecOps teams face two recurring problems with AWS IAM:
1. **Runtime `AccessDenied` surprises**: Missing permissions are often discovered only after deploying Lambda functions or containers.
2. **Over-privileged IAM roles**: Developers attach broad wildcard policies (`*`) to unblock deployments, violating **AWS least privilege security**.

**RoleLens** bridges the gap between application code and IAM policy evaluation by building a verifiable evidence chain:

`Python Source Line` → `Boto3 SDK Operation` → `IAM Action` → `Resolved Resource ARN` → `IAM Policy Simulator` → `Least-Privilege Explanation`

---

## Key Features

- **Safe Static AST Analysis**: Parses Python source files using Python's built-in `ast` module without importing or executing untrusted code. Supports client aliases, nested functions, and flags dynamic or missing arguments instead of guessing.
- **Deterministic Resource ARN Resolution**: Validates `rolelens.yaml` with Pydantic and maps literal resource arguments to configured S3, DynamoDB, and SQS ARNs. Unresolved or dynamic resources are marked `INDETERMINATE`.
- **AWS IAM Policy Simulator Integration**: Evaluates `iam:SimulatePrincipalPolicy` and distinguishes `ALLOWED`, `EXPLICIT_DENY`, `IMPLICIT_DENY`, and `INDETERMINATE`. Missing credentials or API errors are never misreported as authorization denials.
- **Deterministic Fallback & Optional Amazon Bedrock AI**: Generates structured least-privilege policy suggestions deterministically when **Amazon Bedrock** (`BEDROCK_MODEL_ID`) is unavailable. When Bedrock is enabled, responses are strictly schema-validated and cannot alter IAM simulator decisions.
- **GitHub Actions AWS Security**: Fork-safe PR workflow (`.github/workflows/rolelens-pr.yml`) using `contents: read` that skips credentialed AWS calls on forked PRs and publishes Markdown summaries.
- **Secret Redaction**: Automatically redacts `AKIA` / `ASIA` AWS access key patterns from JSON and Markdown reports.

---

## Supported AWS Operations

| AWS Service | Boto3 Operation | Required IAM Action | Resource Resolution |
| --- | --- | --- | --- |
| **Amazon S3** | `put_object` | `s3:PutObject` | Bucket ARN + explicit object key |
| **Amazon DynamoDB** | `put_item` | `dynamodb:PutItem` | Table ARN |
| **Amazon SQS** | `send_message` | `sqs:SendMessage` | Queue ARN |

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

---

## RoleLens vs. Traditional IAM Policy Analyzers

| Capability | Traditional IAM Policy Analyzers | RoleLens |
| --- | --- | --- |
| **Inspection Target** | Static IAM JSON/Terraform policies only | Python Boto3 source code + `rolelens.yaml` + IAM |
| **Code-to-Permission Traceability** | No source file or line-number mapping | Exact `file:line` → SDK call → IAM action |
| **Dynamic / Unresolved Arguments** | Often ignored or assumed | Explicitly flagged as `INDETERMINATE` |
| **CI/CD Fork Safety** | Varies | Read-only workflow; skips live AWS on forks |

---

## Quick Start

### 1. Installation

```powershell
git clone https://github.com/adavesh19/APEX-RoleLens.git
cd APEX-RoleLens

uv venv --python 3.12 .venv
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[dev]"
```

### 2. Run a Static Scan (No AWS Credentials Required)

```powershell
rolelens scan examples/demo-app/winter_relief.py
```

### 3. Run Resource Resolution & Permission Check

```powershell
rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml
```

### 4. Run Live AWS IAM Simulation

```powershell
rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml --live-aws
```

### 5. Export Markdown and JSON Reports

```powershell
rolelens report examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml --out-md report.md --out-json report.json
```

---

## Technology Stack

- **Language**: Python 3.11 / 3.12
- **CLI & Validation**: Typer, Pydantic v2, `pydantic-settings`, PyYAML
- **AWS Integration**: Boto3 (`iam:SimulatePrincipalPolicy`, optional `bedrock-runtime:Converse`)
- **Quality & CI**: `pytest`, `ruff`, `mypy --strict`, GitHub Actions

---

## Security & Limitations

- **No Code Execution**: Scanned Python files are parsed statically via `ast.parse`.
- **IAM Simulator Scope**: `SimulatePrincipalPolicy` evaluates identity-based policies and does not execute live AWS service APIs, Service Control Policies (SCPs), or all runtime condition keys.
- **Bedrock Availability**: Live Amazon Bedrock Converse invocation depends on AWS account and region model entitlement; RoleLens uses deterministic fallback when Bedrock is unavailable.
- **Audit Scope**: RoleLens is a developer security tool and not a replacement for a full security audit.

See [SECURITY.md](SECURITY.md) and [docs/threat-model.md](docs/threat-model.md) for details.

---

## Frequently Asked Questions (FAQ)

**Who should use RoleLens?**  
Python developers using Boto3, DevSecOps engineers, and cloud security teams who want to catch missing or overly broad IAM permissions before deployment.

**Does RoleLens execute my Python code?**  
No. RoleLens uses Python's `ast` module to inspect source files statically.

**Does RoleLens require AWS credentials to run?**  
No. `rolelens scan` and offline `rolelens check` work without AWS credentials. Live IAM simulation (`--live-aws`) requires an authenticated AWS profile or GitHub OIDC role with `iam:SimulatePrincipalPolicy`.

---

## Contributing & License

Contributions are welcome. Please run `pytest -v`, `ruff check .`, and `mypy src` before opening a pull request.  
Licensed under the **MIT License** — see [LICENSE](LICENSE).
