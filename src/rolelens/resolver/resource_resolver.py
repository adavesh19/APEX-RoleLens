"""Deterministic AWS resource ARN resolver."""

from typing import Literal

from pydantic import BaseModel

from rolelens.analyzer.models import DetectedOperation
from rolelens.resolver.schema import RoleLensConfig


class ResolvedResource(BaseModel):
    """Result of resolving a detected operation to a configured AWS resource ARN."""

    service_name: str
    role_arn: str
    resource_arn: str | None = None
    status: Literal["RESOLVED", "INDETERMINATE"]
    reason: str | None = None


def resolve_operation_resource(
    operation: DetectedOperation,
    config: RoleLensConfig,
) -> ResolvedResource:
    """Resolve a DetectedOperation against configured services and resources."""
    # Use the first configured service as default target when single-service
    service_name, service_cfg = next(iter(config.services.items()))

    if operation.is_dynamic or operation.resource_value is None:
        return ResolvedResource(
            service_name=service_name,
            role_arn=service_cfg.role_arn,
            status="INDETERMINATE",
            reason=operation.unresolved_reason
            or "Resource argument is dynamic or unresolved.",
        )

    res_id = operation.resource_value
    if operation.resource_type == "s3_bucket":
        bucket_arn = service_cfg.resources.s3_buckets.get(res_id)
        if not bucket_arn:
            return ResolvedResource(
                service_name=service_name,
                role_arn=service_cfg.role_arn,
                status="INDETERMINATE",
                reason=f"S3 bucket '{res_id}' is not mapped in rolelens.yaml.",
            )
        if not operation.key_value:
            return ResolvedResource(
                service_name=service_name,
                role_arn=service_cfg.role_arn,
                status="INDETERMINATE",
                reason=(
                    f"S3 object key for bucket '{res_id}' is dynamic or missing; "
                    "refusing to assume wildcard access."
                ),
            )
        key = operation.key_value.lstrip("/")
        return ResolvedResource(
            service_name=service_name,
            role_arn=service_cfg.role_arn,
            resource_arn=f"{bucket_arn}/{key}",
            status="RESOLVED",
        )

    if operation.resource_type == "dynamodb_table":
        table_arn = service_cfg.resources.dynamodb_tables.get(res_id)
        if not table_arn:
            return ResolvedResource(
                service_name=service_name,
                role_arn=service_cfg.role_arn,
                status="INDETERMINATE",
                reason=f"DynamoDB table '{res_id}' is not mapped in rolelens.yaml.",
            )
        return ResolvedResource(
            service_name=service_name,
            role_arn=service_cfg.role_arn,
            resource_arn=table_arn,
            status="RESOLVED",
        )

    if operation.resource_type == "sqs_queue":
        queue_key = res_id.rstrip("/").split("/")[-1]
        queue_arn = service_cfg.resources.sqs_queues.get(res_id) or (
            service_cfg.resources.sqs_queues.get(queue_key)
        )
        if not queue_arn:
            return ResolvedResource(
                service_name=service_name,
                role_arn=service_cfg.role_arn,
                status="INDETERMINATE",
                reason=f"SQS queue '{res_id}' is not mapped in rolelens.yaml.",
            )
        return ResolvedResource(
            service_name=service_name,
            role_arn=service_cfg.role_arn,
            resource_arn=queue_arn,
            status="RESOLVED",
        )

    return ResolvedResource(
        service_name=service_name,
        role_arn=service_cfg.role_arn,
        status="INDETERMINATE",
        reason=f"Unsupported resource type '{operation.resource_type}'.",
    )
