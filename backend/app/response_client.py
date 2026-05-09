from typing import Dict

from app.llm_client import LLMClient


class ResponseClient:
    """RentRadar response generator with LLM + deterministic fallback."""

    def __init__(self):
        self.llm_client = LLMClient()

    async def generate_final_answer(self, context: Dict) -> Dict:
        llm_response = await self.llm_client.generate_structured_answer(context)
        if llm_response and self._is_complete(llm_response) and self._is_real_llm_result(llm_response):
            llm_response["llm_used"] = True
            llm_response["response_mode"] = "llm_web_search"
            return llm_response
        deterministic = self._deterministic_answer(context)
        deterministic["llm_used"] = False
        deterministic["response_mode"] = "deterministic_fallback"
        return deterministic

    def _deterministic_answer(self, context: Dict) -> Dict:
        area = context.get("area") or "the selected area"
        bhk = context.get("bhk")
        rent = context.get("rent")
        fair_range = context.get("fair_rent_range", "Area not specified")
        fairness = context.get("rent_fairness", "Needs more data")
        score = context.get("truth_score", 70)
        risk = context.get("risk_level", "Medium")
        benchmark = context.get("area_benchmark") or {}
        scam_signals = context.get("scam_signals") or []

        bhk_text = f"{bhk}BHK" if bhk else "this home"
        rent_text = f"₹{rent:,.0f}" if rent else "the quoted rent"
        pricing = (
            f"{rent_text} for {bhk_text} in {area} looks like: {fairness}. "
            f"The current fair band from RentRadar Elastic/sample data is {fair_range}."
        )
        if not context.get("area"):
            pricing += " Share the exact Bengaluru area for a sharper fair-rent check."

        area_notes = benchmark.get("notes") or (
            "Area-specific intelligence is limited for this query, so treat the answer as general guidance."
        )
        questions = [
            "What is the exact building or street location?",
            "Is maintenance included in the quoted rent?",
            "How many months of deposit are required and is it refundable in writing?",
            "Can I visit the flat before paying any token?",
            "Will the rental agreement be registered or clearly documented?",
        ]
        if not scam_signals:
            scam_signals = ["No obvious scam phrases detected in the provided text."]

        response = (
            f"Truth Score: {score}/100 ({risk} risk). {pricing} "
            f"{area_notes} Before paying, verify ownership, visit the flat, confirm maintenance, "
            "and negotiate using nearby rent evidence."
        )
        return {
            "pricing_analysis": pricing,
            "area_insights": area_notes,
            "scam_signals": scam_signals,
            "questions_to_ask": questions,
            "negotiation_script": context.get("negotiation_script", ""),
            "text_response": response,
            "sources": [],
        }

    def _is_complete(self, payload: Dict) -> bool:
        return all(
            [
                bool(payload.get("pricing_analysis")),
                bool(payload.get("area_insights")),
                isinstance(payload.get("scam_signals"), list),
                isinstance(payload.get("questions_to_ask"), list),
                isinstance(payload.get("sources"), list),
                bool(payload.get("text_response")),
            ]
        )

    def _is_real_llm_result(self, payload: Dict) -> bool:
        meta = payload.get("_meta") or {}
        if meta.get("json_parsed"):
            return True
        if payload.get("sources"):
            return True
        return False
