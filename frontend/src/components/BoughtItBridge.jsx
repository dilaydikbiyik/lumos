import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '@clerk/clerk-react'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { readJSON, userKey } from '../utils/storage'
import { useTranslation } from 'react-i18next'
import { localToday } from '../utils/date'

// portfolio category -> holding asset type
const CATEGORY_TO_TYPE = {
  // 'bond' was missing, so every bond position the bridge recorded landed in
  // 'other' — a type the valuation layer does not price, leaving it frozen at
  // its purchase amount forever.
  stocks: 'stock', reit: 'etf', fund: 'fund', gold: 'gold',
  bond: 'etf',
  // The portfolio's "cash" position is a FUND (a T-bill or overnight-rate
  // fund), not money in an account. Recorded as plain cash with no ticker it
  // was frozen at its purchase amount, counted as idle cash "eroding" at the
  // inflation rate, and — for a Turkish reader, whose cash fund is in
  // dollars — shown as lira that never moved. It is tracked like what it is.
  cash: 'fund',
}

/**
 * "I bought it" bridge — the last link of our execution model: the user
 * buys at their own broker, then records the portfolio into holdings here
 * with one tap.
 */
export default function BoughtItBridge({ allocations, budget }) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { money, pack } = useMarket()
  const { userId } = useAuth()
  const [saving, setSaving] = useState(false)
  const [addingMore, setAddingMore] = useState(false)
  const [error, setError] = useState(null)

  const isRecorded = holdings =>
    Array.isArray(holdings) && allocations.some(a => {
      const owned = new Set(holdings.map(h => h.ticker || h.name).filter(Boolean))
      return owned.has(a.ticker) || owned.has(a.name)
    })

  // Start from the holdings snapshot the app already has, so a portfolio that
  // is clearly recorded never flashes the "Aldım" button first. null = we
  // genuinely don't know yet, and offering the button in that state could
  // invite a duplicate transfer — so we show neither until we do.
  const [alreadyRecorded, setAlreadyRecorded] = useState(() => {
    const cached = readJSON(userKey(`holdings-${pack.code}`, userId))
    return cached ? isRecorded(cached.holdings) : null
  })

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      try {
        const res = await api.get('/holdings')
        if (!cancelled) setAlreadyRecorded(isRecorded(res.data))
      } catch {
        // Network is down: fall back to "not recorded" so the user is never
        // stuck with no way forward — the backend still de-duplicates.
        if (!cancelled) setAlreadyRecorded(prev => (prev === null ? false : prev))
      }
    })()
    return () => { cancelled = true }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [allocations, userId])

  const saved = useRef(new Set())
  useEffect(() => {
    saved.current = new Set()
  }, [allocations, budget])

  async function transfer() {
    setSaving(true)
    setError(null)
    try {
      for (const a of allocations) {
        const amount = Math.round(a.weight * budget)
        if (amount <= 0) continue
        // A retry after a failure part-way must not record the first ones
        // twice: each saved allocation is remembered for this transfer.
        if (saved.current.has(a.ticker)) continue
        const type = CATEGORY_TO_TYPE[a.category] || 'other'
        const body = {
          asset_type: type,
          name: a.name,
          ticker: a.ticker,
          purchase_amount: amount,
          // purchase date = today → live price tracking kicks in automatically
          purchase_date: localToday(),
        }
        await api.post('/holdings', body)
        saved.current.add(a.ticker)
      }
      navigate('/holdings')
    } catch (err) {
      setError(extractErrorMessage(err, t('bridge.transferError')))
      setSaving(false)
    }
  }

  if (alreadyRecorded === null) {
    return (
      <div className="card" role="status">
        <p style={{ fontSize: 'var(--t-small)', color: 'var(--text-dim)' }}>{t('bridge.checking')}</p>
      </div>
    )
  }

  if (alreadyRecorded && !addingMore) {
    return (
      <div className="card">
        <h3 style={{ marginBottom: 4 }}>{t('bridge.recordedTitle')}</h3>
        <p style={{ fontSize: 'var(--t-small)', color: 'var(--text-muted)', marginBottom: 12 }}>
          {t('bridge.recordedBody')}
        </p>
        <button type="button" className="btn btn-ghost btn-full" onClick={() => navigate('/holdings')}>
          {t('bridge.goHoldings')}
        </button>
        {/* Regular investors buy the same mix again every month; "already
            recorded" must inform, never block. */}
        <button
          type="button"
          className="btn btn-ghost btn-full"
          style={{ marginTop: 8, fontSize: 'var(--t-micro)', color: 'var(--text-dim)', minHeight: 'var(--touch-target)' }}
          onClick={() => setAddingMore(true)}
        >
          {t('bridge.addAnother')}
        </button>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>
        {addingMore ? t('bridge.newPurchaseTitle') : t('bridge.boughtTitle')}
      </h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('bridge.body')}
      </p>
      <button type="button" className="btn btn-primary btn-full" onClick={transfer} disabled={saving}>
        {saving
          ? <span className="spinner" style={{ width: 18, height: 18 }} />
          : t('bridge.recordCta', { amount: money(budget) })}
      </button>
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>}
    </div>
  )
}
