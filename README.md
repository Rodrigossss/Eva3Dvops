# EP3 – Observabilidad y entornos reales en DevOps (DOY0101)

Microservicio FastAPI con pipeline CI/CD ampliado: monitoreo, métricas, dashboards, políticas de cumplimiento y corte automático ante fallas críticas.

**Integrantes:** Rodrigo Villarroel  **Docente:** GLADYS BUSTOS

## 1. Arquitectura

```
Push/PR ─▶ GitHub Actions ─▶ test (cobertura ≥70%) ─┐
                             audit (scripts/audit.py) ├─▶ build-deploy (kind + smoke test)
                             security (Trivy)         │        │
                             sonar (Quality Gate) ────┘        ▼
                                                    ci-metrics.prom ─▶ Pushgateway ─▶ Prometheus ─▶ Grafana
Kubernetes local (kind): microservicio (/metrics) ─▶ ServiceMonitor ─▶ Prometheus ─▶ Grafana
                         logs JSON ─▶ Promtail ─▶ Loki ─▶ Grafana
```

## 2. Cómo ejecutarlo

```bash
./scripts/setup_local.sh                       # cluster kind + Prometheus + Grafana + Loki + app
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80   # admin / prom-operator
kubectl port-forward svc/microservicio 8000:80
for i in $(seq 1 30); do curl -s localhost:8000/items/1 >/dev/null; curl -s localhost:8000/simulate-error >/dev/null; done

kubectl -n monitoring port-forward svc/pushgateway 9091:9091
# descargar el artefacto "ci-metrics" desde GitHub Actions y luego:
./scripts/push_ci_metrics.sh ci-metrics.prom

## 3. Mapa de indicadores → evidencia

| IE | Qué se pide | Dónde está |
|----|-------------|-----------|
| IE1 | Monitoreo de logs, métricas, errores, disponibilidad | monitoring/values.yaml, k8s/servicemonitor.yaml, app/main.py (/metrics, logs JSON), Loki|
| IE2 | Despliegue orquestado y automatizado | k8s/*.yaml, job build-deploy en .github/workflows/ci.yml, scripts/setup_local.sh|
| IE3 | Dashboard con métricas clave |monitoring/dashboard-configmap.yaml (generado por scripts/build_dashboard.py)|
| IE4 | Documentación de integración y decisiones | Este README (secciones 4, 5, 6 y 7) |
| IE5 | Políticas de cumplimiento | SonarCloud (sonar-project.properties), scripts/branch_protection.sh, scripts/audit.py |
| IE6 | Pipeline que se detiene ante fallas críticas | Ver docs/DEMO_FALLA.md |

## 4. Integración de herramientas en el pipeline

| Herramienta | Etapa | Qué valida / mide | Qué ocurre si falla |
|-------------|-------|-------------------|---------------------|
| pytest + pytest-cov | `test` | Pruebas y cobertura mínima 70% | Job falla, no hay despliegue|
| `scripts/audit.py` | `audit` | Usuario no root, probes, límites, tag fijo, secretos | Job falla |
| Trivy (fs + imagen) | `security` / `build-deploy` | Vulnerabilidades HIGH/CRITICAL y secretos | Job falla |
| SonarCloud | `sonar` | Bugs, vulnerabilidades, code smells, cobertura (Quality Gate) | Job falla (`qualitygate.wait=true`) |
| Branch protection | GitHub | PR + checks obligatorios antes de mergear a `main` | Merge bloqueado |
| kind + smoke test | `build-deploy` | Rollout correcto, `/health` y `/metrics` responden | Job falla |
| Prometheus / Grafana / Loki | Runtime | CPU, memoria, errores 5xx, latencia, disponibilidad, logs | Visibilidad para decidir |

`build-deploy` depende de `test`, `audit`, `security` y `sonar`: si cualquiera falla, no se despliega.

## 5. Toma de decisiones técnicas (completar por el equipo)

Detección de fallos y acción operativa: Al simular fallas con /simulate-error, el panel Errores 5xx por segundo mostró un alza inmediata mientras los 2 pods seguían activos y con latencia bajo 100 ms. Ante este escenario en producción, el protocolo es revisar el detalle del error en el panel Logs del microservicio (Loki) para aislar la ruta afectada y ejecutar un rollback inmediato del despliegue si el fallo persiste.

Umbral de cobertura del 70%: Se estableció un mínimo del 70% en pytest-cov para asegurar la validación de los endpoints principales (/health, /metrics, /items) sin frenar el flujo continuo por código auxiliar (alcanzando el 100% en el pipeline final).

Bloqueo en severidades HIGH y CRITICAL con Trivy: Se configuró el corte automático solo ante severidades altas y críticas para detener vulnerabilidades explotables reales en dependencias e imágenes Docker, evitando falsos positivos de severidad baja que bloqueen entregas válidas.

## 6. Declaración de uso de IA

* **Herramienta utilizada:** Google Gemini (modelo de lenguaje generativo, versión 2026).
* **Propósito de uso:** Apoyo en la resolución de incidencias de configuración local en Kubernetes (`kind` en Windows), diagnóstico de aprovisionamiento duplicado de *datasources* entre Prometheus y Loki en Grafana, y verificación de comandos de terminal para la exposición de servicios y métricas.
* **Validación:** Todas las configuraciones, comandos y manifiestos sugeridos fueron ejecutados, probados y verificados directamente en el entorno local (`kind`) y en el repositorio de GitHub (`Rodrigossss/Eva3Dvops`), comprobando el funcionamiento real mediante los 5 checks en verde de GitHub Actions, el bloqueo de Pull Requests y las métricas en vivo en Grafana.

## 7. Conclusiones y reflexiones individuales

_(Cada integrante escribe la suya, sin IA.)_

RODRIGO:

Implementar reglas de protección de ramas junto con análisis estático (SonarCloud), escaneo de vulnerabilidades (Trivy) y pruebas automatizadas demostró cómo los controles DevSecOps evitan que código con fallas llegue a producción de forma accidental, tal como se comprobó al bloquear el Pull Request de prueba. Asimismo, centralizar las métricas de infraestructura, los tiempos del pipeline y los registros HTTP de Loki en un único tablero de Grafana facilita enormemente la detección rápida de anomalías sin tener que revisar cada contenedor por separado.
### Integrante 2

### Capturas de evidencia (IE1, IE2, IE3, IE5, IE6)

* **Regla de protección en `main` (IE5):**
  ![Branch Protection](<docs/Branch protection rules.png>)
* **Bloqueo automático ante fallo en PR (IE6):**
  ![PR Bloqueado](<docs/Prueba de falla de seguridad #1.png>)
* **Dashboard de métricas en vivo y CI/CD en Grafana (IE1, IE3):**
  ![Métricas Grafana](<docs/EP3 - Observabilidad del microservicio.png>)
* **Logs centralizados del microservicio en Loki (IE1, IE2):**
  ![Logs Loki](<docs/Logs del microservicio (Loki).png>)