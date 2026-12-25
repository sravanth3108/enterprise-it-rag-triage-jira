# Runbook: Microsoft Entra ID Account Lockout

**Category:** Identity & Access (IAM)  
**Severity:** Medium  
**Escalation Required:** No (for single accidental lockouts)

## Overview
Applies when a user cannot sign in to Microsoft 365, Teams, or SSO applications due to a temporary account lockout or Smart Lockout trigger in Entra ID.

## Tier-1 Resolution Steps
1. **Confirm identity** using standard Service Desk verification procedures before viewing or modifying the account.
2. **Inspect Entra ID Sign-in Logs:** Look for Error Code `50053` (Account locked due to too many sign-in attempts).
3. **Identify the source:** Check if the failed attempts originate from the user's known device/IP (e.g., cached old password on a mobile mail app or mapped drive) or an unknown external IP.
4. **Clear cached credentials:**
   - Have the user update or remove old saved passwords in Windows Credential Manager, Outlook Mobile, or Teams.
   - Wait for the automatic lockout duration to expire, or reset the password if the user cannot recall it.

## Escalation Criteria
- Escalate to **SOC / IAM Security** if:
  - Failed sign-in attempts come from unrecognized external IPs or multiple countries (possible brute-force or credential stuffing).
  - A privileged or service account is locked out.
- **Human-in-the-loop rule:** Do not unlock privileged accounts or override Conditional Access policies automatically.