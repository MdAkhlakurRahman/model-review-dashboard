/**
 * SummaryCard.tsx — Displays the LLM-generated summary + audit metadata
 *
 * INTERVIEW QUESTION: "How do you display the API response in the UI?"
 * ANSWER: "SummaryCard receives the response as a prop from App.tsx.
 *   It displays the summary text, and below it shows the audit metadata —
 *   audit ID, provider used, timestamp — so users can trace the generation.
 *   In a production system, that audit ID links to a detailed log entry."
 */

import type { SummarizeResponse } from '../api'

const RISK_COLORS: Record<string, string> = {
  Low:      '#D1FAE5',  // green
  Medium:   '#FEF3C7',  // amber
  High:     '#FEE2E2',  // red-light
  Critical: '#F3E8FF',  // purple
}

const RISK_TEXT: Record<string, string> = {
  Low:      '#065F46',
  Medium:   '#92400E',
  High:     '#991B1B',
  Critical: '#6B21A8',
}

interface Props {
  result: SummarizeResponse
}

export default function SummaryCard({ result }: Props) {
  const badgeBg   = RISK_COLORS[result.risk_rating] ?? '#F3F4F6'
  const badgeText = RISK_TEXT[result.risk_rating]   ?? '#374151'

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <div>
          <div style={styles.modelName}>{result.model_name}</div>
          <div style={styles.timestamp}>
            Generated {new Date(result.generated_at).toLocaleString()} via {result.provider}
          </div>
        </div>
        <span style={{ ...styles.badge, background: badgeBg, color: badgeText }}>
          {result.risk_rating} risk
        </span>
      </div>

      <p style={styles.summary}>{result.summary}</p>

      <div style={styles.meta}>
        <span style={styles.metaItem}>Audit ID: <code style={styles.code}>{result.audit_id}</code></span>
      </div>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  card:      {
    border: '1px solid #E5E7EB', borderRadius: '8px',
    padding: '20px', background: '#fff',
  },
  header:    { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' },
  modelName: { fontSize: '16px', fontWeight: 600, color: '#111827' },
  timestamp: { fontSize: '12px', color: '#6B7280', marginTop: '2px' },
  badge:     { padding: '4px 10px', borderRadius: '12px', fontSize: '12px', fontWeight: 500, whiteSpace: 'nowrap' },
  summary:   { fontSize: '14px', lineHeight: 1.7, color: '#374151', margin: '0 0 16px' },
  meta:      { borderTop: '1px solid #F3F4F6', paddingTop: '12px' },
  metaItem:  { fontSize: '12px', color: '#9CA3AF' },
  code:      { fontFamily: 'monospace', background: '#F3F4F6', padding: '2px 6px', borderRadius: '4px' },
}
