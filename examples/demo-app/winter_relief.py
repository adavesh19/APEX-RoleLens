"""Winter Hacks 2026 Sample Application: Winter Relief Distribution Service.

This is a demonstration fixture showing how RoleLens traces AWS SDK calls
to IAM actions and configured resources.
"""

import boto3


def record_winter_aid_delivery() -> None:
    """Record a winter-relief supply delivery across S3, DynamoDB, and SQS."""
    s3 = boto3.client("s3")
    s3.put_object(
        Bucket="winter-reports",
        Key="2026/december/distribution-summary.pdf",
        Body=b"Winter relief distribution report",
    )

    dynamodb = boto3.client("dynamodb")
    dynamodb.put_item(
        TableName="relief-inventory",
        Item={
            "supply_id": {"S": "blanket-pack-001"},
            "quantity": {"N": "50"},
        },
    )

    sqs = boto3.client("sqs")
    sqs.send_message(
        QueueUrl="https://sqs.us-east-1.amazonaws.com/123456789012/delivery-alerts",
        MessageBody="Dispatched 50 winter blanket packs to shelter #4",
    )
