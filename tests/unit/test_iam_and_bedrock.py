"""Unit tests for IAM Policy Simulator and Bedrock Converse explainer."""

import json
from unittest.mock import MagicMock

from botocore.exceptions import ClientError, NoCredentialsError

from rolelens.analyzer.models import DetectedOperation
from rolelens.aws.iam_simulator import simulate_iam_permission
from rolelens.bedrock.explainer import explain_finding


def _sample_op() -> DetectedOperation:
    return DetectedOperation(
        file_path="app.py",
        line=10,
        col=0,
        client_var="s3",
        service="s3",
        method="put_object",
        iam_action="s3:PutObject",
        resource_type="s3_bucket",
        resource_arg_name="Bucket",
        resource_value="winter-reports",
        key_value="report.pdf",
    )


def test_iam_simulator_allowed_and_denies() -> None:
    for raw, expected in [
        ("allowed", "ALLOWED"),
        ("explicitDeny", "EXPLICIT_DENY"),
        ("implicitDeny", "IMPLICIT_DENY"),
    ]:
        mock_iam = MagicMock()
        mock_iam.simulate_principal_policy.return_value = {
            "EvaluationResults": [
                {
                    "EvalDecision": raw,
                    "MatchedStatements": [{"SourcePolicyId": "Policy1"}],
                    "MissingContextValues": [],
                }
            ]
        }
        res = simulate_iam_permission(
            principal_arn="arn:aws:iam::123456789012:role/test",
            action="s3:PutObject",
            resource_arn="arn:aws:s3:::winter-reports/report.pdf",
            iam_client=mock_iam,
        )
        assert res.decision == expected


def test_iam_simulator_no_credentials_is_indeterminate() -> None:
    mock_iam = MagicMock()
    mock_iam.simulate_principal_policy.side_effect = NoCredentialsError()
    res = simulate_iam_permission(
        principal_arn="arn:aws:iam::123456789012:role/test",
        action="s3:PutObject",
        resource_arn="arn:aws:s3:::winter-reports/report.pdf",
        iam_client=mock_iam,
    )
    assert res.decision == "INDETERMINATE"
    assert res.error_message is not None


def test_iam_simulator_throttling_is_indeterminate() -> None:
    mock_iam = MagicMock()
    mock_iam.simulate_principal_policy.side_effect = ClientError(
        {"Error": {"Code": "Throttling", "Message": "Rate exceeded"}},
        "SimulatePrincipalPolicy",
    )
    res = simulate_iam_permission(
        principal_arn="arn:aws:iam::123456789012:role/test",
        action="s3:PutObject",
        resource_arn="arn:aws:s3:::winter-reports/report.pdf",
        iam_client=mock_iam,
    )
    assert res.decision == "INDETERMINATE"


def test_bedrock_valid_json_and_malformed_fallback() -> None:
    op = _sample_op()
    sim = simulate_iam_permission(
        principal_arn="arn:aws:iam::123456789012:role/test",
        action="s3:PutObject",
        resource_arn=None,
    )

    valid_payload = {
        "summary": "s3:PutObject is INDETERMINATE",
        "decision_explanation": "No live credentials.",
        "source_reference": "app.py:10",
        "iam_action": "s3:PutObject",
        "resource_details": "UNRESOLVED",
        "security_implication": "Review credentials.",
        "suggested_least_privilege_policy": {"Version": "2012-10-17", "Statement": []},
        "human_review_required": True,
        "limitations": ["Simulator only"],
    }
    mock_bedrock = MagicMock()
    mock_bedrock.converse.return_value = {
        "output": {"message": {"content": [{"text": json.dumps(valid_payload)}]}}
    }
    exp = explain_finding(op, sim, bedrock_client=mock_bedrock, model_id="test-model")
    assert exp.ai_available is True
    assert exp.summary == "s3:PutObject is INDETERMINATE"

    # Malformed JSON -> deterministic fallback
    mock_bedrock.converse.return_value = {
        "output": {"message": {"content": [{"text": "not-json"}]}}
    }
    fallback = explain_finding(
        op, sim, bedrock_client=mock_bedrock, model_id="test-model"
    )
    assert fallback.ai_available is False
    assert fallback.error_message is not None


def test_bedrock_error_classification() -> None:
    op = _sample_op()
    sim = simulate_iam_permission(
        principal_arn="arn:aws:iam::123456789012:role/test",
        action="s3:PutObject",
        resource_arn=None,
    )
    for code, expected_prefix in [
        ("AccessDeniedException", "Bedrock authorization error"),
        ("ValidationException", "Bedrock model/inference-profile validation error"),
        ("ThrottlingException", "Bedrock throttling error"),
    ]:
        mock_bedrock = MagicMock()
        mock_bedrock.converse.side_effect = ClientError(
            {"Error": {"Code": code, "Message": "detail"}},
            "Converse",
        )
        res = explain_finding(
            op, sim, bedrock_client=mock_bedrock, model_id="test-model"
        )
        assert res.ai_available is False
        assert res.error_message is not None
        assert res.error_message.startswith(expected_prefix)
