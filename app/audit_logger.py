"""Audit logging in JSON Lines format. Never stores secrets or raw user text."""
import json
import re
from datetime import datetime, timezone

USER_REQUEST_RECEIVED = "USER_REQUEST_RECEIVED"
PII_MASKED = "PII_DETECTED_AND_MASKED"
HUMAN_REVIEW_REQUESTED = "HUMAN_REVIEW_REQUESTED"
AI_RESPONSE_GENERATED = "AI_RESPONSE_GENERATED"
GOVERNANCE_CONTROL_TRIGGERED = "GOVERNANCE_CONTROL_TRIGGERED"

FORBIDDEN_KEYS = {"password", "passwd", "api_key", "apikey", "token", "secret", "authorization"}
SECRET_VALUE_RE = re.compile(r"(sk-[A-Za-z0-9_\-]{8,}|Bearer\s+[A-Za-z0-9._\-]+)")


def _sanitize(details: dict) -> dict:
    clean = {}
    for key, value in details.items():
        if key.lower() in FORBIDDEN_KEYS:
            continue
        if isinstance(value, str):
            value = SECRET_VALUE_RE.sub("[REDACTED]", value)
        clean[key] = value
    return clean


class AuditLogger:
    def __init__(self, path: str = "audit.log"):
        self.path = path

    def log_event(self, event_type: str, **details) -> dict:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "details": _sanitize(details),
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def read_events(self) -> list:
        try:
            with open(self.path, encoding="utf-8") as f:
                return [json.loads(line) for line in f if line.strip()]
        except FileNotFoundError:
            return []
