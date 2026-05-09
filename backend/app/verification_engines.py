from __future__ import annotations

from typing import Dict, List

from app.mcp_orchestrator import MCPOrchestrator
from app.schemas import ClaimAssessment, EvidenceItem, VerificationInput, VerificationResult


def _to_evidence_items(evidence: List[Dict]) -> List[EvidenceItem]:
    return [EvidenceItem(**item) for item in evidence]


def _compose_result(
    findings: List[Dict], evidence: List[Dict], trace: List[str], summary: str, response_mode: str
) -> VerificationResult:
    mapped = [ClaimAssessment(**f) for f in findings]
    contradictions = [f.claim for f in mapped if f.verdict == "contradicted"]
    if not mapped:
        verdict = "insufficient_evidence"
        confidence = 0.4
    elif any(f.verdict == "contradicted" for f in mapped):
        verdict = "contradicted"
        confidence = round(sum(f.confidence for f in mapped) / len(mapped), 2)
    elif any(f.verdict == "supported" for f in mapped):
        verdict = "supported"
        confidence = round(sum(f.confidence for f in mapped) / len(mapped), 2)
    else:
        verdict = "insufficient_evidence"
        confidence = round(sum(f.confidence for f in mapped) / len(mapped), 2)
    return VerificationResult(
        verdict=verdict,
        confidence=confidence,
        findings=mapped,
        contradictions=contradictions,
        sources=_to_evidence_items(evidence),
        trace=trace,
        summary=summary,
        response_mode=response_mode,
    )


async def run_url_fact_check(
    orchestrator: MCPOrchestrator, input_data: VerificationInput, trace: List[str]
) -> VerificationResult:
    trace.append("Collecting URL evidence")
    evidence = await orchestrator.collect_url_evidence(input_data.url or "")
    trace.append("Extracting claim assessments from fetched page")
    claims = [c for e in evidence for c in e.get("extracted_claims", [])][:6]
    findings = await orchestrator.verify_claims(claims, evidence)
    summary = "URL verification completed using fetched page evidence."
    return _compose_result(findings, evidence, trace, summary, "verification_sync")


async def run_text_claim_check(
    orchestrator: MCPOrchestrator, input_data: VerificationInput, trace: List[str]
) -> VerificationResult:
    claim_text = input_data.claim_text or ""
    trace.append("Creating synthetic evidence from claim text")
    evidence = [
        {
            "source_type": "user_claim",
            "url": "about:user-input",
            "title": "User claim",
            "snippet": claim_text[:320],
            "extracted_claims": [claim_text],
            "timestamp": "user-input",
        }
    ]
    findings = await orchestrator.verify_claims([claim_text], evidence)
    summary = "Text claim checked against available evidence."
    return _compose_result(findings, evidence, trace, summary, "verification_sync")


async def run_listing_authenticity(
    orchestrator: MCPOrchestrator, input_data: VerificationInput, trace: List[str]
) -> VerificationResult:
    trace.append("Checking listing text for authenticity signals")
    listing_text = input_data.listing_text or input_data.claim_text or ""
    evidence = [
        {
            "source_type": "listing_text",
            "url": "about:listing",
            "title": "Listing text",
            "snippet": listing_text[:320],
            "extracted_claims": [listing_text],
            "timestamp": "listing-input",
        }
    ]
    signal_result = await orchestrator.listing_signals(listing_text, evidence)
    findings = [
        {
            "claim": "Listing authenticity risk",
            "verdict": "contradicted" if signal_result.get("risk_flags") else "supported",
            "confidence": 0.82 if signal_result.get("risk_flags") else 0.72,
            "rationale": (
                "; ".join(signal_result.get("risk_flags", []))
                if signal_result.get("risk_flags")
                else "No critical authenticity flags detected."
            ),
            "evidence_urls": signal_result.get("contradiction_sources", []),
        }
    ]
    summary = "Listing authenticity checks completed."
    return _compose_result(findings, evidence, trace, summary, "verification_sync")


async def run_price_validation(
    orchestrator: MCPOrchestrator, input_data: VerificationInput, trace: List[str]
) -> VerificationResult:
    trace.append("Running price validation using provided rent and area context")
    area = input_data.area or "Unknown area"
    bhk = input_data.bhk or 2
    rent = input_data.rent or 0
    evidence = [
        {
            "source_type": "price_context",
            "url": "about:price-context",
            "title": "Price context",
            "snippet": f"area={area}, bhk={bhk}, rent={rent}",
            "extracted_claims": [f"{bhk}BHK in {area} quoted rent ₹{rent}"],
            "timestamp": "price-input",
        }
    ]
    price_result = await orchestrator.price_validation(area, bhk, rent, evidence)
    findings = [
        {
            "claim": f"Rent ₹{rent} for {bhk}BHK in {area}",
            "verdict": "supported"
            if price_result.get("verdict") in {"within_market", "below_market"}
            else "contradicted",
            "confidence": float(price_result.get("confidence", 0.5)),
            "rationale": f"Price assessment: {price_result.get('verdict')}",
            "evidence_urls": [e.get("url", "") for e in evidence],
        }
    ]
    summary = "Price validation completed against comparables."
    return _compose_result(findings, evidence, trace, summary, "verification_sync")
