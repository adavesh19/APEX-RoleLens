"""Smoke tests for RoleLens foundation."""

from rolelens import __version__
from rolelens.config import Settings, get_settings


def test_package_version() -> None:
    """Verify package version is defined."""
    assert __version__ == "0.1.0"


def test_settings_defaults(monkeypatch: object) -> None:
    """Verify Settings loads safe defaults without requiring .env."""
    settings = get_settings()
    assert isinstance(settings, Settings)
    assert settings.env == "development"
    assert settings.log_level == "INFO"
