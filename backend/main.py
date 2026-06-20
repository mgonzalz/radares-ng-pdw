from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .models import Scenario, StartRequest
from .simulator import Simulator

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "data" / "scenarios"
EXPORTS = ROOT / "data" / "exports"
SCENARIOS.mkdir(parents=True, exist_ok=True)
simulator = Simulator(EXPORTS)
app = FastAPI(title="NG-PDW Simulator", version="1.0.0")


def scenario_path(scenario_id: str) -> Path:
    if not re.fullmatch(r"[a-zA-Z0-9-]+", scenario_id):
        raise HTTPException(400, "Identificador no válido")
    return SCENARIOS / f"{scenario_id}.json"


@app.get("/api/health")
def health(): return {"ok": True}


@app.get("/api/scenarios")
def list_scenarios():
    result = []
    for path in sorted(SCENARIOS.glob("*.json")):
        try: result.append(json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, OSError): pass
    return result


@app.post("/api/scenarios")
def save_scenario(scenario: Scenario):
    if simulator.running:
        raise HTTPException(409, "No se pueden modificar escenarios durante la simulación")
    scenario.id = scenario.id or str(uuid.uuid4())
    scenario_path(scenario.id).write_text(scenario.model_dump_json(indent=2), encoding="utf-8")
    return scenario


@app.delete("/api/scenarios/{scenario_id}")
def delete_scenario(scenario_id: str):
    if simulator.running: raise HTTPException(409, "Simulación en curso")
    path = scenario_path(scenario_id)
    if not path.exists(): raise HTTPException(404, "Escenario no encontrado")
    path.unlink()
    return {"ok": True}


@app.post("/api/scenarios/import")
async def import_scenario(file: UploadFile):
    if simulator.running: raise HTTPException(409, "Simulación en curso")
    try: scenario = Scenario.model_validate_json(await file.read())
    except Exception as exc: raise HTTPException(422, f"JSON de escenario no válido: {exc}") from exc
    scenario.id = str(uuid.uuid4())
    return save_scenario(scenario)


@app.get("/api/scenarios/{scenario_id}/export")
def export_scenario(scenario_id: str):
    path = scenario_path(scenario_id)
    if not path.exists(): raise HTTPException(404, "Escenario no encontrado")
    return FileResponse(path, media_type="application/json", filename=path.name)


@app.post("/api/simulation/start")
async def start(req: StartRequest):
    try: await simulator.start(req.scenario, req.speed, req.seed)
    except (RuntimeError, ValueError) as exc: raise HTTPException(409, str(exc)) from exc
    return simulator.status()


@app.post("/api/simulation/stop")
async def stop():
    await simulator.stop()
    return simulator.status()


@app.get("/api/simulation/status")
def status(): return simulator.status()


@app.get("/api/simulation/recent")
def recent(limit: int = 200): return list(simulator.latest)[-min(limit, 1000):]


@app.get("/api/exports/{filename}")
def download(filename: str):
    if Path(filename).name != filename: raise HTTPException(400, "Nombre no válido")
    path = EXPORTS / filename
    if not path.exists(): raise HTTPException(404, "Exportación no encontrada")
    return FileResponse(path, media_type="text/csv", filename=filename)


@app.websocket("/ws/pdws")
async def pdw_stream(ws: WebSocket):
    await ws.accept()
    queue = simulator.subscribe()
    try:
        await ws.send_json({"type": "status", "status": simulator.status()})
        while True: await ws.send_json(await queue.get())
    except WebSocketDisconnect: pass
    finally: simulator.unsubscribe(queue)


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")

