import os
from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from pydantic import BaseModel
from dotenv import load_dotenv

from jira_triage import triage_ticket, post_jira_comment

load_dotenv()

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

app = FastAPI(title="Enterprise IT RAG Triage Webhook")


class JiraWebhookPayload(BaseModel):
    key: str
    summary: str
    description: str = ""


def process_and_comment(issue_key: str, ticket_text: str):
    """Runs RAG triage and posts the cited recommendation back to Jira."""
    try:
        result = triage_ticket(ticket_text)
        post_jira_comment(issue_key, result)
        print(f"[POSTED] {issue_key} -> {result.category} / {result.urgency} (Source: {result.cited_source})")
    except Exception as e:
        print(f"[ERROR] {issue_key} failed: {e}")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/webhook/jira")
def jira_webhook(
    payload: JiraWebhookPayload,
    background_tasks: BackgroundTasks,
    x_webhook_secret: str | None = Header(default=None),
):
    if WEBHOOK_SECRET and x_webhook_secret != WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    ticket_text = f"Summary: {payload.summary}\nDescription: {payload.description[:800]}"
    background_tasks.add_task(process_and_comment, payload.key, ticket_text)

    return {"status": "accepted", "issue_key": payload.key}