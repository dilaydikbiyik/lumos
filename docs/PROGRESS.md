# Lumos: progress (handoff)

Updated: 2026-12-22. Overwritten each session; history is in `todo.md` -> "Session log".

## Current state

- Local `main` is **5 commits ahead of `origin/main`** (clean working tree, not yet pushed):
  1. `fix(backend): harden portfolio calculations, market data, and static typing` (rolling-window target weights, Eurostat `YYYY-Qn`, `GBp`/`GBX` scaling, `rent_vs_buy`/`property_vs_portfolio` parity, `what_if` crash fix, tier-aware `ai_service`, Pyright/Pyrefly cleanup).
  2. `fix(security): harden auth, quotas, error reporting, webhooks, and CI checks` (multi-origin CORS + Clerk `iss`/`azp`, single-unit `/recommend` quota, 24K chat cap, chunked 413, anonymous PII-scrubbed `/client-errors` at 5/min IP limit, billing/RSS/Web Push hardening, Alembic `cache_entries` guard, CI `pyright`).
  3. `refactor(design): standardize SVG Icon system and polish frontend copy` (zero-dependency `Icon.jsx` with 36 SVG icons + `CountryBadge`, all UI/locale pictorial emojis removed, TR/EN/DE editorial polish).
  4. `fix(frontend): align responsive layout, state guards, chart chunks, and no-emoji tests` (375px vs desktop alignment/spacing, `parseAmount` fraction fix, `charts` Vite chunk, `noEmoji.test.js`).
  5. `docs(editorial): polish backend copy, AI prompts, README, and add global master plan` (zero-emoji/em-dash cleanup across `i18n.py`, `markets/`, `content/`, `prompts/`, `README.md`; added `docs/LUMOS_GLOBAL_MASTER_PLAN.md`).
- **Full verification gate (`./scripts/check.sh`) passed:** `git diff --check` clean, `ruff` clean, **1,390 passed / 1 skipped** pytest, `eslint` clean (0 warnings), **263 passed** (27 files) vitest, Vite build clean, **18 Alembic migrations** green on empty DB.

## Next step

1. Push `main` when ready to deploy and confirm GitHub Actions CI (`pyright` + full suite) passes.
2. Live signed-in mobile walkthrough at 375px across TR/EN/DE + TR/US/DE switches and console CSP check.
3. Flip `Content-Security-Policy-Report-Only` -> `Content-Security-Policy` in `frontend/vercel.json` once verified clean on the custom/production domain.
4. Begin Phase 2/3 from `docs/LUMOS_GLOBAL_MASTER_PLAN.md`: AI infrastructure hardening (`ai_service.py` client pooling, provider/key cooldown, global deadline, SSE) and `Liabilities`/Net Worth + Progressive Disclosure (`experience_level`).

## Open decisions (owner)

- Legal review (`docs/legal-review-brief.md` q11 + US SEC / UK FCA / EU MiFID II boundaries for global analytical tiers).
- Confirm Clerk uses email **code** (OTP) rather than magic links for native store builds (`ui-audit` 1.8).
- Confirm native push (APNs/FCM) scope for store v1 vs. deferring to Phase 4.
- Commercial market-data provider selection to replace `yfinance` before paid global launch.

## Owner-only steps

`todo.md` -> "SENİN LİSTEN": custom domain, Clerk production instance + `capacitor://localhost` origin, Apple Developer + Xcode (`npx cap add ios`), Google Play Console, Render env (`VAPID_*`, `CRON_SECRET`, `SENTRY_DSN`, billing keys, `ALLOWED_ORIGINS`), cron-job.org market sweep, enforce CSP in `vercel.json`.
