import { Component } from 'react'
import i18n from 'i18next'
import api from './api'

/**
 * The screen a reader sees when the app breaks, and the only place a crash
 * gets recorded.
 *
 * Two things were wrong with the previous version. It logged to the console
 * and nowhere else, so a crash in somebody's browser left no trace at all —
 * the backend has had Sentry wired for a while, the frontend never did, and
 * "set SENTRY_DSN on Vercel" would have been a no-op that looked like
 * coverage. And the fallback was hardcoded English on hardcoded light colours,
 * so a Turkish or German reader met a screen in the wrong language and the
 * wrong theme at the exact moment they most needed to trust the thing.
 *
 * Reported THROUGH the backend rather than by adding a Sentry SDK here: the
 * bundle is already large, the backend is already instrumented, and a crash
 * report then goes to an origin this app controls rather than to a third
 * party straight from the reader's browser.
 *
 * Translations are read from `i18n` directly rather than through a hook,
 * because a class component cannot use one — and this component has to work
 * when everything around it has already failed, so it also survives i18n
 * itself being the thing that broke.
 */
const FALLBACK = {
  tr: {
    title: 'Bir şeyler ters gitti',
    safe: 'Verilerin güvende. Yeniden deneyebilir veya başlangıca dönebilirsin.',
    offlineTitle: 'İnternet bağlantısı yok',
    offline: 'Lumos canlı fiyatlar ve sayfalar için bağlantıya ihtiyaç duyar. Bağlandığında yeniden dene.',
    retry: 'Tekrar dene',
    home: 'Ana sayfaya dön',
    details: 'Teknik ayrıntı',
  },
  en: {
    title: 'Something went wrong',
    safe: 'Your data is safe. Try again or go back to the start.',
    offlineTitle: 'You appear to be offline',
    offline: 'Lumos needs a connection for live prices and pages. Try again once you are back online.',
    retry: 'Try again',
    home: 'Go home',
    details: 'Technical details',
  },
  de: {
    title: 'Etwas ist schiefgelaufen',
    safe: 'Deine Daten sind sicher. Versuch es erneut oder geh zurück zum Start.',
    offlineTitle: 'Keine Internetverbindung',
    offline: 'Lumos braucht eine Verbindung für Live-Kurse und Seiten. Versuch es erneut, sobald du wieder online bist.',
    retry: 'Erneut versuchen',
    home: 'Zur Startseite',
    details: 'Technische Details',
  },
}

function looksOfflineOrChunkError(error) {
  if (typeof navigator !== 'undefined' && navigator.onLine === false) return true
  const msg = String(error?.message || '')
  return /dynamically imported module|Loading chunk|Failed to fetch/i.test(msg)
}

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, info) {
    console.error('ErrorBoundary caught:', error, info)
    // Never let reporting a crash cause one: the reader is already looking
    // at a broken screen, and a throw in here would replace it with the
    // browser's own blank page.
    try {
      api.post('/client-errors', {
        message: String(error?.message || error).slice(0, 500),
        stack: String(error?.stack || '').slice(0, 4000),
        // Path only. The query string can carry identifiers, and a crash
        // report does not need them to be actionable.
        path: window.location?.pathname || '',
        component: String(info?.componentStack || '').trim().split('\n')[0] || '',
      }).catch(() => {})
    } catch { /* offline, blocked, or the API module itself is the casualty */ }
  }

  render() {
    if (!this.state.hasError) return this.props.children

    const lang = (i18n?.language || 'en').split('-')[0]
    const copy = FALLBACK[lang] || FALLBACK.en
    const offline = looksOfflineOrChunkError(this.state.error)

    return (
      <div role="alert" style={{
        display: 'flex', flexDirection: 'column', alignItems: 'center',
        justifyContent: 'center', minHeight: '100dvh', gap: 16, padding: 24,
        textAlign: 'center',
        // The app's own tokens, with literals behind them: if the stylesheet
        // is what failed, this screen still has to be readable.
        fontFamily: 'var(--font, Outfit, system-ui, sans-serif)',
        background: 'var(--bg, #0A0B12)',
        color: 'var(--text, #E8EAF2)',
      }}>
        <h2 style={{ margin: 0, fontSize: '1.15rem' }}>
          {offline ? copy.offlineTitle : copy.title}
        </h2>
        <p style={{ color: 'var(--text-muted, #9B9DB8)', fontSize: 14, margin: 0, maxWidth: 420, lineHeight: 1.6 }}>
          {offline ? copy.offline : copy.safe}
        </p>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', justifyContent: 'center' }}>
          <button
            type="button"
            onClick={() => { window.location.reload() }}
            style={{
              padding: '12px 24px', minHeight: 48, borderRadius: 12, cursor: 'pointer',
              background: 'var(--firefly, #F5A524)', color: '#0A0B12',
              border: 'none', font: 'inherit', fontWeight: 600,
            }}
          >
            {copy.retry}
          </button>
          <button
            type="button"
            onClick={() => { window.location.href = '/' }}
            style={{
              padding: '12px 20px', minHeight: 48, borderRadius: 12, cursor: 'pointer',
              background: 'transparent', color: 'var(--text, #E8EAF2)',
              border: '1px solid var(--border, #25283C)', font: 'inherit', fontWeight: 500,
            }}
          >
            {copy.home}
          </button>
        </div>
        {this.state.error?.message && (
          <details style={{ maxWidth: 420, fontSize: 12, color: 'var(--text-dim, #8385A9)' }}>
            <summary style={{ cursor: 'pointer', padding: '8px 0' }}>{copy.details}</summary>
            <p style={{ margin: '6px 0 0', wordBreak: 'break-word' }}>{this.state.error.message}</p>
          </details>
        )}
      </div>
    )
  }
}
