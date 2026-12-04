# Lumos — progress (handoff)

Updated: 2026-12-04. Overwritten each session; history is in `todo.md` → "Session log".

## Current state

- CI run `47227316494` (`14d6bc1`) is **green** across Backend, Docker (non-root boot smoke), and
  Frontend. Live Render API (`lumos-api-yowm.onrender.com/health`) returns **HTTP 200**: `status: ok`,
  `db: ok` (`postgresql`), `ai: ok`, `tcmb_evds: true`, `fred: true`, `has_admin: true`,
  `durable_cache: true`, `push: false` (awaiting `VAPID_*` keys in Render).
- **Latest local commits (ahead of `origin/main`, ready to push):**
  - `a26a9a7` — `@clerk/localizations` lazy per-language Clerk UI translations (`tr-TR`, `de-DE`,
    `en-US`) via `clerkLocale.js` + `LocalizedClerkProvider.jsx` + `main.jsx` (`ui-audit` 1.6),
    with unit tests.
  - Post-login UX flow & screen-placement refactor ("1 tab = 1 question"):
    - Distraction-free 3-step onboarding tunnel: `AppNav` hidden on `/path`, `/fear-check-in`, and
      first-time `/profile` quiz until `risk_score != null` (plus `lumos:profile-saved` reveal event);
      `FeedbackButton` hidden on `/path` and `/fear-check-in`.
    - Replaced speech-bubble `chat` nav icon with a person `profile` icon in `navItems.js` + `AppNav.jsx`.
    - `ProfilePage.jsx`: path-aware post-quiz primary CTA (`real_estate` → `/explore`, others →
      `/recommend`), synced `PathSwitcher`, plus `BeginnerGuide` and collapsible `Glossary`.
    - `DashboardPage.jsx` vs `RecommendPage.jsx`: removed duplicate `PortfolioChart`, `DriftCard`,
      `BudgetSplit`, `GoalPlanner`, and `ProgressiveDetails` from Home; alternated `DailyTip` /
      `HeadlineEducation` by day; moved `BudgetSplit` to Plan overview and `GoalPlanner` to Plan's
      "Test it" layer; cleaned 3 dead dashboard keys across `en.json`/`tr.json`/`de.json`.
    - `StocksPage.jsx`: added 48px `← Back` button (`navigate(-1)` or `/recommend` fallback).
- **Full verification gate (`./scripts/check.sh`) passed:** `ruff` clean, **1,365 passed / 1 skipped**
  pytest, `eslint` clean, **248 passed** (25 test files) vitest, Vite build clean, all **18 Alembic
  migrations** green on empty DB.

## Next step

1. Push `main` (`git push`) when ready to deploy the latest commits.
2. Live signed-in mobile walkthrough at 375px across `/`, `/path`, `/fear-check-in`, `/profile`,
   `/dashboard`, `/recommend`, `/explore`, `/holdings`, `/stocks`, `/plans` (checking TR/EN/DE +
   TR/US/DE switches and browser console for zero CSP violations).
3. Flip `Content-Security-Policy-Report-Only` → `Content-Security-Policy` in `frontend/vercel.json`
   once verified clean on the live domain.
4. Run `cd frontend && npm run build && npx cap sync` before native iOS/Android testing.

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
