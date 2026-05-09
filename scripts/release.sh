#!/usr/bin/env bash
set -euo pipefail

STACK_NAME="monitoring-policy-provisioner"
BUCKET="<your-bucket-name>"
OBJECT="artifact.zip"

./scripts/package.sh

aws s3 cp $OBJECT s3://$BUCKET/$OBJECT

aws cloudformation deploy \
  --template-file cloudformation/stack.yaml \
  --stack-name $STACK_NAME \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    ApiKey=$NEW_RELIC_API_KEY \
    AccountId=$NEW_RELIC_ACCOUNT_ID \
    ArtifactBucket=$BUCKET \
    ArtifactKey=$OBJECT