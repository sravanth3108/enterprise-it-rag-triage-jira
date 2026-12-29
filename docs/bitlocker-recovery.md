# Runbook: BitLocker Recovery Key Prompt

**Category:** Endpoint  
**Severity:** Medium  
**Escalation Required:** No (unless it repeats)

## Overview
A Windows laptop asks for a 48-digit BitLocker recovery key at startup, often after a firmware update or hardware change.

## Tier-1 Resolution Steps
1. **Verify identity** and confirm the device is assigned to the user.
2. Note the **Key ID** shown on screen.
3. A technician finds the matching key in Entra ID or Intune and gives it by phone or in person. Never post it in the ticket.
4. After startup, ask about recent updates, docks or BIOS changes.

## Escalation Criteria
- Escalate to **Endpoint Engineering** if:
  - No matching key is stored.
  - The prompt returns on every restart.
  - The device may have been tampered with (also notify SOC).
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
