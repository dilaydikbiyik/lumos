import { useEffect, useRef, useState } from 'react'
import useScrollDirection from '../hooks/useScrollDirection'
import Icon from './Icon'
import { useAuth } from '@clerk/clerk-react'
import api, { setAuthToken } from '../utils/api'
import { useTranslation } from 'react-i18next'

/**
 * Panic Button — press it when a market drop makes you want to sell everything.
 * Purpose is behavioural, not decorative: a deliberate pause before an
 * irreversible decision. Panic-selling into a fall is the single most common
 * and most expensive mistake retail investors make.
 *
 * 3 stages: a short forced pause → profile-based facts → an honest
 * "the decision is yours" close. No dark patterns: we never block selling.
 */
export default function PanicButton() {
  const { t } = useTranslation()
  const { getToken } = useAuth()
  const tucked = useScrollDirection()
  const [open, setOpen] = useState(false)
  const [stage, setStage] = useState('pause')     // pause | coach | done
  const [coach, setCoach] = useState(null)
  const [closing, setClosing] = useState(null)
  const [resolving, setResolving] = useState(false)
  const [secondsLeft, setSecondsLeft] = useState(10)
  const fabRef = useRef(null)
  const closeRef = useRef(null)

  // Never a trap: Escape closes in every stage, focus moves into the dialog on
  // open and back to the lifebuoy on close.
  function close() {
    setOpen(false)
    fabRef.current?.focus()
  }

  useEffect(() => {
    if (!open) return
    closeRef.current?.focus()
    const onKey = e => {
      if (e.key !== 'Escape') return
      setOpen(false)
      fabRef.current?.focus()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  // Pause stage: a 10-second countdown before the facts appear. The wait is
  // the point — it breaks the reflex to act instantly. Skippable.
  // All state transitions live in the timeout callback (never synchronously
  // in the effect body — react-hooks/set-state-in-effect).
  useEffect(() => {
    if (!open || stage !== 'pause') return
    const t = setTimeout(() => {
      if (secondsLeft <= 1) setStage('coach')
      else setSecondsLeft(secondsLeft - 1)
    }, 1000)
    return () => clearTimeout(t)
  }, [open, stage, secondsLeft])

  async function press() {
    setOpen(true)
    setStage('pause')
    setSecondsLeft(10)
    setCoach(null)
    setClosing(null)
    setResolving(false)
    try {
      setAuthToken(await getToken())
      const res = await api.post('/coach/panic', {})
      setCoach(res.data)
    } catch {
      setCoach({
        message: t('panic.fallbackMessage'),
        facts: [t('panic.fallbackFact')],
      })
    }
  }

  async function resolve(choice) {
    if (resolving) return
    setResolving(true)
    try {
      setAuthToken(await getToken())
      const res = await api.post('/coach/panic', { resolution: choice })
      setClosing(res.data.message)
    } catch {
      setClosing(t('panic.fallbackClosing'))
    } finally {
      setResolving(false)
    }
    setStage('done')
  }

  return (
    <>
      {/* Floating panic button — left side, above the bottom nav */}
      <button
        ref={fabRef}
        type="button"
        onClick={press}
        aria-label={t('panic.openLabel')}
        className={`fab fab-panic ${tucked ? "fab-tucked" : ""}`}
        style={{
          background: 'var(--bg-card)', border: '1px solid var(--firefly-dim)',
          boxShadow: '0 4px 18px rgba(245,165,36,0.18)',
        }}
      >
        <Icon name="lifebuoy" size={24} />
      </button>

      {open && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={t('panic.openLabel')}
          style={{
            position: 'fixed', inset: 0, zIndex: 200,   /* above the bottom nav (100), as .advisor-overlay */
            background: 'rgba(6,7,12,0.94)', backdropFilter: 'blur(6px)',
            display: 'flex', flexDirection: 'column', alignItems: 'center',
            padding: 'max(64px, calc(env(safe-area-inset-top) + 48px)) 24px max(24px, env(safe-area-inset-bottom))',
            textAlign: 'center',
            overflowY: 'auto',
          }}
        >
          <button
            ref={closeRef}
            type="button"
            onClick={close}
            aria-label={t('common.close')}
            style={{
              position: 'absolute', top: 'max(12px, env(safe-area-inset-top))', right: 12,
              width: 'var(--touch-target)', height: 'var(--touch-target)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              background: 'none', border: 'none', borderRadius: 10,
              color: 'var(--text-muted)', cursor: 'pointer', fontSize: 18,
            }}
          >✕</button>

          {stage === 'pause' && (
            <div style={{ margin: 'auto 0', width: '100%', maxWidth: 360 }}>
              <div style={{
                fontSize: 44, fontWeight: 700, fontVariantNumeric: 'tabular-nums',
                color: 'var(--firefly)',
              }}>
                {secondsLeft}
              </div>
              <p style={{ fontSize: 17, fontWeight: 600, marginTop: 18 }}>
                {t('panic.pauseTitle')}
              </p>
              <p style={{ fontSize: 14, color: 'var(--text-muted)', marginTop: 8, lineHeight: 1.6 }}>
                {t('panic.pauseBody')}
              </p>
              <button type="button" className="btn btn-ghost" style={{ marginTop: 24, fontSize: 13 }}
                      onClick={() => setStage('coach')}>
                {t('panic.showNow')}
              </button>
            </div>
          )}

          {/* Cold server: the facts may still be on their way. Never a blank screen. */}
          {stage === 'coach' && !coach && (
            <div role="status" style={{ margin: 'auto 0' }}>
              <div className="light-loader" style={{ width: 28, height: 28, margin: '0 auto' }} />
              <p style={{ fontSize: 14, color: 'var(--text-muted)', marginTop: 14 }}>
                {t('panic.loading')}
              </p>
            </div>
          )}

          {stage === 'coach' && coach && (
            <div style={{ maxWidth: 460, width: '100%', margin: 'auto 0' }}>
              <p style={{
                fontSize: 12, fontWeight: 700, letterSpacing: '0.08em',
                textTransform: 'uppercase', color: 'var(--firefly)', marginBottom: 14,
              }}>
                {t('panic.yourSituation')}
              </p>
              <p style={{ fontSize: 15, lineHeight: 1.7, marginBottom: 18 }}>{coach.message}</p>
              <div style={{ textAlign: 'left', display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 22 }}>
                {coach.facts?.map((f, i) => (
                  <div key={i} style={{ display: 'flex', gap: 8, fontSize: 13, color: 'var(--text-muted)' }}>
                    <span style={{ color: 'var(--firefly)' }}>•</span>
                    <span>{f}</span>
                  </div>
                ))}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <button type="button" className="btn btn-primary btn-full" disabled={resolving} onClick={() => resolve('held')}>
                  {t('panic.stickToPlan')}
                </button>
                <button type="button" className="btn btn-ghost btn-full" disabled={resolving} onClick={() => resolve('still_worried')}>
                  {t('panic.stillWorried')}
                </button>
              </div>
            </div>
          )}

          {stage === 'done' && (
            <div style={{ maxWidth: 420, width: '100%', margin: 'auto 0' }}>
              <p style={{ fontSize: 15, lineHeight: 1.7, marginBottom: 22 }}>{closing}</p>
              <button type="button" className="btn btn-primary btn-full" onClick={close}>
                {t('common.close')}
              </button>
            </div>
          )}
        </div>
      )}
    </>
  )
}
