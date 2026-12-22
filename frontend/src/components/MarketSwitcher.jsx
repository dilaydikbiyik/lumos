import useMarket from '../hooks/useMarket'
import { useTranslation } from 'react-i18next'
import HeaderSelect from './HeaderSelect'

/**
 * Market selector — currency, number format and data sources follow the
 * selected pack. Markets without live data are HONESTLY labelled; they
 * are selectable, but TR-data pages show an "integration on the way"
 * state instead of masquerading foreign data.
 */
export default function MarketSwitcher({ compact = false }) {
  const { t } = useTranslation()
  const { market, packs, setMarket, pendingMarket, marketError, clearMarketError } = useMarket()
  if (packs.length < 2) return null

  return (
    <>
    <HeaderSelect
      label={t('market.label')}
      value={pendingMarket ?? market}
      onChange={setMarket}
      ariaLabel={t('market.select')}
      compact={compact}
      disabled={Boolean(pendingMarket)}
    >
      {packs.map(p => (
        <option key={p.code} value={p.code}>
          {compact ? p.code : `${p.code} · ${p.name} (${p.currency})`}
          {!compact && !p.live_housing_index ? ' — ' + t('market.limitedData') : ''}
        </option>
      ))}
    </HeaderSelect>
    {marketError && (
      <div role="alert" className="market-error-toast">
        <span>{marketError === true ? t('market.switchFailed') : marketError}</span>
        <button
          type="button"
          onClick={clearMarketError}
          aria-label={t('common.close')}
          style={{
            background: 'none', border: 'none', color: 'var(--text-muted)',
            cursor: 'pointer', fontSize: 16, lineHeight: 1, padding: '6px 8px',
            minWidth: 'var(--touch-target)', minHeight: 'var(--touch-target)',
            display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          ✕
        </button>
      </div>
    )}
    </>
  )
}
