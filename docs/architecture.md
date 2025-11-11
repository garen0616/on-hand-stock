# Architecture & Implementation Plan

## Goals

1. Allow authenticated users to upload brokerage / bond screenshots from mobile apps.
2. Extract structured holdings (symbol, name, quantity, cost basis, currency).
3. Fetch latest price/FX data (FMP) and compute market value, P/L, allocation, and optional risk metrics.
4. Generate natural-language insights and allocation advice via GPT‑5.
5. Persist audit trail, support re-analysis, and keep cost predictable.

---

## High-level design

```
┌────────┐    upload    ┌────────────┐   async job   ┌───────────┐   GPT-5 summary   ┌───────────┐
│Frontend│ ───────────► │ Upload API │ ─────────────►│ Extractor │ ────────────────► │ Analyzer  │
└────────┘  status/ws   └────────────┘    queue       └───────────┘   FMP data lookups└───────────┘
         ▲                                                   │                 │            │
         │              query results                         ▼                 ▼            ▼
         └──────────────────────────────────────► PostgreSQL / Object storage ◄───────────┘
```

- Frontend: React + Vite + Tailwind (or Chakra). Auth via Supabase/Auth0 later.
- Backend: FastAPI (Python) with async endpoints, Celery/RQ for background processing, Redis as broker.
- Storage: S3-compatible bucket for original screenshots; PostgreSQL for users, uploads, holdings, analyses.
- External services:
  - OpenAI GPT‑4.1 mini / GPT‑4o mini (Vision) for OCR and structured extraction.
  - OpenAI GPT‑5 for advice generation.
  - Financial Modeling Prep (FMP) API for quotes, bond pricing, FX.

---

## Data model (PostgreSQL)

| Table | Key fields | Notes |
|-------|------------|-------|
| `users` | `id`, `email`, `risk_profile` | Extendable with auth provider metadata. |
| `uploads` | `id`, `user_id`, `status`, `image_url`, `processing_log` | Status enums (`pending`, `processing`, `needs_review`, `completed`, `failed`). |
| `holdings` | `id`, `upload_id`, `symbol`, `name`, `asset_type`, `qty`, `cost`, `currency`, `confidence` | Store extraction confidence for manual review. |
| `market_data` | `id`, `symbol`, `price`, `as_of`, `currency`, `source` | Cached per day; TTL to minimize FMP calls. |
| `analyses` | `id`, `upload_id`, `summary`, `allocation_json`, `recommendations` | `summary` is GPT‑5 text, `allocation_json` machine-readable metrics. |

---

## Backend flow

1. **Upload**: Frontend requests presigned URL (`POST /uploads`). FastAPI writes record with `pending` status.
2. **Processing job**:
   - Download screenshot from object storage.
   - (Optional) Preprocess with OpenCV (denoise, crop).
   - Call GPT‑4.1 mini Vision with structured prompt (see below). Validate JSON schema.
   - Persist holdings; mark `needs_review` if confidence < threshold or parse error.
   - Fetch price + FX via FMP; compute `market_value = qty * price_converted`.
   - Build allocation summary (per asset, sector, asset class) and stats (total cost, total MV, P/L).
   - Call GPT‑5 with system prompt containing user risk profile, holdings table, metrics. Store summary text + suggestions.
   - Update upload status to `completed` and emit WebSocket event so frontend refreshes.
3. **Result API (`GET /uploads/{id}`)** returns holdings, calculations, and GPT advice.

### Prompting strategy

- **Vision extraction**: Provide JSON schema:
  ```jsonc
  {
    "holdings": [
      {
        "symbol": "TSM",
        "name": "Taiwan Semiconductor",
        "asset_type": "stock|bond|fund",
        "quantity": 120.5,
        "cost_basis": 12345.67,
        "currency": "TWD",
        "confidence": 0.94,
        "notes": "String"
      }
    ],
    "cash_positions": [...],
    "warnings": ["text"]
  }
  ```
  - Set `max_output_tokens` conservatively, require `json_schema` mode to reduce hallucinations.
  - For stubborn layouts, break screenshot into sections (e.g., multi-pass cropping).

- **GPT‑5 analysis**: Provide structured analytics payload:
  ```jsonc
  {
    "totals": {"cost": ..., "market_value": ..., "pnl": ...},
    "allocations": [
      {"symbol":"TSM","allocation_pct":32.5,"pnl_pct":12.3,"asset_type":"stock","sector":"Tech"}
    ],
    "risk_profile": "balanced",
    "insights": {...}
  }
  ```
  - Prompt GPT to: highlight concentration risks, FX exposure, gain/loss drivers, rebalance suggestions.

---

## Frontend flow

1. **Upload page**:
   - Drag/drop area (accepts PNG/JPG, max size).
   - Shows OCR instructions and privacy notice.
   - After upload, call `POST /uploads` to get presigned URL + upload ID.
   - Use `PUT` to upload to S3, then notify backend `POST /uploads/{id}/complete`.
2. **Status & results**:
   - Poll or subscribe via WebSocket for job status changes.
   - Display holdings table with editable fields for low-confidence entries.
   - Charts: donut (allocation), bar (P/L), time of last price update.
   - Allow user to request re-run after manual edits.

---

## External integrations

- **OpenAI**: Use separate API keys/scopes for vision vs GPT‑5. Wrap with retry + timeout. Log token usage.
- **FMP**: Use `/quote-short`, `/bond-price`, `/fx` endpoints. Cache responses by symbol/date using Redis.
- **Object storage**: MinIO/S3; enforce lifecycle rules to purge old screenshots (privacy).

---

## Security & compliance

- Encrypt uploads at rest and purge raw images after extraction (configurable retention).
- Sign JWT sessions; enforce RBAC per user.
- Rate-limit upload endpoints to prevent abuse.
- Keep full prompt/response logs only with consent; otherwise store hashed references.

---

## Implementation checklist

1. Scaffold FastAPI app with routes: `/auth/*`, `/uploads`, `/uploads/{id}`, `/ws`.
2. Add Celery worker, Redis config, and job definitions (`process_upload`).
3. Integrate S3 client and presigned URL helpers.
4. Implement OpenAI vision client with schema validation + retry.
5. Add FMP client + caching layer.
6. Build analytics module: allocation, FX conversion, summary metrics.
7. Integrate GPT‑5 summarizer with deterministic template.
8. Scaffold React frontend (Vite, React Query, Tailwind) with upload + status pages.
9. Add integration tests: mocked OpenAI + FMP, verifying pipeline output.
10. Deploy via Docker Compose (dev) and containerized services (prod) on preferred cloud (AWS/GCP).

---

## Future enhancements

- Multi-language UI (zhtw/en).
- Direct broker API integrations (Fugle/Sinopac) to skip OCR.
- Notifications (email/push) when allocation drifts beyond thresholds.
- Portfolio backtesting / scenario analysis using historical data.

