import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@clerk/clerk-react'
import { getMe } from '../utils/api'
import { hasRememberedProfile, homeRoute, rememberProfile } from '../utils/homeRoute'
import LumosLogo from '../components/LumosLogo'
import { SignInButton, SignedIn, SignedOut, UserButton } from '@clerk/clerk-react'
import DisclaimerModal from '../components/DisclaimerModal'
import Icon from '../components/Icon'
import useMarket from '../hooks/useMarket'
import { realReturnExample } from '../utils/inflationExample'
import { isInAppBrowser } from '../utils/inAppBrowser'
import { readFlag, writeFlag } from '../utils/storage'
import LanguageSwitcher from '../components/LanguageSwitcher'
import { Trans, useTranslation } from 'react-i18next'

// 10 fireflies — drift toward the title
// Each with its own start position, duration and motion vector
const FIREFLY_CONFIG = [
  { left: '8%',  top: '60%', size: '5px', dur: '3.2s', delay: '0.0s', dx: '-12px', dy: '-55px' },
  { left: '20%', top: '75%', size: '4px', dur: '2.8s', delay: '0.18s',dx: '8px',   dy: '-70px' },
  { left: '35%', top: '80%', size: '6px', dur: '3.5s', delay: '0.36s',dx: '-6px',  dy: '-65px' },
  { left: '48%', top: '70%', size: '4px', dur: '2.6s', delay: '0.54s',dx: '15px',  dy: '-60px' },
  { left: '62%', top: '78%', size: '5px', dur: '3.1s', delay: '0.72s',dx: '-10px', dy: '-72px' },
  { left: '72%', top: '65%', size: '4px', dur: '2.9s', delay: '0.90s',dx: '6px',   dy: '-58px' },
  { left: '83%', top: '72%', size: '5px', dur: '3.4s', delay: '1.08s',dx: '-14px', dy: '-68px' },
  { left: '14%', top: '55%', size: '3px', dur: '2.7s', delay: '1.26s',dx: '10px',  dy: '-48px' },
  { left: '55%', top: '85%', size: '4px', dur: '3.6s', delay: '1.44s',dx: '-8px',  dy: '-78px' },
  { left: '90%', top: '60%', size: '5px', dur: '3.0s', delay: '1.62s',dx: '-16px', dy: '-52px' },
]

const FEATURES = [
  { icon: 'trendUp',  key: 'realReturn' },
  { icon: 'home',     key: 'realEstate' },
  { icon: 'lifebuoy', key: 'panic' },
]

// Long enough that a warm backend always answers first, short enough that
// nobody watches a dead button while a sleeping one wakes up.
const PROFILE_CHECK_TIMEOUT_MS = 2500

export default function OnboardingPage() {
  const { pack } = useMarket()
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { userId, isLoaded, isSignedIn } = useAuth()

  // Where this reader belongs (utils/homeRoute): a finished profile goes
  // home, an unfinished intro resumes at its first open step. The device
  // flag answers at once; the server is asked only when it is missing.
  async function resolveHome({ timeoutMs }) {
    if (hasRememberedProfile(userId)) return '/dashboard'
    const res = await Promise.race([
      getMe(),
      new Promise((_, reject) => setTimeout(() => reject(new Error('slow')), timeoutMs)),
    ])
    if (res.data?.risk_score != null) rememberProfile(userId)
    return homeRoute(res.data)
  }

  // A signed-in reader opening the app does not see the marketing page:
  // they go straight to where they belong. The page stays for signed-out
  // visitors, and for the first open on a device that has not yet accepted
  // the disclaimer — it is shown there and must be agreed to once.
  const [gaveUp, setGaveUp] = useState(false)
  const disclaimerAccepted = readFlag('lumos-disclaimer-ok') === '1'
  const routing = isLoaded && isSignedIn && disclaimerAccepted && !gaveUp
  useEffect(() => {
    if (!routing) return
    let cancelled = false
    // Longer than the button's wait: nothing else is on screen, and a free
    // instance waking from sleep can take this long. If it gives up, the
    // landing page and its Start button are the honest fallback.
    resolveHome({ timeoutMs: 8000 })
      .then(dest => { if (!cancelled) navigate(dest, { replace: true }) })
      .catch(() => { if (!cancelled) setGaveUp(true) })
    return () => { cancelled = true }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [routing])

  async function continueFromHero() {
    // The button used to await this request with no pending state, so on a
    // free instance waking from sleep it sat dead for the better part of a
    // minute. Two changes: it says it is working, and it stops waiting.
    setChecking(true)
    try {
      navigate(await resolveHome({ timeoutMs: PROFILE_CHECK_TIMEOUT_MS }))
      return
    } catch {
      // The server could not say. A visitor who is not signed in starts the
      // intro (sign-in comes first on the way). A signed-in reader goes to
      // the dashboard: sending them into the intro let someone with a
      // profile re-answer the quiz over it, and the dashboard already offers
      // the quiz to anyone who has none.
    } finally {
      setChecking(false)
    }
    navigate(isSignedIn ? '/dashboard' : '/path')
  }
  const [checking, setChecking] = useState(false)

  // Accepted once per device — re-prompting on every visit numbs the warning
  const [showDisclaimer, setShowDisclaimer] = useState(
    () => readFlag('lumos-disclaimer-ok') !== '1',
  )
  const acceptDisclaimer = () => {
    writeFlag('lumos-disclaimer-ok', '1')
    setShowDisclaimer(false)
  }

  if (routing) {
    return (
      <div className="page" style={{ alignItems: 'center', justifyContent: 'center', gap: 14 }}>
        <div className="light-loader" style={{ width: 20, height: 20 }} />
        <p role="status" style={{ fontSize: 'var(--t-small)', color: 'var(--text-muted)' }}>
          {t('common.loading')}
        </p>
      </div>
    )
  }

  return (
    <div className="page">
      {/* Navbar */}
      {/* The language picker lived only in the signed-in sidebar, so the one
          page everybody sees first — the one you land on before signing in —
          had no way to change it. */}
      <header className="navbar">
        <LumosLogo />
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginLeft: 'auto' }}>
          <LanguageSwitcher compact />
          <SignedIn><UserButton afterSignOutUrl="/" /></SignedIn>
        </div>
      </header>

      <div
        className="page-content"
        style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', flex: 1 }}
      >
        {/* ── Hero Section ── */}
        <div style={{ textAlign: 'center', padding: '40px 0 48px', position: 'relative' }}>

          {/* Firefly particles — drift toward the title */}
          <div className="fireflies" aria-hidden="true">
            {FIREFLY_CONFIG.map((ff, i) => (
              <span
                key={i}
                style={{
                  left: ff.left,
                  top: ff.top,
                  '--size':  ff.size,
                  '--dur':   ff.dur,
                  '--delay': ff.delay,
                  '--dx':    ff.dx,
                  '--dy':    ff.dy,
                }}
              />
            ))}
          </div>

          {/* Logo large + in hero mode */}
          <div style={{ marginBottom: 28, display: 'flex', justifyContent: 'center' }}>
            <LumosLogo size={48} hero={true} />
          </div>

          {/* Marka manifestosu */}
          <p style={{
            fontSize: 14,
            color: 'var(--text-dim)',
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            fontWeight: 600,
            marginBottom: 16,
          }}>
            {t('onboarding.tagline')}
          </p>

          <h1 style={{ marginBottom: 16 }}>
            {t('onboarding.heroPrefix')}{' '}
            <span className="gradient-text">{t('onboarding.heroHighlight')}</span>
          </h1>

          <p style={{ fontSize: 'var(--t-body)', maxWidth: 360, margin: '0 auto 20px', lineHeight: 1.7 }}>
            {t('onboarding.heroBody')}
          </p>

          {/* Trust strip — the concrete, checkable claims behind the promise */}
          <div style={{
            display: 'flex', flexWrap: 'wrap', gap: '6px 10px', justifyContent: 'center',
            maxWidth: 380, margin: '0 auto 32px',
          }}>
            {['centralBank', 'housing', 'livePrices', 'formula'].map(k => (
              <span key={k} style={{
                fontSize: 'var(--t-micro)', color: 'var(--text-muted)',
                border: '1px solid var(--border)', borderRadius: 999,
                padding: '4px 10px', background: 'var(--bg-card)',
              }}>{t('onboarding.trust.' + k)}</span>
            ))}
          </div>

          <SignedOut>
            {isInAppBrowser() && (
              <div style={{
                maxWidth: 320, margin: '0 auto 12px', padding: '10px 14px',
                borderRadius: 'var(--radius-xs)', border: '1px solid var(--border)',
                background: 'var(--bg-input)', fontSize: 12.5, lineHeight: 1.6,
                color: 'var(--text-muted)', textAlign: 'left',
              }}>
                <Trans i18nKey="onboarding.inAppBrowser" components={[null, <strong key="s" />]} />
              </div>
            )}
            <SignInButton mode="modal">
              <button
                className="btn btn-primary"
                style={{ maxWidth: 320, width: '100%', margin: '0 auto', fontSize: 16, display: 'flex' }}
              >
                {t('common.start')}
              </button>
            </SignInButton>
          </SignedOut>

          <SignedIn>
            <button
              className="btn btn-primary"
              style={{
                maxWidth: 320, width: '100%', margin: '0 auto', fontSize: 16,
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
              }}
              onClick={continueFromHero}
              disabled={checking}
            >
              {checking && <span className="spinner" style={{ width: 16, height: 16 }} />}
              {t('common.continue')}
            </button>
          </SignedIn>
        </div>

        {/* Glow separator */}
        <div className="glow-line" />

        {/* ── Feature Cards — Glassmorphism ── */}
        <div className="grid-3" style={{ marginBottom: 28 }}>
          {FEATURES.map((f) => (
            <div
              key={f.key}
              className="card-glass"
              style={{
                textAlign: 'center',
                padding: '20px 14px',
              }}
            >
              <div style={{ marginBottom: 10 }}>
                <Icon name={f.icon} size={28} glow />
              </div>
              <h3 style={{ fontSize: 'var(--t-body)', marginBottom: 6, color: 'var(--text)' }}>{t(`onboarding.features.${f.key}.title`)}</h3>
              <p style={{ fontSize: 'var(--t-small)', lineHeight: 1.6 }}>{t(`onboarding.features.${f.key}.desc`, realReturnExample(pack))}</p>
            </div>
          ))}
        </div>

        {/* Honest expectation line */}
        <p style={{
          textAlign: 'center', fontSize: 12, color: 'var(--text-dim)',
          lineHeight: 1.65, maxWidth: 360, margin: '0 auto 20px',
          padding: '12px 16px', borderRadius: 'var(--radius-xs)',
          background: 'var(--bg-card)',
          border: '1px solid var(--border)',
        }}>
          <Icon name="bulb" size={14} /> {t('onboarding.expectation')}
        </p>

        {/* Disclaimer */}
        <div className="disclaimer" style={{ textAlign: 'center' }}>
          <Icon name="warning" size={14} />{' '}
          <Trans i18nKey="onboarding.disclaimerLine" components={[<strong key="s" />]} />
        </div>

        {/* Both stores fetch these from the signed-out landing page during
            review, and someone deciding whether to sign up at all should be
            able to read them before handing over anything. */}
        {/* The links were 118x15 with no padding — measured, not guessed.
            Apple asks for 44x44pt and Google for 48dp, and these are the two
            links a store reviewer taps first. The text stays 12px; the
            PADDING carries the target, so nothing about the design changes
            except that a thumb can hit it. gap shrinks to keep the two from
            drifting apart now that each one is taller. */}
        <nav aria-label={t('legal.privacy.title')} style={{
          display: 'flex', justifyContent: 'center', gap: '0.5rem',
          marginTop: 10, fontSize: 'var(--t-micro)', flexWrap: 'wrap',
        }}>
          <Link to="/privacy" style={{
            color: 'var(--text-dim)', padding: '14px 12px',
            display: 'inline-flex', alignItems: 'center', minHeight: 'var(--touch-target)',
          }}>{t('legal.privacy.title')}</Link>
          <Link to="/terms" style={{
            color: 'var(--text-dim)', padding: '14px 12px',
            display: 'inline-flex', alignItems: 'center', minHeight: 'var(--touch-target)',
          }}>{t('legal.terms.title')}</Link>
        </nav>
      </div>

      {showDisclaimer && <DisclaimerModal onAccept={acceptDisclaimer} />}
    </div>
  )
}
