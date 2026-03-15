# Model Review Dashboard — MRGR Analytics

A full-stack governance tool that uses LLMs to auto-generate model risk committee
summaries from raw review findings. Built with a **Tornado** Python backend and
**React + TypeScript** frontend.

---

## What it does

1. A governance analyst fills in a form: model name, type, risk rating, and review findings
2. The app calls an LLM (OpenAI or Anthropic) with a structured governance prompt
3. The LLM returns a professional 3–4 sentence summary suitable for a model risk committee report
4. Every call is audit-logged with a unique ID for compliance traceability

---

## Architecture

```
frontend/                    backend/
├── src/                     ├── app.py              ← Tornado server + routes
│   ├── App.tsx              ├── handlers/
│   ├── api.ts               │   ├── summarize.py    ← POST /api/summarize
│   └── components/          │   └── health.py       ← GET  /api/health
│       ├── SummaryForm.tsx  └── services/
│       └── SummaryCard.tsx      ├── llm_service.py  ← Strategy + Factory
                                 └── audit_logger.py ← Observer pattern
```

**Request flow:**
```
User fills form
  → React calls POST /api/summarize
    → Tornado handler validates input
      → LLMServiceFactory.create(provider) [Factory Pattern]
        → llm_service.generate_summary()   [Strategy Pattern]
          → OpenAI or Anthropic API
        → AuditLogger.log()                [Observer Pattern]
      → JSON response returned
    → SummaryCard renders the result
```

---

## Design Patterns

### Strategy Pattern (`services/llm_service.py`)
`BaseLLMService` defines one interface: `generate_summary()`.
`OpenAIService` and `AnthropicService` implement it differently.
The handler never knows which provider is underneath — it only talks to the interface.

**Why:** If you switch from OpenAI to a new provider, you add one class. Nothing else changes.

### Factory Pattern (`LLMServiceFactory`)
`LLMServiceFactory.create("openai")` returns the right service instance.
Adding a new provider = one new class + one line in the registry dict.

**Why:** Centralises object creation. The handler passes a string, factory decides what to build.

### Observer Pattern (`services/audit_logger.py`)
After every LLM call, `AuditLogger.log()` writes a structured JSON log entry.
The handler doesn't care what logging does internally — it just fires the event.

**Why:** Every LLM call in a financial governance system must be auditable. Separating
audit logic from business logic keeps the handler clean and the logging independently changeable.

---

## Tech choices

| Choice | Why |
|---|---|
| **Tornado** | Async, non-blocking. While waiting for OpenAI API (~1–2s), Tornado serves other requests. Flask would block. |
| **TypeScript** | Catches type errors at compile time. `SummarizeRequest` and `SummarizeResponse` interfaces make the API contract explicit. |
| **React** | Component-based UI. `App.tsx` owns state; `SummaryForm` and `SummaryCard` are stateless presentational components. |
| **httpx** | Async HTTP client for Python. `requests` is synchronous — using it inside an async Tornado handler would block the event loop. |

---

## Running locally

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # add your API keys
python app.py
# Server running at http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
# App running at http://localhost:5173
```

Open `http://localhost:5173` — Vite proxies `/api/*` to the Tornado backend automatically.

---

## API reference

### `GET /api/health`
```json
{ "status": "ok", "service": "model-review-dashboard" }
```

### `POST /api/summarize`
**Request:**
```json
{
  "model_name":      "Credit Risk Model v2.1",
  "model_type":      "Regression",
  "review_findings": "Model shows performance drift in Q3 data. Gini coefficient dropped from 0.72 to 0.61.",
  "risk_rating":     "Medium",
  "provider":        "openai"
}
```
**Response:**
```json
{
  "summary":      "The Credit Risk Model v2.1, a regression model...",
  "model_name":   "Credit Risk Model v2.1",
  "risk_rating":  "Medium",
  "generated_at": "2024-01-15T10:30:00",
  "provider":     "openai",
  "audit_id":     "a1b2c3d4"
}
```

**Error responses:**
- `400` — missing required fields or unknown provider
- `503` — LLM API unavailable

---

## Audit logging

Every LLM call writes a structured JSON log line to stdout:
```json
{
  "audit_id": "a1b2c3d4",
  "event": "llm_summary_generated",
  "timestamp": "2024-01-15T10:30:00Z",
  "provider": "openai",
  "model_name": "Credit Risk Model v2.1",
  "risk_rating": "Medium"
}
```
The `audit_id` is returned in the API response and displayed in the UI,
so any generated summary can be traced back to its server log entry.

---

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | If using OpenAI | Your OpenAI API key |
| `ANTHROPIC_API_KEY` | If using Anthropic | Your Anthropic API key |
| `PORT` | No (default: 8000) | Backend server port |
| `DEBUG` | No (default: false) | Tornado debug/auto-reload mode |
