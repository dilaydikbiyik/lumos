import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import useMarket from '../hooks/useMarket'
import { inflationExample, realReturnExample } from '../utils/inflationExample'
import Icon from './Icon'

/**
 * Daily tip — one concept per session, a 15-second read.
 * Dismissals are stored in localStorage so the same card never returns.
 */

const TIPS = [
  { id: 'etf', icon: 'layers' },
  { id: 'diversification', icon: 'pieChart' },
  { id: 'inflation', icon: 'trendDown' },
  { id: 'dividend', icon: 'coins' },
  { id: 'reel-return', icon: 'chart' },
  { id: 'liquidity', icon: 'droplet' },
  // Market liquidity — "how fast can I sell this" — was the only kind the
  // app taught. It says nothing about the WRAPPER freezing: a fund closed
  // to trading, a portfolio company in liquidation, the asset inside sound
  // and the money still out of reach. Türkiye learned the difference in
  // September 2026, when the regulator suspended 131 funds at once.
  { id: 'counterparty', icon: 'landmark' },
  { id: 'drawdown', icon: 'activity' },
  { id: 'gold', icon: 'coins' },
  { id: 'patience', icon: 'clock' },
  { id: 'reit', icon: 'building' },
  { id: 'fomo', icon: 'flame' },
  { id: 'cost-avg', icon: 'calendar' },
]

const STORAGE_KEY = 'lumos-learned-tips'

function getSeenTips() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
  } catch {
    return []
  }
}

function markSeen(tipId) {
  const seen = getSeenTips()
  if (!seen.includes(tipId)) {
    seen.push(tipId)
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(seen))
    } catch {
      // Private browsing / quota errors should not break the card
    }
  }
}

export default function DailyTip() {
  const { t } = useTranslation()
  const { pack, unit } = useMarket()
  // Start at the first unseen tip; tapping "Next" marks it learned and advances.
  const [idx, setIdx] = useState(() => {
    const seen = getSeenTips()
    const firstUnseen = TIPS.findIndex(item => !seen.includes(item.id))
    return firstUnseen === -1 ? 0 : firstUnseen
  })
  const [dismissed, setDismissed] = useState(false)
  const [, forceRender] = useState(0)

  const tip = TIPS[idx]
  if (!tip || dismissed) return null

  const progress = getSeenTips().length
  const total = TIPS.length

  function advance() {
    markSeen(tip.id)
    setIdx((idx + 1) % TIPS.length)
    forceRender(n => n + 1) // progress counter reads localStorage
  }

  return (
    <div
      className="card"
      style={{
        background: 'linear-gradient(135deg, var(--bg-card) 0%, rgba(245,165,36,0.04) 100%)',
        border: '1px solid var(--firefly-dim)',
        position: 'relative', overflow: 'hidden',
      }}
    >
      {/* Header: label, count, and full-size close button in one flex row so
          nothing overlaps at any font size or viewport width. */}
      <div style={{
        display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8,
      }}>
        <span style={{
          fontSize: 'var(--t-micro)', fontWeight: 700, color: 'var(--firefly)',
          textTransform: 'uppercase', letterSpacing: '0.08em',
          display: 'inline-flex', alignItems: 'center', gap: 4,
        }}>
          <Icon name="bulb" size={13} /> {t('dailyTip.label')}
        </span>
        <span style={{
          fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginLeft: 'auto',
          flexShrink: 0,
        }}>
          {progress}/{total}
        </span>
        <button
          type="button"
          onClick={() => { markSeen(tip.id); setDismissed(true) }}
          style={{
            background: 'none', border: 'none', color: 'var(--text-dim)',
            cursor: 'pointer', fontSize: 16, lineHeight: 1,
            width: 'var(--touch-target)', height: 'var(--touch-target)',
            display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
            margin: '-10px -12px -10px 0', flexShrink: 0, borderRadius: 10,
          }}
          aria-label={t('common.close')}
        >
          ✕
        </button>
      </div>

      {/* Content */}
      <div style={{ display: 'flex', gap: 12, alignItems: 'flex-start' }}>
        <span aria-hidden="true" style={{
          width: 34, height: 34, borderRadius: 10,
          background: 'rgba(245,165,36,0.1)',
          border: '1px solid rgba(245,165,36,0.22)',
          display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
          flexShrink: 0, marginTop: 2,
        }}>
          <Icon name={tip.icon} size={17} />
        </span>
        <div>
          <p style={{ fontSize: 14, fontWeight: 700, marginBottom: 4 }}>{t(`dailyTip.tips.${tip.id}.title`)}</p>
          <p style={{ fontSize: 13, color: 'var(--text-muted)', lineHeight: 1.65 }}>{t(`dailyTip.tips.${tip.id}.body`, { unit, ...inflationExample(pack), ...realReturnExample(pack) })}</p>
        </div>
      </div>

      <div style={{ marginTop: 10, display: 'flex', justifyContent: 'flex-end' }}>
        <button
          type="button"
          className="btn btn-ghost"
          onClick={advance}
          aria-label={t('dailyTip.nextLabel')}
          style={{ fontSize: 'var(--t-small)', minHeight: 'var(--touch-target)', padding: '0 14px' }}
        >
          {t('dailyTip.next')}
        </button>
      </div>
    </div>
  )
}
