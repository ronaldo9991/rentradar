import re
from typing import Dict, Optional

from app.elastic_client import ElasticClient
from app.response_client import ResponseClient
from app.scoring import fair_rent_range, risk_level
from app.rental_tools import (
    calculate_rent_fairness,
    create_negotiation_script,
    detect_scam_signals,
    generate_truth_score,
    get_area_benchmark,
    search_rentals,
)


AREA_ALIASES = {
    "hsr": "HSR Layout",
    "hsr layout": "HSR Layout",
    "koramangala": "Koramangala",
    "indiranagar": "Indiranagar",
    "whitefield": "Whitefield",
    "ec": "Electronic City",
    "electronic city": "Electronic City",
    "bellandur": "Bellandur",
    "btm": "BTM Layout",
    "btm layout": "BTM Layout",
    "jayanagar": "Jayanagar",
    "sarjapur": "Sarjapur Road",
    "sarjapur road": "Sarjapur Road",
    "marathahalli": "Marathahalli",
    "indra nagar": "Indiranagar",
}


class HermesAgent:
    def __init__(
        self,
        elastic_client: Optional[ElasticClient] = None,
        response_client: Optional[ResponseClient] = None,
    ):
        self.elastic_client = elastic_client or ElasticClient()
        self.response_client = response_client or ResponseClient()

    async def ask(self, text: str, transcript: Optional[str] = None) -> Dict:
        query = text.strip()
        extracted = self.extract_fields(query)
        area = extracted["area"]
        bhk = extracted["bhk"]
        rent = extracted["rent"]
        deposit = extracted["deposit"]

        rentals = await search_rentals(area, bhk) if area and bhk else []
        benchmark_payload = (
            await get_area_benchmark(area, bhk or 2) if area else {"benchmark": {}}
        )
        benchmark = benchmark_payload.get("benchmark") or {}
        avg_rent = benchmark_payload.get("avg_rent")
        if not avg_rent and area and bhk:
            avg_rent = self.elastic_client.average_from_rentals(area, bhk)
        if not avg_rent and benchmark:
            avg_rent = benchmark.get("avg_2bhk")

        fair_range = fair_rent_range(avg_rent)
        fairness = await calculate_rent_fairness(rent, avg_rent) if rent else "Needs rent"
        combined_text = " ".join(
            [query] + [r.get("description", "") for r in rentals[:3]]
        )
        scam_signals = await detect_scam_signals(combined_text)

        reference = rentals[0] if rentals else {}
        score = await generate_truth_score(
            {
                "rent": rent,
                "avg_rent": avg_rent,
                "deposit": deposit or reference.get("deposit"),
                "sqft": extracted["sqft"] or reference.get("sqft"),
                "text": combined_text,
                "source": reference.get("source", "unknown"),
                "furnishing": reference.get("furnishing"),
            }
        )
        risk = risk_level(score)
        negotiation = await create_negotiation_script(area, bhk, rent, fair_range)

        context = {
            "query": query,
            "transcript": transcript,
            "intent": extracted["intent"],
            "area": area,
            "bhk": bhk,
            "rent": rent,
            "deposit": deposit,
            "sqft": extracted["sqft"],
            "rentals": rentals,
            "area_benchmark": benchmark,
            "avg_rent": avg_rent,
            "fair_rent_range": fair_range,
            "rent_fairness": fairness,
            "truth_score": score,
            "risk_level": risk,
            "scam_signals": scam_signals,
            "negotiation_script": negotiation,
        }
        generated = await self.response_client.generate_final_answer(context)

        return {
            "query": query,
            "transcript": transcript,
            "intent": extracted["intent"],
            "area": area,
            "bhk": bhk,
            "rent": rent,
            "truth_score": score,
            "risk_level": risk,
            "fair_rent_range": fair_range,
            "pricing_analysis": generated["pricing_analysis"],
            "area_insights": generated["area_insights"],
            "scam_signals": generated["scam_signals"],
            "questions_to_ask": generated["questions_to_ask"],
            "negotiation_script": generated.get("negotiation_script") or negotiation,
            "text_response": generated["text_response"],
            "sources": generated.get("sources", []),
            "llm_used": generated.get("llm_used", False),
            "response_mode": generated.get("response_mode", "deterministic_fallback"),
            "audio_url": None,
        }

    def extract_fields(self, text: str) -> Dict:
        return {
            "area": self.extract_area(text),
            "bhk": self.extract_bhk(text),
            "rent": self.extract_rent(text),
            "deposit": self.extract_deposit(text),
            "sqft": self.extract_sqft(text),
            "intent": self.detect_intent(text),
        }

    def extract_area(self, text: str) -> Optional[str]:
        clean = text.lower()
        for alias, area in sorted(AREA_ALIASES.items(), key=lambda item: -len(item[0])):
            if re.search(rf"\b{re.escape(alias)}\b", clean):
                return area
        # Handle spacing/punctuation variants, e.g. "indra nagar" / "indira-nagar"
        normalized = re.sub(r"[^a-z0-9]+", "", clean)
        for alias, area in sorted(AREA_ALIASES.items(), key=lambda item: -len(item[0])):
            alias_normalized = re.sub(r"[^a-z0-9]+", "", alias.lower())
            if alias_normalized and alias_normalized in normalized:
                return area
        return None

    def extract_bhk(self, text: str) -> Optional[int]:
        match = re.search(r"\b([1-6])\s*bhk\b", text, re.IGNORECASE)
        return int(match.group(1)) if match else None

    def extract_rent(self, text: str) -> Optional[int]:
        rent = self._parse_money(text)
        return rent

    def extract_deposit(self, text: str) -> Optional[int]:
        match = re.search(
            r"deposit[^0-9₹]*(₹?\s*\d+(?:\.\d+)?\s*(?:k|l|lac|lakh)?|₹?\s*\d[\d,]*)",
            text,
            re.IGNORECASE,
        )
        if not match:
            months = re.search(r"deposit[^0-9]*(\d{1,2})\s*months?", text, re.IGNORECASE)
            return None if not months else None
        return self._parse_money(match.group(1))

    def extract_sqft(self, text: str) -> Optional[int]:
        match = re.search(r"\b(\d{3,4})\s*(?:sqft|sq\.?\s*ft|square feet)\b", text, re.I)
        return int(match.group(1)) if match else None

    def detect_intent(self, text: str) -> str:
        clean = text.lower()
        if any(word in clean for word in ["compare", " vs ", "versus"]):
            return "area_comparison"
        if "deposit" in clean:
            return "deposit_check"
        if any(word in clean for word in ["scam", "fraud", "fake", "token", "whatsapp"]):
            return "scam_risk_check"
        if any(word in clean for word in ["negotiate", "negotiation", "bargain"]):
            return "negotiation_script"
        if any(word in clean for word in ["truth", "legit", "real", "listing"]):
            return "listing_truth_check"
        if any(word in clean for word in ["recommend", "where should", "best area"]):
            return "renter_recommendation"
        if any(word in clean for word in ["fair", "overpriced", "rent", "worth"]):
            return "fair_rent_check"
        return "general_rental_question"

    def _parse_money(self, text: str) -> Optional[int]:
        clean = text.replace(",", "").lower()
        lakh = re.search(r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(?:l|lac|lakh)\b", clean)
        if lakh:
            return int(float(lakh.group(1)) * 100000)

        thousand = re.search(r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*k\b", clean)
        if thousand:
            return int(float(thousand.group(1)) * 1000)

        currency = re.search(r"(?:₹|rs\.?|inr)\s*(\d{4,7})\b", clean)
        if currency:
            return int(currency.group(1))

        plain = re.search(r"\b([1-9]\d{4,6})\b", clean)
        if plain:
            return int(plain.group(1))

        return None
