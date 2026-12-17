"""Configuration and AWS resource resolution."""

from rolelens.resolver.resource_resolver import (
    ResolvedResource,
    resolve_operation_resource,
)
from rolelens.resolver.schema import (
    ConfigError,
    ResourcesConfig,
    RoleLensConfig,
    ServiceConfig,
    load_rolelens_config,
)

__all__ = [
    "ConfigError",
    "ResolvedResource",
    "ResourcesConfig",
    "RoleLensConfig",
    "ServiceConfig",
    "load_rolelens_config",
    "resolve_operation_resource",
]
