#!/usr/bin/env bash
# ============================================================================
# SecureFlow - Push Gateway Script
# ============================================================================
# Push Gateway is used for ephemeral/short-lived jobs that cannot be scraped
# by Prometheus directly. Jobs push their metrics to the Push Gateway, and
# Prometheus scrapes the Push Gateway.
#
# Usage:
#   ./scripts/monitoring/push_gateway.sh <job_name> <instance> <metric_value>
#
# Example:
#   ./scripts/monitoring/push_gateway.sh security_scan build-001 0
#

set -euo pipefail

PUSHGATEWAY_URL="${PUSHGATEWAY_URL:-http://localhost:9091}"
JOB_NAME="${1:-secureflow-job}"
INSTANCE="${2:-localhost}"
METRIC_NAME="${3:-secureflow_metric}"
METRIC_VALUE="${4:-0}"

echo "[PUSH GATEWAY] Pushing metric to $PUSHGATEWAY_URL"
echo "[PUSH GATEWAY] Job: $JOB_NAME | Instance: $INSTANCE | Metric: $METRIC_NAME = $METRIC_VALUE"

# Format: echo "metric_name value" | curl --data-binary @- http://pushgateway:9091/metrics/job/<job>/instance/<instance>
echo "${METRIC_NAME} ${METRIC_VALUE}" | curl --data-binary @- "${PUSHGATEWAY_URL}/metrics/job/${JOB_NAME}/instance/${INSTANCE}"

echo ""
echo "[PUSH GATEWAY] Metric pushed successfully."

# Verify the metric was pushed
echo "[PUSH GATEWAY] Verifying metric..."
curl -s "${PUSHGATEWAY_URL}/metrics" | grep "${METRIC_NAME}" || echo "[PUSH GATEWAY] Metric not found in Push Gateway"
