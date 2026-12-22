import { useState } from 'react'
import AppHeader from '../components/AppHeader'
import Icon from '../components/Icon'
import { useNavigate } from 'react-router-dom'
import api from '../utils/api'
import { useTranslation } from 'react-i18next'
import { withRetry } from '../utils/retry'

const PATHS = [
  { id: 'stocks',      icon: 'trendUp', accent: '#5B8EF0', color: 'rgba(91,142,240,0.15)',  border: 'rgba(91,142,240,0.35)' },
  { id: 'real_estate', icon: 'home',    accent: '#3DD68C', color: 'rgba(61,214,140,0.12)',  border: 'rgba(61,214,140,0.32)' },
  { id: 'hybrid',      icon: 'scale',   accent: '#F5A524', color: 'rgba(245,165,36,0.12)',  border: 'rgba(245,165,36,0.4)'  },
  { id: 'undecided',   icon: 'compass', accent: '#7C6FF7', color: 'rgba(124,111,247,0.12)', border: 'rgba(124,111,247,0.32)' },
]

export default function PathSelectionPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [saving, setSaving] = useState(null)
  const [hovered, setHovered] = useState(null)

  function choose(pathId) {
    setSaving(pathId)
    // Move on instantly — a cold-started backend can take 30-60s, and the
    // save is not worth blocking the UI on. But it is not optional either:
    // the portfolio follows the path and the next app open resumes from it
    // (utils/homeRoute), and a single attempt lost the choice silently
    // whenever the server was waking. It retries in the background.
    withRetry(() => api.patch('/users/me/investment-path', { investment_path: pathId }),
              { tries: 5, delayMs: 3000 }).catch(() => {})
    navigate('/fear-check-in')
  }

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ maxWidth: 560, margin: '0 auto' }}>
        {/* Header */}
        <div style={{ marginBottom: 28 }}>
          <p style={{
            fontSize: 12, letterSpacing: '0.12em', textTransform: 'uppercase',
            color: 'var(--firefly)', fontWeight: 700, marginBottom: 8,
          }}>
            {t('path.step')}
          </p>
          <h2 style={{ marginBottom: 8 }}>{t('path.title')}</h2>
          <p style={{ fontSize: 13 }}>
            {t('path.subtitle')}
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {PATHS.map((p) => {
            const isHovered = hovered === p.id
            const isSaving = saving === p.id
            const isDimmed = saving !== null && saving !== p.id

            return (
              <button
                key={p.id}
                type="button"
                onClick={() => choose(p.id)}
                disabled={saving !== null}
                onMouseEnter={() => setHovered(p.id)}
                onMouseLeave={() => setHovered(null)}
                style={{
                  color: 'var(--text)',
                  textAlign: 'left',
                  cursor: saving !== null ? 'default' : 'pointer',
                  display: 'flex',
                  gap: 16,
                  alignItems: 'center',
                  padding: '18px 20px',
                  borderRadius: 'var(--radius)',
                  border: `1.5px solid ${isHovered || isSaving ? p.border : 'var(--border)'}`,
                  background: isHovered || isSaving ? p.color : 'var(--bg-card)',
                  opacity: isDimmed ? 0.4 : 1,
                  transition: 'all 0.2s ease',
                  transform: isHovered && !saving ? 'translateX(4px)' : 'translateX(0)',
                  boxShadow: isHovered && !saving
                    ? `0 4px 24px ${p.color}`
                    : '0 2px 12px rgba(0,0,0,0.3)',
                  position: 'relative',
                  overflow: 'hidden',
                }}
              >
                {/* Icon badge */}
                <span aria-hidden="true" style={{
                  width: 40, height: 40, borderRadius: 10,
                  background: p.color,
                  border: `1px solid ${p.border}`,
                  display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
                  flexShrink: 0,
                  transition: 'transform 0.2s ease',
                  transform: isHovered ? 'scale(1.06)' : 'scale(1)',
                }}>
                  <Icon name={p.icon} size={20} color={p.accent} />
                </span>

                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 3 }}>
                    <strong style={{ fontSize: 15 }}>{t('path.options.' + p.id + '.title')}</strong>
                  </div>
                  <span style={{ fontSize: 13, color: 'var(--text-muted)', lineHeight: 1.5 }}>
                    {t('path.options.' + p.id + '.desc')}
                  </span>
                </div>

                {/* Arrow or spinner */}
                <span style={{
                  fontSize: 18,
                  color: isHovered ? p.border : 'var(--text-dim)',
                  transition: 'all 0.2s',
                  transform: isHovered ? 'translateX(3px)' : 'translateX(0)',
                  flexShrink: 0,
                }}>
                  {isSaving
                    ? <span className="spinner" style={{ width: 18, height: 18 }} />
                    : '→'
                  }
                </span>
              </button>
            )
          })}
        </div>
      </div>
    </div>
  )
}
