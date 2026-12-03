import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import Icon from './Icon'

/**
 * HeadlineEducation — headline-language training.
 * Micro-education card: "what actually happens when you see a MARKET
 * CRASHES headline?". 4 scenarios in a carousel, views tracked in
 * localStorage.
 */

const SCENARIOS = [
  { id: 'headline-crash' },
  { id: 'headline-crash-global' },
  { id: 'headline-gold' },
  { id: 'headline-dolar' },
]

const STORAGE_KEY = 'lumos-seen-headlines'

function getSeenHeadlines() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') } catch { return [] }
}

function markHeadlineSeen(id) {
  const seen = getSeenHeadlines()
  if (!seen.includes(id)) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...seen, id]))
    } catch {
      // Private browsing / quota errors should not break the card
    }
  }
}

export default function HeadlineEducation() {
  const { t } = useTranslation()
  const [idx, setIdx] = useState(() => {
    const seen = getSeenHeadlines()
    const firstUnseen = SCENARIOS.findIndex(s => !seen.includes(s.id))
    return firstUnseen === -1 ? 0 : firstUnseen
  })
  const [dismissed, setDismissed] = useState(false)
  const [, forceRender] = useState(0)

  const scenario = SCENARIOS[idx]
  if (!scenario || dismissed) return null

  const seen = getSeenHeadlines()

  function advance() {
    markHeadlineSeen(scenario.id)
    setIdx((idx + 1) % SCENARIOS.length)
    forceRender(n => n + 1)
  }

  function dismiss() {
    markHeadlineSeen(scenario.id)
    setDismissed(true)
  }

  return (
    <div
      className="card"
      style={{
        background: 'linear-gradient(135deg, var(--bg-card) 0%, rgba(248,113,113,0.03) 100%)',
        border: '1px solid rgba(248,113,113,0.15)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <span style={{
          display: 'inline-flex', alignItems: 'center', gap: 4,
          fontSize: 'var(--t-micro)', fontWeight: 700,
          color: 'var(--red)', textTransform: 'uppercase', letterSpacing: '0.08em',
        }}>
          <Icon name="news" size={12} color="var(--red)" /> {t('headlines.title')}
        </span>
        <button
          type="button"
          onClick={dismiss}
          style={{
            marginLeft: 'auto', marginRight: -12, marginTop: -10, marginBottom: -10,
            background: 'none', border: 'none', color: 'var(--text-dim)',
            cursor: 'pointer', fontSize: 16, borderRadius: 10,
            width: 'var(--touch-target)', height: 'var(--touch-target)',
            display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
          }}
          aria-label={t('common.close')}
        >✕</button>
      </div>

      <p style={{ fontSize: 18, fontWeight: 800, marginBottom: 10 }}>
        {t('headlines.' + scenario.id + '.headline')}
      </p>

      <p style={{ fontSize: 13, color: 'var(--text-muted)', lineHeight: 1.65, marginBottom: 10 }}>
        {t('headlines.' + scenario.id + '.reality')}
      </p>

      <p style={{
        fontSize: 13, fontWeight: 600, lineHeight: 1.5,
        padding: '8px 12px', borderRadius: 'var(--radius-xs)',
        background: 'var(--firefly-dim)', color: 'var(--firefly)',
      }}>
        {t('headlines.' + scenario.id + '.action')}
      </p>

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8, marginTop: 10 }}>
        <span style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}>
          {t('headlines.progress', { seen: seen.length, total: SCENARIOS.length })}
        </span>
        <button
          type="button"
          className="btn btn-ghost"
          onClick={advance}
          aria-label={t('headlines.nextLabel')}
          style={{ fontSize: 'var(--t-small)', minHeight: 'var(--touch-target)', padding: '0 14px' }}
        >
          {t('dailyTip.next')}
        </button>
      </div>
    </div>
  )
}
