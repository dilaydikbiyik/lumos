import { describe, expect, it, beforeAll, vi } from 'vitest'
import { renderToStaticMarkup } from 'react-dom/server'
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from '../locales/en.json'

// ui-audit 4.3: with no portfolio yet the page rendered nothing at all, and
// its error state had no header and a "Back Try again" button that went to
// the quiz instead of retrying.
const hookState = { portfolio: null, isLoading: false, error: null }
vi.mock('../hooks/usePortfolio', () => ({
  default: () => ({ ...hookState, recommend: vi.fn(), loadProfile: vi.fn(async () => undefined) }),
}))
vi.mock('../components/AppHeader', () => ({ default: () => <header>APP_HEADER</header> }))
vi.mock('../utils/api', () => ({ getMe: () => new Promise(() => {}) }))
vi.mock('react-router-dom', () => ({ useLocation: () => ({ state: null }), useNavigate: () => vi.fn() }))

const { default: RecommendPage } = await import('./RecommendPage')

describe('RecommendPage never renders an empty screen or a dead end', () => {
  beforeAll(async () => {
    await i18n.use(initReactI18next).init({
      lng: 'en', resources: { en: { translation: en } }, interpolation: { escapeValue: false },
    })
  })

  it('shows the loader, not a blank page, before the first load finishes', () => {
    hookState.error = null
    const html = renderToStaticMarkup(<RecommendPage />)
    expect(html).toContain(en.recommend.preparing)
  })

  it('error state has the app header and one "Try again", no glued "Back"', () => {
    hookState.error = 'Network Error'
    const html = renderToStaticMarkup(<RecommendPage />).replaceAll('&#x27;', "'")
    expect(html).toContain('APP_HEADER')
    expect(html).toContain(en.recommend.error)
    expect(html).toContain(`>${en.common.tryAgain}<`)
    expect(html).not.toContain(en.common.back)
  })
})
