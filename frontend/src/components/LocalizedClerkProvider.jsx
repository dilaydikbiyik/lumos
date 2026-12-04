import { useEffect, useState } from 'react'
import { ClerkProvider } from '@clerk/clerk-react'
import { useTranslation } from 'react-i18next'
import { loadClerkLocalization } from '../utils/clerkLocale'

/**
 * Keeps Clerk's sign-in / sign-up UI aligned with the reader's chosen language
 * (ui-audit 1.6), loading only the active non-English bundle on demand.
 */
export default function LocalizedClerkProvider({
  initialLocalization,
  publishableKey,
  afterSignOutUrl,
  appearance,
  children,
}) {
  const { i18n } = useTranslation()
  const lang = (i18n.language || 'en').slice(0, 2).toLowerCase()
  const [state, setState] = useState({ lang, localization: initialLocalization })

  useEffect(() => {
    if (state.lang === lang) return
    let cancelled = false
    loadClerkLocalization(lang).then(localization => {
      if (!cancelled) setState({ lang, localization })
    })
    return () => { cancelled = true }
  }, [lang, state.lang])

  return (
    <ClerkProvider
      publishableKey={publishableKey}
      afterSignOutUrl={afterSignOutUrl}
      appearance={appearance}
      localization={state.lang === lang ? state.localization : undefined}
    >
      {children}
    </ClerkProvider>
  )
}
