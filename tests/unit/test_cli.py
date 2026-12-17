"""Unit tests for the RoleLens CLI and secret redaction."""

from pathlib import Path

from typer.testing import CliRunner

from rolelens.cli import app
from rolelens.security.redaction import redact_secrets

runner = CliRunner()


def test_cli_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "rolelens 0.1.0" in result.stdout


def test_cli_scan_json(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text(
        'import boto3\ns3 = boto3.client("s3")\n'
        's3.put_object(Bucket="b", Key="k", Body=b"x")\n',
        encoding="utf-8",
    )
    result = runner.invoke(app, ["scan", str(sample), "--json"])
    assert result.exit_code == 0
    assert "s3:PutObject" in result.stdout


def test_secret_redaction() -> None:
    text = "Leaked key AKIAIOSFODNN7EXAMPLE in log"
    assert "[REDACTED_AWS_KEY]" in redact_secrets(text)
    assert "AKIAIOSFODNN7EXAMPLE" not in redact_secrets(text)
