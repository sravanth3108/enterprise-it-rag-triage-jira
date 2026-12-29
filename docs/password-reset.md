# Runbook: Expired or Forgotten Password

**Category:** Identity & Access (IAM)  
**Severity:** Low  
**Escalation Required:** No

## Overview
A user forgot their password or it has expired (Entra ID sign-in error `50055` expired, `50126` invalid credentials).

## Tier-1 Resolution Steps
1. **Verify identity** before any reset.
2. Direct the user to self-service reset at `https://passwordreset.microsoftonline.com` if enrolled.
3. Otherwise a technician sets a temporary password that must be changed at next sign-in. Never put it in the ticket.
4. Have the user update saved passwords on phones, Outlook, Teams and mapped drives.

## Escalation Criteria
- Escalate to **IAM Security** if:
  - The user did not expect the password to stop working, or sign-in logs show unfamiliar locations.
  - The account is privileged or a service account.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
