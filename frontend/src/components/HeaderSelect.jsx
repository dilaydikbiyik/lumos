/**
 * The styled `<select>` used by the header pickers.
 *
 * Extracted because the market and language switchers had carried the same
 * label-and-select shell as two copies — including, verbatim, the comment
 * explaining a padding fix. A fix applied twice by copy is a fix that will be
 * applied once next time, and the second copy silently keeps the bug.
 *
 * It owns PRESENTATION only. What the options are, what they say and what
 * choosing one does stay with each picker, because the market and the
 * language are independent choices and sharing a widget must not become
 * sharing a decision — `independence.test.js` exists to keep that true.
 */
export default function HeaderSelect({
  label, value, onChange, ariaLabel, compact = false, disabled = false, children,
}) {
  return (
    <label style={{
      display: 'flex',
      flexDirection: compact ? 'row' : 'column',
      alignItems: compact ? 'center' : 'stretch',
      gap: compact ? 8 : 4,
      fontSize: compact ? 12 : 12.5,
      color: 'var(--text-dim)',
      width: compact ? 'auto' : '100%',
    }}>
      {!compact && label && <span style={{ fontWeight: 600 }}>{label}</span>}
      <select
        value={value}
        onChange={e => onChange(e.target.value)}
        aria-label={ariaLabel}
        disabled={disabled}
        style={{
          background: 'var(--bg-input, rgba(255,255,255,0.05))',
          color: 'var(--text)', border: '1px solid var(--border)',
          borderRadius: 'var(--radius-xs, 8px)',
          // `compact` keeps the select narrow while preserving the minimum
          // touch target height so header pickers are easy to tap on mobile.
          padding: compact ? '0 8px' : '0 10px',
          minHeight: 'var(--touch-target)',
          fontFamily: 'var(--font)', fontSize: compact ? 12 : 13,
          cursor: disabled ? 'wait' : 'pointer',
          opacity: disabled ? 0.65 : 1,
          width: compact ? 'auto' : '100%',
          minWidth: 0,
        }}
      >
        {children}
      </select>
    </label>
  )
}
