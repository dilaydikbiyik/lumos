# Lumos Global Master Plan

*Reference product, architecture, and AI roadmap for evolving Lumos from a beginner investment guide into a global AI-assisted personal finance and investment analysis platform.*

- **Status:** Active reference plan built incrementally on the existing FastAPI + React/Vite/Capacitor codebase (no rewrite).
- **Last updated:** 2026-12-22
- **Product filter:** Clarity without dumbing down; depth without intimidation. Never invent numbers; compute and explain, never issue regulated buy/sell advice.

---

## 1. Global Product Vision and Positioning

**Positioning:** *Your Financial World, Intelligently Connected.*

> TradingView shows the market. Empower shows your net worth. **Lumos connects both: it calculates how markets, currencies, inflation, property, and debt affect your financial outlook using deterministic engines and AI explanation.**

### Target Audience Strategy
- **Initial global beachhead:** Modern DIY investors (ages 22–45) who hold stocks, ETFs, funds, crypto, or property across multiple brokers and want a single factual view of net worth, risk, real returns, and scenario outcomes without paying 1% AUM for an advisor.
- **Preserved beginner foundation:** Lumos's plain-language, low-anxiety core (`FearCheckIn`, inline glossary, real vs. nominal transparency, behavioral coaching) stays as the default entry experience. That separates Lumos from intimidating terminals (Koyfin, TradingView) and static aggregators (Empower, Monarch).
- **Target markets (sequenced):**
  1. **US** (pack exists: `backend/markets/us.py`), primary English-first global benchmark.
  2. **UK (`GB`)**, next Market Pack (English language, ISA/GIA/pension/stamp-duty rules, GBP, FTSE/UCITS ETFs).
  3. **Europe (`DE` exists, then broader Eurozone)**, EUR multi-currency wealth and UCITS ETFs.
  4. **Türkiye (`TR` exists)**, reference high-inflation market proving real-return and FX rigor.
  5. **Singapore (`SG`, later phase)**, international multi-currency wealth hub.

---

## 2. Product Architecture: Four Core Pillars

Lumos organizes features into four pillars, with AI acting as a cross-cutting analysis and explanation layer rather than a standalone chat widget:

| Pillar | Scope | Core Existing Modules | Key Global Additions |
|---|---|---|---|
| **01 Invest** | Stocks, ETFs, funds, crypto, allocation, drift, backtesting, risk/correlation, technical and fundamental research | `portfolio_engine.py`, `backtest.py`, `drift.py`, `stock_explorer.py`, `asset_classes.py`, `role_alternatives.py` | Licensed market data provider, correlation matrix, Sharpe/Sortino/Beta, benchmark and FX return attribution, `lightweight-charts`, multi-portfolio, dividend/cost-basis tracking |
| **02 Wealth** | Total Net Worth, multi-currency holdings, real estate, liabilities/debt, wealth history | `routers/holdings.py`, `holdings_valuation.py`, `portfolio_history.py`, `fx_service.py`, `fx_history.py`, `debt_check.py` | First-class **`Liabilities` table** (mortgages, loans, credit lines), true **Net Worth = Assets − Liabilities** timeline, CSV/broker import followed by SnapTrade/Plaid/Open Banking sync |
| **03 Plan** | Financial goals, retirement/FIRE, projections, inflation/purchasing power, real-estate vs. market decisions, cross-pillar What-If | `goal_planner.py`, `projection.py`, `rent_vs_buy.py`, `property_vs_portfolio.py`, `budget_split.py`, `what_if.py` | **Real-portfolio cross-pillar What-If** (for example, selling 20% of holdings for a home down payment), retirement/FIRE and Monte Carlo engine, multi-goal timeline |
| **04 Intelligence** | Context-aware AI orchestrator calling deterministic engines, explaining trade-offs, surfacing weekly insights and behavioral guardrails | `ai_service.py`, `chat_context.py`, `explainer.py`, `explanation_check.py`, `forecast_language.py`, `behavior_coach.py`, `news_service.py` | **Tool-calling Financial Intelligence Engine**, Financial RAG, automated Eval Harness, streaming (SSE), failover deadline and circuit breaker, hybrid open-weight fine-tuned model for narrow high-volume tasks |

---

## 3. Progressive Disclosure UX (Beginner, Investor, Advanced)

Lumos stays one application and keeps UI complexity independent of billing tier. A paying Plus/Pro user who prefers calm simplicity can remain in Beginner mode; a free user exploring metrics can preview Investor or Advanced layouts.

**Core rule:** Monetize analytical depth and capacity, never UI simplicity.

| Experience Mode | Default Audience | Primary Surfaces and Controls |
|---|---|---|
| **Beginner** *(default)* | New investors, cautious savers | Plain-language net worth and portfolio summary, "How is my money doing?" (nominal + real), simple risk band, goals, `IsikTut` inline glossary, guided AI advisor, behavioral guardrails (`PanicButton`, `BehaviorMirror`) |
| **Investor** | Modern DIY investors | Full asset and currency breakdown, benchmark comparison (vs. S&P 500, MSCI World, CPI), market vs. FX return attribution, correlation highlights, rolling projections, interactive What-If |
| **Advanced** | Active DIY and wealth builders | Multi-portfolio comparison, Sharpe/Sortino/Beta and drawdown analytics, Monte Carlo and sequence-of-returns stress tests, advanced backtesting, `lightweight-charts` OHLC/indicators, exportable PDF/CSV reports |

### Implementation Pattern (Non-Breaking)
- Add `experience_level` (`"beginner" | "investor" | "advanced"`, default `"beginner"`) on `User` via Alembic migration, editable from Profile and quick-switchable on analytical screens.
- Keep existing routes (`/dashboard`, `/recommend`, `/holdings`, `/explore`, `/stocks`, `/profile`) intact and reveal deeper analytical panels per mode rather than duplicating pages.

---

## 4. Current Codebase vs. Target Architecture Map

### Already Built and Verified (Baseline)
- **Backend:** FastAPI async API (`/api/v1/*`), 17 routers, SQLAlchemy async + Alembic (18 migrations + `cache_entries` autogenerate guard), Clerk `RS256` JWT verification (`iss` + multi-origin `azp`), RBAC (`auth/permissions.py`), atomic daily quotas, Lemon Squeezy + RevenueCat billing webhooks, 2-tier cache (`diskcache` + Postgres `cache_entries`), upstream cooldowns, PII-scrubbed anonymous `/client-errors` beacon, 1,390+ pytest tests.
- **Frontend:** React 19 + Vite PWA + Capacitor shell (`app.lumos.mobile`), TR/EN/DE i18n (1,416 keys each), TR/US/DE Market Packs, zero-dependency SVG `Icon.jsx` design system with automated no-emoji conformance tests, code-split chunks (`charts` isolated), 262 vitest tests.

### Priority Structural Gaps to Build
1. **Liabilities and True Net Worth (`backend/models/liability.py`, `backend/services/net_worth.py`):**
   - Fields: `user_id`, `liability_type` (`mortgage`, `auto_loan`, `student_loan`, `personal_loan`, `credit_card`, `other`), `name`, `principal_amount`, `remaining_balance`, `currency`, `annual_interest_rate_pct`, `monthly_payment`, `maturity_date`, `linked_holding_id` (optional link to a mortgaged property).
   - Computes `net_worth = total_assets - total_liabilities` in user home currency with historical snapshots and debt-payoff vs. investing comparisons (extending `debt_check.py`).
2. **Performance Attribution Engine (`backend/services/attribution.py`):**
   - Decomposes portfolio return over 1M, 3M, 1Y, and YTD into asset price return and FX currency effect compared against benchmark return and real (inflation-adjusted) return.
3. **Cross-Pillar What-If Engine (`backend/services/scenario_engine.py`):**
   - Upgrades `what_if.py` from tweaking `(risk_score, budget)` on a model portfolio to simulating actions against the user's actual holdings, liabilities, and real estate (for example, liquidating X% of equities to fund a down payment, closing costs, and mortgage, then comparing 5/10/20-year net worth against baseline).
4. **UK Market Pack (`backend/markets/gb.py`):**
   - Follows `docs/adding-a-market.md`: GBP currency, UCITS ETFs, UK ONS CPI and UK HPI housing index, FCA educational disclaimer, stamp duty and ISA/GIA educational notes.
5. **Native Push Delivery (APNs / FCM):**
   - `@capacitor/push-notifications` is installed and configured in `frontend/capacitor.config.ts`, while `frontend/src/utils/push.js` disables Web Push inside native WebViews. Before any store release that advertises push alerts, add a `device_tokens` table, Capacitor registration, and FCM/APNs delivery alongside Web Push (VAPID), or explicitly defer native push from store v1 metadata.
6. **Operational Scaling:**
   - Replace the sequential per-user loop in `POST /push/market-sweep` with bounded concurrency (`asyncio.Semaphore`), a time budget, and batch commits.
   - Move `slowapi` rate limiting from in-memory to shared Redis or Postgres storage before scaling beyond 1 worker/instance.
   - Retire deprecated unprefixed legacy router mounts in `backend/main.py` and `legacyFallback` in `frontend/src/utils/api.js` once all deployed clients run `/api/v1`.
   - Expose upstream data-freshness and cooldown status on `/health`.

---

## 5. Lumos Financial Intelligence Engine and Hybrid AI Model Roadmap

### Architecture Layers
```text
┌─────────────────────────────────────────────────────────────────────────┐
│ Foundation / Hosted Models (Hybrid Router in backend/services/ai_service)│
│  Tiered frontier APIs (Claude / Gemini / OpenAI) + Cloud-hosted LoRA    │
├─────────────────────────────────────────────────────────────────────────┤
│ Lumos Financial Intelligence Layer                                      │
│  • User Financial Context (Holdings · Liabilities · Goals · Market Pack)│
│  • Tool-Calling Orchestrator (invokes deterministic Python engines)     │
│  • Financial Knowledge RAG (concepts, ETF factsheets, macro & tax rules)│
│  • Guardrails (explanation_check.py · forecast_language.py · i18n check)│
├─────────────────────────────────────────────────────────────────────────┤
│ Deterministic Financial Engines (Zero LLM Math)                         │
│  Portfolio · Valuation · Attribution · Risk/Corr · Backtest · Scenarios │
│  Net Worth · Liabilities · Rent-vs-Buy · Inflation · Goal/FIRE Planner  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Phase A: Hardening and Tool-Calling Foundation (Months 1–3)
1. **Resilient AI Infrastructure (`backend/services/ai_service.py`):**
   - Module-level pooled SDK and `httpx.Client` instances instead of constructing fresh clients per call.
   - Per-`(provider, model, key_slot)` short circuit-breaker cooldown (60–180s on 429/5xx/timeout, mirroring `cache.start_cooldown`).
   - Strict per-request wall-clock deadline (45s) inside `_dispatch` so worst-case failover never exceeds proxy or client timeouts.
   - SSE streaming for Advisor and Profiling chat endpoints to reduce perceived wait time.
2. **Deterministic Tool-Calling Orchestrator:**
   - Expose existing and new engines as typed, schema-validated tools: `get_net_worth_snapshot`, `analyze_portfolio_attribution`, `run_backtest`, `run_projection`, `compare_rent_vs_buy`, `simulate_cross_pillar_scenario`, `check_portfolio_drift`.
   - The LLM chooses which tools to invoke, receives exact structured outputs, and explains results and uncertainty, verified by `explanation_check.py` before reaching the user.
3. **Automated Financial Eval Harness (`backend/evals/`):**
   - Build 200–500 golden test cases across `en`/`tr`/`de` and `US`/`GB`/`DE`/`TR` measuring tool-selection accuracy, numeric grounding (`explanation_check`), zero advice/prediction violations (`forecast_language`), language purity, latency, and cost per 1,000 requests.

### Phase B: Financial Knowledge RAG (Months 3–6)
- Ground educational and research answers in curated, versioned, licensed or public sources: ETF/fund factsheets (KID/PRIIPs/prospectus summaries), central-bank macro notes, Lumos Market Pack tax/regulatory primers, and SEC/company filing summaries.
- Attach source name and publication date to every retrieved snippet so freshness stays visible.

### Phase C: Hybrid Own Financial Model (Months 6–12, Cloud GPU First)
- **Strategy:** Hybrid start followed by gradual independence. Do not pretrain a base LLM from scratch.
- **First fine-tuning targets:** Narrow, high-volume, strict-format tasks currently spending frontier quota: (1) intent and tool-call routing, (2) structured extraction (`extract_profile`, `what_if`), and (3) deterministic portfolio and news explanations in Lumos's plain, compliant tone.
- **Candidate open-weight bases:** Benchmark Qwen, Llama, Mistral, and Gemma families on the Phase A Eval Harness across license terms, tool-calling reliability, EN/TR/DE quality, and inference cost per 1M tokens.
- **Training data discipline:** Generate initial 5,000–10,000+ examples strictly from synthetic, licensed, or explicitly consented anonymized data (teacher distillation verified by Lumos's deterministic engines and eval harness). Never train on unconsented user financial records.
- **Deployment:** Serve via OpenAI-compatible inference (vLLM or managed serverless Cloud GPU) wired into `ai_service.py`'s existing `_openai_compatible_chat` router behind `prompt_experiments.py` A/B shadow testing before promoting to production traffic.

---

## 6. Global Data, Integrations and Reliability Strategy

### Market Data Provider Migration (`yfinance` to Commercial Licensed Provider)
`yfinance` fits local development and early prototypes only; it lacks commercial redistribution licensing and SLA guarantees. Before paid global launch, migrate behind a single `MarketDataProvider` interface (`backend/services/market_data.py`) evaluated on:
1. **Coverage:** US, UK, and EU equities, UCITS and US ETFs, FX pairs, mutual funds, major crypto.
2. **Cadence and transparency:** EOD plus delayed/real-time availability, with data delay and source timestamp displayed visibly in the UI.
3. **Commercial display license:** Permitted redistribution to retail web and mobile subscribers.
4. **Unit economics and SLA:** Predictable per-call or flat-tier pricing combined with Lumos's 2-tier cache (`diskcache` + Postgres/Redis), rate limits, and uptime SLA.
- **Shortlist to evaluate:** EODHD, Twelve Data, Financial Modeling Prep (FMP), Polygon/Massive (US), Tiingo, Marketstack (optionally paired as primary plus fallback).

### Portfolio Ingestion Ladder (Reducing Manual Entry Friction)
1. **Phase 1–2:** Manual entry plus CSV / broker statement import (generic template plus common brokers: Interactive Brokers, Trading 212, Schwab, Fidelity, Trade Republic, Scalable Capital).
2. **Phase 3–4 (Aggregation Pilots):** Read-only broker and bank sync via licensed aggregators (SnapTrade / Plaid for US/Canada; Tink / TrueLayer / GoCardless for UK/EU Open Banking).

---

## 7. Monetization and Organic Growth Engine

### Pricing Architecture (Hypotheses to Validate with Beta Users)
*Update `PlansPage.jsx` copy (`plans.sameAdvice`) and `docs/legal-review-brief.md` before moving from AI-only gating to analytical-depth gating.*

| Tier | Target Price Hypothesis | Core Value Included |
|---|---|---|
| **Lumos Free** | \$0 | Beginner/Investor view, core portfolio and net worth tracking (capped holdings, 1 portfolio), basic performance charts, limited daily AI messages, core calculators |
| **Lumos Plus** *(primary revenue driver)* | \$9.99–\$14.99 / mo | Unlimited holdings, full Net Worth + Liabilities tracking, market vs. FX performance attribution, correlation and risk analytics, cross-pillar What-If, higher AI Intelligence quota, weekly deep digest |
| **Lumos Pro** | \$24.99–\$34.99 / mo | Multi-portfolio workspace, advanced backtesting and Monte Carlo stress tests, highest AI capacity (frontier models + deep scenario reports), priority CSV/broker sync, exportable PDF/CSV reports |

### Organic Acquisition: Public License-Safe SEO Tools
Expose 4 deterministic calculators that require zero commercial market-data licensing on public routes (`/tools/*`, no login required, strict IP rate-limit) with an English-first landing experience (`frontend/index.html` localized meta/OG + custom domain):
1. **Compound Interest and Real-Return Calculator** (nominal vs. inflation-adjusted purchasing power)
2. **Rent vs. Buy Calculator** (powered by existing `rent_vs_buy.py` + Market Pack defaults)
3. **Inflation Erosion Calculator** (powered by Market Pack CPI series)
4. **Portfolio Allocation Calculator** (risk band + glide-path educational split via `portfolio_engine.py` baselines, no live `yfinance` calls required)

Every tool result links to a clear signup prompt: *"Save this scenario, add your real holdings, and ask Lumos AI how it fits your full net worth."*

### Retention Loop: Weekly Portfolio and Net Worth Digest
- Start with email and web push (before native APNs/FCM ships) to build a predictable weekly return habit:
  - Weekly net worth delta (market move vs. FX move vs. new contributions)
  - Drift check against target allocation
  - One concise behavioral or macro note tied to what the user actually holds

---

## 8. 12-Month Execution Roadmap (Starting Dec 2026)

### Phase 1: Stabilization and Production Readiness *(Current, Weeks 1–2)*
- [x] Fix duplicate `_rolling_portfolio_returns` compute, single-unit `/recommend` quota, anonymous PII-scrubbed `/client-errors` (5/min IP limit), multi-origin CORS + Clerk `azp` (`ALLOWED_ORIGINS`), `alembic/env.py` `cache_entries` guard, CI `pyright` enforcement, and zero-emoji `Icon.jsx` standardization.
- [ ] Review diff, split working tree into clean logical commits, and deploy `main`; run signed-in 375px mobile walkthrough across TR/EN/DE.
- [ ] Production cutover: custom domain, Clerk Production instance (OTP verified for native), update and enforce `Content-Security-Policy` in `frontend/vercel.json`, update `frontend/index.html` OG/meta + padded `maskable` icon, Render always-on tier or external cron-job.org sweep.

### Phase 2: Global Foundation and Core Wealth/AI Architecture *(Months 1–3)*
- [ ] Implement `experience_level` (Progressive Disclosure: Beginner / Investor / Advanced) across backend and frontend.
- [ ] Add `Liabilities` model + Net Worth timeline (`Assets − Liabilities`) and CSV holding importer.
- [ ] Harden `ai_service.py`: pooled clients, `(provider, model, key)` circuit breaker, global wall-clock deadline, SSE streaming.
- [ ] Build Tool-Calling Financial Intelligence Engine, Performance Attribution, and Cross-Pillar What-If (`scenario_engine.py`).
- [ ] Stand up automated AI Eval Harness (`backend/evals/`) with 200+ golden cases.
- [ ] Add UK (`GB`) Market Pack and evaluate/integrate a licensed commercial market data provider.

### Phase 3: Global Beta Launch and Organic Growth *(Months 4–6)*
- [ ] Launch English-first landing page and 4 license-safe public SEO tools (`/tools/*`).
- [ ] Launch Weekly Portfolio and Net Worth Digest (email + web push) for retention.
- [ ] Launch Global Beta (US and UK focus, Product Hunt, Reddit/YouTube feedback loop) with Free and Plus tiers via Lemon Squeezy.
- [ ] Measure activation, weekly retention, and Free-to-Plus conversion before expanding scope.

### Phase 4: Depth, Hybrid Model and Aggregation Expansion *(Months 7–12)*
- [ ] Launch Lumos Pro (multi-portfolio, Sharpe/Beta/correlation, Monte Carlo, `lightweight-charts`, PDF/CSV reports).
- [ ] Ship Financial Knowledge RAG (ETF factsheets, macro and Market Pack rules).
- [ ] Train and shadow-test the first fine-tuned open-weight model (LoRA on Cloud GPU) on narrow routing, extraction, and explanation jobs using the Eval Harness; promote via hybrid routing only when it beats baseline on accuracy, latency, and cost.
- [ ] Pilot read-only broker/bank sync (SnapTrade/Plaid, EU Open Banking) and complete Native Push (APNs/FCM) for iOS and Android store releases.
- [ ] Expand Europe (DE + Eurozone) and evaluate Singapore (`SG`) Market Pack.

---

## 9. Technical and Product Acceptance Criteria

### Engineering and AI Quality Gates
- **CI Gate (mandatory on every PR):** `ruff`, `pyright`, `pytest`, `eslint`, `vitest`, `vite build`, fresh-DB `alembic upgrade head`, plus planned `pip-audit`, `npm audit`, and secret scanning (`gitleaks`).
- **AI Eval Harness Thresholds (required before promoting any prompt or fine-tuned model):**
  - Numeric grounding (`explanation_check` pass rate): **≥ 99.5%** (0 fabricated figures reaching UI).
  - Compliance (`forecast_language` / advice-free pass rate): **100%** on golden adversarial suite.
  - Tool-calling selection accuracy: **≥ 95%** on multi-pillar test queries.
  - Language purity (zero script corruption or wrong-language drift): **≥ 99.5%**.
  - Streaming time-to-first-token (TTFT) p95: **< 2.5s**; total non-streaming request deadline: **≤ 45s**.
- **Reliability SLOs:** API p95 latency (cached reads) < 400ms; zero unhandled 500s on upstream provider outages (graceful stale/fallback UI); Postgres migration safety verified against both SQLite and Postgres in CI.

### Year-1 Product Planning Targets *(Hypotheses to Validate, Not Commitments)*
| Metric | Year-1 Target |
|---|---:|
| Registered users | 5,000 |
| Monthly active users (MAU) | 2,000 |
| Paid subscribers (Plus + Pro) | 200–300 |
| Free → Paid conversion | 5–8% |
| Monthly paid churn | < 5% |
| Weekly digest open / return rate | > 35% |

---

## 10. Security, Privacy and Global Legal Requirements

### Regulatory Boundaries (Country-by-Country Review Required)
- **Educational and analytical positioning:** Portfolio tracking, Net Worth aggregation, correlation, backtesting, Monte Carlo simulation, and neutral explanations of user-supplied scenarios are software analytics tools, not regulated investment advice, provided Lumos never executes trades, manages assets, or issues personalized buy/sell directives.
- **Jurisdictions to verify with local counsel prior to paid marketing:**
  - **US:** SEC / Investment Advisers Act publisher's exclusion vs. personalized advice boundaries.
  - **UK:** FCA financial promotions and regulated advice perimeter.
  - **EU / Germany:** MiFID II and BaFin boundaries plus PRIIPs/UCITS instrument accuracy (already respected in `backend/markets/de.py`).
  - **Türkiye:** SPK educational boundary (documented in `docs/legal-review-brief.md`).
- **Data display transparency:** Label delayed vs. real-time quotes, historical-window limitations ("past distributions are not forecasts"), and third-party data sources clearly.

### Security and Data Protection Baseline
- **Auth and origin integrity:** Clerk Production instance, `RS256` JWKS verification enforcing `iss` and multi-origin `azp`, matching CORS allowlist, enforced `Content-Security-Policy` updated for custom, Clerk, and billing domains.
- **Privacy and PII hygiene:** GDPR/KVKK right-to-erasure (`DELETE /users/me` deletes DB rows, cancels web subscription, and deletes Clerk user); zero raw PII, tokens, or IPs in crash logs (`client_errors.py` scrubs emails/JWTs/keys/query strings and logs ephemeral salted IP hash); `send_default_pii=False` on Sentry; never train AI models on unconsented user financial data.
- **Infrastructure hygiene:** Shared distributed rate limiting before multi-worker scaling; PgBouncer-compatible Postgres connection pooling; Alembic-only schema ownership with explicit unmanaged-table exclusions (`cache_entries`).
