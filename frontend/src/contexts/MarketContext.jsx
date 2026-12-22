import { createContext, useCallback, useEffect, useMemo, useState } from 'react'
import { useAuth } from '@clerk/clerk-react'
import { useTranslation } from 'react-i18next'
import api, { extractErrorMessage, getMe } from '../utils/api'
import { readJSON, writeJSON } from '../utils/storage'

/**
 * Frontend side of the Market Pack architecture — currency, number
 * formatting and data availability come from one place; components can
 * never hardcode a country.
 *
 * REALISM RULE: data carries its own currency. TCMB TL/m² figures are
 * never displayed as if converted to dollars when the user switches to
 * the US market — they stay pinned via money(n, 'TRY'). Pages built on
 * TR-only data show an honest "integration on the way" state when the
 * pack's live_* flags are false.
 */

// The shape every consumer may read. Carrying every field matters as much as
// carrying the right values: a missing `example_district` rendered the literal
// string "undefined" inside a placeholder.
const TR_FALLBACK = {
  code: 'TR', name: 'Türkiye', currency: 'TRY', currency_symbol: '₺',
  locale: 'tr-TR', live_inflation: true, live_housing_index: true,
  regional_housing_breakdown: true, live_population: true, area_kind: 'province',
  example_district: '', example_locality: '',
  example_ticker: '', example_asset_name: '',
  inflation_pct: 40,
}

// What the backend last told us. The first paint happens before /users/markets
// answers, and before this cache existed that paint was always Türkiye — so a
// US reader watched their dollars render as lira for a moment on every load,
// and saw them stay that way whenever the backend was unreachable.
const CACHE_KEY = 'lumos-market-cache'

function cached() {
  const value = readJSON(CACHE_KEY)
  if (!value?.packs?.length || !value?.market) return null
  return value
}

const MarketContext = createContext(null)

// A visitor who has not signed in has no saved market. The page used the
// Turkish fallback for them, so a German visitor read "made 28% when
// inflation was 40%" — Türkiye's arithmetic. They get the market a new
// account in their language would start in (the backend's
// DEFAULT_MARKET_BY_LANGUAGE), from the public market list.
const MARKET_BY_LANGUAGE = { tr: 'TR', en: 'US', de: 'DE' }

export function MarketProvider({ children }) {
  const { isSignedIn, isLoaded } = useAuth()
  const { i18n } = useTranslation()
  const remembered = cached()
  const [packs, setPacks] = useState(remembered?.packs ?? [TR_FALLBACK])
  const [marketCode, setMarketCode] = useState(remembered?.market ?? 'TR')

  useEffect(() => {
    // Signed out, a remembered market belongs to whoever used this device
    // last and is being removed (storage.forgetEveryUser); it does not apply.
    if (!isLoaded || isSignedIn) return
    let cancelled = false
    api.get('/users/markets')
      .then(res => {
        if (cancelled || !res.data?.markets?.length) return
        setPacks(res.data.markets)
        setMarketCode(MARKET_BY_LANGUAGE[(i18n.language || '').slice(0, 2)] || 'TR')
      })
      .catch(() => { /* the fallback stays; formatting must never break */ })
    return () => { cancelled = true }
  // Once, from the language the visitor arrived in. Switching language
  // afterwards does not move the market: the two are independent choices
  // everywhere else in the app, and stay so here.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isLoaded, isSignedIn])

  useEffect(() => {
    if (!isSignedIn) return
    let cancelled = false
    async function load() {
      try {
        const [marketsRes, meRes] = await Promise.all([
          api.get('/users/markets'),
          getMe(),
        ])
        if (cancelled) return
        const fetched = marketsRes.data?.markets
        const chosen = meRes.data?.market
        if (fetched?.length) setPacks(fetched)
        if (chosen) setMarketCode(chosen)
        if (fetched?.length && chosen) {
          writeJSON(CACHE_KEY, { packs: fetched, market: chosen })
        }
      } catch {
        // Keep whatever we already have — formatting must never break, and
        // the remembered market is a better guess than Türkiye for everyone
        // who is not in it.
      }
    }
    load()
    return () => { cancelled = true }
  }, [isSignedIn])

  // The market every page reads is the SAVED one. Switching used to be
  // optimistic: the header flipped to TR at once while the server still
  // held US, and the page on screen never fetched again — a reader on the
  // Turkish market looked at New Jersey and Connecticut. Pages fetch from
  // the server, the server reads the saved market, so the switch takes
  // effect only once the save has landed. The selector shows the choice
  // meanwhile (pendingMarket), so it still responds at once.
  const [pendingMarket, setPendingMarket] = useState(null)
  // Why the last switch did not happen, in the server's words (it refuses
  // when no exchange rate can be read). The selector used to snap back
  // with no explanation.
  const [marketError, setMarketError] = useState(null)
  const clearMarketError = useCallback(() => setMarketError(null), [])

  useEffect(() => {
    if (!marketError) return undefined
    const timer = setTimeout(() => setMarketError(null), 6000)
    return () => clearTimeout(timer)
  }, [marketError])

  const setMarket = useCallback(async (code) => {
    if (pendingMarket || code === marketCode) return
    setPendingMarket(code)
    setMarketError(null)
    try {
      await api.patch('/users/me/market', { market: code })
      writeJSON(CACHE_KEY, { packs, market: code })
      setMarketCode(code)
    } catch (err) {
      // Save failed: the selector returns to the market that is in force.
      setMarketError(extractErrorMessage(err, true))
    } finally {
      setPendingMarket(null)
    }
  }, [marketCode, packs, pendingMarket])

  const value = useMemo(() => {
    const pack = packs.find(p => p.code === marketCode) ?? TR_FALLBACK
    const nf = new Intl.NumberFormat(pack.locale, { maximumFractionDigits: 0 })
    const currencyFormatters = new Map()

    /** Number: 100000 → "100.000" (tr-TR) / "100,000" (en-US) */
    const fmt = (n) => nf.format(n)

    /**
     * Money: defaults to the market currency; TL-denominated components
     * pin 'TRY'. Turkish convention is preserved ("100.000 TL"); other
     * currencies follow Intl rules ("$1,234").
     */
    const money = (n, currency = pack.currency) => {
      if (currency === 'TRY') return `${nf.format(Math.round(n))} TL`
      let cf = currencyFormatters.get(currency)
      if (!cf) {
        cf = new Intl.NumberFormat(pack.locale, {
          style: 'currency', currency, maximumFractionDigits: 0,
        })
        currencyFormatters.set(currency, cf)
      }
      return cf.format(n)
    }

    /** Unit label for "big number + small unit" layouts */
    const unit = pack.currency === 'TRY' ? 'TL' : (pack.currency_symbol || pack.currency)

    return {
      market: pack.code, pack, packs, fmt, money, unit,
      setMarket, pendingMarket, marketError, clearMarketError,
    }
  }, [packs, marketCode, setMarket, pendingMarket, marketError, clearMarketError])

  return <MarketContext.Provider value={value}>{children}</MarketContext.Provider>
}

export default MarketContext
