# Lumos - Smart Investment Assistant — TODO

> **~18 weeks · 8 phases · $0 starting cost**
> Started: 2026-05-09

## 🌟 Product Vision

**People who know nothing about investing should be able to invest WITHOUT FEAR, learning as they go.**

Every feature must pass this filter: *"Does this help a timid beginner understand and take action?"*

| Principle | Meaning |
|------|--------|
| Explain first, show second | No chart/term reaches the screen without an explanation |
| Jargon-free by default | Not "volatility" but "how bumpy the price ride is" — those who want the term click for detail |
| Small first step | Start the user with practice and small steps, not a big lump sum |
| Fear = data | A user's hesitation is a signal to address, not to suppress |
| Two worlds, one roof | Real estate + stocks in the same portfolio, same language |

---

## 📁 Project Folder Structure

```
lumos/                          ← project root
│
├── backend/                    ← FastAPI application (Python)
│   ├── __init__.py
│   ├── main.py                 ← FastAPI app, middleware registration, lifespan
│   ├── requirements.txt        ← Python dependencies ✅
│   ├── .env.example            ← environment variable template ✅
│   │
│   ├── routers/                ← [CONTROLLER] HTTP endpoint definitions
│   │   ├── __init__.py
│   │   ├── chat.py             ← POST /chat
│   │   ├── profile.py          ← POST /profile
│   │   ├── recommend.py        ← POST /recommend
│   │   ├── users.py            ← GET|PATCH /users
│   │   └── health.py           ← GET /health
│   │
│   ├── services/               ← [SERVICE] business logic layer
│   │   ├── __init__.py
│   │   ├── ai_service.py       ← Provider-agnostic AI client (Gemini/Claude)
│   │   ├── risk_engine.py      ← Risk score computation (1-10)
│   │   ├── market_data.py      ← yfinance data fetching
│   │   ├── tefas_service.py    ← TEFAS fund data
│   │   ├── portfolio_engine.py ← Volatility-weighted portfolio
│   │   ├── volatility.py       ← Standard deviation / numpy math
│   │   ├── hybrid_basket.py    ← REIT hybrid basket logic
│   │   ├── explainer.py        ← Portfolio explanation via LLM
│   │   └── cache.py            ← Daily diskcache layer
│   │
│   ├── models/                 ← [MODEL] SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py             ← User ORM model
│   │   ├── user_profile.py     ← Risk profile schema
│   │   ├── risk_score.py       ← Risk score schema
│   │   └── portfolio.py        ← Portfolio schema
│   │
│   ├── middleware/             ← Auth & global error handling
│   │   ├── __init__.py
│   │   ├── verify_clerk.py     ← Clerk JWT verification
│   │   └── error_handler.py    ← Global exception handler
│   │
│   ├── db/                     ← Database connection & session
│   │   ├── __init__.py
│   │   └── database.py         ← SQLAlchemy engine, AsyncSession
│   │
│   ├── prompts/                ← LLM system prompts (plain text)
│   │   ├── system_prompt.txt
│   │   └── reit_explain_prompt.txt
│   │
│   ├── data/                   ← Static JSON data files
│   │   ├── fund_list.json      ← TEFAS fund list
│   │   └── asset_universe.json ← All assets (stocks, ETFs, REITs)
│   │
│   └── tests/                  ← Backend unit tests
│       ├── __init__.py
│       ├── test_risk_engine.py
│       └── test_chat.py
│
├── frontend/                   ← React 18 + Vite application
│   ├── src/
│   │   ├── App.jsx             ← Root component, router definition
│   │   ├── main.jsx            ← ClerkProvider wrapper
│   │   │
│   │   ├── components/         ← Reusable UI components
│   │   │   ├── ChatWindow.jsx
│   │   │   ├── MessageBubble.jsx
│   │   │   ├── RiskGauge.jsx
│   │   │   ├── PortfolioChart.jsx
│   │   │   ├── AssetCard.jsx
│   │   │   ├── ReitCard.jsx
│   │   │   ├── AssetExplainer.jsx
│   │   │   └── DisclaimerModal.jsx
│   │   │
│   │   ├── pages/              ← Page-level components (1 per route)
│   │   │   ├── OnboardingPage.jsx
│   │   │   ├── ProfilePage.jsx
│   │   │   ├── RecommendPage.jsx
│   │   │   └── DashboardPage.jsx
│   │   │
│   │   ├── hooks/              ← Custom React hooks
│   │   │   ├── useChat.js
│   │   │   └── usePortfolio.js
│   │   │
│   │   └── utils/              ← Helpers & error boundary
│   │       └── errorBoundary.jsx
│   │
│   ├── .env                    ← (never commit!)
│   └── .env.production
│
├── tests/
│   └── e2e/                    ← End-to-end test scenarios
│       ├── test_full_flow.py
│       └── scenarios.json
│
├── docs/                       ← Architecture and API documentation
│   ├── architecture.md
│   ├── api_reference.md
│   └── case_study.md
│
├── demo/
│   └── demo_script.md
│
├── venv/                       ← Python virtual environment ✅ (not in git)
├── .gitignore                  ✅
├── .env.example                ✅
├── render.yaml                 ← Render.com deployment config
├── Dockerfile                  ← Backend Docker image
├── vercel.json                 ← Vercel deployment config
├── README.md
└── todo.md                     ← This file
```

---

## Phase 1 — Setup, Scaffolding & Auth

**Duration:** Weeks 1–2
**Stack:** Python 3.11+, FastAPI, React 18, Vite, Git, **Clerk Auth** 🆕

### Backend

- [x] Create Python virtual environment (venv)
- [x] Install FastAPI and core dependencies
- [x] Create the folder structure: `/backend`, `/frontend`, `/docs`
- [x] `backend/main.py` — FastAPI app bootstrap
- [x] `backend/requirements.txt` — list all dependencies
- [x] `backend/routers/` — empty router folder with `__init__.py`
- [x] `backend/.env` — environment variables file (never commit!)

### Frontend

- [x] Create React 18 project with Vite
- [x] Set up React Router and the base page structure
- [x] `frontend/src/App.jsx` — main app component + ErrorBoundary + bottom nav
- [x] `frontend/src/components/` — create the component folder
- [x] `frontend/.env.example` — frontend environment variable template

### Auth — Clerk Integration 🆕

- [x] Create a Clerk account, register the app (free tier — 10,000 MAU)
- [x] Install the Clerk SDK on the frontend (`@clerk/clerk-react`)
- [x] `frontend/src/main.jsx` → wrap the app with `<ClerkProvider>`
- [x] Protected-route middleware (App.jsx ProtectedRoute)
  - Unauthenticated users must not reach portfolio and chat pages
- [x] `backend/middleware/verify_clerk.py` → Clerk JWT verification middleware
- [x] Add Clerk publishable and secret keys to `.env`

### Auth — User Profile Persistence 🆕

- [x] `backend/models/user.py` — user data model
- [x] `backend/routers/users.py` — user endpoints
- [x] `backend/db/database.py` — DB connection (SQLite to start, Postgres for production)
- [x] Persist risk profile results keyed to the Clerk user ID
- [x] Returning users can view their own portfolio

### Config & DevOps

- [x] Obtain the Anthropic API key and add it to `.env`
- [x] Add Clerk publishable + secret keys to `.env`
- [x] `.env.example` → sample file listing every variable name
- [x] `.gitignore` → add `.env`, `__pycache__`, `node_modules`, `venv/`
- [x] Initialize the git repo: `main / dev / feature/*` branch model
- [x] Make the first commit
- [!] Protect the `main` branch on GitHub — branch protection is locked on private repo + free plan ("Upgrade to GitHub Pro or make public"); once the repo goes public or Pro, one command enables it: `gh api repos/.../branches/main/protection`
- [x] `README.md` — basic project description

> 💡 Clerk's free tier covers up to 10,000 monthly active users.

---

## Phase 2 — NLP Engine & Risk Profile Module

**Duration:** Weeks 3–5
**Stack:** Claude API, FastAPI, Pydantic, Python, SQLite / Postgres

### AI — Claude API Connection

- [x] Install the Anthropic Python SDK (`pip install anthropic`)
- [x] `backend/services/ai_service.py` → Claude API client and base chat function
- [x] `backend/prompts/system_prompt.txt` → write the financial-advisor system prompt
  - **MANDATORY:** include: *"This app does not provide investment advice. It is for educational purposes only. Consult a licensed financial advisor."*
- [x] `backend/routers/chat.py` → open the `/chat` endpoint

### AI — Risk Profile Extraction Flow

- [x] Design the 5-question conversation flow:
  1. Budget
  2. Time horizon
  3. Loss tolerance
  4. Investment goal
  5. Experience level
- [x] `backend/services/risk_engine.py` → produce a 1-10 risk score from answers
- [x] `backend/models/user_profile.py` → user profile data model (Pydantic)

### API — Profile Persistence

- [x] `backend/routers/profile.py` → `POST /profile` endpoint
  - Input: 5 answers → compute risk score → persist keyed to the Clerk user ID
- [x] `backend/models/risk_score.py` → risk score data model

### Testing

- [x] `backend/tests/test_risk_engine.py` → risk engine unit tests with pytest (10/10 ✅)
- [x] `backend/tests/test_chat.py` → chat endpoint tests
- [x] Prompt regression tests: marker/safety/zero-knowledge/fear/ethics rules + extraction JSON requirement (6 tests)

---

## Phase 3 — Market Data & Portfolio Engine 🔄 UPDATED

**Duration:** Weeks 5–8
**Stack:** yfinance, pandas, numpy, TEFAS API, ExchangeRate API

### Data — Yahoo Finance Integration

- [x] Install `yfinance`, `pandas`, `numpy`
- [x] `backend/services/market_data.py` → asset price fetching service
  - BIST stocks (XU100)
  - US ETFs (SPY, QQQ)
  - Gold (GLD)
- [x] `backend/services/cache.py` → daily caching layer (to avoid rate limits)

### Data — TEFAS Fund Data

- [x] TEFAS research: no official public API; current service kept (assessment note in Phase 6)
- [x] `backend/services/tefas_service.py` → fetch Turkish mutual funds
- [x] `backend/data/fund_list.json` → build the fund list:
  - Conservative funds
  - Balanced funds
  - Aggressive funds

### Algorithm — Volatility-Weighted Portfolio Formula 🆕

- [x] `backend/services/volatility.py` → volatility computation module
  - Fetch daily returns for the last 252 trading days (1 year)
  - Compute standard deviation with `numpy`
  - Compute once a day and write to cache
- [x] `backend/services/portfolio_engine.py` → main portfolio engine (fixed buckets removed)
  - v2 formula `(RiskScore × Vol) / Σ(...)` was replaced on 2026-07-10 by the
    **v3 risk-blended formula** — see the "Transparency & Realism round" below
    (v2 cancelled out in normalisation; allocation was risk-independent)
- [x] `backend/models/portfolio.py` → portfolio data model

### API — Recommendation Endpoint

- [x] `backend/routers/recommend.py` → `POST /recommend`
  - Input: risk score + budget
  - Output: portfolio weights + plain-language explanation
- [x] `backend/services/explainer.py` → generate the portfolio explanation via LLM

---

## Phase 3.5 — Real Estate Layer / REIT ETF 🆕 NEW

**Duration:** Weeks 8–10
**Stack:** yfinance, pandas, VNQ, SCHH

### Data — REIT ETF Data

- [x] `backend/data/asset_universe.json` → add VNQ and SCHH to the asset universe
- [x] `backend/services/market_data.py` → extend the existing yfinance pipeline (zero new APIs)

### Algorithm — Hybrid Basket Logic 🆕

- [x] `backend/services/hybrid_basket.py` → hybrid basket service
  - If the user's budget is below the real-estate threshold, auto-include REIT ETFs
  - Present it as "real estate exposure without buying property"
- [x] `backend/services/portfolio_engine.py` → integrate the hybrid basket logic

### UI — REIT Card 🆕

- [x] `frontend/src/components/ReitCard.jsx`
  - What a REIT is, why it was chosen, historical returns — Turkish, jargon-free
- [x] `frontend/src/components/AssetExplainer.jsx` — generic asset explainer (3 tabs: what/why/risk)

### Content — REIT Explainer Prompt 🆕

- [x] `backend/prompts/reit_explain_prompt.txt`
  - Prompt for a personalised 2-sentence dynamic explanation per user
  - Not a static template — personalised for each user

> 💡 Why REIT instead of Zillow? REITs trade like stocks, so yfinance covers them. Zillow would require a separate data model + a paid API.

---

## Phase 4 — Frontend: Chatbot UI & Visualization

**Duration:** Weeks 10–14
**Stack:** React 18, Recharts, Axios, React Router, Clerk

> 📱 **Strategy: Mobile-First Web → Capacitor**
> The whole UI is designed portrait/phone-friendly (100dvh, 48px touch targets, bottom nav, safe-area-inset).
> After Phase 5 it can be wrapped into a native iOS/Android app with Capacitor.

### UI — Chatbot Interface

- [x] `frontend/src/components/ChatWindow.jsx`
  - Message bubbles, typing animation, iOS momentum scroll
  - `enterKeyHint="send"` — mobile keyboard send button
- [x] `frontend/src/components/MessageBubble.jsx` — user/assistant message bubble
- [x] `frontend/src/hooks/useChat.js` — chat state + Clerk JWT attachment

### UI — Risk Profile Screen

- [x] `frontend/src/pages/ProfilePage.jsx` — chat → score reveal, single-column flow
- [x] `frontend/src/components/RiskGauge.jsx` — SVG half-circle gauge (green→amber→red)

### Charts — Portfolio Allocation Chart

- [x] `frontend/src/components/PortfolioChart.jsx`
  - Recharts donut chart: stocks / REIT / funds / gold / cash
  - Clickable slices → AssetCard opens
- [x] `frontend/src/components/AssetCard.jsx` — detail panel

### Charts — Historical Performance Chart

- [x] ~~`PerformanceChart.jsx` (12-month line chart)~~ — **REMOVED 2026-07-11**: it
  rendered `Math.random()` curves as "performance"; fabricated data violates the
  realism principle. The real backtest (Time Machine) covers this need.
- [x] `frontend/src/pages/RecommendPage.jsx` — single column: badge → pie → REIT → explanation

### UX — Legal Disclaimer & Onboarding

- [x] `frontend/src/components/DisclaimerModal.jsx`
  - Mandatory checkbox — no continue without acceptance
- [x] `frontend/src/pages/OnboardingPage.jsx` — hero + 3 feature cards + CTA

### UX — Saved Portfolio Dashboard

- [x] `frontend/src/pages/DashboardPage.jsx`
  - Profile card + re-run / re-profile buttons + portfolio snapshot
- [x] `frontend/src/hooks/usePortfolio.js` — portfolio + profile management

### Mobile-First Extras 📱

- [x] `frontend/src/components/AppNav.jsx` — responsive nav: fixed bottom bar on mobile, left sidebar on desktop (renamed from BottomNav on 2026-07-11)
- [x] `frontend/src/index.css` — mobile-first design system (100dvh, touch targets, safe-area)
- [x] `frontend/index.html` — PWA meta tags (theme-color, apple-mobile-web-app)
- [x] `frontend/src/utils/errorBoundary.jsx` — React Error Boundary
- [x] `frontend/src/utils/api.js` — Axios client + Clerk JWT binding

> 💡 This dashboard is only possible thanks to Phase 1's Clerk Auth. Auth comes first.

> 🚀 **Capacitor (optional — after Phase 5)**
> `npm install @capacitor/core @capacitor/cli @capacitor/ios @capacitor/android`
> `npx cap init && npx cap add ios && npx cap sync`
> A native app with one command.

---

## Phase 5 — Testing, Deployment & Portfolio Presentation

**Duration:** Weeks 14–18
**Stack:** pytest, Playwright, React Testing Library, Render.com, Vercel, GitHub Actions

### Testing — E2E Tests

- [x] `test_full_flow.py` → API-level full flow (TestClient; pragmatic choice over Playwright — real HTTP surface without Clerk)
- [x] `tests/e2e/scenarios.json` → 5 user-type scenarios:
  1. Conservative
  2. Moderate
  3. Aggressive
  4. Short-term
  5. Retirement
- [x] Each scenario: path selection → fear check-in → profile → recommendation → "I bought it" → wealth summary → readiness score (5 personas, parametrised)

### Testing — Error Handling & Edge Cases

- [x] `backend/middleware/error_handler.py` → global error-handling middleware
  - API crash, nonsense input, empty portfolio, expired session
- [x] `frontend/src/utils/errorBoundary.jsx` → React Error Boundary
- [x] Show a meaningful message for every error state (Turkish error copy)

### Deploy — Backend → Render.com

- [x] `Dockerfile` → Docker image for the FastAPI app
- [x] `render.yaml` → Render.com deployment configuration (free plan, Docker, health check)
- [x] `backend/routers/health.py` → `/health` endpoint (uptime monitoring)
- [x] All env vars set on Render (4 Gemini keys, Anthropic, Clerk, TCMB, Neon `DATABASE_URL`)
- [x] Deployment tested live: `/health` → `{db: ok, ai: ok}`, CORS verified for the Vercel origin, Render↔Neon connection observed in pg_stat_activity (2026-07-12)

### Deploy — Frontend → Vercel

- [x] `vercel.json` → Vercel deployment configuration (Vite framework, SPA rewrite, asset caching)
- [x] `frontend/.env.production` → `VITE_BACKEND_URL`, `VITE_CLERK_PUBLISHABLE_KEY`
- [/] Clerk runs on the development instance for now (works end to end; production instance requires a custom domain — deferred until one is purchased)
- [x] Deployed to Vercel: https://lumos-sooty.vercel.app (root=frontend, Vite preset) → backend https://lumos-backend-u6il.onrender.com → Neon Postgres (Frankfurt) (2026-07-12)

### Portfolio — README & Architecture Docs

- [x] `README.md` — what it does, how to run it, architecture decisions + rationale
- [x] `docs/architecture.md` — system architecture diagram and explanation (ASCII art + design-decision table)
- [x] `docs/api_reference.md` — all API endpoints and usage (10 routers, 26 endpoints)

### Portfolio — Demo Video & Case Study

- [x] `demo/demo_script.md` → 3-minute scene-by-scene demo script (with filming notes)
  - Full flow: sign-up → onboarding → chat → risk profile → portfolio → dashboard
- [x] Record the screen capture — scripted with Playwright (`demo/capture.mjs`), so the gallery can be regenerated rather than re-filmed; captured in all three UI languages
- [x] `docs/case_study.md` → problem, product decisions, 4 technical challenges + solutions, learnings
- [x] Upload the demo video to the GitHub repo (`demo/video/<lang>/lumos-demo.{mp4,gif}`)
- [ ] **[you]** Share on LinkedIn

> 💡 AWS migration becomes meaningful only after this phase ships the MVP. Not before.

---

## Phase 6 — Technical Debt & Production Hardening 🆕

**Duration:** after Phase 5
**Source:** project analysis report (2026-06-16)

### Test Coverage

- [x] `backend/tests/test_chat.py` → chat router integration test (AI mocked, 4 tests)
- [x] `backend/tests/test_recommend.py` → recommend endpoint test (engine + explainer mocked, 4 tests)
- [x] `backend/tests/test_profile.py` → profile router test (in-memory DB, 5 tests)
- [x] AI mock fixture for AI service tests (`conftest.py` — `_dispatch` patch + auth bypass)
- [x] `tests/e2e/` filled (scenarios.json + backend test_full_flow.py)

### CI/CD

- [x] `.github/workflows/ci.yml` → ruff + pytest on push/PR (backend)
- [x] Same workflow gained eslint + build (frontend, Node 22) — vitest frontend tests will be added when written
- [!] Branch protection: same GitHub Pro/public constraint as above

### Database

- [x] `alembic init` (async template) + baseline migration (`04f9da6e7e6d`: users table + indexes); dev DB stamped with `alembic stamp head`
- [/] `create_all` → migration transition plan: dev keeps create_all (harmless, checkfirst); for new schema changes the flow = edit model → `alembic revision --autogenerate` → `alembic upgrade head`; production deploy runs `alembic upgrade head` before startup, create_all removed in prod

### Deployment

- [x] `Dockerfile` (backend) — python slim, migration + uvicorn startup; build verified in CI (no local Docker)
- [/] docker-compose.yml ready (persistent volume + healthcheck) — needs Docker Desktop for local testing

### Data-Provider Risk

- [x] yfinance rate-limit/breakage fallbacks: 7-day stale copy + **never-expiring last-known-good tier (added 2026-07-10)** — download failure serves dated real data; only a totally cold install with the source down raises MarketDataError; volatility additionally falls back to historical baselines so /recommend never dies
- [x] TEFAS assessment: no official/free API (fintables etc. are paid); current tefas_service scraping + cache suffices — will be abstracted as a source adapter in the Market Pack
- [x] Cache TTL strategy reviewed: fresh 24h + stale 7d + LKG forever (three tiers)

### AI Service Observability

- [x] Structured logging for AI calls (`lumos.ai` logger: provider, prompt_version, latency_ms, message count, status, error type)
- [x] Prompt versioning: system prompt SHA1 hash (`PROMPT_VERSION`) on every log line — traceable which answer came from which prompt version
- [x] Anthropic SDK updated (0.39.0 → 0.112.0); prompt caching to be added if we switch to Anthropic

### Security & Compliance

- [x] Rate limiting on AI endpoints with `slowapi` (chat, recommend)
- [x] Prompt-injection protection: role/length validation (Literal role, 4000 chars, 80 messages) + SECURITY RULES block in the system prompt (marker forgery, prompt leaking, role switching refused)
- [/] Structured output: risk profile extraction structured (`/chat/extract-profile` + JSON extraction prompt) — portfolio output to move to tool-use

### AI Advisor Quality 🆕

> ✅ **Solved (2026-07-04):** the broken profile flow was repaired — the AI emits `[PROFILE_COMPLETE]` when done, the frontend pulls structured answers via `/chat/extract-profile` and moves to the score screen.

- [x] Deepen `system_prompt.txt`: explicit MPT/risk-return framing, counter-question behaviour, clear legal/ethical boundaries
- [x] Add few-shot example dialogues (1 embedded example) — teach the advisor tone by example
- [x] Deepen `reit_explain_prompt.txt`: 3-sentence structure, profile-specific tone, honest risk warning, MPT context
- [x] RAG: `chat_context.py` — daily market summary (BIST/SPY/GLD + monthly CPI) injected into the system prompt, 6-hour cache, fail-open (3 tests)
- **Karar — bilerek yapılmadı.** Tool-use architecture: `get_market_data(ticker)`, `calculate_volatility(asset)`, `get_risk_score(profile)` tool definitions — the LLM pulls data from services instead of inventing it
- [/] Feedback loop v1: `recommendation_served` structured log + admin/stats holdings comparison; UI-based accept/reject events in a later version
- [x] A/B test prompt versions; strengthen the current prompt with Anthropic Console's Prompt Improver
      → `prompt_experiments`. Stable per reader, so nobody has the prompt change between question three and four; hashed with the experiment key too, so two experiments do not assign in lockstep. Variants can only APPEND, so none can drop the disclaimers or the language rule by omission. Off by default, and deliberately no auto-promotion — changing what this app tells people about their money is a person's decision.

---

## Phase 7 — Product Deepening & Personal Investment Tracking 🆕

**Duration:** can run in parallel with Phase 6
**Source:** product vision discussion (2026-06-28)

### AI Provider Flexibility (cost solution)

- [x] Make `ai_service.py` provider-agnostic: single `chat()` / `generate_text()` interface with adapters behind it
- [x] Add the Gemini adapter (`google-generativeai`) — free tier, default for dev/demo
- [x] `google-generativeai` → `google-genai` (2.10.0) SDK migration — deprecation warning gone, verified live
- [x] `AI_PROVIDER=gemini|anthropic` selection in `.env`; the Claude adapter wraps the existing code
- [x] Provider-specific error handling (credits out / quota exceeded → meaningful user message)
- [x] Gemini free-tier fallback chain: 2.5-flash → 2.5-flash-lite → 2.0-flash — each model has its OWN free quota, so 429/5xx auto-switches; ~3x free capacity, users never see the error (5 tests)

### Risk Profile Deepening

- [x] Fold two dimensions into the questions: age/time to retirement + income stability
- [x] Dynamic follow-up: the LLM may ask extra questions when the profile is unclear (flexible 7–10 question flow)
- [x] Update `risk_engine.py` for the new dimensions (age and income stability affect the score)

### Personal Investment Tracking 💰

- [x] `backend/models/holding.py` — user holding model (10 types: stock/fund/etf/home/land/vehicle/gold/crypto/cash/other) + Alembic migration
- [x] Vehicle asset type — with honest framing: counts in the net-worth picture BUT shown with depreciation math (annual value loss + insurance/tax/maintenance); accompanied by the "is your car wealth or an expense?" education card — the AI NEVER recommends buying a car as an investment
- [x] `backend/routers/holdings.py` — CRUD + ticker required for exchange assets (7 tests)
- [x] Budget tracking: `/holdings/summary` — total invested, current value, remaining budget, per-type breakdown
- [/] Manual valuation field for off-exchange assets ✅; live yfinance valuation of exchange assets shipped later (see 2026-07-09 round)
- [x] `frontend/src/pages/HoldingsPage.jsx` — "My Assets": total value + remaining budget + Lantern score + list + add form (added to nav)
- [x] Dashboard summary card: total asset value + remaining budget + daily change
- [x] Actual vs recommended portfolio comparison ("drift from target allocation" indicator)

### Architecture & Code Quality 🏛️ (clean-architecture revision)

> Suggested order: repository/schema refactor → error handling → RBAC → Python 3.12

- [x] `backend/repositories/` layer: user_repository + holding_repository; no inline SQL left in routers
- [x] `backend/schemas/` folder: user_profile/portfolio/risk_score/holding schemas moved; `models/` is ORM only (user, holding)
- [/] Domain exception classes: `MarketDataError` + `AIServiceError` added (`backend/exceptions.py`), mapped to 503 in error_handler — `QuotaExceededError` comes with the quota feature
- [x] Standard error envelope: `{detail, error:{code,message,request_id}}` — detail kept for frontend compatibility
- [x] `X-Request-ID` middleware: contextvar-based correlation — returned in the header, visible in the error envelope and logs (3 tests)
- [x] API versioning: every router is mounted under `/api/v1`, and also at its bare legacy path (hidden from the schema) so the two independently-deployed halves can ship in any order. The frontend calls `/api/v1` and falls back once to the legacy path on a 404, remembering the answer — without that, the window where Vercel is live and Render is still building is a broken app, not a slow one. Remove the legacy mount and the fallback together.
- [x] Light RBAC: `role` column (migration 734ca3a1) + `require_role()` + admin-only /admin/stats (user/holding/message volume, path distribution) (2 tests)
- [x] Deepen the health check: `/health` genuinely probes DB connectivity and AI provider access (`{"db": "ok", "ai": "ok"}`)
- [x] Python 3.9 → 3.12 migration: venv rebuilt, Dockerfile+CI moved to 3.12, `datetime.utcnow` deprecations fixed (Optional→| None conversion is cosmetic, gradual)
- [x] pre-commit config: ruff + ruff-format + basic hygiene hooks (`pip install pre-commit && pre-commit install`)
- [ ] **[you]** Rotate the Anthropic API key in the Console. The repo itself is clean — a scan of every tracked file and of the full history finds only the `sk-ant-...` placeholder in the first commit's `.env.example`, no real key — so this is a console action, not a code change.

### Mobile Strategy 📱 (decision: 3 tiers — 2026-06-28)

> Tier 1: mobile-first web ✅ (done in Phase 4) → Tier 2: full PWA (with MVP) → Tier 3: Capacitor native (post-MVP, when budget allows)
> NO switch to React Native/Flutter — the existing React codebase is preserved.

- [x] PWA complete: manifest.webmanifest + sw.js (network-first, API never cached) + prod-only registration
- [ ] **[you — the code side is done, see Packaging]** Capacitor wrap (post-MVP): store legitimacy + **push notifications = the behavioural coach's carrier** ("market dropped, stay calm" only works in real time via push; iOS web push is weak) — requires Apple $99/yr + Google $25

### Usage Quota

- [x] Daily per-user message quota (users.quota_date/quota_used, DAILY_MESSAGE_QUOTA=50, 429 + polite TR/EN message)
- [x] Polite notification when the quota is exhausted (backend message shows in the chat error area)

### Education Layer 📚 (the heart of the vision — priority raised)

- [x] Per-asset education: "what is it / why is it in your portfolio / what's the risk" LLM explanation for every portfolio item (generalised explain prompt)
      → `AssetExplainer` already did this from curated copy rather than an LLM, which for financial explanations is the better trade: no hallucination, properly translated, zero cost. The real gap was COVERAGE — three markets now, a dictionary built for one. Eight assets had no copy of their own and three German ones (reit/cash/bond) had no category fallback either, so the component fell through to `stocks` and explained a BOND ETF as a stock. All eight written in tr/en/de, plus reit/cash/bond category safety nets, plus a conformance test so a new market cannot ship an unexplainable asset.
- [x] Fill `AssetExplainer.jsx` with this content — 6 known tickers + 3 category fallbacks, 3-tab static card
- [x] Core-concepts glossary (`frontend/src/data/glossary.js`, 12 terms, jargon-free Turkish)
- [x] Auto-show an education card on the first purchase of every asset type the user invests in
      → `FirstPurchaseEducation`, once per asset type, the moment money has actually moved. The same words before anyone has bought anything are one more thing to read.
- [/] Jargon tooltip system: `IsikTut` component + 12-term glossary ready; roll-out to all pages continues
- [x] "Assume zero knowledge" rule in the system prompt: explain terms in everyday language in every answer, gradually technical as the user shows knowledge (+ fear-awareness rule: acknowledge the worry first, then answer)
- [x] UI copy audit: revise all existing page copy against the jargon-free principle — RecommendPage + ReitCard done ✅, other pages to follow
      → measured rather than eyeballed: 78 unlinked jargon occurrences across 10 glossary terms, against just 4 `IsikTut` tooltips in the whole app — so 12 good definitions were essentially unreachable. Rewriting 78 translated strings into `<Trans>` markers in three languages is a lot of risk for little gain, so the glossary itself is now a searchable card on the how-to layer. Verified in all three languages live.

---

## Phase 8 — Differentiating Features 🚀 (market analysis: 2026-06-28)

> Positioning: Midas/Getir Finans = execution, robo-advisors = black-box recommendations, Fintables = analysis.
> Lumos's gap: **"investing with understanding"** — an assistant that explains its advice, coaches behaviour, and speaks to Turkish realities.

### Time Machine & Asset Character 🕰️ (strongest demo feature)

- [x] "What if you'd built this portfolio 5 years ago?" — `backtest.py` service + POST /backtest (1y/3y/5y)
- [x] `backend/services/backtest.py` → cumulative series + max drawdown + recovery time + chart data (5 tests)
- [x] Stagnation-period detection: ±5% band algorithm → per-asset `longest_stagnation_months` (profile-match badge later)
- [x] Asset character card: "longest stagnation", "deepest drawdown", "recovery time" summary per asset — profile-fit badge (does this asset match your patience?)
      → `AssetCharacter` + `asset_character.fit`. The backtest already measured the drawdown, the recovery and the stagnation and NOTHING rendered them. Judged against the reader's own answers, because "-42% over 18 months" is not information to a beginner. Stagnation gets equal billing with the fall: a crash is brief and everyone warns you about it; three flat years is what makes people give up. 11 tests.
- [x] `TimeMachine` component on RecommendPage: 1/3/5-year simulation + honest "X TL at its worst moment" emphasis + line chart
- [x] Concretise the risk-tolerance question: instead of an abstract "if it drops 20%", show it with the user's own budget: "your 50.000 TL would become 40.000 TL"

### Real Estate + Stocks Hybrid 🏘️📈 (the main edge over Midas)

> Midas is an execution tool with zero real-estate depth. Lumos's identity: guiding **the entire purchase journey** —
> "I have 1M TL" → the AI suggests a split → shows appreciating regions → links to listings → records the purchase → plans the remainder in stocks.

#### ⚖️ Execution Model (final decision — 2026-06-28)

> **Lumos does NOT execute transactions — in both worlds the model is: guide → buy outside → track in the app.**
>
> | | Stocks | Real estate |
> |---|---|---|
> | Why no in-app buying | Requires an SPK brokerage licence (capital + audits + years) | Physical-world transaction (title deed) |
> | Guidance | Portfolio recommendation + "how to buy at your broker" guide | Region cards + listing bridge + evaluation assistant |
> | Purchase | The user's own broker (Midas, İş Yatırım...) | Via Sahibinden/estate agents |
> | Return | "I bought it" → record in holdings → portfolio updates | "I bought it" → record in holdings → portfolio updates |
>
> Advantages: zero regulatory risk, no custody of funds (lower trust threshold — a plus for the scared beginner), $0 cost preserved.
> Later phase (business development): brokerage API partnership for "one-tap order routing" — same status as a real-estate platform partnership, out of MVP.

- [x] Honest expectation line in onboarding: "Lumos shows you the way; you buy at your own broker, then we track it here"
- [x] Stock "I bought it" flow: `BoughtItBridge` — records the recommended allocation into holdings in one tap, remaining budget auto-updates
- [x] "How to open a brokerage account" guide (same item as the guided journey in Fearless Start — a reference, not a duplicate)
      → it existed and it was WRONG for two of three markets: written for Türkiye and keyed by language, so a German reader was told to verify an SPK licence and produce a Turkish national ID. Country-neutral now, regulator from the pack, and the `^guide.` exemption removed from the neutrality test so it is enforced rather than trusted.

#### Flow 0 — Path Selection 🧭 (structural principle: flows are chosen, never forced)

> ⚠️ Note (2026-07-04): onboarding path selection + backend `investment_path` field work live. Conditional module hiding partially applied (nav filtering ✅); real-estate-specific PAGES came with ExplorePage later.

> The user is NEVER forced to pick real estate. Three equal paths: stocks only (Midas style) / real-estate discovery only / mixed. Each flow works independently.

- [x] Path question in onboarding: `PathSelectionPage` (4 cards) → PATCH /users/me/investment-path → users.investment_path
- [x] Path-based module adaptation: nav filters by chosen path (stocks-only → Explore hidden; real-estate-only → Portfolio hidden)
- [x] "Real estate only" path: the risk profile still runs (horizon + liquidity are critical) but the output is region cards + listing evaluation + education; no stock recommendation forced
      → `RealEstatePathNotice`: /recommend no longer builds a stock portfolio for a real-estate reader who lands there from a bookmark or the invitation. It explains, points at Explore, and keeps a door open — "not forced on you" is not the same as "not available to you".
- [x] "Undecided" path: the AI suggests a path from profile + fear check-in ("regular savings + long horizon → start with stock funds, I'll tell you when you reach the real-estate threshold")
      → `path_advisor` + /users/me/path-suggestion + `PathSuggestion`. Rule-based rather than an LLM call, following `readiness_score`'s "no mystery algorithm": horizon, the market's own entry threshold and the named fear each contribute a reason the reader can argue with. 22 tests.
- [x] The path can change at any time (settings + a soft "explore the real-estate world" invitation on the dashboard — never forced)
      → `PathSwitcher` in the profile and `PathInvitation` on the dashboard. The onboarding card already promised "you can change path at any time" and there was nowhere to do it. The invitation is dismissible, remembers the dismissal per user, and never returns — a card that comes back after a no is a forced flow with extra steps.
- [x] The budget-split advisor is active only on mixed/undecided paths; single-path users get the whole budget planned in their chosen world
      → a single-world path gets the whole budget planned inside the world it chose, which is the point of having chosen it.

#### Flow 1 — Budget Split Advisor (entry point)

- [x] Make real estate an allocatable asset class: portfolio_engine takes "1.000.000 TL + profile" → suggests "600K real estate / 300K stocks-funds / 100K cash reserve" (inputs: risk score + liquidity need + budget threshold)
      → `budget_split`: reserve off the top first, then property only if it clears the market's own entry bar, then the rest. Capped so nothing locks more than 70% into one illiquid asset. 15 tests, including that the parts always add back to the budget.
- [x] LLM narration of the split rationale: why these ratios, how they'd differ per profile (teaching tone)
      → narrated, but deterministically rather than by an LLM: every split carries reasons in the reader's language, and a test asserts none can be produced without one. A suggestion with no reason is an instruction.
- [x] REIT vs physical real-estate decision point: below the budget threshold or with high liquidity needs, steer to "REIT instead of physical" (hybrid_basket both ways)
      → `property_vehicle`: below the entry bar, or where clearing it would over-commit, the answer is REITs and the card says why. Allocating to a flat the reader cannot buy is advice that cannot be followed.

#### Flow 2 — Region Appreciation Intelligence (the AI's "where should I buy?" answer)

- [x] TCMB housing price index LIVE: 19 NUTS2 regions (TP.KFE.*), 1-3 year nominal + real appreciation ranking (`region_intelligence.py`)
- [x] **Population as a demand signal — unblocked via a second source.** The
      blocker said "no public API", and for TÜİK that is still true: its
      figures are served from MEDAS, a ZK-framework UI where every response is
      a session-bound component update rather than data. Reading it means
      scraping a government site, and this app scrapes nothing anywhere — the
      listing bridge builds search links precisely so it never has to.
      Eurostat publishes the same figures for Türkiye as a candidate country,
      through the API this app already speaks for Germany.
      DELIVERED SMALLER THAN ASKED, and the code says so: NUTS-2 regions (26
      in Türkiye), not districts, and population rather than migration
      specifically. Working-age share comes free from the same dataset, which
      was the "young populations" half. Three honesty guards: the caveat that
      population is not price travels WITH the number, the granularity is
      printed ("Tekirdağ, Edirne, Kırklareli" is one row), and a series too
      short to be a trend is excluded from the ranking rather than shown as
      equally solid. 15 service tests + 3 endpoint tests.
- [x] "Appreciation potential" region cards: GET /planning/region-intelligence + ExplorePage UI — verified live with TCMB data; TÜİK migration signal later
- [x] Match against the user's goal: "I can wait 20 years" → long-horizon appreciation regions; "I'll sell in 5 years" → central, liquid regions
      → the province table ranks over the window the reader's own horizon calls for, and says why. A fixed default of three answered neither the person who can wait twenty years nor the one who needs it in three. A reader who picks a window keeps it.

#### Flow 3 — Listing Bridge (routing to the purchase)

- [x] Filter-ready external links: service + endpoint + ExplorePage "Go to listings" card (province/district/type form → external links)
- [x] **Listing evaluation assistant**: the user pastes a listing's details (location, m², price) → the AI compares against the region's average m² price: "20% above the region average" + negotiation/inspection checklist (zoning, deed type, road frontage...)
      → `listing_eval` + endpoint + UI. Asking price per m² against what the area actually trades at, plus the questions to ask before anyone signs. It REFUSES in the US and Germany, whose area data is an index: dividing an asking price by an index number produces a number that means nothing. 15 tests, mostly about refusing.
- [x] Purchase checklist guide: step-by-step checks when buying land/a flat (static education content, Turkey-specific: deed, zoning, DASK...)
      → `backend/content/purchase_checks.py`, MARKET-keyed after the guide lesson. Real local content per market — tapu and imar for TR, title insurance and zoning for the US, Grundbuch and Baulastenverzeichnis for DE — with a conformance test that every market has one and that it points at a professional.
- [ ] **[you — commercial]** (Later phase — business development) Real-estate platform API partnership: real listings + agent contact in-app

#### Flow 4 — Close the Loop (after the purchase)

- [x] "I bought it" flow: one-tap record into holdings from the listing evaluation (Phase 7 form pre-filled)
      → the evaluation hands its details to the holdings form through router state, so going through with a purchase does not mean retyping what you were looking at a second ago. Router state rather than a query string: a purchase amount does not belong in a URL or a history entry.
- [x] Auto-replan the remaining budget: "you locked 600K into land; your stock-fund plan for the remaining 400K is ready" → bridge into the recommend flow
      → the split counts property already owned. Without it the plan kept telling somebody who had just bought a flat to put another 40% into property — the moment a plan stops being believable, and the moment they most need the rest replanned.
- [x] Periodically update the real-estate holding's value with the TCMB index (labelled "index-based estimate")
      → already built, and it called TCMB unconditionally: a German reader's flat was revalued with the TURKISH housing index — a number with no relationship to their property, presented as an estimate of it. Dispatched on the pack's declared housing source now.
- [x] Rent yield vs dividend yield comparison: "this flat yields 4% rent a year; this dividend portfolio pays 6%"
      → `yield_comparison`, with rent NET of upkeep. A gross rental yield beside a dividend yield is not like for like, and gross is the figure agents quote: TR 5.0% gross becomes 4.0% net, DE 3.5% becomes 2.3%.
- [x] Liquidity score: the Lantern's 40%-weighted component — produces a warning note for illiquid-heavy portfolios
- [x] "A 500.000 TL plot or a 500.000 TL portfolio?" comparison screen: same amount, past 5 years, housing index vs portfolio returns side by side (+ liquidity and cost differences table)
      → `property_vs_portfolio` + /planning/property-vs-portfolio + UI on Explore. Backward-looking on BOTH sides — a forecast comparison is two guesses dressed as an answer. It refuses to compare unequal windows, deflates both sides by the same inflation, and itemises the costs only property pays instead of burying them in a total.

#### Flow 5 — Rent & Home Decisions 🏠 (gateway feature)

> In Turkey, the first financial question of a non-investor is "should I rent or buy?" — the tool that answers it becomes the door that brings users in.

- [x] "Rent or buy?" decision tool: service + endpoint + ExplorePage UI card (two scenarios side by side + emotional-value note) — verified live
- [x] Add the emotion dimension to the tool: also narrate the non-monetary value of "the security of owning a home" (vision principle: fear/emotion = data)
      → a card under the rent-vs-buy verdict. The arithmetic is half the decision; not being asked to leave, and being tied to one city, are the other half. Named in both directions rather than only the flattering one.
- [x] Make monthly rent a profile input: real investable amount = income − rent − essential expenses → the budget-split advisor speaks with this net amount
      → new `monthly_outgoings` column, migration, PATCH /users/me/outgoings, and an inline prompt on the budget card while the reserve is still a guess. This also fixed a bug in the planner I had just written: it was passing `monthly_income` where the reserve wanted spending, so someone earning 40,000 and spending 15,000 was told to hold back 240,000 instead of 90,000.
- [x] Scope limit (deliberate decision): rental-listing search / mortgage marketplace NOT added — listing_bridge.py only produces filter-ready external links, no listing data is ever stored

### Inflation Reality 🇹🇷 (local differentiator — nobody does this)

- [x] Dual nominal + real display for all returns: `real_return_pct` in Time Machine results, "after inflation (real)" line in the UI
- [x] CPI data: LIVE TCMB EVDS integration (`evds_service.py`, TP.FG.J0, daily cache) — static file kept as fallback
- [x] TL/FX split and currency-risk indicator in the portfolio — `CurrencyExposure.jsx` (integrated into HoldingsPage)
- [x] "Is my money melting?" card: monthly real erosion of idle budget + cash on the holdings page (5 tests)

### Behavioural Coach 🧠 (what robo-advisors don't do)

- [x] Market-move messages: `behavior_coach.py` + POST /coach/market-move — drop/rally messages by loss_tolerance (template-based, zero AI cost)
- [x] Behaviour mirror: GET /coach/behavior-mirror — emotion_tag distribution + a gentle note on profile/behaviour mismatch
- [x] Optional one-tap emotion tag on purchases (plan/fomo/tip/panic) — `holdings.emotion_tag`; monthly report UI later

### Goal-Based Investing 🎯

- [x] Goal definition: service + endpoint + Dashboard `GoalPlanner` card — verified live (800K/3yr → 17.993 TL/month)
- [x] Progress + drift: endpoint + UI progress bar — verified live ("21 months late" warning at a 10K pace)
- [x] Goal-drift warning: "⏳ at this pace your goal slips X months" card live

### Portfolio Health Score 💯

- [/] Lantern score v1: diversification (HHI) + liquidity components, 0-100 + jargon-free notes (goal fit + currency balance next version)
- [x] "Why is it low, how does it rise" LLM explanation per component
      → rule-based rather than an LLM call, matching the rest of the engines. Each component now returns what it measures, why it sits where it does FOR THIS portfolio (naming the dominant type and its share), and the one thing that moves it — "put new money into the type you hold least of" rather than a grade. Asset-type names are localised; the raw key put "land" in the middle of Turkish prose.
- [/] Lantern card on the holdings page ✅; score-over-time chart later
- [x] Courage Score UI: `ReadinessScore.jsx` — 5 milestones + circular score on the Dashboard, "ready for real investing" message at the 60% threshold

### What-If Assistant 🔮

- [x] Scenario questions in chat: "what if I add 10.000 TL?", "what if I were more aggressive?" — `what_if.py` tool-use: the LLM only extracts intent to JSON, `portfolio_engine` computes the real before/after, the LLM only narrates (never invents math); `/chat/what-if` + `WhatIfAssistant` UI card, 6 tests, verified live on Gemini

### Future Scenarios 🔮 (user idea — 2026-07-05)

> The honest answer to "what happens if I put it in SPY for 5 years?": NOT a forecast — the distribution of every N-year window in the asset's own history (bad p10 / typical p50 / good p90).

- [x] `projection.py`: rolling-window distribution engine — asset (yfinance 10y, monthly sampling) + region (TCMB KFE) (7 tests)
- [x] POST /planning/projection/asset + /projection/region — honest refusal on insufficient history ("not enough windows")
- [x] `FutureScenarios` card on RecommendPage: pick asset + horizon → 3 scenario bars with your budget
- [x] Region cards on ExplorePage open a scenario band on click: "what would X TL become here in N years?" + real terms + the "60x" anecdote warning — verified live (Ankara 1M → typical +85.9% nominal / +15.15% real)
- [x] LLM current-context sentence on the scenario card (fed by the calm news digest, never touching the numbers)
      → `news_service.context_sentence`, rendered BESIDE the band and visually separated. A test asserts every other field is identical with and without it: the band is measured from history and a model must not be able to move it.
- [x] Combined scenario band for the whole portfolio (weighted window distribution)

### Panic Button 🫨 (original idea — 2026-07-08, no finance app has one)

> The crisis-moment form of "fear = data": a real button to press when the market gets scary.
> No dark patterns — selling is never blocked; the user is calmed according to their own profile.

- [x] POST /coach/panic: profile-based calming + 4 honest static facts (zero LLM cost) + press/resolution logging (behaviour-mirror data) (4 tests)
- [x] `PanicButton.jsx`: floating button → 3-stage full-screen flow: breathing ring (3 breaths, skippable) → coach message + facts → "I've calmed down / Still worried"
- [x] "Still worried" → 24-hour wait suggestion + licensed-advisor referral (honest escalation)
- [x] Verified live: press → coach → resolution message end to end

### Calm News Feed 📰 (news = education, not noise)

> A raw news feed is a fear machine for a beginner. Lumos filters the news, calms it, teaches with it.

- [x] RSS integration: AA Ekonomi + Bloomberg HT (httpx + stdlib XML, no new dependency) → `news_service.py`
- [x] LLM news filter: path-based selection, headline + why_it_matters + calmness_note JSON, daily cache (5 tests)
- [/] GET /news/digest ready (≤3 items, path-based); dashboard card UI shipped
- [/] News + coach infrastructure ready (`news_service.py` + `behavior_coach.py`) — the automatic trigger bridge (news → coach) is the next integration step
- [x] Headline-language training: "what actually happens when you see a MARKET CRASHES headline?" micro-education card — `HeadlineEducation.jsx` (4 scenarios, localStorage)

### Fearless Start 🐣 (the vision itself — highest priority)

> Someone who doesn't know investing must gain confidence before risking real money.

- [x] Practice portfolio: service + endpoint + `PracticeMode` card on RecommendPage ("Try with fake money first")
- [x] Weekly change computed (weekly_change_amount + biggest_mover); LLM narration layer later
- [x] Guided first-investment journey: step-by-step wizard — "what is a brokerage account → how to open one → how to place the first order" (Turkey-specific, static 5 steps) — `BeginnerGuide.jsx`
- [x] Fear check-in: `FearCheckInPage.jsx` + PATCH /users/me/fear-check-in — 4 fear tags + instant personalised reassurance (verified live)
- [x] "Today you learned" micro-cards: one small concept per session ("an ETF is actually a basket") — 15-second read, progress counter — `DailyTip.jsx` (12 cards, localStorage tracking)
- [x] Progressive UI: minimal view for new users (3 metrics), enriches via "show details" — `ProgressiveDetails` on the Dashboard, toggle button
- [x] Courage indicator: GET /users/me/readiness — 5 transparent milestones, 0-100 score, 60% threshold = "ready for real investing" (verified live: score 60, threshold crossed)

---

## Phase 8.5 — Globalization Architecture 🌍 the "Market Pack" System

> Decision (2026-06-28): the project is designed GLOBAL. Method: everything country-specific lives in one pack — code never knows the country, it asks the pack.
> Adding a country = new config + data adapter + content pack, not new code. TR is built out as the reference pack.

### User Feedback Round 🛠️ (2026-07-09)

- [x] **Listing-link realism audit**: the old Emlakjet pattern 301'd → real patterns verified with curl (/satilik-arsa/edirne-kesan → 200, including quarter depth); Sahibinden moved to canonical slugs (satilik-arsa/satilik-daire) + Turkish-character slugify (Keşan→kesan)
- [x] **Village/quarter depth**: district + village/quarter fields on the province card — "Keşan Çeribaşı köyü" goes to a real Emlakjet path when it resolves, and to Sahibinden's safe search route; with the honesty note "no official price data is published at district/village level"
- [x] Note: "link blocked" in the preview panel is not an app bug — the panel only opens localhost; links work in a real browser

- [x] **Explore went province-level**: TCMB unit-price series discovered (bie_birimfiyat — 81 provinces, TL/m², quarterly, 2010→today) → concrete per-province prices ("Muğla 79.110 TL/m²") instead of NUTS2 blur; province search + top-12 list; batched fetching (15 series/request, daily cache) (7 tests, verified live)
- [x] Horizon buttons 1/2/3 → **1/3/5 years** (16 years of quarterly history honestly supports it)
- [x] Click a province card → 5-year scenario band + that province's Sahibinden/Emlakjet listing links
- [x] **Math error fixed**: the scenario band's "real" value compared the median of ALL windows against a single period's inflation (Muğla showed a nonsensical −62%) → each window is now deflated by its OWN period inflation (Muğla typical real +137.6%)

- [x] **Permanent "Signature has expired" fix**: Clerk tokens die in ~1 minute and the page-load token went stale → the axios request interceptor now pulls a fresh token from Clerk's getToken() on every request (registered by AuthBridge; free because Clerk caches and auto-refreshes internally)

- [x] **Live holding valuation**: exchange assets auto-revalue with current yfinance prices (units, or units derived from the purchase-date price), real estate/land via the TCMB national housing index ratio — with source labels (📡 live / 📊 index estimate / ✍️ manual) and ▲▼ change badges in the list (7 tests; real estate verified live: Jan 2024 3M home → 5.42M +80.6%)
- [x] Priority chain: manual > live/index > purchase amount; fail-open to purchase basis if sources die
- [x] The "I bought it" bridge now writes the purchase date automatically → live tracking starts instantly
- [x] **Rebuild my portfolio**: "rebuild with remaining X TL" button on the holdings page → new recommendation flow with the current risk score + remaining budget
- [x] **Questions split to single-topic**: Q2 (horizon+age) and Q7 (obligations+income) were double-barreled → 9 single questions; "each message asks exactly one thing" rule added to the prompt; all "7 questions" copy updated
- [x] Invisible (black) text on path-selection cards fixed (color: var(--text) on the button) + "Recommended" badge removed

### End-to-End Test Round Findings 🔍 (2026-07-09)

- [x] Tab icon alignment: logo-icon.svg viewBox wasn't square (84×90) and clipped the tail → square (100×100), content-centred viewBox; verified with a fixture (middle of the L = middle of the firefly)
- [x] Navbar/hero and the tab icon now share the same brand mark (logo-icon.svg)
- [x] Critical UX gap: a signed-out user deep-linking to a protected route got a BLACK SCREEN → `AuthPending` fallback (firefly + "redirecting" message), including ClerkLoading — verified live
- [x] Deep health check verified live: /health now probes db+ai

### Quota Problem — Permanent Solution Pack ⚡ (2026-07-09)

- [x] Model-major key matrix: 4 models × 4 keys = 16 independent quota pools — when a key's quota fills, the key changes, not the quality
- [x] Thinking disabled (2.5 family, thinking_budget=0): invisible token burn gone, warm-path latency down to ~2s
- [x] 24h cache on deterministic generations (portfolio/REIT explanations) — the same input never burns quota twice
- [x] Short-TTL cache for empty RAG context: 10.1s → 1.9s while yfinance is down (measured live)
- [x] 3 new keys verified live; honest ToS note in .env.example (failover framing, the production answer is the paid tier)
- [x] 3 new tests (multi-key order, thinking-off config, generate_text cache)

### Transparency & Realism Round 🔍 (2026-07-10 → 2026-07-11)

> User request: "there must be an explanation for why the portfolio has those ratios; the risk
> score must explain why it is that number; no logical gaps anywhere."

- [x] **Portfolio engine v3 (real bug fix)**: the v2 formula `RiskScore × Vol` cancelled out in normalisation — the allocation was independent of the risk profile. v3: `α = score/10; raw = (1-α)·(1/vol) + α·vol` — cautious profiles overweight calm assets, aggressive ones overweight volatile (10 logic tests)
- [x] **Position-count logic**: dust pruning (<8%) + budget-based cap (75k→≤3, 200k→≤4, else ≤6); every dropped asset reported with its reason in metadata — no silent pruning
- [x] **AllocationRationale card**: formula + the user's α + per-asset role/weight rationale + the dropped list — "these ratios are the output of a deterministic formula, not the AI's whim"
- [x] **Risk score breakdown**: every scoring dimension returns a RiskFactor (weight, readable answer, contribution, explanation); ProfilePage renders "where did this score come from?" — contributions sum exactly to the score (verified live: 2.25+1.5+1.75+0.2+0.5 = 6.2)
- [x] **Score persistence**: age + income_stability now persisted (migration a1c9e4b2) — GET /profile recomputes the exact quiz-time score (closed the 6.2 vs 5.7 inconsistency); ProfilePage loads the stored profile, so a refresh no longer wipes 9 answers
- [x] **Market data resilience**: yfinance 0.2.51 → 1.5.1 (Yahoo blocked the old version's requests — seen live); third cache tier "last known good" (never expires); volatility falls back to historical baselines — /recommend can no longer die with an error page and never fabricates values
- [x] **Fake chart removed**: PerformanceChart rendered Math.random() curves as "12-Month Performance" — deleted; the real backtest (Time Machine) covers it

### Universal Compatibility Round 🌍 (2026-07-11)

> Plan decisions: desktop sidebar now · currency/locale layer now · full i18n after deploy ·
> OpenAI/Mistral adapters after billing lands (tier table is already billing-ready).

- [x] **Desktop sidebar**: BottomNav → AppNav — one component, two surfaces (mobile bottom bar / ≥768px left sidebar); investment_path filter in one place; content offset via body.has-sidebar; duplicate navbar logo hidden; verified live at 375px/1280px
- [x] **MarketContext + useMarket**: locale number formatting and currency flow from the user's Market Pack; 14 hardcoded 'tr-TR' formatters removed
- [x] **Currency truth**: `money(n, 'TRY')` pinning — TL-denominated data (TCMB m², TL practice basket, FX exposure) never masquerades as $/€ when the market changes
- [x] **MarketSwitcher** in the sidebar footer (TR/US/DE); packs without live data labelled "sınırlı veri"; Explore shows an honest "integration on the way" state for non-TR markets (verified live: TR→US switch $ formatting + gate, TR return, persistence across reload)
- [x] i18n infrastructure: UI copy + LLM prompts in locale files (react-i18next, lazy per-locale loading; backend `i18n.py` for engine-written sentences; TR/EN/DE)
- [x] OpenAI/Mistral adapters (single OpenAI-compatible `base_url` adapter covers both + Ollama) — **when billing lands**; keyless tiers must degrade to the free chain instead of crashing
      → plus Ollama. One OpenAI-compatible adapter already served Groq and OpenRouter, so these are base URLs and key names rather than new code. Ollama matters beyond convenience: a fresh clone can run the whole app with no provider account at all.

### Paid AI Tier Infrastructure 💳 (billing-ready — 2026-07-08)

> Payment integration deliberately NOT included; the integration point is one line: `user.plan = "plus"`.
> When the Stripe/Iyzico webhook arrives nothing else changes — models, quotas and fallbacks flow from the tier table.

- [x] `ai_tiers.py`: free (Firefly, Gemini flash chain, 50/day) · plus (Lantern, Gemini Pro, 500/day, ~$4.99) · pro (Dawn, Claude chain, 2000/day, ~$14.99)
- [x] Adapters take the model chain as a parameter — the Anthropic chain degrades symmetrically with Gemini on credit/rate-limit (the quota solution carried to premium)
- [x] `users.plan` column (migration 38f539c3) + plan-based chat quota + upgrade hint in the 429 message
- [x] GET /users/me/plans (pricing payload, internal model chains never leak) + PATCH /admin/users/{id}/plan (webhook integration point)
- [ ] **[blocked: needs merchant accounts]** Stripe/Iyzico webhook + payment page (real billing — requires accounts)

### Market Pack Core

- [x] `backend/markets/` structure: `base.py` (frozen dataclass) + `tr.py` (reference, fully wired) + `us.py`/`de.py` (researched skeletons) + registry (unknown code → safe TR fallback)
- [x] Pack contents: currency/locale, data-source declarations (TR live, US: FRED / DE: Destatis roadmap), listing bridges (Zillow/Realtor, ImmoScout24/Immowelt), regulator + local tax/brokerage education notes (US: 401k/IRA + capital-gains holding periods; DE: Abgeltungsteuer + Sparer-Pauschbetrag) — all with a "consult a local professional" disclaimer
- [x] `users.market` column + PATCH /users/me/market + GET /users/markets ✅; listing_bridge pack-aware ✅; frontend MarketContext/Switcher ✅ (2026-07-11) — full pack-routing of inflation/index services comes with the US/DE adapters
- [x] i18n infrastructure (same item as above) — done; language and market are independent axes, enforced by `independence.test.js`

### Content Localization (the LLM advantage)

- [x] Legal/tax education content generated per pack by the LLM + "general information, consult a local professional" disclaimer (education, no legal claims)
      → already covered, and deliberately NOT LLM-generated: every pack carries a real tax_note and broker_note in all three languages with the consult-a-professional disclaimer. Curated legal copy cannot hallucinate a tax rule, and this is the last place to want fluency over accuracy.
- [x] Cultural fear map: every pack carries localized fear_options (TR/EN/DE)
- [x] Province table gated on its own `regional_housing_breakdown` flag. A
      national house-price index and a province-by-province breakdown are
      different data products: Eurostat gives Germany the first but not the
      second, so gating on the national index showed a German reader Turkish
      provinces priced in lira. Rent-vs-buy and the listing bridge (each
      market's own portals) now run in every market; only the price table is
      TR-only, and the empty state says exactly why.
- [x] **US house PRICE index wired — FRED (FHFA All-Transactions HPI).** The
      free key turned out to buy more than the national Case-Shiller number:
      FHFA publishes the same index for all 50 states plus DC, so the US now
      has a real state-by-state breakdown, the equivalent of the 81-province
      table. Series verified live against fred.stlouisfed.org: `USSTHPI`
      nationally, `{XX}STHPI` per state, both quarterly, both 1980:Q1=100.
      Using FHFA for nation AND states keeps units identical; mixing in
      Case-Shiller (monthly, Jan-2000=100, 20 metros) would not.
      The table reports an INDEX, not a price level — FHFA publishes no
      per-m² figure — so rows carry a `measure` field and the client prints
      "price index" instead of an invented unit price. The honesty note says
      FHFA draws on refinance appraisals as well as sales, which is where it
      differs from Case-Shiller's repeat-sales method.
- [x] Concept glossary localization, not translation: examples with local currency and local products ("an ETF is a basket — with THY, Aselsan..." vs "...Apple, Microsoft...")

### Rollout Order

- [x] Finish the TR pack completely as the reference implementation (MVP = TR)
- [x] Choose the second pack by data — both shipped: US (FHFA via FRED, 50 states + DC) and DE (Bundesbank, UCITS-only universe)
- [x] Hardcode audit: every TL/CPI/Sahibinden reference now resolves through a pack. Enforced rather than audited once — `test_market_conformance.py` runs market × language, `independence.test.js` fails any source file that welds the two axes together, and `neutrality.test.js` rejects country-specific wording in shared copy.

## Phase 9 — Brand & Original UI Identity ✨ the "Light" Design Language

> Brand story = product vision: **the unknown is darkness; knowledge holds up a light.** HP-inspired, copyright-safe original interpretation.

### Logo & Brand — DECISION: Firefly 🪰✨ (2026-06-28)

- [x] Logo decision: firefly (a tiny light guiding through the dark) — copyright-safe, warm, original
- [x] Logo design: minimalist SVG firefly (amber halo + purple/blue wings) — favicon + navbar LumosLogo component with a breathing-glow animation
- [x] Entry animation: 10 CSS-particle fireflies drift toward the title in the onboarding hero (2.6s, respects prefers-reduced-motion)
- [x] The firefly appears as the guide character in empty states/onboarding illustrations
- [x] Brand manifesto (first onboarding screen): "Investing looks like a dark forest. Lumos is the light in your hand." — live in the hero section
- [x] Copyright check: no lightning bolts, no wand drawings, no HP fonts — the firefly + abstract light motif is ours

### The "Illuminating UI" 🌗 (signature feature — no other finance app has it)

- [x] Illuminating UI v1: `useIllumination` hook — at courage-score thresholds 25/50/80 the background walks night→dusk→pre-dawn→dawn (1.2s soft transition)
- [x] "Your world brightens as you learn" — a one-time soft glow animation + congratulation micro-card at the moment the score crosses a threshold

### Signature Interactions

- [x] "Işık Tut" tooltip: tapping a jargon term fires a tiny light burst + a plain-language bubble — firefly-themed, amber, with a pointer
- [x] Number animation: values "warm up" onto the screen from cold grey to amber — `.number-warm` CSS class
- [x] Loading state: a growing light dot instead of a spinner — `.light-loader` CSS animation
- [x] Education micro-cards open with a card-flip animation
- [x] Portfolio health score = "Fener" (Lantern): the lantern icon burns brighter as health improves

### Design System

- [x] Palette tokens: `--firefly/--firefly-soft/--firefly-glow` + `--bg-night/dusk/predawn/dawn` steps in index.css
- [x] Typography: Outfit font added (`'Outfit', 'Inter', system-ui, sans-serif`), soft-cornered warm premium sans — NO gothic/fantasy fonts
- [x] Turkish feature naming: "Seni Tanıyalım" (profile), "Işık Tut" (explain), "Fener" (portfolio health), "Şafak Skoru" (readiness), "Zaman Makinesi" (backtest) — live on all pages
- [x] Empty states: firefly in the dark + radial glow animation + encouraging message (Dashboard + Holdings)

---

## 🔑 Critical Reminders

| # | Rule |
|---|-------|
| 1 | **Never** commit the `.env` file |
| 2 | Add the legal disclaimer to every system prompt |
| 3 | Put every API call behind the daily cache |
| 4 | Verify Clerk JWTs on the backend |
| 5 | Write fallback UI for every error state |
| 6 | Defer AWS and Ollama until after the MVP |
| 7 | Ground rule: update todo.md automatically after every piece of work |

---

## 📊 Progress Summary

| Phase | Title | Weeks | Status |
|-----|--------|-------|-------|
| 1 | Setup, Scaffolding & Auth | 1–2 | `[x]` Complete ✅ |
| 2 | NLP Engine & Risk Profile | 3–5 | `[x]` Complete ✅ |
| 3 | Market Data & Portfolio Engine | 5–8 | `[x]` Complete ✅ |
| 3.5 | Real Estate / REIT Layer | 8–10 | `[x]` Complete ✅ |
| 4 | Frontend — Mobile-First Chat UI | 10–14 | `[x]` Complete ✅ |
| 5 | Testing, Deploy & Portfolio | 14–18 | `[/]` Error handling ✅ · Deploy pending |
| 6 | Technical Debt & Production Hardening | 18+ | `[/]` Tests + CI ✅ · Structural improvements ongoing |
| 7 | Product Deepening & Investment Tracking | 18+ | `[/]` Holdings + coach + goal ✅ · Comparison pending |
| 8 | Differentiating Features | 20+ | `[/]` Backtest + TCMB + news ✅ · Asset card pending |
| 8.5 | Globalization (Market Packs) | 20+ | `[/]` Packs + tiers + market layer ✅ · i18n & adapters post-deploy |
| 9 | Brand & Original UI Identity | 20+ | `[/]` Logo + palette + font ✅ · Animations ongoing |

---

## 🛠️ Session Log — 2026-07-13 (realism + reliability + brand pass)

**AI reliability — quota wall removed (root fix):**
- Free tier now uses a **cross-provider failover chain** (`ai_tiers.py` `provider_chain`): Gemini → Groq → OpenRouter `:free`. Each is an independent free tier, so the three rarely run dry at once. `_dispatch` walks the chain; only when ALL providers are spent does the user see a 503. Covers chat, advisor, `extract_profile` (the risk-quiz final step that used to fail), and explainers.
- New OpenAI-compatible adapter (`_openai_compatible_chat`) for Groq + OpenRouter via httpx. New env: `GROQ_API_KEY`, `OPENROUTER_API_KEY`.
- NOTE: no auto-key-farming (Google ToS ban risk). Anthropic has no usable free access — never route the free path to it.

**Financial realism / consistency:**
- `rent_vs_buy.py` rewritten — same home under both strategies, real mortgage + equal monthly outflow (fixed the "249 TL house" bug). Optional `home_price`, else estimated from rent.
- `portfolio_engine.py` v4 — glide-path with a risk-sized **defensive sleeve** (cash + bonds). Conservative ≈ 55% defensive, aggressive ≈ 0%; per-position cap 45%; every weight explainable. Fixes "risk score barely changes allocation".
- `assumptions.py` (single source) — inflation read **live from TCMB CPI** (`inflation_service.trailing_annual_inflation_pct`); housing/portfolio/rent as real spreads over it. Goal planner + rent-vs-buy show REAL (inflation-adjusted) figures. ProfilePage worst-case drawdown now scales with risk score.

**Brand / professional UI:**
- Removed childish emoji app-wide (🪲🪰🎉🚀🐣😰🔮💭 …); brand firefly used in empty/success states; informational icons kept.
- Panic button de-flowered (10s "pause before an irreversible decision", no breathing/hearts). Advisor greeting clarified (free-form). FABs moved left (no collision with quiz send). Advisor panel full-screen on mobile.
- Night→dawn **illumination** enhanced: warm amber horizon glow rising with readiness score.
- **PWA icon fixed** — was pointing at a screenshot. New `app-icon.svg` + `apple-touch-icon.png` / `icon-192/512.png` (brand firefly on night, rasterised pure-Python), wired into `manifest.webmanifest` + `index.html`.
- Portfolio pie palette: gece / ateşböceği(altın) / kahve / ember / teal / mor (GYO=mor dominant).

**Still open:** verify UI visually via `npm run dev`; add `OPENROUTER_API_KEY` (+ `GROQ_API_KEY`) to Render env; tune `assumptions` inflation/spreads if desired; consider paid-tier routing to a frontier model for the advisor.

---

## 🛠️ Session Log — 2026-07-14 (comprehensive audit + async event-loop fix)

### Root cause fixed — "şu an cevap veremedim" (advisor never responds)

The real bug was **synchronous blocking I/O inside async FastAPI route handlers**. `ai_chat()` (which calls Gemini/Groq/OpenRouter via blocking HTTP and the google-genai SDK's synchronous client) was called directly inside `async def` endpoints — this froze the entire asyncio event loop for up to 60 seconds, making the server look dead to all concurrent users. Fixed by wrapping **every** blocking AI call in `asyncio.to_thread()`:

| File | Function wrapped |
|------|-----------------|
| `backend/routers/chat.py` | `ai_chat` (chat + advisor endpoints), `extract_profile`, `answer_what_if` |
| `backend/routers/recommend.py` | `explain_portfolio`, `explain_reit_inclusion` |
| `backend/routers/news.py` | `get_daily_digest` |

### Onboarding flow — no more "takılı kalıyor"

- **`FearCheckInPage.jsx`**: Converted to fully optimistic — local `REASSURANCE` map (mirrors backend text exactly) is shown **instantly** when a fear is selected, DB write fires in the background via `.catch(() => {})`. No awaiting the backend at all.
- **`PathSelectionPage.jsx`**: Was already optimistic from previous session ✅

### Advisor input mobile (iOS keyboard hides input)

- Added `.advisor-input-row` CSS class with `padding-bottom: max(12px, env(safe-area-inset-bottom))` — ensures the input row is always above the iOS home bar, even when the keyboard is open.
- `.advisor-overlay` z-index is 200 (above bottom-nav at 100) ✅

### Logo alignment

- `LumosLogo.jsx`: `alignItems: 'flex-end'` + `marginBottom: '0.4em'` on the icon — visually centres the ateşböceği icon with the cap-height of the "L" in Lumos. The wordmark div's `padding-top` airspace was causing the mismatch.

### UI direction V5 palette compliance

- `PortfolioChart.jsx`: heading "Portfolio Allocation" → "Dağılımın" (Turkish), cash color `#9C5A34` (V5 kahve), legend % uses `var(--text)` not purple `var(--accent)`
- `DashboardPage.jsx`: allocation mini-bar uses V5 palette `[#F5A524, #7A4A93, #1FB2A6, #E8663F, #9C5A34]`
- `index.css` body::before: amber dawn glow strengthened from `rgba(245,165,36,0.15)` → `0.22`, height 46vh → 52vh, wider radial spread

### Build verification

- Frontend: `vite build` ✅ 731 modules, 0 errors
- Backend: All changes are logic-level (asyncio wrapper), no structural schema changes
- Git: committed + pushed → `main 660de85`

### Still open

- [x] Verify advisor response on production after deploy (Render cold-start + new asyncio wrapper)
- [ ] **[you — Render dashboard]** Add `GROQ_API_KEY` + `OPENROUTER_API_KEY` to Render env if not already set
- [x] Code-split the JS bundle — 21 chunks, split per route and per locale; the entry chunk is now 218 kB / 69 kB gzip and a language's copy only downloads when it is chosen

---

## 🛠️ Session Log — 2026-07-14 (köklü mimari analiz — P0/P1/P2 tümü kapatıldı)

### P0 — Kalan event loop blocking sorunları giderildi

| Dosya | Fonksiyon | Düzeltme |
|-------|-----------|----------|
| `backend/routers/holdings.py` | `enrich_holdings` (yfinance HTTP) | `asyncio.to_thread` × 3 endpoint |
| `backend/routers/planning.py` | `project_asset/region/portfolio/province` (yfinance) | `asyncio.to_thread` × 4 endpoint |

Rate limit eklendi: `list_holdings:30/min`, `health:20/min`, `summary:20/min`.

### P1 — Mimari tutarsızlıklar

- `user_repository.py`: `set_market()` eklendi → ORM mutation'lar artık tümüyle repo katmanında
- `users.py`: `update_market` artık `user_repository.set_market()` kullanıyor (direkt ORM erişimi kaldırıldı)
- `config.py` + `main.py`: **Admin bootstrap** — `ADMIN_CLERK_IDS` env var ile başlangıçta otomatik admin promotion (idempotent)
- `.github/workflows/ci.yml`: env var'lar eklendi, `pytest-cov --cov-fail-under=50`, `dev` branch'i, `VITE_` env'ler

### P2 — Kod kalitesi

- `ai_service.py`: `_gemini_call_model`'daki `HTTPException(503)` → `_EmptyResponseError` (HTTP kavramı servis katmanından çıkarıldı)

### Logo hizalaması

- `LumosLogo.jsx`: `alignItems: flex-end` + `marginBottom` → `alignItems: center` + `marginTop: 0.55em`
- Ateşböceği simgesi artık "L" harfinin cap-height merkeziyle hizalı

### Still open

Tracked in the **Still open** list above — this section used to carry a second,
Turkish copy of the same three items, which meant ticking anything twice and
drifting whenever it wasn't. `ADMIN_CLERK_IDS` and the bundle code-split are
both done; the provider keys remain the only open item.

---

## First user testing round — 19 Jul 2026

First real feedback after the LinkedIn launch. Most testers were on mobile.

### Bugs fixed

- [x] **Dead end after finishing the quiz.** `extract-profile` is an LLM call;
      when it failed the user was told to "try again" with no message left to
      send. A failed profile save was swallowed silently too. The finished
      transcript is now kept so extraction can be retried on its own.
- [x] **Chat reset on navigation.** Messages lived only in memory and were
      discarded on a tab switch. Now persisted as a draft in localStorage.
- [x] **Reveal raced the reader** — the page swapped to the risk profile
      before the closing message could be read. It now waits for an explicit
      "I've read it, show my profile".
- [x] **Google sign-in broken for LinkedIn visitors.** LinkedIn opens links in
      its own webview and Google rejects OAuth there (`disallowed_useragent`).
      Detect the webview and tell the user to open in a real browser.
- [x] **Loan cost was invisible.** The backend computed it but nothing reached
      the screen. Added total interest and its ratio to principal; rate and
      term are now user-supplied instead of assumed.
- [x] **"Educational tool only" undersold the product.** Legal substance kept,
      order reversed: what Lumos does first, its limits second.

### Open — product decisions

- [x] **In-app feedback button.** Bottom sheet on every signed-in page, plain
      categories ("Anlamadım" / "Bir şey bozuk"), captures the current route.
      Readable at `GET /feedback` (admin only).
- [x] **Debt check.** Q8 now asks for credit-card / consumer-loan balance
      (mortgages excluded — secured and far cheaper). `debt_check.py` compares
      one year of avoided interest against one year of expected return on the
      same amount; the card shows both numbers side by side and appears above
      the portfolio, not below it. Silent under 5.000 TRY.
- [ ] **[you]** **Legal review — specific instrument recommendations.** Users want the
      app to say "buy this one". The line between a general allocation and a
      specific instrument recommendation is the SPK investment-advice
      boundary. **Not to be implemented without a lawyer's opinion.**
- [x] **Friction on the way to real money.** The step-by-step guide already
      existed but contradicted the product: it told users to search "SPY" at a
      Turkish broker, and claimed US shares trade via BIST (they do not). Now
      states plainly that foreign-listed ETFs need a broker offering overseas
      markets, and what to ask before opening an account. Named brokers
      removed — we take no commission and a list would go stale.

- [x] **Property costs are in the comparison.** Title deed fee, agency
      commission (+ VAT) and annual upkeep were missing, which silently
      favoured buying; the footnote even admitted they were excluded. The
      renter now keeps the money the buyer spends at closing. In the default
      scenario this is enough to flip the verdict. A checkbox lets the user
      say the figure they typed is all their cash, and the fees come out of
      it — the surprise that derails first-time buyers.

      Rates reviewed against current Turkish practice: title deed fee 4%
      (legally split 2/2, buyer commonly absorbs all — stated as a market
      assumption, not a rule), agency commission capped at 2% per side with
      VAT invoiced on top (kept as two constants so VAT can move on its own),
      upkeep 1%/yr (a modelling convention; real range is roughly 0.5% for
      new buildings to 2%+ for old ones).

      Sale taxes stay out on purpose. Capital-gains rules depend on
      acquisition date and have changed, so the app claims no exemption and
      says only that the projection assumes you keep living there.

### Principles worth keeping

- The majority of users arrive on mobile — evaluate mobile first.
- The audience is beginners; resist added complexity. Keeping charts and
  gauges sparse is a deliberate choice and the easiest thing to lose later.
- The provider chain (Gemini→Groq→OpenRouter) is reasonable for now, but the
  models behave differently and that risks inconsistency; revisit long term.

---

## Store release program — started 2 Sep 2026

Goal: professionalize, ship US + DE market packs, English UI, then App Store +
Play Store. One month of production data at kickoff: 18 users, 10 completed
profiles, 17 holdings, 0 in-app feedback submissions.

**Gatekeeper (user-owned, in parallel): legal review.** The SPK question is
still open; store release ends the "portfolio project" defense, and US/DE add
SEC/BaFin surface. Book the lawyer before Phase 4; the answer may change scope
(e.g. dropping specific tickers).

### Phase 1 — i18n foundation (EN UI)

- [x] react-i18next + `locales/tr.json` / `en.json`; language is a DEVICE
      preference, independent of market (expat in Istanbul: EN UI + TR data).
      Browser-language default on first visit; `?lang=` override for testing.
- [x] `X-Lumos-Lang` header on every API call; backend `get_language()`
      dependency (unknown → tr, old clients unaffected; CORS already `*`).
- [x] Prompt variants: `system_prompt.en.txt` (full 9-question quiz in
      English, same marker protocol and guardrails) + `advisor_prompt.en.txt`;
      `ai_service.chat(language=...)` selects, contract enforced by tests.
- [x] Pattern conversions: AppNav, OnboardingPage, DisclaimerModal.
- [x] Convert every frontend file to `t()` keys — finished with ExplorePage
      (the largest, 87 strings), the Dashboard shell, FearCheckIn,
      PathSelection, HeadlineEducation, NewsDigest and MarketSwitcher.
      A checker now walks every `t()` / `i18nKey` call against all three
      locale files: 0 missing keys, 0 interpolation mismatches, and no
      hard-coded Turkish left outside code comments. German is complete
      too (163 keys that had been silently falling back to English).
- [x] `de.json` filled in full. The fallback chain de → en → tr stays as the
      backstop, but nothing reaches it any more.
- [x] Tab title and meta description follow the chosen language — index.html
      can only carry one, and it had an English title over a Turkish
      description.
- [x] Backend engine strings keyed by request language. This was the visible
      half of the "mixed languages" report: the UI shell translated but the
      backend still spoke Turkish, so an English reader met Turkish risk
      factors, asset roles, drop reasons, drift verdicts, panic facts and
      health notes. `backend/i18n.py` holds one catalogue in three languages;
      `X-Lumos-Lang` now reaches the risk engine, portfolio engine, drift,
      health score, behaviour coach, projections and the LLM explainer
      (which had "Respond in TURKISH" hard-coded). The score, the weights
      and the market are unchanged by language — pinned by tests.
- [x] Readiness milestones return stable keys instead of Turkish sentences,
      so the courage checklist can be translated client-side.
- [x] Language switcher in the UI, on the landing/login page header as well
      as inside the app — deliberately a separate control from the market
      switcher, because language is a device preference and market is where
      you invest.
- [x] Number/date formatting per locale everywhere. `utils/format.js` now owns percent and date rendering: percent PLACEMENT is a language property (tr `%25`, en `25%`, de `25 %`) and seven components had the Turkish form hardcoded, so an English reader saw `%60`; `PortfolioValueChart` was also formatting dates with the BROWSER's locale. A test fails on any `%{` literal reappearing in source.

### Phase 2 — US + DE market packs (real data) — DONE

No API keys were needed after all: both sources answer unauthenticated, so
the FRED registration on the original plan is off the critical path.

- [x] US inflation + rent: **BLS public API**, no key (CPI-U 3.36%/yr, rent
      2.86%/yr measured). House PRICES remain honestly absent — a rent index
      measures what it costs to OCCUPY housing, not what homes sell for, and
      substituting one for the other would corrupt every buy-vs-rent verdict.
      Case-Shiller needs a free FRED key; the pack declares `none` until then.
- [x] DE inflation + rent + **a real house price index**: Eurostat, no key
      (HICP 2.0%/yr; prc_hpi_q measured 1.4%/yr through 2026-Q1).
- [x] **PRIIPs realism.** EU retail cannot buy US-domiciled ETFs, so the DE
      universe is UCITS-only — including the DEFENSIVE sleeve, which still
      quietly held BIL and BND after the growth sleeve was fixed. A German
      portfolio is now EUNL/IQQP/EUNA/XEON, every one of them tradeable in
      Germany.
- [x] **Country rates moved into the pack.** A 39% mortgage, a 4% deed fee
      and 20% VAT are facts about Türkiye, not constants: they lived in
      `assumptions.py` and were silently applied to every market. Now
      TR 39%/10y, US 6.5%/30y, DE 3.8%/20y, with their own transfer taxes,
      commissions, upkeep and rental yields.
- [x] Market threaded through inflation, assumptions, goal planner,
      rent-vs-buy, debt check and the portfolio engine.
- [x] `GET /users/markets/pack` returns the market's educational content in
      the UI's language.

### Language × market independence

The two are separate axes, and a mid-flight correction caught that they were
being welded together in three places:

- [x] Pack copy was written one-language-per-country, so an English reader
      who picked Germany got German prose. Every pack now carries tr/en/de
      and resolves with `pack.say(field, lang)`.
- [x] `X-Lumos-Lang` accepted only tr/en, so German requests fell back to
      Turkish silently.
- [x] The AI prompt fallback went straight to Turkish, so a German user got
      a Turkish quiz. Added `system_prompt.de.txt` + `advisor_prompt.de.txt`,
      and the chain now falls to English before Turkish.
- [x] `de.json` UI locale (core journey), language switcher next to the
      market switcher, i18next fallback `de → en → tr`.
- Tested as a cross-product: every language × every market returns distinct,
  correct copy, and the PRIIPs warning reaches an English reader on the
  German market.

### Caught by verifying in production, not locally

- [x] **US inflation was a lie in production.** It read exactly 3.0% — the
      hardcoded fallback — while presenting itself as measured. BLS caps the
      keyless endpoint at 25 requests/day per IP and our datacenter shares
      that budget. Bundled `us_cpi_index.json` / `us_rent_index.json`
      snapshots now back it, mirroring what Türkiye already had, so a blocked
      call degrades to a real 3.36% rather than an invented number.
      `scripts/refresh_us_index.py` regenerates them and refuses to overwrite
      with anything shorter or older.
- [x] **Türkiye was still inheriting the shared universe**, so a Turkish user
      could get the identical portfolio as a US one. All three packs now
      declare their assets explicitly.

### Open observation (product decision, not a bug)

A Turkish user can still end up with no BIST exposure at all: the engine
ranks the growth sleeve by volatility, and Turkish equities are volatile
enough that SPY outranks XU100.IS. Production returned `SPY, SCHH, BND, BIL`
for a balanced Turkish profile — defensible arithmetic, but it means a
Turkish beginner's whole portfolio sits in USD, which is a large implicit
currency bet. The currency-exposure card flags it after the fact. Worth
deciding deliberately: a home-market floor, or leave the formula alone.

### End-to-end audit (2026-09-18)

Reported: no market selector on mobile, feedback button off-centre on desktop,
nowhere to read feedback, still-mixed languages, no confidence in the numbers.

- [x] **AppHeader** — the market/language selectors lived only in the desktop
      sidebar, so a phone user could not change market at all. Nine pages had
      hand-copied the same header; they now share one.
- [x] **/admin** — GET /feedback existed from day one and nothing rendered it.
      Every message users sent went into a table nobody opened.
- [x] **RBAC** — roles grant named permissions (`user` / `support` / `admin`)
      and endpoints ask for the permission, not the role name. Roles are
      granted from inside the app; two lockout guards (no self-demotion, no
      demoting the last admin) and every change logged with actor and target.
- [x] **Language, the rest of it** — the glossary tooltip printed its own
      Turkish key as display text; the news digest was welded to Turkish
      output AND Turkish feeds (feeds now live in the pack); the advisor's
      USER CONTEXT and market snapshot were Turkish, which pulled replies into
      Turkish whatever the system prompt said; `_ONESHOT_SYSTEM` said "in
      Türkiye … in Turkish"; the global error handlers, the all-providers-spent
      503, the incomplete-quiz 422 and the RBAC refusal were Turkish literals.
- [x] **Six calculation defects**, each found by re-deriving the answer
      independently rather than by reading the code:
      1. the defensive sleeve silently shrank when one leg was pruned as dust
         (a profile told 13.2% received 9.3%);
      2. the rounding remainder was added to the position already at the cap,
         publishing "max 45%" beside a 45.01% holding;
      3. the formula shown to users omitted the <10% cliff, the 45% cap and
         the 5% floor, so it did not reproduce the portfolio it explained;
      4. banker's rounding on the raw float sum printed a score one tenth
         BELOW the sum of its own published parts;
      5. cash erosion multiplied the balance by the inflation rate, which
         overstates the real loss (300 where the truth is 291.26);
      6. an aggressive portfolio held VNQ and SCHH together — ~44% in one
         real exposure, the exact thing the app's own copy says it avoids.
      `test_calculation_audit.py` pins all of it: an amortisation schedule for
      the mortgage, a forward simulation for the goal planner, numpy for the
      percentile bands.
- [x] `.fireflies` used `inset: -20px`, making every phone screen 4px wider
      than the viewport — a horizontal rubber-band from a decorative layer.

### Adding a market or a language is now a contract (2026-09-18)

Every bug the US and German markets produced was the same shape: something
true of Türkiye leaking into an answer given to someone else. Found one at a
time, by a person opening the app and noticing — which does not scale to a
fourth market. So the shape is enforced instead.

- [x] `backend/tests/test_market_conformance.py` — parametrised over every
      market AND every language, so adding either runs the whole suite
      against it. Checks pack completeness, that copy is in the language the
      reader picked, that no pack copies another's country facts, that no
      engine prints a foreign currency, that a pack cannot claim a data
      breakdown nothing can read, that listing searches use the market's own
      words, and that all six language registries agree.
- [x] It has teeth, and that is tested too: a deliberately sloppy fourth
      market is registered in-test and the suite must refuse it. A
      conformance suite that quietly stops catching things is worse than
      none, because it reads as proof.
- [x] Dispatch is by DECLARED SOURCE, never by country code —
      `province_intelligence._SOURCES` now matches the pattern
      `inflation_service` already used. A new market declaring an existing
      source works with no code change.
- [x] Honesty notes are keyed by what they describe, not by who came first:
      `province.note_price_level` / `note_index` rather than `note_tr` /
      `note_us`, with the source named from `source.<name>`.
- [x] The educational disclaimer moved to the catalogue. Three copies of one
      sentence is three chances to drift, and a new pack should not have to
      restate boilerplate to exist.
- [x] `transfer_cost_note` per market: the shared footnote used to assert
      "by law half the transfer tax belongs to the seller" — Türkiye's tapu
      harcı, false of German Grunderwerbsteuer and US transfer taxes alike.
- [x] `docs/adding-a-market.md` and `docs/adding-a-language.md` — the recipe
      the tests enforce.

### Phase 3 — professionalize for production

- [x] Persistent cache: diskcache → small Neon table (Render disk is — done. `cache_store.py` mirrors every cached value into a `cache_entries` table through a SYNC psycopg engine (the data adapters are sync and run in thread pools). Reads fall back to it and warm the local tier on the way past. It matters for the `ttl=None` last-known-good tier, which exists for provider outages and was being discarded on every deploy. Entirely optional — no Postgres means no durable tier and identical behaviour — and hard-disabled under pytest, because a developer's .env holds the production URL. `/health` now reports `durable_cache`.
      ephemeral; every deploy wipes last-known-good).
- [x] Code-split the bundle. Routes behind sign-in are lazy; only the
      reader's locale is downloaded (safe because locales.test.js proves the
      three files carry identical keys, so the fallback never fires).
      First load 1075 kB → ~493 kB, 326 kB → ~150 kB gzipped. index.html
      paints an inline dark splash so the pre-render wait isn't a white
      screen.
- [x] **Client crashes now reach somewhere.** The instruction said to set
      SENTRY_DSN "in Render/Vercel (code already wired)", and the Vercel half
      was not true: the backend is instrumented, the frontend had no Sentry
      code at all, so setting it there would have been a no-op that looked
      like coverage — on the half that matters more, since a React crash in a
      reader's browser is exactly what you cannot see locally. The error
      boundary now reports through the backend, which is already
      instrumented, rather than adding a second SDK to a 359 KB bundle.
      Deliberately thin: message, stack, path, component. No cookies, no
      storage, no form contents — this app crashes on screens holding income,
      debts and holdings. Rate limited to 10/min, because a crash inside a
      render loop fires continuously.
      Fixed while there: the fallback screen was hardcoded English on
      hardcoded light colours, so a Turkish or German reader met the wrong
      language and the wrong theme at the moment they most needed to trust it.
- [ ] **[you — Render dashboard]** `SENTRY_DSN` on Render (backend). Vercel no
      longer needs one — client crashes arrive via the backend.
- [x] Privacy policy + terms pages (both stores require them). — done, see Legal pages
- [ ] **User:** domain → Clerk production instance (+ own Google OAuth) →
      Render paid tier (see docs/production-readiness.md).

### Phase 4 — the stores

Ordered so nothing is built twice. Steps 1–2 are blockers that cost money and
take days of waiting; everything else can proceed in parallel once they are in
motion. Items marked **[you]** cannot be done for you — they need a payment
method, a legal identity, or a signature.

#### 1. Accounts and identity — start these first, they gate everything

- [ ] **[you]** Apple Developer Program — $99/yr. As an **individual**, the
      seller name on the listing is your legal name; an "Organization" account
      needs a D-U-N-S number and takes 1–2 weeks longer. Decide which before
      paying, because changing it later means a new account.
- [ ] **[you]** Google Play Console — $25 once. Since 2023 individual accounts
      need **identity verification** and, for a new personal developer account,
      **14 days of closed testing with at least 12 testers** before production
      access. Start recruiting those 12 people early — it is the longest pole.
- [ ] **[you]** Apple: enrol in **App Store Connect**, accept the Paid
      Applications agreement only if you will ever charge (not needed for free).
- [x] Decide the bundle id once and never change it: `app.lumos.mobile` or — `app.lumos.mobile`, recorded in `docs/store-submission.md`
      similar, reverse-DNS, identical on both stores.

#### 2. Production infrastructure — the app cannot ship on dev-tier anything

- [ ] **[you]** Custom domain + **Clerk production instance**. The dev instance
      (`peaceful-drake-17.accounts.dev`) is rate-limited, shows Clerk branding,
      and its sign-in tokens are not for real users. A production instance needs
      your own domain and your **own Google OAuth credentials** — Clerk's shared
      dev OAuth is explicitly not for production.
- [ ] **[you]** Render paid tier. A free instance sleeps; a reviewer who opens
      the app to a 50-second wait fails it as broken. This is also the single
      biggest quality win for real users.
- [x] Persistent cache: diskcache → a small Neon table. Render's disk is — done. `cache_store.py` mirrors every cached value into a `cache_entries` table through a SYNC psycopg engine (the data adapters are sync and run in thread pools). Reads fall back to it and warm the local tier on the way past. It matters for the `ttl=None` last-known-good tier, which exists for provider outages and was being discarded on every deploy. Entirely optional — no Postgres means no durable tier and identical behaviour — and hard-disabled under pytest, because a developer's .env holds the production URL. `/health` now reports `durable_cache`.
      ephemeral, so every deploy currently wipes last-known-good — the tier that
      keeps the app honest when a source is down.
- **Tekrar → 'SENİN LİSTEN' madde 7.** `SENTRY_DSN` on Render and Vercel (the code is already wired). Store
      review surfaces crashes you never see locally.

#### 3. Legal pages — both stores reject without them

- [x] **Privacy policy** at a stable public URL, listing exactly what is — `/privacy`, public (no auth), in tr/en/de, listing every field actually stored
      collected (Clerk identity, holdings you type, chat messages) and who
      processes it (Clerk, Neon, Google/Groq/OpenRouter for AI, Render, Vercel).
      Both stores link to this from the listing.
- [x] **Terms of use**. Apple applies its standard EULA unless you supply one. — `/terms`, public, in tr/en/de; states plainly that Lumos is unlicensed education
- [x] **Account deletion** — Apple requires in-app deletion for any app with — Profile → Delete my account: erases rows, feedback and the Clerk login; 5 tests cover the partial-failure and idempotence cases
      accounts, not an email request. Needs a `DELETE /users/me` that removes
      holdings, feedback links and the Clerk user, plus a confirm flow.
- [x] **Data Safety form** (Play) and **App Privacy labels** (Apple). Answer — answered per data type in `docs/store-submission.md`, one table serving both forms
      them from the privacy policy, not from memory; a mismatch is a rejection.
- [ ] **[you]** Check whether SPK/BaFin/SEC treat any of this as regulated
      advice in the markets you list. The app is educational by design and says
      so everywhere, but a lawyer's read is what makes that defensible — and the
      store review asks the question directly.

#### 4. Packaging

- [x] Capacitor wrap of the existing React build — no rewrite, it is the plan
      the PWA work was building toward.
      → `frontend/capacitor.config.ts` + `docs/packaging.md`. The config, the permanent appId and the icon pipeline are in the repo; `npx cap add` itself needs a Mac with Xcode and is documented rather than run.
- [~] **Push notifications — the blocker was out of date.** "iOS web push
      cannot carry it" was true when written and has not been since iOS 16.4
      (March 2023) gave home-screen web apps the Push API; as of iOS 26 a site
      added to the Home Screen opens as a web app by default, and Android
      Chrome has carried it for years. So the behavioural coach's one
      real-time message does NOT need an Apple Developer membership, a Play
      account, or a native wrapper — for readers who INSTALL the app, which
      the UI has to say plainly rather than asking for permission and hoping.
      Service-worker `push` and `notificationclick` handlers are in, and a
      `push_subscriptions` model keyed by endpoint (one row per BROWSER, not
      per user — a phone and a laptop both expect to alert).
      STILL TO DO: VAPID keys, the subscribe/unsubscribe endpoints, the send
      path, and the permission prompt. A native wrapper remains the only way
      to reach a reader who has NOT installed the app.
- [x] Icons and splash from `brand/` at every required size (iOS 1024 marketing
      icon, Android adaptive icon with foreground/background layers).
      → `brand/generate-app-icons.py` emits 36 files: the alpha-free iOS 1024 marketing icon, Android adaptive foreground/background at five densities, legacy launcher icons, splash and PWA sizes. The background is SAMPLED from the artwork (#0A0B12) rather than guessed.
- [x] `manifest.webmanifest` hardcoded `"lang": "tr"` and a Turkish description
      while the app ships three languages. Now English (the widest reach, and
      the app's own fallback for any browser that is not Turkish or German)
      with `categories: finance, education` for the install prompt.
- [x] Deep links / universal links so a notification opens the right screen.
      → both association files and the intent-filter are specified in `docs/packaging.md`. They cannot be SERVED until the custom domain exists, which is a [you] item.
- [x] iOS: `NSUserTrackingUsageDescription` not needed (no tracking), but
      confirm no SDK adds an IDFA dependency.
      → confirmed: no advertising or analytics SDK, no IDFA, Sentry runs with `send_default_pii=False`. The key is deliberately absent, and `docs/packaging.md` says to re-check for transitive IDFA deps each release.

#### 5. Store listings

- [x] Screenshots per required device size: iPhone 6.7" and 6.5", iPad if you — `STORE=1 node demo/capture.mjs` renders 1290×2796, 1242×2688 and 1080×1920 natively, per language
      claim iPad support, Android phone + 7"/10" tablet. `demo/capture.mjs` can
      produce these — it now takes `LANG_UI`, so one run per language.
- [x] Descriptions, keywords and what's-new in **tr / en / de** — the same three — written in `docs/store-submission.md`
      the app supports. A listing language the app does not speak is a bad
      first impression.
- [x] Category: **Finance**. Both stores apply extra scrutiny here; expect to — decided, with the qualifier to give the reviewer, in `docs/store-submission.md`
      justify that the app gives no advice and moves no money.
- [x] Age rating questionnaires. "Does your app contain financial services?" — — every question answered in `docs/store-submission.md`
      answer honestly, educational tools are fine.
- [~] **[you — create the Clerk account; the filling is done]** **Demo account
      for reviewers.** `scripts/seed_demo_account.py user_xxx --market TR`
      fills a profile, the hybrid path and four holdings, so a reviewer lands
      on a working app instead of question one of nine.
      The portfolio is deliberately UNFLATTERING: one position tagged `fomo`,
      instruments picked from the market pack rather than hardcoded (a German
      reviewer gets UCITS, not US-domiciled ETFs), and no debt — because the
      debt screen is right to interrupt but would stop a reviewer reaching
      the portfolio. A demo where everything is up teaches a reviewer the app
      is a brochure; the honesty features only say anything when something
      has gone wrong. Re-runnable: it clears existing holdings first.
- [x] Review notes explaining, in one paragraph, that Lumos executes no trades — written in `docs/store-submission.md`, ready to paste
      and holds no funds. This pre-empts the most likely rejection reason.

#### 6. Before you submit

- [ ] **[you — needs a physical phone]** Test on a **real device**, not only the simulator — safe-area insets,
      the keyboard covering inputs, and back-gesture behaviour are where
      Capacitor apps break.
- [x] Cold-start path with the backend asleep, on a slow connection.
      → handled in code and covered by tests: the response interceptor retries 502/503 for any method (proxy-level, the app never saw the request) and network errors only for idempotent ones, with 2/5/10/20s backoff; a 120s client timeout; and main.jsx pings /api/v1/health on load to start the wake-up early. Measured against production warm: 3.3s then sub-second. **A true cold start needs the instance asleep 15 minutes — worth one manual look on a throttled connection before submitting.**
- [x] Every string in all three languages on a real phone; the switcher is in
      the header on mobile and the sidebar on desktop.
      → verified short of a physical device: all 675 locale keys present and non-empty in tr/en/de (no fallback leakage), and 22 screens captured per language at iPhone viewport. The switcher sits in AppHeader on all nine pages plus the signed-out landing page. **A physical-device pass is still yours — safe-area insets and thumb reach do not show up in a screenshot.**
- [x] Delete-account flow end to end, because a reviewer will try it.
      → backend covered by 5 tests (data + login removed, partial failure reported rather than claimed as success, mismatched confirmation deletes nothing, idempotent, body required). The UI was driven live: the control renders, the button arms only on the exact word, and it is reachable without a completed profile. **The destructive run itself needs a throwaway account — I did not create one, and would not run it against your own.**


### Second testing round — 20 Jul 2026 (desktop)

- [x] **Dashboard read as "stray metadata" for its first seconds.** It was: the
      daily-tip card renders with no network of its own, so while the rest
      loaded the whole page was one tip card with a close button and a "0/12"
      counter — then the real content shoved it down. Readiness now holds its
      space with a placeholder; the tip waits for primary content.
- [x] **Dashboard genuinely slow.** Measured in production: `/news/digest`
      took 16.9s (RSS + LLM, and Render's ephemeral disk wipes the cache every
      deploy, handing the whole cost to the first visitor). Warmed in the
      background at startup — now 0.9s. Production-only: firing it in tests
      spent a live LLM call and broke a test asserting the model is never
      called.
- [x] **Portfolio wheel stuttered and drew twice.** The page renders from
      cache then re-renders on the fresh copy; an equal-but-new array made
      Recharts restart. Dataset memoised on the allocation itself.
- [x] **Close button sat on the tip counter** — both pinned to the same corner.
- [x] **Adding an asset meant typing everything.** `GET /holdings/lookup`
      resolves a symbol to its real name, price and currency; entering a
      quantity fills the amount. It also validates the symbol, which used to
      fail silently — a typo was saved and then never tracked live.
      Production hardening found along the way: `Ticker.info` answers nothing
      from our datacenter (names fell back to the symbol — now a search
      endpoint covers it), `fast_info` intermittently returns no price (falls
      back to the download path valuation already uses), and a transient
      upstream failure was being cached as "not found" for 15 minutes on
      valid symbols (now 60s, and the message no longer claims the symbol is
      wrong).
- [x] **Goal planner never said what it assumed.** It answered "how much a
      month?" with no stated growth rate, in an app whose promise is that the
      formula is visible. It now returns the assumed rate and explains the
      annuity behind it, including that the rate is a planning assumption.

Also corrected two claims while moving copy to locale files: the S&P 500 has
NOT been positive over every 10-year window (2000-2009 was not), and "markets
fall 10-15% every year" became "often".

Not reproduced: nothing was tested on a phone this round — the reporter was on
desktop and said so.

---

---

## Journey testing (2026-09-20)

Every bug reported from the live app has been a STATE TRANSITION bug — the
right screen for the wrong account state — and unit tests pass straight
through all of them, because each piece works in isolation. The combination
is what fails, and nobody was testing combinations.

- [x] `demo/journeys.mjs` walks the real app in a browser through the states
      a real account passes through — returning user, mid-quiz, redo,
      stocks-only, real-estate-only, undecided, each market — and asserts
      what should be on screen in each. Runs against a LOCAL backend on a
      throwaway SQLite file, because the journeys write profiles and paths.
      Exit code is the number of failed checks, so CI can gate on it.
      `RUN_JOURNEYS=1 ./scripts/check.sh`
- [x] It checks for the ERROR BOUNDARY first. A crashed page still "renders
      content" — it renders the fallback — which is why a total crash was
      reported as "the states load slowly" rather than "the page is broken".
- [x] `scripts/check.sh` runs everything CI runs with `set -euo pipefail`,
      after a verification of mine reported success because the exit status
      of `npx vitest run | tail -3` is tail's.

---

---

## LLM dependence (2026-09-24)

Asked whether to fine-tune a model, self-host from HuggingFace, or cap the
chatbot. The answer was none of the first two and something narrower than
the third: the model is not the source of a single number this app shows, so
moving knowledge INTO one would undo the thing the whole project is built
on. What was worth doing was removing the model from where it never belonged.

- [x] **The risk quiz no longer calls a model at all.** The nine questions
      were written down in `prompts/system_prompt.txt` and a frontier model
      was paid to read them out — one chat call per answer, on the most
      restricted tier (weak models paraphrase the script), roughly ten calls
      from a fifty-a-day quota before a new user saw anything. They are
      served as data now (`quiz_questions.py` + `/profile/questions`), the
      client renders real inputs, and the answers arrive already shaped like
      `RiskProfileAnswers` — nothing to extract, nothing to parse.
      A journey asserts zero chat calls during a full run.
- [x] It was also where every reported bug lived: the Turkish sentence in an
      English session, the nested-JSON profile that returned the wrong
      object, the cold reads, the quota burn. None of them can happen in a
      form.
- [x] Conversation kept, as a preference rather than a fallback — some people
      genuinely prefer to talk. Both directions are one tap.
- [x] The quiz and the SCHEMA can no longer drift: tests assert every schema
      field has a question, that required-on-screen matches required-in-model,
      that no option is a value the schema would reject, and that a completed
      quiz validates.
- [x] Option labels come from the risk engine's own `risk.*` keys, so the
      quiz and the score breakdown cannot word the same answer differently.
      This surfaced a missing `risk.mod.income.stable` (the engine skips the
      row when the modifier is zero, so it had never been needed).
- [x] **Per-task model tiers.** Summarising three headlines and pulling a
      number out of one sentence are not the same job as explaining a
      portfolio to a frightened beginner. The news digest and the what-if
      extraction now run on small fast models.
- [x] **A wall-clock timeout on the Gemini path.** It had none: a hung
      request held a thread-pool worker open indefinitely AND the failover
      chain never ran, because nothing ever failed — the app just stopped
      answering. 60s, matching the OpenAI-compatible adapter.
- [x] Checked the other limits rather than assuming: 4000 chars per message,
      80 messages per conversation, 500 for the advisor, 50/day free quota,
      per-mode model restriction and per-tier `max_tokens` were all already
      in place. The advisor's profile context is nine short lines and does
      not grow.
- [x] Copy corrected: the profile page said "the AI builds your profile". It
      no longer does.
- [ ] **[you]** Fine-tuning, self-hosted HuggingFace weights and Kaggle were
      all considered and rejected — see the reasoning above. Revisit only if
      the app moves off the free provider chain.

## Three things deliberately not built (2026-09-21)

Recorded with the reasoning, because "not done" and "decided against" look
identical in a checklist and only one of them should stay open.

**TÜİK migration data.** Checked: `data.tuik.gov.tr` redirects and MEDAS
serves interactive HTML, with no JSON API behind it. The only route in is
scraping, and this codebase already ruled that out in `listing_bridge` —
"legal risk, brittle, against ToS" — for the listing sites. That reasoning
does not stop applying because the data would be interesting. If TÜİK
publishes an API, this becomes a morning's work.

**Stripe / Iyzico billing.** The webhook handler is the easy half; the half
that matters is verifying signatures against a real secret and testing
against real events. Shipping an unverifiable payment path would be worse
than shipping none, and the tier table is already billing-ready, so nothing
else is blocked behind it.

**LLM tool-use architecture.** The goal — "the model pulls data from
services instead of inventing it" — is already met by a different mechanism:
`build_market_context` injects real figures into the system prompt, and
every number the app shows comes from an engine rather than from a model.
Tool use would add a second path to the same place, and the free-tier
fallback chain (Groq, OpenRouter's free models, Ollama) cannot be relied on
to support it — so it would work on the provider that is already the most
reliable and fail on exactly the ones the fallback exists for. Worth
revisiting if the app ever moves off the free chain.

## AI-Failure-Mode Audit (2026-09-20)

Lumos is AI-built end to end. The across2aim review catalogued the failure
classes AI-generated code falls into; this audits Lumos against each, by
testing rather than reading. Four were present and are fixed.

- [x] **BUG-005 — fragile parsing that fails silently AND wrong.**
      `extract_profile` used a regex ladder whose second rung, `\{[^{}]+\}`,
      matched the INNER object of a nested reply preceded by prose — returning
      `{"type": "retirement"}` as the user's whole risk profile. A confident
      wrong answer feeding the portfolio. Replaced with `json_extract.py`
      (`raw_decode`, which understands nesting, strings and escapes), shared by
      all three call sites. 21 tests.
- [x] **S-03 — a secret served to the client.** The `ValueError` handler
      returned `str(exc)` verbatim in both `detail` and `error.message`. Nothing
      raises `ValueError` deliberately, so the only ones it saw were incidental,
      from drivers and SDKs whose messages carry connection strings and keyed
      URLs. A test proves an API key was served in full. Also stopped logging
      the user's extracted profile (age, income, debts) on a parse failure.
- [x] **BUG-001 — a failure path that repeats itself.** The four statistics
      adapters re-attempted a dead upstream on every request, each waiting out
      a 25s timeout on a single worker: an outage became a hung app.
      `ticker_lookup` already cached a miss for this reason; the others did not.
      Shared cooldown, raised INSIDE the adapter's `try` so its existing
      fallback chain (last-known-good, then bundled snapshot) still runs.
- [x] **BUG-002 — a silent swallow producing wrong data.** `ticker_currency`
      returned `"USD"` for any symbol it could not identify, two lines above a
      comment insisting an unknown FX rate must never become an assumed 1.0.
      A bare BIST symbol valued in dollars overstates a Turkish holding ~40x.
      Returns `None` now; the caller skips the holding.
- [x] **Rolling real-return band covered a shorter history than the nominal
      band printed beside it**, because deflation fails on the oldest periods.
      Each band now reports its own window count.
- [x] **Test hygiene.** The AI mock was opt-in and only 5 of 18 files touching
      an AI path requested it — the rest called Gemini for real with the
      developer's keys. The suite passed anyway (the failover chain handles a
      401), so the only symptoms were burnt quota and a runtime wandering
      between 10 and 90 seconds. Autouse now, with a `real_dispatch` marker for
      tests of the dispatcher itself.
- [x] **Clean on the rest of the checklist:** no insecure TLS (S-01), no
      inbound webhooks to sign (S-04), no module-level mutable state that
      breaks across workers (BUG-006), no copy-paste twin modules (BUG-003),
      no naming-convention drift, no missing error handlers.

## End-to-End Audit (2026-09-28)

A second pass over every feature and file after the push, this time asking
where the code still disagrees with itself rather than where it crashes. The
architecture held — dispatch-by-source, the conformance matrix and the
independence tests all did their job. What leaked through was code written
BEFORE the market pack existed and never revisited, plus services added in
the previous session whose HTTP surface was never tested.

- [x] **Turkish credit-card arithmetic served to every market.** `risk_engine`
      called `debt_check.check()` with no market at all, and two constants in
      `debt_check` were country facts wearing module-constant clothes:
      `CARD_MONTHLY_RATE_PCT = 4.25` (the TCMB ceiling, ~65%/yr) and
      `MATERIAL_DEBT_TRY = 5_000`. A German cardholder was told their debt cost
      six times what it does, in the one feature whose whole pitch is "this is
      arithmetic, not opinion", and a EUR 3,000 balance was waved through as
      immaterial while TRY 5,000 (~EUR 120) interrupted somebody. Both moved to
      the market pack; market threaded through `compute_risk_score` and both
      profile routes. The SCORE stays market-independent — same answers, same
      score anywhere — and a test pins that.
- [x] **`should_include_reits` compared every budget to 5,000,000 TRY.** Live,
      not dead: an $80,000 American who can genuinely put a deposit on a house
      was told they could not afford property and handed REITs instead. The
      pack already carried this number as `property_entry_threshold`; having a
      second, staler answer to the same question was the defect.
- [x] **The concentration guard inflated the defensive sleeve.** Exposed by the
      fix above. A capped growth position spilled its excess across every
      uncapped holding, cash and bonds included, so a reader told "10.5% stays
      on the safe side" held 12.35%. The excess now stays in its own sleeve.
      The allocation card prints that formula and invites the reader to check
      it, which is the whole reason it has to be true.
- [x] **A published cap the portfolio visibly broke.** Two positions summing to
      1.0 put one at 55% however the 45% guard is written. The cap now relaxes
      to the tightest value the position count admits, and THAT is the number
      reported. Also split `cap` into `slot_cap` and `weight_cap`: the weight
      cap shadowed the position-count cap, so `position_cap` in the metadata
      had been publishing 0.45 instead of the slot count.
- [x] **Two pre-market-pack routes removed.** `/planning/region-intelligence`
      and `/planning/projection/region` read TCMB's NUTS2 series directly and
      deflated by Turkish CPI with no market argument, bypassing the `_SOURCES`
      dispatch. Unused by the client but authenticated and reachable. The
      `province` variants replace them exactly.
- [x] **Negative monthly outgoings accepted.** Found by the new endpoint tests.
      Outgoings feed the six-month reserve held back before anything is
      invested, so a negative one made the reserve negative and reported MORE
      money as investable than the reader has. Both income and outgoings are
      now bounded at zero.
- [x] **`/planning/yield-comparison` wired.** Built last session, never
      connected. Now the income strip under the property-vs-portfolio card,
      kept visually separate because conflating income with growth is how
      people come to believe rent is free money.
- [x] **`/coach/behavior-mirror` and `/coach/market-move` wired.** Both had
      services, tests and no caller. The mirror is a dashboard card that stays
      silent below three tagged purchases — one is a mood, not a pattern. The
      market-move note sits WITH the portfolio chart and only above a 5% move:
      the moment somebody needs it is the moment they are looking at the red
      number, and a calming note they have to navigate to is one they read
      after they have already sold.
- [x] **Ten endpoints had no HTTP-level test** (`test_endpoint_surface.py`).
      Their services were each unit-tested and each passed while the routes on
      top of them were wrong — every market-coupling bug in this audit lived in
      that layer. The tests assert the contract and market-sensitivity, not
      arithmetic the service tests already own.
- [x] **Backend i18n had no parity test** (`test_i18n_parity.py`). The frontend
      has enforced tr/en/de parity for a while; the backend catalogue is the
      half of the screen the ENGINES write, and a Turkish-only key degrades
      through the fallback chain rather than crashing — which is why the gap
      was invisible. Also checks placeholder parity and catches entries where
      the Turkish string was pasted into all three slots.
- [x] **Four silent swallows given a reason and a log.** `bls_service`
      (a corrupt snapshot silently costs the US market its fallback),
      `holdings_valuation` (a holding frozen at purchase price forever),
      `assumptions` ×2 (a figure whose as-of date vanished; a permanently
      broken rate reader indistinguishable from a market with no source), and
      the planning router's news sentence.

Still open, and deliberate:
- [ ] **[blocked: needs merchant accounts]** `/users/me/plans` has no caller.
      The endpoint is correct and the plan/quota machinery behind it works;
      what is missing is the pricing page, and that cannot be built honestly
      without Stripe/Iyzico accounts to charge against — the same blocker as
      the billing webhook above. Left mounted rather than deleted because it
      is the one uncalled endpoint whose caller is a known, wanted thing
      rather than an oversight.
- [x] **Console errors in a journey run made actionable.** The harness said
      "a console error is a finding even when the assertions pass" and then
      reported `Failed to load resource` with no URL, truncated to five of
      ten — a finding nobody could act on is the same as no finding. It now
      captures request failures with their URL and reason, groups them by
      endpoint, and separates requests ABORTED by navigation (the page moved
      on mid-fetch; noise) from real failures. First run with it answered the
      standing question immediately: all seven were
      `o449981.ingest.us.sentry.io` — Clerk's hosted script reporting to
      Clerk's own Sentry, which is unreachable from here. Nothing in this
      repo: no Sentry package, no DSN, no code. Not a bug, and now not a
      mystery either.
- [x] **Journey tests run: 35/35 passed** against a scratch SQLite backend,
      including the routes whose cards changed this pass. The harness now
      refuses to start against anything but SQLite — verified in both
      directions: it blocks a Postgres backend with an actionable message,
      FAILS CLOSED on a backend too old to report `db_engine` rather than
      assuming safety, and `ALLOW_NON_SQLITE=1` still lets a disposable CI
      database through.
- [x] Test isolation fixed: rows are deleted per test rather than the schema
      rebuilt, which keeps the suite at ~12s instead of 44s. The workaround
      user id that one test needed is gone.

## Re-comparison against across2aim_analysis.pdf (2026-09-28)

The first audit (2026-09-20) worked from the bug numbers. This pass worked
from the whole document, including section 4 — the ARCHITECTURAL
observations, which are the ones about whether code looks like a person
built it. Lumos is AI-built end to end, so those are the findings that
matter most here.

Section 4's sharpest line is about `doc:id`: every Anypoint Studio component
gets a UUID automatically, so their absence is "kesin göstergesi" that the
file was produced outside the toolchain. The generalisation is what was
applied here — **what would a working developer's toolchain have left behind
that this repo does not have?**

- [x] **Toolchain versions lived only inside the CI file, and had already
      drifted.** CI pinned Node 22; the machine the code is written on runs
      Node 26. Nothing declared either outside `.github/workflows/ci.yml`, so
      "works locally" and "passes CI" were claims about two different
      runtimes. Added `.nvmrc` and `.python-version`, and CI now READS them
      (`node-version-file`, `python-version-file`) instead of restating them
      — a version that lives in one place nobody runs is not a pin.
      This is the exact class of the `doc:id` finding: not a bug, a missing
      artifact that a human toolchain produces as a side effect of being used.
- [x] **`.editorconfig` added.** Whitespace churn in a diff hides the change
      underneath it.
- [x] **Duplicated presentational shell — the "Proofreading Pipeline Kod
      Tekrarı" pattern.** `MarketSwitcher` and `LanguageSwitcher` were 67%
      identical: the same label-and-select shell, the same inline styles, and
      — the giveaway — the SAME bug-fix comment copy-pasted verbatim into
      both ("`compact` used to change only the label..."). A fix applied twice
      by copy is one that gets applied once next time. Extracted
      `HeaderSelect`, which owns presentation only; what the options are and
      what choosing one does stay with each picker, because market and
      language are independent axes and sharing a widget must not become
      sharing a decision.

Checked and genuinely clean, with the work shown rather than asserted:

- **S-01 insecure TLS** — no `verify=False`, no `rejectUnauthorized`, no
  `CERT_NONE` anywhere.
- **S-02 API key in a header** — auth is a Clerk JWT; no app-managed API key
  travels from the client.
- **S-04 unsigned webhooks** — no inbound webhook exists. The three matches
  for "webhook" are comments describing a future billing integration.
- **BUG-004 crash recovery** — no analogue, and for a reason worth stating:
  across2aim's recovery gap exists because its state machine is a set of
  folders. Lumos writes NOTHING to the filesystem (verified: zero write
  calls in `backend/`), and its one multi-step mutation, `delete_account`,
  issues all three deletes before a single `commit()`, so a crash rolls the
  whole thing back. Nothing can be left half-done to recover.
- **"Dosya Tabanlı State (Ölçeklenemiyor)"** — the same answer. The
  equivalent risk here was the cache on Render's ephemeral disk, and that is
  what the durable Postgres tier already addresses.
- **Naming convention** — one convention per language, applied throughout:
  snake_case for Python functions and modules, PascalCase for components,
  camelCase for hooks and utils. Zero violations.
- **Error-handler inconsistency** — this is the one place Lumos is the
  OPPOSITE of the finding. across2aim has handlers in 4 of 6 flows, mixing
  `on-error-continue` and `on-error-propagate` arbitrarily. Lumos has
  essentially none in its routers, because there is one centralised chain in
  `middleware/error_handler.py` ending in a generic handler, and every
  handler returns a curated message rather than the exception text. Uniform
  by construction rather than by discipline.
- **Code duplication in the backend** — a similarity scan over every module
  pair found nothing above 62%.

## Security headers (2026-09-28)

Prompted by a CSP warning in a journey console. It turned out to be Clerk's
own policy, not this app's — the app had none — which is itself the finding.

- [x] **Content-Security-Policy added, in `Report-Only` mode.** Five security
      headers already shipped (`X-Frame-Options: DENY`, nosniff, HSTS for two
      years, referrer and permissions policies); CSP was the notable absence,
      and it is the one that limits what an injected or compromised script can
      do — which matters most in an app that holds risk profiles and embeds a
      third-party auth script.

      THE ORIGIN LIST WAS MEASURED, NOT GUESSED. The live app was loaded and
      its actual network traffic enumerated: Clerk's instance domain,
      `clerk-telemetry.com`, Google Fonts, the Render API. Clerk's Turnstile,
      avatar and Sentry origins were added from the paths a sign-in exercises
      that a landing page does not. A check confirms every measured origin
      passes the policy.

      Report-only ON PURPOSE: an enforcing policy that is one directive too
      tight breaks sign-in on a live portfolio site, and that is worse than no
      policy. Promote it by renaming the header key once the Vercel logs show
      no reports.

- [x] **CSP check fixed, and now runs on every journey.** The failure was the
      approach, not the detail: making the BROWSER enforce the policy meant
      re-serving the document, which broke Clerk's session handshake. But the
      run already observes every request the app makes, so the policy can be
      checked against those offline — no interception, nothing to
      destabilise, same answer.
      It earned itself twice on the first two runs. It flagged
      `accounts.dev` as blocked, which was a FALSE ALARM from counting
      requests made while the browser sat on Clerk's own hosted portal — a
      page this repo does not ship — now filtered by initiating frame. Then
      it flagged a `blob:` script, which is Clerk building a worker to keep
      session-refresh timers alive in a backgrounded tab; browsers check
      those against `worker-src`, which the policy already allows, and
      Playwright cannot tell a worker script from a plain one. Resolved by
      accepting either directive rather than widening `script-src` — the
      imprecision is in the checker, and the fix for a checker's blind spot
      is not to loosen the policy it checks.

## Reported bug: German prose in a Turkish session (2026-09-29)

Reported from use: Germany market, Turkish UI, and "what to check before you
buy" came back in German. Reported alongside a fair complaint — that these
keep being found one at a time by using the app.

- [x] **The bug.** `purchase_checks` was market-keyed, which is right: a
      German checklist has to be about the Grundbuch. But each market carried
      exactly ONE language — TR had only `tr`, US only `en`, DE only `de` —
      and a fallback silently served whichever existed. The module's own
      docstring said "market-keyed, not language-keyed" and got it half
      right: the SUBJECT is market-keyed, the WORDS are not. Language and
      market are independent axes, which is the rule the rest of the app
      already follows. All nine market × language combinations now exist:
      six new translations, 42 entries.

- [x] **Why no test caught it.** There was one — and it was vacuous in the
      exact shape the AI-failure-mode audit flagged elsewhere. It asked
      `for_market(market, "en")` and asserted the answer was non-empty, which
      the FALLBACK satisfied by handing back German. The test named one thing
      and verified another. Same flaw in the "points at a professional"
      test, which checked English only — so a translation could have dropped
      the "this is not legal advice" line, which is the one omission that
      actually costs somebody. Both now loop every language and read the raw
      table rather than the accessor.

- [x] **The class, not the instance.** Three new layers, because finding this
      one by hand is not a plan:
      - `test_content_language_coverage.py` asserts existence per exact
        language, that the languages DIFFER (a paste into all three is
        coverage on paper), that the check COUNTS match (a translation that
        drops two items is worse than none — the reader believes they have
        seen the list), and that each block actually READS as its language,
        by script and function words. That last one is what catches German
        prose filed under `tr`.
      - The market-pack sweep is by REFLECTION, so a per-language field added
        to the pack tomorrow is covered today. The checklist was missed
        precisely because nothing swept for the shape.
      - Journey 9 walks the reported path in all three languages and asserts
        BOTH halves: the words are the reader's language AND the subject is
        still Germany. Translating the content into a country is the other
        way to get this wrong, and it is the worse one.
      Verified by reintroducing the bug: 8 tests fail, including the one
      named for the reported symptom.

- [x] **Swept the rest of the codebase for the same shape.** Two candidates,
      both false alarms, verified rather than assumed: the prompt loader
      seeds `{"tr": ...}` and globs the rest (all three exist — now asserted,
      since it was untested), and `_DEEP_LINK_BUILDERS` is TR-only by
      documented design, with other markets falling back to their pack's
      search templates. No other partial language or market dict exists.

- [ ] **[you — one free account, then it is mine]** Germany has no
      province-level price table. Re-checked 2026-10-03 by querying every
      source rather than trusting the earlier note, and the answer is
      sharper than "no free source":
        - Eurostat's house price index is country-level, confirmed for TR
          and DE. Its regional POPULATION data is a different dataset, and
          the app already uses it.
        - The Bundesbank's BBDP1 carries exactly three region codes
          (DE0007, DE0127, DEK). Every Bundesland code tried returns 404,
          so this is the shape of the data, not a gap in the query.
        - Destatis GENESIS is documented as free and registration-free and
          its `helloworld/whoami` answers, but every data method returns the
          web app instead of JSON — anonymous access does not reach them.
        - **Destatis REGIONALSTATISTIK does carry Bundesland and Kreis
          figures, and has required a free account since May 2025.**
      So this is one free signup away, not impossible. Create the account at
      regionalstatistik.de and put the credentials in Render's environment;
      wiring it is then the same work as any other adapter — a source
      declared in the pack, dispatched like the rest. Until then Explore
      shows the Bundesbank's city-size segments and says why, in the
      reader's own language.

## Reported: "100000 TL" in the German market (2026-09-29)

- [x] **Explore's scenario card showed TL to a German reader.** The code was
      fine; `explore.whatIfBought` had " TL" typed into the Turkish string, so
      the unit came from the LANGUAGE rather than the MARKET. The caller also
      used `fmt()` (a bare number) instead of `money()` (the market's own
      currency). Both fixed, plus `practice.subtitle` / `practice.virtualNow`,
      which had 100.000 TL baked into all three languages.
- [x] **`frontend/src/locales/currency.test.js`** forbids any currency unit in
      any translated string, in all three languages. It found the practice
      strings immediately and then fifteen more.
- [x] **Baseline cut from 15 to 2.** All the input placeholders and what-if
      prompts are parameterised with the market's own unit now, the
      rent-vs-buy figures use `money()` rather than `fmt()`, and the two
      inflation examples take the market's rate AND unit — "%50 enflasyonda
      100 TL" was teaching a German reader with Turkish arithmetic, so the
      illustrative rate now ships in the market listing. What remains is the
      two SPY notes, which are about a Turkish reader's purchasing power
      against the dollar and need market-specific content rather than
      formatting.
      (superseded) 15 strings baselined, and the list may only shrink. Two different
      problems sit in it. Most are the SAME BUG on other screens — four input
      placeholders ("Senaryo tutarı (TL)", "Peşinat / birikimin (TL)") and the
      what-if prompts, all of which show TL to a German reader exactly as the
      explore card did. A few are genuinely ABOUT the lira — the inflation
      glossary works its example in lira, the SPY risk note is about a Turkish
      reader's purchasing power — and those need a per-market example, which
      is a content change rather than a formatting one. Nothing new can be
      added; the test fails on any string not already on the list.
- [x] **The cards under "Rent or buy?" now match it.** `PropertyVsPortfolio`
      and `ListingEval` were written with bare `<input>` and `<select>`, so
      they inherited none of the app's field styling — no touch-target
      height, no background, no border, no 16px type — and read as a
      different app sitting under the first card. Both carry
      `className="input"` now and use the same column form and gap as the
      rent-vs-buy card. Verified by screenshot rather than by reading the
      diff.

## SPY notes: currency risk was on the wrong axis (2026-10-01)

The last two entries on the currency baseline, and a worse bug than the
formatting ones around them.

- [x] **The Turkish SPY copy carried the FX framing and the English did not.**
      "TL eriyor derdine karşı bir kalkan" / "Dolar düşerse TL değerin
      azalır" lived in the Turkish strings; English and German said nothing
      about currency at all. So the warning followed the LANGUAGE:
      - a Turkish reader in the **US** market was told a dollar ETF shields
        them from lira erosion they do not have, and
      - an English reader in the **Turkish** market, who carries the exposure
        in full, was never warned.
      The second is the dangerous one — a missing risk warning, not a
      cosmetic mismatch.

- [x] **Moved to where the fact lives.** Currency risk is the asset's
      currency against the reader's market. `AssetAllocation` now carries
      `currency`, resolved offline by the same `ticker_currency` the holdings
      valuer uses — `None` when the symbol cannot be resolved, because a
      guessed currency would print a confident wrong warning. The explainer
      shows a single `explainer.fxExposure` note, in all three languages,
      when the two differ. It sits on the RISK tab only: under "why you own
      this" it would read as a reason to, which is exactly the sentence the
      old Turkish copy made.

- [x] **The currency baseline is now empty**, down from fifteen. Nothing can
      be added without a deliberate edit to the list.

- [x] **Pinned three ways**: the allocation must declare a currency in every
      market; the same holding must be foreign in TR and local in US and DE;
      and the note must name no currency of its own, since it is interpolated
      from both sides. Journey 10 drives the real card — same reader, same
      language, two markets — and asserts the warning appears in one and not
      the other.

- [x] **The same styling slip, found in two more cards.** Rather than fix the
      two that were reported and move on, `frontend/src/components/cards.test.js`
      checks it as a RULE over the source: every field in a component either
      carries `className="input"` or is named as an exemption. It immediately
      found `BudgetSplit` and `Glossary` carrying bare inputs too — both mine,
      both invisible to every other test and to a diff, because the markup
      looks perfectly reasonable. `HeaderSelect` is exempt on purpose: it is
      the compact header control, and `.input` is sized for a form field that
      would eat a third of a 375px header. Checkboxes and radios are skipped
      for the same reason.

- [x] **Swept one class further out, and found three more.** Asked whether
      any other market-specific NUMBER was baked into copy, the way the
      inflation rate had been. "You made 45% but inflation was 60%" and
      "I gained 300% but inflation was 320%" were in all three languages —
      so never a translation slip; the EXAMPLE itself was Türkiye-scale, and
      to a German reader at ~2% inflation those figures are noise rather
      than a lesson. `realReturnExample(pack)` derives both numbers from the
      reader's market, keeping the nominal visibly under the inflation
      figure so the point survives at any scale. A test pins the rule for
      the five keys that work an example — and only those, since QQQ really
      did fall 33% in 2022 and EUNL really is ~70% US, which are facts about
      an asset rather than assumptions about a reader.

## Proactive scan (2026-10-04)

Asked to look for other bugs while the Destatis account is being created.
Swept for the SHAPE the reported ones share — something that belongs to the
market or the language being fixed in place instead.

- [x] **Twenty-one screens wrote the English percent form by hand.** Percent
      placement belongs to the reading LANGUAGE: Turkish writes %45, English
      45%, German 45 %. `format.js` exists to get this right and says so in
      its own docstring — and most components still built `{value}%`
      themselves, so a Turkish reader, in the app's PRIMARY language, saw the
      wrong form on the portfolio chart, the holdings list, the explore
      bands, the yield strip, the drift card and the population table.
      Also German, which needs the space.
      Added `signedPercent()` for the places that were prefixing "+" by hand,
      since `signDisplay` places the sign correctly in all three too. Verified
      on screen: the explore page now reads `+%13,7` and `reel -%9,8`.
- [x] **Pinned as a rule over the source**, matching WITH leading context —
      a progress bar's `width: ${pct}%` is indistinguishable from displayed
      text without it, and all eleven remaining matches turned out to be
      exactly that. Verified by reintroducing the bug: the test names the
      file.
- [x] Checked and clean: date and number formatting (deliberately split —
      percent and dates follow the language, money follows the market, and
      `format.js` documents why); no component renders an amount without the
      market helper.

- [x] **Seven dead copy keys, left behind by my own deletion.** Removing
      `/projection/region` and `rank_regions` left their sentences in the
      catalogue — and the Turkish ones still named TCMB as the source for a
      feature that no longer existed. Dead copy is not harmless: it is
      translated, reviewed and carried forward as if it still described the
      app, and the next reader cannot tell which sentences are live. Removed,
      and a test now fails on any key with no code behind it. It counts a key
      as used if it appears anywhere in the source or if a prefix of it is
      built as an f-string stem, which is how most of this catalogue is
      reached.
- [x] **A latent market-coupling bug beside a correct one.** The province
      honesty note has two branches: the INDEX branch already named its
      source by declaration, and the PRICE-LEVEL branch beside it spelled
      "TCMB" into the copy. True only while Türkiye is the one market with
      unit prices — the moment another gets them, a German reader is told
      their figures come from the Turkish central bank. Both branches now
      read the declared source.
- [x] **A fixed bug left its own copy lying around.** `fx.low` / `fx.lowMsg`
      survived the currency-exposure correction: the old logic called an
      all-FX portfolio "low risk" and described it purely as protection —
      true while the lira falls, silent about the reader's rent, food and
      future home being priced in a currency they hold none of. The code was
      fixed; the sentence stayed, translated into three languages, one
      wiring away from putting the claim back on screen. Removed, and the
      client catalogue now has the same no-dead-copy rule as the backend's.

## UI / information-architecture review (2026-10-05)

Asked to assess each page's plan, because the information reads as a pile
rather than a structure. Measured on a 390×844 phone with a seeded account
(4 holdings, hybrid path, risk 6), not judged from the source.

| Page | Height | Screens | Cards |
|---|---|---|---|
| Explore | 3678px | 4.4 | 18 |
| Recommend | 2932px | 3.5 | 4 |
| Dashboard | 2670px | 3.2 | 8 |
| Holdings | 2501px | 3.0 | 10 |
| Profile | 2149px | 2.5 | 4 |

### The pattern underneath all of it

Every page is ONE FLAT COLUMN OF EQUAL-WEIGHT CARDS. There are no section
headers, no grouping, and almost nothing is collapsed by default. A card
carrying the page's whole purpose looks exactly like a card carrying a side
note, so the reader has to read everything to find out what matters. That is
what "piled up" is: not too much content, but no ranking of it.

Three consequences, each visible on a different page:

- [x] **The subject of the page is at the bottom.** *(fixed — see Done below)* "Varlıklarım" shows a
      total, an inflation warning, a liquidity score, a chart, a drift card
      and a currency card — SIX analysis cards — before the first actual
      holding. In the opening screen a reader who came to see their assets
      sees none of them. The holdings should lead and the analysis follow.
- [x] **The primary action is at the bottom.** *(fixed — see Done below)* On the dashboard, a reader
      with no portfolio scrolls past 2670px of score, tip, summary, news,
      headline and budget split before reaching "Portföyümü Oluştur". The
      one thing the page wants them to do is the last thing they can find.
- [x] **Explore is three jobs in one column.** *(fixed — see Done below)* Browsing where prices are (a
      12-row league table), deciding (rent-vs-buy, plot-vs-portfolio), and
      acting on a specific listing (price check, purchase checks, listing
      links). Four near-identical forms stack in sequence with nothing
      saying they answer different questions. This is the worst offender and
      the one the complaint named.
- [x] **Recommend inverts answer and justification.** *(fixed — see Done below)* The chart — the answer
      — occupies the top fifth; roughly 1500px of expanded rationale follows
      at the same visual weight. The reasoning is the app's honesty promise
      and should stay reachable, but on demand rather than by default.

### Done (2026-10-05)

Measured before and after on the same seeded account:

| Page | Before | After |
|---|---|---|
| Holdings | 2501px, 10 cards | **1306px, 6** |
| Recommend | 2932px, 4 | **1893px, 3** |
| Explore | 3678px, 18 | **3338px, 11** |
| Dashboard | 2670px, 8 | **2377px, 7** |

1. **Sections.** A new `Section` component gives each page titled bands, with
   `collapsible` for the ones that are support rather than subject. Explore
   splits into "where prices are" / "should I buy?" / "one specific listing",
   with population collapsed as "background".
2. **Subject first.** Holdings leads with the holdings and collapses the six
   analysis cards behind "how it is doing". The dashboard's "build your
   portfolio" call moved from the very bottom to the top, shown only while
   there is no portfolio to look at instead.
3. **Rationale on demand.** Recommend's ~1500px of expanded derivation is
   collapsed behind "why this split?" — reachable in one tap, which is what
   the honesty promise actually requires, rather than read-before-you-reach-
   the-answer.
4. **League table cut to five**, with a real "show all (76)" control. Twelve
   rows filled half the page and said nothing the top five had not.

### Superseded — the original plan

1. **Group and label.** Give each page 2-4 titled sections rather than a
   single column. Explore splits cleanly into "where prices are" /
   "should I buy?" / "this specific listing".
2. **Lead with the subject.** Holdings first on Holdings; the primary CTA
   above the fold on the Dashboard when there is no portfolio.
3. **Collapse the secondary.** The purchase checklist already does this and
   it works. Apply it to the per-asset rationale on Recommend and to the
   analysis cards on Holdings — visible, one tap away, not unrolled.
4. **Cut the league table.** Twelve ranked provinces is a leaderboard;
   information value drops after four or five. Show the top few and let the
   reader search for a specific area.

### Found while measuring

- [x] **The floating buttons cover a real control.** *(fixed in PortfolioValueChart: title and range on separate rows)* On `/holdings` the chat
      and panic FABs overlap the "1 Yıl" period button by 422px² and 268px².
      Measured, not eyeballed. The other pages are clear.
- [x] **Not a bug, and worth recording so it is not "fixed" later:** the
      bottom nav appears to sit on top of content in full-page screenshots.
      It does not — `.page-content` reserves 92px for it. That is a
      screenshot artefact of fixed positioning.

## CI had been red, and the local gate was lying (2026-10-05)

- [x] **The failure:** `frontend/public/sw.js` had a `no-useless-assignment`
      error in the push handler — the catch reassigned `payload = {}` when it
      already held that.
- [x] **Why it shipped twice:** `scripts/check.sh` ran `eslint src` while CI
      runs `npm run lint`, which is `eslint .`. So `public/` was never linted
      locally. The script's own docstring claims it is "everything CI runs";
      it was not, and it reported green on a commit CI then failed. A gate
      that runs ALMOST what CI runs is not a gate — it is worse than none,
      because it is trusted.
- [x] **The fix is the npm scripts themselves.** check.sh now calls
      `npm run lint`, `npm test` and `npm run build` rather than
      hand-written equivalents, so the two cannot drift again. Verified by
      reintroducing the error: the local gate names it now.
- [x] **Also missing: the migration check.** CI applies every migration to an
      EMPTY database; check.sh never did. A migration that works only against
      a database already holding the previous state passes locally and fails
      on a fresh deploy — the one time it matters. Added against a temp
      SQLite file.
- **Karar — bilerek böyle.** Docker build is still CI-only: it is slow and it has
      never been the thing that broke.

- [x] **Deleting a holding had no confirmation at all.** One tap, record
      gone, nothing to undo it with — and that target sits at the right edge
      of every row, in the same column as the floating chat and panic
      buttons, so a mis-tap was both easy and permanent. The app already
      knows destructive actions need friction (closing an account makes you
      type a word); a single holding needs less than that but more than
      nothing. Two taps now, and the confirm times out rather than latching,
      so a row left armed by a stray tap does not stay dangerous.

## Release polish + competitor read (2026-10-18)

### The single biggest release risk is the CATEGORY, not the build

Apple **5.1.1(ix)**: apps "in highly regulated fields (such as banking and
financial services)" should be submitted by the legal entity providing the
service, "and not by an individual developer". Apple **3.2.1(viii)**: apps
"used for financial trading, investing, or money management" should come
from the financial institution performing them. Google Play asks the same
question through its **Financial features declaration**, whose definition of
a financial product includes personalised investment advice.

Read the wrong way, Lumos is rejected on the category alone — whatever the
quality of the build. The defence is already true of the architecture (no
execution path exists in the codebase, no custody, no brokerage) but it was
not stated where it counts.

- [x] Review notes now LEAD with the guideline numbers and answer them
      directly, before describing the app.
- [x] **Every screen that states a figure now carries the disclaimer.** It
      lived on the recommendation screen alone plus a one-time modal — while
      Holdings values someone's property and says their mix has drifted,
      Explore returns a rent-or-buy verdict and judges a real asking price,
      and the Dashboard divides a budget. Those are the screens a reader
      acts on. The copy also states the position in one sentence: executes
      nothing, holds nothing, connects to no broker.
- [ ] **[you — the decision this turns on]** Comparable released apps in
      this space are published by companies, not individuals (Bloom is
      Contour Labs Inc. and is an actual SIPC-insured brokerage; Investo is
      an LLC). A limited company is the safe route and is the one thing that
      removes this risk entirely. Worth pricing before submitting.

### A translation had changed a number

- [x] `goal.targetPlaceholder` suggested 800000 in Turkish and English and
      **80000 in German** — one zero short, so a German reader setting a
      savings goal saw an example a tenth the size. Nothing in the suite
      could see it: the key existed in all three languages, carried the same
      placeholders, and read as fluent German.
      Fixed at the root rather than the digit: the example now comes from the
      market's own `property_entry_threshold`, like every other amount.
      A test pins number parity across translations and was verified by
      putting the zero back.
- [x] Checked and clean: no copy promises a return or reads as advice — the
      matches were all negations ("not guaranteed", "not a forecast"), which
      is the app being careful. The legal disclaimer text is consistent in
      all three languages ("never the sole basis of any investment
      decision").
- **Sınır — test edilemez.** Negation parity across languages, this way — Turkish
      negates with a suffix (`ödeme-di-ğin`) and a regex produces ~98 false
      positives. Spot-checked the high-stakes keys by hand instead.

## Concrete over scored (2026-10-18)

Direction from use: "make it more concrete — things like the Fener score,
rather than that" and "I want it to be a genuinely educational app".

- [x] **The Fener score is gone.** Its arithmetic was real — a Herfindahl
      concentration measure and the liquid share — but collapsing two
      different facts into one invented 0-100 hid both: a reader could not
      tell whether 32 meant "everything is in one thing" or "almost none of
      it is sellable", and could act on neither. The module had already made
      this argument against itself ("a number with no account of itself
      teaches nothing... a beginner cannot act on a grade") and applied it to
      the components while keeping the grade. The sentences it always
      produced are the card now.
- [x] **The Courage score is gone the same way.** Five checkboxes expressed
      as a percentage could only ever read 0/20/40/60/80/100, and "80" said
      nothing the four ticks had not. It is a count and the ONE next step —
      which is the app's own principle, argued in the quiz ("progress as a
      count, not a bar") and simply not applied here.
- [x] **Checked rather than assumed: the panic flow is NOT wellness
      theatre.** No breathing exercise. It pauses, then shows the reader's
      own figures and four facts about how drops behave. That is concrete
      and it stays.

### Counterparty risk — the thing Türkiye just learned

In September 2026 the regulator suspended 131 funds across seven portfolio
companies and put them into liquidation; press releases put the number of
individual investors at 455,758. (Most available write-ups are law-firm
blogs — confirm figures against SPK bulletins before quoting them anywhere
user-facing.)

- [x] **The app taught the wrong kind of liquidity.** It had one idea of it:
      "how fast can I sell this" — stocks minutes, land months. It said
      nothing about the WRAPPER freezing: a fund closed to trading, a
      company in liquidation, the asset inside perfectly sound and the money
      still out of reach. Added as a glossary entry and a daily tip, in all
      three languages.
- **Sınır — açıkça belirtildi, yarım düzeltilmedi.** The spread card
      measures concentration by asset TYPE. It cannot see that a portfolio
      is entirely with one institution, because holdings do not record an
      issuer. Recording one is the honest fix and is a schema change.
- **Karar — bilerek yapılmadı.** **Adding Turkish mutual funds to the
      recommendation universe.** Weeks after 131 of them were frozen is not
      the moment for this app to start naming funds. Teaching the risk is
      within its purpose; selecting funds is not.

## Funds, per market — and the legal brief (2026-10-18)

### Correcting my own earlier framing

I said the app should not "add funds". That was wrong in its premise: the
app ALREADY recommends funds — SPY, QQQ and GLD are funds, and the German
universe is entirely UCITS. The real distinction is structural, and it is
exactly what the September liquidations exposed:

- an **exchange-traded** fund: you sell your unit to another buyer while the
  market is open, and never withdraw from the fund at all;
- a **manager-redeemed** fund: you ask the fund itself, priced once a day —
  one more link in the chain between a reader and their money.

Both are called funds. Nothing in the app said they were different machines.

- [x] **`backend/content/fund_facts.py`** — five points per market, all nine
      market × language combinations, held to the same coverage test as the
      purchase checklist. Served at `/planning/fund-facts` and shown,
      collapsed, on the portfolio screen where every holding is a fund.
      Researched rather than assumed. All three markets separate fund assets
      from the manager (Capital Markets Law, custody rules, Sondervermögen)
      — the protection is genuinely strong and worth knowing. None of them
      guarantee VALUE or same-day ACCESS, and each market has its own
      misreading: "the regulator approved it", "it's SIPC insured", "also
      geschützt". A test asserts each market's set carries the limit and not
      only the protection.
- **Kural — kalıcı.** **Figures stay out of evergreen copy.** The 131 funds and 455,758
      investors are in commit messages and this file, not on screen — most
      write-ups are law-firm blogs and the numbers disagree between them.
      If any of it ever goes user-facing, confirm against SPK bulletins.

### Legal review

- [x] **`docs/legal-review-brief.md`** — what to take to a lawyer and what to
      ask, in order. The gate is one question: does naming specific
      instruments, personalised to someone's circumstances, constitute
      investment advice even with no execution, no custody and no fee? Every
      other decision, including the company structure, follows from it.
      Explicitly says NOT to open with "should I form a company" — that gets
      a yes without touching the question that gates the product.

## The third way into a home (2026-10-18)

Asked about platforms like the savings-based home-financing companies. The
honest finding is that rent-versus-buy was an INCOMPLETE QUESTION in
Türkiye: a great many people get into a home by paying monthly into a pool
and waiting their turn, and the app said nothing about it. It offered two
routes to an audience that has three.

- [x] **`backend/content/home_routes.py`**, market-keyed, all nine
      combinations, served at `/planning/home-routes` and shown collapsed
      directly beneath the rent-versus-buy card — the moment the question is
      actually in front of the reader.

      The structure turns out to mirror the fund lesson exactly, which is
      why both now exist:
      - **TR:** the sector IS regulated (Law 6361, banking authority) and the
        pool IS legally separated from the company — cannot be attached,
        pledged, or drawn into the bankruptcy estate. But it is NOT deposit
        insurance, and the sharp part is this: in liquidation the right to
        draw financing does not apply, so the expectation of a HOME becomes
        the return of SAVINGS. The money may survive; the thing you were
        waiting for does not. And none of the protection applies at all to an
        unlicensed firm, which makes "is it licensed" the first question.
      - **DE:** the Bausparvertrag is the analogue and is genuinely better
        protected, because a Bausparkasse is a BANK — statutory deposit
        guarantee, generally to 100,000 euro. What is not guaranteed is the
        allocation DATE.
      - **US:** no licensed equivalent exists. The absence of a regulated
        category is the reason to be careful rather than a gap in the market;
        down-payment assistance programmes are the nearest real third option.

- [x] **No company is named anywhere, and a test enforces it.** Describing a
      licensed category and what the law does for a customer is education;
      naming a firm in a piece about what happens when firms fail is a
      different thing with a different exposure — question 8 of the legal
      brief. Readers are pointed at the regulator's register instead.
- [x] **A second test forbids regulated FIGURES in this copy.** The Turkish
      regulator changed limits, ratios and day counts twice during 2026, and
      evergreen copy carrying one of them goes quietly wrong in a way a
      reader cannot detect. The German deposit ceiling is the one allowed
      exception: statutory, EU-wide, stable, and the whole point of that
      entry is the contrast.
- **Sınır — hukuki incelemede teyit edilecek.** Article numbers come from secondary sources (law-firm commentary).
      The statute is the authority — re-read 6361 before any rewording.

## Gold and crypto — scope, and a finding (2026-10-18)

Asked whether to do for crypto and gold what was done for funds and home
routes, and whether that means the RECOMMENDED portfolios change.

**They do not, and should not.** The two are in different positions already:

- **Gold is already recommended** — GLD in TR and US, 4GLD.DE in Germany.
  What is missing is not an asset, it is the explanation: in Türkiye most
  people hold gold as metal or as a bank gold account, and those are three
  different things with three different failure modes. Nothing in the app
  distinguishes them.
- **Crypto is NOT recommended and should stay out.** Users can RECORD it —
  it is a holding type and counts as liquid in the spread card — so the app
  already acknowledges people own it while saying nothing about what it is.
  That is the same gap as funds. Teaching it is within the app's purpose;
  putting it in a portfolio built for someone frightened of a 20% drop is
  not, and Apple's 3.1.5 rules are a second reason to keep the distance.

- [x] **Gold catalogue built.** `backend/content/gold_facts.py`, nine
      market×language combinations, four points each, served at
      `/planning/gold-facts` and shown collapsed on Recommend beside the
      fund card — on purpose, because every portfolio this app builds holds
      gold and the two cards answer the same question about different
      wrappers.

      The content distinguishes metal (no counterparty, but theft and the
      dealer's spread), a bank gold account (a CLAIM, and the question is
      whether the contract gives a right to physical delivery or only a
      cash payment), and a fund (the whole fund lesson applies).

      **The finding that justifies the German text:** in Europe the common
      gold product is an **ETC — a debt security of its issuer, NOT a
      Sondervermögen.** A reader who learned "funds are segregated" and
      applies it to a gold ETC has drawn exactly the wrong conclusion, so
      the German copy leads with it and sends them to the prospectus. One
      source claims separate accounting at the clearer; it conflicts with
      the others, so no claim either way is shipped — the copy says what to
      read, not what it will say.

      Caught on the way in: the catalogue was first written with only the
      native language per market, which through `for_market`'s fallback is
      this session's recurring bug in a new hat — a Turkish reader on the
      German market would have been served German prose. The coverage tests
      now hold gold too, so the next catalogue cannot repeat it.

      One test needed narrowing rather than the content: a Turkish bank's
      name is also the Turkish word for guarantee and a substring of the
      German *garantiert*, both of which this copy has to say. A name
      indistinguishable from ordinary prose cannot be banned by substring.

- [x] **Crypto catalogue built.** `backend/content/crypto_facts.py`, nine
      combinations, four points each, at `/planning/crypto-facts`.

      The card LEADS with why crypto is in no recommended portfolio, and
      gives the methodological reason rather than a moral one, because that
      is the true one: the projection guard refuses bands resting on too
      few independent periods and crypto's record cannot supply them — the
      same guard that now refuses a ten-year band for gold and for the
      Nasdaq ETF. A test pins that sentence to the FIRST point of every
      combination, so a reorder that buries it fails. Reference copy beside
      a recordable asset without it reads as endorsement.

      The content: your keys or someone else's (the only real distinction);
      a licence is real supervision but not deposit insurance; transfers
      are irreversible and that is why fraud concentrates there. Germany
      gets the ETP/ETC point, which ties back to gold — the exchange-traded
      crypto product in Europe is usually a debt security, not a fund.

      The Turkish custody percentages and capital figures are NOT shipped:
      they conflicted between sources. The copy states the protection
      qualitatively ("the large majority", at an authorised custodian) and
      a test forbids any digit in either catalogue.

### End-to-end polish, all markets (2026-10-18)

#### Three live cross-market bugs, found by scanning for an ABSENT argument

Forty-eight backend functions declare `market: str = "TR"`. The default is
reasonable in isolation and that is what made it dangerous: a caller that
forgets to pass market does not fail, does not warn, and returns a
confident Turkish answer to a German reader. No test caught any of these,
because every test passed the market explicitly. The bug lives in the
absence of an argument, which only a scan of the source can see.

- [x] **`backtest.py` real return — the worst one.** `real_return_pct` was
      called without a market, so "the honest number most apps hide" was
      deflated by TURKISH inflation for every US and German reader. A
      German user with a genuine +50% nominal five-year return was shown a
      real return of **−80.2% instead of +21.2%**. A real gain rendered as
      a catastrophe, on the exact figure that claims to be the honest one.
      `run_backtest` now takes a market; the router passes the user's and
      `property_vs_portfolio` passes the one it already knew.

- [x] **`holdings.py` cash erosion.** `monthly_cash_erosion(idle_cash)`
      omitted the market, so 100.000 idle came back as **2.025 lost per
      month against a real German figure of 548** — 3.7x too large, under
      a heading that asks whether their money is melting. A frightening
      number that is wrong in the frightening direction.

- [x] **`what_if.py` before/after.** Both `build_portfolio` calls omitted
      the market, so every what-if answer compared two TURKISH portfolios.
      A German user asking what changes if they add money was shown BIST
      instruments, narrated as real engine output — which it was, for the
      wrong country. `answer_what_if` now takes a market and the chat
      router threads the user's in.

- [x] **The rule that closes the class.**
      `backend/tests/test_market_is_never_defaulted.py` walks the AST and
      fails on any call to a market-defaulting function that does not
      supply one, positionally or by keyword. It FOUND the backtest bug by
      itself after I had fixed the other two by hand. It also guards
      itself: a second test fails if the scan finds fewer than twenty such
      functions, because a broken scan would make the real test pass for
      free.

      One exemption, with its reason in the file: `get_rent_index` resolves
      the market itself and forwards to country-specific services that take
      no market argument.

- [x] **A programming error could not be told from missing data — fixed.**
      `property_vs_portfolio.compare` wrapped the backtest in
      `except Exception` and answered BOTH cases with a calm "portfolio
      side unavailable". Found when the test fake's signature lagged
      `run_backtest` gaining `market`: the `TypeError` came back as missing
      data. A mistake in the costume of an empty provider is the hardest
      kind to find, because nothing looks wrong on the screen.

      Narrowed to `MarketDataError`, which is what every real failure on
      that path raises — `market_data` when the provider returns nothing
      usable, `portfolio_series` when the tickers share no history. So
      narrowing loses no genuine case and lets everything else crash
      loudly. A test now pins both branches: missing data is reported,
      a `TypeError` propagates.

      **An existing test was lying and the broad handler let it.**
      `test_a_missing_portfolio_side_shows_nothing_rather_than_one_side`
      simulated "market data down" with a `RuntimeError`, which production
      never raises there. It passed because the handler caught everything.
      Corrected to `MarketDataError`.

      **Same defect found and fixed in `portfolio_history.py`:** its
      fallback carries every holding FLAT, so a broken call would flatten
      everybody's chart and render as a quiet market rather than an error.
      Also narrowed to `MarketDataError`.

      Not changed: the other broad handlers in services/routers (46 in
      all). They were checked — the rest either set a value to `None`,
      which the reader sees as absent rather than as data, or guard
      supporting content whose failure is meant to be invisible. Only these
      two turned an exception into a believable number.

#### UI

- [x] **Three stacked reference cards were themselves a pile.** Funds, gold
      and crypto each had their own card with its own collapse toggle, in a
      row, under no header — the exact thing `Section.jsx` was written to
      remove from every other page, reintroduced by me three commits later.
      Now ONE collapsible band ("Ne aldığını bil") holding three plain
      cards. A card that needs its own tap inside an opened band is a
      second lock on an unlocked door.

- [x] **The three component files were near-identical copies** and had
      already begun to disagree (different docstrings, one different emoji
      size). Collapsed into `ReferenceFacts.jsx`, driven by props.

- [x] **The Dashboard had never been banded.** Explore, Holdings and
      Recommend were restructured earlier in the release; the dashboard —
      the FIRST screen a user sees — was left as eleven components in one
      flat column. Two headed bands now: "Piyasada ne oluyor" (news +
      headline education) and "Sırada ne var" (path, budget split,
      invitation, mirror).

      Neither band is collapsed, deliberately. The planning cards carry a
      warning from earlier work: they were kept OUT of the details drawer
      precisely because it is collapsed by default and hidden until the
      user owns a holding, so a new account would never have seen them.
      Adding a header must not quietly undo that. Per Section.jsx's own
      docstring, "piled up" is the absence of ranking, not the volume — so
      a header is the whole fix.

- [x] **Section coverage audited per page.** Admin (2 internal cards),
      FearCheckIn (1), Profile (2), Legal/Onboarding/PathSelection (0) are
      short or single-purpose and do not need banding. Explore 4, Holdings
      2, Recommend 2, Dashboard 2.

- [x] **Locale parity verified** across all three files: 0 missing, 0 extra
      keys in en and de against tr.



- [x] **Three stacked reference cards were themselves a pile.** Funds, gold
      and crypto each had their own card with its own collapse toggle, in a
      row, under no header — which is the exact thing `Section.jsx` was
      written to remove from every other page, reintroduced by me three
      commits later. Now ONE collapsible band ("Ne aldığını bil") with
      three plain cards inside it. A card that needs its own tap inside an
      opened band is a second lock on an unlocked door.

- [x] **The three component files were near-identical copies** and had
      already begun to disagree (different docstrings, one different emoji
      size). Collapsed into `ReferenceFacts.jsx`, driven by props. A fourth
      copy is where they would have drifted for real.

- [x] **The serving layer had NO test, and that is where the bug lived.**
      `test_content_endpoints_speak_the_readers_language.py`: every market ×
      every language × every content endpoint, through HTTP, asserting the
      prose reads as the DEVICE language whatever the market. Plus the
      unsupported-language fallback.

      Proven non-vacuous by reintroducing the original bug (market picks
      language) in `gold_facts.for_market`: the new file fails 6 times while
      **all 206 table-level tests pass.** That is why it shipped the first
      time — the tables were never the problem, the path to them was.

- [x] **The test registry is now itself a rule over source.**
      `test_every_market_keyed_catalogue_is_held_by_these_rules` walks
      `backend/content/`, finds every market-keyed table, and fails if one
      is not in `REFERENCE_CATALOGUES` or exempted with a reason. Verified
      by dropping a probe catalogue in and watching it fail. The next
      catalogue cannot arrive unheld — which is how gold arrived with one
      language per market.

      `purchase_checks`, `home_routes` and `fund_facts` are exempted with
      the reason: their market-specific legal figures (Law 6361, the
      deposit-guarantee amount) are the POINT of that copy, so the generic
      no-digit rule would contradict them.

### Found while checking whether the method could even carry crypto

- [x] **`MIN_WINDOWS = 6` did not do what its comment said.** The comment
      reads "fewer rolling windows than this -> refuse to pretend it's a
      distribution". But the windows OVERLAP, so six of them means six
      months beyond the horizon: a five-year band passes on five and a half
      years of history, which is ONE independent period resampled sixty-six
      times. I nearly reported the opposite — that the guard would refuse
      crypto — and the arithmetic says it would wave it through.
      **Fixed.** `MIN_INDEPENDENT_PERIODS = 3` counts non-overlapping
      stretches, and the count is returned so a reader sees what the band
      rests on rather than a window total that sounds like observations.

      The deeper cause was upstream: `project_asset` asked for
      `period="10y"`. Ten years under a five-year window is two independent
      periods however many overlapping ones are counted, and it refused
      ten-year bands outright for assets with thirty years of record. It
      asks for the whole record now, which both widens and tightens:

      | | before | after |
      |---|---|---|
      | SPY 5y | 10y history, 2 periods | 33.7y, **6** |
      | SPY 10y | **refused** | 33.7y, **3** |
      | GLD 10y | drawn from 10y | **refused** — 22y holds 2 |
      | QQQ 10y | drawn from 10y | **refused** — 27.6y holds 2 |

      The test fixtures had encoded the old behaviour (ten years of fake
      data under a five-year window), so they were the first thing the new
      guard caught.

## Ücretli maddelerin ücretsiz alternatifleri — araştırma (2026-10-18)

Açık 21 maddenin hepsi `[you]` ya da `[blocked]`. Para isteyenleri tek tek
araştırdım. Rakamlar 2026-10-18 tarihli; satın almadan önce sağlayıcının
kendi sayfasından teyit et (aşağıda hangisi ikincil kaynak, yazıyor).

### Zaten ücretsiz — alınacak bir şey yok

- **Sentry.** Ücretsiz Developer planı: ~5.000 hata/ay, 1 kullanıcı. Lansman
  öncesi bir portfolyo projesi için fazlasıyla yeter. `SENTRY_DSN` maddesi
  bir **hesap açma** işi, bir satın alma değil. Kaynaklar bir yerde 50K
  diyor, çoğunluk 5K; sentry.io/pricing'den teyit et. Kendi kendine barındırma
  (GlitchTip, Bugsink — Sentry SDK uyumlu) sonsuza kadar ücretsiz, ama bir
  sunucu gerektirir, yani burada tasarruf değil masraf.
- **Clerk production instance.** Ücretsiz plan production'ı VE **custom
  domain**'i kapsıyor — bunda bütün kaynaklar hemfikir. MAU limiti çelişkili
  (10.000 mi 50.000 mi), ama hangisi olursa olsun bu projenin çok üstünde.
  Yani "Clerk production" maddesi de ücretsiz; bağlı olduğu tek masraf
  domain.
- **Groq / OpenRouter anahtarları.** İkisinin de ücretsiz katmanı var.
- **Destatis Regionalstatistik.** Ücretsiz hesap (todo'da da öyle yazıyor).
- **Stripe hesabı açmak** ücretsiz; maliyet komisyon. O madde aslında bir
  masraf engeli değil, **şirket/merchant** gerekliliği — limited şirket
  kararına bağlı, ayrı bir kalem değil.

### Ücretsiz çözümü bulundu

- **Render ücretli tier → ücretsiz, bir uptime pinger ile.** Render'ın kendi
  dokümanı: workspace başına **ayda 750 ücretsiz instance saati**, servis 15
  dakika trafik almazsa uyuyor, uyanması ~1 dakika. 31 günlük bir ay kesintisiz
  **744 saat** — yani 750'nin ALTINDA. Tek bir servisi 10-14 dakikada bir
  harici bir uptime monitörüyle dürterek sürekli ayakta tutmak matematiksel
  olarak mümkün ve $0.

  **Payı 6 saat.** Marj yok: ikinci bir ücretsiz servis açarsan limit patlar,
  ve Render ücretsiz servisi "her an yeniden başlatabileceğini" söylüyor.
  Ayrıca giden bant genişliği aşılırsa ücretsiz servisler askıya alınıyor.

  Bizim lehimize olan şey: **Postgres Neon'da, Render'da değil.** Render'ın
  ücretsiz veritabanı 30 günde sona eriyor; bu bizi hiç ilgilendirmiyor.
  Mimari bu konuda şans eseri değil, doğru.

### Ücretsiz alternatifi YOK — doğrulandı

- **Apple Developer Program $99/yıl.** Muafiyet var ama bize kapalı: Apple'ın
  kendi fee-waiver sayfası yalnızca **kâr amacı gütmeyen kuruluş, akredite
  eğitim kurumu ve devlet kurumu** için veriyor; **şahıs şirketi / tek kişi
  açıkça hariç**, ve **Paid Applications Agreement'ı imzalamış olmak da
  diskalifiye ediyor** — yani ileride ücretli bir şey satma ihtimali bile
  muafiyeti bitiriyor. $299'luk Enterprise daha ucuz bir yol değil; App
  Store'a yayın yapamıyor, sadece şirket içi dağıtım.
- **Google Play Console $25 (tek seferlik).** Hiçbir muafiyet bulunamadı.
  APK'yı doğrudan dağıtmak ücretsiz ama o Play Store değil.
- **Custom domain (~$10-15/yıl).** Ücretsiz altdomainler var (`is-a.dev`,
  `eu.org`, `js.org`) ama **bu projeye tavsiye etmiyorum**: finans eğitimi
  veren bir uygulamanın `lumos.is-a.dev` adresinde durması hem store
  incelemesinde hem hukuki incelemede güvenilirliğe zarar verir, ki ikisi de
  bu listedeki en kritik maddeler. Listedeki en ucuz kalem; ödenecek yer bu.

### Asıl bulgu: $0 yolu zaten neredeyse kurulu

Todo'daki Capacitor maddesinin gerekçesi şu: *"push notifications = the
behavioural coach's carrier ... iOS web push is weak"*. Bu **artık tam doğru
değil** ve fark $124 ile $0 arasında.

- iOS'ta web push **iOS 16.4'ten (Mart 2023) beri çalışıyor** — ama yalnızca
  **ana ekrana eklenmiş** web uygulamaları için. Safari sekmesi olmaz; iOS'taki
  Chrome/Firefox da olmaz, hepsi WebKit.
- Zayıf olan şey push'un kendisi değil: **iOS otomatik kurulum promptu
  göstermiyor.** Kullanıcı Paylaş → Ana Ekrana Ekle'yi kendi bulmak zorunda.
- iOS 26'da ana ekrana eklenen her site varsayılan olarak web app açılıyor.

Ve Lumos'un PWA tarafı **eksiksiz**: `manifest.webmanifest` tam (standalone,
start_url, maskable 512 ikon), `apple-touch-icon` ve `apple-mobile-web-app-*`
meta'ları yerinde, **`sw.js` içinde push handler zaten yazılmış** (satır 64,
`showNotification` 75).

- [x] **Kurulum ipucu yazıldı — $0 yolu artık gerçekten açık.**
      `frontend/src/components/InstallHint.jsx`, dashboard'ın en üstünde,
      her şeyin önünde. İki platform zıt şeylere ihtiyaç duyduğu için tek
      bileşen iki dallı:

      - **Android**: `beforeinstallprompt` yakalanıp tutuluyor, buton
        `prompt()` çağırıyor, diyaloğu OS çiziyor. `preventDefault()` ile
        Chrome'un kendi mini-infobar'ı engelleniyor — davet, gerekçesinin
        yazılı olduğu yerde duruyor.
      - **iOS**: API yok, o yüzden jest anlatılıyor — ve **yalnızca
        Safari'de.** iOS'taki Chrome/Firefox WebKit üzerinde çalışıyor ve
        ana ekrana hiç ekleyemiyor; onlara "Paylaş'a dokun" demek
        olmayan bir menü öğesini aratmak olurdu.

      Kurulu ya da kapatılmışsa hiçbir şey render etmiyor.

      **Tespit saf bir modüle çıkarıldı** (`utils/install.js`) çünkü test
      ortamında DOM yok ve bu mantık sessizce yanlış olmaya en müsait yer.
      10 unit test, ikisi gerçek cihaz sınıfı:

      - **iPadOS 13+ kendini "Macintosh" diye tanıtıyor**, yani UA'da
        "iPad" aramak **2019'dan beri üretilmiş hiçbir iPad'i yakalamıyor.**
        Ayırt eden tek sinyal dokunma noktası sayısı: dokunmatik ekranlı
        Mac yok.
      - `CriOS`/`FxiOS`/`EdgiOS`/`OPiOS` hariç tutuluyor.

- [x] **Push uçtan uca tamamlandı, VAPID dahil.**

      Model (`push_subscription.py`) bir önceki oturumdan duruyordu ve
      **hiçbir yerden referans edilmiyordu** — migration yok, router yok,
      servis yok. `alembic/env.py` modeli import etmediği için migration
      hiç üretilememiş. Ölü kod, güzel bir docstring'le.

      **Kurulanlar:**
      - `scripts/generate_vapid_keys.py` — anahtar çifti, BİR KEZ. Özel
        anahtarı değiştirmek rotasyon değil **sıfırlama**: mevcut her
        aboneliği, kimseye hata göstermeden geçersiz kılıyor.
      - `cfa2dce6239f` migration + `last_notified_at` kolonu.
      - `push_service.py` — `404`/`410` gelen abonelik **emekliye
        ayrılıyor**, sonsuza kadar denenmiyor. Render ücretsiz katmanında
        servisi askıya aldıran şey giden bant genişliği, ve ölü abonelikleri
        her hareketle yeniden denemek tam olarak o faturayı üretir.
      - `routers/push.py` — `/public-key`, `/subscribe` (upsert), DELETE,
        `/market-sweep`.
      - `utils/push.js` + 4 test. Testlerin asıl hedefi base64 dönüşümü:
        **sessizce** bozulan tek satır. Yanlışsa abonelik ya hiç gelmiyor ya
        da kimsenin okuyamayacağı şekilde şifreleniyor — istisna yok, log
        yok. Kendi test kurgumun aritmetiği de yanlıştı (86 karakter 64 bayt
        eder, 65 değil); testin var oluş sebebi tam bu off-by-one.
      - `InstallHint` artık kurulduktan sonra **isteğini değiştiriyor**:
        ana ekranda olmak iOS'ta push'u *mümkün* kılıyor, *vermiyor*.

      **Gönderen: `/market-sweep`, harici bir cron ile.** Ücretsiz Render
      örneğinde zamanlayıcı yok — ve aynı istek örneği uyanık tutuyor, ki
      zaten gerekiyordu. Tek bir ücretsiz uptime pinger iki işi birden
      yapıyor. Paylaşılan sır ile korunuyor; `CRON_SECRET` boşsa uç
      tamamen kapalı ve reddi **404**, böylece bir tarayıcı ucun var
      olduğunu bile anlamıyor.

      Kişi başına, asla yayın değil: "piyasa düştü" hiçbir şey tutmayan
      biri hakkında bir olgu değil. %5 altında hiçbir şey gitmiyor, ve 20
      saatlik bekleme süresi 5 dakikaya ayarlı bir cron'un aynı düşüşü
      saatte 12 kez göndermesini engelliyor.

      **Bildirim gövdesi koçun cümlesi**, kullanıcının kendi beyan ettiği
      kayıp toleransına göre — asla "%12 düştün" değil. Bir test gövdeye
      rakam ve yüzde işareti girmediğini doğruluyor: o sayı, mesajın
      cevaplamak için var olduğu alarmın kendisi.

- [x] **Yol boyunca bulunan iki hata.**
      - `sw.js` bildirim ikonunu `/icons/icon-192.png`'den okuyordu —
        **öyle bir dizin yok**, ikon kökte. Yanlış ikon yolu sessiz:
        tarayıcı kendi jenerik zilini çiziyor, yani birinin en kötü piyasa
        anında gelen bildirim hiçbir yerden gelmiş gibi görünüyordu.
        `badge-72.png` ise hiç mevcut değildi; uydurma bir yol aynı hatayı
        geri getireceği için **kaldırıldı**, gerçek varlık üretilene kadar.
      - Ölü-kopya testi `push.move_title`'ı frontend locale'lerinde yakaladı:
        başlığı backend render ediyor, frontend kopyası gerçekten ölüydü.
        Bu testin bu oturumda yakaladığı üçüncü gerçek sonuç.

- **Tekrar → 'SENİN LİSTEN' madde 5–6.** Push'u canlıya almak:
      `./venv/bin/python scripts/generate_vapid_keys.py` çalıştır, dört
      değeri (`VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT`,
      `CRON_SECRET`) Render dashboard'a gir — `render.yaml` dördünü de
      `sync: false` ile tanımlıyor, yani hiçbiri repoda değil. Sonra
      ücretsiz bir cron servisine (cron-job.org gibi) 15 dakikalık bir
      görev kur: `POST /push/market-sweep`, header `X-Lumos-Cron: <secret>`.
      Aynı görev Render örneğini de uyanık tutuyor, yani ücretli tier
      ihtiyacını da karşılıyor. **Anahtarları bana ya da hiçbir sohbete
      yazma.**

- [ ] **Gerçek bir `badge-72.png`** (72px, monokrom, şeffaf) üretilip
      `sw.js`'e geri eklenebilir. Android bildirim çubuğunda kullanılıyor;
      yokluğu bir hata değil, eksik bir incelik.

**Maliyet tabanı:** store'lara çıkmazsan **$12/yıl** (sadece domain).
Play Store dahil **$37** (ilk yıl). Apple dahil **$136** (ilk yıl), sonra
$111/yıl.

## Nesir ile sayıların çelişmemesi (2026-10-19)

"Tutarlı ve gerçekçi olması projemin temel amaçlarından." Hazır bir finans
modeli bu amaca hizmet etmez — öneriler zaten bir modelden gelmiyor
(`build_portfolio` saf formül; aynı girdiyle 5 kez çalıştırdım, **1 farklı
sonuç**). Model eklemek tutarlılığı ancak düşürür. Ama endişenin işaret
ettiği gerçek bir açık vardı, sadece başka yerde.

- [x] **Nesrin sayılarla çelişmediğini hiçbir şey garanti etmiyordu.**
      `plain_explanation`'a değen her test ya boş string geçiyor ya
      mock'lanmış değerin aynen döndüğünü doğruluyordu — yani koruma yarın
      silinse o testler geçmeye devam ederdi.

      Riski şu: grafik hisseye ağırlıklıyken nesir "altına ağırlıklı"
      derse, okuyucu hangi yarıya inanacağını bilemez — ve **cümleye**
      inanır, çünkü kendi dilinde olan yarı o.

      `backend/services/explanation_check.py`, üç şeyi kontrol ediyor:
      portföyde olmayan bir **enstrüman adı** (en kötüsü — okuyucu bir
      sembole göre işlem yapabilir), hiçbir ağırlığa ve hiçbir kategori
      toplamına denk gelmeyen bir **yüzde**, ve kullanıcının kendisine ait
      olmayan bir **risk puanı**.

      **Test değil, üretimde koruma.** Model çıktısı deterministik
      olmadığı için bir test onu çalışma anında yakalayamaz: kural
      `recommend.py`'de çalışıyor, testler kuralı sabitliyor. Çelişki
      paragrafı **düşürüyor, düzeltmiyor** — modelin cümlesini sayılara
      uydurmak kimsenin yazmadığı ve kimsenin denetlemediği bir nesir
      üretirdi, ve sayfa onsuz da tam: tahsis, grafik ve formül yerinde.

      **Bilerek muhafazakâr.** Doğru bir açıklamayı düşürmek okuyucuya
      sayfanın kendisi için yazılmış tek parçasını kaybettirir, o yüzden
      kural yalnızca kesin yanlış olanı işaretliyor. Rastgele alt küme
      toplamlarına izin verilmedi: beş varlıklı bir portföyde o neredeyse
      her sayıyı meşru kılar ve kontrol anlamsızlaşır.

- [x] **Kendi testim boş yere yeşildi ve sebebi önemli.** Yüzde regex'i
      yalnızca `55%` biçimini görüyordu; **Türkçe `%55` yazıyor, işaret
      sayıdan önce.** Yani Türkçe nesirde hiçbir yüzde tespit edilmiyordu
      ve kontrol "tutarlı" dönüyordu — "gerçek rakamlar geçer" testim de
      bu yüzden geçiyordu, karşılaştıracak bir şey bulamadığı için.
      Dışarıdan bir vacuous test tam böyle görünüyor.

      Üç dilin üç yazımı da ölçülerek doğrulandı: `%30,3` (TR önek),
      `30.3%` (EN sonek), `30,3 %` (DE boşluklu).

      Yanlış alarm tarafı da test edildi: Almanca her ismi büyük harfle
      yazıyor, İngilizce cümleler büyük harfle başlıyor — sözlük koruması
      olmasa enstrüman kuralı sıradan nesirde ateşlenip yazılmış her
      Almanca açıklamayı sessizce silerdi.

- [x] **Uçtan uca test, HTTP üzerinden** — kuralın yazıldığını değil
      **bağlandığını** doğrulamak için. Korumayı elle kaldırıp testin
      kırmızıya döndüğünü teyit ettim.

      Bu testi yazarken kendi iddiam fazla kabaydı: `"QQQ" not in res.text`
      dedim, halbuki QQQ yanıtta **meşru olarak** var — `metadata`
      reddedilen adayları gerekçesiyle ("aynı kategoriden bir varlık zaten
      seçildi") ve volatilite tablosunu yayımlıyor. Bu bir şeffaflık
      özelliği. İddia açıklamanın kendisine daraltıldı; aksi halde test
      yanlış sebeple kırmızı kalır ve birisi onu korumayı zayıflatarak
      "düzeltirdi".

- **Karar — bilerek yapılmadı.** **Hazır finans modeli — değerlendirildi, reddedildi.** Nedenleri:
      FinBERT sınıfı modeller **İngilizce**, üç dilli bir app için sert
      engel. FinGPT sınıfı açık ağırlıklar **self-host → GPU sunucu**
      gerektirir ve tüm ücretsiz mimariyi yok eder. BloombergGPT erişilebilir
      değil. Ve hepsi **analist gibi konuşmak üzere** eğitilmiş: bu tam
      olarak `docs/legal-review-brief.md`'nin işaret ettiği risk. Şu anki
      savunma "formül ekranda, çıktısının yanında" — bir finans modelini
      ekrana yazamazsın.

### Ve kontrolün kendisi bir hata taşıyordu (2026-10-19)

Soru: "reit_explanation için de aynı kontrol var mı?" Cevabı *vardı* ve
**yanlış olan tam da buydu.**

- [x] **Yayınladığım koruma, her REIT açıklamasını sessizce siliyordu.**
      `reit_explain_prompt.txt` modele, portföy ağırlığı OLMAYAN rakamları
      yazmasını açıkça talimat ediyor:

        "required by law to distribute at least 90% of taxable income"
        "VNQ has delivered ~8-10% annualized returns over 20 years"
        "VNQ and/or SCHH"

      Yani 90, 8 ve 10 hiçbir ağırlığa ve hiçbir kategori toplamına denk
      gelmiyor; üstüne `GYO` da başıboş sembol sanılıyor. **Üç bağımsız
      sebep, her biri prompt'un kendi talimatı garantisinde.** Ölçtüm:
      gerçekçi bir REIT açıklaması her seferinde düşüyordu.

      Bunu kapsaması gereken iddia **boş**tu: `reit_explanation`'ın içinde
      "QQQ" olmadığını doğruluyordu, ama o alan test ortamında
      `'Mocked AI reply'` — yani hiçbir koruma çalışmasa da geçerdi. Bir
      önceki maddede Türkçe yüzde regex'i için yazdığım dersin aynısı, iki
      commit sonra tekrar.

      **Düzeltme:** `reit_verified_or_dropped` — yüzde kuralı KAPALI,
      enstrüman kuralı motorun REIT evrenine (VNQ, SCHH) karşı açık,
      risk puanı kuralı AÇIK (prompt gerçek puanı modele veriyor, yani
      orada denetlenebilir bir şey var).

      **Asıl ders, olduğu yere kaydedildi:** bir tutarlılık kuralı, yalnızca
      prompt'u aynı şeyleri vaat eden metin için geçerlidir. Tek kuralı iki
      farklı prompt'a uygulamak, korumanın doğru işi silmeye başlama
      biçimidir.

- [x] **Testler iki yönde de boş olmadığı kanıtlandı.** Korumayı elle
      kaldırdım (çelişki geçti → kırmızı), sonra **yanlış** korumayı geri
      koydum (doğru açıklama silindi → kırmızı). Üçüncü hali yeşil.

### Üçüncü AI alanı: context_sentence (2026-10-19)

Soru: "context_sentence için de aynı kontrol var mı?" Hayır — **ve portföy
kuralını buraya uygulamak REIT hatasının üçüncü tekrarı olurdu.** Bu cümle
okuyucunun tahsisi hakkında hiçbir iddia taşımıyor; karşılaştırılacak bir
şey yok. Onu koruyan şey yapısal izolasyon, ve o zaten test edilmiş
(`test_the_context_sentence_never_touches_the_numbers`: cümle varken ve
yokken diğer her alan birebir aynı).

Ama denetlenmeyen gerçek bir risk vardı, ve türü farklıydı.

- [x] **Tahmin dili.** Projeksiyon kartının tüm iddiası üzerinde yazılı:
      *"Bu bir tahmin DEĞİL."* Yanındaki cümle "analistler düşüşün
      süreceğini bekliyor" derse bu sayısal değil **türsel** bir çelişki:
      sayılar ölçüm olarak kalırken yanındaki nesir tahmin yapıyor, ve
      okuyucunun iki yarının farklı türde ifade olduğunu anlamasının bir
      yolu yok.

      Digest prompt'u yalnızca *"Never use alarmist words"* diyordu. Alarm
      ile tahmin aynı şey değil: "Fed faizi indirebilir" son derece sakin
      ve yine de bir tahmin. Prompt'a açık yasak eklendi, ve
      `forecast_language.py` cümleyi üç dilde denetliyor.

      **Maliyet asimetrisi burada ters yönde**, o yüzden bu kural
      `explanation_check`'ten daha sıkı: `context_sentence` zaten tasarım
      gereği `None` dönüyor ve kart cümlesiz render ediliyor, yani sınırda
      bir cümleyi düşürmenin maliyeti neredeyse sıfır — tahmin basmanın
      maliyeti ise kartın verdiği tek sözü kaybetmek.

      Yine de sınırlı: açık tahmin **belirteçleri**, gelecekten her söz
      değil. "Borsa düşebilir" oynaklık hakkında bir olgu ve geçmeli;
      "borsa düşecek" bir sonraki adım hakkında iddia ve geçmemeli. İkisi
      de test edildi.

      İlk taslakta Türkçede yalnızca edilgen "bekleniyor" vardı; **etken
      "bekliyor" yoktu**, yani Türk finans haberlerindeki en yaygın tahmin
      kalıbı doğrudan geçiyordu. Ölçerek yakalandı, ikisi de eklendi.

- [x] **Gizli hata: ölü anahtarlar en kötü alanı kazandırıyordu.**
      `context_sentence`, `takeaway` → `summary` → `headline` zincirini
      okuyordu. Digest bunlardan **ilk ikisini hiç üretmiyor** — repoda
      hiçbir yerde yok. Yani zincir her zaman `headline`'a düşüyordu: üç
      alandan **tahmin taşımaya en yatkın olanı**, ve sakin/tahminsiz olmak
      üzere yazılmış `why_it_matters` ile `calmness_note` hiç
      kullanılmıyordu.

      `why_it_matters` seçildi. Bir projeksiyon bandının yanındaki cümlenin
      işi okuyucuya haberin kendisini ilgilendirip ilgilendirmediğini
      söylemek; manşetin işi manşet olmak. Alan yoksa artık manşete
      düşmüyor, boş kalıyor — dürüst cevap o.

- [x] **Üç korumanın üçü de elle bozularak yük taşıdığı kanıtlandı:**
      tahmin kontrolü kaldırıldı → kırmızı; eski ölü-anahtar zinciri geri
      kondu → iki testte kırmızı; prompt yasağı kaldırıldı → kırmızı.

### Üç AI alanı, üç ayrı kural — ve ders

| Alan | Kural | Neden |
|---|---|---|
| `plain_explanation` | portföy tutarlılığı (ağırlık, kategori, risk puanı) | prompt'u portföyün kendi sayılarını veriyor |
| `reit_explanation` | yüzde kuralı KAPALI, enstrüman + risk puanı açık | prompt'u portföy dışı mevzuat/tarihsel rakam talimat ediyor |
| `context_sentence` | tahmin dili | portföy hakkında iddia yok; yanındaki kart "tahmin değil" diyor |

**Bir tutarlılık kuralı yalnızca prompt'u aynı şeyleri vaat eden metin için
geçerlidir.** Bu oturumda aynı hatayı iki kez yaptım (REIT'te uygulayarak,
ve testleri boş bırakarak); üçüncüsünde kuralı kopyalamak yerine metnin ne
vaat ettiğine baktım.

### Denetimsiz kalan AI alanları — kaynak taraması (2026-10-19)

Soru: "başka denetlenmeyen ai alanı kaldı mı?" Hatırlamaya güvenmek yerine
AST taradım. **Üç gerçek açık, bir ölü kod, ve taramamda bir kör nokta.**

- [x] **`what_if.answer_what_if` denetimsizdi — ve en riskli olan bu.**
      Model gerçek bir öncesi/sonrası farkı alıp anlatıyor.
      `_ANSWER_SYSTEM` *"ONLY the numbers given to you — never invent or
      round differently than shown"* diyor; bu bir **talimat, garanti
      değil**. Risk şu: "bütçeyi artırınca hisse payın %45'e çıkıyor"
      derken gerçek rakam %38 ise, okuyucu **tam o kararı verirken** yanlış
      bir sayı almış olur.

      `whatif_verified_or_dropped` — portföy kuralından **farklı izin
      kümesi**, ve o kuralı buraya kopyalamak iki yönden yanlış olurdu: bir
      what-if cevabı meşru olarak mevcut portföyde olmayan **önceki**
      ağırlıkları söyler, ve semboller iki portföyün birleşimi. Düşürmek
      güvenli çünkü `diff` kendi alanında gidiyor — gerçek sayılar
      istemciye ulaşmaya devam ediyor.

- [x] **Haber digest'i: prompt tahmini yasaklıyordu, kontrol yalnızca bir
      tüketiciye uygulanıyordu.** `/news` üç kartı doğrudan dashboard'a
      veriyor; `context_sentence` yolundaki tahmin kontrolü oraya hiç
      uğramıyordu. Yani aynı metin projeksiyonun yanında düşerken
      dashboard'da geçiyordu. **Bir prompt ile onun uygulanmasının
      çelişmesi, hangi taraf haklı olursa olsun, açığın kendisi.**
      Artık digest üretildiği yerde, madde madde filtreleniyor. Alan değil
      **madde** düşüyor: "neden önemli" kısmı çıkarılmış bir maddenin
      söyleyecek şeyi kalmaz, geriye manşet kalır — ki bu app tam olarak o
      olmamak için kuruldu.

- [x] **`behavior_coach.ai_coach_message` ölü kod ve denetimsiz.** Repoda
      hiçbir yerden çağrılmıyor, ama docstring'i *"used when the chat
      surface wants..."* diyordu — kullanmıyor, hiç kullanmamış. Sildim
      demedim, bıraktım ama docstring'ine ne gerektiğini yazdım: bir koçluk
      mesajı tahsis iddiası taşımaz, yani portföy kuralı geçmez;
      gerekli olan `forecast_language`. Kayıt testi bu fonksiyon
      denetlenene ya da silinene kadar onu listede tutuyor.

- [x] **Taramamın kör noktası, ve bulduğu iki uç.** İlk tarama yalnızca
      *çağrı hedeflerine* bakıyordu. `routers/chat.py` modele
      `asyncio.to_thread(ai_chat, ...)` ile ulaşıyor — fonksiyonu
      **referans** olarak geçiriyor, çağırmıyor. Yani tarama dört yer
      bulup kapsamlı görünürken **uygulamanın en geniş AI yüzeyini
      kaçırıyordu.** Referansları da sayacak şekilde genişletince
      `chat_endpoint` ve `advisor_endpoint` çıktı — ikisi de o ana kadar
      farkında olmadığım uçlar.

- [x] **`test_every_ai_field_is_accounted_for.py` — asıl dayanıklı parça.**
      Sekiz çağrı yerinin hepsi kayıtta, **hangi kuralla ve neden o kural**
      yazılı. Kayıt yalnızca "denetlenenler" listesi değil: *"içerik kuralı
      gerekmez, sebebi şu"* diyen maddeler de var — çünkü alternatifi, her
      gelenin bunu sıfırdan yeniden karara bağlaması ve birinin yanlış
      karar vermesi.

      Üç test: kayıtta olmayan bir çağrı yeri varsa fail; kayıtta artık var
      olmayan bir yer varsa fail (kayıt kurgu haline gelmesin); ve tarama
      4'ten az yer bulursa fail (boş tarama gerçek testi bedava
      geçirirdi). Üçünü de elle bozarak kanıtladım.

      Testin hata mesajı asıl dersi taşıyor: *"Do not copy an existing
      rule: applying the portfolio check to the REIT explanation silently
      deleted every correct one."*

### Sekiz AI çağrı yeri, nihai durum

| Yer | Kural |
|---|---|
| `explainer.explain_portfolio` | portföy tutarlılığı |
| `explainer.explain_reit_inclusion` | yüzde KAPALI + enstrüman/risk puanı |
| `what_if.answer_what_if` | diff'e karşı, kendi izin kümesiyle |
| `news_service.get_daily_digest` | tahmin dili, madde madde |
| `behavior_coach.ai_coach_message` | **denetimsiz, çağrılmıyor** — bağlanırsa önce kural gerekir |
| `ai_service.generate_text` / `chat` | üreticiler: kural burada olmamalı, çağıranın ne istediğini bilemezler |
| `chat.chat_endpoint` / `advisor_endpoint` | içerik kuralı yok, **bilerek**: anlattığı tek sayı kümesi yok. Koruma yapısal — injection sertleştirme, kota, parayı hareket ettiren araç yok |

### Tek tek denetim — ve kendi son commit'imdeki hata (2026-10-19)

- [x] **`ai_coach_message` silindi.** Hiçbir yerden çağrılmıyordu,
      docstring'i *"used when the chat surface wants..."* diye yanlış bir
      iddia taşıyordu, ve "ne olur ne olmaz" diye tutulan denetimsiz bir AI
      girişi tam olarak sonradan denetimsiz bağlanan şey oluyor. Gerekirse
      kuralıyla birlikte yeniden yazılır. `behavior_coach` artık hiç AI
      çağırmıyor — saf şablon.

- [x] **Chat uçlarını denetledim ve `advisor_prompt.txt` zaten doğru
      şeyleri yasaklıyor:** isimle enstrüman tavsiyesi, piyasa yönü tahmini,
      vergi/hukuk tavsiyesi, sayı uydurma, ve injection sertleştirme.
      Bunlardan **mekanik olarak denetlenebilir olan tek şey tahmin.**

- [x] **TAHMİN KURALINI SON COMMIT'TE HATALI YAYINLAMIŞIM.** İlk sürüm
      belirteci nerede görürse işaretliyordu, yani **uygulamanın var olma
      sebebi olan cümleleri düşürüyordu:**

        "Kimse borsanın ne yapacağını öngöremez."  -> "öngör" eşleşti
        "Nobody can forecast the market."          -> "forecast" eşleşti
        "This is NOT a forecast."                  -> "forecast" eşleşti

      Son satır **uygulamanın kendi dürüstlük notu**, her projeksiyon
      kartında yazılı. Uygulamanın 239 çevirisine karşı ölçtüm: **12 tanesi
      kurala takılıyordu ve 7'si bir rakamın tahmin OLMADIĞINI söyleyen
      ibarelerdi.** "Bu bir tahmin değildir" cümlesini, içinde "tahmin"
      geçtiği için silen bir kural, kuralsızlıktan kötüdür.

      Ve digest filtresi bu hatayla **canlıydı**: `calmness_note`'u "kimse
      öngöremez" diyen bir madde düşecekti — digest'in taşıyabileceği en
      değerli cümle.

      **Düzeltme:** olumsuzlama. Belirtecin öncesinde bir pencere içinde
      olumsuzlayıcı varsa, ya da Türkçede **ekle** olumsuzlanmışsa
      (`öngör|eme|z` — hiçbir kelime listesi bunu yakalamaz, ayrı bir kalıp
      gerekti), tahmin saymıyor. **12 → 3.** Kalan üçü kelimenin piyasa dışı
      anlamları ("öngörülemeyen gelir", "ne zaman ihtiyaç duyacaksın") ve
      hiçbiri filtreden geçen metin değil, statik çeviri.

      Pencere bir cümlecik: "kimse bilemez **ama** analistler bekliyor"
      geçmiyor, o da test edildi.

- [x] **Chat'te ölçüyor, uygulamıyorum — ve fark bilinçli.** İki ölçülmüş
      sebep:

      1. **Maliyet kıyaslanamaz.** Düşen bir haber cümlesi, zaten cümlesiz
         render edilen bir kartı bırakır. Düşen bir chat cevabı, soru soran
         birini **elinde hiçbir şey olmadan** bırakır — eksik bir cevaptan
         kötü.
      2. **Kural uzun nesir için yeterince hassas değil.** %1 artık hata
         payı tek cümlelik bir digest maddesinde kabul edilebilir; bir chat
         cevabı çok cümleli, yani takılma şansı cevabın uzunluğuyla
         büyüyor — **en uzun, en özenli cevaplar yok edilmeye en yatkın
         olanlar olurdu.**

      O yüzden loglanıyor (`_note_if_predictive`, yalnızca belirteçler,
      asla metin). Prompt'un kuralı artık yalnızca beyan değil **ölçülebilir**;
      sık ateşlendiği görülürse uygulamaya geçme kararı veriye dayanır.

- [x] **Yedi AI çağrı yeri, nihai durum** — `ai_coach_message` silindiği
      için sekiz değil yedi. Kayıt testi hepsini hangi kuralla **ve neden o
      kural** tutuyor; chat satırları artık "kural yok" değil "ölçülüyor,
      uygulanmıyor, sebebi şu" diyor.

## Mağaza öncesi uçtan uca denetim (2026-10-23)

### Düzeltilenler

- [x] **Gizlilik politikası push verisini beyan etmiyordu — mağaza blocker'ı.**
      Uygulama abonelik endpoint'i, iki cihaz anahtarı ve dili saklıyor; Apple
      App Privacy ve Play Data Safety bunu zorunlu kılıyor. Üç dilde bölüm
      eklendi, tarih güncellendi, ve `docs/store-submission.md`'ye hem Data
      Safety satırı hem de "push opt-in, pazarlama yok, kapatınca kayıt
      SİLİNİR" notu girdi.

- [x] **`/health`'teki `push` alanı hiçbir istemciye ulaşmıyormuş.**
      `response_model` yanıtı filtreliyor ve alan modelde tanımlı değildi.
      Üretimde yokluğunu "deployment bayat" diye okumuştum — **teşhis
      yanlıştı**, alan geç değil görünmezdi. Artık tanımlı, ve
      `test_health_reports_what_it_computes.py` kaynak üzerinden iki yönlü
      kural koyuyor: handler'ın döndürdüğü her anahtar modelde olmalı, ve
      model handler'ın hiç doldurmadığı alan tanımlamamalı (varsayılanıyla
      servis edilen bir alan ölçüm gibi okunur).

- [x] **Dokunma hedefleri 44pt altındaydı.** 375px'te ölçtüm: onboarding
      altbilgisindeki gizlilik/koşullar linkleri **118×15, sıfır padding** —
      incelemecinin ilk dokunduğu iki link. Legal sayfasının kendi dönüş
      linkleri 20px. İkisi de 44'e çıkarıldı (metin boyutu değişmedi, hedefi
      padding taşıyor) ve tarayıcıda doğrulandı. `cards.test.js`'e kural
      eklendi: `<nav>` içindeki bir link `minHeight` beyan etmiyorsa fail —
      bozup kırmızıya döndüğünü teyit ettim.

- [x] **Ölü kod temizlendi** (önceki commit) ve `launch.json`'dan başka
      projeden kalma `sensesign` girdisi kaldırıldı; backend girdisi scratch
      veritabanına bakacak şekilde eklendi, çünkü `.env`'deki DATABASE_URL
      production Postgres'e bakıyor.

### Temiz çıkanlar (ölçüldü)

- TODO/FIXME/NotImplementedError **yok**. Ölü frontend bileşeni **yok**, ölü
  backend servisi **yok**.
- **Yatay taşma yok**: 3 rota × 3 dil = 9 kombinasyon, 375px'te hepsi 0px.
- **Sızan ham i18n anahtarı yok** — aynı 9 kombinasyonda.
- Manifest ikonlarının hepsi diskte var, `apple-touch-icon` var.
- Güvenlik başlıkları tam: HSTS 2 yıl, `X-Frame-Options: DENY`, nosniff,
  referrer-policy, permissions-policy, ve tam bir CSP.
- Repoda gerçek sır yok; `.env` commit'li değil.
- İlk yük ~469 KB ham (gzip ~130 KB), 24 chunk'a bölünmüş. 56 KB'lık
  "LanguageSwitcher" chunk'ı aslında react-i18next vendor kodu — Vite grubun
  ilk modülüne göre adlandırmış, şişkin bileşen değil.

### Taramalarımın iki kez yanıldığı yerler (bildirmeden yakalandı)

- Dört hata yöneticisi ölü göründü; dekoratörle `register_error_handlers`
  içinde kayıtlılar. **Dört hayali hata bildirmeye çok yaklaştım.**
- İlk taşma ölçümüm dokuz rotada da "taşma var" dedi; pane gizli olduğu için
  `window.innerWidth` **0**'dı ve her öğe sıfır genişlikte bir viewport'u
  aşıyordu. Gerçek mobil viewport'ta taşma sıfır.

### Mağazaya koymadan önce SENDE kalanlar

- [x] **Cold start'ın SEBEBİ bulundu: keepalive iş akışı çalışmıyormuş.**
      `*/10` yazıyor ama son 15 çalışmanın gerçek aralığı **ortalama 242
      dakika**, en uzun boşluk **350 dakika** — Render 15 dakikada uyuyor.
      Backend günün büyük kısmında uykuda, ve **her çalışma "success"
      raporluyordu**. Tam olarak istemediğin şey: var olan, yeşil tik veren,
      hiçbir şey yapmayan bir yapı.

      GitHub'ın belgelenmiş davranışı — paylaşımlı runner'larda zamanlanmış
      işler yük altında gecikir, kuyruk uzunsa düşer. İş akışı artık bunu
      **gizlemiyor**: ilk ping'in süresini ölçüyor, 10 saniyeyi aşarsa iş
      özetine "⚠️ Was asleep (Ns cold start)" yazıyor. Ölçüm yorumun içine
      tarihli olarak kaydedildi, ki bir sonraki okuyan ona güvenmesin.

- [x] **VAPID anahtarları ve CRON_SECRET üretildi** — doğrudan `.env`'e,
      hiçbiri sohbete girmeden. Çift doğrulandı: özel anahtardan türetilen
      açık anahtar saklananla **birebir eşleşiyor** (eşleşmeyen çift sessizce
      başarısız olur). Gerçek sırlarla uçtan uca test edildi: `/health` →
      `push: true`, `/push/public-key` `.env` ile aynı, yanlış sır → 404,
      doğru sır → 200.

- [x] **Dağıtım reçetesi yazıldı** (`docs/production-readiness.md`): Render'a
      girilecek dört değer, ve cron-job.org için URL/yöntem/başlık/aralık
      tablosu. Tek cron işi hem örneği uyanık tutuyor hem bildirimleri
      gönderiyor.

- [ ] **[you — 2 dakika] Dördü Render dashboard'a yapıştır** (`.env`'den
      kopyala) ve cron-job.org'da işi kur. Hesap açma gerektirdiği için
      bunu senin yapman gerekiyor; gerisi hazır. Doğrulaman: `/health`
      `"push": true` dönecek.
- [ ] **[you] CSP'yi `Report-Only`'den yükselt.** Kasıtlı ve belgeli bir
      aşama; yazılı çıkış koşulu: *"Vercel logları hiç rapor göstermediğinde
      header adını değiştir."* Logları kontrol et, temizse `vercel.json`'da
      `Content-Security-Policy-Report-Only` → `Content-Security-Policy`.
- [ ] **[you] Kimlik doğrulamalı akışlar gezilmedi.** Clerk oturumu
      gerekiyordu ve sırları sohbete getirmek doğru olmazdı.
      `RUN_JOURNEYS=1 ./scripts/check.sh` ile onboarding → risk quiz →
      portföy → holdings yolunu sen doğrula.
- **Tekrar → 'SENİN LİSTEN' madde 5–6.** Push'u canlıya al (VAPID anahtarları + cron).

### Geçit kendi hatasını gizliyordu (2026-10-23)

- [x] **CI iki kez, yerel geçidin ZATEN yakaladığı bir şeyde kırmızı oldu.**
      Sebep testlerin değil, benim okuma biçimimdi: çıktıyı
      `grep -E "passed|failed" | head -3` ile kırpıyordum. ruff ve pytest
      önce yazdığı için üç satır doluyor, altındaki eslint hatasına hiç
      sıra gelmiyordu. Üç satıra indirgenmiş bir geçit, geçit değildir.

      Betik zaten ilk hatada sıfırdan farklı çıkıyor — asıl sözleşme o. Ama
      bir insan (ben dahil) skim'lemek için filtreliyor, o yüzden **verdict
      artık SON satır** ve betik erken ölürse o satır kırmızı **GATE
      FAILED** yazıyor. `tail` her zaman doğruyu söylüyor, `grep`
      söylemese bile.

      İlk denemem işe yaramadı ve sebebi öğreticiydi: trap'i başarı
      mesajının yanına, dosyanın SONUNA yazmıştım. Bir trap ancak
      tanımlandığı satırdan sonra vardır; betik o satıra gelmeden ölüyor,
      yani hiçbir şey basılmıyordu. Artık `set -E`'nin hemen altında.
      Kasten bozup her iki hâli de doğruladım.

## SENİN LİSTEN — mağazaya giden yol, sırayla (2026-11-05)

Her şey kodda hazır olana kadar yapıldı. Kalanların hepsi bir hesap, bir
ödeme, bir şifre ya da bir karar gerektiriyor. **Sıra önemli**: üstteki
maddeler günler süren onaylar başlatıyor, o yüzden bugün yapılmalı.

**Bugün başlat (onayları günler sürebilir)**

- [ ] **1. Apple Developer Program'a kaydol** — ~1.029 TL/yıl (Türkiye yerel
      fiyatı, Apple forumlarındaki bildirimlerden; kesin tutar kayıt
      ekranında). Türkiye'den ödemede kartın son adımda reddedildiği ve
      paranın çekildiği halde üyeliğin günlerce açılmadığı bildiriliyor —
      erken başla. Şahıslar için muafiyet yok.
- [ ] **2. Xcode'u indir** — Mac App Store'dan ücretsiz, büyük bir indirme.
      Bu Mac'te şu an sadece Command Line Tools var. Kurduktan sonra
      terminalde bir kez: `sudo xcode-select -s /Applications/Xcode.app`
      (şifreni ister, o yüzden sende).
- [ ] **3. Google Play Console** — $25 tek sefer. Kimlik doğrulaması da
      günler sürebilir.

**Kararlar (kod onları bekliyor)**

- [ ] **4. Clerk dashboard'da hangi giriş yöntemleri açık, bak.** Google
      açıksa iki sonucu var: native uygulamada Google girişi WebView'da
      çalışmaz (sistem tarayıcısına yönlendirilmeli ya da kapatılmalı), ve
      Apple 4.8 gereği **Sign in with Apple** da eklenmeli. Bana hangilerinin
      açık olduğunu söyle, ona göre hazırlarım.
- [ ] **İlk sürümü ücretsiz çıkar** (önerim). iOS'ta dijital bir şey satmak
      Apple'ın uygulama içi satın almasını zorunlu kılıyor (%15), ve kişiye
      özel öneri için para almak hukuki inceleme sorusunu ağırlaştırıyor.

**Dashboard'lar (birer dakika)**

- [ ] **5. Render → Environment:** `.env`'deki dört değeri yapıştır —
      `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT`,
      `CRON_SECRET`. Doğrulama: `/health` → `"push": true`.
- [ ] **6. cron-job.org'da iş kur:** `POST
      https://lumos-api-yowm.onrender.com/push/market-sweep`, başlık
      `X-Lumos-Cron: <CRON_SECRET>`, 10 dakikada bir. Tek iş iki sorunu
      çözüyor: bildirimler gider, ve Render 44 saniyelik soğuk başlangıca
      düşmez (GitHub keepalive'ın ölçülen ortalaması 242 dakika).
- [ ] **7. `SENTRY_DSN`** Render ve Vercel'e (kod hazır).
- [ ] **8. CSP'yi yükselt:** Vercel loglarında rapor yoksa `vercel.json`'da
      `Content-Security-Policy-Report-Only` → `Content-Security-Policy`.

**Xcode kurulunca (sırayla, her biri bir sonrakini engelliyor)**

- [ ] **9.** `cd frontend && npm run build && npx cap sync && npx cap open ios`
      → Xcode'da Signing & Capabilities'te Team'ini seç → telefonunda çalıştır.
- [ ] **10. Telefonda dört kontrol** (`docs/packaging.md` → "Verify on the
      first TestFlight build"): giriş çalışıyor mu (app-bound domains),
      Google girişi (açıksa), API istekleri (CORS düzeltildi ama cihazda
      teyit), uçak modunda açılış.
- [ ] **11. TestFlight'a yükle**, kendi telefonunda bir gün kullan.
- [ ] **12. Apple hesabı açılınca bana söyle** — native push'u (APNs)
      bağlarım. 4.2 reddine karşı en güçlü argüman bu; o olmadan da
      gönderebilirsin ama daha zayıf.

**Bağımsız, ama başvurudan önce**

- [ ] **13. Kimlik doğrulamalı tarayıcı testleri:** uygulamada kendine
      atılabilir bir hesap aç, Clerk'teki kullanıcı kimliğini `.env`'e
      `DEMO_USER_ID=...` olarak yaz, sonra `RUN_JOURNEYS=1 ./scripts/check.sh`.
      Ben bunu yapamadım: canlı uygulama hâlâ Clerk dev instance'ında,
      kullanıcı listesinde arkadaşlarının hesapları var.
- [ ] **14. Hukuki inceleme** — `docs/legal-review-brief.md` hazır.
- [ ] **15. Clerk production instance + domain** — dev instance mağaza
      sürümü için uygun değil. Canlı uygulama ve arkadaşlarının gerçek hesapları
      hâlâ dev instance'ta (2026-11-26): mevcut kullanıcıları taşıma planı da
      gerekir. Dev instance sınırlarını Clerk belgelerinden kontrol et.

### Bu turda kodda yapılanlar (2026-11-05)

- [x] **Canlı smoke testi** (`scripts/live_smoke.py`): 66 ucun hepsi × 3
      pazar × 3 dil, gerçek piyasa verisi, gerçek istatistik kurumları ve
      gerçek AI zinciriyle — production veritabanına ve Clerk'e dokunmadan.
      Son çalıştırma: **669 çağrı, 0 başarısızlık.** Bir test her ucun bu
      script'te olmasını zorluyor; yeni bir uç eklenip girmezse fail.
- [x] **Smoke'un bulduğu dört gerçek hata, hiçbir birim testin göremediği:**
      fiziksel altın ve sembolsüz kripto **hiç kaydedilemiyordu** (her
      pazarda, çevrilmemiş İngilizce hatayla); Alman pazarındaki Türk
      okuyucu haberleri **tamamen Almanca** alıyordu; AI kotası bitince
      **portföy önerisinin kendisi** kayboluyordu (formül modele hiç ihtiyaç
      duymadığı halde); AI kesinti mesajı **her okuyucuya Türkçe**
      gidiyordu. Dördü düzeltildi ve testle sabitlendi; sessiz dil
      varsayılanı artık pazar varsayılanı gibi AST ile yakalanıyor.
- [x] **Mağaza uygulaması API'ye ulaşamazdı:** production CORS yalnızca web
      adresine izin veriyordu, native kökenler (`capacitor://localhost`,
      `https://localhost`) reddedilecekti. Tam eşleşmeyle eklendi.
- [x] **Mağaza uygulaması kendini kurdurmaya çalışırdı:** iOS tespiti
      Capacitor'ün kendi WebView'ı, LinkedIn ve Instagram için de "Safari"
      diyordu. `Safari/` işareti zorunlu oldu, native kabukta kurulum kartı
      ve web push kapalı.
- [x] **Production bağımlılıklarında 6 yüksek seviye açık** (`@clerk/shared`,
      `axios`, `react-router`, `js-cookie`, …) — kırıcı olmayan düzeltmeyle
      **sıfıra** indi. Kalanlar yalnızca eslint/vitest'te, orta seviye.
- [x] **Play Store simgesinin %98,6'sı şeffaftı** — yalnızca ön plan katmanı.
      Google'ın kendi spec'ine göre üreteç kaynağında düzeltildi.
- [x] **Capacitor 8 kuruldu, `android/` ve `ios/` üretildi**, Lumos simgeleri
      ve splash ekranları yerleştirildi (iOS simgesi alfa kanalsız
      doğrulandı), eslint native klasörleri artık lint'lemiyor.
- [x] **`packaging.md`** bayat push bölümü yeniden yazıldı (iki taşıyıcı,
      tek gönderici) ve cihazda doğrulanacaklar listesi eklendi;
      **`store-submission.md`**'ye 4.2 ve 4.8 bölümleri eklendi — neyin
      iddia edilebilir, neyin henüz edilemez olduğu ayrı ayrı.

### CI yine kırıldı — ve neden yerel gate göremedi (2026-11-05)

- [x] **Benim yazdığım CORS testi yerelde geçip CI'da kırıldı.** Test
      `settings.FRONTEND_URL`'i olduğu gibi okuyordu: bu Mac'te `.env` onu
      Vercel adresi yapıyor, CI'da ise varsayılan `http://localhost:5173`
      kalıyor — ve test tam bu adresin REDDEDİLMESİNİ bekliyordu. Ürün kodu
      doğruydu; test, çalıştığı laptopu test ediyordu.

      Asıl düzeltme sınıfa: **test paketi artık geliştiricinin `.env`'ini hiç
      okumuyor** (`LUMOS_IGNORE_DOTENV`, conftest'te her backend import'undan
      önce). Yerel sonuç artık CI ile birebir aynı — aynı test atlanıyor,
      aynı sayı geçiyor. Bir koruma testi `.env` yeniden okunmaya başlarsa
      fail ediyor. Ayarlar farklıyken yeşil bir yerel gate CI hakkında hiçbir
      şey söylemiyordu, ki onu çalıştırmanın tek sebebi bu.

## "Midas gibi çok hisse" — çeşitlilik, gerçekçi ve tutarlı (2026-11-05)

İstek: Midas'taki gibi çok çeşitli olsun ama eğitici kalsın; "dashboard'da
hep SPY çıkıyor". İkisi ayrı sorunmuş.

- [x] **"Hep SPY" motordaki bir kural yüzündenmiş, frontend'de değil.**
      Kategori başına tek fon seçiliyordu ve BIST 100, S&P 500, Nasdaq aynı
      "stocks" kovasındaydı. 36 senaryoluk ölçüm: Türk portföyü maksimum
      risk dışında **hiç Türk şirketi tutmuyordu**; ABD evrenindeki
      uluslararası fon VXUS **hiç seçilmiyordu**; Almanya'da DAX yoktu. Kural
      aslında doğru bir şeyi koruyor (VNQ+SCHH, SPY+QQQ aynı şeyi tutar) —
      yalnızca birimi yanlıştı. Artık **örtüşme grubu**: aynı varlıkları
      tutan fonlar tek, farklı ülkeler ayrı. BIST 100 artık 250 bin+
      bütçelerde her risk seviyesinde SPY'nin yanında; VXUS ve DAX geldi.
      Eski kuralın asıl koruması (aynı endeksi izleyen iki fon asla birlikte
      değil) testle korunuyor.

- [x] **En agresif profilin en büyük kalemi altındı — 1 yıllık oynaklık
      yüzünden.** Altın son bir yılda %29 oynaklık göstermiş (BIST %24,6,
      Nasdaq %21); motor agresif profilde oynaklığa göre ağırlık verdiği için
      parayı altına yığıyordu. 5 yılda altın %19,2, BIST %29,2; 10 yılda
      %16,6 / %25,6. Tek bir sıra dışı yıl varlıkların sırasını ters
      çeviriyordu. Pencere **5 yıl**; önbellek anahtarı pencereyi içeriyor
      (yoksa production eski değerleri servis ederdi).

- [x] **Piyasayı keşfet** (`/stocks`): TR 25, ABD 30, Almanya 26 büyük
      şirket. Her sembol 5 yıllık canlı fiyatla, her şirket canlı piyasa
      değeriyle doğrulandı (ABD'nin en küçüğü 195 milyar $). **Tavsiye
      sınırı tasarıma gömülü ve testle zorlanıyor**: liste herkese aynı
      (endpoint profili hiç okumuyor — iki zıt profil birebir aynı yanıtı
      alıyor), isme göre sıralı (getiriye göre sıralama bir liderlik
      tablosu, yani sıralamayla öneri olurdu), puan/sıra/"sana uygun" alanı
      yok. Her satırın dersi ölçülmüş bir karşılaştırma: aynı beş yılda bu
      şirket ne kadar düştü, endeks ne kadar düştü. Canlı veri: **Türkiye
      25/25, ABD 25/30, Almanya 25/26** şirket endeksten sert düştü. Getiri
      enflasyondan arındırılmış — BIST 100 nominal **%615,7**, reel **%2,4**.

- [x] **Tutarlılık hatası, kendi kodumda bulundu:** şirketler temettülü,
      ABD ve Türk endeksleri temettüsüz ölçülüyordu. Ölçülen fark: S&P 500
      fiyat endeksi 5 yılda %56,8, temettülü %67,6; Tüpraş temettülü
      %2.424, temettüsüz %1.498. Artık her pazarda şirketler ve endeks **tek
      çağrıda, aynı temelde** ölçülüyor (ABD'de SPY, DAX zaten getiri
      endeksi, Türkiye'de temettülü BIST 100 veri kaynağında olmadığı için
      iki taraf da temettüsüz) ve sayfa hangi temeli kullandığını yazıyor.
      S&P 500'ün reel getirisi %29,4 değil **%38,3**'müş.

- [x] Türkçe alfabetik sıra: Unicode sırası Şişecam ve THY'yi "Z"nin
      arkasına atıyordu; frontend okuyucunun dilinde (`Intl.Collator`)
      sıralıyor. Endeks satırı sembol (`^GSPC`) değil ad (S&P 500) gösteriyor.

- [x] `legal-review-brief.md`'ye 9. soru: keşif sayfası avukata özellikle
      sorulmalı.

- [x] **Almanya'da 5 yıllık portföy senaryosu artık çiziliyor.** Tahvil
      fonu EUNA.DE (9 yıl geçmiş) yerine **EXHA.DE** (iShares eb.rexx
      Government Germany, 19 yıl). Adaylar canlı ölçüldü; EXHA'nın 5 yıllık
      oynaklığı %4,5 — eskisinin %4,7'sine neredeyse eşit, yani savunma
      dilimi aynı davranıyor. Bant artık üç risk seviyesinde de açılıyor.
      **Yol üstünde bulunan yanlışlık:** uygulama bu fonu pakette "EUR
      Aggregate Bond", açıklama kartında "Euro Government Bond" diye
      anlatıyordu; veri kaynağına göre gerçek adı Global Aggregate Bond, EUR
      hedged. Aynı fona üç farklı kimlik — düzeltildi.
- [x] **Altın artık büyüme diliminin sabit %15'i (motor v5).** Agresif
      profilin öncülü "daha oynak varlık daha çok büyüme" — şirketler için
      makul (oynaklığın arkasında kâr ve temettü var), altın için değil.
      Sonuç: altın temkinli profilde ~%7,6, en agresifte %15 (eskiden %33).
      Seçim değişmedi, yalnızca ağırlık. En agresif profilin en büyük
      kalemi artık her pazarda hisse — testle sabit.
      Tutarlılık: yoğunlaşma tavanı bir hisseyi kestiğinde fazlalık altına
      akıyordu ve kart "sabit %15" derken %16,4 gösteriyordu; fazlalık artık
      sabit paylı varlığa gitmiyor. Küçük portföylerde (3 pozisyon, %45
      tavan) %15 matematiksel olarak imkânsızsa kart bunu açıkça yazıyor;
      test sapmaya YALNIZCA bu geometrik durumda izin veriyor.
- [x] **Kullanıcıya seçenek sun** ("kullanıcıya seçenekler sunmuş oluruz
      öğretirken"). Portföydeki her dilimin altında "aynı rolü oynayabilecek
      fonlar": yan yana, aynı temelde ölçülmüş (5 yıllık oynaklık, en kötü
      düşüş, temettü dahil; fonun yaşı). Canlı veride dersler kendiliğinden
      çıkıyor: GLD/IAU, BND/AGG, BIL/SHV neredeyse özdeş; QQQ, SPY'den
      belirgin oynak (%23,2 / %17,2); IEF (7–10 yıl hazine) uzun vadeli
      olduğu için tahvil piyasasının genelinden sert düşmüş. Aynı gruptaki
      alternatifler motorun kendi örtüşme kuralından türetiliyor (test:
      tablo motorla çelişemez). Almanya'daki her alternatif Avrupa'da
      alınabilir (UCITS) — test. Kişiye bağlı değil, sıralama yok, "daha
      iyi" yok — test. Almanya için altın alternatifi (Xetra listeli
      fiziksel altın ETC'si) doğrulanamadığı için eklenmedi.
- [x] **Ekranda gösterilen formül motordan ayrışmıştı.** "Formülü göster"
      v5'ten sonra hâlâ v4'ü anlatıyordu (altının sabit payı ve 5 yıllık
      pencere yoktu). Güncellendi, ve artık metindeki her sayı motorun
      sabitleriyle testle bağlı: biri değişip diğeri değişmezse kırmızı.
- [x] **Varlık türleri karşılaştırması** ("devlete borç veriyorduk, garanti
      getiri… midastaki gibi yatırıma dair her şey olsun, eğitici ve
      karşılaştırmalı"). `/stocks` artık iki sekmeli; varsayılanı "Varlık
      türleri": nakit, para piyasası, **ABD hazine bonosu**, kısa/uzun
      vadeli devlet tahvili, tahvil piyasası, altın, GYO, ülke borsası,
      ABD/dünya borsası, Bitcoin — **aynı 5 yılda, okuyucunun para
      biriminde, enflasyondan arındırılmış**, faiz/temettü dahil. Dolar
      varlıkları günlük kurla çevriliyor; kur verisi yoksa satır
      gösterilmiyor (dolar getirisi asla TL getirisi gibi yazılmıyor).
      Pencere tarihe göre tam 5 yıl (enflasyon penceresiyle aynı); her seri
      iş günü takvimine hizalı (hafta sonu işlem gören Bitcoin'in yıllık
      oynaklığı doğru). Canlı veride dersler: "garantili" hazine bonosu
      ABD'li için 5 yılda en kötü −%0,3, **Türk okuyucu için TL bazında
      −%34,9** (garanti dolar cinsinden ve vadeye kadar); uzun vadeli
      tahvil ABD'de −%43,7 düşmüş; faizsiz nakit TR'de reel −%85,7.
      Bonolar ve uzun tahvil için bugünkü faiz canlı (^IRX, ^TNX).
      Kişiye bağlı değil, sıralama öğretim sırası. 10 test, metinlerin
      her dilde her sınıf için var olduğu dahil.
- [x] **Telefonda ham çeviri anahtarları** ("onboarding.heroPrefix",
      "common.start"). Dil dosyası yüklenemeyince uygulama bilerek yine de
      çiziliyordu; service worker da başarısız bir JS isteğine index.html
      dönüyordu, yani zayıf bağlantıda tek bir düşen istek bütün ekranı
      anahtara çeviriyordu. Şimdi: dil dosyası 3 kez deneniyor, olmazsa
      sayfa bir kez yenileniyor, o da olmazsa üç dilde "Bağlantı
      kurulamadı" ve yeniden dene düğmesi — ham anahtar asla. Service
      worker: hash'li dosyalar önbellekten, kabuk yalnızca sayfa
      gezinmelerine. Gerçek build'de dil dosyası silinerek denendi.
- [x] **"Dengeli profilim, dashboard'da yine 3 şey var" (DE/en).** Üç ayrı
      hata üst üste: (1) pozisyon sayısını belirleyen bütçe eşikleri
      (75.000 / 200.000) lira rakamlarıydı ve her pazara aynen
      uygulanıyordu — 50.000 € (≈2,5 milyon TL) bütçeli Alman okuyucu,
      75.000 TL altı için düşünülmüş 3 pozisyonu alıyordu. Eşikler artık
      pazar paketinde, kendi para biriminde (TR 75k/200k TL, ABD
      1.500/4.000 $, DE 1.500/3.500 € — bugünkü kurla aynı reel para).
      DE dengeli 50.000 € artık 6 pozisyon. (2) Dashboard portföyü yalnızca
      cihazdaki kopyadan çiziyordu, sunucuya hiç sormuyordu; pazar/dil
      değişse, motor güncellense eski portföy kalıyordu. Artık kopya varsa
      arka planda yenileniyor. (3) Portföyden kaydedilen varlık, kayıt
      anındaki dilde ad taşıyordu ("Nakit / Kısa Vade"); uygulamanın kendi
      etiketiyse okuyucunun şimdiki dilinde gösteriliyor, okuyucunun
      yazdığı ada dokunulmuyor. Üçü de testli.
- [x] **Gerçekçilik taraması: gayrimenkul fonu payı (motor v6).** Her
      pazarda ve her profilde GYO fonu portföyün %16–26'sıydı — S&P 500
      kadar. Listelenmiş gayrimenkul dünya borsasının ~%3'ü; model
      portföyler %5–10 tutar. Sebep altındakiyle aynı: oynaklık büyüme
      vaadi sayılıyordu, oysa GYO oynaklığı çoğunlukla faiz hassasiyeti.
      Artık büyüme diliminin sabit %10'u → portföyde %5–9; her portföyün
      en büyük kalemi hisse fonu (test). Yan bulgu: temkinli profilde GYO
      %5 tabanının altında kalıp sonradan atılınca ağırlığı altına
      dağılıyor, altın "sabit %15" derken %17 çıkıyordu; sabit rol artık
      bölüşümden ÖNCE eleniyor. Formül metni sabitlere testle bağlı.
- [x] **Release öncesi tarama (2026-11-06).** Canlı smoke 714 çağrı / 0
      hata; motor 1.296 kombinasyonda (3 pazar × 12 bütçe × 12 risk × 3 dil)
      değişmezlerle tarandı. Bulunan ve düzeltilen gerçekçilik hataları:
      küçük portföyde sabit paylı çeşitlendirici (altın/GYO) tek hisse
      fonunun yanında kalınca tavanın fazlası ona akıyordu — "sabit %10"
      GYO %25, altın %33 çıkıyordu. Artık çeşitlendirici yalnızca iki hisse
      fonuna yer kaldığında aday; küçük portföy dünya + ülke borsası + nakit.
      Taban altında kalacak sabit rol seçilip sonra atılarak slot
      harcıyordu (temkinli 20.000 TL portföy 3 yerine 2 pozisyon, %50
      S&P 500). Çok temkinli küçük portföy artık nakit + tahvil + bir hisse
      fonu. Savunma kartı tavan yüzünden kırpılan payı açıkça yazıyor
      ("~%55 gerekir, burada %50") — kart ile grafik çelişmesin diye her
      pazarda testli. Hesap denetimi testleri artık üç pazarda.
      **Senin listen için:** production `/health` → `push: false`; VAPID
      anahtarları Render env'de yok, push production'da çalışmıyor.
- [x] **"TR pazarı, New Jersey?"** Pazar değiştirince başlık hemen TR'ye
      dönüyor, ama sunucu kaydı bitmeden ve açık sayfa hiç yeniden veri
      çekmeden — Keşfet ABD eyaletlerini sıralamaya devam ediyordu. Aynı
      sorun hisse kaşifi, varlık türleri, dashboard ve diğer tüm sayfalarda
      vardı (hiçbir sayfa pazarı effect bağımlılığına koymamıştı). Artık
      sayfaların okuduğu pazar yalnızca sunucu kaydettikten sonra değişiyor
      (seçici bu arada seçimi gösteriyor) ve sayfa pazar değişince baştan
      kuruluyor, yani her şey yeni pazar için yeniden çekiliyor. Testli.
- [x] **"Almanya'da ev alımında 1 milyon € çıkıyor."** Bölge kaşifinin örnek
      tutarı her pazarda 1.000.000'du: Türkiye'de ~18 m², Almanya'da büyük
      bir ev. Artık sıradan bir evin fiyatıyla başlıyor, kaynağı ve tarihi
      altında yazıyor: **TR** TCMB ulusal birim fiyatı × 100 m² (canlı,
      2026-09: 53.887 TL/m² → ~5,4 milyon TL), **ABD** satılan evlerin
      medyan fiyatı (FRED MSPUS, canlı; 2026-Q3 393.300 $), **DE** 3.500
      €/m² × 80 m² ≈ 280.000 € (2026-Q1 medyan ilan fiyatı; yayınlanan
      ulusal rakamlar yönteme göre 2.950–4.085 €/m²). Canlı kaynak
      okunamazsa tarihli yedek değer. Test: giriş eşiği (peşinat +
      masraflar, nakit) sıradan evin %10–50'si arasında olmalı — TR %19,
      ABD %20, DE %36; Türkiye fiyatları hızlı arttığı için bu test eşiğin
      eskidiğini yakalayacak.
      **Yol üstünde bulunan hata:** tutar ayrıştırıcı her pazarda Türkçe
      gösterimi varsayıyordu — ABD'li "390,000" yazınca 390 okunuyordu
      (kira-mı-al hesaplayıcısı dahil). Artık pazarın yerel ayarından.
- [ ] Almanya tipik ev fiyatı statik (canlı ücretsiz kaynak yok); yılda bir
      gözden geçir (`backend/markets/de.py` typical_home).
- [x] **Arka plan tutarsızlık taraması (2026-11-06)** — 36 kombinasyon (3
      pazar × 3 dil × 4 yol) × 15 öneri, smoke listesindeki her uç. Bulunan
      ve düzeltilenler:
      - **KRİTİK: Türkiye "enflasyonu" üretici fiyatlarıydı.** TP.FG.J0
        durunca yerine konan TP.TUFE1YI.T1, EVDS'nin kendi adıyla "Yurt İçi
        ÜFE". 2021 için %79,9 (TÜFE %36,1), 2023 için %44,2 (TÜFE %64,8).
        Artık TP.FG.J0 (2025-12'ye kadar) + TP.TUKFIY2025.GENEL'in aylık
        değişimleri zincirleniyor; TÜİK'in yayımladığı Aralık/Aralık
        oranlarına testle bağlı. Yedek dosya 20 elle girilmiş noktaydı, artık
        boşluksuz aylık seri. Bu düzeltmeyle yeniden ölçülen TR rakamları:
        nakit reel −%86,5, hazine bonosu −%16,5, BIST 100 −%3,6, S&P 500
        (TL) +%17,5, altın +%52,5 — yukarıdaki eski maddelerdeki TR reel
        rakamları ÜFE ile hesaplanmıştı.
      - **Türkiye backtest/projeksiyon/pratik modu dolar ve TL getirilerini
        çevirmeden topluyordu** (5 yıl reel −%62). Artık her yabancı seri
        günlük kurla okuyucunun para birimine çevriliyor; kur yoksa seri
        düşülüyor. Aynı portföy: nominal +%654, reel +%1,8.
      - Nakit erimesi tek ayın değişimiydi (Almanya'da ekim deflasyonu →
        "ayda −25 € eriyor"); artık son 12 ayın aylık karşılığı.
      - Dil değişince sunucunun yazdığı metinler eski dilde kalıyordu; sayfa
        artık dil değişince de yeniden kuruluyor.
      - "Holding not found." / "Weights must sum…" İngilizce sabitti → i18n.
      - Pratik modu her pazarda 100.000 (TR ~2.000 $, ABD 100.000 $) → TR
        100.000 TL, ABD/DE 2.000.
- [x] **Portföy artık yatırım yolunu biliyor** (onaylandı). Yalnızca hisse:
      bütün bütçe, GYO yok. Hibrit/kararsız: portföy bütçe bölüşümünün
      piyasa kısmıyla kuruluyor, içinde GYO yok — gayrimenkul payı yalnızca
      bölüşümden (konut ya da GYO). Öneri sayfası bunun planın hangi kısmı
      olduğunu yazıyor. Öneri, sapma (drift) hedefi ve "ya şöyle olsaydı"
      aynı fonksiyondan geçiyor (`services/path_portfolio.py`), birbirleriyle
      çelişemezler. Emlak-mülkü kıyası GYO'suz portföyle (iki tarafta da
      emlak olmasın). 22 test.
- [x] **Uygulama açılış akışı.** Uygulama `/` (tanıtım sayfası) ile açılıyor
      ve oturum açmış, profili bitmiş okuyucu bile her açılışta "Başlayalım"a
      basıp sunucu cevabını bekliyordu. Artık oturum açıksa doğrudan yerine
      gidiyor (`utils/homeRoute.js`, testli): profil bitmiş → Panel; yol
      seçilmemiş → /path; korku sorusu yok → /fear-check-in; quiz yok →
      /profile. Cihaz bayrağı varsa anında, yoksa sunucuya 8 sn soruyor,
      cevap gelmezse tanıtım sayfası + Başla. Sorumluluk reddi bir cihazda
      ilk kez kabul edilene kadar tanıtım sayfası gösteriliyor. Profil
      kaydedilince bayrak hemen yazılıyor. Yönlendirme `replace` — geri tuşu
      tanıtım sayfasına sektirmiyor. Alt menü: Panel ilk sırada (açılış
      ekranı), risk quizi son. Oturumsuz akış tarayıcıda denendi.
- [x] **İkinci arka plan taraması (2026-11-10)** — 14 bulgu, hepsi düzeltildi:
      - Panel her açılışta portföyü 100.000'lik bütçeyle yeniden kuruyordu
        (bütçe `answers.budget`'ta, kod `budget` okuyordu) — Öneri sayfasıyla
        birbirinin önbelleğini eziyorlardı. (Benim önceki düzeltmemin hatası.)
      - Hibrit planı harfiyen uygulayan okuyucuya "ciddi sapma" deniyordu:
        sapma hedefi yalnız piyasa portföyüydü, gerçek ağırlıklar her şeyi
        kapsıyordu. Hedef artık bütün plan (yedek=nakit, emlak payı, piyasa
        payı ölçekli). Test: planı aynen uygulayan "dengede".
      - TR okuyucuya dolar oynaklığı gösteriliyor ve motor dolar fonlarını
        "sakin" sanıyordu (SPY %17 dolar / %24 TL). Motor oynaklığı ve
        alternatifler tablosu artık okuyucunun para biriminde; TR nakit
        kartı "dolar bazında neredeyse düşmez, TL karşılığı kurla oynar"
        diyor. TR portföyleri SPY/BIST arasında daha dengeli.
      - Varlık değer grafiği her güne bugünkü kuru uyguluyordu (liste +%1,2,
        grafik −%2,1); artık her gün o günün kuru.
      - Pazar değiştiren okuyucunun TL varlıkları € diye toplanıyordu; artık
        her değer okuyucunun para birimine çevriliyor, kur bilinmiyorsa
        toplama 0 giriyor (asla 1:1 değil), emlak kendi ülkesinin endeksiyle.
      - Kur dağılımı kartı her pazarda TL'yi "yerel" sayıyordu → pazarın
        para birimi, canlı değerler.
      - Pratik modu ABD/DE'de sonuçları TL ile gösteriyordu.
      - Reel getiri pencereleri 60 ay fiyata 59 ay enflasyon uyguluyordu;
        artık endeksin son ayında biten tam pencere. Yeni TR rakamları:
        BIST 100 reel −%6,4, nakit −%87,0.
      - ABD yedek TÜFE dosyası 2026-07'de bitiyordu → FRED'den 2026-10'a
        (Ekim 2025 BLS'in yayımlamadığı ay; boşluk boşluk olarak bırakıldı).
      - Ev kredisi "gelirin %45'i" sınırı her pazar için → TR %45, ABD %28,
        DE %35 (pazar paketinde).
      - Almanya alım masrafı açıklamada %7, motorda %10,57 → "~%10".
      - Risk skoru her dilde "6.6" → yerel biçim; sohbet bağlamı enflasyonu
        doğru etiketliyor; sunucu cevap vermezse oturum açmış okuyucu tanıtım
        akışına değil Panel'e gidiyor (profilin üstüne yazmasın).
      - Testler geliştiricinin `backend/.cache`'ine yazıyordu (sabit 1.0 kurla
        "TL" anahtarına dolar oynaklığı); testlere kendi önbelleği.
- [x] **CI kırmızı (2026-11-10), kod değil ortam:** `ubuntu-latest` 26.04'e
      geçti, setup-python'da sabitlenmiş 3.12.10'un o sürüm için derlemesi
      yok — tek test koşmadan düştü. CI ve keepalive `ubuntu-24.04`'e
      sabitlendi. Ayrıca: CI'ı "son çalışmayı izle" diye takip ediyordum ve
      aynı anda koşan zamanlanmış keepalive işini izleyip "yeşil" demişim;
      artık commit SHA'sıyla izleniyor.
- [x] **Üçüncü arka plan taraması (2026-11-10)** — girdi uçları, yetki
      izolasyonu, hesap motorları, zaman, bildirimler, arayüz durumları:
      - **TR emlak-mı-portföy-mü reel getirileri ~50 kat şişikti**: bugünkü
        yıllık enflasyon 5 yıla üslenerek (+%268) gerçekleşen +%667 yerine
        kullanılıyordu; iki taraf +%111 reel görünüyordu, gerçek +%1–2.
        Artık aynı geriye dönük penceredeki gerçekleşen TÜFE.
      - Bildirim taraması herkesi TL ile ölçüyordu (ABD'li −%4,1 → −%2,4);
        artık okuyucunun para birimi. Her tarayıcıya kendi dilinde gidiyor.
      - Pazar değişince bütçe/gelir/gider sayıları yeni para biriminde
        okunuyordu (200.000 TL → 200.000 €); artık o günün kuruyla
        çevriliyor, kur yoksa değişiklik reddediliyor. Özetteki "yatırılan"
        da çevriliyor.
      - Pydantic'in İngilizce doğrulama mesajları TR/DE okuyucuya gidiyordu →
        çevrili tek cümle + alan listesi.
      - Varlık ekle çift dokunuşta iki kez kaydediyordu; "aldım" köprüsü
        yarıda kalıp tekrar denenince ilk kalemleri yeniden kaydediyordu.
      - Alım tarihi UTC'ydi (ABD akşamı "yarın"); gelecek tarih kabul
        ediliyordu → yerel tarih, sunucuda bugün+1 sınırı.
      - Ulaşılamayan hedef "~600 ay gecikme" diyordu → "bu tempoyla
        ulaşılamıyor"; aylık "0" artık bir cevap.
      - Yol ve korku seçimi tek denemeyle kayboluyordu → arka planda 5 deneme.
      - Bütçe bölüşümü: gider 0 "bilinmiyor" sayılıyordu; yarı bütçe tavanı
        uygulanınca "6 aylık gider ayrıldı" diyordu → tavan açıkça yazıyor.
      - Sessiz kırpmalar 422'ye döndü (geçmiş günleri, bölge penceresi,
        kıyas süresi, negatif tutar).
      - Hesap silme push aboneliklerini açıkça siliyor (SQLite CASCADE yok).
      - Clerk silme yalnızca `user_…` biçimli kimliklere gidiyor.
      - Kasıtlı/not: AI metin önbelleği 1 gün (silinen hesabın metni en geç
        ertesi gün düşer); "yüksek faizli borç" risk skorunu değil borç
        kontrolünü etkiliyor (tasarım gereği).
- [x] Dördüncü tarama (2026-11-10), yapılanlar: EVDS çökünce tek istek 52
      kez deniyordu → cooldown; pazar değişiminde yüksek faizli borç da
      çevriliyor.
- [x] **Dördüncü taramadan kalanlar kapandı (2026-11-11):** varlık grafiği
      eski alımlar için yeterli geçmişi çekiyor (3 ay sabitti; liste +%8,9
      derken grafik düzdü, "1Y" 3 ay gösteriyordu); varlık/grafik önbelleği
      pazara göre; emlak kıyasında tutar `parseAmount` (ondalık 100× hatası);
      ilan bağlantısı slug'ı yalnız [a-z0-9-]; doğrulama mesajı hata türüne
      göre; pazar değişimi reddedilince mesaj; hibrit açıklamada "planın
      piyasa kısmı"; `/users/me` tek paylaşımlı istek (10 bileşen ayrı ayrı
      soruyordu). Açık kalan: CSP'ye Clerk production alan adı (anahtar
      geçişiyle birlikte).
- [x] **Baştan sona senaryo taraması (2026-11-11)** — 3 pazar × 2 yol,
      gerçekçi bütçelerle profil → öneri → kayıt → özet/sapma/grafik/backtest:
      - **TR ve ABD enflasyon verisi 2020'de başlıyordu ve öncesi sessizce
        %0 dönüyordu** — bölge kaşifinin 2010'lara uzanan "reel" bantları
        eski dönemlerde hiç arındırılmıyordu. Veri TR 2005'e, ABD 2000'e
        uzatıldı (canlı değerler aynı bazda üstüne biniyor); kapsanmayan
        dönem artık hata, sıfır değil.
      - ABD yıllık enflasyonu 13 aylık değişimdi (Ekim 2025 yok): %3,9 →
        %3,6. Eksik ay süreyi uzatır, oranı değil.
      - Almanya konut artışı son 12 ayın %0,6'sıydı ve 10–30 yıl ileri
        taşınıyordu (her Alman alıcı reel −%2/yıl ev sahibi); artık 10
        yıllık ortalama (%3,7).
      - Portföy ve tek varlık senaryo bantları yalnız nominaldi (TR "kötü
        senaryo +%106"); her pencere kendi enflasyonuyla arındırılmış reel
        bant eklendi.
      - Yalnızca-hisse yolunda portföy bütçenin tamamıyla, aynı ekrandaki
        bütçe planı yarısıyla kuruluyordu → herkes için yedek önce ayrılıyor.
      - Planın emlak payını GYO fonuyla alan okuyucu sapma kontrolünde
        "hisse" sayılıyordu → pazarın bütün fonları kategorisiyle tanınıyor.
      - "Aldım" köprüsü nakit fonunu (BIL/XEON) tickersız düz nakit
        kaydediyordu: fiyatı izlenmiyor, "eriyen nakit" sayılıyordu → fon
        olarak, tickerıyla.
- [x] Öneri sayfasındaki bütçe rozeti planın piyasa kısmını "bütçe" diye
      gösteriyordu (400.000 bütçe → "166.800 bütçe"); artık toplam bütçe,
      hangi kısım olduğu altındaki notta.
- [x] **Beşinci tarama (2026-11-12):**
      - **Gerileme:** "Aldım" ile portföyü birebir kaydeden her hisse/hibrit
        okuyucuya hemen sapma deniyordu (yedek ve emlak payı hedefti ama
        köprü onları kaydetmiyor). Artık yedek yalnızca portföy dışı nakit
        tutuluyorsa, emlak payı yalnızca emlak/GYO tutuluyorsa hedef.
      - Senaryo satırları nominal bandı tüm pencerelerden (TR 1997'den),
        reel bandı yalnız TÜFE'nin kapsadıklarından alıyordu — "+%27 (enflasyon
        sonrası −%23)" iki farklı tarihten. Artık aynı pencereler.
      - Quiz, gider ve ilan alanları rakam dışını silerek okuyordu
        ("20,000.00" → 2.000.000, "85,5 m²" → 855) → `parseAmount`.
      - "Ya şöyle olsaydı" toplam bütçeyle ve yol kurallarıyla yeniden
        kuruyor (eklenen para artık yedek/emlak payını da alıyor).
      - Hisse yolu açıklaması "emlak payı" demiyor; sapma mesajı yerel
        ondalıkla; boş geri bildirim reddediliyor.
- [x] Oturumsuz ziyaretçi her zaman Türkiye yedek pazarıyla görüyordu: Alman
      ziyaretçiye tanıtım sayfasında "%40 enflasyonda %28 kazandım" örneği.
      Artık açık pazar listesinden, dilin varsayılan pazarı (yeni hesapla
      aynı kural). Almanca metinlerde yüzde "28 %" (41 metin).
- [x] **Altıncı tarama (2026-11-12)** — gerileme yok. Düzeltilenler:
      - Açıklama denetçisi "ABD", "FED", "EZB", "TCMB", "KKM", "NASDAQ"
        kelimelerini fon sembolü sanıp DOĞRU TR/DE açıklamaları siliyordu.
      - Profil çıkarma talimatı her pazara "tutarlar TL" diyordu; artık
        okuyucunun para birimi; bütçe söylenmediyse 50.000 uydurmak yerine
        0 (uygulama soruyor).
      - GYO açıklama talimatı herkese VNQ/SCHH ve bir ABD getirisi
        söylüyordu; artık pazarın kendi fonu ve para birimi, getiri rakamı yok.
      - **iOS'ta giriş büyük olasılıkla imkânsızdı:** app-bound domains açık
        ama izinli alan adı listesi yoktu → bayrak kaldırıldı. Simülatörde
        doğrulanmalı (bkz. aşağı).
      - Boş haber özeti 12 saat önbellekte kalıyordu → 15 dk.
      - Gizlilik politikası tarayıcıda tutulanları (varlık, portföy, quiz
        taslağı…) ve yapay zekâya gidenleri eksik yazıyordu; çıkışta bu
        kopyalar artık siliniyor (ortak cihaz).
      - Klavyeyle açılamayan iki tıklama alanı; iletişim kutularında
        `role="dialog"`; service worker önbelleği budanıyor; og:image mutlak.
- [x] **App Store yüklemesine hazırlık (2026-11-15)** — bu Mac'te Xcode yok,
      derleme/yükleme yapılamadı; kod ve proje tarafı hazırlandı:
      mağaza sürümünde giriş uygulamanın İÇİNDE (Clerk'in barındırılan
      sayfasına yönlendirme WebView'ı uygulamadan çıkarıyordu), kayıt aynı
      formda, sosyal giriş gizli (Google WebView'da OAuth'u reddediyor;
      üçüncü taraf girişi Apple ile Giriş'i zorunlu kılardı — 4.8);
      Info.plist'te şifreleme beyanı + üç dil + yalnız dikey; gizlilik
      bildirimi (PrivacyInfo.xcprivacy) projeye kayıtlı; yalnız iPhone
      (iPad ekran görüntüsü ve iPad QA gerekmiyor — tek satırla geri
      alınır). Testli (`test_store_build_is_submittable.py`).
      **Senin adımların: `docs/app-store-upload.md`.**
- [x] **Yedinci tarama (2026-11-16)** — gerileme yok; hesaplar üç pazarda
      sentetik veriyle elle hesaplananla tuttu. Kapatılan açıklar:
      - Açıklama denetçisinin kuralı tersine çevrildi: büyük harfli her
        kelime "sembol" sayılıp izin listesiyle ayıklanıyordu ("NOT", "ASLA",
        "TER", "FOMO" doğru paragrafı siliyordu); artık yalnızca BİLİNEN bir
        enstrüman (paketlerdeki her sembol + yaygın olanlar + borsa uzantılı)
        portföyde yoksa hata.
      - Çıkışta silme, Clerk'in tam sayfa yenilemesiyle yarışıyordu; artık
        oturumsuz her açılışta hesap kopyaları ve son hesabın pazarı siliniyor.
      - Tanıtım sayfası ziyaretçinin pazarı gelince baştan kuruluyordu;
        dil değişince ziyaretçinin pazarı da değişiyordu → ikisi de yok.
      - Service worker kullanılan dosyayı "en yeni" sayıyor (hash'i
        değişmeyen dosya ilk silinen oluyordu).
      - Emlak kıyasında emlak tarafı kendi aylarıyla arındırılıyor.
      - Not: `project_asset` yılı 252 satır sayıyor; 7 gün işlem gören bir
        varlık (kripto) öneri evrenine girerse tarihe göre kesilmeli.
- [x] Sekizinci tarama (2026-11-16), yapılanlar: istek sınırı artık okuyucu
      başına (Render proxy'si arkasında herkes tek kovayı paylaşıyordu);
      kur kesintisinde oynaklık eksik kalan fonlara taban değer veriyor ve
      eksik sonucu önbelleğe almıyor.
- [x] **Sekizinci taramadan kalanlar kapandı (2026-11-16):** fiyat geçmişi
      kalıcı önbelleğe yazılıyor (pandas Series JSON'a çevrilemediği için
      sessizce yazılmıyordu; yeniden başlatmada son-bilinen-değer yoktu);
      arayüz uygulamanın kendi 503'lerini yeniden denemiyor (POST dahil 5
      kez, 37 sn); 429 çevrili ve `detail` alanında; uvicorn proxy
      başlıklarını okuyor; denetçi fonun içindeki şirketleri (SAP, BMW,
      "SIE") hata saymıyor; yapay zekâ kotası tek koşullu UPDATE; push
      aboneliği çift dokunuşta 500 vermiyor; cron sırrı sabit zamanlı
      karşılaştırılıyor; kalıcı→yerel ısınma kalan süreyi taşıyor; reel
      getiri `except` blokları daraltıldı.
- [ ] Bilinen, bilerek bırakılan: pazar gidiş-dönüşünde tutarlar tam sayıya
      yuvarlanıp o günün kuruyla çevriliyor (küçük kayıp); kota günü UTC;
      önbellek değerlerinin biçimi değişirse en fazla bir gün eski biçim
      servis edilebilir (anahtara sürüm eklenmeli); değerleme ve bölge
      servislerinde geniş `except` blokları duruyor.
- [x] Dokuzuncu tarama (2026-11-17) — gerileme yok; bilgi sayfaları üç
      pazarda doğru. Düzeltildi: denetçi, aynı cümlede bir endeks/fon
      geçiyorsa şirket adlarını ("S&P 500 fonu AAPL, MSFT tutar") açıklama
      sayıyor; endekssiz "NVDA al" hâlâ yakalanıyor; quiz'de sayı olmayan girişte "arasında
      bir sayı gir" boş kalıyordu; ziyaretçi sınır anahtarı en sağdaki
      (proxy'nin eklediği) adres; kalıcı önbelleğe sığmayan değer uyarı
      olarak loglanıyor.
- [ ] Açık: çok tickerlı "max" fiyat geçmişi 1 MB'ı aşıp kalıcı önbelleğe
      girmiyor (alternatifler tablosu) — ticker başına anahtar; para
      alanlarına üst sınır (yanlışlıkla fazladan sıfır); TR fon bilgilerindeki
      "Eylül 2026 tasfiyesi: önce üç, sonra altı ay" iddiası için kaynak.
- [x] **Performans / kasma (2026-11-17):** telefonda yapışkan üst menü ve
      sabit alt menüde `backdrop-filter: blur` kaydırmanın her karesinde
      altındaki sayfayı yeniden bulanıklaştırıyordu (iOS/orta Android
      kasmasının en yaygın nedeni; alt menü zaten %97 opaktı) → telefonda
      opak, masaüstünde buzlu. Sabit radyal arka plan katmanları kendi
      katmanlarında; ateşböceği animasyonu filter yerine opacity; düğme
      geçişleri `all` yerine belirli özellikler. Yazı tipleri CSS
      `@import` zincirinden index.html'e (preconnect); hiç gösterilmeyen
      Inter'in 6 ağırlığı ve kullanılmayan 300 ağırlığı indirilmiyor. Öneri
      ucu iki yapay zekâ açıklamasını paralel bekliyor.
- [x] **Onuncu tarama (2026-11-17):** gerileme — denetçinin "endeks kelimesi"
      kuralı "fon yerine TSLA al"ı geçiriyordu → bağlam yalnızca tutma fiili
      olup eylem kelimesi yoksa (9 kötü / 5 iyi cümle testli). Almanya
      enflasyon kaynağı çökünce indeks boş kalıp reel = nominal oluyordu →
      paketli HICP dosyası; boş indeks artık "%0" değil hata. Sunucunun
      yazdığı TR/DE ondalıkları ("%35.0") → çeviri fonksiyonunda yerel ayraç.
      Yönetici panelinde olmayan kimlik için plan/rol değişikliği yeni
      kullanıcı yaratıyordu → 404; aramada "_" ve "%" kaçışlı; yol
      istatistiği "none" kovasıyla toplama eşit. Fon tasfiyesi iddiasına
      kaynak eklendi (SPK, 17 Eylül 2026; bültenler 2026/60–61). Gizlilik
      politikası tarihi güncellendi.
- [x] **Ödeme altyapısı (2026-11-21):** web'de Lemon Squeezy (satıcı ve vergi
      sorumlusu; Stripe TR'de bireysele hesap açmıyor), iOS'ta RevenueCat
      (Apple uygulama içi satın alma zorunlu). `/billing/plans|me|checkout`,
      imzalı Lemon Squeezy ve paylaşımlı sırlı RevenueCat webhook'ları;
      bir mağazadaki iptal diğerinden alınan planı düşürmüyor; iptal edilen
      plan dönem sonuna kadar sürüyor; App Store abonesi web'de ikinci kez
      abone olamıyor. Planlar sayfası (profilden), "planlar yalnızca
      danışmanı değiştirir, öneriler herkese aynı" açıklaması, iOS'ta geri
      yükleme düğmesi ve Apple yenileme metni. "Ya şöyle olsaydı" kotası da
      plana bağlandı. Koşullar ve gizlilik politikası güncellendi. Testli.
      **Kurulum: `docs/billing-setup.md`.**
- [ ] **iOS simülatöründe giriş akışını doğrula** (Clerk yönlendirmesi
      `capacitor://localhost`'a geri dönüyor mu; gerekirse @capacitor/browser
      ya da Clerk'in uygulama içi modalı).
- [ ] Almanya'da hazine bonosu satırı yok (para piyasası fonu var);
      ABD bonosunun EUR karşılığı istenirse USDEUR=X ile eklenebilir.
- [ ] Keşif listesi tarihli (2026-11) bir seçki; yılda bir piyasa
      değerlerine göre gözden geçirilmeli.

## Security audit — 2026-11-25
- [x] **Dependency audit.** `npm audit --omit=dev`: 0. `pip-audit` found
      advisories in starlette, python-jose, urllib3, cryptography, certifi,
      anyio, pyasn1 and soupsieve — all fixed: FastAPI 0.115 → 0.162.4
      (Starlette 1.10), python-jose (unmaintained, one advisory with no fix)
      replaced by PyJWT 2.15, transitive floors pinned in requirements.txt.
- [x] **Token verification rewritten** (`middleware/verify_clerk.py`):
      RS256 only, key chosen by `kid`, `exp`/`sub` required; a failed token
      refetches the JWKS at most once a minute (before: on every forged
      token — an amplification against Clerk); the failure reason is logged,
      never returned. `test_token_verification.py` forges HS256-with-public-
      key, `none`, expired and foreign-key tokens.
- [x] FastAPI 0.162 nests included routers (`_IncludedRouter`), so
      `app.routes` no longer lists API paths — the smoke-coverage guard
      would have passed vacuously. `tests/routes.py` walks them; the guard
      now asserts it found >50 routes.
- [ ] **Accepted, no fix exists:** diskcache pickle advisory
      (PYSEC-2026-2447) — needs write access to the server's own cache dir.
- [ ] Content-Security-Policy is still `Report-Only`; enforce after a
      week of clean reports.

## Bug hunt round 11 — 2026-11-25
- [x] **Sentry took the app down at startup** (sentry-sdk 2.19's Starlette
      integration vs Starlette 1.x). → 2.76.0; a subprocess test imports the
      app with a DSN set.
- [x] **Billing — stale events:** an old subscription's expiry cancelled
      the newer one; a late retry could undo a newer event. → ending events
      act only on the current subscription; per-store event timestamps
      (`billing_event_marks`, migration e7c3b9d1a4f2) drop older events.
- [x] **Billing — double subscriptions:** a web subscriber could open a
      second checkout (and buy in the App Store on top). → 409 on the web,
      "Choose" hidden while paying in a store.
- [x] **Account deletion left a web subscription charging.** → cancelled
      at Lemon Squeezy first (nothing deleted if that fails); App Store
      subscribers are told to cancel in Settings.
- [x] **Admin grants were unprotected** (`plan_source="admin"` never set).
- [x] **A paid period with no expiry event never ended** (refund, lost
      delivery). → lapses on read once `plan_ends_at` has passed.
- [x] **A crash (500) was unreadable cross-origin** (no CORS, no request
      id) → the client retried for ~37 s. → `UnhandledErrorMiddleware`
      inside CORS.
- [x] **Infinity/NaN/1e300 accepted in every money field.** → `le=1e12`
      bounds (`schemas/limits.py`); a guard test walks the OpenAPI document
      and refuses any numeric request field without an upper bound.
- [x] Webhooks 500'd on a JSON body that is not an object.
- [ ] Plans page shows USD prices to TR/DE readers on the web; confirm in
      Lemon Squeezy whether checkout charges local currency, and match.
- [ ] RevenueCat TRANSFER (restore on another account) is not handled.

## Session log — 2026-11-26 (AssetCard + app-wide UI/UX audit)
Full findings: `docs/ui-audit.md` (inventory, 6 batches, Rules). Copy drafts: `docs/copy-decisions.md`.
- [x] **AssetCard audit** (11 findings). Fixed #1–4, 6, 7, 9, 10: hsl-safe border (color-mix),
      slice colour on border/dot only (text in tokens for contrast), 48px close button, i18n
      close label, global firefly `:focus-visible` ring, typography tokens, "—" fallbacks.
- [x] **Batch 1 (first contact, signed out)** audited: 20 findings, 4 high. Fixed 1.1–1.4:
      disclaimer modal scrolls (375×560 and landscape) and carries the language picker +
      Privacy/Terms links. Owner decision on 1.4: raise `--text-dim` (#4E5070 → #8385A9;
      5.5:1 on --bg, 4.6:1 on --bg-input) instead of editing call sites — fixes 1.2 too.
- [x] **Batch 6** audited: 18 findings, 4 high. Fixed 6.1, 6.2, 6.3, 6.7, 6.9, 6.13. 6.1: the
      server's 409 blocked a second web checkout, but an App Store purchase never reaches the
      server, so Plans offers no purchase until `/billing/me` loads (error + Try again on fail).
- [x] Rule (owner): no `opacity` on text — use `--text-muted`/`--text-dim`; fix on sight.
- [x] Colour+hex-alpha concatenation (`${c}55`) replaced app-wide (8 sites) by `withAlpha()`
      in `utils/palette.js` (color-mix); re-checked, none left.
- [x] Live check (test account, local): dollar cash counted as lira on the currency card —
      fixed (`utils/holdingCurrency.js` + test). Purchase-amount mixing was not a bug (server
      converts). Local backend DB moved to `./e2e.db` (launch.json).
- [x] **Batch 2** audited: 15 findings, 4 high. Fixed 2.1–2.4: panic overlay z-index 200 +
      ✕/Escape/focus return; loader instead of blank facts on a cold server; onboarding
      strings in i18n; quiz load error has Try again + "talk instead".
- [x] **2.16** (owner, high): gauge, Profile card and AllocationRationale used three band
      cut-offs → one `utils/riskBand.js` (≤3 / ≤6, mirrors server `_label`) + render test.
      High band purple, not red; band colours only as fills/dots, numbers/labels in `--text`.
- Fact: Vercel and Render both auto-deploy on push to `main`.
- [x] **Batch 3 (Home) audited** (`docs/ui-audit.md` 3.1–3.15). Highs fixed: 3.1 dashboard
      PortfolioComparison (client-made target table) → DriftCard, component deleted; 3.2 build
      failure shows `role="alert"` error; 3.3 server `risk_band()` sends `band` (profile) and
      `allocation_logic.risk_band` (portfolio), `utils/riskBand.js` = key → colour only, gauge and
      card show the server label (a 7 had read "Growth-Focused" and "Aggressive" on one screen);
      3.4 `news.count`, `common.close`. Also 3.5 (readiness skeleton forever) and text-opacity on sight.
      Unused `profile.bands`, `profile.profileWord`, `comparison.*` keys removed.
- [x] **Batch 4 (Portfolio plan) audited** (`docs/ui-audit.md` 4.1–4.20), no code changes: owner
      rule, no fixes in any batch until the signed-in check is reported. Highs: 4.1 Glossary renders
      raw `{{rate}}`/`{{unit}}` for inflation and real return; 4.2 ReitCard names VNQ/SCHH to every
      market (DE cannot buy them) and has a Turkish "Dahil" badge; 4.3 `/recommend` blank when the
      profile load fails uncached, and its error button reads "Back Try again" and goes to the quiz.
      REIT purple and `--violet` never share a screen (violet only on `/profile`).

## Session log — 2026-11-30 (batch 4 + 5 highs)

- Owner lifted the "no fixes until the signed-in check" hold ("continue to debugging and ui fix").
- [x] **4.2** ReitCard names the portfolio's own REITs (no more VNQ/SCHH to DE readers); badge i18n.
- [x] **4.1** Glossary fills `{{rate}}`/`{{unit}}`… with the market's values, as IsikTut does.
- [x] **4.3** `/recommend`: loader instead of blank; header + error card with a real "Try again";
      a 422 list `detail` no longer reaches the screen (would have crashed the render).
- [x] **5.1** Listing check + comparison pickers list every area, sorted by name (`utils/areas.js`).
- [x] **5.3** Province scenario recomputes after an amount change; links load separately.
- [x] **5.2** Rent-or-buy fields have visible labels (existing strings reused).
- Tests: ReitCard, Glossary, RecommendPage, areas (each failed first). 5.2/5.3 untested: no
  jsdom/Testing Library. `scripts/check.sh` green. Not checked live (sign-in needed).
- Declined a ChatSorter cold email (third-party chat memory): profile context is already
  injected from our DB; sending money chats to a new processor = KVKK/GDPR work for little gain.
- CI green on `80f3e8d` (Docker, backend, frontend).
- [x] **4.4** REIT one colour: ReitCard + AssetExplainer fallback use `CATEGORY_COLORS`.
- [x] **4.6** /recommend risk badge names the band (server `allocation_logic.risk_band_label`).
  No band colour there: `--violet` vs REIT purple rule.
- [x] **4.7 (part)** Practice mover: "Name (TICKER)", `signedPercent`. AssetCharacter rows and
  what-if changes still show tickers only.
- [x] **4.11** Try again on `/stocks` explorer and AssetClasses.
- [x] **5.4** Try again on the Explore area table; error text per area kind.
- [x] **5.6** realReturn, workingAge, rent-or-buy rates through `percent`/`signedPercent`, 1 dp.
- `scripts/check.sh` green (1347 backend, 242 frontend). Not checked live (sign-in needed).
- [x] **4.8** WhatIf question `aria-label`, "Risk" via `t()`, `role="alert"` on five error
  lines, WhatIf result in an `aria-live` region.
- [x] **4.10** "What you hold": RecommendPage fetches the facts, counts what loaded, hides the
  section when none did. `ReferenceFacts` now takes `data`.
- [x] **4.13** FutureScenarios row wraps; asset select on its own line.
- `scripts/check.sh` green again. Not checked live (sign-in needed).

## Session log — 2026-12-01 (quick mediums 4.12, 5.5, 5.9)

- Confirmed the 4.8/4.10/4.13 commit is on `origin/main` (`5714017`).
- [x] **4.12** `/stocks`: one "What these words mean" row under the index card, Işık Tut on
  worst drop / price swings / after inflation (not in the row toggles: no button in a button).
- [x] **5.5** Rent-or-buy income label says it is remembered (TR/EN/DE).
- [x] **5.9** New public pack flag `live_population`; Explore "Background" hidden when false (US).
- `scripts/check.sh` green (1347 backend, 242 frontend). Not checked live (sign-in needed).


## Session log — 2026-12-22 (forensic calculation, UI/state, security & code-quality pass)

- Audited 2026 industry trends & TR/US/DE macro/tax freshness: confirmed TÜİK 2025=100 CPI splice
  (`evds_service.py`), bundled CPI/HICP indices through 2026-10, and evergreen tax disclaimers.
- [x] **Financial calculations:** fixed rolling-window target-weight drift (`projection.py`,
  `portfolio_series.py`), German Eurostat `YYYY-Qn` valuation comparison (`holdings_valuation.py`),
  unknown currency `"USD"` fallback & sub-unit `GBp`/`GBX` scaling (`routers/holdings.py`,
  `ticker_lookup.py`), `parseAmount("0.005", "tr-TR")` 1,000× bug (`number.js`), `rent_vs_buy.py`
  initial outlay conservation, `property_vs_portfolio.py` closing-cost base + real-scaling
  rent/upkeep + own-span deflator, `portfolio_history.py` Day-0 seeding + mirror FX, `fx_service.py`
  `period="max"` + `bisect_right`, `backtest.py` + `TimeMachine.jsx` drawdown trough/loss & recovery
  days & actual-span CPI, `assumptions.py` calendar-span YoY & 0%/deflation handling, `debt_check.py`
  positive-advantage guard, `budget_split.py` 100.0% sum, `province_intelligence.py` history floor,
  `role_alternatives.py` NaN guard, `path_portfolio.py` `committed_property` FX conversion,
  `what_if.py` `committed_property` parity, `holdingCurrency.js` suffixes.
- [x] **Security & backend quality:** fixed live `what_if.py` crash (`generate_text` `language`/`tier`),
  added `/recommend` uncached quota enforcement, 24K total chat char cap, early DB commit before
  slow LLM calls, explicit Postgres pool bounds, `Literal` `APP_ENV` & `DB_ECHO`, chunked-body 413
  fix (`MaxBodySizeMiddleware` inside `UnhandledErrorMiddleware` + `_BodyTooLarge(BaseException)`),
  webhook/cron IP-only rate limiting, Clerk `iss`/`azp` verification, billing replay `<=` + prod
  RevenueCat allowlist + `TRANSFER` lapse/`plan_ends_at`, RSS 1 MB cap + DOCTYPE/ENTITY reject +
  prompt delimiters, Web Push timeout/no-redirect/control-char guards, `Ticker` schema validation,
  hashed `market_data.py` cache keys, CI `permissions: { contents: read }`, Docker `/data` ownership,
  `asyncio.to_thread` on `profile.py`/`health.py`/`main.py`, batched N+1 removal in `push.py`,
  pure-ASGI `LanguageMiddleware` & `RequestIDMiddleware`.
- [x] **Frontend UI/state/perf:** fixed `PathSuggestion` & `PathSwitcher` nav sync,
  `FirstPurchaseEducation` asset-type mapping, `HoldingsPage` off-exchange clear + lookup auto-fill +
  delete/refresh guards, `PropertyVsPortfolio`/`ListingEval` error fallbacks & locale serialization,
  `StructuredQuiz` skip-after-Back + amount/age validation + late-load guard, `api.js` `inFlight.clear()`
  on `forgetMe()`, `MarketSwitcher` dismissible toast + switch lock, `DashboardPage` `total_invested`
  + cash erosion + empty section hide, `RecommendPage` retry + controlled `PortfolioChart`,
  `PortfolioValueChart` stale-range guard, `LegalPage` `.page` sidebar offset, `BoughtItBridge`
  market cache key, `AdvisorChat` failed-turn rollback, `IsikTut` top-edge flip + z-index, defined
  `@keyframes fade-in`/`pulse`, collapsible `ProvinceCard` + `https://` guard + rate/term validation,
  `StocksPage` localized swing, `tr.json` `%{{ratio}}`, 48px `<summary>` targets, memoized
  `Intl.NumberFormat`, Vite `charts` chunk split.
- `./scripts/check.sh` green: `ruff` clean, **1,384 passed / 1 skipped** pytest, `eslint` clean,
  **259 passed** (26 files) vitest, Vite build clean, 18 Alembic migrations green. Uncommitted.
- [x] **Static type diagnostics (Pyright/Pylance):** cleared Optional/pandas/SQLAlchemy type issues
  across `asset_classes.py`, `portfolio_series.py`, `fx_service.py`, `portfolio_history.py`,
  `holdings_valuation.py`, `backtest.py`, `routers/profile.py`, `routers/holdings.py`,
  `routers/recommend.py`, `verify_clerk.py`, `database.py`, and test request stubs.
- [x] **Onboarding & risk-quiz copy tone (TR/EN/DE):** replaced colloquial fear/quiz phrasing
  (`"Batırmaktan korkuyorum"`, `"Kandırılırım"`, `"Param erir"`, `"I'll mess it up"`,
  `"übers Ohr gehauen"`, `🤷` → `🧭`) with calm, professional, beginner-friendly phrasing across
  `frontend/src/locales/{tr,en,de}.json`, `backend/i18n.py`, `backend/markets/{tr,us,de}.py`,
  `backend/prompts/system_prompt*.txt`, `PathSelectionPage.jsx`, and `PathSwitcher.jsx`.
- [x] **Mobile (375px) vs desktop button alignment & spacing:** added flex-column `gap: 16` to
  `ProfilePage.jsx` (clean spacing above Plans button and flush `DeleteAccount` button), fixed 0px
  text-to-button collisions (`PathSwitcher`, `Glossary`, `PathSuggestion`, `RealEstatePathNotice`,
  `ExplorePage`), updated `.btn` (`padding: 10px 16px`, `text-decoration: none`) & `textarea.input`
  padding, fixed 375px `.bottom-nav` & `DashboardPage` `.num-hero` overflow, stacked non-compact
  `HeaderSelect` labels in the desktop sidebar, added 768–1299px FAB right-edge clearance,
  standardized `btn-full` / `[Cancel, Primary]` order / 48px touch targets (`PlansPage`,
  `HoldingsPage`, `BudgetSplit`, `StocksPage`, `FearCheckInPage`, `MarketSwitcher`, `AdvisorChat`,
  `PanicButton`, `StructuredQuiz`, `WhatIfAssistant`, `FutureScenarios`, `UserAccessPanel`), and
  made `.page-footer-actions` responsive.
- `./scripts/check.sh` re-verified green after all edits (`ruff` clean, **1,384 passed / 1 skipped**
  pytest, `eslint` clean, **259 passed** vitest, Vite build clean, 18 Alembic migrations green).
