# AWS Setup Guide

## 1. Minimum IAM Permissions for RoleLens
RoleLens only needs read-only simulation permissions (and optional Bedrock InvokeModel):
- `iam:SimulatePrincipalPolicy`
- `bedrock:InvokeModel` (optional, for AI explanations)

## 2. GitHub Actions OIDC
1. Create an AWS IAM OIDC Identity Provider for `token.actions.githubusercontent.com`.
2. Create an IAM Role with a trust policy restricted to `repo:adavesh19/APEX-RoleLens:ref:refs/heads/main` (or pull requests from the same repo).
3. Set `BEDROCK_MODEL_ID` and `AWS_REGION` in your environment when using live Bedrock explanations.
