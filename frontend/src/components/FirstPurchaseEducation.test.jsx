import { beforeAll, describe, expect, it } from 'vitest'
import { renderToStaticMarkup } from 'react-dom/server'
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import tr from '../locales/tr.json'
import en from '../locales/en.json'
import de from '../locales/de.json'
import FirstPurchaseEducation from './FirstPurchaseEducation'

describe('FirstPurchaseEducation', () => {
  beforeAll(async () => {
    await i18n.use(initReactI18next).init({
      lng: 'en',
      resources: {
        tr: { translation: tr },
        en: { translation: en },
        de: { translation: de },
      },
      interpolation: { escapeValue: false },
    })
  })

  it.each(['stock', 'etf', 'fund', 'real_estate', 'land', 'gold', 'cash'])(
    'renders educational explainer for first %s holding',
    (assetType) => {
      const html = renderToStaticMarkup(
        <FirstPurchaseEducation assetType={assetType} onClose={() => {}} />,
      )
      expect(html).toContain('<dl')
      expect(html).toContain('<dd')
    },
  )

  it('returns empty markup when assetType is null', () => {
    const html = renderToStaticMarkup(
      <FirstPurchaseEducation assetType={null} onClose={() => {}} />,
    )
    expect(html).toBe('')
  })
})
