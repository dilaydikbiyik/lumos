import { useState } from 'react'
import api, { extractErrorMessage } from '../utils/api'
import useMarket from '../hooks/useMarket'
import { useTranslation } from 'react-i18next'
import { percent } from '../utils/format'

const SUGGESTION_KEYS = ['whatIf.sug1', 'whatIf.sug2', 'whatIf.sug3']

/**
 * "What if?" assistant — tool-use: the AI never invents the math; it calls
 * the real portfolio engine twice (before/after) and only narrates the diff.
 */
export default function WhatIfAssistant({ riskScore, budget, allocations = [] }) {
  const { t } = useTranslation()
  const { money, unit } = useMarket()
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const nameByTicker = Object.fromEntries(
    allocations.filter(a => a?.ticker && a?.name).map(a => [a.ticker, a.name])
  )

  async function ask(q) {
    if (loading) return
    const text = q || question
    if (!text.trim()) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await api.post('/chat/what-if', {
        question: text, risk_score: riskScore, budget,
      })
      setResult(res.data)
      setQuestion('')
    } catch (err) {
      setError(extractErrorMessage(err, t('whatIf.error')))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4 }}>{t('whatIf.title')}</h3>
      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('whatIf.subtitle')}
      </p>

      <div style={{ display: 'flex', gap: 8, marginBottom: 10 }}>
        <input
          className="input"
          style={{ flex: 1, minWidth: 0 }}
          aria-label={t('whatIf.questionLabel')}
          placeholder={t('whatIf.placeholder', { unit })}
          value={question}
          onChange={e => setQuestion(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter' && !loading) ask() }}
        />
        <button type="button" className="btn btn-primary" style={{ flexShrink: 0 }} onClick={() => ask()} disabled={loading}>
          {loading ? <span className="spinner" style={{ width: 16, height: 16 }} /> : t('whatIf.ask')}
        </button>
      </div>

      {!result && !loading && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {SUGGESTION_KEYS.map(k => (
            <button key={k} type="button" className="btn btn-ghost" style={{ fontSize: 12 }} onClick={() => ask(t(k, { unit }))}>
              {t(k, { unit })}
            </button>
          ))}
        </div>
      )}

      {error && <p role="alert" style={{ color: 'var(--red)', fontSize: 13 }}>{error}</p>}

      <div aria-live="polite">
        {result && !result.understood && (
          <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>
            {t('whatIf.notUnderstood', { unit })}
          </p>
        )}

        {result?.understood && (
          <>
            <p style={{ fontSize: 14, lineHeight: 1.6, marginBottom: 10 }}>{result.answer}</p>
            {result.diff.allocation_changes.length > 0 && (
              <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                {result.diff.allocation_changes.slice(0, 4).map(c => (
                  <div key={c.ticker} style={{ display: 'flex', justifyContent: 'space-between', gap: 8, padding: '3px 0' }}>
                    <span>{nameByTicker[c.ticker] ? `${nameByTicker[c.ticker]} (${c.ticker})` : c.ticker}</span>
                    <span className="num">{percent(c.before_pct)} → {percent(c.after_pct)}</span>
                  </div>
                ))}
              </div>
            )}
            <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 8 }}>
              {money(result.diff.before_budget)} → {money(result.diff.after_budget)} ·{' '}
              {t('whatIf.risk')} {result.diff.before_risk_score} → {result.diff.after_risk_score}
            </p>
          </>
        )}
      </div>
    </div>
  )
}
