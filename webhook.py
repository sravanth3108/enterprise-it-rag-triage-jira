import hmac
import os
import threading
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from guardrails import sanitize_ticket_input
from jira_triage import post_manual_review, process_and_comment

app = FastAPI(title="Enterprise IT/IAM RAG Ticket Triage API")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

# Blocks two concurrent runs for one ticket. Assumes a single server process.
_in_flight: set[str] = set()
_lock = threading.Lock()


class JiraWebhookPayload(BaseModel):
    key: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_]*-\d+$")
    summary: Optional[str] = ""
    description: Optional[str] = ""


def run_task(issue_key: str, is_valid: bool, cleaned_or_reason: str) -> None:
    try:
        if is_valid:
            process_and_comment(issue_key, cleaned_or_reason)
        else:
            post_manual_review(issue_key, cleaned_or_reason)
    except Exception as exc:
        print(f"[ERROR] {issue_key} failed: {exc}")
    finally:
        with _lock:
            _in_flight.discard(issue_key)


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
    if not WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="WEBHOOK_SECRET is not configured")
    if not hmac.compare_digest((x_webhook_secret or "").encode(), WEBHOOK_SECRET.encode()):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    with _lock:
        if payload.key in _in_flight:
            return {"status": "duplicate", "issue_key": payload.key}
        _in_flight.add(payload.key)

    is_valid, cleaned_or_reason = sanitize_ticket_input(payload.summary, payload.description)
    background_tasks.add_task(run_task, payload.key, is_valid, cleaned_or_reason)

    if not is_valid:
        return {"status": "skipped", "reason": cleaned_or_reason, "issue_key": payload.key}
    return {"status": "accepted", "issue_key": payload.key}
