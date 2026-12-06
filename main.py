import asyncio
import csv
import io
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from core.database import NetPulseDB
from core.monitor import get_default_targets, probe_all_targets, run_internet_speedtest

BASE_DIR = Path(__file__).resolve().parent
db = NetPulseDB()

monitor_state: Dict[str, Any] = {
    "auto_enabled": True,
    "interval_seconds": 10,
    "targets": get_default_targets(),
}
speedtest_lock = asyncio.Lock()


async def run_probe_cycle() -> list[Dict[str, Any]]:
    results = await asyncio.to_thread(probe_all_targets, monitor_state["targets"])
    saved = []
    for item in results:
        record = db.add_ping_log(
            target_key=item["key"],
            target_ip=item["ip"],
            latency_ms=item["latency_ms"],
            jitter_ms=item["jitter_ms"],
            packet_loss=item["packet_loss"],
            is_up=item["is_up"],
        )
        saved.append(record)
    return saved


async def background_monitor_loop() -> None:
    while True:
        if monitor_state["auto_enabled"]:
            try:
                await run_probe_cycle()
            except Exception:
                pass
        await asyncio.sleep(monitor_state["interval_seconds"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(background_monitor_loop())
    yield
    task.cancel()


app = FastAPI(title="NetPulse Dashboard", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class SettingsPayload(BaseModel):
    auto_enabled: bool
    interval_seconds: int


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/api/overview")
async def get_overview():
    latest = db.get_latest_by_target()
    history = {
        t["key"]: db.get_recent_pings(t["key"], limit=35)
        for t in monitor_state["targets"]
    }
    speed_tests = db.get_speed_tests(limit=15)
    return {
        "targets": monitor_state["targets"],
        "latest": latest,
        "history": history,
        "speed_tests": speed_tests,
        "settings": {
            "auto_enabled": monitor_state["auto_enabled"],
            "interval_seconds": monitor_state["interval_seconds"],
        },
    }


@app.post("/api/probe-now")
async def probe_now():
    records = await run_probe_cycle()
    return {"status": "ok", "results": records}


@app.post("/api/speedtest")
async def trigger_speedtest():
    if speedtest_lock.locked():
        raise HTTPException(status_code=429, detail="Speedtest already in progress")

    async with speedtest_lock:
        try:
            res = await asyncio.to_thread(run_internet_speedtest)
            saved = db.add_speed_test(
                download_mbps=res["download_mbps"],
                upload_mbps=res["upload_mbps"],
                ping_ms=res["ping_ms"],
                server_name=res["server_name"],
                isp=res["isp"],
            )
            return {"status": "ok", "result": saved}
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/settings")
async def update_settings(payload: SettingsPayload):
    monitor_state["auto_enabled"] = payload.auto_enabled
    monitor_state["interval_seconds"] = max(5, min(300, payload.interval_seconds))
    return {
        "status": "ok",
        "settings": {
            "auto_enabled": monitor_state["auto_enabled"],
            "interval_seconds": monitor_state["interval_seconds"],
        },
    }


@app.get("/api/export/{fmt}")
async def export_logs(fmt: str):
    targets = [t["key"] for t in monitor_state["targets"]]
    ping_rows = []
    for key in targets:
        ping_rows.extend(db.get_recent_pings(key, limit=500))
    ping_rows.sort(key=lambda r: r["id"])
    speed_rows = db.get_speed_tests(limit=200)

    if fmt == "json":
        payload = json.dumps(
            {"ping_logs": ping_rows, "speed_tests": speed_rows},
            ensure_ascii=False,
            indent=2,
        )
        return Response(
            content=payload,
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=netpulse_report.json"},
        )

    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["timestamp", "target_key", "target_ip", "latency_ms", "jitter_ms", "packet_loss", "is_up"])
        for r in ping_rows:
            writer.writerow([r["timestamp"], r["target_key"], r["target_ip"], r["latency_ms"], r["jitter_ms"], r["packet_loss"], r["is_up"]])
        csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
        return StreamingResponse(
            io.BytesIO(csv_bytes),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=netpulse_pings.csv"},
        )

    raise HTTPException(status_code=400, detail="Unsupported format")


@app.delete("/api/logs")
async def clear_logs():
    db.clear_all_logs()
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)