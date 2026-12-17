"""Unit tests for rolelens.yaml validation and resource resolution."""

from pathlib import Path

import pytest

from rolelens.analyzer.models import DetectedOperation
from rolelens.resolver.resource_resolver import resolve_operation_resource
from rolelens.resolver.schema import ConfigError, load_rolelens_config


def test_valid_config_and_resolution(tmp_path: Path) -> None:
    cfg_file = tmp_path / "rolelens.yaml"
    cfg_file.write_text(
        """
version: 1
services:
  winter-relief-api:
    role_arn: ${ROLE_ARN}
    resources:
      s3_buckets:
        winter-reports: arn:aws:s3:::winter-reports
      dynamodb_tables:
        relief-inventory: arn:aws:dynamodb:us-east-1:123456789012:table/relief-inventory
      sqs_queues:
        delivery-alerts: arn:aws:sqs:us-east-1:123456789012:delivery-alerts
""",
        encoding="utf-8",
    )
    cfg = load_rolelens_config(
        cfg_file,
        env={"ROLE_ARN": "arn:aws:iam::123456789012:role/winter-relief-role"},
    )
    op = DetectedOperation(
        file_path="app.py",
        line=5,
        col=0,
        client_var="s3",
        service="s3",
        method="put_object",
        iam_action="s3:PutObject",
        resource_type="s3_bucket",
        resource_arg_name="Bucket",
        resource_value="winter-reports",
        key_value="daily/report.pdf",
    )
    resolved = resolve_operation_resource(op, cfg)
    assert resolved.status == "RESOLVED"
    assert resolved.resource_arn == "arn:aws:s3:::winter-reports/daily/report.pdf"


def test_s3_missing_key_returns_indeterminate(tmp_path: Path) -> None:
    cfg_file = tmp_path / "rolelens.yaml"
    cfg_file.write_text(
        """
version: 1
services:
  api:
    role_arn: arn:aws:iam::123456789012:role/api-role
    resources:
      s3_buckets:
        winter-reports: arn:aws:s3:::winter-reports
""",
        encoding="utf-8",
    )
    cfg = load_rolelens_config(cfg_file, env={})
    op = DetectedOperation(
        file_path="app.py",
        line=5,
        col=0,
        client_var="s3",
        service="s3",
        method="put_object",
        iam_action="s3:PutObject",
        resource_type="s3_bucket",
        resource_arg_name="Bucket",
        resource_value="winter-reports",
        key_value=None,
    )
    resolved = resolve_operation_resource(op, cfg)
    assert resolved.status == "INDETERMINATE"


def test_invalid_role_arn_raises_config_error(tmp_path: Path) -> None:
    cfg_file = tmp_path / "rolelens.yaml"
    cfg_file.write_text(
        """
version: 1
services:
  api:
    role_arn: not-an-arn
""",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError):
        load_rolelens_config(cfg_file, env={})
