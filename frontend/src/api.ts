/**
 * api.ts — All HTTP calls to the backend live here
 *
 * WHY A SEPARATE FILE?
 *   Centralising API calls means if the backend URL changes, we update one file.
 *   Components just call these functions — they don't know about fetch() or URLs.
 *
 * INTERVIEW QUESTION: "How does the frontend communicate with the backend?"
 * ANSWER: "The frontend sends a POST to /api/summarize with the form data as JSON.
 *   Vite proxies that to localhost:8000 during development. In production you'd
 *   set VITE_API_URL to the deployed backend URL."
 */

const API_BASE = import.meta.env.VITE_API_URL ?? ''

// TypeScript interface — defines the shape of data we send to the API
export interface SummarizeRequest {
  model_name: string
  model_type: string
  review_findings: string
  risk_rating: string
  provider: 'openai' | 'anthropic'
}

// TypeScript interface — defines the shape of data we get back
export interface SummarizeResponse {
  summary: string
  model_name: string
  risk_rating: string
  generated_at: string
  provider: string
  audit_id: string
}

export async function generateSummary(
  data: SummarizeRequest
): Promise<SummarizeResponse> {
  const response = await fetch(`${API_BASE}/api/summarize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: 'Unknown error' }))
    throw new Error(error.error ?? `HTTP ${response.status}`)
  }

  return response.json()
}
