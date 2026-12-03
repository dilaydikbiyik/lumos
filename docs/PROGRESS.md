# Lumos — progress (handoff)

Updated: 2026-12-03. Overwritten each session; history is in `todo.md` → "Session log".

## Current state

- Full-codebase audit and 5-wave finalization pass committed on `main` (ahead of `origin/main` by 1
  commit; not pushed yet).
- `./scripts/check.sh` green: `ruff` clean, **1,360 passed / 1 skipped** backend tests, `eslint`
  clean, **242 passed** frontend tests, Vite production build clean (0 warnings), all **18 Alembic
  migrations** (including idempotent `f4a9c2e8b103` query indexes) apply to an empty database.
- **Wave 1 (Backend security, billing & store compliance):** Web Push SSRF host allowlist,
  subscription cap & rate limits; billing rejects sandbox/test-mode webhooks in production unless
  `ALLOW_SANDBOX_BILLING=true`, handles RevenueCat `TRANSFER` + `CANCELLATION` edge cases, refreshes
  expiring Lemon Squeezy portal URLs lazily in `/billing/me`, locks user rows with `.with_for_update()`;
  `DELETE /users/me` skips remote cancel when already scheduled and offloads Clerk delete to thread;
  Clerk JWKS per-loop lock + parsed `PyJWKSet` cache + stale fallback; `SecurityHeadersMiddleware`,
  `/docs` disabled in production, `/health` returns 503 when DB is down, Sentry wired into
  `UnhandledErrorMiddleware`, zero untranslated `HTTPException` literals, Postgres pool pre-ping/recycle.
- **Wave 2 (Backend math, AI & data integrity):** Fixed `rent_vs_buy` `down_payment_includes_costs`
  clipping, `GET /profile` missing `monthly_contribution`, `set_market()` budget rounding to 0,
  `HoldingUpdate` null/currency/ticker validation, `practice` weight sum validation, `coach` FOMO
  branch, EVDS/Bundesbank cooldowns, `fx_service` non-finite filter, `cache_store` `ttl=0`/NaN,
  Anthropic timeout + failover, `backtest`/`goal_planner`/`budget_split`/`health_score` edge cases.
- **Wave 3–4 (Frontend core & UI/UX audit polish):** Zero `opacity` on text across all components
  and pages; zero mismatched hex fallbacks; 48px touch targets; `DisclaimerGate` in `ProtectedRoute`;
  `<Suspense>` around lazy `/privacy`/`/terms`; reassuring offline-aware `ErrorBoundary`; `shortDate`
  UTC fix; Android RevenueCat key + `resetPurchases()` on sign-out; market/lang-scoped portfolio cache;
  fixed TR Rent-vs-Buy currency leak & editable saved income/outgoings; `HoldingsPage`/`PlansPage`
  error recovery & localized `parseAmount`; `IsikTut` viewport clamp + Escape; `DailyTip`/
  `HeadlineEducation` accessible buttons; `PortfolioChart`/`DriftCard` readable `%`; `AssetCharacter`/
  `WhatIfAssistant`/`FutureScenarios`/`ReitCard` show asset names; `sw.js` safe navigation & `waitUntil`.
- **Wave 5 (DevOps, packaging & docs):** Non-root Docker user, fixed `.dockerignore`, synced
  `.env.example` files, portable `pyrightconfig.json`, `vite.config.js` Clerk key check, Android
  `allowBackup="false"` & `minifyEnabled true`, aligned `#0A0B12` splash/theme, deleted unused
  template files (`App.css`, `src/assets/*`, dead `schemas/risk_score.py`), updated `risk_register.md`,
  `packaging.md`, and `ui-audit.md`.

## Next step

1. Push `main` when ready (Vercel and Render auto-deploy on push).
2. Run `cd frontend && npm run build && npx cap sync` before testing native builds.
3. Optional: install `@clerk/localizations` (`ui-audit` 1.6) so Clerk's sign-in UI localises to TR/DE.
4. Create a throwaway Clerk test user (`+clerk_test`) for a live signed-in 375px visual walkthrough.

## Open decisions (owner)

- Legal review (`docs/legal-review-brief.md` q11): `disclaimerModal.doesBody`, `fx.highMsg`,
  `plans.sameAdvice`, and `index.html` meta wording (`ui-audit` 1.18).
- Confirm Clerk uses email **code** (OTP) rather than magic links for native store builds (`ui-audit` 1.8).
- Confirm whether Lemon Squeezy web checkout displays local currency for TR/DE readers.
- Whether the first store release ships free.

## Owner-only steps

`todo.md` → "SENİN LİSTEN": custom domain, Clerk production instance + `capacitor://localhost` origin,
Apple Developer + Xcode (`npx cap add ios`), Google Play Console, Render env (`VAPID_*`, `CRON_SECRET`,
`SENTRY_DSN`, billing keys), cron-job.org market sweep, enforce CSP in `vercel.json`.
