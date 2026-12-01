#!/usr/bin/env bash
# Levanta cluster local + observabilidad + microservicio. Requiere: docker, kind, kubectl, helm.
set -euo pipefail

kind create cluster --name devops || true
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  -n monitoring -f monitoring/values.yaml
helm upgrade --install loki grafana/loki-stack -n monitoring \
  --set grafana.enabled=false,prometheus.enabled=false,promtail.enabled=true

kubectl apply -f k8s/pushgateway.yaml
python3 scripts/build_dashboard.py
kubectl apply -f monitoring/dashboard-configmap.yaml

docker build -t microservicio:1.0.0 .
kind load docker-image microservicio:1.0.0 --name devops
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/servicemonitor.yaml
kubectl rollout status deployment/microservicio --timeout=120s

echo "Grafana:  kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80  (admin/admin)"
echo "Prometheus: kubectl -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090"
echo "App:      kubectl port-forward svc/microservicio 8000:80"
