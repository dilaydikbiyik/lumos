import { useState } from 'react'
import api, { extractErrorMessage } from '../utils/api'
import IsikTut from './IsikTut'
import useMarket from '../hooks/useMarket'
import { Trans, useTranslation } from 'react-i18next'
import { signedPercent } from '../utils/format'

function BandRow({ label, tone, data, amount, real }) {
  const { fmt, money } = useMarket()
  const { t } = useTranslation()
  const colors = { bad: 'var(--red)', mid: 'var(--firefly)', good: 'var(--green)' }
  const gain = data.value - amount
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 0' }}>
      <span style={{ fontSize: 12, width: 76, color: 'var(--text-muted)' }}>{label}</span>
      <div style={{ flex: 1, height: 6, borderRadius: 3, background: 'var(--bg-input)', overflow: 'hidden' }}>
        <div style={{
          width: `${Math.min(Math.max((data.return_pct + 100) / 3, 4), 100)}%`,
          height: '100%', background: colors[tone], opacity: 0.75,
        }} />
      </div>
      <div style={{ textAlign: 'right', minWidth: 120 }}>
        <span className="num" style={{ fontSize: 14, fontWeight: 700, color: colors[tone] }}>{money(data.value)}</span>
        <span className="num" style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', display: 'block' }}>
          {gain >= 0 ? '+' : ''}{fmt(gain)} ({signedPercent(data.return_pct, { decimals: 1 })})
        </span>
        {/* After inflation — the number that says what the money buys. */}
        {real != null && (
          <span style={{ fontSize: 'var(--t-micro)', display: 'block', color: real < 0 ? 'var(--red)' : 'var(--text-muted)' }}>
            {t('scenarios.afterInflation', { pct: signedPercent(real, { decimals: 1 }) })}
          </span>
        )}
      </div>
    </div>
  )
}

/**
 * Future Scenarios — the honest version of "what happens to my money in
 * SPY over 5 years?". No forecasting: the distribution of every N-year
 * window in the asset's own history.
 */
const PORTFOLIO_OPTION = '__portfolio__'

export default function FutureScenarios({ allocations, budget }) {
  const { t } = useTranslation()
  const { money } = useMarket()
  const [ticker, setTicker] = useState(PORTFOLIO_OPTION)
  const [years, setYears] = useState(5)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function run() {
    setLoading(true)
    setError(null)
    try {
      const isPortfolio = ticker === PORTFOLIO_OPTION
      const res = isPortfolio
        ? await api.post('/planning/projection/portfolio', {
            weights: Object.fromEntries(allocations.map(a => [a.ticker, a.weight])),
            amount: budget, years,
          })
        : await api.post('/planning/projection/asset', { ticker, amount: budget, years })
      setResult({ ...res.data, isPortfolio })
    } catch (err) {
      setError(extractErrorMessage(err, t('scenarios.error')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>{t('scenarios.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        <Trans i18nKey="scenarios.subtitle" values={{ years }}
               components={[<IsikTut key="a" term="volatilite" />]} />
      </p>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
        <select className="input" style={{ flex: '1 1 100%' }} value={ticker}
                aria-label={t('scenarios.selectAsset')}
                onChange={e => { setTicker(e.target.value); setResult(null) }}>
          <option value={PORTFOLIO_OPTION}>{t('scenarios.wholePortfolio')}</option>
          {allocations?.map(a => (
            <option key={a.ticker} value={a.ticker}>{a.name} ({a.ticker})</option>
          ))}
        </select>
        <select className="input" style={{ flex: 1, minWidth: 0 }} value={years}
                aria-label={t('scenarios.selectYears')}
                onChange={e => { setYears(Number(e.target.value)); setResult(null) }}>
          {[1, 3, 5].map(y => <option key={y} value={y}>{t('timeMachine.years', { n: y })}</option>)}
        </select>
        <button type="button" className="btn btn-primary" style={{ flexShrink: 0 }} onClick={run} disabled={loading || !ticker}>
          {loading ? <span className="spinner" style={{ width: 16, height: 16 }} /> : t('scenarios.show')}
        </button>
      </div>

      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13 }}>{error}</p>}

      <div aria-live="polite">
        {result && !result.available && (
          <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>{result.reason}</p>
        )}

        {result?.available && (() => {
          const matched = allocations?.find(a => a.ticker === result.ticker)
          const targetLabel = result.isPortfolio
            ? t('scenarios.inWholePortfolio')
            : (matched?.name ? `${matched.name} (${result.ticker})` : result.ticker)
          return (
            <>
              <p style={{ fontSize: 13, marginBottom: 4 }}>
                <Trans i18nKey="scenarios.resultIntro"
                       values={{
                         amount: money(budget),
                         target: targetLabel,
                         years, history: result.history_years, windows: result.windows_analysed,
                       }}
                       components={[<strong key="a" />]} />
              </p>
              <BandRow label={t('scenarios.bad')}  tone="bad"  data={result.pessimistic} amount={budget} real={result.real_band?.pessimistic_pct} />
              <BandRow label={t('scenarios.typical')} tone="mid"  data={result.typical}     amount={budget} real={result.real_band?.typical_pct} />
              <BandRow label={t('scenarios.good')}   tone="good" data={result.optimistic}  amount={budget} real={result.real_band?.optimistic_pct} />
              <p style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 8, lineHeight: 1.5 }}>
                {result.honesty_note}
              </p>

              {/* What is going on right now, BESIDE the band and visually
                  separated from it. The bands are measured from history; this is
                  commentary, and the two must not read as one thing. */}
              {result.context && (
                <p style={{
                  fontSize: 12, lineHeight: 1.6, marginTop: 10, paddingTop: 10,
                  borderTop: '1px solid var(--border)', color: 'var(--text-muted)',
                }}>
                  <span style={{ color: 'var(--text-dim)' }}>{t('scenarios.rightNow')} </span>
                  {result.context}
                </p>
              )}
            </>
          )
        })()}
      </div>
    </div>
  )
}
