"""
handlers/summarize.py — Core LLM summarization endpoint
=========================================================
POST /api/summarize
  Request body: {
    "model_name": "Credit Risk Model v2.1",
    "model_type": "Regression",
    "review_findings": "Model shows drift in Q3 data...",
    "risk_rating": "Medium",
    "provider": "openai"   (optional, defaults to "openai")
  }

  Response: {
    "summary": "...(LLM-generated governance summary)...",
    "model_name": "Credit Risk Model v2.1",
    "risk_rating": "Medium",
    "generated_at": "2024-01-15T10:30:00",
    "provider": "openai",
    "audit_id": "a1b2c3d4"
  }

INTERVIEW QUESTION: "Walk me through what happens when this endpoint is called."
ANSWER:
  1. Frontend sends a POST with model review data as JSON
  2. Handler validates the input (checks required fields exist)
  3. Handler calls LLMService.generate_summary() — this uses the Strategy pattern
     to pick the right LLM provider (OpenAI or Anthropic)
  4. AuditLogger observes the call and writes a log entry (Observer pattern)
  5. Handler returns the summary + metadata as JSON

INTERVIEW QUESTION: "What happens if the OpenAI API is down?"
ANSWER: The try/except block catches the exception, returns a 503 with an error
  message. In a production version, you'd add a retry with exponential backoff
  and potentially fall back to the other provider.
"""

import tornado.web
import json
import uuid
from datetime import datetime
from services.llm_service import LLMServiceFactory
from services.audit_logger import AuditLogger


class SummarizeHandler(tornado.web.RequestHandler):
    """Handles POST /api/summarize"""

    def set_default_headers(self):
        """Allow CORS and set content type"""
        self.set_header("Access-Control-Allow-Origin", "*")
        self.set_header("Access-Control-Allow-Headers", "Content-Type")
        self.set_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.set_header("Content-Type", "application/json")

    def options(self):
        """Handle CORS preflight request — browsers send this before the real POST"""
        self.set_status(204)
        self.finish()

    async def post(self):
        """
        Main handler logic. 'async' because we await the LLM API call —
        during that wait, Tornado can serve other requests instead of blocking.
        """
        # ── 1. Parse and validate input ──────────────────────────────────────
        try:
            body = json.loads(self.request.body)
        except json.JSONDecodeError:
            self.set_status(400)
            self.write(json.dumps({"error": "Invalid JSON in request body"}))
            return

        required_fields = ["model_name", "model_type", "review_findings", "risk_rating"]
        missing = [f for f in required_fields if not body.get(f)]
        if missing:
            self.set_status(400)
            self.write(json.dumps({"error": f"Missing required fields: {missing}"}))
            return

        # ── 2. Extract input data ─────────────────────────────────────────────
        model_name      = body["model_name"]
        model_type      = body["model_type"]
        review_findings = body["review_findings"]
        risk_rating     = body["risk_rating"]
        provider        = body.get("provider", "openai")
        audit_id        = str(uuid.uuid4())[:8]

        # ── 3. Call LLM via Factory + Strategy pattern ────────────────────────
        try:
            # Factory creates the right LLM service based on provider string
            llm_service = LLMServiceFactory.create(provider)

            # Strategy: each provider implements the same generate_summary interface
            summary = await llm_service.generate_summary(
                model_name=model_name,
                model_type=model_type,
                review_findings=review_findings,
                risk_rating=risk_rating,
            )
        except ValueError as e:
            # Unknown provider
            self.set_status(400)
            self.write(json.dumps({"error": str(e)}))
            return
        except Exception as e:
            # LLM API failure
            self.set_status(503)
            self.write(json.dumps({"error": f"LLM service unavailable: {str(e)}"}))
            return

        # ── 4. Audit log (Observer pattern) ───────────────────────────────────
        AuditLogger.log(
            audit_id=audit_id,
            provider=provider,
            model_name=model_name,
            risk_rating=risk_rating,
        )

        # ── 5. Return response ────────────────────────────────────────────────
        self.write(json.dumps({
            "summary":      summary,
            "model_name":   model_name,
            "risk_rating":  risk_rating,
            "generated_at": datetime.utcnow().isoformat(),
            "provider":     provider,
            "audit_id":     audit_id,
        }))
