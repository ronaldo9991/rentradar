from __future__ import annotations

import logging
from typing import List

from app.llm_client import LLMClient
from app.schemas import VerificationRequest, VerificationResult
from app.verification_router import VerificationRouter

logger = logging.getLogger(__name__)


class VerificationService:
    def __init__(self):
        self.router = VerificationRouter()
        self.llm = LLMClient()

    def _validate_result(self, result: VerificationResult) -> List[str]:
        failures: List[str] = []
        source_urls = {src.url for src in result.sources}
        for finding in result.findings:
            if finding.verdict in {"supported", "contradicted"} and not finding.evidence_urls:
                failures.append(f"Uncited claim: {finding.claim}")
            for url in finding.evidence_urls:
                if url and url not in source_urls:
                    failures.append(f"Evidence URL not present in sources: {url}")
            if not finding.rationale:
                failures.append(f"Missing rationale for claim: {finding.claim}")
        return failures

    async def run_sync(self, request: VerificationRequest) -> VerificationResult:
        result = await self.router.execute(request)
        violations = self._validate_result(result)
        logger.info(
            "verification.result verdict=%s confidence=%s evidence_count=%s violations=%s",
            result.verdict,
            result.confidence,
            len(result.sources),
            len(violations),
        )
        llm_payload = {
            "verdict": result.verdict,
            "confidence": result.confidence,
            "findings": [f.model_dump() for f in result.findings],
            "sources": [s.model_dump() for s in result.sources],
            "trace": result.trace,
            "violations": violations,
        }
        llm_summary = await self.llm.generate_verification_summary(llm_payload)
        if llm_summary.get("summary"):
            result.summary = llm_summary["summary"]
        if violations:
            result.trace.extend([f"validation_error: {v}" for v in violations])
            result.response_mode = "verification_sync_guarded"
        return result
