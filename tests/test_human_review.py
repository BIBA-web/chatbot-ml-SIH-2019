from app.audit_logger import AuditLogger
from app.human_review import (PENDING_REVIEW, REVIEW_MESSAGE, create_review_request,
                              requires_human_review)
from app.pipeline import apply_governance


def test_loan_request_needs_review():
    assert requires_human_review("Should this customer receive a loan?")


def test_investment_advice_needs_review():
    assert requires_human_review("Should I invest all my savings in this fund?")


def test_legal_request_needs_review():
    assert requires_human_review("The customer wants to sue us")


def test_faq_no_review():
    assert not requires_human_review("What is the minimum amount for SIP?")


def test_review_ticket_status():
    t = create_review_request("Should this customer receive a loan?", ["financial_decision"])
    assert t["status"] == PENDING_REVIEW


def test_pipeline_forwards_to_human(tmp_path):
    payload = {"queryResult": {"queryText": "Should this customer receive a loan?"}}
    _, review = apply_governance(payload, AuditLogger(str(tmp_path / "a.log")))
    assert review == REVIEW_MESSAGE
