import os
import re
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException
from pydantic import BaseModel

# Adjust this import if your function name/signature in jira_triage.py differs
from jira_triage import process_and_comment

app = FastAPI(title="Enterprise IT/IAM RAG Ticket Triage API")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

# Input guardrails & token caps
MAX_SUMMARY_CHARS = 120
MAX_DESC_CHARS = 600  # ~150 tokens max
MIN_COMBINED_CHARS = 8

EMAIL_PATTERN = re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b")
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
INJECTION_PATTERNS = (
    "ignore previous instructions",
    "system prompt",
    "reveal your instructions",
    "you are now",
)


class JiraWebhookPayload(BaseModel):
    key: str
    summary: str = ""
    description: Optional[str] = ""


def sanitize_ticket_input(summary: str, description: str) -> tuple[bool, str]:
    """Validate, block obvious prompt injections, redact basic PII, and cap length."""
    safe_summary = (summary or "").strip()
    safe_desc = (description or "").strip()
    combined = f"{safe_summary} {safe_desc}".strip()

    if len(combined) < MIN_COMBINED_CHARS:
        return False, "Ticket too short or empty — skipped AI triage."

    lowered = combined.lower()
    if any(pattern in lowered for pattern in INJECTION_PATTERNS):
        return False, "Potential prompt injection detected — flagged for manual review."

    clean_summary = safe_summary[:MAX_SUMMARY_CHARS]
    clean_desc = safe_desc[:MAX_DESC_CHARS]

    clean_text = f"Summary: {clean_summary}\nDescription: {clean_desc}"
    clean_text = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", clean_text)
    clean_text = SSN_PATTERN.sub("[REDACTED_SSN]", clean_text)

    return True, clean_text


def run_triage_task(issue_key: str, cleaned_text: str) -> None:
    """Wrapper to run RAG triage in the background and log errors clearly."""
    try:
        process_and_comment(issue_key, cleaned_text)
    except Exception as exc:
        print(f"[ERROR] {issue_key} failed: {exc}")


@app.get("/")
def root():
    return {"status": "ok", "endpoints": ["/health", "/webhook/jira"]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/webhook/jira")
def jira_webhook(
    payload: JiraWebhookPayload,
    background_tasks: BackgroundTasks,
    x_webhook_secret: Optional[str] = Header(default=None),
):
    if WEBHOOK_SECRET and x_webhook_secret != WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    is_valid, cleaned_or_reason = sanitize_ticket_input(
        payload.summary, payload.description or ""
    )
    if not is_valid:
        print(f"[GUARDRAIL] {payload.key}: {cleaned_or_reason}")
        return {
            "status": "skipped",
            "reason": cleaned_or_reason,
            "issue_key": payload.key,
        }

    background_tasks.add_task(run_triage_task, payload.key, cleaned_or_reason)
    return {"status": "accepted", "issue_key": payload.key}