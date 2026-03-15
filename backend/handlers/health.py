"""
handlers/health.py — Health check endpoint
===========================================
GET /api/health → returns {"status": "ok"}

WHY THIS EXISTS:
  Production systems always have a health check. Load balancers, Docker, and
  Kubernetes ping this endpoint to know if the service is alive. Including it
  shows you understand production engineering basics.

INTERVIEW QUESTION: "Why do you have a health endpoint?"
ANSWER: So infrastructure tools (AWS ELB, Kubernetes probes) can check if the
  service is running without calling a real endpoint. If health returns anything
  other than 200, the container gets restarted automatically.
"""

import tornado.web
import json


class HealthHandler(tornado.web.RequestHandler):
    """Handles GET /api/health"""

    def set_default_headers(self):
        """Allow CORS so the React frontend can call this API"""
        self.set_header("Access-Control-Allow-Origin", "*")
        self.set_header("Content-Type", "application/json")

    def get(self):
        self.write(json.dumps({"status": "ok", "service": "model-review-dashboard"}))
