# On-Hand Stock Analyzer

Asset allocation analysis web app for equities and bonds. Users upload brokerage app screenshots, the backend extracts holdings, enriches them with FMP market data, and GPT‑5 produces allocation insights.

## Repo layout

- `docs/architecture.md` – end-to-end system design, data flow, prompting strategy, and implementation notes.
- (future) `frontend/` – React/Vite app for upload, review, and visualization.
- (future) `backend/` – FastAPI (or similar) service coordinating OCR, data enrichment, and GPT‑5 analysis.

## Getting started

1. Read `docs/architecture.md` to understand requirements and integration points.
2. Follow the implementation checklist in that document when building the frontend and backend services.

## Keys & services

- Financial Modeling Prep (FMP) API – live and historical prices for stocks/bonds and FX.
- OpenAI GPT‑4.1 mini or GPT‑4o mini – reliable low-cost vision OCR for brokerage screenshots.
- OpenAI GPT‑5 – portfolio analysis narrative and recommendations.

Store secrets with `.env` / secret manager and never commit them.

## Next steps

1. Fill in the real OpenAI Vision + GPT‑5 prompt implementations in `backend/app/services/analyzer.py` and `backend/app/services/summary.py`.
2. Wire the analyzer to persistent storage and background workers (Celery/RQ) before moving beyond demo scale.
3. Harden auth, TLS, and audit logging prior to shipping to production.

## Deploying to Zeabur

Use the Dockerfiles under `backend/` and `frontend/` together with the checklist in `docs/deploy-zeabur.md` to publish both services on Zeabur. The backend exposes FastAPI via `uvicorn` and the frontend serves the built Vite bundle through `serve`, so connecting them only requires pointing `VITE_API_BASE_URL` at the Zeabur backend URL.

## Running locally

### Backend

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

Optional environment variables:

- `OPENAI_API_KEY` – enables GPT Vision + GPT‑5 integration (currently stubbed).
- `FMP_API_KEY` – fetches live quotes from Financial Modeling Prep.

### Frontend

```bash
cd frontend
npm run dev
```

Override API endpoint via `VITE_API_BASE_URL`. The dev server defaults to `http://localhost:8000`.
