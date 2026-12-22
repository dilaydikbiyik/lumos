import { useCallback, useEffect, useRef, useState } from 'react'
import { useAuth } from '@clerk/clerk-react'
import Icon from '../components/Icon'
import { parseAmount } from '../utils/number'
import api, { extractErrorMessage, setAuthToken, getMe } from '../utils/api'
import AppHeader from '../components/AppHeader'
import IsikTut from '../components/IsikTut'
import PropertyVsPortfolio from '../components/PropertyVsPortfolio'
import PurchaseChecks from '../components/PurchaseChecks'
import ListingEval from '../components/ListingEval'
import PopulationTrend from '../components/PopulationTrend'
import Section from '../components/Section'
import Disclaimer from '../components/Disclaimer'
import HomeRoutes from '../components/HomeRoutes'
import useMarket from '../hooks/useMarket'
import { Trans, useTranslation } from 'react-i18next'
import { percent, signedPercent } from '../utils/format'
import { withAlpha } from '../utils/palette'
import { areaOptions } from '../utils/areas'

// Every amount here used to be TCMB TL/m² data, so a module-level formatter
// pinned to tr-TR was correct. It stopped being correct the moment the US got
// its own table: a Texas scenario rendered "1.045.283 TL". Formatting now
// comes from the market, like everywhere else in the app.

function ProvinceScenario({ province, amount }) {
  const { t } = useTranslation()
  const { money, pack } = useMarket()
  const [band, setBand] = useState(null)
  // The amount `band` was computed for. When the reader changes the amount
  // above, the old band is hidden and the button comes back with the new
  // figure, instead of money values for an amount no longer on screen
  // (ui-audit 5.3).
  const [bandAmount, setBandAmount] = useState(null)
  const fresh = band && bandAmount === amount
  const [links, setLinks] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [ilce, setIlce] = useState('')
  const [detail, setDetail] = useState('')
  const [assetType, setAssetType] = useState('daire')

  async function fetchLinks() {
    const res = await api.post('/planning/listing-links', {
      il: province.province, ilce, asset_type: assetType, detail,
    })
    setLinks(res.data.links)
  }

  async function run() {
    setLoading(true)
    setError(null)
    // Listing links are extra: loaded on their own, so their failure no
    // longer hides the band as "couldn't be calculated" (ui-audit 5.3).
    if (!links) fetchLinks().catch(() => {})
    try {
      const b = await api.post('/planning/projection/province', {
        region_code: province.code, amount: parseAmount(amount, pack.locale), years: 5,
      })
      setBand(b.data)
      setBandAmount(amount)
    } catch (err) {
      setError(extractErrorMessage(err, t('explore.scenarioError')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ paddingTop: 10, marginTop: 10, borderTop: '1px solid var(--border)' }}>
      {!fresh && (
        <button className="btn btn-ghost" style={{ width: '100%' }} onClick={run}
                disabled={loading || !(parseAmount(amount, pack.locale) > 0)}>
          {loading
            ? <span className="spinner" style={{ width: 16, height: 16 }} />
            : t('explore.whatIfBought', { amount: money(parseAmount(amount, pack.locale) || 0), province: province.province })}
        </button>
      )}
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 12, marginTop: 8 }}>{error}</p>}
      {fresh && !band.available && <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>{band.reason}</p>}
      {fresh && band.available && (
        <div aria-live="polite" style={{ fontSize: 13, lineHeight: 1.7 }}>
          <p style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: 8 }}>
            <Trans i18nKey="explore.bandIntro" values={{ province: province.province }}
                   components={[<strong key="a" />]} />
          </p>
          <div>{t('explore.worstBand')}: <strong className="num" style={{ color: 'var(--red)' }}>{money(band.pessimistic.value)}</strong>
            {band.real_band && <span style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}> · {t('explore.real')} {signedPercent(band.real_band.pessimistic_pct, { decimals: 1 })}</span>}
          </div>
          <div>{t('explore.typicalBand')}: <strong className="num" style={{ color: 'var(--firefly)' }}>{money(band.typical.value)}</strong>
            {band.real_band && <span style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}> · {t('explore.real')} {signedPercent(band.real_band.typical_pct, { decimals: 1 })}</span>}
          </div>
          <div>{t('explore.bestBand')}: <strong className="num" style={{ color: 'var(--green)' }}>{money(band.optimistic.value)}</strong>
            {band.real_band && <span style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}> · {t('explore.real')} {signedPercent(band.real_band.optimistic_pct, { decimals: 1 })}</span>}
          </div>
          {links && (
            <div style={{ marginTop: 10, padding: 12, borderRadius: 'var(--radius-sm)', background: 'var(--bg)', border: '1px solid var(--border)' }}>
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8 }}>
                {t('explore.microLocation')}
              </p>
              <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}
                   onClick={e => e.stopPropagation()}>
                {/* The example places come from the market pack: offering a
                    Texan "e.g. Keşan" is the same category of mistake as
                    pricing Texas in lira. */}
                <input className="input" value={ilce}
                       aria-label={t('explore.districtPlaceholder', { example: pack.example_district })}
                       placeholder={t('explore.districtPlaceholder', { example: pack.example_district })}
                       onChange={e => setIlce(e.target.value)}
                       style={{ flex: 1, minWidth: 100, fontSize: 13 }} />
                <input className="input" value={detail}
                       aria-label={t('explore.neighbourhoodPlaceholder', { example: pack.example_locality })}
                       placeholder={t('explore.neighbourhoodPlaceholder', { example: pack.example_locality })}
                       onChange={e => setDetail(e.target.value)}
                       style={{ flex: 1, minWidth: 120, fontSize: 13 }} />
                <select className="input" value={assetType}
                        aria-label={t('explore.selectAssetType')}
                        onChange={e => setAssetType(e.target.value)}
                        style={{ flex: 0.7, minWidth: 80, fontSize: 13 }}>
                  <option value="arsa">{t('explore.land')}</option>
                  <option value="daire">{t('explore.flat')}</option>
                </select>
                <button type="button" className="btn btn-ghost" style={{ fontSize: 12, flex: '1 1 100px' }}
                        onClick={() => fetchLinks().catch(() => {})}>
                  {t('explore.refresh')}
                </button>
              </div>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {links.filter(l => typeof l.url === 'string' && l.url.startsWith('https://')).map(l => (
                  <a key={l.site} href={l.url} target="_blank" rel="noopener noreferrer"
                     className="btn btn-ghost" style={{ flex: '1 1 140px', textAlign: 'center', fontSize: 12, textDecoration: 'none' }}>
                    {t('explore.listingsAt', { site: l.site })}
                  </a>
                ))}
              </div>
          {links?.some(l => l.manual_filter) && (
            <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 6 }}>
              {t('explore.manualFilterNote', {
                place: links.find(l => l.manual_filter).manual_filter,
              })}
            </p>
          )}
            </div>
          )}
          <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 6 }}>{band.honesty_note}</p>
        </div>
      )}
    </div>
  )
}

function ProvinceCard({ province, amount, measure }) {
  const { t } = useTranslation()
  const { fmt, unit } = useMarket()
  const realPositive = (province.real_change_pct ?? 0) > 0
  const [open, setOpen] = useState(false)
  return (
    <div className="card" style={{ padding: 0 }}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen(o => !o)}
        style={{
          width: '100%', background: 'none', border: 'none', color: 'inherit', font: 'inherit',
          textAlign: 'left', cursor: 'pointer', padding: '14px 16px',
          display: 'flex', alignItems: 'center', gap: 12, minHeight: 'var(--touch-target)',
        }}
      >
        {/* A rank number invites "pick number one". The backend only sends one
            when the areas are genuine alternatives; Germany's are nested
            segments of a single market, where ranking would be nonsense. */}
        {province.rank != null && (
          <span style={{
            fontSize: 13, fontWeight: 700, width: 34, height: 34, borderRadius: '50%',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: withAlpha(realPositive ? 'var(--green)' : 'var(--red)', 14),
            color: realPositive ? 'var(--green)' : 'var(--red)',
            flexShrink: 0,
          }}>{province.rank}</span>
        )}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontWeight: 600, fontSize: 14 }}>{province.province}</div>
          {/* An index has no unit price; printing an empty one would imply
              the two markets report the same kind of number. */}
          <div style={{ fontSize: 12, color: 'var(--text-dim)' }}>
            {measure === 'unit_price_per_m2'
              ? `${fmt(province.price_per_m2)} ${unit}/m²`
              : t('explore.indexOnly')}
          </div>
        </div>
        <div style={{ textAlign: 'right', flexShrink: 0 }}>
          <div className="num" style={{ fontSize: 13 }}>{signedPercent(province.nominal_change_pct, { decimals: 1 })}</div>
          <div className="num" style={{
            fontSize: 13, fontWeight: 700,
            color: realPositive ? 'var(--green)' : 'var(--red)',
          }}>
            {t('explore.real')} {signedPercent(province.real_change_pct, { decimals: 1 })}
          </div>
        </div>
      </button>
      {open && (
        <div style={{ padding: '0 16px 14px' }}>
          <ProvinceScenario province={province} amount={amount} />
        </div>
      )}
    </div>
  )
}

/** A visible label above a field. The rent-or-buy money fields were
    placeholder-only, so once filled they all looked the same and a screen
    reader announced "edit text" (ui-audit 5.2). */
function Field({ label, style, children }) {
  return (
    <label style={{
      display: 'flex', flexDirection: 'column', gap: 4,
      fontSize: 12.5, color: 'var(--text-muted)', lineHeight: 1.4, ...style,
    }}>
      {label}
      {children}
    </label>
  )
}

function RentVsBuy() {
  const { t } = useTranslation()
  const { money, unit, pack } = useMarket()
  const num = (v) => parseAmount(v, pack.locale)
  const [form, setForm] = useState({ down_payment: '', monthly_rent: '', home_price: '', income: '', years: 10, rate: '', term: '', cash_includes_costs: false })
  const [result, setResult] = useState(null)
  const [resultCashIncludesCosts, setResultCashIncludesCosts] = useState(false)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  // Income lives on the user profile: prefilled when known and stays editable.
  const [savedIncome, setSavedIncome] = useState(null)

  useEffect(() => {
    let cancelled = false
    getMe()
      .then(res => {
        if (cancelled) return
        if (res.data?.monthly_income > 0) {
          setSavedIncome(res.data.monthly_income)
          const formatted = new Intl.NumberFormat(pack.locale, {
            useGrouping: false, maximumFractionDigits: 2,
          }).format(res.data.monthly_income)
          setForm(f => ({ ...f, income: formatted }))
        }
      })
      .catch(() => {})
    return () => { cancelled = true }
  }, [pack.locale])

  async function run(e) {
    e.preventDefault()
    const downPayment = num(form.down_payment)
    const monthlyRent = num(form.monthly_rent)
    if (!Number.isFinite(downPayment) || downPayment < 0 || !Number.isFinite(monthlyRent) || monthlyRent <= 0) {
      setError(t('quiz.notANumber'))
      return
    }
    const homePrice = form.home_price ? num(form.home_price) : undefined
    if (form.home_price && (!Number.isFinite(homePrice) || homePrice <= 0)) {
      setError(t('quiz.notANumber'))
      return
    }
    const rate = form.rate ? Number(String(form.rate).trim().replace(',', '.')) : undefined
    if (form.rate && (!Number.isFinite(rate) || rate <= 0 || rate > 200)) {
      setError(t('quiz.notANumber'))
      return
    }
    const term = form.term ? Number(String(form.term).trim()) : undefined
    if (form.term && (!Number.isInteger(term) || term < 1 || term > 30)) {
      setError(t('quiz.notANumber'))
      return
    }
    setError(null)
    setLoading(true)
    try {
      const res = await api.post('/planning/rent-vs-buy', {
        down_payment: downPayment,
        monthly_rent: monthlyRent,
        years: Number(form.years),
        ...(homePrice ? { home_price: homePrice } : {}),
        ...(rate != null ? { mortgage_annual_rate_pct: rate } : {}),
        ...(term != null ? { mortgage_term_years: term } : {}),
        down_payment_includes_costs: form.cash_includes_costs,
      })
      setResult(res.data)
      setResultCashIncludesCosts(form.cash_includes_costs)
      const income = num(form.income)
      if (Number.isFinite(income) && income > 0 && income !== savedIncome) {
        api.patch('/users/me/income', { monthly_income: income })
          .then(() => setSavedIncome(income)).catch(() => {})
      }
    } catch (err) {
      setError(extractErrorMessage(err, t('goal.error')))
    } finally {
      setLoading(false)
    }
  }

  const buyWins = result?.verdict === 'buy'

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>{t('rvb.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('rvb.subtitle')}
      </p>
      <form onSubmit={run} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        <Field label={form.cash_includes_costs ? t('rvb.cashPlaceholder', { unit }) : t('rvb.downPaymentPlaceholder', { unit })}>
          <input className="input" type="text" inputMode="decimal" required
                 value={form.down_payment} onChange={e => setForm({ ...form, down_payment: e.target.value })} />
        </Field>
        {/* Buyers think in "money I have", not "down payment net of fees".
            Closing costs are what blows up that budget, so let them say which
            number they typed and do the subtraction for them. */}
        <label style={{
          display: 'flex', gap: 8, alignItems: 'center', cursor: 'pointer',
          minHeight: 'var(--touch-target)',
          fontSize: 12.5, color: 'var(--text-muted)', lineHeight: 1.5,
        }}>
          <input type="checkbox" checked={form.cash_includes_costs}
                 onChange={e => setForm({ ...form, cash_includes_costs: e.target.checked })}
                 style={{ accentColor: 'var(--accent)', width: 18, height: 18, flexShrink: 0 }} />
          {t('rvb.cashIncludesCosts')}
        </label>
        <Field label={t('rvb.rentPlaceholder', { unit })}>
          <input className="input" type="text" inputMode="decimal" required
                 value={form.monthly_rent} onChange={e => setForm({ ...form, monthly_rent: e.target.value })} />
        </Field>
        <Field label={t('rvb.homePricePlaceholder')}>
          <input className="input" type="text" inputMode="decimal"
                 value={form.home_price} onChange={e => setForm({ ...form, home_price: e.target.value })} />
        </Field>
        <Field label={t('rvb.incomePlaceholder')}>
          <input className="input" type="text" inputMode="decimal"
                 value={form.income} onChange={e => setForm({ ...form, income: e.target.value })} />
        </Field>
        <select className="input" value={form.years} aria-label={t('rvb.selectYears')}
                onChange={e => setForm({ ...form, years: e.target.value })}>
          {[5, 10, 20].map(y => <option key={y} value={y}>{t('rvb.projectionYears', { n: y })}</option>)}
        </select>
        {/* Bank offers vary a lot; left blank, the market average is used. */}
        <details>
          <summary style={{
            fontSize: 12.5, color: 'var(--text-dim)', cursor: 'pointer',
            minHeight: 'var(--touch-target)', display: 'flex', alignItems: 'center',
          }}>
            {t('rvb.ownLoanTerms')}
          </summary>
          <div style={{ display: 'flex', gap: 8, marginTop: 8, alignItems: 'flex-end' }}>
            <Field label={t('rvb.ratePlaceholder')} style={{ flex: 1 }}>
              <input className="input" type="text" inputMode="decimal"
                     value={form.rate} onChange={e => setForm({ ...form, rate: e.target.value })} />
            </Field>
            <Field label={t('rvb.termPlaceholder')} style={{ flex: 1 }}>
              <input className="input" type="text" inputMode="numeric"
                     value={form.term} onChange={e => setForm({ ...form, term: e.target.value })} />
            </Field>
          </div>
          <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 6, lineHeight: 1.5 }}>
            {t('rvb.ownLoanHint')}
          </p>
        </details>
        <button className="btn btn-primary" type="submit" disabled={loading}>
          {loading ? t('common.calculating') : t('common.compare')}
        </button>
      </form>

      {result && (
        <div aria-live="polite" style={{ marginTop: 14 }}>
          {/* Consistency line — the same home under both scenarios */}
          <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 10, lineHeight: 1.5 }}>
            <Trans i18nKey="rvb.comparedHome"
                   values={{ price: money(result.home_price), installment: money(result.monthly_mortgage) }}
                   components={[<strong key="a" />, <strong key="b" />]} />
            {result.home_price_estimated && ' ' + t('rvb.estimatedFromRent')}
            {/* The number people forget to budget for. */}
            {resultCashIncludesCosts && result.buy.purchase_costs > 0 && (
              <><br />
              <span style={{ color: 'var(--text-muted)' }}>
                <Trans i18nKey="rvb.cashBreakdown"
                       values={{ cash: money(result.buy.cash_available),
                                 costs: money(result.buy.purchase_costs),
                                 applied: money(result.buy.down_payment_applied) }}
                       components={[<strong key="a" />, <strong key="b" />]} />
              </span></>
            )}
          </div>

          {/* Affordability reality check — a comparison is meaningless if the
              installment doesn't fit the user's income */}
          {num(form.income) > 0 && result.monthly_mortgage > 0 && (() => {
            const ratio = result.monthly_mortgage / num(form.income)
            const pct = Math.round(ratio * 100)
            // The market's own lending line, not one Turkish 45% for all.
            const line = pack.max_payment_to_income ?? 0.45
            const limit = Math.round(line * 100)
            return (
              <div style={{
                fontSize: 12.5, lineHeight: 1.6, padding: '10px 12px', marginBottom: 10,
                borderRadius: 'var(--radius-xs)', border: '1px solid var(--border)',
                background: 'var(--bg-input)',
                color: ratio > line ? 'var(--red)' : 'var(--text-muted)',
              }}>
                {ratio > line
                  ? t('rvb.affordabilityTight', { pct, limit })
                  : t('rvb.affordabilityOk', { pct, limit })}
              </div>
            )
          })()}

          {/* What the loan itself costs. Beginners compare installments and
              miss that the interest can exceed the amount borrowed. */}
          {result.loan?.principal > 0 && (
            <div style={{
              fontSize: 12.5, lineHeight: 1.7, padding: '10px 12px', marginBottom: 10,
              borderRadius: 'var(--radius-xs)', border: '1px solid var(--border)',
              background: 'var(--bg-input)',
            }}>
              <Trans i18nKey="rvb.loanCost"
                     values={{
                       rate: percent(result.assumptions.mortgage_annual_rate_pct, { decimals: 1 }),
                       term: result.assumptions.mortgage_term_years,
                       principal: money(result.loan.principal),
                       total: money(result.loan.total_over_full_term),
                       interest: money(result.loan.interest_over_full_term),
                       ratio: Math.round(result.loan.interest_over_full_term / result.loan.principal * 100),
                     }}
                     components={[<strong key="a" />, <br key="b" />, <strong key="c" />,
                                  <strong key="d" />, <br key="e" />, <strong key="f" />, <strong key="g" />]} />
              {result.loan.interest_over_full_term > result.loan.principal && (
                <> {t('rvb.payingTwice')}</>
              )}
              <div style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 4 }}>
                {t('rvb.fixedRateNote')}
              </div>
            </div>
          )}

          <div className="rvb-grid">
            <div style={{
              padding: 12, borderRadius: 10,
              border: `1px solid ${buyWins ? 'var(--firefly)' : 'var(--border)'}`,
              background: buyWins ? 'var(--firefly-dim)' : 'transparent',
            }}>
              <div style={{ fontSize: 13, fontWeight: 700, marginBottom: 6 }}>
                {t('rvb.ifBuy')} {buyWins && '✓'}
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{t('rvb.netWorthAfter', { years: result.years })}</div>
              <div className="num" style={{ fontSize: 17, fontWeight: 700 }}>{money(result.buy.net_worth)}</div>
              <div style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 2 }}>
                {t('rvb.inTodaysMoney', { amount: money(result.buy.net_worth_real) })}
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 6, lineHeight: 1.5 }}>
                {t('rvb.equityLine', { value: money(result.buy.home_value), loan: money(result.buy.remaining_loan) })}
                {result.buy.purchase_costs > 0 && (
                  <><br />{t('rvb.costsLine', { costs: money(result.buy.purchase_costs), upkeep: money(result.buy.total_upkeep_paid) })}</>
                )}
              </div>
            </div>
            <div style={{
              padding: 12, borderRadius: 10,
              border: `1px solid ${!buyWins ? 'var(--firefly)' : 'var(--border)'}`,
              background: !buyWins ? 'var(--firefly-dim)' : 'transparent',
            }}>
              <div style={{ fontSize: 13, fontWeight: 700, marginBottom: 6 }}>
                {t('rvb.ifRent')} {!buyWins && '✓'}
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{t('rvb.netWorthAfter', { years: result.years })}</div>
              <div className="num" style={{ fontSize: 17, fontWeight: 700 }}>{money(result.rent.net_worth)}</div>
              <div style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 2 }}>
                {t('rvb.inTodaysMoney', { amount: money(result.rent.net_worth_real) })}
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 6, lineHeight: 1.5 }}>
                {t('rvb.rentLine', { rent: money(result.rent.total_rent_paid) })}
              </div>
            </div>
          </div>

          <div style={{
            marginTop: 12, padding: '10px 14px', borderRadius: 'var(--radius-xs)',
            background: 'var(--bg-input)', fontSize: 13, lineHeight: 1.6,
          }}>
            {buyWins
              ? <Trans i18nKey="rvb.verdictBuy" values={{ amount: money(result.difference) }}
                         components={[<strong key="a" />, <strong key="b" />]} />
              : <Trans i18nKey="rvb.verdictRent" values={{ amount: money(result.difference) }}
                         components={[<strong key="a" />, <strong key="b" />]} />}
          </div>

          <p style={{ fontSize: 12, color: 'var(--text-dim)', lineHeight: 1.5, marginTop: 10 }}>
            {t('rvb.assumptions', {
              housing: signedPercent(result.assumptions.housing_annual_growth_pct, { decimals: 1 }),
              portfolio: signedPercent(result.assumptions.portfolio_annual_growth_pct, { decimals: 1 }),
              rate: percent(result.assumptions.mortgage_annual_rate_pct, { decimals: 1 }),
              // A rate read from Freddie Mac today and a rate we assumed are
              // different claims; the footnote should not let them look alike.
              rateSource: t(result.assumptions.mortgage_rate_is_live
                ? 'rvb.rateLive' : 'rvb.rateAssumed'),
              term: result.assumptions.mortgage_term_years,
              inflation: percent(result.assumptions.annual_inflation_pct, { decimals: 1 }),
              asOf: result.assumptions.inflation_as_of || '—',
              deed: result.assumptions.title_deed_fee_pct,
              agency: result.assumptions.agency_commission_pct,
              vat: result.assumptions.vat_pct,
              agencyVat: result.assumptions.agency_commission_with_vat_pct,
              upkeep: result.assumptions.annual_upkeep_pct,
            })}
            {/* Who bears the purchase taxes is a legal fact about ONE country,
                so it comes from the market rather than from this shared
                sentence — which used to assert Turkish law to German and
                American readers alike. */}
            {result.assumptions.transfer_cost_note && (
              <> {result.assumptions.transfer_cost_note}</>
            )}
          </p>

          {/* Fear and attachment are data here, not noise — the vision's
              own principle. A rent-vs-buy tool that answers only in money
              is answering a different question than the one people ask. */}
          <div className="card" style={{ marginTop: 12, background: 'var(--bg-card-2)' }}>
            <strong style={{ fontSize: 14 }}>{t('rvbEmotion.title')}</strong>
            <p style={{ fontSize: 12.5, lineHeight: 1.7, whiteSpace: 'pre-line', margin: '6px 0 0', color: 'var(--text-muted)' }}>
              {t('rvbEmotion.body')}
            </p>
          </div>

          {/* A stale reading still drives the projection, so say so plainly
              rather than leaving the reader to notice a date. */}
          {result.assumptions.inflation_is_stale && (
            <p style={{ fontSize: 12, color: 'var(--firefly)', lineHeight: 1.5, marginTop: 8 }}>
              {t('rvb.staleInflation', {
                months: result.assumptions.inflation_months_behind,
                asOf: result.assumptions.inflation_as_of,
              })}
            </p>
          )}
        </div>
      )}
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>}
    </div>
  )
}

function ListingLinks() {
  const { t } = useTranslation()
  const { pack } = useMarket()
  // "İl / ilçe" is a Turkish administrative shape. The pack declares what its
  // country calls a first-level area and the locale files hold the word, so a
  // fourth market picks an existing kind rather than needing a new branch.
  const areaKind = pack.area_kind || 'region'
  const example = pack.example_district || ''
  const [form, setForm] = useState({ il: '', ilce: '', asset_type: 'daire' })
  const [links, setLinks] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function run(e) {
    e.preventDefault()
    if (loading) return
    setLoading(true)
    setError(null)
    try {
      const res = await api.post('/planning/listing-links', form)
      setLinks(res.data.links)
    } catch (err) {
      setError(extractErrorMessage(err, t('explore.linkError')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>{t('explore.listingsTitle')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('explore.listingsBody')}
        {pack.listing_sites?.length > 0 && (
          <> {t('explore.listingsSites', { sites: pack.listing_sites.join(', ') })}</>
        )}
      </p>
      <form onSubmit={run} style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        <input className="input" required style={{ flex: 2, minWidth: 120 }}
               aria-label={t('explore.areaPlaceholder', { area: t(`area.${areaKind}`), example: pack.example_district })}
               placeholder={t('explore.areaPlaceholder', {
                 area: t(`area.${areaKind}`), example: pack.example_district,
               })}
               value={form.il} onChange={e => setForm({ ...form, il: e.target.value })} />
        <input className="input" style={{ flex: 2, minWidth: 120 }}
               aria-label={t('explore.subAreaOptional', { example })}
               placeholder={t('explore.subAreaOptional', { example })}
               value={form.ilce} onChange={e => setForm({ ...form, ilce: e.target.value })} />
        <select className="input" style={{ flex: 1, minWidth: 90 }} value={form.asset_type}
                aria-label={t('explore.selectAssetType')}
                onChange={e => setForm({ ...form, asset_type: e.target.value })}>
          <option value="arsa">{t('explore.land')}</option>
          <option value="daire">{t('explore.flat')}</option>
        </select>
        <button className="btn btn-primary" type="submit" disabled={loading} style={{ flexBasis: '100%' }}>
          {loading ? t('common.loading') : t('explore.fetchLinks')}
        </button>
      </form>
      {links && (
        <div aria-live="polite" style={{ display: 'flex', gap: 10, marginTop: 12, flexWrap: 'wrap' }}>
          {links.filter(l => typeof l.url === 'string' && l.url.startsWith('https://')).map(l => (
            <a key={l.site} href={l.url} target="_blank" rel="noopener noreferrer"
               className="btn btn-ghost" style={{ flex: '1 1 140px', textAlign: 'center', textDecoration: 'none' }}>
              {l.site} →
            </a>
          ))}
        </div>
      )}
          {links?.some(l => l.manual_filter) && (
            <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 6 }}>
              {t('explore.manualFilterNote', {
                place: links.find(l => l.manual_filter).manual_filter,
              })}
            </p>
          )}
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>}
    </div>
  )
}

export default function ExplorePage() {
  const { t, i18n } = useTranslation()
  const { getToken } = useAuth()
  const { market, pack, unit, fmt } = useMarket()
  // A national house-price index and a province-by-province table are
  // different data products: Germany has the first (Eurostat) but not the
  // second, so this table is its own gate. The rent-vs-buy calculator and
  // the listing bridge below are market-aware and run everywhere.
  const hasProvinceTable = !!pack.regional_housing_breakdown
  // Türkiye ranks provinces, the US ranks states — the noun follows what the
  // pack declares rather than a list of country codes.
  const areaWord = pack.area_kind || 'region'
  const [provinces, setProvinces] = useState(null)
  // Bumped by "Try again" so the load effect runs again for the same horizon.
  const [retry, setRetry] = useState(0)
  const [horizon, setHorizon] = useState(3)
  // Set once the reader picks a window themselves, so the suggestion never
  // overrides a deliberate choice.
  const horizonTouched = useRef(false)
  // The example amount starts at what an ordinary home costs in this
  // market (GET /planning/typical-home), not at one number for everyone:
  // 1,000,000 was 18 m² in Türkiye and a large house in Germany. Once the
  // reader types their own, theirs wins.
  const [typical, setTypical] = useState(null)
  const [typedAmount, setTypedAmount] = useState(null)
  const activeTypical = typical?.market === market ? typical.data : null
  const hasTypedAmount = typedAmount?.market === market
  const scenarioAmount = (hasTypedAmount ? typedAmount.value : null)
    ?? (activeTypical ? fmt(activeTypical.example_amount) : '')
  const [search, setSearch] = useState('')
  const [showAll, setShowAll] = useState(false)
  // Loading is derived: no data yet, or data belongs to a different horizon/market/language
  const loading = hasProvinceTable && (
    !provinces || provinces._horizon !== horizon || provinces._market !== market || provinces._lang !== i18n.language
  )

  useEffect(() => {
    if (!hasProvinceTable) return
    let cancelled = false
    api.get('/planning/typical-home')
      .then(res => { if (!cancelled) setTypical({ market, data: res.data }) })
      .catch(() => {})
    return () => { cancelled = true }
  }, [hasProvinceTable, market, i18n.language])

  const load = useCallback(async (years) => {
    try {
      setAuthToken(await getToken())
      const res = await api.get(`/planning/province-intelligence?horizon_years=${years}`)
      return res.data
    } catch {
      return { available: false, provinces: [] }
    }
  }, [getToken])

  useEffect(() => {
    if (!hasProvinceTable) return
    let cancelled = false
    async function run() {
      const data = await load(horizon)
      if (cancelled) return
      setProvinces({ ...data, _horizon: horizon, _market: market, _lang: i18n.language })
      // Adopt the window the reader's own horizon calls for, once, on first
      // load. A table ranked over one year and one ranked over five answer
      // different questions, and a fixed default of three answered neither.
      // Only if they have not chosen for themselves — their pick wins.
      if (!horizonTouched.current && data.suggested_horizon
          && data.suggested_horizon !== horizon) {
        horizonTouched.current = true
        setHorizon(data.suggested_horizon)
      }
    }
    run()
    return () => { cancelled = true }
  }, [load, horizon, hasProvinceTable, retry, market, i18n.language])

  // Case folding is locale-specific: 'Illinois'.toLocaleLowerCase('tr') is
  // 'ıllinois' (dotless i), which never matches what a US reader types.
  const fold = (text) => text.toLocaleLowerCase(pack.locale || 'tr')
  const q = fold(search.trim())
  // Five, not twelve. A ranked table is a leaderboard, and its information
  // value falls off a cliff after the top few — twelve rows filled almost
  // half the page and told a reader nothing the top five had not. The rest
  // are one tap away, and searching for a specific area always shows it.
  const TOP_N = 5
  const all = provinces?.available ? provinces.provinces : []
  const matches = q ? all.filter(p => fold(p.province).includes(q)) : all
  const visible = q || showAll ? matches : matches.slice(0, TOP_N)
  const pickerAreas = areaOptions(all, pack.locale || 'tr')

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        <div>
          <h2>{t('explore.title')}</h2>
          <p style={{ fontSize: 13, marginTop: 4 }}>
            <Trans i18nKey="explore.subtitle"
                   components={[<IsikTut key="a" term="reel getiri" />]} />
          </p>
        </div>

        {/* Per-province price table — only where that data actually exists */}
        {hasProvinceTable ? (
          <Section title={t('section.prices')} subtitle={t('section.pricesSub')}>
          {/* Region intelligence */}
          <div className="card" style={{ padding: 0, background: 'none', border: 'none', boxShadow: 'none' }}>
            <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
              {[1, 3, 5].map(y => (
                <button key={y}
                        type="button"
                        aria-pressed={horizon === y}
                        className={`btn ${horizon === y ? 'btn-primary' : 'btn-ghost'}`}
                        style={{ flex: 1 }}
                        onClick={() => { horizonTouched.current = true; setHorizon(y) }}>
                  {t('explore.lastYears', { n: y })}
                </button>
              ))}
            </div>

            {/* Why THIS window. A ranking is only meaningful against a
                horizon, and a reader who does not know which one they are
                looking at cannot tell a signal from a recent spike. */}
            {provinces?.horizon_note && (
              <p style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.6, marginTop: -4, marginBottom: 12 }}>
                {provinces.horizon_note}
              </p>
            )}

            <input
              className="input"
              placeholder={t(`explore.searchPlaceholder_${areaWord}`)}
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ marginBottom: 12 }}
              aria-label={t(`explore.searchLabel_${areaWord}`)}
            />

            <input
              className="input"
              type="text"
              inputMode="decimal"
              placeholder={t('explore.amountPlaceholder', { unit })}
              value={scenarioAmount}
              onChange={e => setTypedAmount({ market, value: e.target.value })}
              style={{ marginBottom: 12 }}
              aria-label={t('explore.amountLabel')}
            />
            {activeTypical && !hasTypedAmount && (
              <p style={{ fontSize: 11.5, color: 'var(--text-dim)', margin: '-6px 0 12px' }}>
                {t(`explore.typicalHome_${activeTypical.source}`, {
                  amount: fmt(activeTypical.example_amount), m2: activeTypical.m2, date: activeTypical.as_of,
                  source: activeTypical.source_name,
                })}
              </p>
            )}

            {loading && (
              <div role="status" style={{ textAlign: 'center', padding: 24 }}>
                <span className="spinner" style={{ width: 28, height: 28 }} />
                {/* A bare spinner over a blank page reads as "it doesn't
                    load". Say what is being fetched and that it is once. */}
                <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 12, lineHeight: 1.6 }}>
                  {t(`explore.loading_${areaWord}`)}
                </p>
              </div>
            )}

            {!loading && provinces?.available && (
              <>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                    {visible.map(p => (
                    <ProvinceCard key={p.code} province={p} amount={scenarioAmount}
                                  measure={provinces.measure} />
                  ))}
                  {visible.length === 0 && (
                    <p style={{ fontSize: 13, color: 'var(--text-dim)', textAlign: 'center', padding: 12 }}>
                      {t(`explore.noResults_${areaWord}`, {
                        search, count: provinces.provinces.length,
                      })}
                    </p>
                  )}
                </div>
                {!q && matches.length > TOP_N && (
                  <button
                    type="button"
                    className="btn btn-ghost btn-full"
                    style={{ marginTop: 10, fontSize: 12.5 }}
                    onClick={() => setShowAll(!showAll)}
                  >
                    {showAll
                      ? t('section.showLess')
                      : t('section.showMore', { count: matches.length })}
                  </button>
                )}
                <p style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 10, lineHeight: 1.5 }}>
                  {provinces.honesty_note} {t('explore.dataThrough', { month: provinces.data_through })}
                </p>
              </>
            )}

            {!loading && !provinces?.available && (
              <div className="card" role="alert" style={{ textAlign: 'center', padding: 24 }}>
                <p style={{ fontSize: 14, marginBottom: 12 }}>{t(`explore.dataError_${areaWord}`)}</p>
                <button type="button" className="btn btn-ghost" onClick={() => { setProvinces(null); setRetry(r => r + 1) }}>
                  {t('common.tryAgain')}
                </button>
              </div>
            )}
          </div>
          </Section>
        ) : (
          <div className="card">
            <div style={{ marginBottom: 8 }}><Icon name="globe" size={24} color="var(--text-dim)" /></div>
            <p style={{ fontSize: 14, lineHeight: 1.7 }}>
              <Trans i18nKey="explore.noProvinceTable" values={{ market: pack.name }}
                     components={[<strong key="a" />]} />
            </p>
            <p style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 10, lineHeight: 1.6 }}>
              {pack.live_housing_index
                ? t('explore.nationalIndexOnly', { market: pack.name })
                : t('explore.noHousingIndex', { market: pack.name })}
            </p>
          </div>
        )}

        {/* This page answers three different questions and used to run them
            down one column, four near-identical forms deep, with nothing
            saying they were different questions. The bands are the answer:
            where prices are, whether to buy at all, and what to do about one
            listing you already have in hand. */}
        <Section title={t('section.decide')} subtitle={t('section.decideSub')}>
          <RentVsBuy key={market} />
          {/* Directly beneath rent-versus-buy, because that is the moment the
              question is in front of the reader. The calculator offers two
              routes; in Türkiye a great many people take a third. */}
          <HomeRoutes />
          {/* Right after the area table: the reader has just seen what a
              region did, which is when "would a portfolio have done better?"
              occurs to them. Only where a regional table exists — without one
              there is no property side to compare. */}
          {pickerAreas.length > 0 && (
            <PropertyVsPortfolio key={market} regions={pickerAreas} />
          )}
        </Section>

        <Section title={t('section.listing')} subtitle={t('section.listingSub')}>
          {/* "Is this price sane" comes first; the checks are what you do
              once it is. */}
          {pickerAreas.length > 0 && (
            <ListingEval key={market} areas={pickerAreas} />
          )}
          <PurchaseChecks />
          <ListingLinks key={market} />
        </Section>

        {/* Collapsed, and last. Population is context for a price rather than
            a substitute for one, and a reader who meets it first reads it as
            a forecast. Outside the province condition because it is a
            different source at a different granularity. Hidden for markets
            with no population source (US): an empty drawer reads as broken. */}
        {pack.live_population && (
          <Section title={t('section.context')} subtitle={t('section.contextSub')}
                   collapsible defaultOpen={false}>
            <PopulationTrend />
          </Section>
        )}

        {/* Rent-or-buy returns a verdict and the listing check judges a real
            asking price. Those are the screens a reader acts on. */}
        <Disclaimer variant="projection" />
      </div>
    </div>
  )
}
