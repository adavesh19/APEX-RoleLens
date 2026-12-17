"""AST-based detector for supported AWS SDK operations."""

import ast

from rolelens.analyzer.client_detector import ClientDetector
from rolelens.analyzer.models import Confidence, DetectedOperation
from rolelens.mappings.aws_actions import get_action_mapping


def _extract_str_constant(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


class OperationDetector(ast.NodeVisitor):
    """Detects supported AWS SDK method calls on known boto3 client bindings."""

    def __init__(self, file_path: str, client_detector: ClientDetector) -> None:
        self.file_path = file_path
        self.client_detector = client_detector
        self.operations: list[DetectedOperation] = []
        self._scope_stack: list[str] = ["module"]

    @property
    def current_scope(self) -> str:
        return self._scope_stack[-1]

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._scope_stack.append(f"{self.current_scope}.{node.name}")
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._scope_stack.append(f"{self.current_scope}.{node.name}")
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_Call(self, node: ast.Call) -> None:
        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
        ):
            client_var = node.func.value.id
            method = node.func.attr
            binding = self.client_detector.get_binding(
                client_var, self.current_scope
            )
            if binding is not None:
                mapping = get_action_mapping(binding.service, method)
                if mapping is not None:
                    self._record_operation(node, client_var, mapping.service, mapping)
        self.generic_visit(node)

    def _record_operation(
        self,
        node: ast.Call,
        client_var: str,
        service: str,
        mapping: object,
    ) -> None:
        from rolelens.mappings.aws_actions import ActionMapping

        assert isinstance(mapping, ActionMapping)
        kw_map = {kw.arg: kw.value for kw in node.keywords if kw.arg is not None}

        resource_node = kw_map.get(mapping.resource_arg)
        resource_value: str | None = None
        is_dynamic = False
        confidence: Confidence = "high"
        unresolved_reason: str | None = None

        if resource_node is None:
            is_dynamic = True
            confidence = "low"
            unresolved_reason = f"Missing required argument '{mapping.resource_arg}'"
        else:
            resource_value = _extract_str_constant(resource_node)
            if resource_value is None:
                is_dynamic = True
                confidence = "medium"
                unresolved_reason = (
                    f"Dynamic or non-literal argument '{mapping.resource_arg}'"
                )

        key_value: str | None = None
        if mapping.key_arg and mapping.key_arg in kw_map:
            key_value = _extract_str_constant(kw_map[mapping.key_arg])

        self.operations.append(
            DetectedOperation(
                file_path=self.file_path,
                line=node.lineno,
                col=node.col_offset,
                client_var=client_var,
                service=service,
                method=mapping.method,
                iam_action=mapping.iam_action,
                resource_type=mapping.resource_type,
                resource_arg_name=mapping.resource_arg,
                resource_value=resource_value,
                key_value=key_value,
                is_dynamic=is_dynamic,
                confidence=confidence,
                unresolved_reason=unresolved_reason,
            )
        )
