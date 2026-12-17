# RoleLens Demo Guide (< 3 Minutes)

## Exact Terminal Commands
```powershell
.\.venv\Scripts\Activate.ps1
rolelens version
rolelens scan examples/demo-app/winter_relief.py
rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml
pytest -v
```

## 3-Minute Walkthrough Script
- **0:00–0:20 (Problem & Intro)**: "Hi, I'm Adavesh from Team APEX. Cloud developers often ship overly broad IAM permissions or hit runtime `AccessDenied` errors. RoleLens solves this with evidence-first AWS permission intelligence."
- **0:20–0:45 (Winter Relief Demo App)**: Show `examples/demo-app/winter_relief.py`—a fictional winter-relief distribution service using S3 (`put_object`), DynamoDB (`put_item`), and SQS (`send_message`).
- **0:45–1:10 (Static AST Scan)**: Run `rolelens scan examples/demo-app/winter_relief.py`. Highlight that RoleLens parses Python AST without executing code and maps each call to `s3:PutObject`, `dynamodb:PutItem`, and `sqs:SendMessage`.
- **1:10–1:40 (Config & IAM Simulation)**: Run `rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml` (and `--live-aws` when authenticated). Show exact resource ARN resolution and IAM Policy Simulator decisions.
- **1:40–2:10 (Least-Privilege & Deterministic Fallback)**: Show the generated least-privilege policy suggestion and explain honestly that when Bedrock is unavailable, RoleLens falls back to deterministic explanations without inventing evidence.
- **2:10–2:35 (GitHub PR Workflow)**: Show `.github/workflows/rolelens-pr.yml`—read-only permissions, fork PR credential isolation, and Markdown job summaries.
- **2:35–2:55 (Quality & Limitations)**: Run `pytest -v`, `ruff check .`, and `mypy src`, and note IAM Policy Simulator scope limitations.
- **2:55–3:00 (Close)**: "That's RoleLens by Team APEX—evidence-first AWS permission intelligence."
