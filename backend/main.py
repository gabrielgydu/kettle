from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

import kettle
import scheduler
import booster

app = FastAPI(title="Kettle Controller")


@app.on_event("startup")
def startup_discover():
    kettle.ensure_reachable()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


class HeatRequest(BaseModel):
    target_temp: int = 75
    boost: bool = False


class ScheduleRequest(BaseModel):
    target_temp: int = 75
    time: str  # "HH:MM"
    tomorrow: bool = False
    boost: bool = False


@app.get("/status")
def get_status():
    data = kettle.status()
    data["boost_phase"] = booster.controller.phase
    data["boost_target"] = booster.controller.target
    return data


@app.post("/heat")
def heat(req: HeatRequest):
    if req.boost:
        return booster.controller.start(req.target_temp)
    return kettle.heat_to(req.target_temp)


@app.post("/schedule")
def create_schedule(req: ScheduleRequest):
    return scheduler.schedule(req.target_temp, req.time, req.tomorrow, req.boost)


@app.get("/schedule")
def get_schedule():
    return scheduler.get_schedule()


@app.post("/stop")
def stop():
    booster.controller.cancel()
    return kettle.stop()


@app.delete("/schedule")
def delete_schedule():
    return scheduler.cancel()


# --- SPA static files (must be last) ---
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="spa")
