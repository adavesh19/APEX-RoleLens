# RoleLens

**Team APEX** — Hackathon Project

RoleLens is a Python application designed with a clean, modular architecture, strict typing, and automated quality gates.

## Setup

### Prerequisites
- Python 3.11 or 3.12
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`

### Installation

```bash
uv venv --python 3.12 .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[dev]"
```

### Environment Variables

Copy `.env.example` to `.env` and configure local values:

```bash
cp .env.example .env
```

Never commit `.env` or real credentials.

### Running Checks

```bash
pytest
ruff check .
mypy src
```

## Documentation
- [Architecture](docs/architecture.md)
- [Project Status](STATUS.md)
- [Tasks](TASKS.md)
- [Decisions](DECISIONS.md)
- [Blockers](BLOCKERS.md)
