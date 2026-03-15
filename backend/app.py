"""
app.py — Tornado server entry point
====================================
This file does three things:
  1. Defines all URL routes (what URL maps to which handler)
  2. Creates the Tornado Application object
  3. Starts the HTTP server on a port

WHY TORNADO?
  Tornado is an async Python web framework. JPMorgan's MRGR team uses
  an in-house Python framework (Athena) that is also async and tornado-inspired.
  Using Tornado here signals familiarity with that style of backend development.

INTERVIEW QUESTION: "Why Tornado over Flask or FastAPI?"
ANSWER: Tornado is non-blocking and handles thousands of concurrent connections
  without threads. For a governance dashboard that might call an external LLM API
  (slow, I/O-bound), async handling prevents the server from freezing while waiting
  for OpenAI to respond. Flask is synchronous — one slow request blocks everything.
"""

import tornado.ioloop
import tornado.web
from handlers.summarize import SummarizeHandler
from handlers.health import HealthHandler
import os


def make_app():
    """
    Creates and returns the Tornado Application.
    The URL patterns here map incoming requests to the correct handler class.
    """
    return tornado.web.Application(
        [
            (r"/api/health", HealthHandler),       # GET  /api/health
            (r"/api/summarize", SummarizeHandler),  # POST /api/summarize
        ],
        # Allow cross-origin requests from the React frontend (runs on port 5173)
        # In production, you'd restrict this to your actual domain
        debug=os.getenv("DEBUG", "false").lower() == "true",
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    app = make_app()
    app.listen(port)
    print(f"Server running on http://localhost:{port}")
    print("Endpoints:")
    print(f"  GET  http://localhost:{port}/api/health")
    print(f"  POST http://localhost:{port}/api/summarize")
    tornado.ioloop.IOLoop.current().start()
