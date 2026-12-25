# Runbook: Suspicious MFA Push / MFA Fatigue

**Category:** Security  
**Severity:** Critical  
**Escalation Required:** Yes — Immediate SOC Escalation

## Overview
Triggered when a user reports unexpected multi-factor authentication (MFA) push notifications they did not initiate, repeated push prompts (MFA bombing/fatigue), or a prompt approved by mistake.

## Immediate Containment Steps (Tier-1)
1. **Verify with the user** via an out-of-band channel (phone call or in-person) whether they initiated the sign-in.
2. **Do not approve** any unexpected prompts. Instruct the user to select "Deny" or "Report Fraud" if available.
3. **Revoke active sessions** in Microsoft Entra ID (Users -> [User] -> Revoke sessions).
4. **Reset the user's password** and issue a temporary password through an approved verification flow.
5. **Check sign-in logs** in Entra ID for unfamiliar IP addresses, locations, or impossible travel events within the last 24 hours.

## Escalation Criteria
- **Always escalate to SOC** immediately if:
  - The user accidentally approved an unsolicited push notification.
  - Multiple push notifications occurred within 10 minutes.
  - Sign-in logs show a successful login from an unrecognized location or device.
- **Human-in-the-loop rule:** AI triage may recommend containment, password resets, and SOC escalation, but a human analyst must execute any identity or access changes.