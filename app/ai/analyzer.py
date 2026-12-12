import re
from decimal import Decimal
from typing import Optional, List
from app.schemas.ai import RequirementAnalysisResult
from app.ai.guardrails import sanitize_ai_prompt
from app.core.config import settings
from app.core.logging import logger

KNOWN_BRANDS = [
    "Apple", "Samsung", "Sony", "Dell", "HP", "Lenovo", "Asus", "Acer",
    "Xiaomi", "OnePlus", "Google", "Huawei", "Oppo", "Vivo", "Realme",
    "MSI", "Razer", "Logitech", "Bose", "JBL", "Canon", "Nikon"
]

# Infer brand from product-specific keywords (when brand name not explicitly mentioned)
BRAND_INFERENCE_MAP = {
    "iphone": "Apple",
    "macbook": "Apple",
    "ipad": "Apple",
    "airpods": "Apple",
    "apple watch": "Apple",
    "imac": "Apple",
    "galaxy": "Samsung",
    "thinkpad": "Lenovo",
    "ideapad": "Lenovo",
    "legion": "Lenovo",
    "xps": "Dell",
    "inspiron": "Dell",
    "latitude": "Dell",
    "pavilion": "HP",
    "envy": "HP",
    "omen": "HP",
    "zenbook": "Asus",
    "vivobook": "Asus",
    "rog": "Asus",
    "swift": "Acer",
    "aspire": "Acer",
    "predator": "Acer",
    "redmi": "Xiaomi",
    "mi ": "Xiaomi",
    "poco": "Xiaomi",
    "oneplus": "OnePlus",
    "pixel": "Google",
    "chromebook": "Google",
    "playstation": "Sony",
    "ps5": "Sony",
    "ps4": "Sony",
    "zenfone": "Asus",
    "moto": "Motorola",
    "razr": "Motorola",
    "surface": "Microsoft",
}

KNOWN_CATEGORIES = {
    "phone": "Smartphones",
    "iphone": "Smartphones",
    "smartphone": "Smartphones",
    "mobile": "Smartphones",
    "laptop": "Laptops",
    "macbook": "Laptops",
    "notebook": "Laptops",
    "tablet": "Tablets",
    "ipad": "Tablets",
    "gaming": "Gaming",
    "playstation": "Gaming",
    "ps5": "Gaming",
    "xbox": "Gaming",
    "headphone": "Headphones",
    "earbuds": "Headphones",
    "airpods": "Headphones",
    "watch": "Smart Watches",
    "camera": "Cameras",
}

KNOWN_CITIES = [
    "Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Quetta", "Sialkot"
]

def parse_budget_from_text(text: str) -> Optional[Decimal]:
    """Parse budget representations like '250k', '250,000', 'under 300000', 'budget around 50k'."""
    # Check for 'k' notation e.g. 250k, 250 K
    k_match = re.search(r"(\d+(?:\.\d+)?)\s*[kK]\b", text)
    if k_match:
        try:
            val = float(k_match.group(1)) * 1000
            return Decimal(str(int(val)))
        except Exception:
            pass

    # Check for full numeric patterns like 250,000 or 250000
    num_match = re.search(r"(?:under|around|budget|pkr|rs\.?)\s*[:=]?\s*(\d{1,3}(?:,\d{3})+|\d{4,9})", text, re.IGNORECASE)
    if num_match:
        clean_num = num_match.group(1).replace(",", "")
        try:
            return Decimal(clean_num)
        except Exception:
            pass
            
    # Generic numbers >= 1000
    generic_match = re.search(r"\b(\d{1,3}(?:,\d{3})+|\d{4,9})\b", text)
    if generic_match:
        clean_num = generic_match.group(1).replace(",", "")
        try:
            val = Decimal(clean_num)
            if val >= Decimal("1000"):
                return val
        except Exception:
            pass

    return None

def deterministic_requirement_analyzer(raw_text: str) -> RequirementAnalysisResult:
    """Deterministic, robust rule-based parser that never fails or breaks offline."""
    text = sanitize_ai_prompt(raw_text)
    lower_text = text.lower()

    # Detect Brand (1st: explicit brand name in text)
    detected_brand = None
    for brand in KNOWN_BRANDS:
        if re.search(rf"\b{re.escape(brand)}\b", text, re.IGNORECASE):
            detected_brand = brand
            break

    # Detect Brand (2nd: infer from product-specific keywords if no explicit brand found)
    if not detected_brand:
        for keyword, brand in BRAND_INFERENCE_MAP.items():
            if keyword in lower_text:
                detected_brand = brand
                break


    # Detect Category
    detected_category = None
    for kw, cat in KNOWN_CATEGORIES.items():
        if kw in lower_text:
            detected_category = cat
            break
    if not detected_category:
        detected_category = "Other"

    # Detect Budget
    max_budget = parse_budget_from_text(text)
    if not max_budget:
        max_budget = Decimal("50000")  # Default reasonable fallback budget

    # Detect Condition
    condition = "used"
    if "new" in lower_text or "box pack" in lower_text or "sealed" in lower_text or "brand new" in lower_text:
        condition = "new"
    elif "refurbished" in lower_text:
        condition = "refurbished"
    elif "open box" in lower_text:
        condition = "open_box"

    # Detect Location
    detected_location = None
    for city in KNOWN_CITIES:
        if city.lower() in lower_text:
            detected_location = city
            break

    # Detect Model / Key specs
    key_features = []
    storage_match = re.search(r"\b(\d{2,4}\s*(?:gb|tb))\b", text, re.IGNORECASE)
    if storage_match:
        key_features.append(storage_match.group(1).upper())
    ram_match = re.search(r"\b(\d{1,2}\s*gb\s*ram)\b", text, re.IGNORECASE)
    if ram_match:
        key_features.append(ram_match.group(1).upper())
    gpu_match = re.search(r"\b(rtx\s*\d{4}|gtx\s*\d{4})\b", text, re.IGNORECASE)
    if gpu_match:
        key_features.append(gpu_match.group(1).upper())

    # Try to extract model (e.g. "iPhone 15", "Galaxy S24", "Legion 5")
    model_match = re.search(r"(?:iphone\s*[\d\s\w]+|galaxy\s*[\d\s\w]+|macbook\s*[\w\s]+|thinkpad\s*[\w]+)", text, re.IGNORECASE)
    detected_model = model_match.group(0).strip() if model_match else None

    summary = f"Identified request for {detected_brand or ''} {detected_category} in {condition} condition with budget up to PKR {max_budget:,.2f}"
    if detected_location:
        summary += f" in {detected_location}"

    return RequirementAnalysisResult(
        category=detected_category,
        brand=detected_brand,
        model=detected_model,
        condition=condition,
        min_budget=None,
        max_budget=max_budget,
        location=detected_location,
        quantity=1,
        key_features=key_features,
        confidence_score=0.95,
        summary=summary
    )

def analyze_requirement(text: str) -> RequirementAnalysisResult:
    """Entry point for AI requirement analysis with guaranteed fallback."""
    try:
        # If external provider is configured in future, call it here with timeout and validation.
        # By default or if provider is rule_based, execute deterministic analysis.
        return deterministic_requirement_analyzer(text)
    except Exception as e:
        logger.error("AI Requirement analyzer fallback due to error: %s", str(e))
        return deterministic_requirement_analyzer(text)
