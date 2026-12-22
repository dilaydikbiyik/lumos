import { useTranslation } from 'react-i18next'
import { Link, useLocation } from 'react-router-dom'
import LanguageSwitcher from '../components/LanguageSwitcher'
import LumosLogo from '../components/LumosLogo'

/**
 * Privacy policy and terms of use.
 *
 * Deliberately PUBLIC — no ProtectedRoute. Both stores check these URLs from
 * a signed-out crawler during review, and a policy you have to log in to read
 * is not a published policy. It is also the page someone reaches for when
 * they are deciding whether to sign up at all.
 *
 * The copy lives in the locale files rather than here, because a privacy
 * policy a Turkish reader cannot read is not a disclosure to them.
 */
export default function LegalPage({ doc }) {
  const { t } = useTranslation()
  const { pathname } = useLocation()
  const key = doc || (pathname.includes('terms') ? 'terms' : 'privacy')
  const sections = t(`legal.${key}.sections`, { returnObjects: true })
  const other = key === 'privacy' ? 'terms' : 'privacy'

  return (
    <div className="page">
      <div style={{
        maxWidth: 760,
        width: '100%',
        margin: '0 auto',
        padding: 'max(1.5rem, calc(env(safe-area-inset-top) + 12px)) 1rem 5rem',
      }}>
        <header style={{
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          gap: '1rem', flexWrap: 'wrap', marginBottom: '2rem',
        }}>
          <LumosLogo />
          <LanguageSwitcher compact />
        </header>

        <h1 style={{ marginBottom: '0.35rem' }}>{t(`legal.${key}.title`)}</h1>
        <p style={{ color: 'var(--text-dim)', fontSize: 'var(--t-small)', marginTop: 0 }}>
          {t('legal.updated', { date: t('legal.updatedDate') })}
        </p>

        {Array.isArray(sections) && sections.map((section, i) => (
          <section key={i} style={{ marginTop: '1.75rem' }}>
            <h2 style={{ fontSize: '1.1rem', marginBottom: '0.5rem' }}>{section.h}</h2>
            <p style={{ lineHeight: 1.7, margin: 0, whiteSpace: 'pre-line' }}>{section.p}</p>
          </section>
        ))}

        <p style={{ marginTop: '2.5rem', fontSize: 'var(--t-small)', color: 'var(--text-muted)' }}>
          {t('legal.contact')}
        </p>

        {/* 48px touch target minimum so a reader can always get back out on a phone. */}
        <nav aria-label={t(`legal.${key}.title`)} style={{ marginTop: '2rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <Link to={`/${other}`} style={{
            padding: '12px 10px', display: 'inline-flex', alignItems: 'center', minHeight: 'var(--touch-target)',
          }}>{t(`legal.${other}.title`)}</Link>
          <Link to="/" style={{
            padding: '12px 10px', display: 'inline-flex', alignItems: 'center', minHeight: 'var(--touch-target)',
          }}>{t('legal.backHome')}</Link>
        </nav>
      </div>
    </div>
  )
}
