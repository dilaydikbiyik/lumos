import { useEffect, useCallback, useRef } from 'react'
import FireflyMark from '../components/FireflyMark'
import Icon from '../components/Icon'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '@clerk/clerk-react'
import AppHeader from '../components/AppHeader'
import PortfolioChart from '../components/PortfolioChart'
import DriftCard from '../components/DriftCard'
import NewsDigest from '../components/NewsDigest'
import GoalPlanner from '../components/GoalPlanner'
import PathInvitation from '../components/PathInvitation'
import BehaviorMirror from '../components/BehaviorMirror'
import Disclaimer from '../components/Disclaimer'
import Section from '../components/Section'
import StocksLink from '../components/StocksLink'
import InstallHint from '../components/InstallHint'
import PathSuggestion from '../components/PathSuggestion'
import BudgetSplit from '../components/BudgetSplit'
import DailyTip from '../components/DailyTip'
import HeadlineEducation from '../components/HeadlineEducation'
import ReadinessScore from '../components/ReadinessScore'
import usePortfolio from '../hooks/usePortfolio'
import useMarket from '../hooks/useMarket'
import api, { setAuthToken } from '../utils/api'
import { useState } from 'react'
import { Trans, useTranslation } from 'react-i18next'
import { percent } from '../utils/format'
import { holdingTypeColors } from '../utils/palette'

/** Progressive UI: minimal view for new users, deepens via "Show More" */
function ProgressiveDetails({ holdingsSummary, portfolio, market }) {
  const { t } = useTranslation()
  const [expanded, setExpanded] = useState(false)
  // No holdings → hide the details section
  const hasData = holdingsSummary?.total_current_value > 0 || portfolio
  if (!hasData) return null
  return (
    <>
      {!expanded ? (
        <button
          type="button"
          aria-expanded={false}
          onClick={() => setExpanded(true)}
          className="btn btn-ghost"
          style={{ width: '100%', fontSize: 13, border: '1px dashed var(--border)' }}
        >
          <Icon name="chart" size={14} /> {t('dashboard.showDetails')}
        </button>
      ) : (
        <>
          {/* The server's drift against the reader's real plan — the same card
              as on Holdings. A client-side target table used to stand here and
              disagreed with both the plan and that card (ui-audit 3.1). */}
          <DriftCard holdingsCount={Object.keys(holdingsSummary?.by_type || {}).length} />
          <GoalPlanner key={market} />
          <button
            type="button"
            aria-expanded={true}
            onClick={() => setExpanded(false)}
            className="btn btn-ghost"
            style={{ width: '100%', fontSize: 12, color: 'var(--text-dim)' }}
          >
            {t('dashboard.collapse')}
          </button>
        </>
      )}
    </>
  )
}


export default function DashboardPage() {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const { getToken } = useAuth()
  const { market, fmt, money, unit } = useMarket()
  const { portfolio, profile, isLoading, error, loadProfile, recommend } = usePortfolio()

  // Holdings summary — for the dashboard card
  const [holdingsSummary, setHoldingsSummary] = useState(null)

  const loadSummary = useCallback(async () => {
    try {
      setAuthToken(await getToken())
      const res = await api.get('/holdings/summary')
      setHoldingsSummary(res.data)
    } catch {
      // summary is not critical
    }
  }, [getToken])

  // The portfolio on this page comes from the copy saved on the device, and
  // it used to be the ONLY source: nothing here asked the server again. A
  // reader who changed market or language, or came back after the engine
  // changed, kept the portfolio of that earlier day — three Turkish-labelled
  // positions for a German reader whose current portfolio has six. When a
  // saved copy exists it is now refreshed in the background (the copy stays
  // on screen meanwhile, and the prose is cached server-side for the day).
  // Without one, nothing is built unasked: the "build" card stays.
  const hadSavedPortfolio = useRef(Boolean(portfolio))
  /* eslint-disable react-hooks/set-state-in-effect */
  useEffect(() => {
    loadProfile().then(p => {
      if (p && (hadSavedPortfolio.current || Boolean(portfolio))) {
        recommend(p.risk_score, p.answers?.budget || 100_000)
      }
    })
    loadSummary()
  // Re-runs on mount and whenever market or language changes so figures and
  // prose never stay pinned to the previous market/language.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loadProfile, loadSummary, market, i18n.language])
  /* eslint-enable react-hooks/set-state-in-effect */

  async function handleRerun() {
    if (profile) {
      await recommend(profile.risk_score, profile.answers?.budget || 100_000)
    }
  }

  if (isLoading) return (
    <div className="page" role="status" style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div className="light-loader" style={{ width: 20, height: 20 }} />
      <p style={{ marginTop: 16, fontSize: 13, color: 'var(--text-muted)' }}>{t('common.loading')}</p>
    </div>
  )

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>

        {/* ── Greeting header ── */}
        <div>
          <h2 style={{ marginBottom: 4 }}>
            <span className="gradient-text">{t('dashboard.title')}</span>
          </h2>
          <p style={{ fontSize: 13 }}>{t('dashboard.subtitle')}</p>
        </div>

        {/* The ONE thing to do, when there is nothing else to look at yet.
            It used to sit at the very bottom: a reader with no portfolio
            scrolled past the score, the tip, the summary, the news and the
            budget split — 2670px — to reach it. A page's primary action
            should not be the hardest thing on it to find. Once a portfolio
            exists this disappears and the snapshot takes over below. */}
        {profile && !portfolio && (
          <div className="card" style={{ textAlign: 'center', padding: '28px 24px' }}>
            <FireflyMark size={40} style={{ display: 'block', margin: '0 auto 10px', filter: 'drop-shadow(0 0 8px rgba(245,165,36,0.3))' }} />
            <p style={{ fontSize: 14, marginBottom: 6 }}>{t('dashboard.profileReadyTitle')}</p>
            <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 18 }}>{t('dashboard.profileReadyBody')}</p>
            {/* A failed build used to drop the reader back on this card with
                no word (ui-audit 3.2); the button below is the retry. */}
            {error && (
              <p role="alert" style={{ fontSize: 13, color: 'var(--red)', marginBottom: 14 }}>{error}</p>
            )}
            <button type="button" className="btn btn-primary" onClick={handleRerun}>
              {t('dashboard.buildPortfolio')}
            </button>
          </div>
        )}

        {/* Above everything, and only ever on the first screen. The ask is
            "let us reach you when the market drops", so it has to arrive
            before the reader has gone looking for anything else — and it
            renders nothing at all once the app is installed or the hint has
            been dismissed, which is the usual case after one visit. */}
        <InstallHint />

        {/* ── Courage Score — the visible face of the vision ── */}
        <ReadinessScore />

        {/* ── Daily tip ──
            Held back until the wealth summary has arrived. It renders with no
            network of its own, so showing it first left the dashboard as a
            lone tip card for seconds — a tester read that as stray metadata.
            A tip is secondary content; it should never be the whole page. */}
        {holdingsSummary && <DailyTip />}

        {/* ── Summary card ── */}
        {holdingsSummary && (
          <div className="card" style={{
            background: 'linear-gradient(135deg, var(--bg-card) 0%, var(--bg-card-2) 100%)',
            border: '1px solid rgba(245,165,36,0.2)',
            boxShadow: '0 4px 24px rgba(245,165,36,0.08)',
          }}>
            <p style={{ fontSize: 11, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--firefly)', fontWeight: 700, marginBottom: 14 }}>
              {t('dashboard.wealthSummary')}
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div>
                <div className="num-label">{t('holdings.totalValue')}</div>
                <div className="num-hero" style={{ color: 'var(--firefly)' }}>
                  {fmt(holdingsSummary.total_current_value)} <span style={{ fontSize: 13, fontWeight: 500 }}>{unit}</span>
                </div>
                {holdingsSummary.total_purchase_amount > 0 && (
                  <div style={{ fontSize: 11, color: 'var(--text-dim)', marginTop: 3 }}>
                    {t('holdings.purchase')}: {money(holdingsSummary.total_purchase_amount)}
                  </div>
                )}
              </div>
              <div>
                <div className="num-label">{t('holdings.remainingBudget')}</div>
                <div className="num-hero" style={{
                  color: holdingsSummary.remaining_budget > 0 ? 'var(--green)' : 'var(--text-muted)',
                }}>
                  {holdingsSummary.remaining_budget != null
                    ? <>{fmt(holdingsSummary.remaining_budget)} <span style={{ fontSize: 13, fontWeight: 500 }}>{unit}</span></>
                    : '—'
                  }
                </div>
                {holdingsSummary.cash_erosion?.erosion_amount > 0 && holdingsSummary.remaining_budget > 0 && (
                  <div style={{ fontSize: 'var(--t-micro)', color: 'var(--amber)', marginTop: 3 }}>
                    ↓ {t('dashboard.erodingPerMonth', { amount: money(holdingsSummary.cash_erosion.erosion_amount) })}
                  </div>
                )}
              </div>
            </div>

            {/* Monthly plan tracker — for users whose quiz answer was "regularly, every month" */}
            {holdingsSummary.monthly_contribution > 0 && (
              <div style={{
                marginTop: 14, padding: '10px 12px', borderRadius: 'var(--radius-xs)',
                background: 'var(--bg-input)', border: '1px solid var(--border)',
                fontSize: 12.5, lineHeight: 1.6,
              }}>
                {(() => {
                  const plan = holdingsSummary.monthly_contribution
                  const done = holdingsSummary.invested_this_month || 0
                  const left = Math.max(plan - done, 0)
                  return done >= plan
                    ? <Trans i18nKey="dashboard.planDone"
                             values={{ plan: money(plan), done: money(done) }}
                             components={[<strong key="a" />, <strong key="b" />]} />
                    : <Trans i18nKey="dashboard.planRemaining"
                             values={{ plan: money(plan), done: money(done), left: money(left) }}
                             components={[<strong key="a" />, <strong key="b" />, <strong key="c" />]} />
                })()}
              </div>
            )}

            {/* Per-type allocation mini bar */}
            {holdingsSummary.by_type && Object.keys(holdingsSummary.by_type).length > 0 && (() => {
              const typeColors = holdingTypeColors(Object.keys(holdingsSummary.by_type))
              return (
              <div style={{ marginTop: 16 }}>
                <div style={{ display: 'flex', gap: 4, height: 6, borderRadius: 6, overflow: 'hidden', marginBottom: 8 }}>
                  {Object.entries(holdingsSummary.by_type).map(([type, val]) => {
                    const pct = holdingsSummary.total_current_value > 0
                      ? (Number(val) / holdingsSummary.total_current_value) * 100
                      : 0
                    return (
                      <div key={type} style={{
                        width: `${pct}%`, background: typeColors[type],
                        borderRadius: 3, minWidth: pct > 0 ? 4 : 0,
                        transition: 'width 0.6s ease',
                      }} title={`${type}: ${percent(pct)}`} />
                    )
                  })}
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px 12px' }}>
                  {Object.entries(holdingsSummary.by_type).map(([type, val]) => {
                    const pct = holdingsSummary.total_current_value > 0
                      ? Math.round((Number(val) / holdingsSummary.total_current_value) * 100)
                      : 0
                    return (
                      <span key={type} style={{ fontSize: 11, color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: 4 }}>
                        <span style={{ width: 7, height: 7, borderRadius: '50%', background: typeColors[type], display: 'inline-block' }} />
                        {t('holdings.types.' + type, { defaultValue: type })} {percent(pct)}
                      </span>
                    )
                  })}
                </div>
              </div>
              )
            })()}

            <button
              type="button"
              className="btn btn-ghost"
              style={{ width: '100%', marginTop: 14, fontSize: 13 }}
              onClick={() => navigate('/holdings')}
            >
              {t('dashboard.manageAssets')}
            </button>
          </div>
        )}

        {/* Two bands, because this was eleven cards in one flat column on
            the first screen a user sees — the pile Section.jsx was written
            to remove from every other page, still here because the
            dashboard was never revisited. A header is enough: per that
            file, "piled up" is the absence of ranking, not the volume.

            NEITHER band is collapsed, and that is deliberate. The planning
            cards below carry a warning from earlier work: they were kept
            out of the details drawer precisely because it is collapsed by
            default and hidden until the user owns a holding, so a new
            account — exactly who this app is for — would never have seen
            them. Giving them a header must not quietly undo that. */}
        <Section title={t('section.whatsHappening')}
                 subtitle={t('section.whatsHappeningSub')}>
          <NewsDigest />
          <HeadlineEducation />
          <StocksLink />
        </Section>

        {/* Each card hides itself when it has nothing to say, so this band
            can be empty — which is why its header lives with the cards
            rather than above the whole region. */}
        <Section title={t('section.yourNextMove')}
                 subtitle={t('section.yourNextMoveSub')}>
          <PathSuggestion />
          <BudgetSplit />
          <PathInvitation />
          <BehaviorMirror />
        </Section>

        {/* ── Progressive details toggle ── */}
        <ProgressiveDetails holdingsSummary={holdingsSummary} portfolio={portfolio} market={market} />

        {/* The budget split divides somebody's actual money. */}
        <Disclaimer />

        {/* ── Risk profile / portfolio ── */}
        {!profile ? (
          <div className="card" style={{ textAlign: 'center', padding: '40px 24px', position: 'relative', overflow: 'hidden' }}>
            {/* Firefly glow effect */}
            <div style={{
              position: 'absolute', top: '50%', left: '50%',
              width: 120, height: 120, borderRadius: '50%',
              background: 'radial-gradient(circle, rgba(245,165,36,0.12) 0%, transparent 70%)',
              transform: 'translate(-50%, -50%)',
              animation: 'pulse 3s ease-in-out infinite',
            }} />
            <div style={{ position: 'relative', zIndex: 1 }}>
              <FireflyMark size={48} style={{ display: 'block', margin: '0 auto 12px', filter: 'drop-shadow(0 0 12px rgba(245,165,36,0.4))' }} />
              <p style={{ fontSize: 15, fontWeight: 600, marginBottom: 6 }}>{t('dashboard.journeyTitle')}</p>
              <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 20 }}>
                {t('dashboard.journeyBody')}
              </p>
              <button type="button" className="btn btn-primary btn-full" onClick={() => navigate('/profile')}>
                {t('dashboard.journeyCta')}
              </button>
            </div>
          </div>
        ) : (
          <>
            {/* Profile card */}
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <div>
                  <h3>{t('dashboard.riskProfile')}</h3>
                  <p style={{ fontSize: 12, marginTop: 2 }}>{profile.label}</p>
                </div>
                <span className="badge badge-amber">{profile.risk_score}/10</span>
              </div>
              <div style={{ display: 'flex', gap: 10 }}>
                <button type="button" className="btn btn-ghost" style={{ flex: 1, fontSize: 13 }} onClick={handleRerun}>
                  {t('dashboard.refresh')}
                </button>
                <button type="button" className="btn btn-ghost" style={{ flex: 1, fontSize: 13 }} onClick={() => navigate('/profile')}>
                  {t('dashboard.editProfile')}
                </button>
              </div>
            </div>

            {/* Portfolio snapshot. The empty state moved to the top of the
                page, where an action a reader has not taken yet belongs. */}
            {portfolio && <PortfolioChart allocations={portfolio.allocations} />}
          </>
        )}
      </div>
    </div>
  )
}
