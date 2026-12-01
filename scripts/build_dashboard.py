"""Genera monitoring/dashboard-configmap.yaml con el dashboard de Grafana."""
import json

PROM = {"type": "prometheus", "uid": "prometheus"}
LOKI = {"type": "loki", "uid": "loki"}
panels = []


def panel(title, expr, x, y, kind="timeseries", unit="short", w=8, h=7):
    panels.append({
        "id": len(panels) + 1, "title": title, "type": kind,
        "datasource": PROM, "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "fieldConfig": {"defaults": {"unit": unit}, "overrides": []},
        "targets": [{"expr": expr, "refId": "A", "datasource": PROM}],
    })


panel("Disponibilidad (pods UP)", 'sum(up{job=~".*microservicio.*"})', 0, 0, "stat")
panel("Requests por segundo", 'sum(rate(http_requests_total{job=~".*microservicio.*"}[1m]))', 8, 0, unit="reqps")
panel("Errores 5xx por segundo", 'sum(rate(http_requests_total{job=~".*microservicio.*",status="5xx"}[1m]))', 16, 0)
panel("Latencia p95", 'histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{job=~".*microservicio.*"}[5m])) by (le))', 0, 7, unit="s")
panel("Uso de CPU (cores)", 'sum(rate(container_cpu_usage_seconds_total{pod=~"microservicio-.*",container!=""}[1m])) by (pod)', 8, 7)
panel("Uso de memoria", 'sum(container_memory_working_set_bytes{pod=~"microservicio-.*",container!=""}) by (pod)', 16, 7, unit="bytes")
panel("Tiempo de despliegue (CI/CD)", "ci_deploy_duration_seconds", 0, 14, "stat", "s")
panel("Cobertura de pruebas (%)", "ci_test_coverage_percent", 8, 14, "gauge", "percent")
panel("Tests ejecutados (ultimo pipeline)", "ci_tests_total", 16, 14, "stat")
panels.append({
    "id": len(panels) + 1, "title": "Logs del microservicio (Loki)", "type": "logs",
    "datasource": LOKI, "gridPos": {"x": 0, "y": 21, "w": 24, "h": 9},
    "targets": [{"expr": '{app="microservicio"}', "refId": "A", "datasource": LOKI}],
})

dash = {
    "uid": "ep3-observabilidad", "title": "EP3 - Observabilidad del microservicio",
    "schemaVersion": 39, "version": 1, "refresh": "10s",
    "time": {"from": "now-30m", "to": "now"}, "panels": panels,
}

body = json.dumps(dash, indent=2)
indented = "\n".join("    " + line for line in body.splitlines())
with open("monitoring/dashboard-configmap.yaml", "w") as f:
    f.write(
        "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: ep3-dashboard\n"
        "  namespace: monitoring\n  labels:\n    grafana_dashboard: \"1\"\n"
        "data:\n  ep3-dashboard.json: |\n" + indented + "\n"
    )
print("dashboard generado")
