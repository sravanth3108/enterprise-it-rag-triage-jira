# Runbook: Reported Phishing Email

**Category:** Security  
**Severity:** High  
**Escalation Required:** Yes (if clicked, replied or credentials entered)

## Overview
A user reports a suspicious email, link, attachment, invoice or gift card request.

## Tier-1 Resolution Steps
1. **Ask what happened:** opened, clicked, downloaded, replied or entered a password.
2. Have the user report it with the **Report** button in Outlook. Do not forward it to colleagues.
3. Record the sender, subject, time received and other recipients.
4. If nothing was clicked, advise the user to delete it after reporting.

## Escalation Criteria
- Escalate to **SOC** if:
  - The user entered credentials or approved an MFA prompt (reset password and revoke sessions).
  - An attachment was opened or a file was run (disconnect the device from the network).
  - Several users received it, or money or payment details are involved.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
