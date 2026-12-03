# Lumos — progress (handoff)

Updated: 2026-12-04. Overwritten each session; history is in `todo.md` → "Session log".

## Current state

- Full-codebase audit, 5-wave finalization (`db5783a`), CI/Render fixes (`7b44074`, CI green),
  bug-hunting pass, and cybersecurity hardening pass are committed on `main` (`2ffb109`..`6c99cbb`).
- `./scripts/check.sh` green: `ruff` clean, **1,365 passed / 1 skipped** backend tests, `eslint`
  clean, **243 passed** frontend tests, Vite production build clean (0 warnings), all **18 Alembic
  migrations** apply cleanly to an empty database.
- **Bug-hunt & polish pass (`6f395f3`, `ebd781a`, `6c99cbb`):**
  - Fixed missing i18n keys (`common.retry` → `common.tryAgain`, added `common.error`) + permanent
    literal-key scan in `frontend/src/locales/locales.test.js`.
  - Live market & language reactivity wired across 18 data-fetching cards/pages, interactive
    calculators keyed on `market`, `FearCheckInPage` keyed by fear ID, `usePortfolio` request
    sequence guard, UTC date fix in `test_holdings.py`, and `AssetCard` live-region polish.
- **Cybersecurity hardening pass (`2ffb109`, `backend/tests/test_security_hardening.py`):**
  - Added pure-ASGI `MaxBodySizeMiddleware` (512 KB cap → HTTP 413) to prevent OOM/DoS floods.
  - Hardened `SecurityHeadersMiddleware` (`Permissions-Policy`, `X-Permitted-Cross-Domain-Policies`,
    and `Cache-Control: no-store` on authenticated API responses) and narrowed CORS to explicit
    methods and headers.
  - Enforced daily AI quota on `POST /chat/extract-profile` (closes unlimited-LLM-call bypass).
  - Capped Bearer JWT size (`<= 8192` bytes) before parsing in `verify_clerk.py`.
  - Added `MAX_HOLDINGS_PER_USER = 200` cap (`holdings.limitReached`) and rate limits across
    `holdings` mutations, `stocks`, `profile`, `coach`, `billing/me`, `users` mutations,
    `push/market-sweep`, and `admin` routes.
  - Enforced `https://` scheme checks on checkout redirect and billing portal links in `PlansPage.jsx`.

## Next step

1. Push `main` to `origin` when ready (Vercel and Render auto-deploy on push).
2. Verify live `/health` on Render (`lumos-api`) after deploy.
3. Flip `Content-Security-Policy-Report-Only` → `Content-Security-Policy` in `frontend/vercel.json`
   after confirming zero console violations on the live domain (remember to include custom domain +
   `clerk.<domain>` once configured).
4. Run `cd frontend && npm run build && npx cap sync` before testing native builds.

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
