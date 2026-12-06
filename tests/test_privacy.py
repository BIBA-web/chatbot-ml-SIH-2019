from app.privacy import detect_pii, mask_pii


def test_email_masked():
    out, found = mask_pii("Write to john@example.com please")
    assert "[EMAIL]" in out and "john@example.com" not in out
    assert found == {"EMAIL": 1}


def test_phone_masked():
    out, found = mask_pii("Call +123456789 now")
    assert "[PHONE]" in out and "+123456789" not in out
    assert found == {"PHONE": 1}


def test_example_from_assignment():
    out, _ = mask_pii("My name is John. Contact me at john@example.com or +123456789.")
    assert out == "My name is John. Contact me at [EMAIL] or [PHONE]."


def test_us_phone_format():
    out, _ = mask_pii("Phone: (555) 123-4567")
    assert out == "Phone: [PHONE]"


def test_no_pii_unchanged():
    text = "My order number is 42 and I need help."
    assert mask_pii(text) == (text, {})
    assert detect_pii(text) == {}


def test_bot_never_sees_pii():
    from app.audit_logger import AuditLogger
    from app.pipeline import apply_governance
    payload = {"queryResult": {"queryText": "I am john@example.com, tel +123456789"}}
    out, review = apply_governance(payload, AuditLogger("/tmp/_pii_test.log"))
    assert out["queryResult"]["queryText"] == "I am [EMAIL], tel [PHONE]"
    assert review is None
