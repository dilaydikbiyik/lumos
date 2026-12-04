import { useEffect, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { SignedIn, useAuth } from '@clerk/clerk-react'
import { useTranslation } from 'react-i18next'
import { setAuthToken, getMe } from '../utils/api'
import { hasRememberedProfile } from '../utils/homeRoute'
import LumosLogo from './LumosLogo'
import MarketSwitcher from './MarketSwitcher'
import LanguageSwitcher from './LanguageSwitcher'
import { NAV_ITEMS } from './navItems'

/* ── Inline SVG icons — lightweight, crisp alternative to emoji ── */
const icons = {
  explore: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10" />
      <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76" fill={active ? 'var(--firefly-dim)' : 'none'} />
    </svg>
  ),
  profile: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" fill={active ? 'var(--firefly-dim)' : 'none'} />
    </svg>
  ),
  portfolio: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M18 20V10" /><path d="M12 20V4" /><path d="M6 20v-6" />
    </svg>
  ),
  holdings: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill={active ? 'var(--firefly-dim)' : 'none'} stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="7" width="20" height="14" rx="2" ry="2" />
      <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" />
    </svg>
  ),
  dashboard: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z" fill={active ? 'var(--firefly-dim)' : 'none'} />
    </svg>
  ),
  inbox: (active) => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke={active ? 'var(--firefly)' : 'currentColor'} strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M22 12h-6l-2 3h-4l-2-3H2" fill={active ? 'var(--firefly-dim)' : 'none'} />
      <path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z" />
    </svg>
  ),
}


/**
 * One nav component, two surfaces: bottom bar on mobile, left sidebar on
 * desktop (≥768px). CSS decides which one is visible — the investment_path
 * fetch and module filter live in one place, so the two menus can never
 * drift apart.
 */
const ONBOARDING_ROUTES = new Set(['/path', '/fear-check-in'])

function NavSurfaces() {
  const navigate = useNavigate()
  const { pathname } = useLocation()
  const { getToken, isSignedIn, userId } = useAuth()
  const [investmentPath, setInvestmentPath] = useState(null)
  const [isAdmin, setIsAdmin] = useState(false)
  const [hasProfile, setHasProfile] = useState(() => hasRememberedProfile(userId))

  // Flow 0 promise: modules adapt to the chosen path — nothing is forced.
  // Also tracks whether the reader has finished their first profile so the
  // 3-step onboarding tunnel stays distraction-free until setup completes.
  useEffect(() => {
    if (!isSignedIn) return
    let cancelled = false
    async function load() {
      try {
        setAuthToken(await getToken())
        const res = await getMe()
        if (cancelled) return
        setInvestmentPath(res.data.investment_path)
        // Hiding the link is convenience, not security — every admin
        // endpoint checks the role server-side regardless.
        setIsAdmin(res.data.role === 'admin')
        if (res.data.risk_score != null) setHasProfile(true)
      } catch {
        // not critical for nav — default: show everything
      }
    }
    load()
    const onProfileSaved = () => {
      setHasProfile(true)
      load()
    }
    window.addEventListener('lumos:profile-saved', onProfileSaved)
    return () => {
      cancelled = true
      window.removeEventListener('lumos:profile-saved', onProfileSaved)
    }
  }, [isSignedIn, getToken, pathname])

  const { t } = useTranslation()

  // Hide the bottom bar & sidebar during the 3-step first-time setup tunnel
  // (/path -> /fear-check-in -> first-time /profile quiz).
  const hideNav = ONBOARDING_ROUTES.has(pathname) || (pathname === '/profile' && !hasProfile)

  // While the sidebar is visible, page content shifts right (CSS: body.has-sidebar)
  useEffect(() => {
    if (hideNav) {
      document.body.classList.remove('has-sidebar')
      return undefined
    }
    document.body.classList.add('has-sidebar')
    return () => document.body.classList.remove('has-sidebar')
  }, [hideNav])

  if (hideNav) return null

  const items = NAV_ITEMS.filter(item => {
    if (item.path === '/explore' && investmentPath === 'stocks') return false
    if (item.path === '/recommend' && investmentPath === 'real_estate') return false
    return true
  })
  // The admin entry is appended rather than filtered in, so the bottom bar
  // keeps five items for everyone who is not an admin.
  const sidebarItems = isAdmin
    ? [...items, { path: '/admin', icon: 'inbox', label: 'nav.admin' }]
    : items

  return (
    <>
      {/* Desktop: left sidebar */}
      <aside className="sidebar-nav">
        <div className="sidebar-logo">
          <LumosLogo />
        </div>
        <nav aria-label="Primary" style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          {sidebarItems.map(item => {
            const active = pathname === item.path
            return (
              <button
                key={item.path}
                type="button"
                className={`sidebar-item${active ? ' active' : ''}`}
                onClick={() => navigate(item.path)}
                aria-label={t(item.label)}
                aria-current={active ? 'page' : undefined}
              >
                {icons[item.icon](active)}
                <span>{t(item.label)}</span>
              </button>
            )
          })}
        </nav>

        {/* Footer: two INDEPENDENT choices. The market decides the rules,
            rates and investable instruments; the language decides the words.
            An English reader can invest in Türkiye, a Turkish reader can look
            at Germany — neither setting implies the other. */}
        <div style={{
          marginTop: 'auto', padding: '12px 10px 4px',
          display: 'flex', flexDirection: 'column', gap: 8,
        }}>
          <MarketSwitcher />
          <LanguageSwitcher />
        </div>
      </aside>

      {/* Mobile: bottom bar */}
      <nav className="bottom-nav" aria-label="Primary">
        {items.map(item => {
          const active = pathname === item.path
          return (
            <button
              key={item.path}
              type="button"
              className={`bottom-nav-item${active ? ' active' : ''}`}
              onClick={() => navigate(item.path)}
              aria-label={t(item.label)}
              aria-current={active ? 'page' : undefined}
            >
              {icons[item.icon](active)}
              <span>{t(item.label)}</span>
            </button>
          )
        })}
      </nav>
    </>
  )
}

export default function AppNav() {
  return (
    <SignedIn>
      <NavSurfaces />
    </SignedIn>
  )
}
