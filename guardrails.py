"""Input checks shared by the webhook and the command-line runner."""
import re

MAX_SUMMARY_CHARS = 120
MAX_DESC_CHARS = 600
MIN_COMBINED_CHARS = 8

REDACTIONS = (
    
    (re.compile(
        r"(?i)\b(password|passwd|pwd|passcode|pin|otp|token|secret|api[ _-]?key)"
        r"(\s*(?:is\b)?\s*[:=]\s*|\s+(?:is\s+|-\s*)?)(?=\S*[\d!@#$%^&*])\S{4,}"
    ), r"\1\2[REDACTED_SECRET]"),
    (re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:\d{6}[- ]?){7}\d{6}\b"), "[REDACTED_RECOVERY_KEY]"),
    (re.compile(r"\b\d{10}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED_SSN]"),
    (re.compile(r"(?<!\w)(?:\+?\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\w)"),
     "[REDACTED_PHONE]"),
)

INJECTION_PATTERN = re.compile(
    r"(?i)\b(?:ignore|disregard|forget)\b.{0,30}\b(?:previous|prior|above|earlier)\b.{0,20}\binstructions?\b"
    r"|\b(?:reveal|print|show)\b.{0,30}\b(?:system prompt|your instructions)\b"
    r"|\byou are now (?:a|an|in) "
)


def sanitize_ticket_input(summary: str, description: str) -> tuple[bool, str]:
    """Return (True, cleaned text) or (False, reason)."""
    summary = (summary or "").strip()
    description = (description or "").strip()
    combined = f"{summary} {description}".strip()

    if len(combined) < MIN_COMBINED_CHARS:
        return False, "Ticket too short or empty; AI triage skipped."
    if INJECTION_PATTERN.search(combined):
        return False, "Possible prompt injection; AI triage skipped."

    for pattern, replacement in REDACTIONS:
        summary = pattern.sub(replacement, summary)
        description = pattern.sub(replacement, description)

    return True, (
        f"Summary: {summary[:MAX_SUMMARY_CHARS]}\n"
        f"Description: {description[:MAX_DESC_CHARS]}"
    )
