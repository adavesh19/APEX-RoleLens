"""Deterministic mapping from boto3 client operations to IAM actions."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ActionMapping:
    """Maps a boto3 service/method pair to an IAM action and resource argument."""

    service: str
    method: str
    iam_action: str
    resource_arg: str
    resource_type: str
    key_arg: str | None = None


AWS_ACTION_MAPPINGS: dict[tuple[str, str], ActionMapping] = {
    ("s3", "put_object"): ActionMapping(
        service="s3",
        method="put_object",
        iam_action="s3:PutObject",
        resource_arg="Bucket",
        resource_type="s3_bucket",
        key_arg="Key",
    ),
    ("dynamodb", "put_item"): ActionMapping(
        service="dynamodb",
        method="put_item",
        iam_action="dynamodb:PutItem",
        resource_arg="TableName",
        resource_type="dynamodb_table",
    ),
    ("sqs", "send_message"): ActionMapping(
        service="sqs",
        method="send_message",
        iam_action="sqs:SendMessage",
        resource_arg="QueueUrl",
        resource_type="sqs_queue",
    ),
}


def get_action_mapping(service: str, method: str) -> ActionMapping | None:
    """Return the ActionMapping for a (service, method) pair, or None."""
    return AWS_ACTION_MAPPINGS.get((service, method))
