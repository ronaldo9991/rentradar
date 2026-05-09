from mcp.server.fastmcp import FastMCP

from mcp_server.tools import (
    calculate_rent_fairness,
    compare_listing_signals,
    create_negotiation_script,
    detect_scam_signals,
    extract_claims,
    fetch_page_content,
    generate_truth_score,
    get_area_benchmark,
    search_rentals,
    validate_price_against_comparables,
    verify_claims_against_sources,
)

mcp = FastMCP("RentRadar AI by Hermes MCP")


@mcp.tool()
async def search_rentals_tool(area: str, bhk: int):
    """Search predefined Bengaluru rental intelligence data."""
    return await search_rentals(area, bhk)


@mcp.tool()
async def get_area_benchmark_tool(area: str, bhk: int):
    """Return fair-rent benchmark and area intelligence for a Bengaluru area."""
    return await get_area_benchmark(area, bhk)


@mcp.tool()
async def calculate_rent_fairness_tool(rent: int, avg_rent: int):
    """Classify rent as good, fair, overpriced, or suspicious."""
    return await calculate_rent_fairness(rent, avg_rent)


@mcp.tool()
async def detect_scam_signals_tool(text: str):
    """Detect common rental scam phrases in listing or chat text."""
    return await detect_scam_signals(text)


@mcp.tool()
async def generate_truth_score_tool(data: dict):
    """Generate deterministic truth score from listing and benchmark data."""
    return await generate_truth_score(data)


@mcp.tool()
async def create_negotiation_script_tool(
    area: str, bhk: int, rent: int, fair_range: str
):
    """Create a short renter-friendly negotiation message."""
    return await create_negotiation_script(area, bhk, rent, fair_range)


@mcp.tool()
async def fetch_page_content_tool(url: str):
    """Fetch webpage content for verification evidence."""
    return await fetch_page_content(url)


@mcp.tool()
async def extract_claims_tool(text_or_page: str):
    """Extract claims from text/page content."""
    return await extract_claims(text_or_page)


@mcp.tool()
async def verify_claims_against_sources_tool(claims: list, sources: list):
    """Assess whether claims are supported by evidence sources."""
    return await verify_claims_against_sources(claims, sources)


@mcp.tool()
async def compare_listing_signals_tool(listing_text: str, evidence: list):
    """Detect listing authenticity red flags against evidence."""
    return await compare_listing_signals(listing_text, evidence)


@mcp.tool()
async def validate_price_against_comparables_tool(
    area: str, bhk: int, rent: int, evidence: list
):
    """Validate rent price against extracted comparables."""
    return await validate_price_against_comparables(area, bhk, rent, evidence)


if __name__ == "__main__":
    # Security: run this locally on EC2 or over stdio. Do not expose it publicly.
    mcp.run(transport="stdio")
