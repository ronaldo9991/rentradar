import json
import logging
import re
from typing import Any, Dict, List, Optional, Set

from openai import AsyncOpenAI

from app.config import get_settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self):
        self.settings = get_settings()
        self.enabled = self.settings.llm_configured
        self.model = self.settings.llm_model
        self.provider = self.settings.llm_provider.lower()
        self.client: Optional[AsyncOpenAI] = None
        if self.enabled and self.provider == "openai":
            self.client = AsyncOpenAI(
                api_key=self.settings.llm_api_key,
                base_url=self.settings.llm_base_url,
            )

    async def generate_structured_answer(self, context: Dict) -> Optional[Dict]:
        if not self.enabled or not self.client:
            return None

    async def generate_verification_summary(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.enabled or not self.client:
            return {
                "summary": "LLM unavailable; returning deterministic verification summary.",
                "validation_passed": False,
                "failure_reason": "llm_unavailable",
            }
        try:
            response = await self.client.responses.create(
                model=self.model,
                temperature=0.1,
                input=[
                    {
                        "role": "system",
                        "content": (
                            "You are a verification reasoner. Use only evidence provided. "
                            "Return strict JSON with keys: summary, validation_passed, failure_reason. "
                            "validation_passed should be true only when claims are cited with evidence URLs."
                        ),
                    },
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=True)},
                ],
            )
            parsed = self._safe_json_loads(response.output_text or "{}")
            if not parsed:
                return {
                    "summary": "Verification completed; unable to parse structured LLM summary.",
                    "validation_passed": False,
                    "failure_reason": "invalid_json_response",
                }
            return {
                "summary": str(parsed.get("summary", "")).strip(),
                "validation_passed": bool(parsed.get("validation_passed", False)),
                "failure_reason": str(parsed.get("failure_reason", "")),
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "summary": "LLM verification summary generation failed.",
                "validation_passed": False,
                "failure_reason": str(exc),
            }

        prompt = self._build_prompt(context)
        try:
            response = await self.client.responses.create(
                model=self.model,
                temperature=0.2,
                input=[
                    {"role": "system", "content": self._system_instruction()},
                    {"role": "user", "content": prompt},
                ],
                tools=[{"type": "web_search_preview"}],
            )
            content = response.output_text or "{}"
            payload = self._safe_json_loads(content)
            normalized = self._normalize(payload)
            normalized = self._fill_missing_from_context(normalized, context, content)
            annotation_sources = self._extract_sources(response)
            if annotation_sources:
                by_url = {s["url"]: s for s in normalized["sources"]}
                for source in annotation_sources:
                    by_url.setdefault(source["url"], source)
                normalized["sources"] = list(by_url.values())
            normalized["_meta"] = {
                "json_parsed": bool(payload),
                "has_sources": bool(normalized.get("sources")),
            }
            return normalized
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM generation failed; falling back to deterministic mode: %s", exc)
            return None

    def _system_instruction(self) -> str:
        return (
            "You are RentRadar AI by Hermes for Bengaluru renters. "
            "Use web search for recency checks and grounding, then merge with provided context. "
            "Only include Bengaluru rental market, neighborhood, property, legal-renting, "
            "or scam-prevention information relevant to the user query. "
            "Do not include unrelated topics like weather, sports, politics, or general news. "
            "Return only valid JSON with keys: pricing_analysis, area_insights, scam_signals, "
            "questions_to_ask, negotiation_script, text_response, sources. "
            "scam_signals and questions_to_ask must be arrays of strings. "
            "sources must be an array of objects with title, url, snippet. "
            "Prefer 2-5 credible sources when available."
        )

    def _build_prompt(self, context: Dict) -> str:
        safe_context = {
            "query": context.get("query"),
            "intent": context.get("intent"),
            "area": context.get("area"),
            "bhk": context.get("bhk"),
            "rent": context.get("rent"),
            "deposit": context.get("deposit"),
            "sqft": context.get("sqft"),
            "avg_rent": context.get("avg_rent"),
            "fair_rent_range": context.get("fair_rent_range"),
            "rent_fairness": context.get("rent_fairness"),
            "truth_score": context.get("truth_score"),
            "risk_level": context.get("risk_level"),
            "area_benchmark": context.get("area_benchmark"),
            "scam_signals": context.get("scam_signals"),
            "negotiation_script": context.get("negotiation_script"),
        }
        return (
            "Build a concise, practical renter answer using this context:\n"
            f"{json.dumps(safe_context, ensure_ascii=True)}\n\n"
            "Rules:\n"
            "1) Stay factual based on provided context only.\n"
            "2) Mention uncertainty if fields are missing.\n"
            "3) Keep text_response under 110 words.\n"
            "4) Keep advice specific to Bengaluru rental workflows.\n"
            "5) Use web search for fresh market context and include sources.\n"
            "6) Exclude unrelated content (e.g., weather) even if returned by search.\n"
        )

    def _normalize(self, payload: Dict) -> Dict:
        return {
            "pricing_analysis": str(payload.get("pricing_analysis", "")),
            "area_insights": str(payload.get("area_insights", "")),
            "scam_signals": [
                str(item) for item in (payload.get("scam_signals") or []) if item is not None
            ],
            "questions_to_ask": [
                str(item) for item in (payload.get("questions_to_ask") or []) if item is not None
            ],
            "negotiation_script": str(payload.get("negotiation_script", "")),
            "text_response": str(payload.get("text_response", "")),
            "sources": self._normalize_sources(payload.get("sources")),
        }

    def _safe_json_loads(self, content: str) -> Dict[str, Any]:
        try:
            parsed = json.loads(content)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", content)
            if not match:
                return {}
            try:
                parsed = json.loads(match.group(0))
                return parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                return {}

    def _fill_missing_from_context(
        self, payload: Dict[str, Any], context: Dict[str, Any], raw_text: str
    ) -> Dict[str, Any]:
        if not payload.get("pricing_analysis"):
            rent_text = f"₹{context.get('rent'):,.0f}" if context.get("rent") else "the quoted rent"
            bhk = context.get("bhk")
            bhk_text = f"{bhk}BHK" if bhk else "this home"
            area = context.get("area") or "the selected area"
            fairness = context.get("rent_fairness") or "Needs more data"
            fair_range = context.get("fair_rent_range") or "Area not specified"
            payload["pricing_analysis"] = (
                f"{rent_text} for {bhk_text} in {area} looks like: {fairness}. "
                f"The current fair band from RentRadar Elastic/sample data is {fair_range}."
            )
        if not payload.get("area_insights"):
            benchmark = context.get("area_benchmark") or {}
            payload["area_insights"] = benchmark.get("notes") or (
                "Area-specific intelligence is limited for this query, so treat the answer as guidance."
            )
        if not isinstance(payload.get("scam_signals"), list) or not payload.get("scam_signals"):
            payload["scam_signals"] = context.get("scam_signals") or []
        if not isinstance(payload.get("questions_to_ask"), list) or not payload.get(
            "questions_to_ask"
        ):
            payload["questions_to_ask"] = [
                "What is the exact building or street location?",
                "Is maintenance included in the quoted rent?",
                "How many months of deposit are required and is it refundable in writing?",
                "Can I visit the flat before paying any token?",
                "Will the rental agreement be registered or clearly documented?",
            ]
        if not payload.get("negotiation_script"):
            payload["negotiation_script"] = context.get("negotiation_script") or ""
        if not payload.get("text_response"):
            payload["text_response"] = (raw_text or "").strip()
        return payload

    def _extract_sources(self, response: Any) -> List[Dict[str, str]]:
        raw = response.model_dump() if hasattr(response, "model_dump") else {}
        output_items = raw.get("output") or []
        seen: Set[str] = set()
        sources: List[Dict[str, str]] = []

        for item in output_items:
            self._collect_annotations(item, sources, seen)
        return sources

    def _normalize_sources(self, raw_sources: Any) -> List[Dict[str, str]]:
        if not isinstance(raw_sources, list):
            return []
        normalized: List[Dict[str, str]] = []
        seen: Set[str] = set()
        for item in raw_sources:
            if not isinstance(item, dict):
                continue
            url = item.get("url")
            if not isinstance(url, str) or not url:
                continue
            if url in seen:
                continue
            seen.add(url)
            normalized.append(
                {
                    "title": str(item.get("title") or "Source"),
                    "url": url,
                    "snippet": str(item.get("snippet") or ""),
                }
            )
        return normalized

    def _collect_annotations(
        self, node: Any, sources: List[Dict[str, str]], seen: Set[str]
    ) -> None:
        if isinstance(node, dict):
            annotations = node.get("annotations") or []
            for ann in annotations:
                self._add_source_from_annotation(ann, sources, seen)
            for value in node.values():
                self._collect_annotations(value, sources, seen)
            return
        if isinstance(node, list):
            for item in node:
                self._collect_annotations(item, sources, seen)

    def _add_source_from_annotation(
        self, annotation: Dict[str, Any], sources: List[Dict[str, str]], seen: Set[str]
    ) -> None:
        url = (
            annotation.get("url")
            or annotation.get("source")
            or annotation.get("source_url")
            or annotation.get("link")
        )
        if not isinstance(url, str) or not url:
            return

        if url in seen:
            return
        seen.add(url)

        title = (
            annotation.get("title")
            or annotation.get("source_title")
            or annotation.get("domain")
            or "Source"
        )
        snippet = (
            annotation.get("text")
            or annotation.get("quote")
            or annotation.get("snippet")
            or ""
        )
        sources.append(
            {
                "title": str(title),
                "url": url,
                "snippet": str(snippet),
            }
        )
