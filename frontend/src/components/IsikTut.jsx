import { useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import useMarket from '../hooks/useMarket'
import { inflationExample, realReturnExample } from '../utils/inflationExample'

/**
 * "Işık Tut" (hold a light) — firefly-themed jargon tooltip.
 *   <IsikTut term="volatilite" />            → renders the term itself
 *   <IsikTut term="etf">ETF sepeti</IsikTut> → custom display text
 * Tap/click opens a plain-language explanation bubble.
 */
export default function IsikTut({ term, children }) {
  const { t, i18n } = useTranslation()
  const { pack, unit } = useMarket()
  const [open, setOpen] = useState(false)
  const [shiftX, setShiftX] = useState(0)
  const wrapRef = useRef(null)
  const tipRef = useRef(null)
  const tipId = useId()

  useEffect(() => {
    if (!open) return
    const onKey = e => { if (e.key === 'Escape') setOpen(false) }
    const onDown = e => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) setOpen(false)
    }
    window.addEventListener('keydown', onKey)
    document.addEventListener('pointerdown', onDown)
    return () => {
      window.removeEventListener('keydown', onKey)
      document.removeEventListener('pointerdown', onDown)
    }
  }, [open])

  // Keep the tooltip inside the mobile viewport even when the term sits near
  // the left or right edge of a 375px screen.
  useLayoutEffect(() => {
    if (!open || !tipRef.current) return
    const rect = tipRef.current.getBoundingClientRect()
    const pad = 12
    let delta = 0
    if (rect.left < pad) delta = pad - rect.left
    else if (rect.right > window.innerWidth - pad) delta = (window.innerWidth - pad) - rect.right
    if (delta !== 0) setShiftX(prev => prev + delta)
  }, [open])

  // The term is a stable identifier, not display text: printing the key
  // itself put "reel getiri" in the middle of an English sentence. Each
  // entry therefore carries BOTH the word as that language writes it and
  // the explanation behind it.
  const key = 'glossary.' + term.toLowerCase()
  if (!i18n.exists(key + '.text')) return children || term
  const label = t(key + '.label', { defaultValue: term })
  // Entries that work an example need the market's own figures; the rest
  // simply ignore the extra interpolations.
  const explanation = t(key + '.text', { unit, ...inflationExample(pack), ...realReturnExample(pack) })

  return (
    <span ref={wrapRef} style={{ position: 'relative', display: 'inline-block' }}>
      <button
        type="button"
        onClick={() => {
          setShiftX(0)
          setOpen(o => !o)
        }}
        aria-expanded={open}
        aria-describedby={open ? tipId : undefined}
        style={{
          background: 'none', border: 'none', padding: 0, cursor: 'pointer',
          color: 'var(--firefly)', font: 'inherit', fontWeight: 500,
          borderBottom: '1px dashed var(--firefly-dim)',
          transition: 'all 0.2s ease',
        }}
      >
        {children || label}
        <span aria-hidden="true" style={{
          fontSize: '0.75em', marginLeft: 2,
          filter: open ? 'drop-shadow(0 0 6px var(--firefly))' : 'none',
          transition: 'filter 0.3s ease',
        }}>💡</span>
      </button>

      {open && (
        <>
          {/* Tiny light-burst animation */}
          <span aria-hidden="true" style={{
            position: 'absolute', bottom: '120%', left: '50%',
            width: 60, height: 60, borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(245,165,36,0.3) 0%, transparent 70%)',
            transform: 'translate(-50%, 50%)',
            animation: 'pulse 1s ease-out forwards',
            pointerEvents: 'none',
          }} />

          {/* Explanation bubble */}
          <span
            ref={tipRef}
            id={tipId}
            role="tooltip"
            style={{
              position: 'absolute', bottom: '130%', left: '50%',
              transform: `translateX(calc(-50% + ${shiftX}px))`, zIndex: 30,
              width: 'min(260px, calc(100vw - 24px))', padding: '12px 14px', borderRadius: 'var(--radius-sm)',
              background: 'var(--bg-card)',
              border: '1px solid var(--firefly-dim)',
              boxShadow: '0 4px 24px rgba(0,0,0,0.4), 0 0 16px rgba(245,165,36,0.15)',
              fontSize: 13, lineHeight: 1.6, textAlign: 'left',
              display: 'block', color: 'var(--text)',
              animation: 'fade-in 0.2s ease',
            }}
          >
            {/* Title */}
            <span style={{
              display: 'flex', alignItems: 'center', gap: 6,
              marginBottom: 6, fontSize: 'var(--t-micro)', fontWeight: 700,
              color: 'var(--firefly)', textTransform: 'uppercase',
              letterSpacing: '0.05em',
            }}>
              {t('isikTut.label')}
            </span>

            {explanation}
          </span>
        </>
      )}
    </span>
  )
}
