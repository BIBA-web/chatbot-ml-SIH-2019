from app import audit_logger as al
from app.audit_logger import AuditLogger
from app.pipeline import apply_governance, label_response


def types(lg):
    return [e["event_type"] for e in lg.read_events()]


def run(tmp_path, text):
    lg = AuditLogger(str(tmp_path / "a.log"))
    apply_governance({"queryResult": {"queryText": text}}, lg)
    return lg


def test_event_has_timestamp_and_type(tmp_path):
    lg = run(tmp_path, "hello")
    e = lg.read_events()[0]
    assert "timestamp" in e and e["event_type"] == al.USER_REQUEST_RECEIVED


def test_pii_events(tmp_path):
    t = types(run(tmp_path, "mail me a@b.com"))
    assert al.PII_MASKED in t and al.GOVERNANCE_CONTROL_TRIGGERED in t


def test_human_review_events(tmp_path):
    t = types(run(tmp_path, "Should this customer receive a loan?"))
    assert al.HUMAN_REVIEW_REQUESTED in t and al.GOVERNANCE_CONTROL_TRIGGERED in t


def test_ai_response_event_and_label(tmp_path):
    lg = AuditLogger(str(tmp_path / "a.log"))
    out = label_response("Some answer", lg)
    assert out.startswith("[AI-generated response]")
    assert types(lg) == [al.AI_RESPONSE_GENERATED]


def test_secrets_and_pii_not_stored(tmp_path):
    lg = run(tmp_path, "my email is john@example.com")
    lg.log_event("TEST", password="hunter2", api_key="k", note="sk-abcdef123456789")
    raw = (tmp_path / "a.log").read_text()
    assert "hunter2" not in raw and "sk-abcdef123456789" not in raw and "john@example.com" not in raw
