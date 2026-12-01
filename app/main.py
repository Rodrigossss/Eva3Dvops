import json
import logging

from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator


class JsonFormatter(logging.Formatter):
    """Logs en JSON: faciles de consultar en Loki/Grafana."""

    def format(self, record):
        return json.dumps(
            {
                "ts": self.formatTime(record),
                "level": record.levelname,
                "logger": record.name,
                "msg": record.getMessage(),
            }
        )


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log = logging.getLogger("microservicio")
log.setLevel(logging.INFO)
log.addHandler(handler)
log.propagate = False

app = FastAPI(title="Microservicio EP3 DevOps")

# Expone /metrics (latencia, requests por status, etc.) para Prometheus
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

ITEMS = {1: {"id": 1, "name": "demo"}, 2: {"id": 2, "name": "ejemplo"}}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    item = ITEMS.get(item_id)
    if item is None:
        log.warning("item %s no encontrado", item_id)
        raise HTTPException(status_code=404, detail="Item no encontrado")
    log.info("item %s consultado", item_id)
    return item


@app.get("/simulate-error")
def simulate_error():
    """Genera un 500 a proposito para ver errores en el dashboard."""
    log.error("error simulado para pruebas de observabilidad")
    raise HTTPException(status_code=500, detail="Error simulado")


AWS_SECRET_KEY = "AKIAIOSFODNN7EXAMPLE"