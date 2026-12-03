import { Capacitor } from '@capacitor/core'
import { isNativeApp } from './platform'

/**
 * In-app purchase in the store build, through RevenueCat.
 *
 * Apple and Google require digital subscriptions bought inside a native app
 * to go through store billing, and forbid pointing to a web checkout from the
 * app. So the native shell sells through RevenueCat (StoreKit on iOS, Play
 * Billing on Android, reporting to the backend by webhook), and the web sells
 * through Lemon Squeezy. Without the platform's SDK key the native app simply
 * shows no buy button.
 *
 * The RevenueCat offering must hold two packages whose identifiers are
 * "plus" and "pro", each granting the entitlement of the same name — that
 * is what the backend reads (docs/billing-setup.md).
 */
function apiKeyForPlatform() {
  const platform = Capacitor.getPlatform()
  if (platform === 'android') return import.meta.env.VITE_REVENUECAT_ANDROID_KEY
  if (platform === 'ios') return import.meta.env.VITE_REVENUECAT_IOS_KEY
  return ''
}

let configuredFor = null
let configuring = null

async function sdk() {
  const { Purchases } = await import('@revenuecat/purchases-capacitor')
  return Purchases
}

export function nativePurchasesAvailable() {
  return isNativeApp() && Boolean(apiKeyForPlatform())
}

/** Configure once per signed-in account; the Clerk id is the app user id,
    which is how the webhook finds the reader. */
export async function configurePurchases(userId) {
  if (!nativePurchasesAvailable() || !userId || configuredFor === userId) return
  if (configuring) return configuring
  configuring = (async () => {
    const Purchases = await sdk()
    if (configuredFor) await Purchases.logIn({ appUserID: userId })
    else await Purchases.configure({ apiKey: apiKeyForPlatform(), appUserID: userId })
    configuredFor = userId
  })().finally(() => { configuring = null })
  return configuring
}

/** Detach RevenueCat from the departing account on sign-out so a shared
    device never attributes the next user's purchases to the previous id. */
export async function resetPurchases() {
  if (!configuredFor) return
  const prev = configuredFor
  configuredFor = null
  try {
    const Purchases = await sdk()
    if (prev) await Purchases.logOut()
  } catch { /* ignore when already anonymous or outside native runtime */ }
}

/** {plus, pro} → RevenueCat package, from the current offering. */
export async function nativePackages() {
  const Purchases = await sdk()
  const offerings = await Purchases.getOfferings()
  const packages = offerings?.current?.availablePackages || []
  const byPlan = {}
  for (const p of packages) {
    if (p.identifier === 'plus' || p.identifier === 'pro') byPlan[p.identifier] = p
  }
  return byPlan
}

export async function buyNative(pkg) {
  const Purchases = await sdk()
  return Purchases.purchasePackage({ aPackage: pkg })
}

export async function restoreNative() {
  const Purchases = await sdk()
  return Purchases.restorePurchases()
}
