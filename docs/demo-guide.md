# RoleLens Demo Guide (< 3 Minutes)

- **0:00–0:20**: Introduce RoleLens (*Evidence-First AWS Permission Intelligence for Developers*) and Team APEX.
- **0:20–0:45**: Show `examples/demo-app/winter_relief.py` (S3 `put_object`, DynamoDB `put_item`, SQS `send_message`).
- **0:45–1:10**: Run `rolelens scan examples/demo-app/winter_relief.py` to show AST detection and IAM action mapping.
- **1:10–1:40**: Run `rolelens check examples/demo-app/winter_relief.py -c examples/configs/rolelens.yaml` to show resource ARN resolution and IAM evaluation.
- **1:40–2:10**: Show the structured explanation and least-privilege policy suggestion.
- **2:10–2:35**: Show `.github/workflows/rolelens-pr.yml` and fork-safe PR summary output.
- **2:35–2:55**: Run `pytest`, `ruff check .`, and `mypy src` and state IAM Policy Simulator limitations honestly.
- **2:55–3:00**: Close with Team APEX and RoleLens.
