import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import AppHeader from '../components/AppHeader'
import AssetClasses from '../components/AssetClasses'
import Disclaimer from '../components/Disclaimer'
import IsikTut from '../components/IsikTut'
import api from '../utils/api'
import useMarket from '../hooks/useMarket'
import { percent, shortDate } from '../utils/format'

/**
 * The stock explorer: as broad as a brokerage's list, built to teach.
 *
 * Asked for because the portfolio page only ever names funds, and a reader
 * who has heard of THYAO, Apple or SAP wants to see them. The page lists the
 * largest companies on their market's exchange — and is built so that it
 * cannot become a recommendation, because that is the line the legal review
 * is about:
 *
 *  - the list is the same for every reader on a market; the endpoint never
 *    sees the profile;
 *  - it is sorted by NAME, so it is never a leaderboard of last year's
 *    winners;
 *  - nothing says buy, suits or fits.
 *
 * What each row teaches is the measured comparison a beginner most needs
 * before picking a single company: over the same five years, how far did it
 * fall at its worst, and how far did the whole index fall? The headline
 * counts how many in the current view fell harder — on live data, 25 of 25
 * in Türkiye. That number is the argument for the funds on the portfolio
 * page, made by the reader's own scrolling rather than by the app's say-so.
 */
export default function StocksPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  // Kinds of investment first: before a single company means anything, a
  // beginner needs to see where cash, bonds, gold and stocks sit next to
  // each other. The explorer only fetches when its tab is opened.
  const [tab, setTab] = useState('classes')
  return (
    <div className="page">
      <AppHeader />
      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        <button
          type="button"
          className="btn btn-ghost"
          style={{ alignSelf: 'flex-start', minHeight: 'var(--touch-target)' }}
          onClick={() => (window.history.length > 1 ? navigate(-1) : navigate('/recommend'))}
        >
          {t('common.back')}
        </button>
        <div role="tablist" style={{ display: 'flex', gap: 8 }}>
          {['classes', 'stocks'].map(k => (
            <button key={k} type="button" role="tab" aria-selected={tab === k}
                    className={tab === k ? 'btn btn-primary' : 'btn btn-ghost'}
                    style={{ flex: 1, minHeight: 'var(--touch-target)' }} onClick={() => setTab(k)}>
              {t(k === 'classes' ? 'assetClasses.tabClasses' : 'assetClasses.tabStocks')}
            </button>
          ))}
        </div>
        {tab === 'classes' ? <AssetClasses /> : <CompanyExplorer />}
        <Disclaimer />
      </div>
    </div>
  )
}

function CompanyExplorer() {
  const { t, i18n } = useTranslation()
  const { market } = useMarket()
  const [data, setData] = useState(null)
  const [error, setError] = useState(false)
  const [retry, setRetry] = useState(0)
  const [query, setQuery] = useState('')
  const [sector, setSector] = useState('')
  const [open, setOpen] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.get('/stocks/explore')
      .then(res => {
        if (!cancelled) {
          setData(res.data)
          setError(false)
          setSector('')
          setOpen(null)
        }
      })
      .catch(() => { if (!cancelled) setError(true) })
    return () => { cancelled = true }
  }, [retry, market, i18n.language])

  const stocks = useMemo(() => data?.stocks || [], [data])
  const sectors = useMemo(() => [...new Set(stocks.map(s => s.sector))].sort(), [stocks])
  const shown = useMemo(() => {
    const q = query.trim().toLocaleLowerCase(i18n.language)
    // Sorted again here, in the reader's own alphabet. The API sorts by name
    // with a plain casefold, which puts Şişecam and Türk Hava Yolları after
    // "Z" — alphabetical in Unicode, not in Turkish.
    const collator = new Intl.Collator(i18n.language)
    return stocks
      .filter(s => (!sector || s.sector === sector)
        && (!q
          || s.name.toLocaleLowerCase(i18n.language).includes(q)
          || s.ticker.toLocaleLowerCase(i18n.language).includes(q)))
      .sort((a, b) => collator.compare(a.name, b.name))
  }, [stocks, query, sector, i18n.language])

  const index = data?.index
  const harder = index ? shown.filter(s => s.worst_drop_pct < index.worst_drop_pct).length : 0

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        <div>
          <h2>{t('stocks.title')}</h2>
          <p style={{ fontSize: 13, marginTop: 4 }}>{t('stocks.subtitle')}</p>
        </div>

        {/* Said before the list, not under it: this is the page's terms. */}
        <div className="card" style={{ borderColor: 'var(--firefly-dim)', fontSize: 12.5, lineHeight: 1.6 }}>
          <strong>{t('stocks.notAdviceTitle')}</strong>
          <p style={{ margin: '4px 0 0' }}>{t('stocks.notAdvice')}</p>
          {data?.as_of && (
            <p style={{ margin: '6px 0 0', color: 'var(--text-dim)' }}>
              {t('stocks.asOf', { date: shortDate(data.as_of), years: data.window_years })}
              {' '}
              {t(data.dividends_included ? 'stocks.basisTotal' : 'stocks.basisPrice')}
            </p>
          )}
        </div>

        {error && (
          <div role="alert">
            <p style={{ fontSize: 13, color: 'var(--text-dim)' }}>{t('stocks.error')}</p>
            <button type="button" className="btn btn-ghost" style={{ marginTop: 8 }} onClick={() => { setError(false); setRetry(r => r + 1) }}>{t('common.tryAgain')}</button>
          </div>
        )}
        {!data && !error && <div role="status" aria-label={t('common.loading')} className="spinner" style={{ margin: '24px auto' }} />}
        {data && !data.available && <p style={{ fontSize: 13 }}>{t('stocks.unavailable')}</p>}

        {index && shown.length > 0 && (
          <div className="card">
            <strong style={{ fontSize: 15 }}>
              {t('stocks.lessonHeadline', { harder, total: shown.length })}
            </strong>
            <p style={{ fontSize: 12.5, lineHeight: 1.6, margin: '6px 0 0' }}>
              {t('stocks.indexLine', {
                index: index.name || index.ticker,
                drop: percent(index.worst_drop_pct),
                real: index.real_change_pct == null ? '—' : percent(index.real_change_pct),
              })}
            </p>
            {/* The rows lean on three words; each is explained once here,
                not inside every row's toggle (a button cannot hold a button). */}
            <p style={{ fontSize: 12, lineHeight: 1.6, margin: '8px 0 0', color: 'var(--text-dim)' }}>
              {t('stocks.termsIntro')}{' '}
              <IsikTut term="drawdown">{t('stocks.worstDrop')}</IsikTut>{' · '}
              <IsikTut term="volatilite">{t('stocks.termSwing')}</IsikTut>{' · '}
              <IsikTut term="reel getiri">{t('stocks.termReal')}</IsikTut>
            </p>
          </div>
        )}

        {stocks.length > 0 && (
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <input className="input" style={{ flex: '1 1 180px' }} value={query}
                   placeholder={t('stocks.search')} aria-label={t('stocks.search')}
                   onChange={e => setQuery(e.target.value)} />
            <select className="input" style={{ flex: '1 1 180px' }} value={sector}
                    aria-label={t('stocks.sectorFilter')}
                    onChange={e => setSector(e.target.value)}>
              <option value="">{t('stocks.allSectors')}</option>
              {sectors.map(s => <option key={s} value={s}>{t(`stocks.sector.${s}`)}</option>)}
            </select>
          </div>
        )}

        {stocks.length > 0 && shown.length === 0 && (
          <p style={{ fontSize: 13, color: 'var(--text-dim)' }}>{t('stocks.empty')}</p>
        )}

        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {shown.map(s => {
            const expanded = open === s.ticker
            const fellHarder = index && s.worst_drop_pct < index.worst_drop_pct
            return (
              <div key={s.ticker} className="card" style={{ padding: 0 }}>
                <button type="button" onClick={() => setOpen(expanded ? null : s.ticker)}
                        aria-expanded={expanded}
                        style={{
                          width: '100%', background: 'none', border: 'none', cursor: 'pointer',
                          color: 'inherit', font: 'inherit', textAlign: 'left', padding: '12px 14px',
                          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                          gap: 12, minHeight: 'var(--touch-target)',
                        }}>
                  <span style={{ minWidth: 0 }}>
                    <strong style={{ fontSize: 14 }}>{s.name}</strong>
                    <span style={{ display: 'block', fontSize: 11.5, color: 'var(--text-dim)' }}>
                      {s.ticker} · {t(`stocks.sector.${s.sector}`)}
                    </span>
                  </span>
                  <span style={{ textAlign: 'right', flexShrink: 0 }}>
                    <span className="num" style={{ fontSize: 13, fontWeight: 700,
                      color: fellHarder ? 'var(--red)' : 'inherit' }}>
                      {percent(s.worst_drop_pct)}
                    </span>
                    <span style={{ display: 'block', fontSize: 'var(--t-micro)', color: 'var(--text-dim)' }}>
                      {t('stocks.worstDrop')}
                    </span>
                  </span>
                </button>
                {expanded && (
                  <div style={{ padding: '0 14px 14px', fontSize: 12.5, lineHeight: 1.65 }}>
                    <p style={{ margin: 0 }}>
                      {t(fellHarder ? 'stocks.lessonHarder' : 'stocks.lessonCalmer', {
                        drop: percent(s.worst_drop_pct),
                        index: percent(index?.worst_drop_pct),
                      })}
                    </p>
                    <p style={{ margin: '6px 0 0' }}>
                      {t('stocks.swing', {
                        times: s.swing_vs_index != null
                          ? new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1 }).format(s.swing_vs_index)
                          : '—',
                      })}
                    </p>
                    <p style={{ margin: '6px 0 0', color: 'var(--text-dim)' }}>
                      {s.real_change_pct == null
                        ? t('stocks.nominalOnly', { change: percent(s.change_pct) })
                        : t('stocks.realReturn', { real: percent(s.real_change_pct), nominal: percent(s.change_pct) })}
                    </p>
                  </div>
                )}
              </div>
            )
          })}
        </div>
    </div>
  )
}
