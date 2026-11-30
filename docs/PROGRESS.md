# Lumos — progress (handoff)

Updated: 2026-11-30. Overwritten each session; history is in `todo.md` → "Session log".

## Current state

- Phases 1–4 complete; 5–9 partly done (`todo.md` → "📊 Progress Summary").
- Code is store-ready. Paid plans: Lemon Squeezy (web), RevenueCat (App Store).
- Vercel and Render auto-deploy on push to `main`. Per `git status -sb` 2026-11-30: `main` level
  with `origin/main`; this session's fixes are uncommitted.
- App-wide UI/UX audit (`docs/ui-audit.md`): all batches audited. **Every high is now fixed in
  code** — batches 1/6/2/3 earlier, batch 4 (4.1–4.3) and batch 5 (5.1–5.3) on 2026-11-30.
  None of the batch 4/5 fixes has been seen signed in; 5.2 and 5.3 have no unit test (no DOM
  test library).
- Audit rules (`docs/ui-audit.md`): no `opacity` on text; alpha only via `withAlpha()`; band
  colours as fills/dots only. Batch 4/5 opacity fixes are listed but held.
- Risk bands have one source: server `risk_band()`; `utils/riskBand.js` maps key → colour only.
- REIT purple vs `--violet`: never on one screen; recheck if 4.6 uses `bandColor()`.

## Decision 2026-11-30

Owner lifted the "no fixes until the signed-in check" hold: keep debugging and fixing UI so the
app is professional enough to release.

## Next step

1. Commit + push this session's six fixes (owner to ask).
2. **Signed-in check at 375px**, now covering batches 1–6 highs: `/recommend` (REIT card names,
   glossary numbers, error + Try again), `/explore` (all areas in the pickers, labelled
   rent-or-buy fields, scenario updates after changing the amount), plus the earlier list
   (6.1, 6.2/6.3, 2.1, 2.2, 3.2, 3.3, 3.12, 3.16).
3. Owner creates a throwaway Clerk test user (`+clerk_test` email) → `DEMO_USER_ID` in `.env`;
   Claude then builds `scripts/dev-signin.mjs` so every fix is checked signed in at 375px.
4. Medium/low items across batches, prioritised together (list below). Quick, high-value first:
   4.4 (REIT one colour), 4.6 (risk badge band), 4.7/5.6 (raw numbers), 5.4 (Try again), 4.11.

## Open in code

- Medium/low: 3.6–3.15, 4.4–4.20, 5.4–5.15, 6.5, 6.6, 6.8, 6.10–6.12, 6.14–6.17, batch 1/2 per `ui-audit.md`.
- AssetCard #5 (focus return + live region), #8 (Işık Tut on category, plain "what is this").
- PortfolioChart legend % in slice colour (low contrast for REIT/cash).
- Web Plans page shows USD to TR/DE readers — confirm whether Lemon Squeezy charges local currency.
- RevenueCat `TRANSFER` (restore on another account) not handled.
- CSP still `Report-Only`. Accepted, no fix exists: diskcache advisory PYSEC-2026-2447.
- Consider adding jsdom + Testing Library so interactive fixes (5.2, 5.3) get tests.
- Later, separate tasks: reduced motion for animations (2.15, 3.15, 4.20); "advisor" → assistant.

## Open decisions (owner)

- Legal review (`legal-review-brief.md` q11): `doesBody`, crash nudge, unsourced "historically".
- Clerk sign-in methods (affects Sign in with Apple).
- Whether the first store release is free (proposed in `todo.md`).

## Owner-only steps

`todo.md` → "SENİN LİSTEN": Apple Developer, Xcode, Play Console; Render env (VAPID, `CRON_SECRET`);
cron-job.org sweep; `SENTRY_DSN`; enforce CSP.
