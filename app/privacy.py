"""PII detection and masking. Applied BEFORE any text is sent to the AI model."""
import re
from typing import Dict, Tuple

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
# International (+123456789, +7 701 123 45 67) or US-style (555-123-4567, (555) 123-4567)
PHONE_RE = re.compile(
    r"(?<![\w])(?:\+\d[\d\s\-().]{6,}\d|\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4})(?![\w])"
)


def detect_pii(text: str) -> Dict[str, int]:
    """Return counts of detected PII types."""
    found = {}
    emails = EMAIL_RE.findall(text)
    if emails:
        found["EMAIL"] = len(emails)
    phones = PHONE_RE.findall(EMAIL_RE.sub("", text))
    if phones:
        found["PHONE"] = len(phones)
    return found


def mask_pii(text: str) -> Tuple[str, Dict[str, int]]:
    """Mask emails and phone numbers. Returns (masked_text, detected_counts)."""
    found = detect_pii(text)
    masked = EMAIL_RE.sub("[EMAIL]", text)
    masked = PHONE_RE.sub("[PHONE]", masked)
    return masked, found
