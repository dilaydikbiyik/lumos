import { useEffect, useRef, useState } from 'react'
import { Trans, useTranslation } from 'react-i18next'
import FireflyMark from '../components/FireflyMark'
import Icon from '../components/Icon'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '@clerk/clerk-react'
import AppHeader from '../components/AppHeader'
import ChatWindow from '../components/ChatWindow'
import StructuredQuiz from '../components/StructuredQuiz'
import RiskGauge from '../components/RiskGauge'
import DebtFirstCard from '../components/DebtFirstCard'
import DeleteAccount from '../components/DeleteAccount'
import PathSwitcher from '../components/PathSwitcher'
import BeginnerGuide from '../components/BeginnerGuide'
import Glossary from '../components/Glossary'
import Section from '../components/Section'
import usePortfolio from '../hooks/usePortfolio'
import useMarket from '../hooks/useMarket'
import { getMe } from '../utils/api'
import { readJSON, writeJSON, removeKey, userKey } from '../utils/storage'
import { rememberProfile } from '../utils/homeRoute'
import { withAlpha } from '../utils/palette'
import { bandColor } from '../utils/riskBand'



export default function ProfilePage() {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const { userId } = useAuth()
  const { saveProfile, loadProfile } = usePortfolio()
  const { money } = useMarket()

  // NOTHING here blocks on the network: a returning user sees their cached
  // result instantly, a new user sees the quiz instantly (its intro is a
  // local constant). The server copy refreshes in the background.
  const cacheKey = userKey('profile', userId)
  const [displayProfile, setDisplayProfile] = useState(() => readJSON(cacheKey))
  const [investmentPath, setInvestmentPath] = useState(null)
  const [retaking, setRetaking] = useState(false)   // user chose to redo
  const [chatMode, setChatMode] = useState(false)   // chose to talk instead
  const quizStartedRef = useRef(false)              // guards against late swaps

  useEffect(() => {
    let cancelled = false
    getMe()
      .then(res => { if (!cancelled) setInvestmentPath(res.data?.investment_path ?? null) })
      .catch(() => {})
    loadProfile().then(result => {
      if (cancelled) return
      if (result?.risk_score != null) {
        // Fresh server copy — adopt it unless the user is mid-quiz, and only
        // when it actually differs (identical swaps re-render the gauge).
        const changed = JSON.stringify(result) !== JSON.stringify(displayProfile)
        if (!quizStartedRef.current && changed) setDisplayProfile(result)
        writeJSON(cacheKey, result)
      } else if (result === null) {
        // Server DEFINITIVELY has no profile — drop any stale cache
        removeKey(cacheKey)
        if (!quizStartedRef.current) setDisplayProfile(null)
      }
      // undefined = transient error (cold start etc.) — keep what we have
    })
    return () => { cancelled = true }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // Returns false when the save failed, so the chat can tell the user rather
  // than silently leaving them on a finished quiz with nowhere to go.
  async function handleProfileComplete(answers) {
    const result = await saveProfile(answers)
    if (!result) return false
    rememberProfile(userId)
    setRetaking(false)
    quizStartedRef.current = false
    setDisplayProfile(result)
    writeJSON(cacheKey, result)
    window.dispatchEvent(new Event('lumos:profile-saved'))
    return true
  }

  // Show result if we have a saved profile AND the user hasn't asked to redo
  const showResult = !retaking && displayProfile?.risk_score != null

  return (
    <div className="page">
      <AppHeader />

      <div className="page-content" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {!showResult ? (
          <>
            {/* Header — jargon-free copy */}
            <div>
              <p style={{
                fontSize: 12, letterSpacing: '0.12em', textTransform: 'uppercase',
                color: 'var(--firefly)', fontWeight: 700, marginBottom: 8,
              }}>
                {t('profile.step')}
              </p>
              <h2>{t('profile.title')}</h2>
              <p style={{ fontSize: 13, marginTop: 6 }}>
                {t('profile.subtitle')}
              </p>
            </div>
            {/* The form is the default and the conversation is the choice,
                not the other way round. Nine chat calls became zero, and the
                flow that every reported bug lived in — language drift,
                nested-JSON extraction, cold reads, quota burn — no longer
                has a model in it at all. */}
            {chatMode ? (
              <>
                <ChatWindow
                  onProfileComplete={handleProfileComplete}
                  onFirstMessage={() => { quizStartedRef.current = true }}
                />
                <button
                  type="button"
                  className="btn btn-ghost btn-full"
                  onClick={() => setChatMode(false)}
                >
                  {t('quiz.backToQuiz')}
                </button>
              </>
            ) : (
              <StructuredQuiz
                onStart={() => { quizStartedRef.current = true }}
                onComplete={(result) => {
                  // The endpoint already returned the computed profile, so
                  // there is nothing to extract and nothing to re-save.
                  rememberProfile(userId)
                  setRetaking(false)
                  quizStartedRef.current = false
                  setDisplayProfile(result)
                  writeJSON(cacheKey, result)
                  window.dispatchEvent(new Event('lumos:profile-saved'))
                }}
                onPreferChat={() => setChatMode(true)}
              />
            )}
            {retaking && displayProfile?.risk_score != null && (
              <button
                type="button"
                className="btn btn-ghost btn-full"
                onClick={() => setRetaking(false)}
              >
                {t('common.back')}
              </button>
            )}
          </>
        ) : (
          /* Score reveal — full-page result */
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {/* Header */}
            <div style={{ textAlign: 'center', padding: '12px 0' }}>
              <FireflyMark size={44} style={{ display: 'block', margin: '0 auto 10px', filter: 'drop-shadow(0 0 12px rgba(245,165,36,0.4))' }} />
              <h2>{t('profile.readyTitle')}</h2>
              <p style={{ fontSize: 13, marginTop: 6 }}>
                {t('profile.readySubtitle')}
              </p>
            </div>

            <RiskGauge score={displayProfile.risk_score} band={displayProfile.band} label={displayProfile.label} />

            {/* Before the portfolio, not after it: if repayment beats investing,
                the user should read that first, not as a footnote. */}
            <DebtFirstCard check={displayProfile.debt_check} />

            {/* Summary card */}
            <div className="card" style={{
              borderColor: withAlpha(bandColor(displayProfile.band), 27),
              background: 'var(--bg-card)',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
                {/* Band colour as a dot only; the label stays --text (purple fails as text). */}
                <span aria-hidden="true" style={{
                  width: 8, height: 8, borderRadius: '50%', flexShrink: 0,
                  background: bandColor(displayProfile.band),
                }} />
                <span style={{
                  fontSize: 12, fontWeight: 700, letterSpacing: '0.08em',
                  color: 'var(--text)',
                  textTransform: 'uppercase',
                }}>
                  {displayProfile.label}
                </span>
                <span className="badge badge-amber">{displayProfile.risk_score}/10</span>
              </div>
              <p style={{ fontSize: 14, lineHeight: 1.75, color: 'var(--text)' }}>
                {displayProfile.summary}
              </p>
              {displayProfile.answers?.budget && (() => {
                const dropPct = Math.round(10 + displayProfile.risk_score * 3.8)
                const worst = displayProfile.answers.budget * (1 - dropPct / 100)
                return (
                  <div style={{
                    marginTop: 12, padding: '10px 14px',
                    background: 'var(--firefly-dim)', borderRadius: 'var(--radius-xs)',
                    fontSize: 13, lineHeight: 1.6, color: 'var(--text)',
                  }}>
                    <Icon name="bulb" size={14} />{' '}
                    <Trans
                      i18nKey="profile.budgetNote"
                      values={{ budget: money(displayProfile.answers.budget), pct: dropPct, worst: money(worst) }}
                      components={[<strong key="a" />, <strong key="b" />, <strong key="c" />]}
                    />
                  </div>
                )
              })()}
            </div>

            {/* Score breakdown */}
            {displayProfile.factors?.length > 0 && (
              <div className="card">
                <h3 style={{ marginBottom: 4, fontSize: 15 }}>{t('profile.whyTitle')}</h3>
                <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 12 }}>
                  {t('profile.whySubtitle')}
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {displayProfile.factors.map((f, i) => (
                    <div key={i} style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                      <span className="num" style={{
                        minWidth: 52, textAlign: 'center', padding: '3px 6px',
                        borderRadius: 8, fontSize: 12, fontWeight: 700,
                        background: withAlpha(f.contribution >= 0 ? 'var(--green)' : 'var(--red)', 14),
                        color: f.contribution >= 0 ? 'var(--green)' : 'var(--red)',
                      }}>
                        {new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1, signDisplay: 'exceptZero' }).format(f.contribution)}
                      </span>
                      <div style={{ fontSize: 13, lineHeight: 1.5 }}>
                        <strong>{f.factor}:</strong> {f.answer}
                        <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>{f.explanation}</div>
                      </div>
                    </div>
                  ))}
                </div>
                <p style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 12, borderTop: '1px solid var(--border)', paddingTop: 8 }}>
                  <Trans
                    i18nKey="profile.total"
                    values={{ score: displayProfile.risk_score }}
                    components={[<strong key="a" />]}
                  />
                </p>
              </div>
            )}

            <button
              type="button"
              className="btn btn-primary btn-full"
              onClick={() => (
                investmentPath === 'real_estate'
                  ? navigate('/explore')
                  : navigate('/recommend', { state: displayProfile })
              )}
            >
              {t(investmentPath === 'real_estate' ? 'realEstatePath.toExplore' : 'profile.seePortfolio')}
            </button>
            <button
              type="button"
              className="btn btn-ghost btn-full"
              onClick={() => {
                // Drop the saved draft FIRST. The quiz restores itself from
                // `quiz-draft` on mount, so without this "redo" reopened the
                // half-finished conversation from last time: the reader was
                // shown questions they had already answered, below a result
                // that had already been computed from them.
                removeKey(userKey('quiz-draft', userId))
                quizStartedRef.current = false
                setRetaking(true)
              }}
            >
              {t('profile.retake')}
            </button>
          </div>
        )}

        {/* The onboarding card promises "you can change path at any time".
            Until now there was nowhere to do it, and the path decides which
            half of the app you can see at all.

            Hidden while the quiz is open: somebody on question three is
            being onboarded, and a settings control under an unfinished form
            is noise at the exact moment attention matters most. Deletion
            below stays visible regardless — that one is a requirement, not
            a preference. */}
        {showResult && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            <PathSwitcher onChanged={setInvestmentPath} />
            {/* Accessible here too so real-estate-only readers — who don't
                open the stock portfolio page — still have the step-by-step
                guide and glossary within one tap. */}
            <BeginnerGuide />
            <Section
              title={t('glossaryPage.title')}
              subtitle={t('glossaryPage.subtitle')}
              collapsible
              defaultOpen={false}
            >
              <Glossary />
            </Section>
          </div>
        )}

        {/* OUTSIDE the result block on purpose. It was inside, which meant an
            account that signed up but never finished the quiz — or one part
            way through retaking it — had no way to delete itself. Apple
            requires deletion to be reachable for any account that can be
            created, not only for a completed one. */}
        {/* Plans sit with the account, not in the main navigation: they
            change the AI advisor only, never the advice. */}
        <button type="button" className="btn btn-ghost btn-full"
                onClick={() => navigate('/plans')}>
          {t('plans.title')}
        </button>
        <DeleteAccount compact={!showResult} />
      </div>
    </div>
  )
}
