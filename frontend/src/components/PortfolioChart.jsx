import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts'
import { allocationColors } from '../utils/palette'
import { useTranslation } from 'react-i18next'
import AssetCard from './AssetCard'
import { useMemo, useState } from 'react'
import { percent } from '../utils/format'




export default function PortfolioChart({ allocations = [], selectedTicker, onSliceClick }) {
  const { t } = useTranslation()
  const [internalActive, setInternalActive] = useState(null)
  const isControlled = selectedTicker !== undefined
  const active = isControlled ? selectedTicker : internalActive

  const selectedIndex = allocations.findIndex(a => a.ticker === active)
  const selectedAllocation = selectedIndex >= 0 ? allocations[selectedIndex] : null

  // The page renders from cache first, then re-renders when the fresh copy
  // arrives. A brand-new (though equal) array makes Recharts restart its
  // animation, so the wheel visibly stuttered and drew itself twice. Keeping
  // the reference stable across equal refreshes keeps the animation to one
  // pass; genuinely different weights still produce a new array and animate.
  const signature = allocations
    .map(a => `${a.ticker}:${(a.weight * 100).toFixed(1)}`)
    .join('|')

  const data = useMemo(
    () => allocations.map(a => ({
      name: a.name,
      ticker: a.ticker,
      value: parseFloat((a.weight * 100).toFixed(1)),
      category: a.category,
    })),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [signature],
  )

  // Computed once for the whole list so the pie, the legend dot and the
  // percentage of a given asset are always the same colour.
  const colors = useMemo(
    () => allocationColors(allocations),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [signature],
  )

  function handleClick(entry) {
    const ticker = entry.ticker
    const next = ticker === active ? null : ticker
    if (!isControlled) setInternalActive(next)
    onSliceClick?.(next)
  }


  return (
    <div className="card">
      <h3 style={{ marginBottom: 16 }}>{t('bridge.chartTitle')}</h3>
      <div role="img" aria-label={t('bridge.chartTitle')}>
        <ResponsiveContainer width="100%" height={240}>
          <PieChart>
            <Pie
              data={data}
              cx="50%" cy="50%"
              innerRadius={60} outerRadius={95}
              paddingAngle={3}
              dataKey="value"
              animationDuration={500}
              onClick={handleClick}
              cursor="pointer"
            >
              {data.map((entry, i) => (
                <Cell
                  key={entry.ticker}
                  fill={colors[i]}
                  opacity={active && active !== entry.ticker ? 0.4 : 1}
                  stroke={active === entry.ticker ? '#fff' : 'transparent'}
                  strokeWidth={2}
                />
              ))}
            </Pie>
            <Tooltip
              formatter={(v) => [percent(v, { decimals: 1 })]}
              contentStyle={{
                background: 'var(--bg-card)', border: '1px solid var(--border)',
                borderRadius: 8, fontSize: 13, color: 'var(--text)',
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Legend rows */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 4, marginTop: 8 }}>
        {data.map((d, i) => (
          <button
            key={d.ticker}
            type="button"
            aria-pressed={active === d.ticker}
            style={{
              display: 'flex', alignItems: 'center', gap: 10,
              cursor: 'pointer', width: '100%', textAlign: 'left',
              minHeight: 'var(--touch-target)', padding: '6px 10px',
              borderRadius: 8, border: 'none', fontFamily: 'inherit',
              background: active === d.ticker ? 'var(--bg-input)' : 'transparent',
            }}
            onClick={() => handleClick(d)}
          >
            {/* Another row selected: fade the dot (a graphic), mute the text (ui-audit rule: no opacity on text). */}
            <span style={{ width: 10, height: 10, borderRadius: '50%', background: colors[i], flexShrink: 0, opacity: active && active !== d.ticker ? 0.4 : 1 }} />
            <span style={{ fontSize: 13, flex: 1, color: active && active !== d.ticker ? 'var(--text-muted)' : 'var(--text)' }}>{d.name}</span>
            <span className="num" style={{ fontSize: 13, fontWeight: 700, color: 'var(--text)' }}>{percent(d.value, { decimals: 1 })}</span>
          </button>
        ))}
      </div>

      {/* Quick glance card — appears right under the chart, in the slice colour */}
      {selectedAllocation && (
        <AssetCard allocation={selectedAllocation} index={selectedIndex}
                   color={colors[selectedIndex]} onClose={() => { if (!isControlled) setInternalActive(null); onSliceClick?.(null) }} />
      )}

    </div>
  )
}
