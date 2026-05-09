from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List

from mcp_server.tools import (
    compare_listing_signals,
    extract_claims,
    fetch_page_content,
    validate_price_against_comparables,
    verify_claims_against_sources,
)


class MCPOrchestrator:
    async def collect_url_evidence(self, url: str) -> List[Dict]:
        page = await fetch_page_content(url)
        claims = await extract_claims(page.get("content", ""))
        now = datetime.now(timezone.utc).isoformat()
        return [
            {
                "source_type": "web_page",
                "url": page.get("url", url),
                "title": page.get("title", "Source"),
                "snippet": page.get("snippet", ""),
                "extracted_claims": claims.get("claims", []),
                "timestamp": now,
            }
        ]

    async def verify_claims(self, claims: List[str], evidence: List[Dict]) -> List[Dict]:
        check = await verify_claims_against_sources(claims, evidence)
        return check.get("findings", [])

    async def listing_signals(self, listing_text: str, evidence: List[Dict]) -> Dict:
        return await compare_listing_signals(listing_text, evidence)

    async def price_validation(
        self, area: str, bhk: int, rent: int, evidence: List[Dict]
    ) -> Dict:
        return await validate_price_against_comparables(area, bhk, rent, evidence)
