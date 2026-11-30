import { describe, expect, it } from 'vitest'
import { areaOptions } from './areas'

// ui-audit 5.1: the listing check and the comparison only offered the five
// areas the ranked table showed, so a reader's own city was missing.
describe('areaOptions', () => {
  const ranked = [
    { code: '34', province: 'İstanbul' }, { code: '06', province: 'Ankara' },
    { code: '35', province: 'İzmir' }, { code: '16', province: 'Bursa' },
    { code: '07', province: 'Antalya' }, { code: '01', province: 'Adana' },
    { code: '58', province: 'Sivas' },
  ]

  it('offers every area, not just the top of the ranking', () => {
    expect(areaOptions(ranked, 'tr-TR')).toHaveLength(7)
  })

  it('sorts by name in the reader locale, not by rank', () => {
    expect(areaOptions(ranked, 'tr-TR').map(a => a.name))
      .toEqual(['Adana', 'Ankara', 'Antalya', 'Bursa', 'İstanbul', 'İzmir', 'Sivas'])
    expect(areaOptions(ranked, 'tr-TR')[0]).toEqual({ code: '01', name: 'Adana' })
  })

  it('does not reorder the caller list', () => {
    areaOptions(ranked, 'tr-TR')
    expect(ranked[0].province).toBe('İstanbul')
  })
})
