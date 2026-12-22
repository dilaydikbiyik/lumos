# Lumos: progress (handoff)

Updated: 2026-12-22. Overwritten each session; history is in `todo.md` -> "Session log".

## Current state

- `main` is synced with `origin/main` at `40602fa` (CI run `#51160476620` green across Docker, Frontend, Backend, and `pyright`).
- **18 uncommitted frontend files** ready for review/commit (UI polish + missing `guide.steps.1..5.tip` fix):
  - **Missing i18n keys fixed:** Added country-neutral `guide.steps.1..5.tip` in `tr.json`, `en.json`, `de.json`; guarded tip rendering with `i18n.exists(...)` in `BeginnerGuide.jsx`; added regression test in `locales.test.js`.
  - **Mobile header & nav bleed-through fixed:** `.navbar` (`var(--bg)`) and `.bottom-nav` (`#0C0E18`) are now 100% opaque with clean edge shadows; `.lumos-brand` roaming firefly dots and top offset are scoped to `hero={true}` so the compact header wordmark aligns cleanly with the pickers and avatar.
  - **Visual & layout cleanup:** Replaced muddy black card shadows with crisp subtle elevation (`--shadow`), tightened card radii (`16px`/`10px`), removed double mobile bottom void (`.page-content`), converted `BeginnerGuide` 5-step row into an equal-width 5-column segmented bar without loud amber outer border, added styled `.header-select` dropdowns, standardized all accordion chevrons (`Section`, `BeginnerGuide`, `RecommendPage`, `HomeRoutes`, `PurchaseChecks`, `NewsDigest`) onto `Icon` (`chevronDown`), and replaced dashed wireframe boxes (`PathInvitation`, `RealEstatePathNotice`, `PracticeMode`, `ExplorePage`) with elevated cards.
- **Full verification gate (`./scripts/check.sh`) passed:** `git diff --check` clean, `ruff` clean, **1,390 passed / 1 skipped** pytest, `eslint` clean, **264 passed** (27 files) vitest, Vite build clean, **18 Alembic migrations** green.

## Next step

1. Review the 18 uncommitted frontend changes, commit, and push to deploy on Vercel.
2. Re-check `/profile`, `/dashboard`, `/holdings`, and `/recommend` on mobile Safari after deploy.
3. Flip `Content-Security-Policy-Report-Only` -> `Content-Security-Policy` in `frontend/vercel.json` once verified clean on production.
4. Start Phase 2/3 from `docs/LUMOS_GLOBAL_MASTER_PLAN.md`: AI infrastructure hardening (`ai_service.py` client pooling, cooldown, global deadline, SSE) and `Liabilities`/Net Worth + Progressive Disclosure.

## Open decisions (owner)

- Legal review (`docs/legal-review-brief.md` q11 + US SEC / UK FCA / EU MiFID II boundaries for global analytical tiers).
- Confirm Clerk uses email **code** (OTP) rather than magic links for native store builds.
- Confirm native push (APNs/FCM) scope for store v1 vs. deferring to Phase 4.
- Commercial market-data provider selection to replace `yfinance` before paid global launch.

## Owner-only steps

`todo.md` -> "SENİN LİSTEN": custom domain, Clerk production instance + `capacitor://localhost` origin, Apple Developer + Xcode (`npx cap add ios`), Google Play Console, Render env (`VAPID_*`, `CRON_SECRET`, `SENTRY_DSN`, billing keys, `ALLOWED_ORIGINS`), cron-job.org market sweep, enforce CSP in `vercel.json`.
