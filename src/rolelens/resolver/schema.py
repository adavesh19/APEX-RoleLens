"""YAML configuration schema, validation, and explicit env-var substitution."""

import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, field_validator

_ENV_VAR_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
_ROLE_ARN_PATTERN = re.compile(r"^arn:aws[a-z-]*:iam::\d{12}:role/[\w+=,.@/-]+$")
_S3_ARN_PATTERN = re.compile(r"^arn:aws[a-z-]*:s3:::[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_DDB_ARN_PATTERN = re.compile(
    r"^arn:aws[a-z-]*:dynamodb:[a-z0-9-]+:\d{12}:table/[A-Za-z0-9_.-]+$"
)
_SQS_ARN_PATTERN = re.compile(
    r"^arn:aws[a-z-]*:sqs:[a-z0-9-]+:\d{12}:[A-Za-z0-9_-]+(\.fifo)?$"
)


class ConfigError(Exception):
    """Raised when rolelens.yaml is missing, malformed, or invalid."""


def substitute_env_vars(
    value: Any, env: Mapping[str, str] | None = None
) -> Any:
    """Recursively substitute ${VAR_NAME} placeholders using explicit env mapping."""
    source_env: Mapping[str, str] = env if env is not None else os.environ
    if isinstance(value, str):
        def _replace(match: re.Match[str]) -> str:
            var_name = match.group(1)
            resolved = source_env.get(var_name)
            if not resolved:
                raise ConfigError(
                    f"Environment variable '${{{var_name}}}' is not set or empty."
                )
            return resolved

        return _ENV_VAR_PATTERN.sub(_replace, value)
    if isinstance(value, dict):
        return {k: substitute_env_vars(v, source_env) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute_env_vars(item, source_env) for item in value]
    return value


class ResourcesConfig(BaseModel):
    """Configured AWS resource ARNs for a service."""

    s3_buckets: dict[str, str] = Field(default_factory=dict)
    dynamodb_tables: dict[str, str] = Field(default_factory=dict)
    sqs_queues: dict[str, str] = Field(default_factory=dict)

    @field_validator("s3_buckets")
    @classmethod
    def _validate_s3_arns(cls, v: dict[str, str]) -> dict[str, str]:
        for name, arn in v.items():
            if not _S3_ARN_PATTERN.match(arn):
                raise ValueError(
                    f"Invalid S3 bucket ARN for '{name}': '{arn}'. "
                    "Expected format: arn:aws:s3:::bucket-name"
                )
        return v

    @field_validator("dynamodb_tables")
    @classmethod
    def _validate_ddb_arns(cls, v: dict[str, str]) -> dict[str, str]:
        for name, arn in v.items():
            if not _DDB_ARN_PATTERN.match(arn):
                raise ValueError(
                    f"Invalid DynamoDB table ARN for '{name}': '{arn}'. "
                    "Expected format: arn:aws:dynamodb:region:account:table/name"
                )
        return v

    @field_validator("sqs_queues")
    @classmethod
    def _validate_sqs_arns(cls, v: dict[str, str]) -> dict[str, str]:
        for name, arn in v.items():
            if not _SQS_ARN_PATTERN.match(arn):
                raise ValueError(
                    f"Invalid SQS queue ARN for '{name}': '{arn}'. "
                    "Expected format: arn:aws:sqs:region:account:queue-name"
                )
        return v


class ServiceConfig(BaseModel):
    """Configuration for a single service in rolelens.yaml."""

    role_arn: str
    resources: ResourcesConfig = Field(default_factory=ResourcesConfig)
    checks: list[Literal["iam_permissions"]] = Field(
        default=["iam_permissions"]
    )

    @field_validator("role_arn")
    @classmethod
    def _validate_role_arn(cls, v: str) -> str:
        if not _ROLE_ARN_PATTERN.match(v):
            raise ValueError(
                f"Invalid IAM role ARN: '{v}'. "
                "Expected format: arn:aws:iam::123456789012:role/role-name"
            )
        return v


class RoleLensConfig(BaseModel):
    """Top-level rolelens.yaml configuration."""

    version: Literal[1]
    services: dict[str, ServiceConfig] = Field(min_length=1)


def load_rolelens_config(
    path: Path, env: dict[str, str] | None = None
) -> RoleLensConfig:
    """Load, substitute environment variables, and validate rolelens.yaml."""
    if not path.exists():
        raise ConfigError(f"Configuration file not found: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
        raw_data = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        raise ConfigError(f"Malformed YAML in {path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"Unable to read {path}: {exc}") from exc

    if not isinstance(raw_data, dict):
        raise ConfigError(f"Configuration in {path} must be a YAML mapping.")

    substituted = substitute_env_vars(raw_data, env=env)
    try:
        return RoleLensConfig.model_validate(substituted)
    except Exception as exc:
        raise ConfigError(f"Invalid configuration in {path}: {exc}") from exc
