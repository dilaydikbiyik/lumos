import { describe, it, expect } from 'vitest'
import { loadClerkLocalization } from './clerkLocale'

describe('loadClerkLocalization', () => {
  it('loads Turkish localization for tr / tr-TR', async () => {
    const tr = await loadClerkLocalization('tr-TR')
    expect(tr).toBeDefined()
    expect(tr.locale).toBe('tr-TR')
  })

  it('loads German localization for de / de-DE', async () => {
    const de = await loadClerkLocalization('de')
    expect(de).toBeDefined()
    expect(de.locale).toBe('de-DE')
  })

  it('returns undefined for English (Clerk built-in default)', async () => {
    expect(await loadClerkLocalization('en-US')).toBeUndefined()
  })
})
