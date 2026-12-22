import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import Icon from '../components/Icon'
import { useLocation, useNavigate } from 'react-router-dom'
import AppHeader from '../components/AppHeader'
import PortfolioChart from '../components/PortfolioChart'
import { sliceColor } from '../utils/palette'
import ReitCard from '../components/ReitCard'
import AssetExplainer from '../components/AssetExplainer'
import Section from '../components/Section'
import StocksLink from '../components/StocksLink'
import ReferenceFacts from '../components/ReferenceFacts'
import TimeMachine from '../components/TimeMachine'
import FutureScenarios from '../components/FutureScenarios'
import AllocationRationale from '../components/AllocationRationale'
import WhatIfAssistant from '../components/WhatIfAssistant'
import PracticeMode from '../components/PracticeMode'
import BoughtItBridge from '../components/BoughtItBridge'
import BeginnerGuide from '../components/BeginnerGuide'
import Glossary from '../components/Glossary'
import BudgetSplit from '../components/BudgetSplit'
import GoalPlanner from '../components/GoalPlanner'
import RealEstatePathNotice from '../components/RealEstatePathNotice'
import api, { getMe } from '../utils/api'
import usePortfolio from '../hooks/usePortfolio'
import useMarket from '../hooks/useMarket'

/* The "What you hold" cards. The crypto one is about something this page
   never recommends; it belongs here anyway, since the question a reader
   arrives with is usually why their friend's coin is not on the list. */
const REFERENCE_FACTS = [
  { endpoint: '/planning/fund-facts', icon: 'landmark', titleKey: 'fundFacts.title', subtitleKey: 'fundFacts.subtitle' },
  { endpoint: '/planning/gold-facts', icon: 'coins', titleKey: 'goldFacts.title', subtitleKey: 'goldFacts.subtitle' },
  { endpoint: '/planning/crypto-facts', icon: 'activity', titleKey: 'cryptoFacts.title', subtitleKey: 'cryptoFacts.subtitle' },
]

/** One stage of the portfolio journey. Collapsed by default so the page opens
    as "here is your portfolio and why", not as a wall of thirteen cards. */
function Layer({ title, hint, open, onToggle, children }) {
  return (
    <section style={{ display: 'flex', flexDirection: 'column', gap: open ? 16 : 0 }}>
      <button
        type="button"
        onClick={onToggle}
        aria-expanded={open}
        style={{
          width: '100%', textAlign: 'left', cursor: 'pointer',
          background: open ? 'var(--bg-card-2)' : 'var(--bg-card)',
          border: '1px solid var(--border)', borderRadius: 'var(--radius-sm)',
          padding: '14px 16px', color: 'var(--text)',
          display: 'flex', alignItems: 'center', gap: 12,
        }}
      >
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 'var(--t-lead)', fontWeight: 700, marginBottom: 2 }}>{title}</div>
          <div style={{ fontSize: 'var(--t-micro)', color: 'var(--text-muted)', lineHeight: 1.5 }}>{hint}</div>
        </div>
        <span aria-hidden="true" style={{
          color: 'var(--text-dim)', display: 'inline-flex', flexShrink: 0,
          transform: open ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s ease',
        }}>
          <Icon name="chevronDown" size={16} color="currentColor" />
        </span>
      </button>
      {open && children}
    </section>
  )
}

export default function RecommendPage() {
  const { t, i18n } = useTranslation()
  const { state: profileState } = useLocation()
  const navigate = useNavigate()
  const { market, money } = useMarket()
  const { portfolio, isLoading, error, recommend, loadProfile } = usePortfolio()
  const [selectedTicker, setSelectedTicker] = useState(null)
  const [layer, setLayer] = useState(null)   // 'test' | 'apply' | null
  // A real-estate-only reader can still land here from a bookmark or the
  // dashboard invitation. Building them a stock portfolio anyway would
  // overrule the answer the app asked them for.
  const [realEstateOnly, setRealEstateOnly] = useState(false)
  const [pathChecked, setPathChecked] = useState(false)
  const [overrode, setOverrode] = useState(false)

  useEffect(() => {
    let cancelled = false
    getMe()
      .then(res => {
        if (!cancelled) {
          setRealEstateOnly(res.data.investment_path === 'real_estate')
          setPathChecked(true)
        }
      })
      .catch(() => { if (!cancelled) setPathChecked(true) })
    return () => { cancelled = true }
  }, [])

  // Set when the saved profile could not be read (cold start, offline) and
  // nothing is cached: the page shows an error with "Try again" instead of
  // rendering nothing (ui-audit 4.3).
  const [loadFailed, setLoadFailed] = useState(false)
  const [retrying, setRetrying] = useState(false)

  function load() {
    if (!pathChecked || (realEstateOnly && !overrode)) return undefined
    if (profileState?.risk_score != null) {
      recommend(profileState.risk_score, profileState.answers?.budget || 100_000)
      return undefined
    }
    // Opened directly (bottom nav, deep link, refresh): no router state —
    // fall back to the saved server profile before bouncing to the quiz.
    let cancelled = false
    ;(async () => {
      try {
        const saved = await loadProfile()
        if (cancelled) return
        if (saved?.risk_score != null) {
          await recommend(saved.risk_score, saved.answers?.budget || 100_000)
        } else if (saved === null && !portfolio) {
          // The server DEFINITIVELY has no profile and nothing is cached —
          // only then send the user to the quiz. A transient error (undefined)
          // must never throw someone with a cached portfolio back to step one.
          navigate('/profile')
        } else if (!portfolio) {
          setLoadFailed(true)
        }
      } finally {
        if (!cancelled) setRetrying(false)
      }
    })()
    return () => { cancelled = true }
  }

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(load, [pathChecked, realEstateOnly, overrode, profileState?.risk_score, profileState?.answers?.budget, market, i18n.language])

  // Fetched here, not in each card: the section is collapsed and only mounts
  // its cards when opened, so this is the only place that can count what
  // actually loaded before the reader taps (ui-audit 4.10).
  const [facts, setFacts] = useState({})
  useEffect(() => {
    let cancelled = false
    Promise.all(
      REFERENCE_FACTS.map(({ endpoint }) =>
        api.get(endpoint)
          .then(res => (res.data?.available && res.data.facts?.length ? [endpoint, res.data] : null))
          .catch(() => null)
      )
    ).then(entries => {
      if (cancelled) return
      setFacts(Object.fromEntries(entries.filter(Boolean)))
    })
    return () => { cancelled = true }
  }, [market, i18n.language])
  const loadedFacts = REFERENCE_FACTS.filter(r => facts[r.endpoint])

  if (realEstateOnly && !overrode) return (
    <div className="page">
      <AppHeader />
      <div className="page-content">
        <RealEstatePathNotice onShowAnyway={() => setOverrode(true)} />
      </div>
    </div>
  )

  if ((error || loadFailed) && !retrying) return (
    <div className="page">
      <AppHeader />
      <div className="page-content">
        <h2 style={{ marginBottom: 12 }}>
          <span className="gradient-text">{t('recommend.title')}</span>
        </h2>
        <div className="card" role="alert">
          <p style={{ margin: 0, color: 'var(--text)' }}>{t('recommend.error')}</p>
          {/* A server message (e.g. the daily quota) can say more than the
              generic line. */}
          {typeof error === 'string' && error !== t('recommend.error') && (
            <p style={{ margin: '8px 0 0', fontSize: 13, color: 'var(--text-muted)' }}>{error}</p>
          )}
          <button
            type="button"
            className="btn btn-primary btn-full"
            style={{ marginTop: 16 }}
            onClick={() => { setLoadFailed(false); setRetrying(true); load() }}
          >
            {t('common.tryAgain')}
          </button>
        </div>
      </div>
    </div>
  )

  // Also covers the moment before the saved profile has answered, which used
  // to render an empty screen.
  if (isLoading || retrying || !portfolio) return (
    <div className="page" style={{ alignItems: 'center', justifyContent: 'center', gap: 16 }}>
      <div className="light-loader" style={{ width: 24, height: 24 }} />
      <p style={{ fontSize: 14, color: 'var(--text-muted)' }}>{t('recommend.preparing')}</p>
    </div>
  )

  const selectedAlloc = portfolio.allocations?.find(a => a.ticker === selectedTicker)

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {/* Header */}
        <div>
          <h2 style={{ marginBottom: 6 }}>
            <span className="gradient-text">{t('recommend.title')}</span>
          </h2>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            {/* Band name from the server, same words as /profile. No band colour here:
                aggressive's --violet would sit next to the REIT slice's purple. */}
            <span className="badge badge-amber">
              {portfolio.metadata?.allocation_logic?.risk_band_label && `${portfolio.metadata.allocation_logic.risk_band_label} · `}
              {t('recommend.riskBadge', { score: portfolio.risk_score })}
            </span>
            <span className="badge" style={{ background: 'var(--bg-input)', color: 'var(--text-muted)', border: '1px solid var(--border)' }}>
              {/* The reader's whole budget; the note below says which part of it
                  this portfolio is. The badge showed the market part alone,
                  so a 400,000 budget read as "166,800 budget". */}
              {t('recommend.budgetBadge', { amount: money(portfolio.metadata?.plan?.total_budget ?? portfolio.budget ?? 0) })}
            </span>
            {portfolio.includes_reits && <span className="badge badge-green">{t('recommend.reitBadge')}</span>}
          </div>
          {/* A hybrid reader's portfolio is one part of a plan, and the page
              says which part — otherwise it reads as a second plan for the
              whole budget, which is what it used to be. */}
          {portfolio.metadata?.plan && (
            <p style={{ fontSize: 12.5, lineHeight: 1.6, marginTop: 10, color: 'var(--text-muted)' }}>
              {t(portfolio.metadata.plan.property_amount > 0 ? 'recommend.planPart' : 'recommend.planPartNoProperty', {
                market: money(portfolio.metadata.plan.market_amount),
                total: money(portfolio.metadata.plan.total_budget),
                reserve: money(portfolio.metadata.plan.reserve),
                property: money(portfolio.metadata.plan.property_amount),
                vehicle: t(`recommend.planVehicle.${portfolio.metadata.plan.property_vehicle}`),
              })}
            </p>
          )}
        </div>

        {/* ── Layer 1: YOUR PORTFOLIO — what you got and why (always visible) ── */}
        <PortfolioChart
          allocations={portfolio.allocations}
          selectedTicker={selectedTicker}
          onSliceClick={setSelectedTicker}
        />

        {selectedAlloc && (
          <AssetExplainer
            allocation={selectedAlloc}
            color={sliceColor(selectedAlloc, portfolio.allocations.findIndex(a => a.ticker === selectedTicker), portfolio.allocations)}
            onClose={() => setSelectedTicker(null)}
          />
        )}

        {/* The chart is the answer and occupied the top fifth; roughly
            1500px of expanded rationale followed at the same visual weight.
            The reasoning IS the app's honesty promise and stays one tap
            away — but a reader who has just been handed an allocation wants
            to see it first, not read the derivation before reaching it. */}
        <Section title={t('section.why')} subtitle={t('section.whySub')}
                 collapsible defaultOpen={false}>
          <AllocationRationale portfolio={portfolio} />
        </Section>

        {portfolio.plain_explanation && (
          <div className="card">
            <h3 style={{ marginBottom: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
              <Icon name="bulb" size={18} />
              {t('recommend.whyTitle')}
            </h3>
            <p style={{ fontSize: 'var(--t-small)', whiteSpace: 'pre-line', lineHeight: 1.7 }}>
              {portfolio.plain_explanation}
            </p>
          </div>
        )}

        {/* The whole-budget split (reserve → property → market) lives on Plan
            right beside the market allocation it feeds into, rather than
            cluttering Home. */}
        <BudgetSplit />

        {portfolio.includes_reits && <ReitCard explanation={portfolio.metadata?.reit_explanation} allocations={portfolio.allocations} />}

        {/* Right after the funds: the question a reader has on seeing fund
            names is "which companies are in these?" */}
        <StocksLink />

        {/* ONE band, not three stacked cards.
            Funds, gold and crypto each had their own card with its own
            collapse toggle, in a row, under no header — which is the pile
            this app spent a release removing from every other page. The
            band says what the three are for; a reader opens it once and
            reads whichever one they came with a question about.

            Collapsed by default: this is reference you consult while
            deciding, not something to meet while reading a price. */}
        {loadedFacts.length > 0 && (
          <Section
            title={t('section.whatYouHold')}
            subtitle={t('section.whatYouHoldSub')}
            collapsible
            defaultOpen={false}
            count={loadedFacts.length}
          >
            {loadedFacts.map(({ endpoint, icon, titleKey, subtitleKey }) => (
              <ReferenceFacts
                key={endpoint} data={facts[endpoint]} icon={icon}
                titleKey={titleKey} subtitleKey={subtitleKey}
              />
            ))}
          </Section>
        )}

        {/* ── Layer 2: SINA — test it against reality before risking money ── */}
        <Layer
          title={t('recommend.testLayerTitle')}
          hint={t('recommend.testLayerHint')}
          open={layer === 'test'}
          onToggle={() => setLayer(layer === 'test' ? null : 'test')}
        >
          <PracticeMode key={`practice-${market}`} allocations={portfolio.allocations} />
          <TimeMachine key={`tm-${market}`} allocations={portfolio.allocations} budget={portfolio.budget} />
          <FutureScenarios key={`fs-${market}`} allocations={portfolio.allocations} budget={portfolio.budget} />
          <GoalPlanner key={`goal-${market}`} />
          {/* The reader's total: the what-if rebuilds the plan, reserve and all. */}
          <WhatIfAssistant
            key={`wi-${market}`}
            riskScore={portfolio.risk_score}
            budget={portfolio.metadata?.plan?.total_budget ?? portfolio.budget}
            allocations={portfolio.allocations}
          />
        </Layer>

        {/* "How do I actually buy this?" — reference material, fine to fold away */}
        <Layer
          title={t('recommend.howtoLayerTitle')}
          hint={t('recommend.howtoLayerHint')}
          open={layer === 'howto'}
          onToggle={() => setLayer(layer === 'howto' ? null : 'howto')}
        >
          <BeginnerGuide />
          {/* The glossary lives beside the how-to, because "I don't know what
              that word means" and "I don't know how to do this" are the same
              moment for a beginner. */}
          <Glossary />
        </Layer>

        {/* The execution bridge is the page's primary action once someone has
            bought — it must never sit behind a collapsed section. */}
        <BoughtItBridge allocations={portfolio.allocations} budget={portfolio.budget} />

        <div className="disclaimer">
          <Icon name="warning" size={13} /> {t('recommend.disclaimer')}
        </div>

        {/* Nothing is saved here — the portfolio is recomputed from the profile
            on demand. Calling it "Kaydet" implied an action that never happened. */}
        <button type="button" className="btn btn-ghost btn-full" onClick={() => navigate('/dashboard')}>
          {t('recommend.backToDashboard')}
        </button>
      </div>
    </div>
  )
}
