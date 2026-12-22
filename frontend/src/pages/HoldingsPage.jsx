import { useEffect, useRef, useState, useCallback } from 'react'
import FireflyMark from '../components/FireflyMark'
import Icon from '../components/Icon'
import Section from '../components/Section'
import Disclaimer from '../components/Disclaimer'
import { useLocation, useNavigate } from 'react-router-dom'
import AppHeader from '../components/AppHeader'
import CurrencyExposure from '../components/CurrencyExposure'
import FirstPurchaseEducation from '../components/FirstPurchaseEducation'
import PortfolioValueChart from '../components/PortfolioValueChart'
import DriftCard from '../components/DriftCard'
import { useAuth } from '@clerk/clerk-react'
import api, { extractErrorMessage, setAuthToken } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { readJSON, writeJSON, userKey } from '../utils/storage'
import { Trans, useTranslation } from 'react-i18next'
import { percent } from '../utils/format'
import { localToday } from '../utils/date'
import { parseAmount } from '../utils/number'
import { withAlpha } from '../utils/palette'

const TYPE_KEYS = ['stock', 'fund', 'etf', 'real_estate', 'land', 'vehicle', 'gold', 'crypto', 'cash', 'other']
const OFF_EXCHANGE = ['real_estate', 'land', 'vehicle', 'cash', 'other']
// Held as often off an exchange as on one: physical gold, a bank gold account,
// coins in a wallet. A symbol is optional for these; without one, the value
// the reader states is what the holding is worth. Mirrors the backend's
// VALUE_INSTEAD_OF_TICKER, so the form never offers a path the API refuses.
const VALUE_INSTEAD_OF_TICKER = ['gold', 'crypto']

const EMPTY_FORM = {
  asset_type: 'stock', name: '', ticker: '', quantity: '',
  purchase_amount: '', manual_current_value: '', note: '', emotion_tag: '',
}

// One-tap emotion tag — data source for the behaviour coach, fully optional.
// '' maps to the prompt label; the rest carry their own locale keys.
const EMOTION_VALUES = ['', 'plan', 'fomo', 'tuyo', 'panik']

// A visible label above every field. Placeholders alone vanished once a field
// was filled, so "what I paid" and "what it is worth" — two number fields one
// under the other — could not be told apart, and a listing hand-off opened
// the form already full of unlabelled numbers.
const FIELD = { display: 'flex', flexDirection: 'column', gap: 4, fontSize: 12.5, color: 'var(--text-muted)' }

export default function HoldingsPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { getToken, userId } = useAuth()
  // The example ticker and asset are facts about the MARKET, not the
  // language: a Turkish reader in the US market was being shown THYAO.IS.
  const { money, pack, unit } = useMarket()
  // Per market: after a switch the snapshot is in the old currency, and it
  // was painted under the new one until the (possibly cold) fetch returned.
  const cacheKey = userKey(`holdings-${pack.code}`, userId)
  // Hydrate instantly from the last snapshot so returning users never see a
  // blank/jank frame; the network refresh below replaces it in the background.
  const cached = readJSON(cacheKey)
  const [holdings, setHoldings] = useState(cached?.holdings ?? [])
  const [summary, setSummary] = useState(cached?.summary ?? null)
  const [health, setHealth] = useState(cached?.health ?? null)
  const [profile, setProfile] = useState(cached?.profile ?? null)
  // A listing the reader just evaluated can hand its details straight over,
  // so "I bought it" does not mean retyping the area, the size and the price
  // they were looking at a second ago. Router state, not a query string: a
  // purchase amount does not belong in a URL or a browser history entry.
  const prefill = useLocation().state?.prefillHolding
  const [form, setForm] = useState(() => ({ ...EMPTY_FORM, ...(prefill || {}) }))
  // idle | loading | found | notfound — drives the symbol field's own feedback
  const [lookup, setLookup] = useState({ state: 'idle', data: null })
  const [showForm, setShowForm] = useState(!!prefill)
  const [firstOfType, setFirstOfType] = useState(null)
  const [error, setError] = useState(null)
  const [loadFailed, setLoadFailed] = useState(false)
  // "Empty portfolio" and "still fetching" must never look the same
  const [loaded, setLoaded] = useState(!!cached)
  const [deletingId, setDeletingId] = useState(null)
  const lookupSeq = useRef(0)
  const refreshSeq = useRef(0)

  const refresh = useCallback(async () => {
    const seq = ++refreshSeq.current
    setAuthToken(await getToken())
    const [h, s, hs, p] = await Promise.all([
      api.get('/holdings'), api.get('/holdings/summary'), api.get('/holdings/health'),
      api.get('/profile').catch(() => ({ data: null })),
    ])
    if (seq !== refreshSeq.current) return
    setHoldings(h.data)
    setSummary(s.data)
    setHealth(hs.data)
    setProfile(p.data)
    setLoaded(true)
    setLoadFailed(false)
    writeJSON(cacheKey, {
      holdings: h.data, summary: s.data, health: hs.data, profile: p.data,
    })
  }, [getToken, cacheKey])

  useEffect(() => {
    let cancelled = false
    async function load() {
      try {
        await refresh()
      } catch {
        if (!cancelled) {
          setLoaded(true)
          setLoadFailed(true)
          setError(t('holdings.loadError'))
        }
      }
    }
    load()
    return () => { cancelled = true }
    // `t` changes only when the language does, and the backend returns
    // localized advice — reloading then is what we want.
  }, [refresh, t])

  // Typing a symbol should not also mean typing its name and hunting for its
  // price. Looking it up fills both AND validates the symbol: one that fails
  // to resolve would otherwise be saved and silently never track live.
  async function lookupTicker() {
    const symbol = form.ticker.trim()
    if (!symbol || lookup.state === 'loading') return
    const seq = ++lookupSeq.current
    setLookup({ state: 'loading', data: null })
    try {
      const res = await api.get('/holdings/lookup', { params: { ticker: symbol } })
      if (seq !== lookupSeq.current) return
      setLookup({ state: 'found', data: res.data })
      setForm(f => {
        const qty = parseAmount(f.quantity, pack.locale)
        const unitPrice = res.data.price_in_user_currency
        const autoAmount =
          !f.purchase_amount.trim() && unitPrice != null && Number.isFinite(qty) && qty > 0
            ? new Intl.NumberFormat(pack.locale, { useGrouping: false, maximumFractionDigits: 2 }).format(unitPrice * qty)
            : f.purchase_amount
        return {
          ...f,
          ticker: res.data.ticker,
          // Never overwrite a name the user chose to write themselves — and
          // never invent one: the exchange sometimes returns a price with no
          // name, in which case the field stays theirs to fill.
          name: f.name.trim() || res.data.name || '',
          purchase_amount: autoAmount,
        }
      })
    } catch {
      if (seq !== lookupSeq.current) return
      setLookup({ state: 'notfound', data: null })
    }
  }

  // Quantity × price — the number a user actually knows ("I bought 10 shares")
  // turned into the number the form needs. Deliberately the price in the
  // USER's currency: multiplying by the quoted price filled a lira-labelled
  // field with dollars, storing an amount ~48x wrong.
  const lookedUpPrice = lookup.state === 'found'
    ? lookup.data.price_in_user_currency
    : null
  const parsedQty = parseAmount(form.quantity, pack.locale)
  const computedAmount = lookedUpPrice && parsedQty > 0
    ? lookedUpPrice * parsedQty
    : null

  const [submitting, setSubmitting] = useState(false)
  async function addHolding(e) {
    e.preventDefault()
    // One holding per tap: a double tap during a cold start posted twice.
    if (submitting) return
    const parsedAmount = parseAmount(form.purchase_amount, pack.locale)
    if (!Number.isFinite(parsedAmount) || parsedAmount <= 0) {
      setError(t('holdings.addError'))
      return
    }
    const parsedCurrent = form.manual_current_value
      ? parseAmount(form.manual_current_value, pack.locale)
      : null
    if (form.manual_current_value && (!Number.isFinite(parsedCurrent) || parsedCurrent <= 0)) {
      setError(t('holdings.addError'))
      return
    }
    setSubmitting(true)
    setError(null)
    try {
      const body = {
        asset_type: form.asset_type,
        name: form.name.trim(),
        purchase_amount: parsedAmount,
      }
      if (needsTicker && form.ticker.trim()) body.ticker = form.ticker.trim().toUpperCase()
      // Quantity unlocks live tracking, so keep it when the user gave one.
      if (needsTicker && Number.isFinite(parsedQty) && parsedQty > 0) body.quantity = parsedQty
      if (parsedCurrent != null) body.manual_current_value = parsedCurrent
      if (form.note) body.note = form.note
      if (form.emotion_tag) body.emotion_tag = form.emotion_tag
      await api.post('/holdings', body)
      // First time this reader has held this KIND of thing? Offer the
      // explainer now. The same words before anyone has bought anything are
      // one more thing to read; the moment money has actually moved, "what
      // have I just done" is a live question.
      if (!holdings.some(h => h.asset_type === body.asset_type)) {
        setFirstOfType(body.asset_type)
      }
      setForm(EMPTY_FORM)
      setLookup({ state: 'idle', data: null })
      setShowForm(false)
      await refresh()
    } catch (err) {
      setError(extractErrorMessage(err, t('holdings.addError')))
    } finally {
      setSubmitting(false)
    }
  }

  /**
   * Deleting a holding asks once first.
   *
   * It used to delete on a single tap, with no confirmation and nothing to
   * undo it with — and that tap target sits at the right edge of every row,
   * in the same column as the floating chat and panic buttons, so a mis-tap
   * was both easy and permanent. The app already knows destructive actions
   * need friction: closing an account makes you type a word. One holding
   * does not need that much, but it does need more than nothing.
   *
   * The confirm times out rather than latching, so a row left armed by a
   * stray tap does not stay dangerous while the reader scrolls on.
   */
  const [confirmingId, setConfirmingId] = useState(null)
  const confirmTimer = useRef(null)

  function askRemove(id) {
    clearTimeout(confirmTimer.current)
    setConfirmingId(id)
    confirmTimer.current = setTimeout(() => setConfirmingId(null), 4000)
  }

  async function remove(id) {
    if (deletingId === id) return
    clearTimeout(confirmTimer.current)
    setConfirmingId(null)
    setDeletingId(id)
    setError(null)
    try {
      await api.delete(`/holdings/${id}`)
      await refresh()
    } catch (err) {
      setError(extractErrorMessage(err, t('holdings.loadError')))
    } finally {
      setDeletingId(curr => (curr === id ? null : curr))
    }
  }

  useEffect(() => () => clearTimeout(confirmTimer.current), [])

  const needsTicker = !OFF_EXCHANGE.includes(form.asset_type)
  const tickerOptional = VALUE_INSTEAD_OF_TICKER.includes(form.asset_type)
  // No symbol on gold or crypto means the stated value IS the valuation, so
  // it stops being optional — otherwise the holding would sit at its
  // purchase price forever and read as a measurement.
  const valueRequired = tickerOptional && !form.ticker.trim()
  const isVehicle = form.asset_type === 'vehicle'

  // money() rounds to whole units, right for totals and wrong for a unit
  // price ($12.34 is not $12). Same conventions otherwise: market locale, and
  // "TL" after the number for lira. A code Intl does not know falls back to
  // the bare number and the code rather than breaking the form.
  const exact = (n, currency = pack.currency) => {
    const num = new Intl.NumberFormat(pack.locale, { maximumFractionDigits: 2 })
    if (!currency) return num.format(n)
    if (currency === 'TRY') return `${num.format(n)} TL`
    try {
      return new Intl.NumberFormat(pack.locale, {
        style: 'currency', currency, maximumFractionDigits: 2,
      }).format(n)
    } catch {
      return `${num.format(n)} ${currency}`
    }
  }

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        <div>
          <h2>{t('holdings.title')}</h2>
          <p style={{ fontSize: 13, marginTop: 4 }}>{t('holdings.subtitle')}</p>
        </div>

        {/* Wealth summary */}
        {summary && (
          <div className="card" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
            <div>
              <div className="num-label">{t('holdings.totalValue')}</div>
              <div className="num-lead">{money(summary.total_current_value)}</div>
            </div>
            <div>
              <div className="num-label">{t('holdings.remainingBudget')}</div>
              <div className="num-lead" style={{ color: 'var(--green)' }}>
                {summary.remaining_budget != null ? money(summary.remaining_budget) : '—'}
              </div>
            </div>
          </div>
        )}

        {/* Param eriyor mu? — idle cash real erosion */}
        {summary?.cash_erosion && (
          <div className="card" style={{ borderColor: 'rgba(245, 165, 36, 0.35)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <Icon name="droplet" size={18} color="var(--amber)" />
              <strong style={{ fontSize: 14 }}>{t('holdings.erosionTitle')}</strong>
            </div>
            <p style={{ fontSize: 'var(--t-small)', lineHeight: 1.6 }}>
              <Trans i18nKey="holdings.erosionBody"
                     values={{
                       idle: money(summary.cash_erosion.idle_cash ?? 0),
                       amount: money(summary.cash_erosion.erosion_amount),
                       pct: percent(summary.cash_erosion.monthly_inflation_pct, { decimals: 2 }),
                     }}
                     components={[<strong key="a" />, <strong key="b" />]} />
            </p>
            {/* Where that number comes from — a figure the user never typed
                needs its own arithmetic shown, or it reads as invented. */}
            <div style={{
              marginTop: 8, paddingTop: 8, borderTop: '1px solid var(--border)',
              fontSize: 'var(--t-micro)', color: 'var(--text-muted)', lineHeight: 1.7,
            }}>
              <div><Trans i18nKey="holdings.erosionCash"
                     values={{ amount: money(summary.cash_erosion.cash_holdings ?? 0) }}
                     components={[<strong key="a" />]} /></div>
              <div><Trans i18nKey="holdings.erosionBudget"
                     values={{ amount: money(summary.cash_erosion.uninvested_budget ?? 0) }}
                     components={[<strong key="a" />]} /></div>
              <div style={{ marginTop: 2 }}>
                {t('holdings.erosionFormula', {
                  pct: percent(summary.cash_erosion.monthly_inflation_pct, { decimals: 2 }),
                  amount: money(summary.cash_erosion.erosion_amount),
                })}
              </div>
            </div>
          </div>
        )}

        {/* Rebuild the portfolio with the remaining budget */}
        {profile?.risk_score != null && summary?.remaining_budget > 0 && (
          <button
            className="btn btn-primary btn-full"
            onClick={() => navigate('/recommend', {
              state: {
                risk_score: profile.risk_score,
                answers: { budget: summary.remaining_budget },
              },
            })}
          >
            {t('holdings.rebuildCta', { amount: money(summary.remaining_budget) })}
          </button>
        )}

        {/* The page is called "my assets" and used to open on six analysis
            cards: a total, an inflation warning, a health score, a chart, a
            drift card and a currency split. A reader who came to see what
            they own saw none of it in the first screen. The holdings lead
            now; the analysis is what you scroll to, not what you scroll
            past. */}
        <Section title={t('section.yourAssets')} count={holdings.length || undefined}>
        {/* Right after the add, above the list — where the reader's eyes
            already are, and dismissible because they may already know. It
            used to sit in the collapsed "how it is doing" section, so it
            mounted out of sight and the moment passed with nothing shown. */}
        <FirstPurchaseEducation
          assetType={firstOfType}
          onClose={() => setFirstOfType(null)}
        />
        {/* Holdings list */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {holdings.map(h => (
            <div key={h.id} className="card" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span style={{ fontSize: 14, flexShrink: 0 }}>{t('holdings.types.' + h.asset_type, { defaultValue: h.asset_type })}</span>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontWeight: 600, fontSize: 14 }}>{h.name}</div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                  {t('holdings.purchase')}: {money(h.purchase_amount, h.currency || undefined)}
                  {h.current_value != null && h.value_source !== 'purchase' && (
                    <> · {t('holdings.current')}: <strong style={{ color: 'var(--text)' }}>{money(h.current_value)}</strong>
                      {h.value_change_pct != null && (
                        <span style={{
                          marginLeft: 6, fontWeight: 700,
                          color: h.value_change_pct >= 0 ? 'var(--green, #3DD68C)' : 'var(--red)',
                        }}>
                          {h.value_change_pct >= 0 ? '▲' : '▼'} {percent(Math.abs(h.value_change_pct), { decimals: 1 })}
                        </span>
                      )}
                      <span style={{ marginLeft: 6, fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}>
                        {h.value_source === 'live'
                          ? (h.purchase_date === localToday()
                              // A 0% move on the day of purchase is correct, not a
                              // broken feed — say which it is instead of leaving doubt.
                              ? t('holdings.liveBoughtToday')
                              : t('holdings.live'))
                          : h.value_source === 'index' ? t('holdings.indexEstimate') : t('holdings.manual')}
                      </span>
                    </>
                  )}
                  {(h.current_value == null || h.value_source === 'purchase') && h.ticker && (
                    <span style={{ marginLeft: 6, fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}>
                      {t('holdings.liveHint')}
                    </span>
                  )}
                </div>
              </div>
              {confirmingId === h.id ? (
                <button
                  type="button"
                  autoFocus
                  disabled={deletingId === h.id}
                  className="btn btn-ghost"
                  onClick={() => remove(h.id)}
                  aria-label={t('holdings.deleteLabel2')}
                  style={{ padding: '4px 10px', fontSize: 12, color: 'var(--red)', whiteSpace: 'nowrap' }}
                >
                  {t('holdings.confirmDelete')}
                </button>
              ) : (
                <button
                  type="button"
                  disabled={deletingId === h.id}
                  className="btn btn-ghost"
                  onClick={() => askRemove(h.id)}
                  aria-label={t('holdings.deleteLabel')}
                  style={{ padding: '4px 10px', minWidth: 'var(--touch-target)', flexShrink: 0 }}
                >✕</button>
              )}
            </div>
          ))}
          {!loaded && holdings.length === 0 && (
            <div className="card" role="status" style={{ textAlign: 'center', padding: '36px 24px' }}>
              <span className="spinner" style={{ width: 22, height: 22 }} />
              <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 10 }}>
                {t('holdings.loading')}
              </p>
            </div>
          )}
          {loaded && loadFailed && holdings.length === 0 && (
            <div className="card" role="alert" style={{ textAlign: 'center', padding: '24px' }}>
              <p style={{ fontSize: 13, color: 'var(--red)', marginBottom: 12 }}>
                {error || t('holdings.loadError')}
              </p>
              <button
                type="button"
                className="btn btn-ghost"
                onClick={() => {
                  setError(null)
                  setLoaded(false)
                  refresh().catch(() => { setLoaded(true); setLoadFailed(true); setError(t('holdings.loadError')) })
                }}
              >
                {t('common.tryAgain')}
              </button>
            </div>
          )}
          {loaded && !loadFailed && holdings.length === 0 && (
            <div className="card" style={{
              textAlign: 'center', padding: '36px 24px',
              position: 'relative', overflow: 'hidden',
            }}>
              {/* Background glow */}
              <div aria-hidden="true" style={{
                position: 'absolute', top: '40%', left: '50%',
                width: 140, height: 140, borderRadius: '50%',
                background: 'radial-gradient(circle, rgba(245,165,36,0.10) 0%, transparent 70%)',
                transform: 'translate(-50%, -50%)',
              }} />
              <div style={{ position: 'relative', zIndex: 1 }}>
                <FireflyMark size={46} />
                <p style={{ fontSize: 14, fontWeight: 600, marginBottom: 4 }}>
                  {t('holdings.emptyTitle')}
                </p>
                <p style={{ fontSize: 13, color: 'var(--text-muted)', lineHeight: 1.6 }}>
                  {t('holdings.emptyBody')}
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Add form */}
        {showForm ? (
          <form className="card" onSubmit={addHolding} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <label style={FIELD}>
              {t('holdings.selectType')}
              <select className="input" value={form.asset_type}
                      onChange={e => {
                        const nextType = e.target.value
                        const offEx = OFF_EXCHANGE.includes(nextType)
                        lookupSeq.current += 1
                        setLookup({ state: 'idle', data: null })
                        setForm({
                          ...form,
                          asset_type: nextType,
                          ...(offEx ? { ticker: '', quantity: '' } : {}),
                        })
                      }}>
                {TYPE_KEYS.map(v => <option key={v} value={v}>{t('holdings.types.' + v)}</option>)}
              </select>
            </label>
            {/* Vehicle warning — "is your car wealth or an expense?" */}
            {isVehicle && (
              <div style={{
                padding: '12px 14px', borderRadius: 'var(--radius-xs)',
                background: withAlpha('var(--red)', 6),
                border: `1px solid ${withAlpha('var(--red)', 20)}`,
                fontSize: 12, lineHeight: 1.65,
              }}>
                <p style={{ fontWeight: 700, marginBottom: 6, color: 'var(--text)' }}>
                  {t('holdings.vehicleTitle')}
                </p>
                <p style={{ color: 'var(--text-muted)', marginBottom: 6 }}>
                  {t('holdings.vehicleBody')}
                </p>
                <p style={{ color: 'var(--firefly)', fontWeight: 600 }}>
                  <Icon name="bulb" size={13} /> {t('holdings.vehicleTip')}
                </p>
              </div>
            )}
            {needsTicker && (
              <>
                <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
                  <label style={{ ...FIELD, flex: 1 }}>
                    {t('holdings.tickerPlaceholder', { example: pack.example_ticker })}
                    <input className="input" required={!tickerOptional}
                           value={form.ticker}
                           onChange={e => {
                             lookupSeq.current += 1
                             setForm({ ...form, ticker: e.target.value })
                             setLookup({ state: 'idle', data: null })
                           }}
                           onBlur={lookupTicker}
                           onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); lookupTicker() } }} />
                  </label>
                  <button type="button" className="btn btn-ghost" onClick={lookupTicker}
                          disabled={!form.ticker.trim() || lookup.state === 'loading'}
                          style={{ flexShrink: 0 }}>
                    {lookup.state === 'loading'
                      ? <span className="spinner" style={{ width: 16, height: 16 }} />
                      : t('holdings.lookupCta')}
                  </button>
                </div>

                {/* What the symbol resolved to — proof it will track live, and
                    the price the quantity field multiplies against. */}
                <div aria-live="polite">
                {lookup.state === 'found' && (
                  <div style={{
                    padding: '10px 12px', borderRadius: 'var(--radius-xs)',
                    background: 'var(--firefly-dim)', fontSize: 12.5, lineHeight: 1.6,
                  }}>
                    <strong>{lookup.data.name || lookup.data.ticker}</strong>
                    <div style={{ color: 'var(--text-muted)', marginTop: 2 }}>
                      {t('holdings.lookupPrice', {
                        price: exact(lookup.data.price, lookup.data.currency),
                      })}
                      {/* Foreign listing: show the converted price too, so the
                          amount the form fills in is never a surprise. */}
                      {lookup.data.price_in_user_currency != null
                        && lookup.data.currency !== lookup.data.user_currency && (
                        <> · {t('holdings.lookupConverted', {
                          price: exact(lookup.data.price_in_user_currency, lookup.data.user_currency),
                        })}</>
                      )}
                    </div>
                  </div>
                )}
                {lookup.state === 'notfound' && (
                  <p role="alert" style={{ fontSize: 12.5, color: 'var(--red)', lineHeight: 1.6 }}>
                    {t('holdings.lookupNotFound')}
                  </p>
                )}
                </div>

                <label style={FIELD}>
                {t('holdings.quantityPlaceholder')}
                <input className="input" type="text" inputMode="decimal"
                       value={form.quantity}
                       onChange={e => {
                         const quantity = e.target.value
                         const q = parseAmount(quantity, pack.locale)
                         // Filling the amount for them is the point; they can
                         // still overwrite it if they paid a different price.
                         const auto = lookedUpPrice && Number.isFinite(q) && q > 0
                           ? new Intl.NumberFormat(pack.locale, { maximumFractionDigits: 2, useGrouping: false }).format(Math.round(lookedUpPrice * q * 100) / 100)
                           : form.purchase_amount
                         setForm({ ...form, quantity, purchase_amount: auto })
                       }} />
                </label>
              </>
            )}
            {/* The name comes AFTER the symbol on purpose. It used to come
                first, so by the time the lookup resolved the field was
                already filled and the code correctly refused to overwrite
                it — which meant every stock was typed out by hand even
                though the app could have filled it. */}
            <label style={FIELD}>
              {t('holdings.namePlaceholder', { example: pack.example_asset_name })}
              <input className="input" required maxLength={120}
                     value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} />
            </label>
            <label style={FIELD}>
              {t('holdings.amountPlaceholder', { unit })}
              <input className="input" type="text" required inputMode="decimal"
                     value={form.purchase_amount} onChange={e => setForm({ ...form, purchase_amount: e.target.value })} />
            </label>
            {computedAmount != null && (
              <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: -4, lineHeight: 1.5 }}>
                {t('holdings.computedNote', {
                  quantity: new Intl.NumberFormat(pack.locale, { maximumFractionDigits: 6 }).format(parsedQty),
                  price: exact(lookedUpPrice, lookup.data.user_currency || undefined),
                  total: exact(computedAmount, lookup.data.user_currency || undefined),
                })}
              </p>
            )}
            {valueRequired && (
              <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', margin: '-4px 0 0', lineHeight: 1.5 }}>
                {t('holdings.offExchangeHint')}
              </p>
            )}
            <label style={FIELD}>
              {t('holdings.currentPlaceholder')}
              <input className="input" type="text" inputMode="decimal"
                     required={valueRequired}
                     value={form.manual_current_value} onChange={e => setForm({ ...form, manual_current_value: e.target.value })} />
            </label>
            <select className="input" value={form.emotion_tag}
                    aria-label={t('holdings.emotions.prompt')}
                    onChange={e => setForm({ ...form, emotion_tag: e.target.value })}>
              {EMOTION_VALUES.map(v => <option key={v} value={v}>{t(v ? 'holdings.emotions.' + v : 'holdings.emotions.prompt')}</option>)}
            </select>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn btn-ghost" type="button" style={{ flex: 1 }} onClick={() => setShowForm(false)}>{t('common.cancel')}</button>
              <button className="btn btn-primary" type="submit" style={{ flex: 2 }} disabled={submitting}>{t('holdings.add')}</button>
            </div>
          </form>
        ) : (
          <button type="button" className="btn btn-primary btn-full" onClick={() => setShowForm(true)}>
            {t('holdings.addCta')}
          </button>
        )}

        {error && !(loadFailed && holdings.length === 0) && (
          <p role="alert" style={{ color: 'var(--red)', fontSize: 13 }}>{error}</p>
        )}
        </Section>

        {/* This screen values somebody's property and tells them their mix
            has drifted. It said nothing about what those numbers are. */}
        <Disclaimer />

        <Section title={t('section.howItIsDoing')} subtitle={t('section.howItIsDoingSub')}
                 collapsible defaultOpen={false}>
        {/* Fener — health score */}
        {health && (
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
              <Icon name="bulb" size={22} glow />
              <strong>{t('holdings.healthTitle')}</strong>
            </div>
            <p style={{ fontSize: 11.5, color: 'var(--text-dim)', lineHeight: 1.5, marginBottom: 8 }}>
              {t('holdings.healthBody')}
            </p>
            {(health.notes || []).map((n, i) => (
              <p key={i} style={{ fontSize: 13, lineHeight: 1.6 }}>{n}</p>
            ))}
          </div>
        )}

        {/* Daily value of the real portfolio — the "what happened since I
            bought it" chart */}

        {/* Post-purchase advice: has the mix drifted from the target? */}

        {/* Currency exposure — TL vs FX */}
          <PortfolioValueChart holdingsCount={holdings.length} />
          <DriftCard holdingsCount={holdings.length} />
          <CurrencyExposure holdings={holdings} />
        </Section>
      </div>
    </div>
  )
}
