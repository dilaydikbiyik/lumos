import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import api from '../utils/api'
import useMarket from '../hooks/useMarket'
import Icon from './Icon'

/**
 * The guided first-investment journey: broker, deposit, first order.
 *
 * The steps were written for Türkiye and keyed by LANGUAGE, so a German
 * reader in the German market was told to check an SPK licence and hand over
 * a Turkish national ID number. That is the language/market confusion this
 * codebase is built to prevent, in the most consequential place it could
 * happen — telling somebody where to open a real account with real money.
 *
 * The steps are country-neutral now. The facts that differ by country — who
 * licenses a broker, what that market's own guidance says — come from the
 * pack, and the pack is the only thing that has to change for a new market.
 *
 * Static content still: no LLM, always available, nothing to hallucinate
 * about a regulated process.
 */

const STEPS = [
  { id: 1, icon: 'landmark' },
  { id: 2, icon: 'clipboard' },
  { id: 3, icon: 'creditCard' },
  { id: 4, icon: 'shoppingBag' },
  { id: 5, icon: 'chart' },
]

export default function BeginnerGuide({ defaultExpanded = false }) {
  const { t, i18n } = useTranslation()
  const { market, pack } = useMarket()
  const [expanded, setExpanded] = useState(defaultExpanded)
  const [activeStep, setActiveStep] = useState(0)
  const [detail, setDetail] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.get('/users/markets/pack')
      .then(res => { if (!cancelled) setDetail(res.data) })
      .catch(() => { /* the neutral steps still read correctly without it */ })
    return () => { cancelled = true }
  }, [market, i18n.language])

  // Named so a missing pack degrades to a readable sentence rather than an
  // empty gap where a regulator's name should be.
  const facts = {
    market: detail?.name || pack?.name || '',
    regulator: detail?.regulator || t('guide.yourRegulator'),
  }

  return (
    <div className="card">
      {/* Header — tap to expand */}
      <button
        type="button"
        aria-expanded={expanded}
        onClick={() => setExpanded(!expanded)}
        style={{
          width: '100%', background: 'none', border: 'none',
          cursor: 'pointer', padding: 0, textAlign: 'left',
          display: 'flex', alignItems: 'center', gap: 10,
          minHeight: 'var(--touch-target)',
        }}
      >
        <Icon name="book" size={18} />
        <div style={{ flex: 1 }}>
          <p style={{ fontSize: 14, fontWeight: 700, color: 'var(--text)' }}>
            {t('guide.title')}
          </p>
          <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 2 }}>
            {t('guide.subtitle', facts)}
          </p>
        </div>
        <span aria-hidden="true" style={{
          color: 'var(--text-dim)', display: 'inline-flex',
          transform: expanded ? 'rotate(180deg)' : 'none',
          transition: 'transform 0.2s ease',
        }}>
          <Icon name="chevronDown" size={16} color="currentColor" />
        </span>
      </button>

      {expanded && (
        <div style={{ marginTop: 14 }}>
          {/* Equal-width 5-step segmented bar */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 6, marginBottom: 14 }}>
            {STEPS.map((s, i) => (
              <button
                key={s.id}
                type="button"
                aria-current={activeStep === i ? 'step' : undefined}
                onClick={() => setActiveStep(i)}
                style={{
                  padding: '0 6px', borderRadius: 'var(--radius-sm)',
                  minHeight: 42,
                  border: `1px solid ${activeStep === i ? 'var(--firefly)' : 'var(--border)'}`,
                  cursor: 'pointer', fontSize: 12, fontWeight: 600,
                  background: activeStep === i ? 'var(--firefly)' : 'var(--bg-input)',
                  color: activeStep === i ? '#0A0B12' : 'var(--text-muted)',
                  transition: 'all 0.2s ease',
                  display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 5,
                }}
              >
                <Icon name={s.icon} size={13} color={activeStep === i ? '#0A0B12' : 'var(--text-muted)'} />
                {s.id}
              </button>
            ))}
          </div>

          {/* Active step */}
          <div style={{
            padding: 16, borderRadius: 'var(--radius-xs)',
            background: 'var(--bg)', border: '1px solid var(--border)',
          }}>
            <p style={{ fontSize: 14, fontWeight: 700, marginBottom: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
              <Icon name={STEPS[activeStep].icon} size={16} />
              <span>{t(`guide.steps.${STEPS[activeStep].id}.title`, facts)}</span>
            </p>
            <p style={{
              fontSize: 13, color: 'var(--text-muted)',
              lineHeight: 1.7, whiteSpace: 'pre-line', marginBottom: 12,
            }}>
              {t(`guide.steps.${STEPS[activeStep].id}.body`, facts)}
            </p>
            {i18n.exists(`guide.steps.${STEPS[activeStep].id}.tip`) && (
              <div style={{
                fontSize: 12, lineHeight: 1.6, padding: '8px 12px',
                background: 'var(--firefly-dim)', borderRadius: 'var(--radius-xs)',
                color: 'var(--text)',
              }}>
                {t(`guide.steps.${STEPS[activeStep].id}.tip`, facts)}
              </div>
            )}
          </div>

          {/* Next/back */}
          <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
            <button
              type="button"
              className="btn btn-ghost"
              style={{ flex: 1, fontSize: 12 }}
              disabled={activeStep === 0}
              onClick={() => setActiveStep(s => s - 1)}
            >
              {t('guide.prev')}
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              style={{ flex: 1, fontSize: 12 }}
              disabled={activeStep === STEPS.length - 1}
              onClick={() => setActiveStep(s => s + 1)}
            >
              {t('guide.next')}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
