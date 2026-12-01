# EP3 – Observabilidad y entornos reales en DevOps (DOY0101)

Microservicio FastAPI con pipeline CI/CD ampliado: monitoreo, métricas, dashboards, políticas de cumplimiento y corte automático ante fallas críticas.

**Integrantes:** _(completar)_  **Docente:** _(completar)_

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
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80   # admin / admin
kubectl port-forward svc/microservicio 8000:80
for i in $(seq 1 30); do curl -s localhost:8000/items/1 >/dev/null; curl -s localhost:8000/simulate-error >/dev/null; done
```

Para ver las métricas del pipeline en el dashboard:
```bash
kubectl -n monitoring port-forward svc/pushgateway 9091:9091
# descargar el artefacto "ci-metrics" desde GitHub Actions y luego:
./scripts/push_ci_metrics.sh ci-metrics.prom
```

## 3. Mapa de indicadores → evidencia

| IE | Qué se pide | Dónde está |
|----|-------------|-----------|
| IE1 | Monitoreo de logs, métricas, errores, disponibilidad | `monitoring/values.yaml`, `k8s/servicemonitor.yaml`, `app/main.py` (`/metrics`, logs JSON), Loki |
| IE2 | Despliegue orquestado y automatizado | `k8s/*.yaml`, job `build-deploy` en `.github/workflows/ci.yml`, `scripts/setup_local.sh` |
| IE3 | Dashboard con métricas clave | `monitoring/dashboard-configmap.yaml` (generado por `scripts/build_dashboard.py`) |
| IE4 | Documentación de integración y decisiones | Este README (secciones 4 y 5) |
| IE5 | Políticas de cumplimiento | SonarCloud (`sonar-project.properties`), `scripts/branch_protection.sh`, `scripts/audit.py` |
| IE6 | Pipeline que se detiene ante fallas críticas | Ver `docs/DEMO_FALLA.md` |

## 4. Integración de herramientas en el pipeline

| Herramienta | Etapa | Qué valida / mide | Qué ocurre si falla |
|-------------|-------|-------------------|---------------------|
| pytest + pytest-cov | `test` | Pruebas y cobertura mínima 70% | Job falla, no hay despliegue |
| `scripts/audit.py` | `audit` | Usuario no root, probes, límites, tag fijo, secretos | Job falla |
| Trivy (fs + imagen) | `security` / `build-deploy` | Vulnerabilidades HIGH/CRITICAL y secretos | Job falla |
| SonarCloud | `sonar` | Bugs, vulnerabilidades, code smells, cobertura (Quality Gate) | Job falla (`qualitygate.wait=true`) |
| Branch protection | GitHub | PR + checks obligatorios antes de mergear a `main` | Merge bloqueado |
| kind + smoke test | `build-deploy` | Rollout correcto, `/health` y `/metrics` responden | Job falla |
| Prometheus / Grafana / Loki | Runtime | CPU, memoria, errores 5xx, latencia, disponibilidad, logs | Visibilidad para decidir |

`build-deploy` depende de `test`, `audit`, `security` y `sonar`: si cualquiera falla, no se despliega.

## 5. Toma de decisiones técnicas (completar por el equipo)

> Esta sección debe ser redactada por ustedes (sin IA). Ejemplos de preguntas:
> - ¿Qué panel les permitió detectar que algo andaba mal y qué harían al verlo (rollback, escalar, revisar logs)?
> - ¿Qué umbral de cobertura eligieron y por qué 70%?
> - ¿Qué severidades de Trivy bloquean y por qué esas?

## 6. Declaración de uso de IA

_(completar: herramienta usada, para qué —p. ej. generación de plantillas de configuración— y cómo lo validaron. Citar según https://bibliotecas.duoc.cl/ia)_

## 7. Conclusiones y reflexiones individuales

_(Cada integrante escribe la suya, sin IA.)_

### Integrante 1
### Integrante 2
