import axios from 'axios'
import i18next from 'i18next'

// The API is versioned. Every call goes through /api/v1 so that a future
// breaking change can ship as /api/v2 without stranding this client. The
// backend still answers the old unprefixed paths, deprecated, purely so that
// a cached bundle from before this change keeps working — the frontend and
// the backend deploy independently, and neither can assume the other shipped.
const API_VERSION = '/api/v1'
const API_ROOT = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_ROOT.replace(/\/+$/, '')}${API_VERSION}`,
  // Bound infinite hangs (Render cold-start + slow AI) — a timed-out request
  // becomes a retryable "no response" for idempotent calls below.
  // Generous: a free-tier backend waking from spin-down can take 50-90s on
  // the very first request — timing out at 60s turns a slow success into
  // an error the user sees.
  timeout: 120000,
})

/**
 * Clerk session tokens expire in ~1 minute. Fetching a token once and
 * storing it produces "Signature has expired" errors. Solution: AuthBridge
 * (App.jsx) registers Clerk's getToken here; the interceptor pulls a fresh
 * token on EVERY request — free, since Clerk caches and auto-refreshes
 * internally.
 */
let tokenGetter = null

export function registerTokenGetter(fn) {
  tokenGetter = fn
  if (!fn) setAuthToken(null)
  forgetMe()          // another account may be signing in on this device
}

/**
 * GET /users/me, shared.
 *
 * Ten components each asked for it on their own, and the nav asked again on
 * every route change: three or four identical requests at once, each a
 * round trip to a server that may be waking from sleep. Callers that arrive
 * together share one request, and the answer is reused for a few seconds.
 * Any write (PATCH/POST/PUT/DELETE) drops it, so a changed path, market or
 * profile is read fresh by whoever asks next.
 */
const ME_TTL_MS = 5000
let meInflight = null
let meValue = null
let meAt = 0
const inFlight = new Map()

export function forgetMe() {
  meValue = null
  meInflight = null
  // Drop any in-flight GET coalescing entries so a market switch, account
  // switch, or mutation never returns a pre-switch promise to a fresh mount.
  inFlight.clear()
}

export function getMe() {
  if (meValue && Date.now() - meAt < ME_TTL_MS) return Promise.resolve(meValue)
  if (!meInflight) {
    const request = api.get('/users/me')
      .then(res => {
        if (meInflight === request) { meValue = res; meAt = Date.now() }
        return res
      })
      .finally(() => { if (meInflight === request) meInflight = null })
    meInflight = request
  }
  return meInflight
}

api.interceptors.request.use(async (config) => {
  if (tokenGetter) {
    try {
      const token = await tokenGetter()
      if (token) config.headers.Authorization = `Bearer ${token}`
    } catch {
      // if the token can't be fetched, send the request anyway — backend answers 401
    }
  }
  // The backend also speaks to the user (quiz, advisor, engine explanations) —
  // it needs to know which language this device is set to. Reading i18next
  // directly avoids an ineffective dynamic import of src/i18n.js.
  config.headers['X-Lumos-Lang'] = i18next.language || 'tr'
  return config
})

// Backwards compatibility: old page-load calls are now harmless
// (the interceptor overwrites this with a fresh token on every request).
export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}

/**
 * Cold-start resilience: Render's free tier spins the backend down after
 * inactivity; the first request during wake-up can hit the proxy's 502/503
 * (or take ~30-50s). Instead of surfacing an error, retry with backoff.
 *
 * Retry safety: 502/503 come from Render's proxy BEFORE the app processes
 * the request, so any method is safe to retry. On pure network errors and
 * 504 the app may have processed the request, so only idempotent methods
 * are retried (never POST — e.g. a duplicate holding must be impossible).
 */
export const RETRY_DELAYS_MS = [2000, 5000, 10000, 20000]
const IDEMPOTENT = new Set(['get', 'head', 'options', 'put', 'delete', 'patch'])

/** Exported for tests — the safety-critical retry decision in one place. */
export function shouldRetry({ hasResponse, status, method, retryCount, appAnswered = false }) {
  // A 502/503 from the PROXY means the request never reached the app, so it
  // is safe to send again whatever the method. A 503 the app wrote itself
  // (prices or the AI are down, no exchange rate) carries a message for the
  // reader: retrying it sent every such request five times over 37 seconds
  // before showing that message, POSTs included.
  const proxyLevel = (status === 502 || status === 503) && !appAnswered
  const maybeProcessed = !hasResponse || status === 504
  const retryable = proxyLevel || (maybeProcessed && IDEMPOTENT.has(method))
  return retryable && retryCount < RETRY_DELAYS_MS.length
}

/**
 * Version fallback, for the deploy window only.
 *
 * The frontend and the backend deploy from the same push but not at the same
 * speed: Vercel is usually live in under a minute while Render rebuilds and
 * boots. So there is a window where THIS bundle, which calls /api/v1, is
 * talking to a server that only serves the old unprefixed paths — and every
 * request in that window would 404. That is a broken app, not a slow one.
 *
 * So a 404 under the version prefix is retried once at the legacy path, and
 * the answer is remembered for the session: after the first probe there is no
 * extra round-trip either way.
 *
 * Delete this, and the legacy mount in backend/main.py, together — once no
 * deployed bundle predates the prefix, neither has a job.
 */
let legacyFallback = false

function withoutVersion(url = '') {
  return url.replace(API_VERSION, '')
}

api.interceptors.request.use((config) => {
  if (legacyFallback && config.baseURL?.endsWith(API_VERSION)) {
    config.baseURL = withoutVersion(config.baseURL)
  }
  return config
})

api.interceptors.response.use(
  (res) => {
    if ((res.config?.method || 'get').toLowerCase() !== 'get') forgetMe()
    return res
  },
  async (error) => {
    const cfg = error.config
    if (!cfg || error.code === 'ERR_CANCELED') return Promise.reject(error)

    // A 404 from a versioned call means the server predates the prefix — not
    // that the resource is missing. Try once without it before giving up.
    if (error.response?.status === 404 && !legacyFallback && !cfg.__triedLegacy
        && (cfg.baseURL || '').includes(API_VERSION)) {
      cfg.__triedLegacy = true
      cfg.baseURL = withoutVersion(cfg.baseURL)
      const retried = await api.request(cfg).catch(() => null)
      if (retried) {
        // It worked unprefixed: the server is the old one. Stop paying for
        // the probe on every subsequent call.
        legacyFallback = true
        return retried
      }
      return Promise.reject(error)
    }

    cfg.__retryCount = cfg.__retryCount || 0
    const ok = shouldRetry({
      hasResponse: !!error.response,
      status: error.response?.status,
      // The app's own errors are JSON with a `detail`; a proxy's are not.
      appAnswered: typeof error.response?.data?.detail === 'string',
      method: (cfg.method || 'get').toLowerCase(),
      retryCount: cfg.__retryCount,
    })
    if (!ok) return Promise.reject(error)

    const delay = RETRY_DELAYS_MS[cfg.__retryCount]
    cfg.__retryCount += 1
    await new Promise(r => setTimeout(r, delay))
    return api.request(cfg)
  }
)

/**
 * Coalesce identical GETs that are in flight at the same time.
 *
 * The dashboard mounts six components that each fetch what they need, and two
 * of those needs overlap: /holdings/summary is wanted by the page and by the
 * allocation comparison, /users/me/readiness by the courage score and by the
 * background illumination. Every visit therefore made two requests nobody
 * asked for — and on a free instance waking from sleep that is the difference
 * between slow and "the page doesn't load".
 *
 * Coalescing rather than caching on purpose: a second call gets the SAME
 * response as the first, but a later call still goes to the network. Nothing
 * becomes stale, and no component has to know another exists.
 *
 * GET only. Two identical POSTs are two intentions, not one.
 */
function coalesceKey(config) {
  const params = config.params ? JSON.stringify(config.params) : ''
  const lang = i18next.language || 'tr'
  return `${lang}|${config.url}?${params}`
}

const rawGet = api.get.bind(api)
api.get = (url, config = {}) => {
  // An explicit signal means the caller intends to control this request.
  if (config.signal) return rawGet(url, config)

  const key = coalesceKey({ url, params: config.params })
  const existing = inFlight.get(key)
  if (existing) return existing

  const promise = rawGet(url, config).finally(() => inFlight.delete(key))
  inFlight.set(key, promise)
  return promise
}

/** Exported for tests. */
export function inFlightCount() {
  return inFlight.size
}

/**
 * FastAPI error 'detail' is a string for our own HTTPExceptions, but
 * Pydantic validation errors (422) return an array of objects — render
 * either safely instead of letting React print "[object Object]".
 */
export function extractErrorMessage(err, fallback) {
  const detail = err?.response?.data?.detail
  if (!detail) return fallback
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map(d => d.msg || JSON.stringify(d)).join(', ')
  }
  return fallback
}

export default api
