from __future__ import annotations

import logging

from app.mcp_orchestrator import MCPOrchestrator
from app.schemas import VerificationRequest, VerificationResult
from app.verification_engines import (
    run_listing_authenticity,
    run_price_validation,
    run_text_claim_check,
    run_url_fact_check,
)

logger = logging.getLogger(__name__)


class VerificationRouter:
    def __init__(self):
        self.orchestrator = MCPOrchestrator()

    async def execute(self, request: VerificationRequest) -> VerificationResult:
        trace = [f"Target selected: {request.target_type}", f"Mode selected: {request.mode}"]
        logger.info("verification.execute target=%s mode=%s", request.target_type, request.mode)
        if request.target_type == "url_fact_check":
            return await run_url_fact_check(self.orchestrator, request.input, trace)
        if request.target_type == "text_claim_check":
            return await run_text_claim_check(self.orchestrator, request.input, trace)
        if request.target_type == "listing_authenticity":
            return await run_listing_authenticity(self.orchestrator, request.input, trace)
        if request.target_type == "price_validation":
            return await run_price_validation(self.orchestrator, request.input, trace)
        raise ValueError(f"Unsupported target_type: {request.target_type}")
