import re
from typing import Dict, List, Optional

import httpx

from app.elastic_client import ElasticClient
from app.scoring import (
    calculate_rent_fairness as score_rent_fairness,
    create_negotiation_script as build_negotiation_script,
    detect_scam_signals as detect_terms,
    fair_rent_range,
    generate_truth_score as score_truth,
)

elastic_client = ElasticClient()


async def search_rentals(area: str, bhk: int):
    return elastic_client.search_rentals(area, bhk)


async def get_area_benchmark(area: str, bhk: int):
    benchmark = elastic_client.get_area_benchmark(area, bhk)
    avg_rent = benchmark.get(f"avg_{bhk}bhk") if benchmark and bhk else None
    return {
        "area": area,
        "bhk": bhk,
        "avg_rent": avg_rent,
        "fair_rent_range": fair_rent_range(avg_rent),
        "benchmark": benchmark,
    }


async def calculate_rent_fairness(rent: int, avg_rent: int):
    return score_rent_fairness(rent, avg_rent)


async def detect_scam_signals(text: str):
    return detect_terms(text)


async def generate_truth_score(data: Dict):
    return score_truth(data)


async def create_negotiation_script(
    area: Optional[str], bhk: Optional[int], rent: Optional[int], fair_range: str
):
    return build_negotiation_script(area, bhk, rent, fair_range)


def _clean_html_to_text(html: str) -> str:
    without_script = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.IGNORECASE)
    without_style = re.sub(r"<style[\s\S]*?</style>", " ", without_script, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", without_style)
    return re.sub(r"\s+", " ", text).strip()


async def fetch_page_content(url: str) -> Dict:
    async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()
        html = response.text
    title_match = re.search(r"<title>(.*?)</title>", html, flags=re.IGNORECASE | re.DOTALL)
    title = title_match.group(1).strip() if title_match else "Source"
    text = _clean_html_to_text(html)
    return {"url": str(response.url), "title": title, "content": text, "snippet": text[:320]}


async def extract_claims(text_or_page: str) -> Dict:
    sentences = re.split(r"(?<=[.!?])\s+", text_or_page)
    claims = [s.strip() for s in sentences if len(s.strip()) > 40][:8]
    return {"claims": claims}


async def verify_claims_against_sources(claims: List[str], sources: List[Dict]) -> Dict:
    findings: List[Dict] = []
    for claim in claims:
        tokens = [t.lower() for t in re.findall(r"[a-zA-Z0-9]+", claim) if len(t) > 4]
        matched_urls = []
        for source in sources:
            haystack = (source.get("snippet", "") + " " + " ".join(source.get("extracted_claims", []))).lower()
            overlap = sum(1 for token in set(tokens) if token in haystack)
            if overlap >= 2:
                matched_urls.append(source.get("url", ""))
        verdict = "supported" if matched_urls else "insufficient_evidence"
        confidence = 0.78 if matched_urls else 0.42
        findings.append(
            {
                "claim": claim,
                "verdict": verdict,
                "confidence": confidence,
                "rationale": "Token overlap with gathered evidence." if matched_urls else "No strong overlap in evidence.",
                "evidence_urls": matched_urls,
            }
        )
    return {"findings": findings}


async def compare_listing_signals(listing_text: str, evidence: List[Dict]) -> Dict:
    flags = []
    lowered = listing_text.lower()
    for keyword in ["token now", "whatsapp only", "urgent payment", "visit not possible"]:
        if keyword in lowered:
            flags.append(f"Potential scam phrase detected: {keyword}")
    contradictory = [e.get("url", "") for e in evidence if "not found" in e.get("snippet", "").lower()]
    return {"risk_flags": flags, "contradiction_sources": contradictory}


async def validate_price_against_comparables(
    area: str, bhk: int, rent: int, evidence: List[Dict]
) -> Dict:
    rents = []
    for source in evidence:
        text = " ".join(source.get("extracted_claims", [])) + " " + source.get("snippet", "")
        for match in re.findall(r"(?:₹|rs\.?|inr)\s*([1-9]\d{3,6})", text, flags=re.IGNORECASE):
            rents.append(int(match))
    avg = round(sum(rents) / len(rents)) if rents else None
    if avg is None:
        return {"verdict": "insufficient_evidence", "confidence": 0.4, "comparable_avg_rent": None}
    if rent <= avg * 0.95:
        verdict = "below_market"
    elif rent >= avg * 1.1:
        verdict = "above_market"
    else:
        verdict = "within_market"
    return {"verdict": verdict, "confidence": 0.76, "comparable_avg_rent": avg, "area": area, "bhk": bhk}
