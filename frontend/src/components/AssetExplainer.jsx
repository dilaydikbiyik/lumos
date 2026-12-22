import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import useMarket from '../hooks/useMarket'
import { percentFromWeight } from '../utils/format'
import { withAlpha, CATEGORY_COLORS } from '../utils/palette'
import Icon, { CountryBadge } from './Icon'

/**
 * "What is it / why is it in your portfolio / what's the risk" card for
 * every portfolio item. Static dictionary based — no LLM call, zero cost.
 *
 * The educational copy lives in the locale files (explainer.byTicker.* /
 * explainer.byCategory.*); only language-independent presentation stays here.
 * Ticker dots are folded to underscores because "." nests i18next keys.
 */

const ASSET_META = {
  'XU100.IS': { country: 'TR' },
  'SPY':      { country: 'US' },
  'QQQ':      { icon: 'cpu' },
  'GLD':      { icon: 'coins' },
  'VNQ':      { icon: 'building' },
  'SCHH':     { icon: 'home' },
  'VXUS':     { icon: 'globe' },
  // The German UCITS universe. EU retail cannot hold US-domiciled ETFs, so
  // these are the only funds a German reader is ever shown.
  'EXS1.DE':  { country: 'DE' },
  'IUSA.DE':  { country: 'US' },
  'EUNL.DE':  { icon: 'globe' },
  '4GLD.DE':  { icon: 'coins' },
  'IQQP.DE':  { icon: 'building' },
  'XEON.DE':  { icon: 'banknote' },
  'EXHA.DE':  { icon: 'landmark' },
}

// A category with no entry here fell through to 'stocks', so a German BOND
// ETF was explained as a stock — the right shape of card with the wrong
// content in it, which is worse than no card at all.
const CATEGORY_META = {
  stocks: { icon: 'trendUp' },
  gold:   { icon: 'coins' },
  fund:   { icon: 'layers' },
  reit:   { icon: 'building' },
  cash:   { icon: 'banknote' },
  bond:   { icon: 'landmark' },
}

export default function AssetExplainer({ allocation, onClose, color }) {
  const { t, i18n } = useTranslation()
  const { pack } = useMarket()
  const [tabState, setTabState] = useState({ ticker: allocation.ticker, tab: 'what' })
  const activeTab = tabState.ticker === allocation.ticker ? tabState.tab : 'what'
  const setActiveTab = tab => setTabState({ ticker: allocation.ticker, tab })

  /**
   * Does this holding carry currency risk FOR THIS READER?
   *
   * It used to be written into the copy, which put it on the wrong axis: the
   * Turkish SPY text called a dollar ETF "a shield against the lira melting"
   * and the English text said nothing at all. So a Turkish reader in the US
   * market was told a dollar holding protects them from lira erosion they do
   * not have, and an English reader in the Turkish market — who carries the
   * exposure in full — was never warned.
   *
   * Currency risk is a fact about the money you SPEND against the money the
   * asset is PRICED IN. Both come from the server; a missing one means the
   * symbol could not be resolved, and no note is better than a guessed one.
   */
  const assetCurrency = allocation.currency
  const marketCurrency = pack?.currency
  const hasFxExposure = Boolean(
    assetCurrency && marketCurrency && assetCurrency !== marketCurrency
  )

  const tickerKey = (allocation.ticker || '').replace(/\./g, '_')
  const hasTickerCopy = i18n.exists(`explainer.byTicker.${tickerKey}.what`)
  const category = CATEGORY_META[allocation.category] ? allocation.category : 'stocks'
  const base = hasTickerCopy
    ? `explainer.byTicker.${tickerKey}`
    : `explainer.byCategory.${category}`
  const meta = (hasTickerCopy && ASSET_META[allocation.ticker]) || CATEGORY_META[category]

  // The pie slice's colour wins — the card must match what was clicked
  const accent = color || CATEGORY_COLORS[category]

  const tabs = [
    { key: 'what', label: t('explainer.tabs.what') },
    { key: 'why',  label: t('explainer.tabs.why') },
    { key: 'risk', label: t('explainer.tabs.risk') },
  ]

  return (
    <div className="card" style={{
      border: `1px solid ${withAlpha(accent, 13)}`,
      background: `linear-gradient(135deg, var(--bg-card) 0%, ${withAlpha(accent, 3)} 100%)`,
      animation: 'fade-in 0.3s ease',
      position: 'relative',
    }}>
      <button
        type="button"
        onClick={onClose}
        style={{
          position: 'absolute', top: 6, right: 6,
          background: 'none', border: 'none', color: 'var(--text-dim)',
          cursor: 'pointer', fontSize: 18, borderRadius: 10,
          width: 'var(--touch-target)', height: 'var(--touch-target)',
          display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
        }}
        aria-label={t('common.close')}
      >
        ✕
      </button>

      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 14, paddingRight: 40 }}>
        {meta.country ? (
          <CountryBadge code={meta.country} size={34} color={accent} accent={withAlpha(accent, 35)} />
        ) : (
          <span aria-hidden="true" style={{
            width: 34, height: 34, borderRadius: 10,
            background: withAlpha(accent, 10),
            border: `1px solid ${withAlpha(accent, 28)}`,
            display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
            flexShrink: 0,
          }}>
            <Icon name={meta.icon} size={18} color={accent} />
          </span>
        )}
        <div>
          <h3 style={{ fontSize: 15, fontWeight: 700 }}>
            {allocation.name}
          </h3>
          <div style={{ fontSize: 12, color: 'var(--text-dim)', display: 'flex', gap: 8, marginTop: 2, flexWrap: 'wrap' }}>
            <span>{allocation.ticker}</span>
            <span>·</span>
            <span>{t(`${base}.type`)}</span>
            <span>·</span>
            <span className="num" style={{ color: 'var(--text)', fontWeight: 600 }}>
              {percentFromWeight(allocation.weight)}
            </span>
          </div>
        </div>
      </div>

      {/* Tab selector */}
      <div role="tablist" style={{
        display: 'flex', gap: 4, marginBottom: 14,
        background: 'var(--bg)', borderRadius: 'var(--radius-xs)',
        padding: 3,
      }}>
        {tabs.map(tab => (
          <button
            key={tab.key}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.key}
            onClick={() => setActiveTab(tab.key)}
            style={{
              flex: 1, padding: '8px 4px', minHeight: 'var(--touch-target)',
              background: activeTab === tab.key ? 'var(--bg-card-2)' : 'transparent',
              border: activeTab === tab.key ? `1px solid ${withAlpha(accent, 20)}` : '1px solid transparent',
              borderRadius: 'var(--radius-xs)',
              color: activeTab === tab.key ? 'var(--text)' : 'var(--text-dim)',
              fontSize: 12, fontWeight: activeTab === tab.key ? 600 : 400,
              cursor: 'pointer', transition: 'all 0.2s ease',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 4,
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <p style={{
        fontSize: 13.5, lineHeight: 1.7, color: 'var(--text)',
        animation: 'fade-in 0.2s ease',
      }}>
        {t(`${base}.${activeTab}`)}
      </p>

      {/* Shown on the RISK tab only. It is a risk, and putting it under
          "why you own this" would read as a reason to, which is exactly the
          sentence the old Turkish copy made. */}
      {activeTab === 'risk' && hasFxExposure && (
        <div style={{
          marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border)',
        }}>
          <strong style={{ fontSize: 12.5, color: 'var(--firefly)', display: 'inline-flex', alignItems: 'center', gap: 6 }}>
            <Icon name="exchange" size={14} /> {t('explainer.fxExposure.label')}
          </strong>
          <p style={{ fontSize: 12.5, lineHeight: 1.7, marginTop: 4 }}>
            {t('explainer.fxExposure.text', { assetCurrency, marketCurrency })}
          </p>
        </div>
      )}
    </div>
  )
}
