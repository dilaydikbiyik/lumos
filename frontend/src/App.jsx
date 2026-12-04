import { BrowserRouter, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom'
import FireflyMark from './components/FireflyMark'
import { Fragment, Suspense, lazy, useEffect, useRef, useState } from 'react'
import { ClerkLoading, SignedIn, SignedOut, RedirectToSignIn, SignIn, useAuth } from '@clerk/clerk-react'
import AppNav from './components/AppNav'
import { Trans, useTranslation } from 'react-i18next'
import FeedbackButton from './components/FeedbackButton'
import PanicButton from './components/PanicButton'
import AdvisorChat from './components/AdvisorChat'
import DisclaimerModal from './components/DisclaimerModal'
import LumosLogo from './components/LumosLogo'
import { MarketProvider } from './contexts/MarketContext'
import useMarket from './hooks/useMarket'
import ErrorBoundary from './utils/errorBoundary'
import useIllumination from './hooks/useIllumination'
import { registerTokenGetter } from './utils/api'
import OnboardingPage from './pages/OnboardingPage'
import { forgetEveryUser, forgetUser, readFlag, writeFlag } from './utils/storage'
import { isNativeApp } from './utils/platform'
import { isInAppBrowser } from './utils/inAppBrowser'
import { resetPurchases } from './utils/purchases'

// The landing page is what a first-time visitor loads, so it stays in the
// main bundle. Everything behind sign-in is split: the whole app was one
// 1.07 MB file, which meant a phone on a slow connection downloaded the
// admin screen and every chart library before it could read the first
// sentence. Recharts alone is most of that, and only two routes use it.
const PathSelectionPage = lazy(() => import('./pages/PathSelectionPage'))
const FearCheckInPage = lazy(() => import('./pages/FearCheckInPage'))
const ProfilePage = lazy(() => import('./pages/ProfilePage'))
const HoldingsPage = lazy(() => import('./pages/HoldingsPage'))
const ExplorePage = lazy(() => import('./pages/ExplorePage'))
const RecommendPage = lazy(() => import('./pages/RecommendPage'))
const StocksPage = lazy(() => import('./pages/StocksPage'))
const DashboardPage = lazy(() => import('./pages/DashboardPage'))
const PlansPage = lazy(() => import('./pages/PlansPage'))
const AdminPage = lazy(() => import('./pages/AdminPage'))
const LegalPage = lazy(() => import('./pages/LegalPage'))

function Illumination() {
  useIllumination()
  return null
}

/** React Router keeps the window scroll position across navigations; on
    mobile that makes every new page open "shifted up" mid-content. */
function ScrollToTop() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])
  return null
}

/** Registers Clerk's getToken with the axios interceptor so every API
    request carries a fresh token — permanent fix for "Signature has expired". */
function AuthBridge() {
  const { getToken, userId, isLoaded } = useAuth()
  useEffect(() => {
    registerTokenGetter(getToken)
    return () => registerTokenGetter(null)
  }, [getToken])
  // On sign-out (a known user becomes nobody, or another account signs in),
  // the previous account's copies on this device are removed.
  const previous = useRef(null)
  useEffect(() => {
    if (!isLoaded) return
    if (previous.current && previous.current !== userId) {
      forgetUser(previous.current)
      resetPurchases()
    }
    if (!userId) {
      forgetEveryUser()
      resetPurchases()
    }
    previous.current = userId || null
  }, [userId, isLoaded])
  return null
}

/** Visible state while Clerk loads, chunks download, or sign-in redirects —
    a visitor never sees a black screen, and signed-in loaders never falsely
    say "redirecting to sign-in". */
function AuthPending({ redirecting = false }) {
  const { t } = useTranslation()
  return (
    <div className="page" style={{ alignItems: 'center', justifyContent: 'center', minHeight: '100dvh' }}>
      <FireflyMark size={40} />
      <p role="status" style={{ marginTop: 14, fontSize: 'var(--t-small)', color: 'var(--text-muted)' }}>
        {redirecting ? t('common.redirecting') : t('common.loading')}
      </p>
    </div>
  )
}

/** Panic + advisor floating buttons. Hidden on onboarding intro steps and
    /profile: the quiz screen is itself a chat, and a panic button before a
    reader owns anything makes no sense. */
const HIDE_FAB_ROUTES = new Set(['/profile', '/path', '/fear-check-in'])

function FooterFeedback() {
  const { pathname } = useLocation()
  if (pathname === '/path' || pathname === '/fear-check-in') return null
  return (
    <div className="page-footer-actions" style={{ padding: '4px 16px 96px' }}>
      <FeedbackButton />
    </div>
  )
}

function FloatingHelpers() {
  const { pathname } = useLocation()
  if (HIDE_FAB_ROUTES.has(pathname)) return null
  return (
    <>
      <SignedIn><PanicButton /></SignedIn>
      <AdvisorChat />
    </>
  )
}

/**
 * What a signed-out visitor meets on a protected page.
 *
 * On the web: Clerk's hosted sign-in page, then back (with an in-app browser
 * warning when opened inside Instagram/LinkedIn/TikTok webviews so Google
 * sign-in does not hit a wall without explanation). Inside the store build
 * that redirect leaves the app, so sign-in is rendered in place with Lumos
 * framing and legal links.
 */
function SignedOutGate() {
  const { t } = useTranslation()
  const { pathname } = useLocation()
  if (!isNativeApp()) {
    if (isInAppBrowser()) {
      return (
        <div className="page" style={{ alignItems: 'center', justifyContent: 'center', minHeight: '100dvh', padding: 24, textAlign: 'center', gap: 16 }}>
          <LumosLogo />
          <p className="card" style={{ maxWidth: 420, fontSize: 'var(--t-small)', color: 'var(--text-muted)', lineHeight: 1.6 }}>
            <Trans i18nKey="onboarding.inAppBrowser" components={[null, <strong key="s" />]} />
          </p>
          <Link to="/" className="btn btn-primary" style={{ maxWidth: 280 }}>
            {t('legal.backHome')}
          </Link>
        </div>
      )
    }
    return <><RedirectToSignIn /><AuthPending redirecting /></>
  }
  return (
    <div className="page" style={{ alignItems: 'center', justifyContent: 'center', minHeight: '100dvh', padding: 'max(24px, env(safe-area-inset-top)) 16px 32px', gap: 16 }}>
      <LumosLogo />
      <p style={{ maxWidth: 380, textAlign: 'center', fontSize: 'var(--t-small)', color: 'var(--text-muted)', lineHeight: 1.6 }}>
        {t('onboarding.expectation')}
      </p>
      <SignIn routing="hash" withSignUp fallbackRedirectUrl={pathname} signUpFallbackRedirectUrl={pathname} />
      <nav aria-label={t('legal.privacy.title')} style={{ display: 'flex', gap: 12, flexWrap: 'wrap', justifyContent: 'center' }}>
        <Link to="/privacy" style={{ padding: '12px 10px', minHeight: 'var(--touch-target)', display: 'inline-flex', alignItems: 'center', fontSize: 'var(--t-small)', color: 'var(--text-dim)' }}>
          {t('legal.privacy.title')}
        </Link>
        <Link to="/terms" style={{ padding: '12px 10px', minHeight: 'var(--touch-target)', display: 'inline-flex', alignItems: 'center', fontSize: 'var(--t-small)', color: 'var(--text-dim)' }}>
          {t('legal.terms.title')}
        </Link>
      </nav>
    </div>
  )
}

function DisclaimerGate({ children }) {
  const [accepted, setAccepted] = useState(() => readFlag('lumos-disclaimer-ok') === '1')
  return (
    <>
      {!accepted && (
        <DisclaimerModal
          onAccept={() => {
            writeFlag('lumos-disclaimer-ok', '1')
            setAccepted(true)
          }}
        />
      )}
      {children}
    </>
  )
}

function ProtectedRoute({ children }) {
  return (
    <>
      <ClerkLoading><AuthPending /></ClerkLoading>
      {/* The same pending screen covers the chunk download, so a split route
          never flashes a blank page between auth and render. */}
      <SignedIn>
        <DisclaimerGate>
          <Suspense fallback={<AuthPending />}>{children}</Suspense>
        </DisclaimerGate>
      </SignedIn>
      <SignedOut>
        <SignedOutGate />
      </SignedOut>
    </>
  )
}

/**
 * Every page's server data belongs to one market and one language. When the
 * saved market changes, the page on screen is mounted afresh so everything
 * it fetched — regions, funds, prices, the portfolio — is fetched again for
 * the new one, instead of each page having to remember to list the market
 * among its effect dependencies (none of them did). The same holds for the
 * language: rationale cards, reasons and notes are written by the server in
 * the request's language, so after EN→DE a page mixed German labels with
 * English sentences until the reader navigated away.
 */
function MarketScoped({ children }) {
  const { market } = useMarket()
  const { i18n } = useTranslation()
  const { isSignedIn } = useAuth()
  // A visitor has no server data to refetch: the landing page re-renders in
  // place when their market or language arrives. Remounting it reset what
  // they were doing (a ticked disclaimer) whenever a slow server answered.
  const key = isSignedIn ? `${market}|${i18n.language}` : 'visitor'
  return <Fragment key={key}>{children}</Fragment>
}

export default function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        {/* Fresh Clerk token per request (interceptor) — must be registered
            BEFORE MarketProvider's fetch */}
        <AuthBridge />
        <ScrollToTop />

        <MarketProvider>
        <MarketScoped>
        <Routes>
          <Route path="/"          element={<OnboardingPage />} />
          <Route path="/path"      element={<ProtectedRoute><PathSelectionPage /></ProtectedRoute>} />
          <Route path="/fear-check-in" element={<ProtectedRoute><FearCheckInPage /></ProtectedRoute>} />
          <Route path="/profile"   element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />
          <Route path="/holdings"  element={<ProtectedRoute><HoldingsPage /></ProtectedRoute>} />
          <Route path="/explore"   element={<ProtectedRoute><ExplorePage /></ProtectedRoute>} />
          <Route path="/recommend" element={<ProtectedRoute><RecommendPage /></ProtectedRoute>} />
          <Route path="/stocks"    element={<ProtectedRoute><StocksPage /></ProtectedRoute>} />
          <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
          <Route path="/admin"     element={<ProtectedRoute><AdminPage /></ProtectedRoute>} />
          <Route path="/plans"     element={<ProtectedRoute><PlansPage /></ProtectedRoute>} />
          {/* Public on purpose: both app stores fetch these from a
              signed-out crawler during review, and a policy you must log in
              to read has not actually been published. Wrapped in Suspense
              because LegalPage is lazy-loaded. */}
          <Route path="/privacy"   element={<Suspense fallback={<AuthPending />}><LegalPage doc="privacy" /></Suspense>} />
          <Route path="/terms"     element={<Suspense fallback={<AuthPending />}><LegalPage doc="terms" /></Suspense>} />
          <Route path="*"          element={<Navigate to="/" replace />} />
        </Routes>
        </MarketScoped>

        {/* Illuminating UI: the courage score moves the background from night to dawn */}
        <Illumination />

        {/* Responsive nav: bottom bar on mobile, left sidebar on desktop (CSS decides) */}
        {/* Sits at the end of the document flow, so it appears under whatever
            page the user is on — no third floating button competing with the
            panic and advisor FABs. */}
        <SignedIn>
          <FooterFeedback />
        </SignedIn>

        <AppNav />

        {/* Floating helpers — hidden on the quiz page, where the user is
            already chatting with Lumos and the FABs cover the input row */}
        <FloatingHelpers />

        </MarketProvider>
      </BrowserRouter>
    </ErrorBoundary>
  )
}
