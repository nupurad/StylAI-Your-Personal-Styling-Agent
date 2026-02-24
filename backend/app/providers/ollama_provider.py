import json
from typing import Any

import httpx

from app.core.config import settings
from app.models.schemas import ChatMessage, IntentPlan


class OllamaProvider:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model_text
        self.enabled = settings.enable_ollama

    async def parse_intent(self, message: str, history: list[ChatMessage]) -> IntentPlan:
        if not self.enabled:
            return self._heuristic_intent(message)

        system = (
            "You are an intent parser for a fashion shopping assistant. "
            "Return JSON only with keys: occasion, style_signals, items, queries. "
            "queries should include one shopping query per item."
        )
        conversation = "\n".join([f"{m.role}: {m.content}" for m in history[-8:]])

        prompt = (
            f"Conversation:\n{conversation}\n\n"
            f"New user message: {message}\n\n"
            "Extract intent and return JSON only."
        )

        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "format": {
                "type": "object",
                "properties": {
                    "occasion": {"type": ["string", "null"]},
                    "style_signals": {"type": "array", "items": {"type": "string"}},
                    "items": {"type": "array", "items": {"type": "string"}},
                    "queries": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["style_signals", "items", "queries"],
            },
        }

        try:
            timeout = httpx.Timeout(8.0, connect=2.0, read=6.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
            raw = response.json().get("message", {}).get("content", "{}")
            parsed = json.loads(raw)
            return IntentPlan(**parsed)
        except Exception:
            return self._heuristic_intent(message)

    async def style_from_products(
        self,
        message: str,
        history: list[ChatMessage],
        products: list[dict[str, Any]],
    ) -> str:
        if not self.enabled:
            return self._fallback_stylist_response(message, products)

        system = (
            "You are StylAI, an expert personal stylist. Choose cohesive outfit options, "
            "explain why they work together, and mention constraints from user intent."
        )
        convo = "\n".join([f"{m.role}: {m.content}" for m in history[-8:]])

        prompt = (
            f"Conversation:\n{convo}\n\n"
            f"Current request: {message}\n\n"
            f"Candidate products JSON:\n{json.dumps(products)[:12000]}\n\n"
            "Write a concise stylist response."
        )

        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }

        try:
            timeout = httpx.Timeout(10.0, connect=2.0, read=8.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
            return response.json().get("message", {}).get("content", "")
        except Exception:
            return self._fallback_stylist_response(message, products)

    def _heuristic_intent(self, message: str) -> IntentPlan:
        lowered = message.lower()
        known_items = ["top", "jeans", "dress", "footwear", "shoes", "jacket", "skirt", "pants"]
        items = [item for item in known_items if item in lowered]
        if not items:
            items = ["top", "bottom"]
        queries = [f"{item} {message}" for item in items]
        return IntentPlan(occasion=None, style_signals=["casual"], items=items, queries=queries)

    def _fallback_stylist_response(self, message: str, products: list[dict[str, Any]]) -> str:
        top_items = ", ".join([item.get("name", "item") for item in products[:3]])
        if not top_items:
            top_items = "a few versatile pieces"
        return (
            f"For \"{message}\", I curated options that coordinate by color balance and silhouette. "
            f"A good place to start is {top_items}. "
            "If you want, tell me what to swap and I will refine just that piece."
        )
