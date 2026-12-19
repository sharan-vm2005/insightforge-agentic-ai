#!/usr/bin/env bash

set -euo pipefail

: "${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}"
: "${SANDBOX_SESSION_ID:?SANDBOX_SESSION_ID is required}"
: "${OIDC_DEPLOYMENT_POLICY_ARN:?Approved deployment policy is required}"
: "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"

AWS_ACCOUNT_ID=$(aws sts get-caller-identity \
    --query Account \
    --output text)

OIDC_URL="https://token.actions.githubusercontent.com"

OIDC_PROVIDER_ARN="arn:aws:iam::${AWS_ACCOUNT_ID}:oidc-provider/token.actions.githubusercontent.com"

ROLE_NAME="insightforge-deploy-${SANDBOX_SESSION_ID}"

# Create OIDC provider if it does not exist
if aws iam get-open-id-connect-provider \
    --open-id-connect-provider-arn "$OIDC_PROVIDER_ARN" \
    >/dev/null 2>&1; then

    echo "GitHub OIDC provider already exists"

else

    echo "Creating GitHub OIDC provider"

    aws iam create-open-id-connect-provider \
        --url "$OIDC_URL" \
        --client-id-list sts.amazonaws.com

fi

# Generate repository-specific trust policy
TRUST_POLICY=$(mktemp)

trap 'rm -f "$TRUST_POLICY"' EXIT

cat > "$TRUST_POLICY" <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Federated": "${OIDC_PROVIDER_ARN}"
            },
            "Action": "sts:AssumeRoleWithWebIdentity",
            "Condition": {
                "StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    "token.actions.githubusercontent.com:sub": "repo:${GITHUB_REPOSITORY}:ref:refs/heads/main"
                }
            }
        }
    ]
}
EOF

# Create deployment role
if aws iam get-role \
    --role-name "$ROLE_NAME" \
    >/dev/null 2>&1; then

    echo "Deployment role already exists"

else

    echo "Creating GitHub deployment role"

    ROLE_ARGS=(
        --role-name "$ROLE_NAME"
        --assume-role-policy-document "file://${TRUST_POLICY}"
        --max-session-duration 3600
    )

    if [[ -n "${IAM_PERMISSIONS_BOUNDARY_ARN:-}" ]]; then
        ROLE_ARGS+=(
            --permissions-boundary
            "$IAM_PERMISSIONS_BOUNDARY_ARN"
        )
    fi

    aws iam create-role "${ROLE_ARGS[@]}"

fi

# Attach an explicitly approved deployment policy
aws iam attach-role-policy \
    --role-name "$ROLE_NAME" \
    --policy-arn "$OIDC_DEPLOYMENT_POLICY_ARN"

# Retrieve role ARN
ROLE_ARN=$(aws iam get-role \
    --role-name "$ROLE_NAME" \
    --query Role.Arn \
    --output text)

echo "role_arn=${ROLE_ARN}" >> "$GITHUB_OUTPUT"

echo "OIDC bootstrap completed successfully"