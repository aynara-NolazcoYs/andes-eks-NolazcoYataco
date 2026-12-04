#!/usr/bin/env sh
set -eu

API_ECR="${1:?API ECR URL required}"
FRONTEND_ECR="${2:?Frontend ECR URL required}"

sed "s|REPLACE_WITH_API_ECR_URL|${API_ECR}|g" k8s/api.yaml \
  | kubectl apply -f -
sed "s|REPLACE_WITH_FRONTEND_ECR_URL|${FRONTEND_ECR}|g" k8s/frontend.yaml \
  | kubectl apply -f -
