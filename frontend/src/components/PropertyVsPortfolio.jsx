import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import Icon from './Icon'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { percent, signedPercent } from '../utils/format'
import { parseAmount } from '../utils/number'

/**
 * "A 500,000 plot, or a 500,000 portfolio?"
 *
 * The question the hybrid path exists to answer. Both sides are BACKWARD
 * looking — the region's own price index against a real backtest of the
 * reader's own allocation — because a forecast comparison is two guesses
 * dressed as an answer, and the side with the friendlier assumptions always
 * wins one of those.
 *
 * The cost lines are shown rather than folded into the total. Property pays
 * transfer tax, commission and upkeep that a portfolio does not, and a
 * reader who cannot see which costs were charged to which side has no reason
 * to believe the totals.
 *
 * The yield strip underneath answers a DIFFERENT question — income, not
 * growth — and is kept visually separate for that reason. Conflating the two
 * is how people come to believe rent is free money. The rent figure is net
 * of upkeep, because the gross one is what agents quote.
 */
export default function PropertyVsPortfolio({ regions = [] }) {
  const { t, i18n } = useTranslation()
  const { market, money, pack } = useMarket()
  const [region, setRegion] = useState('')
  const [amount, setAmount] = useState('')
  const [period, setPeriod] = useState('5y')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [yields, setYields] = useState(null)

  // Income yields depend only on the reader's market, not on what they type,
  // so they are fetched once per market/language. A failure here is silent on
  // purpose: the growth comparison is the feature, and losing a supporting
  // strip is not worth an error message over it.
  useEffect(() => {
    let cancelled = false
    api.get('/planning/yield-comparison')
      .then(res => { if (!cancelled) setYields(res.data) })
      .catch(() => { if (!cancelled) setYields(null) })
    return () => { cancelled = true }
  }, [market, i18n.language])

  async function run(e) {
    e.preventDefault()
    if (loading) return
    // In the market's notation: stripping every non-digit read "250.000,50"
    // as 25,000,050 — a hundred times the amount.
    const value = parseAmount(amount, pack.locale)
    if (!region || !(value > 0)) {
      setError(t('common.error'))
      return
    }
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const { data } = await api.get('/planning/property-vs-portfolio', {
        params: { region, amount: value, period },
      })
      if (data.available === false) setError(data.reason)
      else setResult(data)
    } catch (err) {
      setError(extractErrorMessage(err, t('common.error')))
    } finally {
      setLoading(false)
    }
  }

  const winner = result
    && (result.property.real_return_pct >= result.portfolio.real_return_pct
      ? 'property' : 'portfolio')

  return (
    <div className="card">
      <h3 style={{ margin: '0 0 4px', fontSize: '1rem' }}>{t('vsCompare.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 0 }}>{t('vsCompare.subtitle')}</p>

            {/* Fields carry `className="input"` and the form is a column with the
          same gap as the rent-vs-buy card above. Written without them, these
          inputs inherited no styling at all and the card read as a different
          app sitting under the first one. */}
      <form onSubmit={run} style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 12 }}>
        <select
          className="input"
          value={region}
          onChange={e => setRegion(e.target.value)}
          aria-label={t(`area.${pack?.area_kind || 'region'}`, {
            defaultValue: t('vsCompare.area'),
          })}
        >
          <option value="">{t('vsCompare.pickArea')}</option>
          {regions.map(r => (
            <option key={r.code} value={r.code}>{r.name}</option>
          ))}
        </select>

        <input
          className="input"
          type="text"
          value={amount}
          onChange={e => setAmount(e.target.value)}
          inputMode="decimal"
          placeholder={t('vsCompare.amountPlaceholder')}
          aria-label={t('vsCompare.amountPlaceholder')}
        />

        <div style={{ display: 'flex', gap: 6 }}>
          {['1y', '3y', '5y'].map(p => (
            <button
              key={p}
              type="button"
              onClick={() => setPeriod(p)}
              className="btn btn-ghost"
              aria-pressed={period === p}
              style={{
                flex: 1, fontSize: 12,
                borderColor: period === p ? 'var(--firefly)' : 'var(--border)',
              }}
            >
              {t(`vsCompare.periods.${p}`)}
            </button>
          ))}
        </div>

        <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
          {loading ? <span className="spinner" style={{ width: 18, height: 18 }} /> : t('vsCompare.run')}
        </button>
      </form>

      {error && (
        <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>
      )}

      <div aria-live="polite">
        {result && (
          <div style={{ marginTop: 14 }}>
            {[
              { key: 'property', data: result.property, icon: 'home' },
              { key: 'portfolio', data: result.portfolio, icon: 'trendUp' },
            ].map(({ key, data, icon }) => (
              <div key={key} style={{
                padding: '10px 12px', borderRadius: 10, marginBottom: 8,
                border: `1px solid ${winner === key ? 'var(--firefly)' : 'var(--border)'}`,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
                  <strong style={{ fontSize: 14, display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                    <Icon name={icon} size={15} /> {t(`vsCompare.${key}`)}
                  </strong>
                  <span className="num" style={{ fontSize: 14, fontWeight: 600 }}>{money(data.real_value)}</span>
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>
                  {t('vsCompare.realReturn', { pct: signedPercent(data.real_return_pct, { decimals: 1 }) })}
                  {' · '}
                  {t('vsCompare.nominal', { value: money(data.value) })}
                </div>
              </div>
            ))}

            {/* The costs only one side pays, itemised rather than buried. */}
            <ul style={{ margin: '10px 0 0', paddingLeft: 18, fontSize: 12, lineHeight: 1.7, color: 'var(--text-muted)' }}>
              <li>{t('vsCompare.entryCosts', { value: money(result.property.entry_costs) })}</li>
              <li>{t('vsCompare.upkeep', { value: money(result.property.upkeep_paid) })}</li>
              <li>{t('vsCompare.rent', { value: money(result.property.rent_received) })}</li>
              <li>{t('vsCompare.inflation', { pct: result.inflation_pct, years: result.years })}</li>
            </ul>

            <p style={{ fontSize: 11.5, color: 'var(--text-dim)', marginTop: 10 }}>{result.note}</p>
          </div>
        )}
      </div>

      {yields && (
        <div style={{
          marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--border)',
        }}>
          <h4 style={{ fontSize: 13, margin: '0 0 6px' }}>{t('vsCompare.yieldTitle')}</h4>
          <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, fontSize: 12.5 }}>
            <span style={{ color: 'var(--text-muted)' }}>{t('vsCompare.grossRent')}</span>
            <span className="num">{percent(yields.gross_rental_yield_pct, { decimals: 1 })}</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, fontSize: 12.5, marginTop: 2 }}>
            <span style={{ color: 'var(--text-muted)' }}>{t('vsCompare.upkeepCost')}</span>
            <span className="num">−{percent(yields.annual_upkeep_pct, { decimals: 1 })}</span>
          </div>
          <div style={{
            display: 'flex', justifyContent: 'space-between', gap: 8,
            fontSize: 13, marginTop: 4, paddingTop: 4,
            borderTop: '1px solid var(--border)', fontWeight: 600,
          }}>
            <span>{t('vsCompare.netRent')}</span>
            <span className="num">{percent(yields.net_rental_yield_pct, { decimals: 1 })}</span>
          </div>
          {yields.dividend_yield_pct != null && (
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, fontSize: 12.5, marginTop: 4 }}>
              <span style={{ color: 'var(--text-muted)' }}>{t('vsCompare.dividendYield')}</span>
              <span className="num">{percent(yields.dividend_yield_pct, { decimals: 1 })}</span>
            </div>
          )}
          <p style={{ fontSize: 11.5, color: 'var(--text-dim)', marginTop: 8, lineHeight: 1.6 }}>
            {yields.note}
          </p>
        </div>
      )}
    </div>
  )
}
