"""Secret redaction utilities for logs and reports."""

import re

_AWS_KEY_PATTERN = re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")


def redact_secrets(text: str) -> str:
    """Redact common AWS access key patterns from text."""
    return _AWS_KEY_PATTERN.sub("[REDACTED_AWS_KEY]", text)
