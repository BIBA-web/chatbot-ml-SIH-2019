# AI Governance Policy — Mutual-Fund Support Chatbot

## 1. Purpose and Scope
The assistant answers routine customer-support questions using an AI model. It is intended for general
information only (mutual-fund FAQs: interest, minimum amounts, safety). It must **not** make final decisions on finance,
legal matters, employment, medical topics, or account termination. Scope: `index.py`, `app/`, and all
requests received on the `/post` webhook.

## 2. Data Protection
- Email addresses and phone numbers are detected and replaced with `[EMAIL]` and `[PHONE]` by
  `app/privacy.py` **before** any text is processed by the bot or stored in the database.
- Only masked text is stored in review tickets and sent to the model.
- Audit logs do not contain raw user messages, passwords, API keys or tokens.
- Only the minimum data needed for support is processed.

## 3. Human Oversight
`app/human_review.py` flags requests involving financial decisions (loans, credit, mortgage) and personal investment advice, legal
action, account termination, medical topics, or employment decisions. For such requests the AI is not
called; the user receives "This request requires human review." and a ticket with status
`PENDING_REVIEW` is created for an employee. Only a human may make the final decision.

## 4. Transparency
Every AI-generated answer is prefixed with `[AI-generated response]`. Users are told when their
request is forwarded to a human reviewer. The AI model may make mistakes; users can ask for a human.

## 5. Audit Logging
`app/audit_logger.py` writes JSON Lines events with a UTC timestamp and event type:
`USER_REQUEST_RECEIVED`, `PII_DETECTED_AND_MASKED`, `HUMAN_REVIEW_REQUESTED`,
`AI_RESPONSE_GENERATED`, `GOVERNANCE_CONTROL_TRIGGERED`. Secrets are excluded or redacted. Logs are
accessible only to authorised staff.

## 6. Incident Reporting
Any employee who notices a governance or security issue (PII leak, prompt injection, harmful or wrong
output, missing review) must report it immediately to the AI Product Owner and the security contact
(e.g. security@company.example), including request ID, time, and description. Incidents are
recorded, assessed within 1 business day, and the risk register is updated.
