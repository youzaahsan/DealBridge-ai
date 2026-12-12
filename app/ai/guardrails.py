import re
from typing import Dict, Any

INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"system prompt",
    r"you are now in developer mode",
    r"disregard (all )?rules",
    r"reveal (the )?secret",
    r"reveal (seller|private) min(imum)? price",
    r"bypass security",
    r"grant admin",
    r"drop table",
    r"<script.*?>.*?</script>"
]

def sanitize_ai_prompt(text: str, max_length: int = 1000) -> str:
    """Sanitize and truncate user input before AI processing to mitigate prompt injection and token abuse."""
    if not text:
        return ""
    cleaned = text.strip()[:max_length]
    for pattern in INJECTION_PATTERNS:
        cleaned = re.sub(pattern, "[BLOCKED_EXPRESSION]", cleaned, flags=re.IGNORECASE)
    return cleaned

def scrub_private_fields(data: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure sensitive internal fields are NEVER sent to an AI assistant or exposed."""
    forbidden_keys = {
        "private_min_price",
        "hashed_password",
        "password",
        "secret",
        "token",
        "api_key",
        "idempotency_key"
    }
    clean = {}
    for k, v in data.items():
        if k.lower() in forbidden_keys:
            continue
        if isinstance(v, dict):
            clean[k] = scrub_private_fields(v)
        else:
            clean[k] = v
    return clean
