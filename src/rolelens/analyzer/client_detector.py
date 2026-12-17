"""AST-based detector for boto3 client bindings."""

import ast

from rolelens.analyzer.models import ClientBinding


def _extract_str_constant(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


class ClientDetector(ast.NodeVisitor):
    """Detects boto3 client variable bindings and aliases within Python AST."""

    def __init__(self) -> None:
        self.boto3_aliases: set[str] = set()
        self.client_fn_aliases: set[str] = set()
        self.bindings: dict[str, dict[str, ClientBinding]] = {"module": {}}
        self._scope_stack: list[str] = ["module"]

    @property
    def current_scope(self) -> str:
        return self._scope_stack[-1]

    def get_binding(self, var_name: str, scope: str) -> ClientBinding | None:
        """Look up a client binding in the given scope or enclosing scopes."""
        parts = scope.split(".")
        while parts:
            candidate = ".".join(parts)
            if candidate in self.bindings and var_name in self.bindings[candidate]:
                return self.bindings[candidate][var_name]
            parts.pop()
        return None

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name == "boto3":
                self.boto3_aliases.add(alias.asname or "boto3")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module == "boto3":
            for alias in node.names:
                if alias.name == "client":
                    self.client_fn_aliases.add(alias.asname or "client")
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        scope_name = f"{self.current_scope}.{node.name}"
        self._scope_stack.append(scope_name)
        self.bindings.setdefault(scope_name, {})
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        scope_name = f"{self.current_scope}.{node.name}"
        self._scope_stack.append(scope_name)
        self.bindings.setdefault(scope_name, {})
        self.generic_visit(node)
        self._scope_stack.pop()

    def visit_Assign(self, node: ast.Assign) -> None:
        service = self._extract_client_service(node.value)
        if service is not None:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.bindings[self.current_scope][target.id] = ClientBinding(
                        var_name=target.id,
                        service=service,
                        line=node.lineno,
                        scope=self.current_scope,
                    )
        elif isinstance(node.value, ast.Name):
            existing = self.get_binding(node.value.id, self.current_scope)
            if existing is not None:
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.bindings[self.current_scope][target.id] = ClientBinding(
                            var_name=target.id,
                            service=existing.service,
                            line=node.lineno,
                            scope=self.current_scope,
                        )
        self.generic_visit(node)

    def _extract_client_service(self, node: ast.AST) -> str | None:
        if not isinstance(node, ast.Call):
            return None

        is_client_call = False
        # Pattern: boto3.client("s3") or from boto3 import client; client("s3")
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "client"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in self.boto3_aliases
        ) or (
            isinstance(node.func, ast.Name)
            and node.func.id in self.client_fn_aliases
        ):
            is_client_call = True
        # Pattern: boto3.session.Session().client("s3")
        elif (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "client"
            and isinstance(node.func.value, ast.Call)
        ):
            inner = node.func.value
            if (
                isinstance(inner.func, ast.Attribute)
                and inner.func.attr == "Session"
            ):
                is_client_call = True

        if not is_client_call:
            return None

        if node.args:
            return _extract_str_constant(node.args[0])
        for kw in node.keywords:
            if kw.arg == "service_name":
                return _extract_str_constant(kw.value)
        return None
