import { useState } from 'react'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { Trans, useTranslation } from 'react-i18next'
import { signedPercent } from '../utils/format'

/**
 * Practice portfolio — follow the recommended portfolio with virtual money
 * on real market data, without risking real money. The heart of the
 * fearless start. The virtual sum and every value are in the reader's own
 * market currency (MarketPack.practice_budget; the server converts foreign
 * prices), so nothing here pins a currency.
 */
function moverLabel(ticker, allocations = []) {
  const name = allocations.find(a => a.ticker === ticker)?.name
  return name && name !== ticker ? `${name} (${ticker})` : ticker
}

export default function PracticeMode({ allocations }) {
  const { t } = useTranslation()
  const { money, pack } = useMarket()
  const [snapshot, setSnapshot] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function start() {
    setLoading(true)
    setError(null)
    try {
      const weights = Object.fromEntries(allocations.map(a => [a.ticker, a.weight]))
      const res = await api.post('/practice/snapshot', { weights })
      setSnapshot(res.data)
    } catch (err) {
      setError(extractErrorMessage(err, t('practice.error')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card" style={{ border: '1px dashed var(--accent)' }}>
      <h3 style={{ marginBottom: 4 }}>{t('practice.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('practice.subtitle', { amount: money(pack.practice_budget ?? 100000) })}
      </p>

      {!snapshot && (
        <button type="button" className="btn btn-primary btn-full" onClick={start} disabled={loading}>
          {loading ? <span className="spinner" style={{ width: 18, height: 18 }} /> : t('practice.start')}
        </button>
      )}

      {snapshot && (
        <div aria-live="polite">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            <div>
              <div style={{ fontSize: 12, color: 'var(--text-dim)' }}>{t('practice.virtualNow', { amount: money(snapshot?.virtual_budget ?? pack.practice_budget ?? 100000) })}</div>
              <div className="num" style={{ fontSize: 20, fontWeight: 700 }}>{money(snapshot.current_value)}</div>
            </div>
            <div>
              <div style={{ fontSize: 12, color: 'var(--text-dim)' }}>{t('practice.thisWeek')}</div>
              <div className="num" style={{
                fontSize: 20, fontWeight: 700,
                color: snapshot.weekly_change_pct >= 0 ? 'var(--green)' : 'var(--red)',
              }}>
                {snapshot.weekly_change_amount > 0 ? '+' : ''}{money(snapshot.weekly_change_amount)}
              </div>
            </div>
          </div>
          {snapshot.biggest_mover && (
            <p style={{ fontSize: 13, marginTop: 10, lineHeight: 1.6 }}>
              <Trans i18nKey="practice.mover"
                     values={{
                       // A beginner knows the fund by name, not by "IUSA.DE".
                       ticker: moverLabel(snapshot.biggest_mover.ticker, allocations),
                       pct: signedPercent(snapshot.biggest_mover.weekly_change_pct, { decimals: 1 }),
                     }}
                     components={[<strong key="a" />]} />
            </p>
          )}
          <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 6, lineHeight: 1.5 }}>
            {t('practice.honesty')}
          </p>
        </div>
      )}
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>}
    </div>
  )
}
