"""
services/llm_service.py — Strategy + Factory pattern for LLM providers
========================================================================

DESIGN PATTERNS USED HERE (the most important file to understand for interviews):

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STRATEGY PATTERN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Problem: We might want to use OpenAI today but switch to Anthropic tomorrow.
  Without a pattern, you'd have if/else blocks scattered everywhere.

Solution: Define one interface (BaseLLMService) with a generate_summary() method.
  Each provider (OpenAI, Anthropic) implements that interface differently.
  The rest of the code only talks to the interface — it doesn't care which
  provider is underneath.

  BaseLLMService  ←─── OpenAIService   (uses gpt-4o-mini)
       ↑          ←─── AnthropicService (uses claude-haiku)

INTERVIEW QUESTION: "Why use Strategy here?"
ANSWER: "If JPMorgan decides to switch LLM providers, or add a new one,
  I only add a new class. I never touch the handler, the router, or any
  other existing code. That's the Open/Closed principle — open for extension,
  closed for modification."

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FACTORY PATTERN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Problem: The handler shouldn't need to know how to instantiate each service.
  Object creation logic should be centralised.

Solution: LLMServiceFactory.create("openai") returns an OpenAIService instance.
  The handler just passes a string — factory decides what to build.

INTERVIEW QUESTION: "Why use a Factory here instead of just importing OpenAIService?"
ANSWER: "The factory centralises provider selection. If I add a new provider,
  I update one place — the factory's registry dict. If I hardcoded imports
  in the handler, I'd have to change the handler every time I add a provider."
"""

import os
import abc
import httpx  # async HTTP client — better than requests for async code


# ─────────────────────────────────────────────────────────────────────────────
# BASE INTERFACE (the Strategy interface)
# ─────────────────────────────────────────────────────────────────────────────

class BaseLLMService(abc.ABC):
    """
    Abstract base class — defines the interface every LLM provider must follow.
    Any class that inherits from this MUST implement generate_summary().

    Think of this as a contract: "I don't care which provider you are,
    as long as you can give me a summary when I pass you model review data."
    """

    # The governance prompt template is shared by all providers.
    # Keeping it here (not in each subclass) means one place to update it.
    PROMPT_TEMPLATE = """You are a model risk governance analyst at a financial institution.
Your task is to write a concise, professional governance summary for a model review.

Model Details:
- Model Name: {model_name}
- Model Type: {model_type}
- Risk Rating: {risk_rating}
- Review Findings: {review_findings}

Write a 3-4 sentence governance summary suitable for a model risk committee report.
The summary should: identify the model and its purpose, state the risk rating with brief
justification, highlight the key finding, and recommend next steps.
Be factual, precise, and professional. Do not include headers or bullet points."""

    @abc.abstractmethod
    async def generate_summary(
        self,
        model_name: str,
        model_type: str,
        review_findings: str,
        risk_rating: str,
    ) -> str:
        """All providers must implement this method with the same signature."""
        pass

    def _build_prompt(self, model_name, model_type, review_findings, risk_rating) -> str:
        """Shared prompt builder — subclasses call this, they don't rewrite it."""
        return self.PROMPT_TEMPLATE.format(
            model_name=model_name,
            model_type=model_type,
            review_findings=review_findings,
            risk_rating=risk_rating,
        )


# ─────────────────────────────────────────────────────────────────────────────
# CONCRETE STRATEGY 1: OpenAI
# ─────────────────────────────────────────────────────────────────────────────

class OpenAIService(BaseLLMService):
    """
    Uses OpenAI's gpt-4o-mini model to generate governance summaries.
    gpt-4o-mini is used (not gpt-4) because it's fast and cheap for this task.
    """

    API_URL = "https://api.openai.com/v1/chat/completions"
    MODEL   = "gpt-4o-mini"

    async def generate_summary(self, model_name, model_type, review_findings, risk_rating) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY environment variable not set")

        prompt = self._build_prompt(model_name, model_type, review_findings, risk_rating)

        # httpx.AsyncClient makes async HTTP requests — won't block Tornado's event loop
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.API_URL,
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": self.MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 300,
                    "temperature": 0.3,  # Low temperature = more consistent, less creative
                },
            )
            response.raise_for_status()  # Raises exception if status is 4xx/5xx
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()


# ─────────────────────────────────────────────────────────────────────────────
# CONCRETE STRATEGY 2: Anthropic (Claude)
# ─────────────────────────────────────────────────────────────────────────────

class AnthropicService(BaseLLMService):
    """
    Uses Anthropic's claude-haiku-3 model.
    Same interface as OpenAIService — the handler doesn't know the difference.
    """

    API_URL = "https://api.anthropic.com/v1/messages"
    MODEL   = "claude-haiku-4-5-20251001"

    async def generate_summary(self, model_name, model_type, review_findings, risk_rating) -> str:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY environment variable not set")

        prompt = self._build_prompt(model_name, model_type, review_findings, risk_rating)

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.API_URL,
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": self.MODEL,
                    "max_tokens": 300,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["content"][0]["text"].strip()


# ─────────────────────────────────────────────────────────────────────────────
# FACTORY
# ─────────────────────────────────────────────────────────────────────────────

class LLMServiceFactory:
    """
    Factory that creates the right LLM service given a provider name string.

    INTERVIEW QUESTION: "How would you add a new LLM provider, like Gemini?"
    ANSWER: "I create a new class GeminiService(BaseLLMService) and implement
      generate_summary(). Then I add one line to this registry dict:
      'gemini': GeminiService. That's it — nothing else changes."
    """

    # Registry maps provider name → service class
    # Note: we store the CLASS, not an instance — factory creates instances on demand
    _registry = {
        "openai":    OpenAIService,
        "anthropic": AnthropicService,
    }

    @classmethod
    def create(cls, provider: str) -> BaseLLMService:
        """
        Returns an instance of the appropriate LLM service.
        Raises ValueError if provider is not in the registry.
        """
        provider = provider.lower().strip()
        service_class = cls._registry.get(provider)

        if service_class is None:
            available = list(cls._registry.keys())
            raise ValueError(
                f"Unknown provider '{provider}'. Available providers: {available}"
            )

        return service_class()
