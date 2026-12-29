# Runbook: MFA Reset for New or Replaced Phone

**Category:** Identity & Access (IAM)  
**Severity:** Medium  
**Escalation Required:** No (unless identity cannot be verified)

## Overview
A user has a new phone, reinstalled Microsoft Authenticator and cannot complete sign-in. Unexpected prompts belong in the MFA fatigue runbook.

## Tier-1 Resolution Steps
1. **Verify identity** with the full Service Desk procedure. This is a common social engineering target.
2. Check whether another registered method (security key, SMS, old phone) still works.
3. If so, the user adds the new phone at `https://mysignins.microsoft.com/security-info`.
4. If not, an authorized technician requires re-registration of MFA or issues a Temporary Access Pass.
5. Confirm sign-in works and the old device is removed.

## Escalation Criteria
- Escalate to **IAM Security** if:
  - Identity cannot be verified, or the request is urgent and comes through an unusual channel.
  - The account is privileged.
  - The old phone was lost or stolen.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
