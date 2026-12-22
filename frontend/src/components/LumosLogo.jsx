import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import FireflyMark from './FireflyMark'

/**
 * Lumos brand logo — firefly animation + glowing wordmark.
 * CSS classes: lumos-brand, lumos-wordmark, lumos-firefly
 * "A tiny light guiding through the dark" — the brand story itself.
 */

// Position and motion parameters for the 4 fireflies
const FIREFLIES = [
  { left: '5%',   top: '-85%', dur: '6.5s', delay: '0s',    dx: '16px',  dy: '-12px' },
  { left: '28%',  top: '-70%', dur: '8s',   delay: '0.9s',  dx: '-14px', dy: '-18px' },
  { left: '58%',  top: '-90%', dur: '7s',   delay: '0.4s',  dx: '18px',  dy: '-10px' },
  { left: '82%',  top: '-75%', dur: '9s',   delay: '1.5s',  dx: '-10px', dy: '-20px' },
]

export default function LumosLogo({ size = 22, hero = false }) {
  const navigate = useNavigate()
  const { t } = useTranslation()

  const content = (
    <>
      {/* Firefly icon — vertically centered in compact navbar/sidebar, nudged
          only on the hero variant where roaming fireflies add headroom above. */}
      <FireflyMark
        size={hero ? size * 1.4 : size * 1.25}
        style={{
          filter: 'drop-shadow(0 0 5px rgba(245,165,36,0.45))',
          ...(hero ? { marginTop: '0.55em' } : null),
        }}
      />

      {/* Wordmark (+ roaming fireflies on hero only, keeping the sticky navbar clean) */}
      <div className={`lumos-brand${hero ? ' lumos-brand--hero' : ''}`}>
        <span
          className="lumos-wordmark"
          style={{ fontSize: size * 0.88, lineHeight: 1 }}
        >
          Lumos
        </span>

        {hero && FIREFLIES.map((ff, i) => (
          <span
            key={i}
            className="lumos-firefly"
            style={{
              left: ff.left,
              top: ff.top,
              '--dur': ff.dur,
              '--delay': ff.delay,
              '--dx': ff.dx,
              '--dy': ff.dy,
            }}
            aria-hidden="true"
          />
        ))}
      </div>
    </>
  )

  if (hero) {
    return (
      <div
        className="lumos-logo"
        style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '4px 0' }}
      >
        {content}
      </div>
    )
  }

  return (
    <button
      type="button"
      className="lumos-logo"
      onClick={() => navigate('/')}
      aria-label={`Lumos — ${t('legal.backHome')}`}
      style={{
        display: 'flex', alignItems: 'center', gap: 8,
        background: 'none', border: 'none', cursor: 'pointer', padding: '4px 0',
      }}
    >
      {content}
    </button>
  )
}
