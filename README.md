# Premier League Title Predictor (2025/26)

A full-stack Premier League winner prediction app with an interactive web dashboard.

## ✅ Quick start (no extra installs)
Run this in the repo root:

```bash
python backend/api/serve.py
```

Then open:

- http://127.0.0.1:8000/dashboard

This launches a built-in Python server that provides:
- `/predict/2025-26` JSON predictions
- `/stream/2025-26` live SSE updates
- `/dashboard` interactive UI (chart + 3D-style globe + table)

## Model simulation
To regenerate predictions:

```bash
python backend/simulation/simulate_2025_26.py
```

It writes output to `backend/api/results_2025_26.json`.

## Optional FastAPI mode
If your environment already has FastAPI + Uvicorn installed:

```bash
uvicorn backend.api.main:app --reload
```

The same dashboard is available at `/dashboard`.
