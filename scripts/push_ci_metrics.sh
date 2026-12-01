#!/usr/bin/env bash
# Sube ci-metrics.prom (artefacto del pipeline) al Pushgateway local.
# Antes: kubectl -n monitoring port-forward svc/pushgateway 9091:9091
set -euo pipefail
FILE="${1:-ci-metrics.prom}"
curl -sf --data-binary "@${FILE}" http://localhost:9091/metrics/job/ci_pipeline
echo "metricas enviadas"
