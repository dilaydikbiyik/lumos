import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { parseAmount } from '../utils/number'

/**
 * "Is this listing a fair price?"
 *
 * Paste what the listing says; get the asking price per m² against what the
 * area actually trades at, plus the questions to ask before anyone signs.
 *
 * It refuses in markets whose area data is an INDEX rather than a price
 * level, and the refusal is shown as prominently as a verdict would be. That
 * is the honest outcome, not a failure to display: a made-up number here
 * costs somebody a fair property or an unfair price.
 *
 * The caveat sits WITH the verdict rather than under it. A province average
 * against one specific flat is the weakness of the whole comparison, and the
 * reader has to hold both facts at the same time.
 */
const VERDICT_COLOR = {
  below: 'var(--firefly)',
  fair: 'var(--green)',
  above: 'var(--firefly)',
  well_above: 'var(--red)',
}

export default function ListingEval({ areas = [] }) {
  const { t } = useTranslation()
  const { money, pack } = useMarket()
  const navigate = useNavigate()
  const [form, setForm] = useState({ area_code: '', size_m2: '', asking_price: '' })
  const [result, setResult] = useState(null)
  const [evaluated, setEvaluated] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Market notation: stripping non-digits read "85,5 m²" as 855.
  const digits = (value) => parseAmount(value, pack.locale)

  async function run(e) {
    e.preventDefault()
    if (loading) return
    const size = digits(form.size_m2)
    const price = digits(form.asking_price)
    if (!form.area_code || !(size > 0) || !(price > 0)) {
      setError(t('common.error'))
      return
    }
    setLoading(true)
    setError(null)
    setResult(null)
    setEvaluated(null)
    try {
      const { data } = await api.post('/planning/listing-eval', {
        area_code: form.area_code, size_m2: size, asking_price: price,
      })
      setResult(data)
      setEvaluated({ size, price })
    } catch (err) {
      setError(extractErrorMessage(err, t('common.error')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ margin: '0 0 4px', fontSize: '1rem' }}>{t('listingEval.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 0 }}>{t('listingEval.subtitle')}</p>

      <form onSubmit={run} style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 12 }}>
        <select
          className="input"
          value={form.area_code}
          onChange={e => setForm({ ...form, area_code: e.target.value })}
          aria-label={t('listingEval.pickArea')}
        >
          <option value="">{t('listingEval.pickArea')}</option>
          {areas.map(a => <option key={a.code} value={a.code}>{a.name}</option>)}
        </select>
        <input
          className="input"
          type="text"
          value={form.size_m2}
          onChange={e => setForm({ ...form, size_m2: e.target.value })}
          inputMode="decimal"
          placeholder={t('listingEval.sizePlaceholder')}
          aria-label={t('listingEval.sizePlaceholder')}
        />
        <input
          className="input"
          type="text"
          value={form.asking_price}
          onChange={e => setForm({ ...form, asking_price: e.target.value })}
          inputMode="decimal"
          placeholder={t('listingEval.pricePlaceholder')}
          aria-label={t('listingEval.pricePlaceholder')}
        />
        <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
          {loading ? <span className="spinner" style={{ width: 18, height: 18 }} /> : t('listingEval.run')}
        </button>
      </form>

      {error && (
        <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>
      )}

      <div aria-live="polite">
        {result && !result.available && (
          <p style={{ fontSize: 12.5, lineHeight: 1.7, marginTop: 12, color: 'var(--text-muted)' }}>
            {result.reason}
          </p>
        )}

        {result?.available && (
          <div style={{ marginTop: 14 }}>
            <div style={{
              padding: '10px 12px', borderRadius: 10,
              border: `1px solid ${VERDICT_COLOR[result.verdict] || 'var(--border)'}`,
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
                <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>{t('listingEval.thisListing')}</span>
                <strong className="num" style={{ fontSize: 13 }}>{money(result.listing_per_m2)}/m²</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, marginTop: 2 }}>
                <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                  {t('listingEval.areaAverage', { area: result.area })}
                </span>
                <strong className="num" style={{ fontSize: 13 }}>{money(result.area_per_m2)}/m²</strong>
              </div>
              <p style={{
                fontSize: 13, lineHeight: 1.65, margin: '8px 0 0',
                color: VERDICT_COLOR[result.verdict],
              }}>
                {result.verdict_text}
              </p>
            </div>

            <p style={{ fontSize: 11.5, color: 'var(--text-dim)', lineHeight: 1.6, marginTop: 8 }}>
              {result.caveat}
            </p>

            {/* Closing the loop: if they go through with it, the details they
                just evaluated should not have to be typed again. */}
            <button
              type="button"
              className="btn btn-ghost btn-full"
              style={{ marginTop: 10 }}
              onClick={() => {
                const rawPrice = evaluated?.price ?? digits(form.asking_price)
                const formattedPrice = Number.isFinite(rawPrice)
                  ? new Intl.NumberFormat(pack.locale, { useGrouping: false, maximumFractionDigits: 6 }).format(rawPrice)
                  : ''
                navigate('/holdings', {
                  state: {
                    prefillHolding: {
                      asset_type: 'real_estate',
                      name: `${result.area} · ${evaluated?.size ?? digits(form.size_m2)} m²`,
                      purchase_amount: formattedPrice,
                    },
                  },
                })
              }}
            >
              {t('listingEval.boughtIt')}
            </button>

            <h4 style={{ fontSize: 13, margin: '14px 0 4px' }}>{t('listingEval.askThese')}</h4>
            <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12.5, lineHeight: 1.7 }}>
              {result.questions.map((q, i) => <li key={i} style={{ marginBottom: 5 }}>{q}</li>)}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}
