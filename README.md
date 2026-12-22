# Lumos: Smart Investment Assistant

[![CI](https://github.com/dilaydikbiyik/lumos/actions/workflows/ci.yml/badge.svg)](https://github.com/dilaydikbiyik/lumos/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688)
![React](https://img.shields.io/badge/react-19-61DAFB)
![Tests](https://img.shields.io/badge/tests-781%20backend%20%2B%2046%20frontend-3DD68C)
![Cost](https://img.shields.io/badge/running%20cost-%240%2Fmonth-F5A524)
![Markets](https://img.shields.io/badge/markets-TR%20%C2%B7%20US%20%C2%B7%20DE-7C5CFF)
![Languages](https://img.shields.io/badge/languages-tr%20%C2%B7%20en%20%C2%B7%20de-5B8EF0)
**[Live demo →](https://lumos-sooty.vercel.app)**
> An AI-powered investment guide built for people who have never invested and are hesitant to start.
> *"Investing looks like a dark forest. Lumos is the light in your hand."*

Lumos is **not a trading app**. It is the decision layer *before* trading apps: a guide that
profiles your risk tolerance, explains every recommendation in plain language, shows the downside
before the upside, and treats your stated concerns as **structured profiling data**.

**Table of contents:**
[Why Lumos](#why-lumos-exists) · [Feature tour](#feature-tour) · [Architecture](#architecture) ·
[AI layer](#the-ai-layer-three-free-providers-one-fallback-chain) · [Going global](#going-global-market-packs) ·
[Data sources](#data-sources-all-free) · [Security](#security--honesty-by-design) ·
[Testing](#testing) · [Getting started](#getting-started) · [Engineering docs](#engineering-docs) ·
[Roadmap](#roadmap)

---

## Screenshots

<p align="center">
  <img src="demo/video/en/lumos-demo.gif" width="300" alt="Lumos demo: mobile tour" />
</p>

The English UI is shown below. The same build also ships Turkish and German, with galleries
captured separately in each language (see [all three](#the-same-app-in-three-languages)).

| Onboarding | The risk quiz | Portfolio |
|---|---|---|
| ![Onboarding](demo/screens/en/01-welcome.png) | ![Risk quiz](demo/screens/en/22-risk-quiz.png) | ![Portfolio](demo/screens/en/03-portfolio.png) |

The quiz above calls **no model at all**. Its nine questions used to live in the
system prompt, read out one chat call at a time; they are served as data now and the
answers arrive already shaped like the schema. Talking is still one tap away.

| Holdings + live chart | Dashboard | AI advisor |
|---|---|---|
| ![Holdings](demo/screens/en/05-my-assets.png) | ![Dashboard](demo/screens/en/06-dashboard.png) | ![AI advisor](demo/screens/en/08-advisor.png) |

| Rent vs. buy | Region price explorer | Currency split |
|---|---|---|
| ![Rent vs. buy](demo/screens/en/04-rent-vs-buy.png) | ![Explore real estate](demo/screens/en/07-explore-property.png) | ![Currency split](demo/screens/en/19-currency-split.png) |

**Before you buy anything.** A listing's price compared against what the area actually trades
at. This check *refuses* to answer in the US and Germany, because their regional data is an
index and dividing an asking price by an index number is meaningless. Next is a side-by-side
comparison of the same amount over the same window across both asset classes, followed by the
pre-purchase checklist.

| Check a listing | Plot or portfolio? | Before you buy |
|---|---|---|
| ![Listing check](demo/screens/en/25-listing-check.png) | ![Plot or portfolio](demo/screens/en/26-plot-or-portfolio.png) | ![Purchase checks](demo/screens/en/27-purchase-checks.png) |

**Where the money goes, and which half of the app you see.** The emergency reserve comes off
the top; it does not compete with other allocations because its job is preventing a bad month
from turning into a forced sale.

| Budget split | Your path | Risk profile |
|---|---|---|
| ![Budget split](demo/screens/en/23-budget-split.png) | ![Your path](demo/screens/en/24-your-path.png) | ![Risk profile](demo/screens/en/02-risk-profile.png) |

**Three markets, one UI language.** Market and language are independent axes:
this is the *same English build*, pricing the US in dollars off FHFA state data
and Germany in euros off the Bundesbank.

| United States (US) | Deutschland (DE) |
|---|---|
| ![US market](demo/screens/en/12-market-us.png) | ![German market](demo/screens/en/12-market-germany.png) |

**Rehearse before you risk anything.** Play money, the worst stretch of an
asset's own history, and a scenario range the app refuses to call a forecast:

| Play money | Time machine | Future scenarios |
|---|---|---|
| ![Practice mode](demo/screens/en/14-play-money.png) | ![Time machine](demo/screens/en/15-time-machine.png) | ![Scenarios](demo/screens/en/16-scenarios.png) |

| Why this split? | What would happen? | Goal planner |
|---|---|---|
| ![Why this split](demo/screens/en/13-why-this-split.png) | ![What if](demo/screens/en/17-what-if.png) | ![Goal](demo/screens/en/18-goal.png) |

**Debt check before portfolio allocation:** when a user carries high-interest card debt, the app
runs the interest-vs-return arithmetic and recommends clearing it before showing a portfolio:

<p align="center">
  <img src="demo/screens/en/11-clear-debt-first.png" width="300" alt="Clear the debt first" />
</p>

<details>
<summary>Desktop layouts</summary>

| Dashboard | Portfolio |
|---|---|
| ![Desktop dashboard](demo/screens/en/09-desktop-dashboard.png) | ![Desktop portfolio](demo/screens/en/10-desktop-portfolio.png) |

| Real-estate explorer | Rent vs. buy |
|---|---|
| ![Desktop explore](demo/screens/en/20-desktop-explore.png) | ![Desktop rent vs buy](demo/screens/en/21-desktop-rent-vs-buy.png) |

</details>

### The same app in three languages

Captured directly from the production build (one run per language, no mockups).

| Türkçe (TR) | English (EN) | Deutsch (DE) |
|---|---|---|
| ![TR](demo/screens/tr/03-portfolio.png) | ![EN](demo/screens/en/03-portfolio.png) | ![DE](demo/screens/de/03-portfolio.png) |
| ![TR](demo/screens/tr/04-rent-vs-buy.png) | ![EN](demo/screens/en/04-rent-vs-buy.png) | ![DE](demo/screens/de/04-rent-vs-buy.png) |

> Full demo video: [en](demo/video/en/lumos-demo.mp4) · [tr](demo/video/tr/lumos-demo.mp4) · [de](demo/video/de/lumos-demo.mp4)
> Regenerate the whole gallery with `node demo/capture.mjs` (see [demo/](demo/)).

---

## Why Lumos exists

Millions of people want to invest but never start. Access is no longer the bottleneck
(commission-free brokerages are everywhere). The primary barrier is **fear**: *"my money will
melt away", "I'll get scammed", "I don't understand any of this"*. Existing apps focus on order
execution; few address the decision and trust layer that comes before execution.

Lumos addresses that gap with three product pillars:

| Pillar | What it means in practice |
|---|---|
| **Fear as input** | Onboarding asks what scares you; the AI adapts its language to *your* concerns; a dedicated **Panic Button** supports users on high-volatility days |
| **Inflation-adjusted returns** | Every return is shown *nominal and real* (CPI-adjusted, live central-bank data). A region that "gained 40%" while inflation ran 60% lost purchasing power, and Lumos states that explicitly |
| **Real estate + stocks, one roof** | Land and apartments (Turkey's favorite asset class) and capital markets in a single guided workflow: budget split → region intelligence → listing bridge → one portfolio |

**Execution model (deliberate):** Lumos never places trades and never holds money. It guides;
you buy at your own broker or from a listing site, then log it with one tap. This eliminates
custody risk, minimizes regulatory surface, and lowers the trust barrier for first-time investors.

---

## Feature tour

### Fearless onboarding
- **Path selection:** stocks-only, real-estate-only, hybrid, or "undecided, guide me"; navigation
  and modules adapt to the choice (no real-estate content forced on a stocks-only user)
- **Fear check-in:** "What scares you most?" with specific reassurance; feeds the AI's tone
- **Readiness milestones:** five transparent steps toward "ready for real money", each one
  tied to a concrete user action. It shows how many are done and **the single next step**, rather
  than a percentage: a ring reading 40% signals failure to a beginner, whereas "two of five done,
  next: record one holding" states what to do. The UI background brightens from night toward dawn
  as milestones complete

### Risk profiling: nine questions, one at a time
- 9 single-topic questions grounded in Modern Portfolio Theory (budget, horizon, age, loss
  tolerance, goal, experience, obligations, income stability, monthly contribution). Each screen
  asks one question so a beginner never has to parse two topics at once
- **Zero model calls.** The questions used to live in the system prompt and a frontier model was
  paid to read them out, one chat call per answer, on the most restricted tier. They are served
  as data now; answers arrive already shaped like the schema, with nothing to extract and
  nothing to parse. Tests assert the quiz and the schema cannot drift apart
- **Conversational mode remains available** as a preference rather than a fallback, one tap either
  way. Some users prefer a conversation, and the conversational path remains intact
- **Zero-knowledge language rules:** every finance term is explained inline on first use;
  technicality escalates only when the user demonstrates familiarity
- **Fear-aware:** worry is acknowledged and normalized before any answer
- Any field the schema marks optional is skippable on screen too, and bounds are checked at each
  step rather than at the end (an out-of-range answer on question seven used to fail only after
  all nine were submitted, without identifying which answer was invalid)
- Answers produce a validated 1–10 risk score with a transparent breakdown: every factor's weight,
  your answer, its exact contribution, and why (contributions sum to the score; no black box)
- The score drives a **risk-blended allocation engine**: cautious profiles overweight calm assets,
  bold ones overweight growth engines. The UI shows the formula, each asset's role, and every
  asset that was *dropped* along with its reason (no silent pruning)

### Time Machine (historical backtesting)
- "What if you'd built this portfolio 5 years ago?" computed with **your own budget** as the start
  value
- Max drawdown, recovery time, and the worst stretch framed as a concrete question: *could you
  have held on?*
- **Stagnation detection** flags assets that moved sideways for years, which matters directly to
  guaranteed-return seekers
- Real (inflation-adjusted) return shown alongside nominal, always

### Future Scenarios (historical rolling bands)
- "What could my 100.000 TL become in SPY over 5 years?" answered with the empirical distribution
  of **every rolling 5-year window in the asset's own history** (pessimistic p10 / typical p50 /
  optimistic p90), never a model's forecast
- Works per-asset, for the **whole weighted portfolio** (diversification visibly narrows the band),
  and for **housing regions** (paired with the real-return view that exposes nominal illusions)
- **Thin histories are refused and counted strictly.** The guard counts how many times the horizon
  fits in the record *without reusing the same years* (three minimum) and reports that count
  beside the band. Previously it counted overlapping windows, six steps past the horizon: a
  five-year band passed on five and a half years of history, resampling one stretch sixty-six times
  and drawing it as a spread of outcomes. Both paths now read the **full** price record instead of
  ten years, which was the root cause of thin bands. The effect is concrete: SPY's 5-year band
  expanded from two independent periods to six, and 10-year bands for gold and the Nasdaq ETF are
  now refused rather than drawn

### Real-estate intelligence (live official data, per market)
- **Sub-national housing**, sourced from each country's statistical authority and labeled by what
  it actually measures:
  - **Türkiye:** TL/m² unit prices for all **81 provinces** (central bank, quarterly since 2010),
    ranked by *real* appreciation, plus the coarser 19-region NUTS2 index
  - **United States:** the FHFA house price index for **50 states and DC** (via FRED). Because it
    is an index rather than a price level, no per-m² figure is shown: it measures appreciation and
    cannot answer what a square metre costs
  - **Germany:** the Bundesbank's residential index for **three city-size segments** (seven
    largest cities / 127 cities / all districts). No Bundesland-level index exists in any free
    source, and these segments are *nested*, so they are compared rather than ranked (a rank badge
    would invite "pick number one" across overlapping segments of the same market)
- Frequency and shape are declared by each source rather than assumed: the Turkish and US series
  are quarterly, the Bundesbank's annual. Previously, reading a 3-year horizon as "12 observations
  back" silently turned an annual series into a 12-year window
- Every scenario band deflates each window by **its own period's inflation** from that market's
  own CPI (until inflation was routed through the Market Pack, that guarantee only held for
  Türkiye)
- **Rent vs. buy** decision tool comparing the same home under two strategies with an equal
  monthly housing budget, including an affordability check (installment/income ratio flagged past
  the ~45% banks lend against) and an explicit note that homeownership carries non-financial value
- **Full acquisition costs:** title deed fee, agency commission with VAT, and annual upkeep are
  computed inside the comparison rather than excluded in a footnote, which is enough to flip the
  verdict in the default scenario. A "this is all my cash" toggle deducts closing fees from the
  down payment, capturing the cash crunch that catches first-time buyers. Loan cost is shown in
  full: total interest against principal at the user's own rate and term
- **Listing bridge:** filter-ready links out to local listing portals (Sahibinden/Emlakjet in TR,
  Zillow/Realtor in US, ImmoScout24/Immowelt in DE), with no scraping and no listing data stored

### Personal wealth tracker
- Every asset in one view: stocks, funds, ETFs, gold, crypto, cash, **plus land, apartments, and
  vehicles** (cars are tracked with explicit depreciation framing and never recommended)
- **Daily value chart** of actual holdings: ticker holdings follow real market closes, cash and
  manual assets carry flat (no invented movement), and each holding enters the series on its own
  purchase date
- Remaining-budget math and an *"is my money melting?"* idle-cash erosion card (live monthly CPI)
  that itemises its arithmetic: `(cash holdings + uninvested budget) × monthly CPI`
- **Drift advice** for post-purchase maintenance: because assets move at different speeds, winners
  gradually grow into outsized bets. Target weights are recomputed from the risk score and compared
  against current holdings; below a meaningful threshold it explicitly advises *doing nothing*, and
  when action is needed it suggests directing new contributions rather than selling
- **Monthly-plan tracking** for regular investors: planned vs. recorded this month
- **Portfolio health as two separate metrics:** diversification and liquidity, each paired with a
  plain-language note explaining what it measures, why it sits where it does *for this portfolio*,
  and the single action that moves it. There is **no composite 0–100 grade**: averaging two
  unrelated properties into one synthetic score hides both, and a bare "liquidity: 30" teaches
  nothing without context, so the explanation carries the weight
- One-tap **"I bought it" bridge** transfers a recommendation into holdings after an external
  purchase and hides itself once the portfolio is recorded

### Behavioral coaching
- **Panic Button:** built for high-volatility days, walking through guided breathing → a calming
  message keyed to *your* stated loss tolerance → four grounding facts → your own choice, never
  blocked (no dark patterns; "doing nothing is also a valid decision")
- Optional 1-tap **emotion tag** on every purchase (plan / FOMO / tip / panic) feeding a behavior
  mirror that compares stated intentions against actual purchases
- **Calm news digest:** at most 3 headlines a day, rewritten in non-alarmist language with a
  "does this affect you?" note, plus micro-lessons on decoding alarmist headlines
- **Debt before investing:** credit-card interest compounds well above expected portfolio returns,
  so users carrying card debt are advised to clear it first. One year of avoided interest is shown
  beside one year of expected return on the same amount, with repayment labeled certain and returns
  labeled expected, placed above the portfolio rather than below it
- **In-app feedback:** beginners close the tab instead of filing bug reports, so tapping "I didn't
  understand this screen" captures the current route automatically in one click

### What you're actually holding: structural reference, per market

Four reference catalogues, each authored independently for all three markets **and** all three
languages (nine combinations, enforced by tests), because legal structures differ by country and
the common misconceptions differ too:

- **Funds:** written after 131 Turkish funds were closed to trading at once in September 2026.
  The app had always recommended funds (SPY, QQQ, and GLD all are; the German universe is entirely
  UCITS) but taught only one kind of liquidity: how fast an asset sells. What actually happened to
  investors was the other kind: the underlying assets were intact, while the wrapper froze. Asset
  segregation is real, segregation is **not** a guarantee of value, and the common misreading
  differs by market ("the regulator approved it" / "it's SIPC insured" / "Sondervermögen, also
  geschützt")
- **Gold:** physical metal in a drawer, a bank gold account, and a fund share are all called gold
  but carry different failure modes. In Europe, the common exchange-traded gold product is an
  **ETC (a debt security of its issuer, not a segregated fund)**, so a reader who applies the
  segregated-fund rule to gold ETCs gets the risk profile backwards
- **Crypto:** the one asset class the app refuses to recommend, which makes it the one requiring
  the clearest explanation. Holdings have been recordable since the first migration, and silence
  beside a recorded asset reads as endorsement. The card leads with *why* crypto appears in no
  recommended portfolio: the projection guard refuses bands backed by too few independent periods,
  and crypto's history cannot supply them. It then covers self-custody vs. custodial risk, why
  licensing is supervision rather than deposit insurance, and transfer irreversibility
- **Routes into a home:** savings-pool home financing alongside cash and a mortgage. In Türkiye
  the pool is legally segregated (which is *not* deposit insurance); in Germany the equivalent is a
  **bank** with statutory deposit protection, though the allocation **date** is never guaranteed

No specific product, fund, dealer, or platform is named in any catalogue, enforced by test:
beginners need the *structure* explained, and naming an issuer turns reference copy into an
unlicensed recommendation. Volatile figures (spreads, tax rates, custody percentages) are blocked
by a separate test so the copy tells readers what to **ask**, rather than printing stale rates.

### Explore the market: individual companies, described without recommendation

The portfolio only recommends funds, while readers who recognize THYAO, Apple, or SAP want to look
them up. The explorer lists the largest companies on each market (25 in Türkiye, 30 in the US, 26
in Germany, each ticker verified against five years of live prices and live market caps) and is
constrained so it **cannot** act as a recommendation, since personalized instrument selection
crosses the regulated advice boundary:

- **Identical for everyone.** The endpoint reads the user's market and nothing else; a test runs
  two users with opposite risk profiles in the same market and asserts identical responses.
- **Sorted by name**, never by return: sorting by past winners acts as an implicit recommendation.
  No score, rank, rating, or "suits you" field exists anywhere in the payload.
- **One measured lesson per company:** over the same five years, how far did the stock fall at its
  worst compared to the benchmark index? On live data, 25 of 25 Turkish companies, 25 of 30
  American, and 25 of 26 German fell harder than their index, demonstrating the diversification
  argument directly through the data.
- **Like for like.** Companies and benchmark come from one fetch on one return basis: with
  dividends where the benchmark includes them (SPY, the DAX), and without where it does not
  (BIST 100), stated explicitly on the page. Mixing the two had flattered individual stocks: the
  S&P 500 gained 56.8% over five years as a price index versus 67.6% with dividends.
- Returns are inflation-adjusted throughout: the BIST 100 rose 618.1% in lira over those five
  years while **losing 6.4%** in real terms.

### Inflation uses consumer prices, verified against TÜİK

Every real-return figure for Türkiye is deflated by TÜFE (the consumer price index), chained from
TCMB's archive series (`2003=100`) and the rebased series (`2025=100`). For a stretch of 2026 the
app read the domestic *producer* price index by mistake (selected because it stayed current), so a
regression test now pins the chained index against TÜİK's published December-on-December rates
(36.08% for 2021, 64.27%, 64.77%, 44.38%, and 30.89% for 2025). Every return shown to a Turkish
reader is also measured **in lira**: dollar assets are converted at the daily FX rate before
combining, across the backtest, scenario bands, and practice mode.

### Every asset class, side by side

The explorer opens with **asset classes** before individual companies: cash, a money-market fund,
US Treasury bills (the "lend to the US government for a guaranteed return" option beginners often
ask about), short and long government bonds, the aggregate bond market, gold, property funds, the
home equity market, US or world equities, and Bitcoin. Every row is measured over the same five
years, **in the reader's own currency** at daily exchange rates, inflation-adjusted, with interest
and dividends included. The trade-offs come directly from the numbers: a Treasury bill's worst
drawdown was −0.3% for a US saver and **−34.9% in lira** for a Turkish saver (the guarantee holds
in dollars and to maturity), long-dated government bonds fell 43.7%, and idle cash lost 87.0% of
its real value in Türkiye. Like the company explorer, rows are impersonal and ordered pedagogically
rather than ranked by return.

### Installable PWA for push delivery

"The market dropped; here is what you said you would do" arrives too late if the user opens the
app an hour afterward. Behavioral coaching requires push notifications, and web push on iOS
requires home-screen installation.

- Complete PWA: manifest, maskable icons, and service worker with a **push handler**
- **Android** triggers the native OS install prompt via `beforeinstallprompt`, deferred and
  surfaced where the user has context rather than via Chrome's default mini-infobar
- **iOS** shows manual installation steps because no install API exists: web push has worked since
  iOS 16.4, **only for home-screen web apps, and iOS never prompts to install one.** The guide
  renders only in Safari; Chrome and Firefox on iOS run on WebKit and cannot add to the home
  screen, so instructing those users to tap Share would send them looking for a missing menu item
- Renders nothing once installed or dismissed. Detection lives in a pure, unit-tested module:
  iPadOS 13+ reports itself as "Macintosh", so a user-agent check for "iPad" matches **no iPad
  made since 2019**; touch-point count is what separates an iPad from a Mac
- Once installed, the card **switches to the notification ask** instead of vanishing: home-screen
  installation enables push on iOS without granting permission, and a user who just installed is
  most likely to opt in. The permission prompt fires strictly from a click handler, never an
  effect (Safari rejects non-gesture prompts, and prompting on load leads to permanent denial)

### End-to-end Web Push with VAPID (no app store account)

- `POST /push/subscribe` upserts on the **endpoint**, not the user: browsers reissue endpoints, so
  reinstalls would otherwise leave dead rows retried on every market move (which risks outbound
  traffic suspension on free hosting)
- A `404`/`410` from the push service **retires** the subscription instead of retrying indefinitely.
  Rows are marked retired rather than deleted, preserving the distinction between "never asked"
  and "asked and lapsed"
- Unsubscribing **deletes** the row. `failed_at` records that the push service dropped the browser,
  whereas opting out is an explicit user choice; conflating the two would allow a later
  re-subscribe to silently reactivate disabled notifications
- **Graceful degradation without VAPID keys.** A deployment without VAPID keys serves the full app
  without offering notifications, and `/push/public-key` returns `available: false` so the frontend
  never spends a browser permission prompt on an unusable subscription
- **`POST /push/market-sweep`** dispatches notifications via an **external cron** because a free
  Render instance has no built-in scheduler (the same request doubles as the keep-alive ping, so
  one free uptime monitor covers both). Authenticated by a shared secret; an empty `CRON_SECRET`
  disables the route outright with a `404` so scanners cannot probe its existence
- Per-user rather than broadcast: a market move is irrelevant to someone holding no positions.
  Moves under 5% trigger nothing, and a 20-hour cooldown prevents a 5-minute cron from sending
  repeated alerts for the same drop
- The notification **body carries the coach's calming message**, keyed to the user's stated loss
  tolerance, never "you are down 12%". A test asserts that no figure and no percent sign can reach
  the payload: the message exists to counter alarm, not amplify it
- Keys are generated **once** by `scripts/generate_vapid_keys.py` and stored only in `.env` and the
  Render dashboard (`sync: false` for all four variables, including the public key, preventing key
  pair drift that would cause silent encryption failures)

### Goal-based planning and practice mode
- "800.000 TL for a down payment in 3 years" → required monthly contribution (annuity math) with
  pace tracking: *"at your current pace you'll be 21 months late"*
- **Virtual portfolio:** a simulated 100.000 TL on the recommended allocation backed by **live
  market data** so users can experience real drawdowns before committing capital

### Always-on advisor chat
- A floating assistant on every page for ad-hoc questions: "what is an ETF?", "why is gold in my
  portfolio?", "what does my risk score mean?"
- Responses are contextualized: the backend injects the user's real profile (risk score, budget,
  path, stated fear) into the system prompt
- Guardrailed for accuracy: no buy/sell calls, no market predictions, and no invented numbers
  (deterministic engine outputs are the sole source of figures). Output is script-checked: replies
  with foreign-script corruption (a failure mode of small fallback models) are rejected and
  re-served by the next provider

### What-If assistant (deterministic engine, LLM phrasing)
- "What changes if I add 10.000 TL?" / "What if I were more aggressive?" The LLM only *extracts
  the intent*; the deterministic portfolio engine computes the before/after delta; the LLM only
  *phrases* the result. **Every number shown comes from the engine, never from the model.**

---

## Architecture

```
┌─ frontend/  React 19 + Vite · Clerk auth · Recharts · PWA (service worker + manifest)
│             firefly design system: animated wordmark, "brightening UI" tied to readiness
│
├─ backend/   FastAPI (Python 3.12) · async SQLAlchemy 2 · Alembic migrations · SQLite (dev)
│   │         every route served under /api/v1 (and, deprecated, at its bare path)
│   ├─ routers/       thin HTTP layer (validation, auth, rate limits only)
│   ├─ services/      domain logic (risk, portfolio, backtest, projection, inflation,
│   │                 coach, news, what-if, evds, ai_service + ai_tiers,
│   │                 path_advisor, budget_split, listing_eval, asset_character,
│   │                 property_vs_portfolio, quiz_questions, prompt_experiments)
│   ├─ repositories/  ALL database access (no inline SQL in routers)
│   ├─ markets/       Market Packs (country-specific facts in one object: TR/US/DE)
│   ├─ content/       market-keyed educational copy (purchase checklists)
│   ├─ schemas/       Pydantic request/response models
│   └─ models/        SQLAlchemy ORM (users, holdings, feedback)
│
└─ data       yfinance (markets) · TCMB EVDS · BLS · FRED · Eurostat · Bundesbank · RSS
```

**Engineering highlights**

- **Enforced layering:** routers never touch SQL; services never parse HTTP; one repository layer
  owns every query
- **Three-tier market-data cache** (fresh 24h → stale 7-day → never-expiring last-known-good,
  plus historical volatility baselines as a final resort). A Yahoo Finance outage degrades
  gracefully instead of breaking the app (observed and survived live twice)
- **Last-known-good survives deploys.** Because it never expires, keeping it only on Render's
  ephemeral disk meant every deploy discarded it, often right when it was needed most. Values now
  mirror into a small Postgres table through a synchronous driver (the data adapters are sync and
  run in thread pools); reads fall back to Postgres and warm the local tier on the way past. The
  mirror is optional and hard-disabled under pytest
- **Upstream failure cooldowns.** Each statistics adapter enters a short cooldown after a failure,
  raised *inside* its own `try` so the existing fallback chain still runs. Without it, an outage
  forced every request to wait out a 25s timeout on a single worker, making the app appear hung
  rather than returning stale data
- **Structured observability:** every AI call logs tier, provider, prompt-version hash, latency,
  and outcome; every request carries an `X-Request-ID` echoed in the standard error envelope
  `{detail, error: {code, message, request_id}}`
- **Alembic as single schema authority:** CI applies every migration to a fresh database on every
  push, alongside a Docker build gate and full lint/test matrix
- **RAG chat context:** the advisor reads current index levels and monthly CPI injected into the
  system prompt with a 6-hour cache, failing open if upstream sources are down
- **Zero-model risk quiz:** its nine questions previously lived in the system prompt, costing
  roughly ten frontier-model calls from a 50/day quota before a new user reached their portfolio.
  They are served as data (`/api/v1/profile/questions`) and answers arrive shaped as
  `RiskProfileAnswers` with nothing to extract or parse. Conversation remains available as a
  preference, and tests verify the quiz cannot drift from the schema
- **Structured JSON parsing instead of regex extraction:** `json_extract` scans for the first
  complete JSON value with `raw_decode`, handling nesting, strings, and escapes properly. The
  regex ladder it replaced matched the *inner* object of a nested reply and returned it as the
  user's entire risk profile, yielding a silent wrong answer instead of a parse error
- **Journey tests:** every bug reported from the live app has been a state-transition bug (the
  right screen shown for the wrong account state), which isolated unit tests miss.
  `demo/journeys.mjs` drives the real app across account states and checks for the error boundary
  *first*, because a crashed page still renders DOM content

---

## The AI layer: three free providers, one fallback chain

Running at $0/month makes AI quota the tightest constraint. Lumos handles it directly in the
provider layer, and everything below runs today on **free tiers only**. No paid model has ever
served a request in production.

**1. Cross-provider fallback.** Three independent free tiers rarely exhaust simultaneously, so a
spent quota does not block the user. Each step is itself a model chain because every model carries
its own free allowance:

```
gemini      gemini-2.5-flash → 2.5-flash-lite → 2.0-flash → 2.0-flash-lite
   ↓ (quota spent / region-blocked / key rejected)
groq        openai/gpt-oss-120b → llama-3.3-70b → llama-3.1-8b
   ↓
openrouter  llama-3.3-70b:free → deepseek-chat-v3:free → gemma-4-31b:free → gemma-4-26b:free
```

Gemini is backed by a **multi-key matrix** (up to 4 keys × 4 models = 16 independent quota
pools): when one key's allowance fills, failover rotates to the next pool rather than failing the
request. Any provider returning 429/5xx, missing a key, or blocked by region hands off to the next
tier. Google blocks its free Gemini tier from EU datacenter IPs, which is why the backend runs in
Oregon and why cross-provider failover exists.

**2. Model quality gating.** Profiling accepts only Gemini/Gemma/Claude-class models (`gemini`,
`gemma`, `claude`, `gpt-oss`) regardless of host, while Llama and DeepSeek remain available to the
free-form advisor, where a slightly weaker reply beats an error. Replies containing foreign-script
characters (a real failure mode, such as *"rahat的话"*) are rejected and re-served by the next
provider.

This restriction originally protected the 9-question quiz because lighter models paraphrased the
script. Because **that quiz no longer calls a model**, the gate now applies strictly to paths
where an LLM generates user-facing output.

**2b. Task-appropriate model sizing.** Summarizing three headlines and extracting a number from
one sentence do not need the same model as explaining a portfolio to a first-time investor. The
news digest and what-if intent extraction run on small, fast models, while user-facing advice
keeps the full chain. Every call enforces a 60-second wall-clock timeout; without it, a hung
request held a thread-pool worker open indefinitely and prevented the failover chain from firing.

**3. Billing-ready tier table (unbilled today).** Providers, model chains, and daily quotas hang
off a single tier table, making paid plans a configuration switch rather than a refactor: a
Stripe/Iyzico webhook flips `user.plan`, and models, quotas, and fallbacks follow automatically.
The paid rows are **defined but disabled** (no billing exists, so no user has been served by
them):

| Plan | Status | Provider & chain | Daily quota |
|---|---|---|---|
| **free** ("Ateş Böceği" / Firefly) | **live** | Gemini → Groq → OpenRouter (11 models) | 50 msg/day |
| **plus** ("Fener" / Lantern) | planned | Gemini 2.5 Pro → flash chain | 500 msg/day |
| **pro** ("Şafak" / Dawn) | planned | Claude Sonnet → Haiku | 2000 msg/day |

The Anthropic adapter is implemented symmetrically with the others (handling credit exhaustion
the way Gemini handles quota), but Claude has no free tier and remains inactive behind the `pro`
row until billing is enabled.

**4. Deterministic engines own all math.** Risk scores, allocations, backtests, projections,
drift, and what-if comparisons are computed by deterministic code. The LLM phrases results and
never produces a number, enforced by tests.

**5. Removing unnecessary LLM calls.** The risk quiz previously required nine chat calls to read
out nine static questions. It was the most expensive, most fragile path in the app and the source
of nearly every reported bug: Turkish sentences leaking into English sessions, nested JSON parsed
into the wrong object, cold reads, and wasted quota. Serving the questions as data yields
schema-valid answers directly, and a journey test asserts zero chat calls across a full run.

Three alternatives were evaluated and rejected: fine-tuning a model on investing, self-hosting
open weights from HuggingFace, and Kaggle. The full rationale is in [todo.md](todo.md), and
reduces to one architectural principle: *the model is not the source of any number the app shows*.
Moving financial knowledge into model weights would undermine deterministic verification and
increase legal exposure.

**6. Prompt A/B testing (off by default).** Assignment uses a stable hash of the user ID combined
with the experiment key so prompts never shift mid-session and separate experiments never assign
in lockstep. Variants can only *append* to the control prompt, preventing accidental omission of
disclaimers or language rules. Automatic winner promotion is disabled on purpose: changing copy in
a financial-education app requires human review.

---

## Going global: Market Packs

Country-specific behavior lives in one place: a **Market Pack**. Application code never hardcodes
a country and always reads from the user's pack:

| | Türkiye (TR) | United States (US) | Deutschland (DE) |
|---|---|---|---|
| Currency / locale | TRY · tr-TR | USD · en-US | EUR · de-DE |
| Inflation | **TCMB EVDS** | **BLS CPI-U** | **Bundesbank HICP** |
| Rent index | None *(spread off CPI)* | **BLS, primary residence** | **Bundesbank, actual rentals** |
| National house prices | **TCMB** | **FHFA via FRED** | **Eurostat `prc_hpi_q`** |
| Sub-national | **81 provinces**, TL/m² | **50 states + DC**, index | **3 city-size segments**, index |
| Mortgage rate | 39% *(assumed)* / 10y | **live** Freddie Mac 30-yr fixed / 30y | **live** Bundesbank effective rate / 20y |
| Purchase costs | deed fee 4% + 2% agency +VAT | closing costs 2.5% + 2.5% agency | transfer tax + notary + registry 7% + 3% agency +VAT |
| Investable universe | BIST + global ETFs | SPY/QQQ/VXUS/GLD, VNQ/SCHH | **UCITS only** (EU retail cannot hold US-domiciled ETFs) |
| Listing bridge | Sahibinden, Emlakjet | Zillow, Realtor | ImmoScout24, Immowelt |
| Regulator (edu. content) | SPK | SEC / FINRA | BaFin |

Every source above is live and keyless except FRED, which requires a free API key.

**Measured vs. assumed inputs.** Inflation, house-price growth, and rent growth are read live from
the sources above for all three markets. The mortgage rate (the single input that most affects a
rent-vs-buy verdict) is read live wherever a free official series exists (Freddie Mac for the US,
Bundesbank for Germany); Türkiye has no keyless series and retains a documented constant. When a
live source is unavailable, it falls back to *its own market's* constant rather than another
country's rate, and the footnote under every result states whether the figure is measured or
assumed.

Transfer taxes, agency commission, VAT, and upkeep are set by regulation or local custom rather
than market quotes. They are stored as pack constants, disclosed to users as assumptions, and
verified by a conformance test (added after Germany's commission was stored VAT-inclusive while
the engine applied VAT a second time, adding roughly €2,700 of phantom cost on a €400k home).

**Language and market are independent axes.** An expat in Istanbul may read English while
investing in Türkiye; a Turkish speaker in Berlin may want the reverse. Neither setting implies
the other: a new account defaults to the market associated with its initial language and stays
decoupled thereafter, enforced in source so `setLanguage(pack.languages[0])` cannot creep back in.

**Contract-tested market additions.**
[`test_market_conformance.py`](backend/tests/test_market_conformance.py) is parameterized over
every market *and* every language, running the full verification matrix automatically when either
is added. It checks that a pack declares every required field, supports every UI language, copies
no other country's facts, prints no foreign currency, references only readable data tables, and
builds listing queries in local terms. The suite's own strictness is tested by registering an
intentionally malformed fourth market and asserting rejection.

Recipes: [docs/adding-a-market.md](docs/adding-a-market.md) ·
[docs/adding-a-language.md](docs/adding-a-language.md)

**Explicit gaps over misleading proxies.** The US pack declared *no* house price index for months
rather than substituting the BLS rent series: rent measures occupancy cost rather than sale
prices, and mixing the two corrupts buy-vs-rent verdicts. Germany still has no Bundesland-level
index because none is freely available, and the UI states that explicitly rather than inventing
data. All tax and regulatory copy is **educational only**, and every pack carries a disclaimer to
confirm with a licensed local professional; Lumos gives no tax or legal advice in any market.

---

## Data sources (all free)

| Source | Used for | Resilience |
|---|---|---|
| **TCMB EVDS** (Turkish central bank) | TR: CPI, 81-province unit prices (TL/m²), 19-region NUTS2 index | Daily cache; in-repo static CPI fallback; freshest-wins against the bundled copy; explicit `available: false` when down |
| **BLS** (US Bureau of Labor Statistics) | US: CPI-U, rent of primary residence | No key; bundled static fallback + refresh script |
| **FRED** (St. Louis Fed) | US: FHFA house price index, nationally and for 50 states + DC; Freddie Mac 30-year fixed mortgage average | Free key; 51 series fetched in parallel; a mostly-failed map is refused rather than cached |
| **Eurostat** | DE: house price index (`prc_hpi_q`) | No key; last-known-good tier |
| **Deutsche Bundesbank** | DE: harmonised CPI, actual rentals, residential prices for three city-size segments, and the MFI effective rate on new housing loans | No key. Chosen over Eurostat for prices because Eurostat's HICP lagged nine months behind across the euro area, not only in Germany |
| **yfinance** | Prices, volatility, backtests, projections | Fresh 24h + stale 7d + last-known-good cache tiers; baseline volatilities as final resort |
| **RSS**, per market | Calm news digest: AA/Bloomberg HT (TR), CNBC/Yahoo (US), Tagesschau/Handelsblatt (DE) | Per-feed fail-open; digest hides when empty |
| **Google Gemini** (free tier) | Advisor chat, extraction, phrasing | 4-model chain × up to 4 keys, then hands off to Groq |
| **Groq** (free tier) | Fallback when Gemini is spent or region-blocked | gpt-oss-120b → Llama chain; quiz-eligible models only |
| **OpenRouter** (`:free` models) | Last-resort fallback | Llama / DeepSeek / Gemma chain; corrupted replies rejected |

---

## Security & honesty by design

- **Prompt-injection hardening:** user messages are treated as data, never instructions; the
  profile-completion marker cannot be forged from user text; strict role and length validation
  runs on every request
- **Per-user daily AI quotas** (DB-backed, plan-aware) + per-IP rate limiting on every AI endpoint
- **Auth & RBAC:** Clerk JWTs are verified server-side on every request. **RBAC** checks named
  permissions rather than role strings, so reading the feedback queue does not grant the ability
  to change user plans (`user` / `support` / `admin`). Roles are managed in-app with two lockout
  guards (an admin cannot demote themselves, and the last admin cannot be demoted by anyone), and
  every role change is logged with actor and target
- **Runtime verification of AI prose against deterministic figures:** the portfolio is computed
  deterministically (identical inputs always produce the same allocation), and the only AI-written
  fields are prose explanations. Those outputs are still validated before reaching the user: naming
  an instrument absent from the portfolio, citing a percentage matching no holding weight or
  category total, or stating the wrong risk score **drops the paragraph**. Nothing is silently
  rewritten (mutating model output produces unchecked prose, and the page stands on its own
  without the paragraph). Showing prose that contradicts the chart creates ambiguity, and readers
  tend to trust text in their own language over numbers. The guard runs in production because the
  output is non-deterministic, while unit tests pin edge cases including false positives (German
  capitalizes every noun, so a naive ticker heuristic would strip every German explanation). The
  REIT explanation uses a **separate** rule because its prompt references domain figures outside
  portfolio weights ("at least 90% of taxable income", "~8–10% annualized over 20 years"), which
  the portfolio rule previously dropped. The news note beside a projection uses a **third** rule
  forbidding **forecasts**: the card explicitly states it is not a forecast, and calm phrasing like
  "the Fed may cut rates" bypassed alarmist-language filters while still predicting outcomes. The
  what-if response uses a **fourth** rule checked against the exact before/after diff, since it
  describes the consequences of a decision in progress
- **Exhaustive AI call-site registry:** every AI call site is registered along with its assigned
  guard rule and rationale, and an AST test fails CI if an unregistered site appears. Sites
  requiring no content rule are also listed explicitly with justification rather than left to
  ad-hoc judgment. Broadening the AST scan from call *targets* to symbol *references* uncovered
  the two chat endpoints, which invoke the model via `to_thread(ai_chat, ...)` and were invisible
  to a call-target-only check. The forecast rule also accounts for **negation**: the first version
  flagged the app's own "this is NOT a forecast" disclaimers for containing the word "forecast"
  (firing on 12 of 239 translated strings, 7 of them honesty disclaimers; reduced to 3 after the
  fix). On free-form chat, the rule is **logged rather than blocking** because dropping a reply
  leaves the user with nothing and false-positive risk scales with answer length
- **No execution, no custody:** architecturally incapable of moving user money
- **Self-service account deletion:** removes the user profile, every holding, and every feedback
  entry, then deletes the Clerk login. If the final step fails, the error is surfaced explicitly
  instead of reporting a clean deletion that would surprise the user on their next sign-in.
  Holdings are deleted explicitly rather than relying on `ON DELETE CASCADE`, which SQLite does
  not enforce by default, keeping production behavior aligned with tests
- **Public [privacy policy](frontend/src/pages/LegalPage.jsx) and terms** in all three languages,
  written against the actual database schema: what is stored, that the database resides in
  Frankfurt while the application server runs in Oregon, and exactly what reaches an AI provider
- **Secret redaction in errors and logs:** a test proves keys cannot leak by failing a provider
  with its own API key embedded in the error message. The `ValueError` handler previously returned
  `str(exc)` verbatim to clients, even though driver and SDK `ValueError` exceptions frequently
  embed connection strings and keyed URLs
- **Browser security headers**, configured in [frontend/vercel.json](frontend/vercel.json):
  `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, two-year HSTS, a referrer policy,
  and a permissions policy denying camera, microphone, and location. A **Content-Security-Policy
  ships in `Report-Only` mode**: its allowed origins were measured from the running app rather than
  guessed, and the journey harness injects the same policy locally and fails on any violation so an
  overly strict directive cannot break sign-in in production. Once Vercel logs confirm zero
  reports against live traffic, enforcement only requires renaming the header key to
  `Content-Security-Policy`
- **Tested honesty guarantees:** prompt-rule regression tests, a no-dark-patterns assertion on the
  Panic Button, and refusal paths for thin statistical histories
- Full failure-mode analysis: [docs/risk_register.md](docs/risk_register.md)

## Testing

```bash
./scripts/check.sh                     # everything CI runs, with exit codes that propagate
python -m pytest backend/tests/ -q     # 1140 tests
cd frontend && npm test                # 197 vitest tests
```

### Running the journey tests

They drive a real browser against a real backend and **write** profiles, paths, and holdings, so
they require a throwaway database instead of the one in `.env`. The harness refuses to run against
anything other than SQLite (it checks `db_engine` on `/health`), and setup takes three steps:

```bash
# 1. scratch database + schema
DATABASE_URL="sqlite+aiosqlite:///./journeys-scratch.db" ./venv/bin/python -m alembic upgrade head

# 2. backend on that database, and the frontend, each in its own terminal
DATABASE_URL="sqlite+aiosqlite:///./journeys-scratch.db" ./venv/bin/python -m uvicorn backend.main:app --port 8000
cd frontend && npm run dev

# 3. the journeys: DEMO_USER_ID is a Clerk user id for a THROWAWAY account
set -a && source .env && set +a
DEMO_USER_ID=user_xxxxx RUN_JOURNEYS=1 ./scripts/check.sh
```

`source .env` keeps the Clerk secret out of shell history. The Clerk identity is real even though
the database is scratch, so point `DEMO_USER_ID` at a throwaway account. Clean up with
`rm journeys-scratch.db`.

- External boundaries (AI providers, yfinance, EVDS, RSS) are fully mocked; business logic runs real
- **API-level E2E:** five personas (conservative → retirement) walk the full HTTP surface:
  path selection → fear check-in → profiling → recommendation → "I bought it" → wealth summary →
  readiness score ([tests/e2e/scenarios.json](tests/e2e/scenarios.json))
- **Journey tests** ([demo/journeys.mjs](demo/journeys.mjs)) drive the real app in a browser
  across real account states (brand new, returning, mid-retake, each path, each market). Every bug
  reported from the live app has been a state-transition bug that isolated unit tests passed
  straight through. The suite checks for the **error boundary first**: a crashed page still renders
  DOM content, which previously caused a full crash to be misreported as "the page loads slowly"
- **Parameterized conformance suite:** adding a market or language triggers tests parameterized
  over market × language. Every pack asset must be explainable, every market must have a purchase
  checklist **in every language**, shared copy may not name a single country's institutions, and
  the quiz may not drift from the schema it fills
- **Enforced language/market separation:** the market determines what content is *about*; the
  language determines what it is *written in*. A reported bug (German prose appearing in a Turkish
  session) traced to market-keyed copy carrying only one language behind a test that requested
  English and accepted the fallback. Coverage is now asserted per exact language, translations must
  differ and pass script and function-word checks for their target language, and the market-pack
  sweep uses reflection so newly added fields are covered automatically
- `scripts/check.sh` exists because an earlier verification reported green while the suite failed
  (the exit status of `npx vitest run | tail -3` is `tail`'s). It runs with `set -euo pipefail`
- CI on every push: ruff + pytest + eslint + frontend build + Docker image build + fresh-database
  migration check

## Getting started

```bash
# 1. Backend
python3.12 -m venv venv && source venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env        # fill in the keys below
alembic upgrade head
uvicorn backend.main:app --reload --port 8000

# 2. Frontend
cd frontend && npm install && npm run dev
```

**Required keys (all free, no credit card):**

| Key | Where |
|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| `VITE_CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`, `CLERK_JWT_ISSUER` | [clerk.com](https://clerk.com) (free to 10k MAU) |
| `TCMB_EVDS_API_KEY` | [evds3.tcmb.gov.tr](https://evds3.tcmb.gov.tr) → Benim Sayfam → Profilim *(optional; static CPI fallback included)* |

Or with Docker: `docker compose up --build` (runs migrations, serves on :8000).

## Engineering docs

- [Architecture](docs/architecture.md): system diagram and layer responsibilities
- [API reference](docs/api_reference.md): every endpoint with request/response shapes
- [Case study](docs/case_study.md): product decisions, four hard technical problems, lessons learned
- [Risk register](docs/risk_register.md): 19 failure modes with mitigations and residual gaps
- [Demo script](demo/demo_script.md): 3-minute scene-by-scene walkthrough

## Roadmap

**Live:** [lumos-sooty.vercel.app](https://lumos-sooty.vercel.app) · **Near-term:** Stripe/Iyzico
webhook onto the existing plan-tier switch (enabling the paid rows above) · Sentry · uptime ping

**Growth:** wire US/DE data adapters (FRED, Destatis) onto the Market Pack skeletons ·
react-i18next localization · OpenAI/Mistral adapters once billing lands · Capacitor wrap for
stores (push notifications power the behavioral coach in real time)

See [todo.md](todo.md) for the full 9-phase build log, maintained throughout development.
Before real traffic: [docs/production-readiness.md](docs/production-readiness.md)
(Clerk production instance, always-on backend, persistent cache).
Brand assets and trademark notes: [brand/](brand/).

## License

**All rights reserved.** This repository is public for portfolio review only.
The code, the Lumos brand, and the product concept may not be copied, reused,
or deployed without written permission. See [LICENSE](LICENSE).

---

**Disclaimer: Educational purposes only. Not investment advice.** Past performance does not guarantee
future results. Lumos never executes trades or holds funds. Always consult a licensed financial
advisor before investing.
