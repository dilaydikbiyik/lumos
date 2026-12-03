// Social apps open links in an embedded webview instead of the real browser.
// Google refuses OAuth in those (error: disallowed_useragent), so "Sign in with
// Google" simply fails for anyone arriving from a LinkedIn or Instagram post —
// exactly the traffic a launch post brings. We can't fix their webview, but we
// can tell the user to open the page in their browser before they hit the wall.
export const IN_APP_MARKERS = [
  'LinkedInApp',
  'FBAN', 'FBAV', 'FB_IAB',   // Facebook / Messenger
  'Instagram',
  'Twitter',
  'Line/',
  'MicroMessenger',           // WeChat
  'BytedanceWebview', 'musical_ly', 'TikTok',
  'Snapchat',
  'Pinterest',
]

export function isInAppBrowser(uaOverride) {
  const ua = typeof uaOverride === 'string'
    ? uaOverride
    : (typeof navigator !== 'undefined' ? navigator.userAgent || '' : '')
  if (!ua) return false
  return IN_APP_MARKERS.some(marker => ua.includes(marker))
}
