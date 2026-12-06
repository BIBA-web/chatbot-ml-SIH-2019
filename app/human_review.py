"""Human oversight: detect requests that must not be decided by the AI alone."""
import re
import uuid
from typing import List

PENDING_REVIEW = "PENDING_REVIEW"
NOT_REQUIRED = "NOT_REQUIRED"
REVIEW_MESSAGE = "This request requires human review."

# category -> regex (English + Russian)
TRIGGERS = {
    "financial_decision": r"\b(loan|credit approval|mortgage|approve (the )?(credit|payment)|refund of|кредит|займ|ипотек)\w*",
    "legal": r"\b(lawsuit|sue|legal action|court|суд|иск)\b",
    "account_termination": r"\b(terminate|close|ban|block)\b.*\b(account|customer)\b",
    "medical": r"\b(diagnos|prescri|медицинск|диагноз)\w*",
    "employment": r"\b(fire|dismiss|hire|уволить)\b",
    "investment_advice": r"\b(should i (invest|buy|sell|withdraw)|which (mutual )?fund (should|is best)|guarantee[d]? returns?|tax advice)\b",
    "should_customer": r"\bshould (this|the) customer\b",
}
_COMPILED = {k: re.compile(v, re.IGNORECASE) for k, v in TRIGGERS.items()}

# simulated review queue (in-memory); a real system would use a ticketing/approval tool
REVIEW_QUEUE: List[dict] = []


def check_human_review(text: str) -> List[str]:
    """Return the list of triggered categories (empty -> no review needed)."""
    return [name for name, rx in _COMPILED.items() if rx.search(text)]


def requires_human_review(text: str) -> bool:
    return bool(check_human_review(text))


def create_review_request(masked_text: str, reasons: List[str]) -> dict:
    """Create a simulated review ticket with status PENDING_REVIEW."""
    ticket = {
        "review_id": str(uuid.uuid4()),
        "status": PENDING_REVIEW,
        "reasons": reasons,
        "request": masked_text,  # already PII-masked
    }
    REVIEW_QUEUE.append(ticket)
    return ticket
