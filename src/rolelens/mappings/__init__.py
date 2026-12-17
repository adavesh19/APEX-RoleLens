"""AWS SDK operation to IAM action mappings."""

from rolelens.mappings.aws_actions import (
    AWS_ACTION_MAPPINGS,
    ActionMapping,
    get_action_mapping,
)

__all__ = ["AWS_ACTION_MAPPINGS", "ActionMapping", "get_action_mapping"]
