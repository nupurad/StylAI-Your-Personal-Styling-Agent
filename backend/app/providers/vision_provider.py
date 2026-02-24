import json
from typing import Any

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from app.core.config import settings


class VisionProvider:
    async def analyze_image_and_build_queries(self, user_message: str, image_url: str) -> dict[str, Any]:
        if settings.vision_provider == "claude" and settings.anthropic_api_key:
            return await self._claude_analyze(user_message, image_url)
        if settings.openai_api_key:
            return await self._openai_analyze(user_message, image_url)
        return {
            "attributes": {
                "color": "neutral",
                "style": "casual",
                "formality": "smart casual",
                "silhouette": "unknown",
                "occasion": "versatile",
            },
            "queries": [f"footwear that complements {user_message}"]
        }

    async def style_with_image_context(
        self,
        user_message: str,
        image_url: str,
        candidate_products: list[dict[str, Any]],
    ) -> str:
        if settings.vision_provider == "claude" and settings.anthropic_api_key:
            return await self._claude_style(user_message, image_url, candidate_products)
        if settings.openai_api_key:
            return await self._openai_style(user_message, image_url, candidate_products)
        return "These picks complement the uploaded item through color harmony and balanced silhouette."

    async def _openai_analyze(self, user_message: str, image_url: str) -> dict[str, Any]:
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        prompt = (
            "Analyze the uploaded fashion item image and return JSON with keys: "
            "attributes (color, style, formality, silhouette, occasion) and queries (array of shopping queries). "
            f"User request: {user_message}"
        )
        response = await client.chat.completions.create(
            model=settings.openai_vision_model,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
        )
        raw = response.choices[0].message.content or "{}"
        return json.loads(raw)

    async def _openai_style(
        self,
        user_message: str,
        image_url: str,
        candidate_products: list[dict[str, Any]],
    ) -> str:
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        prompt = (
            "You are a stylist. Given the uploaded item and candidate product list, "
            "write concise recommendations and why each works with the uploaded item.\n"
            f"User request: {user_message}\n"
            f"Candidates: {json.dumps(candidate_products)[:12000]}"
        )
        response = await client.chat.completions.create(
            model=settings.openai_vision_model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
        )
        return response.choices[0].message.content or ""

    async def _claude_analyze(self, user_message: str, image_url: str) -> dict[str, Any]:
        client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        prompt = (
            "Return JSON only with keys attributes and queries for shopping complements. "
            f"User request: {user_message}. Image URL: {image_url}"
        )
        response = await client.messages.create(
            model=settings.anthropic_vision_model,
            max_tokens=700,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )
        try:
            return json.loads(text)
        except Exception:
            return {"attributes": {}, "queries": [f"complementary items for {user_message}"]}

    async def _claude_style(
        self,
        user_message: str,
        image_url: str,
        candidate_products: list[dict[str, Any]],
    ) -> str:
        client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        prompt = (
            "You are a stylist. Explain what complements the uploaded item and why. "
            f"User request: {user_message}. Image URL: {image_url}. "
            f"Candidates: {json.dumps(candidate_products)[:12000]}"
        )
        response = await client.messages.create(
            model=settings.anthropic_vision_model,
            max_tokens=900,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )
