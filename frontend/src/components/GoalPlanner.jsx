import { useState } from 'react'
import api, { extractErrorMessage } from '../utils/api'
import Icon from './Icon'
import useMarket from '../hooks/useMarket'
import { parseAmount } from '../utils/number'
import { Trans, useTranslation } from 'react-i18next'

/**
 * Goal-based investing — turns a goal like "800.000 TL house deposit in
 * 3 years" into a concrete monthly contribution, and warns about the
 * delay implied by the user's current pace.
 */
export default function GoalPlanner() {
  const { t } = useTranslation()
  const { money, pack } = useMarket()
  // A goal example is a market fact like every other amount. It was written
  // into the copy — 800000 in Turkish and English, 80000 in German, one zero
  // short. The pack's property entry threshold is the natural anchor: it is
  // already "the amount at which buying here becomes realistic", which is
  // what most people are saving towards.
  const goalExample = money(pack?.property_entry_threshold ?? 1_000_000)
  const [form, setForm] = useState({ target_amount: '', years: 3, current_savings: '', monthly: '' })
  const [plan, setPlan] = useState(null)
  const [snapshot, setSnapshot] = useState(null)
  const [progress, setProgress] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function run(e) {
    e.preventDefault()
    if (loading) return
    setError(null)
    setProgress(null)
    const targetAmount = parseAmount(form.target_amount, pack.locale)
    const currentSavings = form.current_savings.trim() === '' ? 0 : parseAmount(form.current_savings, pack.locale)
    const hasMonthly = form.monthly.trim() !== ''
    const monthlyAmount = hasMonthly ? parseAmount(form.monthly, pack.locale) : null
    if (!(targetAmount > 0) || !Number.isFinite(currentSavings) || currentSavings < 0
        || (hasMonthly && (!Number.isFinite(monthlyAmount) || monthlyAmount < 0))) {
      setError(t('goal.error'))
      return
    }
    setLoading(true)
    try {
      const body = {
        target_amount: targetAmount,
        years: Number(form.years),
        current_savings: currentSavings,
      }
      const res = await api.post('/planning/goal-plan', body)
      setPlan(res.data)
      setSnapshot({ targetAmount, years: body.years, monthlyAmount })

      // If the user told us what they actually save monthly, check drift
      // "0" is a real answer (saving nothing), not "not given".
      if (hasMonthly) {
        const drift = await api.post('/planning/goal-progress', {
          target_amount: body.target_amount,
          years_remaining: body.years,
          current_savings: body.current_savings,
          actual_monthly_contribution: monthlyAmount,
        })
        setProgress(drift.data)
      }
    } catch (err) {
      setError(extractErrorMessage(err, t('goal.error')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>{t('goal.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('goal.subtitle')}
      </p>
      <form onSubmit={run} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        <input
          className="input"
          type="text"
          inputMode="decimal"
          placeholder={t('goal.targetPlaceholder', { example: goalExample })}
          aria-label={t('goal.targetPlaceholder', { example: goalExample })}
          required
          value={form.target_amount}
          onChange={e => setForm({ ...form, target_amount: e.target.value })}
        />
        <div style={{ display: 'flex', gap: 8 }}>
          <select className="input" style={{ flex: 1 }} value={form.years}
                  aria-label={t('goal.selectYears')}
                  onChange={e => setForm({ ...form, years: e.target.value })}>
            {[1, 2, 3, 5, 10].map(y => <option key={y} value={y}>{t('goal.withinYears', { n: y })}</option>)}
          </select>
          <input
            className="input"
            type="text"
            inputMode="decimal"
            placeholder={t('goal.savingsPlaceholder')}
            aria-label={t('goal.savingsPlaceholder')}
            style={{ flex: 1 }}
            value={form.current_savings}
            onChange={e => setForm({ ...form, current_savings: e.target.value })}
          />
        </div>
        <input
          className="input"
          type="text"
          inputMode="decimal"
          placeholder={t('goal.monthlyPlaceholder')}
          aria-label={t('goal.monthlyPlaceholder')}
          value={form.monthly}
          onChange={e => setForm({ ...form, monthly: e.target.value })}
        />
        <button className="btn btn-primary" type="submit" disabled={loading}>
          {loading ? <span className="spinner" style={{ width: 18, height: 18 }} /> : t('goal.plan')}
        </button>
      </form>

      <div aria-live="polite">
        {plan && snapshot && (
          <div style={{ marginTop: 14 }}>
            {plan.already_on_track ? (
              <p style={{ fontSize: 14, color: 'var(--green)' }}>
                {t('goal.alreadyOnTrack')}
              </p>
            ) : (
              <p style={{ fontSize: 14 }}>
                <Trans i18nKey="goal.needMonthly"
                       values={{ amount: money(plan.monthly_contribution) }}
                       components={[<strong key="a" style={{ fontSize: 17 }} />]} />
              </p>
            )}

            {plan.target_real_value != null && (
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 8, lineHeight: 1.5 }}>
                ℹ️ <Trans i18nKey="goal.realValueNote"
                          values={{
                            inflation: plan.annual_inflation_pct,
                            target: money(snapshot.targetAmount),
                            real: money(plan.target_real_value),
                          }}
                          components={[<strong key="a" />]} />
              </p>
            )}

            {/* "What is this based on?" — every other engine in the app shows
                its formula; this one quietly did not, and a user asked. */}
            <details style={{ marginTop: 10 }}>
              <summary style={{ cursor: 'pointer', fontSize: 'var(--t-micro)', color: 'var(--text-dim)', minHeight: 'var(--touch-target)', display: 'flex', alignItems: 'center' }}>
                {t('goal.howTitle')}
              </summary>
              <div style={{
                marginTop: 6, fontSize: 'var(--t-micro)', color: 'var(--text-muted)', lineHeight: 1.7,
              }}>
                <p>{t('goal.howBody', {
                  growth: plan.annual_growth_pct,
                  inflation: plan.annual_inflation_pct,
                  months: plan.months ?? Math.round(snapshot.years * 12),
                })}</p>
                <p style={{ marginTop: 6, fontFamily: 'ui-monospace, SFMono-Regular, monospace' }}>
                  {t('goal.howFormula')}
                </p>
                <p style={{ marginTop: 6 }}>{t('goal.howCaveat')}</p>
              </div>
            </details>

            {progress && (
              <div style={{ marginTop: 10, padding: 10, borderRadius: 10, border: '1px solid var(--border)' }}>
                <div style={{ fontSize: 13, marginBottom: 6 }}>
                  {t('goal.atYourPace', { amount: money(snapshot.monthlyAmount ?? 0) })}
                </div>
                {progress.on_track ? (
                  <p style={{ fontSize: 14, color: 'var(--green)' }}>{t('goal.onTrack')}</p>
                ) : progress.reachable === false ? (
                  <p style={{ fontSize: 14, color: 'var(--red)', display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Icon name="clock" size={15} color="var(--red)" />
                    <span>{t('goal.unreachable')}</span>
                  </p>
                ) : (
                  <p style={{ fontSize: 14, color: 'var(--red)', display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Icon name="clock" size={15} color="var(--red)" />
                    <span>
                      <Trans i18nKey="goal.delayed" values={{ months: progress.delay_months }}
                             components={[<strong key="a" />]} />
                    </span>
                  </p>
                )}
                <div style={{ marginTop: 8, height: 8, borderRadius: 4, background: 'var(--border)', overflow: 'hidden' }}>
                  <div style={{
                    width: `${progress.progress_pct}%`, height: '100%',
                    background: 'linear-gradient(90deg, var(--accent), var(--green))',
                  }} />
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>{t('goal.progress', { pct: progress.progress_pct })}</div>
              </div>
            )}
          </div>
        )}
      </div>
      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>{error}</p>}
    </div>
  )
}
