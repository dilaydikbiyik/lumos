import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuth, useClerk } from '@clerk/clerk-react'
import { Link } from 'react-router-dom'
import api, { extractErrorMessage } from '../utils/api'
import { confirmationMatches } from '../utils/confirmation'

/**
 * In-app account deletion.
 *
 * Apple rejects any app that can create an account but cannot delete one from
 * inside it, and "email us" does not count. Beyond the store rule, an app that
 * asks for someone's income, debts and holdings owes them a way out that does
 * not involve asking permission.
 *
 * Two deliberate frictions: the danger zone is collapsed, and the confirmation
 * is a typed word rather than a second button. Both exist because this cannot
 * be undone — there is no soft delete and no archived copy to restore from.
 */
export default function DeleteAccount({ compact = false }) {
  const { t, i18n } = useTranslation()
  const { userId } = useAuth()
  const { signOut } = useClerk()
  const [open, setOpen] = useState(false)
  const [typed, setTyped] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)
  // Post-delete notices (partial identity delete or active App Store sub)
  // shown in-app instead of stacked window.alert dialogs (ui-audit 6.11).
  const [notices, setNotices] = useState(null)

  const phrase = t('account.confirmWord')
  const armed = confirmationMatches(typed, phrase, i18n.language)

  async function finishSignOut() {
    try { window.localStorage.clear() } catch { /* private mode */ }
    await signOut({ redirectUrl: '/' })
  }

  async function remove() {
    setBusy(true)
    setError(null)
    try {
      const { data } = await api.delete('/users/me', {
        data: { confirm_user_id: userId },
      })
      const postNotices = []
      // The server tells us whether the login went too. If it didn't, say so
      // on the way out rather than letting them discover it at next sign-in.
      if (!data?.identity_deleted) postNotices.push(data?.message || t('account.partial'))
      // Apple bills an App Store subscription; only the reader can stop it.
      if (data?.app_store_subscription) postNotices.push(t('account.appStoreStillActive'))
      if (postNotices.length > 0) {
        setNotices(postNotices)
        setBusy(false)
        return
      }
      await finishSignOut()
    } catch (e) {
      setError(extractErrorMessage(e, t('account.failed')))
      setBusy(false)
    }
  }

  const showPanel = open || Boolean(notices)

  return (
    <div style={!showPanel
      ? { textAlign: compact ? 'center' : undefined }
      : {
        padding: '1rem',
        border: '1px solid var(--border)', borderRadius: 12,
      }}>
      {notices ? (
        <div role="alert" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <h3 style={{ margin: 0, fontSize: '1rem', color: 'var(--text)' }}>
            {t('account.deleteTitle')}
          </h3>
          {notices.map((msg, i) => (
            <p key={i} style={{ fontSize: 13, lineHeight: 1.65, margin: 0, color: 'var(--text-muted)' }}>
              {msg}
            </p>
          ))}
          <button type="button" className="btn btn-primary btn-full" onClick={finishSignOut}>
            {t('common.continue')}
          </button>
        </div>
      ) : !open ? (
        <button
          type="button"
          className={compact ? undefined : 'btn btn-ghost btn-full'}
          style={compact
            // Quiet while onboarding is on screen: still reachable with a
            // full 48px touch target, no longer competing with question one.
            ? {
              background: 'none', border: 'none', padding: '14px 12px',
              minHeight: 'var(--touch-target)', font: 'inherit',
              fontSize: 12, color: 'var(--text-dim)', cursor: 'pointer',
              textDecoration: 'underline', textUnderlineOffset: 3,
            }
            : { color: 'var(--red)', borderColor: 'rgba(245,81,95,0.35)' }}
          onClick={() => setOpen(true)}
        >
          {t('account.deleteTitle')}
        </button>
      ) : (
        <>
          <h3 style={{ margin: '0 0 8px', fontSize: '1rem', color: 'var(--red)' }}>
            {t('account.deleteTitle')}
          </h3>
          <p style={{ fontSize: 13, lineHeight: 1.65, margin: '0 0 8px' }}>
            {t('account.deleteBody')}
          </p>
          <p style={{ fontSize: 12.5, lineHeight: 1.6, margin: '0 0 4px' }}>
            {t('account.deleteSubscriptions')}
          </p>
          <p style={{ fontSize: 12, margin: 0 }}>
            <Link to="/privacy" style={{
              display: 'inline-flex', alignItems: 'center', minHeight: 'var(--touch-target)',
            }}>{t('legal.privacy.title')}</Link>
          </p>

          <label style={{ display: 'block', fontSize: 13, marginTop: 8 }}>
            {t('account.confirmPrompt', { word: phrase })}
            <input
              className="input"
              autoFocus
              value={typed}
              onChange={e => setTyped(e.target.value)}
              aria-label={t('account.confirmPrompt', { word: phrase })}
              style={{ width: '100%', marginTop: 6 }}
              autoComplete="off"
            />
          </label>

          {error && (
            <p role="alert" style={{ color: 'var(--red)', fontSize: 13, marginTop: 8 }}>{error}</p>
          )}

          <div style={{ display: 'flex', gap: 8, marginTop: 14 }}>
            <button
              type="button"
              className="btn btn-ghost"
              style={{ flex: 1 }}
              onClick={() => { setOpen(false); setTyped(''); setError(null) }}
              disabled={busy}
            >
              {t('common.cancel')}
            </button>
            <button
              type="button"
              className="btn btn-primary"
              // A destructive button that looks clickable while it is not is a
              // small cruelty: the user presses it, nothing happens, and they
              // cannot tell whether it failed or they mistyped.
              style={{
                flex: 1,
                background: 'var(--red)',
                color: '#fff',
                boxShadow: 'none',
                borderColor: 'var(--red)',
                opacity: armed && !busy ? 1 : 0.45,
                cursor: armed && !busy ? 'pointer' : 'not-allowed',
              }}
              onClick={remove}
              disabled={!armed || busy}
            >
              {busy ? t('account.deleting') : t('account.deleteConfirm')}
            </button>
          </div>
        </>
      )}
    </div>
  )
}
