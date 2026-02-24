import asyncio
from collections import defaultdict
import logging
from typing import AsyncGenerator

from app.models.schemas import ChatRequest, Product
from app.providers.ollama_provider import OllamaProvider
from app.providers.vision_provider import VisionProvider
from app.services.channel3_client import Channel3Client
from app.utils.sse import sse_event

logger = logging.getLogger(__name__)


class StylistOrchestrator:
    def __init__(self) -> None:
        self.ollama = OllamaProvider()
        self.vision = VisionProvider()
        self.channel3 = Channel3Client()

    async def stream_chat(self, payload: ChatRequest) -> AsyncGenerator[str, None]:
        try:
            logger.info("Stream start image_mode=%s message='%s'", bool(payload.image_url), payload.message)
            yield sse_event("token", {"token": "Styling your request... "})
            await asyncio.sleep(0)
            if payload.image_url:
                yield sse_event("token", {"token": "Analyzing your uploaded item... "})
                analysis = await self.vision.analyze_image_and_build_queries(
                    user_message=payload.message,
                    image_url=payload.image_url,
                )
                queries = analysis.get("queries", [])
                if not queries:
                    queries = [payload.message]
            else:
                yield sse_event("token", {"token": "Understanding your request... "})
                intent = await self.ollama.parse_intent(payload.message, payload.history)
                queries = intent.queries or [payload.message]

            logger.info("Resolved queries count=%s", len(queries))
            yield sse_event("token", {"token": "Searching products... "})
            search_tasks = [self.channel3.search(query=q, limit=8) for q in queries]
            query_results = await asyncio.gather(*search_tasks)

            merged = []
            for result in query_results:
                merged.extend(result)

            dedup = self._dedupe_products(merged)
            shortlist = dedup[:12]
            logger.info("Product shortlist size=%s", len(shortlist))

            curated = self._attach_stylist_notes(shortlist)
            yield sse_event("products", {"products": [p.model_dump() for p in curated]})
            await asyncio.sleep(0)

            yield sse_event("token", {"token": "Curating the best combinations... "})
            if payload.image_url:
                assistant_text = await asyncio.wait_for(
                    self.vision.style_with_image_context(
                        user_message=payload.message,
                        image_url=payload.image_url,
                        candidate_products=shortlist,
                    ),
                    timeout=20.0,
                )
            else:
                assistant_text = await asyncio.wait_for(
                    self.ollama.style_from_products(
                        message=payload.message,
                        history=payload.history,
                        products=shortlist,
                    ),
                    timeout=20.0,
                )
            logger.info("Styling text generated length=%s", len(assistant_text))

            for token in self._chunk_tokens(assistant_text):
                yield sse_event("token", {"token": token})
                await asyncio.sleep(0.01)

            logger.info("Stream done emitted")
            yield sse_event("done", {"ok": True})
        except Exception as exc:
            logger.exception("Stream failed: %s", str(exc))
            yield sse_event("error", {"message": str(exc)})

    def _chunk_tokens(self, text: str, size: int = 12) -> list[str]:
        if not text:
            return ["I found options that should work well together."]
        return [text[idx : idx + size] for idx in range(0, len(text), size)]

    def _dedupe_products(self, products: list[dict]) -> list[dict]:
        grouped = defaultdict(dict)
        for product in products:
            grouped[product.get("id") or product.get("name") or "unknown"] = product
        return list(grouped.values())

    def _attach_stylist_notes(self, products: list[dict]) -> list[Product]:
        notes = [
            "Works with the palette and keeps the look cohesive.",
            "Adds balance in texture and silhouette.",
            "Fits the occasion while staying versatile.",
            "Complements the outfit without overpowering it.",
        ]
        styled: list[Product] = []
        for idx, product in enumerate(products):
            styled.append(
                Product(
                    id=str(product["id"]),
                    name=product["name"],
                    price=product["price"],
                    image_url=product["image_url"],
                    merchant_url=product["merchant_url"],
                    merchant_name=product.get("merchant_name"),
                    stylist_note=notes[idx % len(notes)],
                )
            )
        return styled
