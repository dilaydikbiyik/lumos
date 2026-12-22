import { useEffect, useState } from 'react'
import useMarket from '../hooks/useMarket'
import api from '../utils/api'
import RoleAlternatives from './RoleAlternatives'
import { Trans, useTranslation } from 'react-i18next'
import { percentFromWeight } from '../utils/format'

const BAND_SENTENCE = {
  conservative: 'rationale.lowBand',
  balanced: 'rationale.midBand',
  growth: 'rationale.highBand',
  aggressive: 'rationale.highBand',
}

/**
 * "Why this allocation?" — the engine's deterministic rationale.
 * No black box: the formula, each asset's role/weight reasoning and
 * every DROPPED asset (with its reason) are visible — no silent pruning.
 */
export default function AllocationRationale({ portfolio }) {
  const { t, i18n } = useTranslation()
  const { market, money } = useMarket()
  const logic = portfolio?.metadata?.allocation_logic
  const [alternatives, setAlternatives] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.get('/planning/alternatives')
      .then(res => { if (!cancelled) setAlternatives(res.data) })
      .catch(() => { /* supporting content; the allocation stands without it */ })
    return () => { cancelled = true }
  }, [market, i18n.language])

  if (!portfolio?.allocations?.length) return null

  return (
    <div className="card">
      <h3 style={{ marginBottom: 4, fontSize: 15 }}>{t('rationale.title')}</h3>
      <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 12 }}>
        {t('rationale.subtitle')}
      </p>

      {logic && (
        <div style={{
          padding: '12px 14px', borderRadius: 10, marginBottom: 12,
          background: 'var(--bg-input)', fontSize: 'var(--t-small)', lineHeight: 1.65,
        }}>
          <p style={{ marginBottom: 10 }}>
            <Trans i18nKey="rationale.intro" values={{ score: portfolio.risk_score }}
                   components={[<strong key="a" />]} />
          </p>

          <div style={{ display: 'flex', gap: 10, marginBottom: 10 }}>
            <span style={{
              flexShrink: 0, width: 22, height: 22, borderRadius: '50%',
              background: 'var(--firefly-dim)', color: 'var(--firefly)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 'var(--t-micro)', fontWeight: 700,
            }}>1</span>
            <div>
              <Trans i18nKey="rationale.step1" values={{ pct: logic.defensive_target_pct }}
                     components={[<strong key="a" />, <br key="b" />, <strong key="c" />]} />
            </div>
          </div>

          <div style={{ display: 'flex', gap: 10 }}>
            <span style={{
              flexShrink: 0, width: 22, height: 22, borderRadius: '50%',
              background: 'var(--firefly-dim)', color: 'var(--firefly)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 'var(--t-micro)', fontWeight: 700,
            }}>2</span>
            <div>
              <Trans i18nKey="rationale.step2" values={{ pct: logic.growth_target_pct }}
                     components={[<strong key="a" />, <br key="b" />]} />{' '}
              {/* The server's band key; a portfolio cached before it was sent has none. */}
              {BAND_SENTENCE[logic.risk_band] && t(BAND_SENTENCE[logic.risk_band])}
            </div>
          </div>

          {/* The exact formula stays one tap away: plain language for everyone,
              full transparency for anyone who wants to check the arithmetic. */}
          {logic.formula && (
            <details style={{ marginTop: 10 }}>
              <summary style={{
                cursor: 'pointer', fontSize: 'var(--t-micro)', color: 'var(--text-dim)',
                minHeight: 'var(--touch-target)', display: 'flex', alignItems: 'center',
              }}>
                {t('rationale.showFormula')}
              </summary>
              <div style={{
                marginTop: 6, fontSize: 'var(--t-micro)', color: 'var(--text-muted)',
                lineHeight: 1.6, fontFamily: 'ui-monospace, SFMono-Regular, monospace',
              }}>
                {logic.formula}
                <div style={{ marginTop: 4 }}>{t('rationale.alphaNote', { alpha: logic.alpha })}</div>
              </div>
            </details>
          )}
        </div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {portfolio.allocations.map(a => (
          <div key={a.ticker} style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
            <span style={{
              minWidth: 52, textAlign: 'center', padding: '3px 6px',
              borderRadius: 8, fontSize: 12, fontWeight: 700,
              background: 'var(--firefly-dim)', color: 'var(--firefly)',
            }}>
              {percentFromWeight(a.weight)}
            </span>
            <div style={{ fontSize: 13, lineHeight: 1.5, minWidth: 0 }}>
              <strong>{a.name}</strong>
              <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{a.explanation}</div>
              <RoleAlternatives role={alternatives?.roles?.[a.ticker]} ticker={a.ticker} />
            </div>
          </div>
        ))}
      </div>

      {logic?.dropped?.length > 0 && (
        <div style={{ marginTop: 14, paddingTop: 10, borderTop: '1px dashed var(--border)' }}>
          <p style={{ fontSize: 12, fontWeight: 700, marginBottom: 6, color: 'var(--text-muted)' }}>
            {t('rationale.droppedTitle', { count: portfolio.allocations.length })}
          </p>
          {logic.dropped.map((d, i) => (
            <p key={i} style={{ fontSize: 12, color: 'var(--text-dim)', lineHeight: 1.55 }}>
              • <strong>{d.ticker}</strong> {t('rationale.wouldBe', { pct: d.weight_pct })}: {d.reason}
            </p>
          ))}
        </div>
      )}

      <p style={{ fontSize: 'var(--t-micro)', color: 'var(--text-dim)', marginTop: 10, lineHeight: 1.6 }}>
        {t('rationale.footer', {
          budget: money(portfolio.budget),
          cap: logic?.position_cap ?? '—',
          minPct: logic?.min_weight_pct ?? 8,
        })}
      </p>
    </div>
  )
}
