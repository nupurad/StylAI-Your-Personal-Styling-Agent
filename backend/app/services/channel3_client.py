import uuid
import logging
from typing import Any
from urllib.parse import urlparse

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class Channel3Client:
    async def search(self, query: str, limit: int = 8) -> list[dict[str, Any]]:
        if not settings.channel3_api_key:
            logger.warning(
                "Channel3 key missing; using mock products for query='%s' limit=%s",
                query,
                limit,
            )
            return self._mock_products(query, limit)

        headers = {
            "x-api-key": settings.channel3_api_key,
            "Authorization": f"Bearer {settings.channel3_api_key}",
            "Content-Type": "application/json",
        }
        payload = {"query": query, "limit": limit}
        candidate_urls = self._candidate_urls()
        logger.info(
            "Channel3 request start urls=%s query='%s' limit=%s",
            candidate_urls,
            query,
            limit,
        )

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                response: httpx.Response | None = None
                current: httpx.Response | None = None
                last_status = None
                for url in candidate_urls:
                    current = await client.post(url, headers=headers, json=payload)
                    if current.status_code < 400:
                        response = current
                        break
                    last_status = current.status_code
                    logger.warning(
                        "Channel3 request non-success status=%s url='%s' query='%s'",
                        current.status_code,
                        url,
                        query,
                    )

                if response is None:
                    if current is None:
                        raise RuntimeError("No Channel3 candidate URLs were generated")
                    raise httpx.HTTPStatusError(
                        f"Channel3 request failed across all candidate URLs (last_status={last_status})",
                        request=current.request,
                        response=current,
                    )
                response.raise_for_status()
            logger.info("Channel3 request success status=%s query='%s'", response.status_code, query)
            data = response.json()
            items = self._extract_items(data)
            return [
                {
                    "id": str(item.get("id", uuid.uuid4())),
                    "name": item.get("name") or item.get("title") or "Unknown product",
                    "price": self._normalize_price(item),
                    "image_url": self._extract_image_url(item),
                    "merchant_url": item.get("merchant_url")
                    or item.get("url")
                    or item.get("link")
                    or "#",
                    "merchant_name": item.get("merchant_name")
                    or item.get("merchant")
                    or item.get("store")
                    or "Merchant",
                }
                for item in items
            ]
        except Exception as exc:
            logger.exception("Channel3 request failed query='%s': %s", query, str(exc))
            return self._mock_products(query, limit)

    def _candidate_urls(self) -> list[str]:
        base_url = settings.channel3_base_url.rstrip("/")
        parsed = urlparse(base_url)
        search_path = settings.channel3_search_path
        if not search_path.startswith("/"):
            search_path = f"/{search_path}"

        candidates: list[str] = []

        def add(url: str) -> None:
            if url not in candidates:
                candidates.append(url)

        add(f"{base_url}{search_path}")
        add(f"{base_url}/v0/search")
        add(f"{base_url}/search")

        # Common setup issue: marketing domain configured instead of API host.
        if parsed.netloc == "trychannel3.com":
            api_base = f"{parsed.scheme}://api.trychannel3.com"
            add(f"{api_base}{search_path}")
            add(f"{api_base}/v0/search")
            add(f"{api_base}/search")

        return candidates

    def _extract_items(self, data: Any) -> list[dict[str, Any]]:
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if not isinstance(data, dict):
            return []
        if isinstance(data.get("products"), list):
            return data["products"]
        if isinstance(data.get("results"), list):
            return data["results"]
        if isinstance(data.get("items"), list):
            return data["items"]
        return []

    def _extract_image_url(self, item: dict[str, Any]) -> str:
        image = item.get("image_url") or item.get("image")
        if isinstance(image, str) and image:
            return image
        if isinstance(image, dict):
            for key in ("url", "src", "link"):
                if isinstance(image.get(key), str) and image.get(key):
                    return image[key]
        if isinstance(item.get("images"), list) and item["images"]:
            first = item["images"][0]
            if isinstance(first, str):
                return first
            if isinstance(first, dict):
                for key in ("url", "src", "link"):
                    if isinstance(first.get(key), str) and first.get(key):
                        return first[key]
        return "https://placehold.co/600x750?text=StylAI"

    def _normalize_price(self, item: dict[str, Any]) -> str:
        raw = item.get("price")
        if isinstance(raw, dict):
            amount = raw.get("amount") or raw.get("value")
            currency = raw.get("currency", "$")
            if amount is not None:
                return f"{currency}{amount}"
            return "N/A"
        if raw is None:
            return "N/A"
        return str(raw)

    def _mock_products(self, query: str, limit: int) -> list[dict[str, Any]]:
        return [
            {
                "id": f"mock-{idx}-{uuid.uuid4().hex[:6]}",
                "name": f"{query.title()} Option {idx + 1}",
                "price": f"${39 + idx * 12}",
                "image_url": f"https://placehold.co/600x750?text={query.replace(' ', '+')}",
                "merchant_url": "https://example.com/product",
                "merchant_name": "Demo Store",
            }
            for idx in range(limit)
        ]
