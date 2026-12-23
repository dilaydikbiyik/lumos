# Lumos: progress (handoff)

Updated: 2026-12-23. Overwritten each session; history is in `todo.md` -> "Session log".

## Current state

- `main` is synced with `origin/main` at `e31e49d` (clean mobile UI + wordmark fix).
- **Uncommitted production-readiness package** ready for review/commit:
  - **AI resilience (`backend/services/ai_service.py`):** Global wall-clock deadline (`AI_REQUEST_DEADLINE_SECONDS=25`, ContextVar-scoped), thread-safe per-provider & per-key-slot circuit-breaker cooldowns (quota/transient/auth), and pooled `httpx.Client` / `Anthropic` / `genai.Client` instances (`backend/tests/test_ai_resilience.py`).
  - **Commercial market data (`backend/services/market_data_providers.py`, `market_data.py`):** Licensed EODHD and Twelve Data adapters with US/BIST/XETRA/LSE/FX symbol normalization, pooled HTTP, automatic fallback to `yfinance` for unsupported/missing symbols, and `/health` `data_sources.commercial_market_data` indicator (`backend/tests/test_market_data_providers.py`).
  - **Native Push end-to-end (`backend/models/device_push_token.py`, `native_push_service.py`, `routers/push.py`, `frontend/src/utils/push.js`, `InstallHint.jsx`):** Alembic migration `a8d2f5c1e904`, `POST`/`DELETE /push/device-token`, pure PyJWT+httpx APNs HTTP/2 & FCM HTTP v1 delivery, dead-token retirement, unified web+native `/push/market-sweep`, account-deletion erasure, and Capacitor `@capacitor/push-notifications` registration (`backend/tests/test_native_push.py`).
  - **Deploy & CSP hardening:** Enforced `Content-Security-Policy` in `frontend/vercel.json`, added `httpx[http2]` to `backend/requirements.txt`, documented all new env vars in `.env.example` and `render.yaml`, updated `scripts/live_smoke.py`.
- **Full verification gate passed:** `ruff` clean, `pyright` **0 errors**, **1,410 passed / 1 skipped** pytest, `eslint` clean, **264 passed** vitest, Vite build clean, **19 Alembic migrations** green on empty DB.

## Next step

1. Commit and push these production-readiness changes (wait for user confirmation).
2. Owner-only dashboard/account actions before public launch: custom domain + Clerk Production instance, Render/Vercel env keys (`SENTRY_DSN`, `VAPID_*`, `CRON_SECRET`, `EODHD_API_KEY` or `TWELVEDATA_API_KEY`, `APNS_*`/`FCM_SERVICE_ACCOUNT_JSON`), cron-job.org market sweep, Apple Developer + Xcode/TestFlight + Play Console, and legal review (`docs/legal-review-brief.md`).
