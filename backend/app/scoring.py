from typing import Dict, List, Optional


SCAM_TERMS = [
    "immediate payment",
    "token now",
    "no visit",
    "owner abroad",
    "only whatsapp",
    "today only",
    "too good to be true",
    "deposit before visit",
    "no agreement",
    "cash only",
]


def calculate_rent_fairness(rent: Optional[int], avg_rent: Optional[int]) -> str:
    if not rent or not avg_rent:
        return "Needs more data"
    if rent <= avg_rent * 0.9:
        return "Good deal"
    if rent <= avg_rent * 1.1:
        return "Fair"
    if rent <= avg_rent * 1.25:
        return "Slightly overpriced"
    return "Overpriced / suspicious"


def fair_rent_range(avg_rent: Optional[int]) -> str:
    if not avg_rent:
        return "Area not specified"
    low = round((avg_rent * 0.95) / 1000) * 1000
    high = round((avg_rent * 1.05) / 1000) * 1000
    return f"₹{low:,.0f} - ₹{high:,.0f}"


def detect_scam_signals(text: str) -> List[str]:
    clean = (text or "").lower()
    found = []
    for term in SCAM_TERMS:
        if term in clean:
            found.append(f"Listing mentions '{term}', which is a known rental scam signal.")
    return found


def generate_truth_score(data: Dict) -> int:
    score = 80
    rent = data.get("rent")
    avg_rent = data.get("avg_rent")
    deposit = data.get("deposit")
    sqft = data.get("sqft")
    text = data.get("text", "")
    source = (data.get("source") or "").lower()
    furnishing = data.get("furnishing")

    if rent and avg_rent:
        if rent > avg_rent * 1.25:
            score -= 15
        elif rent > avg_rent * 1.1:
            score -= 8
        else:
            score += 5

    if deposit and rent and rent > 0 and deposit / rent > 6:
        score -= 10

    if not sqft:
        score -= 10

    if detect_scam_signals(text):
        score -= 10

    if source in {"unknown", "", "whatsapp", "social"}:
        score -= 8

    if sqft and furnishing:
        score += 5

    return max(0, min(100, score))


def risk_level(score: int) -> str:
    if score <= 39:
        return "High"
    if score <= 69:
        return "Medium"
    return "Low"


def create_negotiation_script(
    area: Optional[str], bhk: Optional[int], rent: Optional[int], fair_range: str
) -> str:
    area_text = area or "this area"
    bhk_text = f"{bhk}BHK" if bhk else "similar"
    suggested = None
    if rent:
        suggested = round((rent * 0.92) / 1000) * 1000
    suggested_text = f"₹{suggested:,.0f}" if suggested else "a fair market rent"
    return (
        f"Hi, I'm interested in the flat. Based on nearby rents in {area_text}, "
        f"similar {bhk_text} homes are around {fair_range}. Would you be open to "
        f"{suggested_text}? Also please confirm maintenance, deposit, exact location, "
        "and whether the agreement is directly with owner."
    )
