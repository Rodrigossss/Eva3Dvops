# Demostración: el pipeline se detiene ante fallas críticas (IE6)

Hagan cada prueba en una rama `demo/...`, abran PR a `main` y capturen: (1) job en rojo, (2) mensaje del error, (3) `build-deploy` marcado como *skipped*.

## Prueba A – Vulnerabilidad crítica (Trivy)
1. `git checkout -b demo/vulnerabilidad`
2. Añadir a `app/requirements.txt` una dependencia con CVE conocido, por ejemplo `pyyaml==5.3` o `requests==2.19.0`.
3. `git commit -am "demo: dependencia vulnerable" && git push`
4. Resultado esperado: job **security** falla ⇒ **build-deploy** no se ejecuta.

## Prueba B – Cobertura baja (pytest)
1. `git checkout -b demo/cobertura`
2. Comentar o borrar tests en `tests/test_main.py` (cobertura < 70%).
3. Resultado esperado: job **test** falla.

## Prueba C – Incumplimiento de política (audit)
1. `git checkout -b demo/politica`
2. En `k8s/deployment.yaml` cambiar la imagen a `microservicio:latest` o borrar los `limits`.
3. Resultado esperado: job **audit** falla con el detalle en `audit-report.json`.

## Prueba D – Quality Gate (SonarCloud)
Introducir un bug evidente o un secreto hardcodeado en `app/main.py` ⇒ job **sonar** falla.

## Prueba E – Branch protection
Intentar `git push origin main` directo (debe ser rechazado) y mostrar el PR bloqueado por checks pendientes.

Luego de cada prueba, **revertan** la rama y muestran el pipeline en verde.
