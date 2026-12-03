import { useState, useCallback, useRef } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuth } from '@clerk/clerk-react'
import api, { extractErrorMessage, setAuthToken } from '../utils/api'
import { readJSON, writeJSON, userKey } from '../utils/storage'
import { rememberProfile } from '../utils/homeRoute'
import useMarket from './useMarket'

// The recommendation is deterministic for a given (risk, budget, market, lang) —
// cache it per user/market/language so revisiting renders instantly without
// hydrating stale currency or another language's prose after a switch.
function cacheSlot(userId, market = 'TR', lang = 'tr') {
  return userKey(`portfolio-${market}-${lang}`, userId)
}

export function readCachedPortfolio(userId, market = 'TR', lang = 'tr') {
  return readJSON(cacheSlot(userId, market, lang))
}

function cachePortfolio(userId, market, lang, data) {
  writeJSON(cacheSlot(userId, market, lang), data)
}

export default function usePortfolio() {
  const { t, i18n } = useTranslation()
  const { market } = useMarket()
  const lang = (i18n.language || 'tr').split('-')[0]
  const { getToken, userId } = useAuth()
  const [portfolio, setPortfolio] = useState(() => readCachedPortfolio(userId, market, lang))
  const [profile, setProfile] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const recommendSeq = useRef(0)

  async function ensureAuth() {
    const token = await getToken()
    setAuthToken(token)
  }

  // useCallback — needed as a useEffect dependency in DashboardPage.
  // Return contract: profile object = saved profile exists; null = server
  // DEFINITIVELY says there is none; undefined = transient error (network,
  // cold start) — callers must not treat an error as "no profile".
  const loadProfile = useCallback(async () => {
    try {
      await ensureAuth()
      const res = await api.get('/profile')
      setProfile(res.data)
      return res.data ?? null
    } catch {
      return undefined
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [getToken])

  async function recommend(riskScore, budget) {
    const seq = ++recommendSeq.current
    // Instant render from cache; the fresh copy replaces it silently below.
    const cached = readCachedPortfolio(userId, market, lang)
    // A hybrid reader's portfolio is built on the market part of their
    // budget split, so its own `budget` is smaller than the one requested;
    // the plan carries the requested total.
    const cachedFor = cached?.metadata?.plan?.total_budget ?? cached?.budget
    const hasCache = cached && cached.risk_score === riskScore && cachedFor === budget
    if (hasCache) setPortfolio(cached)
    setIsLoading(!hasCache)
    setError(null)
    try {
      await ensureAuth()
      const res = await api.post('/recommend', {
        risk_score: riskScore,
        budget: budget,
      })
      if (seq !== recommendSeq.current) return null
      // Identical refresh must not re-render the page (it restarts the pie
      // animation and re-mounts every card — visible jank on phones).
      if (!hasCache || JSON.stringify(res.data) !== JSON.stringify(cached)) {
        setPortfolio(res.data)
        cachePortfolio(userId, market, lang, res.data)
      }
      return res.data
    } catch (err) {
      if (seq !== recommendSeq.current) return null
      // With a cached portfolio on screen, a transient refresh failure is
      // not worth an error banner.
      if (!hasCache) setError(extractErrorMessage(err, t('recommend.error')))
    } finally {
      if (seq === recommendSeq.current) setIsLoading(false)
    }
  }

  async function saveProfile(answers) {
    setIsLoading(true)
    setError(null)
    try {
      await ensureAuth()
      const res = await api.post('/profile', answers)
      setProfile(res.data)
      // The next open goes straight to the dashboard (utils/homeRoute).
      rememberProfile(userId)
      return res.data
    } catch (err) {
      setError(extractErrorMessage(err, t('quiz.saveError')))
    } finally {
      setIsLoading(false)
    }
  }

  return { portfolio, profile, isLoading, error, loadProfile, recommend, saveProfile }
}
