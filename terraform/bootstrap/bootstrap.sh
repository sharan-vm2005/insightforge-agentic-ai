#!/usr/bin/env bash

set -euo pipefail

: "${AWS_REGION:?AWS_REGION is required}"
: "${SANDBOX_SESSION_ID:?SANDBOX_SESSION_ID is required}"
: "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"

AWS_ACCOUNT_ID=$(aws sts get-caller-identity \
    --query Account \
    --output text)

if [[ ! "$SANDBOX_SESSION_ID" =~ ^[a-z0-9-]{1,20}$ ]]; then
    echo "Invalid sandbox session ID"
    exit 1
fi

TF_STATE_BUCKET="insightforge-tfstate-${AWS_ACCOUNT_ID}-${SANDBOX_SESSION_ID}"

echo "AWS Account: ${AWS_ACCOUNT_ID}"
echo "AWS Region: ${AWS_REGION}"
echo "State Bucket: ${TF_STATE_BUCKET}"

# Verify the expected AWS account
if [[ -n "${EXPECTED_AWS_ACCOUNT_ID:-}" ]]; then
    if [[ "$AWS_ACCOUNT_ID" != "$EXPECTED_AWS_ACCOUNT_ID" ]]; then
        echo "AWS account mismatch"
        exit 1
    fi
fi

# Create S3 bucket if it does not exist
if aws s3api head-bucket \
    --bucket "$TF_STATE_BUCKET" \
    --expected-bucket-owner "$AWS_ACCOUNT_ID" \
    2>/dev/null; then

    echo "Terraform state bucket already exists"

else

    echo "Creating Terraform state bucket"

    if [[ "$AWS_REGION" == "us-east-1" ]]; then

        aws s3api create-bucket \
            --bucket "$TF_STATE_BUCKET" \
            --region "$AWS_REGION"

    else

        aws s3api create-bucket \
            --bucket "$TF_STATE_BUCKET" \
            --region "$AWS_REGION" \
            --create-bucket-configuration \
            LocationConstraint="$AWS_REGION"

    fi

fi

# Block public access
aws s3api put-public-access-block \
    --bucket "$TF_STATE_BUCKET" \
    --public-access-block-configuration \
    'BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true'

# Enable bucket versioning
aws s3api put-bucket-versioning \
    --bucket "$TF_STATE_BUCKET" \
    --versioning-configuration Status=Enabled

# Enable server-side encryption
aws s3api put-bucket-encryption \
    --bucket "$TF_STATE_BUCKET" \
    --server-side-encryption-configuration \
    '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# Export values to GitHub Actions
echo "aws_account_id=${AWS_ACCOUNT_ID}" >> "$GITHUB_OUTPUT"
echo "state_bucket=${TF_STATE_BUCKET}" >> "$GITHUB_OUTPUT"

echo "S3 bootstrap completed successfully"