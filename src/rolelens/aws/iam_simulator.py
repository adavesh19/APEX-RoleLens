"""AWS IAM Policy Simulator integration."""

from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
from pydantic import BaseModel, Field

SimulationDecision = Literal[
    "ALLOWED",
    "EXPLICIT_DENY",
    "IMPLICIT_DENY",
    "INDETERMINATE",
]

DEFAULT_SIMULATOR_LIMITATIONS: list[str] = [
    (
        "IAM Policy Simulator evaluates identity-based policies and does not "
        "execute the live AWS service API."
    ),
    (
        "Resource-based policies, SCPs, VPC endpoints, and runtime condition "
        "keys may alter actual runtime authorization."
    ),
    "A simulated ALLOWED decision is not a guarantee that a runtime call will succeed.",
]


class SimulationResult(BaseModel):
    """Structured result of an IAM SimulatePrincipalPolicy evaluation."""

    decision: SimulationDecision
    principal_arn: str
    action: str
    resource_arn: str | None = None
    matched_statements: list[str] = Field(default_factory=list)
    missing_context: list[str] = Field(default_factory=list)
    evaluation_timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )
    limitations: list[str] = Field(
        default_factory=lambda: list(DEFAULT_SIMULATOR_LIMITATIONS)
    )
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    error_message: str | None = None


def _map_eval_decision(raw_decision: str | None) -> SimulationDecision:
    mapping: dict[str, SimulationDecision] = {
        "allowed": "ALLOWED",
        "explicitDeny": "EXPLICIT_DENY",
        "implicitDeny": "IMPLICIT_DENY",
    }
    if raw_decision is None:
        return "INDETERMINATE"
    return mapping.get(raw_decision, "INDETERMINATE")


def simulate_iam_permission(
    principal_arn: str,
    action: str,
    resource_arn: str | None,
    iam_client: Any | None = None,
    region_name: str | None = None,
) -> SimulationResult:
    """Evaluate an IAM permission using SimulatePrincipalPolicy.

    Never confuses missing credentials or API errors with authorization denials.
    """
    if not resource_arn:
        return SimulationResult(
            decision="INDETERMINATE",
            principal_arn=principal_arn,
            action=action,
            resource_arn=None,
            error_message="Resource ARN is unresolved; skipping IAM simulation.",
        )

    try:
        client = iam_client or boto3.client(
            "iam",
            region_name=region_name,
            config=Config(
                connect_timeout=5,
                read_timeout=10,
                retries={"max_attempts": 2, "mode": "standard"},
            ),
        )
        response = client.simulate_principal_policy(
            PolicySourceArn=principal_arn,
            ActionNames=[action],
            ResourceArns=[resource_arn],
        )
    except NoCredentialsError:
        return SimulationResult(
            decision="INDETERMINATE",
            principal_arn=principal_arn,
            action=action,
            resource_arn=resource_arn,
            error_message="AWS credentials not available; live IAM simulation skipped.",
        )
    except (ClientError, BotoCoreError) as exc:
        return SimulationResult(
            decision="INDETERMINATE",
            principal_arn=principal_arn,
            action=action,
            resource_arn=resource_arn,
            error_message=f"AWS IAM simulation error: {exc}",
        )

    eval_results = response.get("EvaluationResults", [])
    if not eval_results:
        return SimulationResult(
            decision="INDETERMINATE",
            principal_arn=principal_arn,
            action=action,
            resource_arn=resource_arn,
            error_message="IAM simulator returned no evaluation results.",
        )

    first = eval_results[0]
    decision = _map_eval_decision(first.get("EvalDecision"))
    matched = [
        stmt.get("SourcePolicyId", "unknown-policy")
        for stmt in first.get("MatchedStatements", [])
        if isinstance(stmt, dict)
    ]
    missing_ctx = [
        str(k) for k in first.get("MissingContextValues", []) if k is not None
    ]

    return SimulationResult(
        decision=decision,
        principal_arn=principal_arn,
        action=action,
        resource_arn=resource_arn,
        matched_statements=matched,
        missing_context=missing_ctx,
    )
