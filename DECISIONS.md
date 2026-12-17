# Architecture & Technical Decisions

| Date | Decision | Rationale |
| --- | --- | --- |
| 2026-12-17 | Use `src/` layout (`src/rolelens`) | Prevents accidental imports from the repo root and enforces clean packaging. |
| 2026-12-17 | Python 3.12 via `uv` | Fast, reproducible environment management while remaining compatible with `>=3.11`. |
| 2026-12-17 | `pydantic-settings` for config | Provides typed, validated environment variable loading with `.env` support. |
| 2026-12-17 | `ruff` + `mypy --strict` + `pytest` | Enforces consistent formatting, linting, strict type safety, and automated testing. |
