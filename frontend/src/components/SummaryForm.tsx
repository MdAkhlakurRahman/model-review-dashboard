/**
 * SummaryForm.tsx — The input form component
 *
 * INTERVIEW QUESTION: "How does state management work in your React app?"
 * ANSWER: "I use useState for local component state — the form fields, loading state,
 *   and any error messages. When the user submits, I call the onSubmit prop which
 *   is defined in App.tsx. This keeps the form 'dumb' — it just collects data
 *   and calls back. App.tsx owns the API call and the result state."
 *
 * INTERVIEW QUESTION: "What is a controlled component in React?"
 * ANSWER: "A controlled component is an input whose value is controlled by React state,
 *   not the DOM. Every input here has value={formData.field} and onChange that
 *   updates state. So React is always the single source of truth for what's in the form."
 */

import { useState } from 'react'
import type { SummarizeRequest } from '../api'

interface Props {
  onSubmit: (data: SummarizeRequest) => void
  isLoading: boolean
}

const RISK_RATINGS = ['Low', 'Medium', 'High', 'Critical']
const PROVIDERS    = ['openai', 'anthropic'] as const
const MODEL_TYPES  = ['Regression', 'Classification', 'Time Series', 'Neural Network', 'Scorecard']

export default function SummaryForm({ onSubmit, isLoading }: Props) {
  const [formData, setFormData] = useState<SummarizeRequest>({
    model_name:      '',
    model_type:      'Regression',
    review_findings: '',
    risk_rating:     'Medium',
    provider:        'openai',
  })

  // Generic change handler — works for all fields
  // [e.target.name] uses computed property name to update the right field dynamically
  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) {
    setFormData(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()  // Prevents page reload on form submit
    onSubmit(formData)
  }

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <div style={styles.row}>
        <div style={styles.field}>
          <label style={styles.label}>Model name</label>
          <input
            name="model_name"
            value={formData.model_name}
            onChange={handleChange}
            placeholder="e.g. Credit Risk Model v2.1"
            required
            style={styles.input}
          />
        </div>
        <div style={styles.field}>
          <label style={styles.label}>Model type</label>
          <select name="model_type" value={formData.model_type} onChange={handleChange} style={styles.input}>
            {MODEL_TYPES.map(t => <option key={t}>{t}</option>)}
          </select>
        </div>
      </div>

      <div style={styles.row}>
        <div style={styles.field}>
          <label style={styles.label}>Risk rating</label>
          <select name="risk_rating" value={formData.risk_rating} onChange={handleChange} style={styles.input}>
            {RISK_RATINGS.map(r => <option key={r}>{r}</option>)}
          </select>
        </div>
        <div style={styles.field}>
          <label style={styles.label}>LLM provider</label>
          <select name="provider" value={formData.provider} onChange={handleChange} style={styles.input}>
            {PROVIDERS.map(p => <option key={p}>{p}</option>)}
          </select>
        </div>
      </div>

      <div style={styles.field}>
        <label style={styles.label}>Review findings</label>
        <textarea
          name="review_findings"
          value={formData.review_findings}
          onChange={handleChange}
          placeholder="Describe the model review findings, e.g. performance metrics, data drift observations, validation results..."
          required
          rows={5}
          style={{ ...styles.input, resize: 'vertical' }}
        />
      </div>

      <button type="submit" disabled={isLoading} style={styles.button}>
        {isLoading ? 'Generating summary…' : 'Generate governance summary'}
      </button>
    </form>
  )
}

const styles: Record<string, React.CSSProperties> = {
  form:   { display: 'flex', flexDirection: 'column', gap: '16px' },
  row:    { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' },
  field:  { display: 'flex', flexDirection: 'column', gap: '6px' },
  label:  { fontSize: '13px', fontWeight: 500, color: '#374151' },
  input:  {
    padding: '8px 12px', border: '1px solid #D1D5DB', borderRadius: '6px',
    fontSize: '14px', outline: 'none', width: '100%', boxSizing: 'border-box',
  },
  button: {
    padding: '10px 20px', background: '#1D4ED8', color: '#fff',
    border: 'none', borderRadius: '6px', fontSize: '14px', fontWeight: 500,
    cursor: 'pointer', alignSelf: 'flex-start',
  },
}
