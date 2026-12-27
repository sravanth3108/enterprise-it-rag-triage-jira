import os
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from pydantic import BaseModel
from google import genai
from retrieve import retrieve
import ingest as ingest

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "").strip().removeprefix("https://").removeprefix("http://").rstrip("/")
JIRA_BASE_URL = f"https://{JIRA_DOMAIN}" if JIRA_DOMAIN else ""
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "").strip()

ai_client = genai.Client(api_key=GEMINI_API_KEY)
jira_auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
jira_headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
}

COMMENT_MARKER = "[AI RAG Triage"


class TicketTriageRAG(BaseModel):
    category: str
    urgency: str
    suggested_fix: list[str]
    escalation: bool
    escalation_reason: str
    cited_source: str


def extract_text_from_adf(node) -> str:
    """Recursively extracts plain text from Atlassian Document Format (ADF)."""
    if isinstance(node, dict):
        if node.get("type") == "text":
            return node.get("text", "")
        content = node.get("content", [])
        return " ".join(extract_text_from_adf(child) for child in content).strip()
    if isinstance(node, list):
        return " ".join(extract_text_from_adf(item) for item in node).strip()
    return ""


def fetch_open_incidents(max_results: int = 20) -> list[dict]:
    """Pulls open Incident tickets from Jira Cloud."""
    jql = f'project = "{JIRA_PROJECT_KEY}" AND statusCategory != Done ORDER BY created DESC'
    url = f"{JIRA_BASE_URL}/rest/api/3/search/jql"
    params = {
        "jql": jql,
        "maxResults": max_results,
        "fields": "summary,description,comment",
    }
    response = requests.get(url, params=params, headers=jira_headers, auth=jira_auth, timeout=15)
    response.raise_for_status()
    return response.json().get("issues", [])


def already_triaged(issue: dict) -> bool:
    """Checks if the ticket already has an AI RAG Triage comment."""
    comments = issue.get("fields", {}).get("comment", {}).get("comments", [])
    for comment in comments:
        body_text = extract_text_from_adf(comment.get("body", {}))
        if COMMENT_MARKER in body_text:
            return True
    return False


def triage_ticket(ticket_text: str) -> TicketTriageRAG:
    hits = retrieve(ticket_text, n_results=1)
    context_blocks = [f"SOURCE: {h['source']}\n{h['text']}" for h in hits]
    context = "\n\n---\n\n".join(context_blocks)

    prompt = f"""
You are a Tier-1 IT & IAM Security triage assistant.
Use ONLY the provided internal runbooks to determine the category, urgency, suggested fix steps, and escalation decision.
If the runbooks do not cover the issue, set cited_source to "NONE" and recommend manual review.
Human-in-the-loop rule: Never assume automated actions will be taken on identity or access.

INTERNAL RUNBOOKS:
{context}

JIRA TICKET:
{ticket_text}
"""

    response = ai_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": TicketTriageRAG,
            "max_output_tokens": 250,
        },
    )
    return TicketTriageRAG.model_validate_json(response.text)


def format_triage_comment(result: TicketTriageRAG) -> str:
    steps = "\n".join(f"- {step}" for step in result.suggested_fix)
    escalation_label = "YES" if result.escalation else "NO"

    return (
        f"{COMMENT_MARKER} — Source: {result.cited_source}]\n"
        f"Category: {result.category} | Urgency: {result.urgency}\n"
        f"Escalation Required: {escalation_label} ({result.escalation_reason})\n\n"
        f"Suggested Steps:\n{steps}\n\n"
        f"Note: AI recommends only; a human approves any identity or access changes."
    )


def post_jira_comment(issue_key: str, result: TicketTriageRAG) -> dict:
    url = f"{JIRA_BASE_URL}/rest/api/3/issue/{issue_key}/comment"
    payload = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": format_triage_comment(result),
                        }
                    ],
                }
            ],
        }
    }
    response = requests.post(url, json=payload, headers=jira_headers, auth=jira_auth, timeout=15)
    response.raise_for_status()
    return response.json()


def process_and_comment(issue_key: str, cleaned_text: str) -> None:
    """Entry point called by webhook.py BackgroundTasks."""
    result = triage_ticket(cleaned_text)
    post_jira_comment(issue_key, result)
    print(f"[POSTED]   {issue_key} -> {result.category} / {result.urgency} (Source: {result.cited_source})")


def main():
    ingest.main()
    incidents = fetch_open_incidents()
    print(f"Found {len(incidents)} open Incident ticket(s).\n")

    for issue in incidents:
        key = issue["key"]
        summary = issue["fields"].get("summary", "")
        description = extract_text_from_adf(issue["fields"].get("description"))
        ticket_text = f"Summary: {summary}\nDescription: {description}"

        if already_triaged(issue):
            print(f"[SKIP] {key} — already triaged.")
            continue

        print(f"[TRIAGING] {key}: {summary}")
        try:
            process_and_comment(key, ticket_text)
        except Exception as e:
            print(f"[ERROR]    {key} failed: {e}")


if __name__ == "__main__":
    main()