# Lumos — progress (handoff)

Updated: 2026-11-30. Overwritten each session; history is in `todo.md` → "Session log".

## Current state

- Phases 1–4 complete; 5–9 partly done (`todo.md` → "📊 Progress Summary").
- Code is store-ready. Paid plans: Lemon Squeezy (web), RevenueCat (App Store).
- Vercel and Render auto-deploy on push to `main`. Per `git status -sb` 2026-11-30: `main` level
  with `origin/main` at `7fc62f0`; 4.8, 4.10, 4.13 committed locally on top, not yet pushed.
  `scripts/check.sh` green (1347 backend, 242 frontend).
- App-wide UI/UX audit (`docs/ui-audit.md`): every high fixed in code. Mediums fixed
  2026-11-30: 4.4, 4.6, 4.7 (Practice mover only), 4.8, 4.10, 4.11, 4.13, 5.4, 5.6. None of the
  batch 4/5 fixes has been seen signed in.
- 4.10 changed data flow: RecommendPage now fetches fund/gold/crypto facts (`REFERENCE_FACTS`)
  and passes `data` to `ReferenceFacts`, which no longer fetches. Reason: `Section` mounts
  children only when opened, so cards could not report failures before the tap.
- Audit rules (`docs/ui-audit.md`): no `opacity` on text; alpha only via `withAlpha()`; band
  colours as fills/dots only; percents only through `percent()`/`signedPercent()` (strings
  carry no literal `%`).
- Risk bands have one source: server `risk_band()` (+ `risk_band_label` in `allocation_logic`);
  `utils/riskBand.js` maps key → colour only.
- REIT purple vs `--violet`: never on one screen — why the /recommend badge has no band colour.

## Decision 2026-11-30

Owner lifted the "no fixes until the signed-in check" hold: keep debugging and fixing UI so the
app is professional enough to release.

## Next step

1. Push the 4.8/4.10/4.13 commit (owner to ask).
2. **Signed-in check at 375px** for batches 1–6 highs and today's mediums: `/recommend` (badge
   band name, REIT card colour, "What you hold" count, FutureScenarios row wrap), `/explore`
   (Try again, % in rent-or-buy), `/stocks` Try again, Practice mover name.
3. Owner creates a throwaway Clerk test user (`+clerk_test` email) → `DEMO_USER_ID` in `.env`;
   Claude then builds `scripts/dev-signin.mjs` so every fix is checked signed in at 375px.
4. Remaining mediums, quick ones first: 4.12 (Işık Tut on `/stocks` labels), 5.5 (say income is
   saved), 5.9 (hide empty US Background), 4.7 rest (AssetCharacter, what-if tickers → names).

## Open in code

- Medium/low: 3.6–3.15, 4.5, 4.7 (rest), 4.9, 4.12, 4.14–4.20, 5.5, 5.7–5.15, 6.5, 6.6, 6.8,
  6.10–6.12, 6.14–6.17, batch 1/2 per `ui-audit.md`.
- WhatIfAssistant still uses `opacity` on text (audit rule) — not yet logged as its own item.
- AssetCard #5 (focus return + live region), #8 (Işık Tut on category, plain "what is this").
- PortfolioChart legend % in slice colour (low contrast for REIT/cash).
- Web Plans page shows USD to TR/DE readers — confirm whether Lemon Squeezy charges local currency.
- RevenueCat `TRANSFER` (restore on another account) not handled.
- CSP still `Report-Only`. Accepted, no fix exists: diskcache advisory PYSEC-2026-2447.
- Consider jsdom + Testing Library so interactive fixes (5.2, 5.3, Try again buttons) get tests.
- Later, separate tasks: reduced motion for animations (2.15, 3.15, 4.20); "advisor" → assistant.

## Open decisions (owner)

- Legal review (`legal-review-brief.md` q11): `doesBody`, crash nudge, unsourced "historically".
- Clerk sign-in methods (affects Sign in with Apple).
- Whether the first store release is free (proposed in `todo.md`).

## Owner-only steps

`todo.md` → "SENİN LİSTEN": Apple Developer, Xcode, Play Console; Render env (VAPID, `CRON_SECRET`);
cron-job.org sweep; `SENTRY_DSN`; enforce CSP.
