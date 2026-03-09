from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json
import os
import time

app = FastAPI()

RESULTS_FILE = "backend/api/results_2025_26.json"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "API running"}

@app.get("/predict/2025-26")
def predict_2025_26():
    if not os.path.exists(RESULTS_FILE):
        return {"error": "Run simulate_2025_26.py first"}
    with open(RESULTS_FILE) as f:
        return json.load(f)

# 🔴 LIVE STREAM
@app.get("/stream/2025-26")
def stream_predictions():
    def event_generator():
        last_mtime = 0

        while True:
            if os.path.exists(RESULTS_FILE):
                mtime = os.path.getmtime(RESULTS_FILE)
                if mtime != last_mtime:
                    last_mtime = mtime
                    with open(RESULTS_FILE) as f:
                        data = json.load(f)
                    yield f"data: {json.dumps(data)}\n\n"
            time.sleep(2)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )
