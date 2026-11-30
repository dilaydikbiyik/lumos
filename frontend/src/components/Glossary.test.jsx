import { describe, expect, it } from 'vitest'
import { renderToStaticMarkup } from 'react-dom/server'
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import tr from '../locales/tr.json'
import en from '../locales/en.json'
import de from '../locales/de.json'
import Glossary from './Glossary'

// ui-audit 4.1: the list read entries with returnObjects and no values, so
// "inflation" and "real return" showed raw {{rate}} / {{unit}} placeholders.
describe('Glossary fills in example values', () => {
  for (const [lng, bundle] of [['tr', tr], ['en', en], ['de', de]]) {
    it(`renders no raw placeholders (${lng})`, async () => {
      await i18n.use(initReactI18next).init({
        lng, resources: { [lng]: { translation: bundle } }, interpolation: { escapeValue: false },
      })
      const html = renderToStaticMarkup(<Glossary />)
      expect(html).not.toContain('{{')
    })
  }
})
