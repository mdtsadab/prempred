from pathlib import Path
import json
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = BASE_DIR / "results_2025_26.json"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Premier League Predictor API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Premier League Predictor API running",
        "dashboard": "/dashboard",
        "results": "/predict/2025-26",
        "stream": "/stream/2025-26",
    }


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    dashboard_file = STATIC_DIR / "index.html"
    if not dashboard_file.exists():
        return "<h1>Dashboard not found</h1><p>Create backend/api/static/index.html first.</p>"
    return dashboard_file.read_text(encoding="utf-8")


@app.get("/predict/2025-26")
def predict_2025_26():
    if not RESULTS_FILE.exists():
        return {
            "error": "Results file missing",
            "hint": "Run backend/simulation/simulate_2025_26.py first",
        }
    return json.loads(RESULTS_FILE.read_text(encoding="utf-8"))


@app.get("/stream/2025-26")
def stream_predictions():
    def event_generator():
        last_mtime = 0.0

        while True:
            if RESULTS_FILE.exists():
                mtime = RESULTS_FILE.stat().st_mtime
                if mtime != last_mtime:
                    last_mtime = mtime
                    data = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
                    yield f"data: {json.dumps(data)}\n\n"
            time.sleep(2)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
