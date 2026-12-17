# RoleLens Architecture

## Overview
RoleLens is structured as a modular Python package using the `src/` layout.

## Directory Layout
```text
APEX-RoleLens/
├── .github/workflows/ci.yml   # Automated CI (pytest, ruff, mypy)
├── docs/
│   └── architecture.md        # System architecture documentation
├── src/
│   └── rolelens/
│       ├── __init__.py
│       └── config.py          # Typed environment configuration
├── tests/
│   └── test_smoke.py          # Foundation smoke tests
├── .env.example               # Safe environment variable template
├── .gitignore
├── pyproject.toml             # Project metadata & tool configuration
└── README.md
```

## Core Principles
1. **Separation of Concerns**: Configuration, core analysis logic, and interfaces are isolated into dedicated modules.
2. **Type Safety**: All production code is type-annotated and verified with `mypy --strict`.
3. **Safe Configuration**: Secrets and environment-specific values are loaded via `pydantic-settings` from environment variables or `.env` (never committed).
