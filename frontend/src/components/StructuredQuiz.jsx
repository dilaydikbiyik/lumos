import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { parseAmount } from '../utils/number'

/**
 * The risk quiz as a form, one question at a time.
 *
 * It replaces nine chat calls with zero. The questions were written down in
 * the system prompt and a frontier model was paid to read them out — one
 * call per answer, on the most restricted tier, roughly ten calls from a
 * fifty-a-day quota before a new user saw anything. Every reported failure
 * lived in that flow: the Turkish sentence in an English session, the
 * nested-JSON profile that returned the wrong object, the cold reads.
 *
 * Deliberately still ONE QUESTION AT A TIME rather than a long form. The
 * pacing is the part that worked — a nervous beginner answering nine things
 * at once is a different experience from answering one, and the reason the
 * conversation was chosen in the first place.
 *
 * Talking is still offered, and phrased as a preference rather than a
 * fallback, because for some people it genuinely is the better way in.
 */
export default function StructuredQuiz({ onComplete, onPreferChat, onStart }) {
  const { t, i18n } = useTranslation()
  const { market, unit, pack } = useMarket()
  const [questions, setQuestions] = useState(null)
  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState({})
  const [draft, setDraft] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  const [loadAttempt, setLoadAttempt] = useState(0)

  useEffect(() => {
    let cancelled = false
    api.get('/profile/questions')
      .then(res => { if (!cancelled) setQuestions(res.data.questions) })
      .catch(() => { if (!cancelled) setError(t('quiz.loadError')) })
    return () => { cancelled = true }
  }, [loadAttempt, t, market, i18n.language])

  // A failed load must not be a dead end: offer a retry and keep the other way in.
  if (error && !questions) {
    return (
      <div style={{ textAlign: 'center', margin: '24px 0' }}>
        <p role="alert" style={{ fontSize: 13, color: 'var(--red)', marginBottom: 12 }}>{error}</p>
        <button type="button" className="btn btn-primary" onClick={() => { setError(null); setLoadAttempt(n => n + 1) }}>
          {t('common.tryAgain')}
        </button>
        <div style={{ marginTop: 14 }}>
          <button
            type="button"
            onClick={onPreferChat}
            style={{
              background: 'none', border: 'none', color: 'var(--text-muted)',
              cursor: 'pointer', font: 'inherit', fontSize: 13, padding: '12px 8px',
              minHeight: 'var(--touch-target)',
            }}
          >
            {t('quiz.preferChat')}
          </button>
        </div>
      </div>
    )
  }
  if (!questions) {
    return <div className="light-loader" style={{ width: 24, height: 24, margin: '40px auto' }} />
  }

  const question = questions[step]
  const isLast = step === questions.length - 1

  async function finish(collected) {
    setSaving(true)
    setError(null)
    try {
      // Already shaped like RiskProfileAnswers — nothing to extract, nothing
      // to parse, no model between the reader's answer and their profile.
      const { data } = await api.post('/profile', collected)
      onComplete?.(data)
    } catch (err) {
      setError(extractErrorMessage(err, t('quiz.saveError')))
      setSaving(false)
    }
  }

  function formatDraft(val) {
    if (val == null) return ''
    if (typeof val === 'number' && Number.isFinite(val)) {
      return new Intl.NumberFormat(pack.locale, {
        useGrouping: false, maximumFractionDigits: 6,
      }).format(val)
    }
    return String(val)
  }

  function advance(value) {
    onStart?.()
    const collected = { ...answers }
    if (value !== undefined && value !== null && value !== '') {
      collected[question.field] = value
    } else {
      delete collected[question.field]
    }
    setAnswers(collected)
    if (isLast) {
      finish(collected)
    } else {
      const nextQ = questions[step + 1]
      const prevAns = collected[nextQ.field]
      setDraft(prevAns != null && nextQ.type !== 'choice' ? formatDraft(prevAns) : '')
      setStep(step + 1)
    }
  }

  function goBack() {
    const prevStep = Math.max(step - 1, 0)
    const prevQ = questions[prevStep]
    const prevAns = answers[prevQ.field]
    setError(null)
    setDraft(prevAns != null && prevQ.type !== 'choice' ? formatDraft(prevAns) : '')
    setStep(prevStep)
  }

  // Checked HERE rather than at the end. The question carries its own bounds
  // (age is 18–100), and the server enforces them — but only on submit, so an
  // out-of-range answer on question seven surfaced as a failure after all
  // nine were done, with nothing pointing at which one was wrong.
  function outOfRange(value) {
    if (value === undefined) return null
    if (question.min != null && value < question.min) return question.min
    if (question.max != null && value > question.max) return question.max
    return null
  }

  function submitTyped(e) {
    e.preventDefault()
    // In the market's notation. Stripping every non-digit read "20,000.00"
    // as 2,000,000 and "250.000,50" as 25,000,050 — straight into the saved
    // budget, income and monthly contribution.
    const typed = String(draft ?? '').trim()
    const parsed = typed ? parseAmount(typed, pack.locale) : undefined
    if (typed && !Number.isFinite(parsed)) {
      // Amount questions have no min/max: the range sentence read
      // "between  and ." for them.
      setError(t('quiz.notANumber'))
      return
    }
    if (question.required && parsed === undefined) {
      setError(t('quiz.notANumber'))
      return
    }
    const value = parsed
    if (value !== undefined && question.type === 'amount') {
      if ((question.required && value <= 0) || (!question.required && value < 0)) {
        setError(t('quiz.notANumber'))
        return
      }
    }
    if (value !== undefined && question.field === 'age' && !Number.isInteger(value)) {
      setError(t('quiz.notANumber'))
      return
    }
    if (outOfRange(value) !== null) {
      setError(t('quiz.outOfRange', { min: question.min, max: question.max }))
      return
    }
    setError(null)
    advance(value)
  }

  return (
    <div className="card">
      {/* Progress as a count, not a bar: "3 of 9" tells a nervous person how
          much is left; a bar only tells them they are not finished. */}
      <p style={{
        fontSize: 12, letterSpacing: '0.1em', textTransform: 'uppercase',
        color: 'var(--firefly)', fontWeight: 700, margin: 0,
      }}>
        {t('quiz.progress', { step: step + 1, total: questions.length })}
      </p>

      <h3 style={{ margin: '8px 0 6px', fontSize: '1.05rem', lineHeight: 1.4 }}>
        {question.title}
      </h3>
      <p style={{ fontSize: 13, lineHeight: 1.65, color: 'var(--text-muted)', marginTop: 0 }}>
        {question.help}
      </p>

      {question.type === 'choice' ? (
        <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
          {question.options.map(option => (
            <button
              key={option.value}
              type="button"
              onClick={() => advance(option.value)}
              disabled={saving}
              style={{
                textAlign: 'left', padding: '10px 12px', borderRadius: 10,
                border: '1px solid var(--border)', background: 'transparent',
                color: 'inherit', font: 'inherit', cursor: 'pointer',
              }}
            >
              <strong style={{ fontSize: 13.5 }}>{option.label}</strong>
              <span style={{ display: 'block', fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>
                {option.help}
              </span>
            </button>
          ))}
        </div>
      ) : (
        <form onSubmit={submitTyped} style={{ display: 'flex', gap: 8, marginTop: 12 }}>
          <input
            className="input"
            value={draft}
            onChange={e => setDraft(e.target.value)}
            inputMode="decimal"
            autoFocus
            placeholder={question.type === 'amount' ? unit : t('quiz.yearsPlaceholder')}
            aria-label={question.title}
            style={{ flex: 1, minWidth: 0 }}
          />
          <button className="btn btn-primary" type="submit" style={{ flexShrink: 0 }} disabled={saving}>
            {saving ? '…' : t('common.next')}
          </button>
        </form>
      )}

      {/* A question the schema lets you skip must be skippable here, or the
          form is stricter than the thing it feeds — and people abandon forms
          that demand what they do not have. */}
      {!question.required && (
        <button
          type="button"
          className="btn btn-ghost btn-full"
          style={{ marginTop: 8 }}
          onClick={() => advance(undefined)}
          disabled={saving}
        >
          {t('quiz.skip')}
        </button>
      )}

      {error && (
        <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 10 }}>
          {error}
        </p>
      )}

      <div style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8,
        marginTop: 14, paddingTop: 12, marginBottom: -12, borderTop: '1px solid var(--border)',
      }}>
        <button
          type="button"
          onClick={goBack}
          disabled={step === 0 || saving}
          style={{
            background: 'none', border: 'none', color: 'var(--text-dim)',
            cursor: step === 0 ? 'default' : 'pointer', font: 'inherit',
            fontSize: 'var(--t-small)', padding: '12px 8px', marginLeft: -8,
            minHeight: 'var(--touch-target)', opacity: step === 0 ? 0.35 : 1,
          }}
        >
          {t('common.back')}
        </button>
        <button
          type="button"
          onClick={onPreferChat}
          style={{
            background: 'none', border: 'none', color: 'var(--text-dim)',
            cursor: 'pointer', font: 'inherit', textAlign: 'right',
            fontSize: 'var(--t-small)', padding: '12px 8px', marginRight: -8,
            minHeight: 'var(--touch-target)',
          }}
        >
          {t('quiz.preferChat')}
        </button>
      </div>
    </div>
  )
}
