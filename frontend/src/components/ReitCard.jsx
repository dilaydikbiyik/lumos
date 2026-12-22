import { Trans, useTranslation } from 'react-i18next'
import Icon from './Icon'
import { CATEGORY_COLORS, withAlpha } from '../utils/palette'

// One asset, one colour: the card wears the same REIT hue as the pie slice.
const REIT = CATEGORY_COLORS.reit

export default function ReitCard({ explanation, allocations = [] }) {
  const { t } = useTranslation()
  const reits = allocations.filter(a => a.category === 'reit')
  return (
    <div className="card" style={{
      borderColor: withAlpha(REIT, 30),
      background: `linear-gradient(135deg, var(--bg-card) 0%, ${withAlpha(REIT, 6)} 100%)`,
    }}>
      <div style={{ display: 'flex', gap: 12, alignItems: 'flex-start' }}>
        <span aria-hidden="true" style={{
          width: 38, height: 38, borderRadius: 10,
          background: withAlpha(REIT, 12),
          border: `1px solid ${withAlpha(REIT, 30)}`,
          display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
          flexShrink: 0,
        }}>
          <Icon name="building" size={20} color={REIT} />
        </span>
        <div>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 8 }}>
            <h3 style={{ fontSize: 15 }}>{t('reit.title')}</h3>
            <span className="badge badge-accent" style={{ fontSize: 11 }}>{t('reit.included')}</span>
          </div>
          <p style={{ fontSize: 13, lineHeight: 1.65, color: 'var(--text-muted)', marginBottom: explanation ? 12 : 0 }}>
            <Trans i18nKey="reit.body" components={[<strong key="a" style={{ color: 'var(--text)' }} />]} />
          </p>
          {reits.length > 0 && (
            <div style={{ fontSize: 12, color: 'var(--text-dim)', marginBottom: explanation ? 12 : 0 }}>
              <Icon name="chart" size={14} />{' '}
              {reits.map((a, i) => (
                <span key={a.ticker}>{i > 0 && ' · '}<strong>{a.name}</strong> ({a.ticker})</span>
              ))}
            </div>
          )}
          {explanation && (
            <div style={{
              fontSize: 13, color: 'var(--text)', lineHeight: 1.65,
              borderLeft: `3px solid ${REIT}`,
              background: withAlpha(REIT, 6), padding: '10px 12px',
              borderRadius: '0 var(--radius-xs) var(--radius-xs) 0',
            }}>
              {explanation}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
