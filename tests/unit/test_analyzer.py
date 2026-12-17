"""Unit tests for the static AST analyzer."""

from rolelens.analyzer.parser import analyze_source


def test_detects_all_three_supported_operations() -> None:
    code = """
import boto3

s3 = boto3.client("s3")
s3.put_object(Bucket="winter-reports", Key="report.pdf", Body=b"hi")

ddb = boto3.client("dynamodb")
ddb.put_item(TableName="relief-inventory", Item={"id": {"S": "1"}})

sqs = boto3.client("sqs")
sqs.send_message(
    QueueUrl="https://sqs.us-east-1.amazonaws.com/123456789012/delivery-alerts",
    MessageBody="ok",
)
"""
    res = analyze_source(code, "app.py")
    assert not res.parse_errors
    assert len(res.operations) == 3
    actions = [op.iam_action for op in res.operations]
    assert actions == ["s3:PutObject", "dynamodb:PutItem", "sqs:SendMessage"]
    assert res.operations[0].resource_value == "winter-reports"
    assert res.operations[0].key_value == "report.pdf"
    assert res.operations[0].confidence == "high"


def test_aliases_and_nested_functions() -> None:
    code = """
import boto3 as b3

def outer():
    client = b3.client("s3")
    alias = client
    def inner():
        alias.put_object(Bucket="b", Key="k", Body=b"x")
    inner()
"""
    res = analyze_source(code, "nested.py")
    assert len(res.operations) == 1
    assert res.operations[0].iam_action == "s3:PutObject"
    assert res.operations[0].client_var == "alias"


def test_avoids_false_positives() -> None:
    code = """
class CustomStore:
    def put_object(self, Bucket, Key, Body):
        pass

store = CustomStore()
store.put_object(Bucket="fake", Key="k", Body=b"x")
"""
    res = analyze_source(code, "fp.py")
    assert len(res.operations) == 0


def test_dynamic_and_missing_arguments() -> None:
    code = """
import boto3
s3 = boto3.client("s3")
bucket_name = get_bucket()
s3.put_object(Bucket=bucket_name, Key="k", Body=b"x")
s3.put_object(Key="k", Body=b"x")
"""
    res = analyze_source(code, "dyn.py")
    assert len(res.operations) == 2
    assert res.operations[0].is_dynamic is True
    assert res.operations[0].confidence == "medium"
    assert res.operations[1].is_dynamic is True
    assert res.operations[1].confidence == "low"


def test_invalid_python_syntax_handled_safely() -> None:
    res = analyze_source("def broken(:\n", "broken.py")
    assert len(res.parse_errors) == 1
    assert "SyntaxError" in res.parse_errors[0].error
