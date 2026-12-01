"""Auditoria automatizada de cumplimiento. Sale con codigo 1 si hay incumplimientos."""
import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
violations = []


def check(cond, msg):
    if not cond:
        violations.append(msg)


# 1. Archivos obligatorios
for f in ["Dockerfile", "README.md", "sonar-project.properties", "k8s/deployment.yaml"]:
    check((ROOT / f).exists(), f"Falta archivo obligatorio: {f}")

# 2. Dockerfile: usuario no root
df = (ROOT / "Dockerfile").read_text()
check(re.search(r"^USER\s+(?!root)", df, re.M), "Dockerfile debe ejecutar como usuario no root")

# 3. Deployment: probes, limites, sin tag latest
dep = yaml.safe_load((ROOT / "k8s/deployment.yaml").read_text())
for c in dep["spec"]["template"]["spec"]["containers"]:
    check(c["image"].split(":")[-1] != "latest" and ":" in c["image"], f"{c['name']}: imagen sin tag fijo")
    check("readinessProbe" in c and "livenessProbe" in c, f"{c['name']}: faltan probes")
    check("limits" in c.get("resources", {}), f"{c['name']}: faltan limites de recursos")

# 4. Secretos hardcodeados en el codigo
pattern = re.compile(r"(password|secret|api[_-]?key|token)\s*=\s*['\"][^'\"]+['\"]", re.I)
for py in (ROOT / "app").rglob("*.py"):
    check(not pattern.search(py.read_text()), f"Posible secreto hardcodeado en {py.name}")

report = {"ok": not violations, "violations": violations}
(ROOT / "audit-report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
sys.exit(0 if report["ok"] else 1)
