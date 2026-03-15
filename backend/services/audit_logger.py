"""
services/audit_logger.py — Observer pattern for audit logging
==============================================================

DESIGN PATTERN: Observer
━━━━━━━━━━━━━━━━━━━━━━━━
Problem: Every LLM call in a financial governance tool must be logged for
  auditability and compliance. But we don't want the handler cluttered
  with logging code — and we definitely don't want logging failure to
  break the main summarization flow.

Solution: AuditLogger is an observer. The handler just calls AuditLogger.log()
  after a successful LLM call. The logger handles its own concerns separately.
  In a full implementation, you could have multiple observers (console logger,
  database logger, alerting system) all triggered by one event.

INTERVIEW QUESTION: "How do you ensure every LLM call is auditable?"
ANSWER: "Every call to the summarize endpoint generates a unique audit_id (UUID).
  The AuditLogger writes a structured log entry with the timestamp, provider,
  model name, and risk rating. That audit_id is also returned to the frontend
  so users can trace a specific summary back to the server log."

INTERVIEW QUESTION: "What's the Observer pattern?"
ANSWER: "One object (the subject) fires an event, and one or more observer objects
  react to it. Here, the handler is the subject — it fires 'LLM call completed'.
  AuditLogger is the observer — it reacts by writing a log entry. They're
  decoupled: the handler doesn't know or care what AuditLogger does internally."
"""

import logging
import json
from datetime import datetime

# Configure structured logging — writes JSON lines so logs are machine-parseable
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",  # We'll format the JSON ourselves
)
logger = logging.getLogger("audit")


class AuditLogger:
    """
    Centralized audit logger for all LLM operations.
    In a production system this would write to a database or a log aggregator
    like Splunk, Datadog, or AWS CloudWatch.
    """

    @staticmethod
    def log(audit_id: str, provider: str, model_name: str, risk_rating: str) -> None:
        """
        Writes a structured audit log entry.
        Static method because we don't need instance state — just fire and log.
        """
        entry = {
            "audit_id":   audit_id,
            "event":      "llm_summary_generated",
            "timestamp":  datetime.utcnow().isoformat() + "Z",
            "provider":   provider,
            "model_name": model_name,
            "risk_rating": risk_rating,
        }
        # json.dumps gives us a structured log line like:
        # {"audit_id": "a1b2c3d4", "event": "llm_summary_generated", ...}
        logger.info(json.dumps(entry))

    @staticmethod
    def log_error(audit_id: str, error: str) -> None:
        """Logs a failed LLM call for investigation."""
        entry = {
            "audit_id":  audit_id,
            "event":     "llm_summary_error",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "error":     error,
        }
        logger.error(json.dumps(entry))
