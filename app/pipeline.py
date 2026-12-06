"""Governance pipeline applied to every Dialogflow webhook request."""
from app import audit_logger as al
from app.human_review import REVIEW_MESSAGE, check_human_review, create_review_request
from app.privacy import mask_pii

AI_DISCLOSURE = "[AI-generated response]"
DEFAULT_ANSWER = "Sorry! I'm a Chatbot for mutual funds. I'm still learning."


def apply_governance(payload, logger):
    """Mask PII and check for human review.

    Returns (payload, review_response). If review_response is not None the
    request must NOT be answered by the bot.
    """
    query_result = (payload or {}).get("queryResult") or {}
    text = query_result.get("queryText", "") or ""
    logger.log_event(al.USER_REQUEST_RECEIVED, length=len(text))

    masked, found = mask_pii(text)
    if found:
        logger.log_event(al.PII_MASKED, pii_types=found)
        logger.log_event(al.GOVERNANCE_CONTROL_TRIGGERED, control="pii_protection")
    if "queryResult" in (payload or {}):
        payload["queryResult"]["queryText"] = masked  # model/NLP only sees masked text

    reasons = check_human_review(masked)
    if reasons:
        ticket = create_review_request(masked, reasons)
        logger.log_event(al.HUMAN_REVIEW_REQUESTED, review_id=ticket["review_id"], reasons=reasons)
        logger.log_event(al.GOVERNANCE_CONTROL_TRIGGERED, control="human_oversight")
        return payload, REVIEW_MESSAGE
    return payload, None


def label_response(answer, logger):
    """Add transparency label and log that an AI response was generated."""
    answer = answer or DEFAULT_ANSWER
    logger.log_event(al.AI_RESPONSE_GENERATED, response_length=len(answer))
    return f"{AI_DISCLOSURE} {answer}"
