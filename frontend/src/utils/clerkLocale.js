/**
 * Lazy-load Clerk's UI translations only for the active non-English language.
 * Clerk ships English built in, so `en` downloads zero extra bytes.
 */
const LOADERS = {
  tr: () => import('@clerk/localizations/tr-TR').then(m => m.trTR),
  de: () => import('@clerk/localizations/de-DE').then(m => m.deDE),
}

export async function loadClerkLocalization(lang) {
  const code = String(lang || 'en').slice(0, 2).toLowerCase()
  const loader = LOADERS[code]
  if (!loader) return undefined
  try {
    return await loader()
  } catch {
    return undefined
  }
}
