import { describe, expect, it, beforeAll } from 'vitest'
import { renderToStaticMarkup } from 'react-dom/server'
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import de from '../locales/de.json'
import ReitCard from './ReitCard'

// ui-audit 4.2: the card always named US funds (VNQ, SCHH), which EU retail
// investors cannot buy, and its badge was hardcoded Turkish.
describe('ReitCard names the REITs in this portfolio', () => {
  beforeAll(async () => {
    await i18n.use(initReactI18next).init({
      lng: 'de', resources: { de: { translation: de } }, interpolation: { escapeValue: false },
    })
  })

  const allocations = [
    { ticker: 'IUSA.DE', name: 'iShares S&P 500', category: 'stocks' },
    { ticker: 'IQQP.DE', name: 'iShares European Property Yield UCITS ETF', category: 'reit' },
  ]

  it('shows the portfolio REIT, not US funds, in the reader language', () => {
    const html = renderToStaticMarkup(<ReitCard allocations={allocations} />)
    expect(html).toContain('IQQP.DE')
    expect(html).toContain('iShares European Property Yield UCITS ETF')
    expect(html).not.toContain('VNQ')
    expect(html).not.toContain('SCHH')
    expect(html).not.toContain('Dahil')
    expect(html).toContain(de.reit.included)
    expect(html).not.toContain('IUSA.DE')
  })

  it('drops the fund line when no REIT allocation is passed', () => {
    const html = renderToStaticMarkup(<ReitCard allocations={[]} />)
    expect(html).not.toContain('VNQ')
  })
})
