/**
 * App.tsx — Root component, owns all state
 *
 * INTERVIEW QUESTION: "How is your React app structured?"
 * ANSWER: "I follow the 'lifting state up' pattern. App.tsx owns the
 *   important state: the API result, loading state, and error state.
 *   Child components (SummaryForm, SummaryCard) are passed data as props
 *   and callbacks to trigger actions. This makes components reusable and
 *   easy to test in isolation."
 *
 * STATE:
 *   result    — the API response (null until a summary is generated)
 *   isLoading — true while waiting for the API
 *   error     — error message string (null if no error)
 *   history   — list of past summaries this session
 */

import { useState } from 'react'
import SummaryForm from './components/SummaryForm'
import SummaryCard from './components/SummaryCard'
import { generateSummary } from './api'
import type { SummarizeRequest, SummarizeResponse } from './api'

export default function App() {
  const [result,    setResult]    = useState<SummarizeResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error,     setError]     = useState<string | null>(null)
  const [history,   setHistory]   = useState<SummarizeResponse[]>([])

  async function handleSubmit(data: SummarizeRequest) {
    setIsLoading(true)
    setError(null)

    try {
      const response = await generateSummary(data)
      setResult(response)
      // Prepend new result to history so newest appears first
      setHistory(prev => [response, ...prev])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setIsLoading(false)  // Always runs — clears loading state even on error
    }
  }

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <div>
          <h1 style={styles.title}>Model Review Dashboard</h1>
          <p style={styles.subtitle}>MRGR Analytics — Governance Summary Generator</p>
        </div>
        <div style={styles.badge}>MRGR COO</div>
      </header>

      <main style={styles.main}>
        <div style={styles.left}>
          <section style={styles.card}>
            <h2 style={styles.sectionTitle}>New Review Summary</h2>
            <SummaryForm onSubmit={handleSubmit} isLoading={isLoading} />
          </section>

          {error && (
            <div style={styles.error}>
              <strong>Error:</strong> {error}
            </div>
          )}

          {result && (
            <section style={styles.card}>
              <h2 style={styles.sectionTitle}>Generated Summary</h2>
              <SummaryCard result={result} />
            </section>
          )}
        </div>

        {history.length > 0 && (
          <aside style={styles.right}>
            <h2 style={styles.sectionTitle}>Session history ({history.length})</h2>
            <div style={styles.historyList}>
              {history.map(item => (
                <div
                  key={item.audit_id}
                  style={styles.historyItem}
                  onClick={() => setResult(item)}
                >
                  <div style={styles.historyName}>{item.model_name}</div>
                  <div style={styles.historyMeta}>
                    {item.risk_rating} · {item.audit_id}
                  </div>
                </div>
              ))}
            </div>
          </aside>
        )}
      </main>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  page:        { minHeight: '100vh', background: '#F9FAFB', fontFamily: 'system-ui, sans-serif' },
  header:      { background: '#1E3A5F', color: '#fff', padding: '20px 32px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' },
  title:       { margin: 0, fontSize: '22px', fontWeight: 600 },
  subtitle:    { margin: '4px 0 0', fontSize: '13px', opacity: 0.75 },
  badge:       { background: 'rgba(255,255,255,0.15)', padding: '6px 14px', borderRadius: '20px', fontSize: '12px', fontWeight: 500 },
  main:        { display: 'flex', gap: '24px', padding: '28px 32px', alignItems: 'flex-start' },
  left:        { flex: 1, display: 'flex', flexDirection: 'column', gap: '20px', minWidth: 0 },
  right:       { width: '260px', flexShrink: 0 },
  card:        { background: '#fff', border: '1px solid #E5E7EB', borderRadius: '8px', padding: '20px' },
  sectionTitle:{ margin: '0 0 16px', fontSize: '15px', fontWeight: 600, color: '#111827' },
  error:       { background: '#FEF2F2', border: '1px solid #FECACA', color: '#991B1B', padding: '12px 16px', borderRadius: '8px', fontSize: '14px' },
  historyList: { display: 'flex', flexDirection: 'column', gap: '8px' },
  historyItem: { background: '#fff', border: '1px solid #E5E7EB', borderRadius: '6px', padding: '10px 14px', cursor: 'pointer' },
  historyName: { fontSize: '13px', fontWeight: 500, color: '#111827' },
  historyMeta: { fontSize: '11px', color: '#9CA3AF', marginTop: '2px' },
}
