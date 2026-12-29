# Runbook: Outlook Not Sending or Receiving Email

**Category:** Messaging  
**Severity:** Medium  
**Escalation Required:** No (unless several users are affected)

## Overview
Outlook shows Disconnected, mail is stuck in the Outbox or new mail does not arrive.

## Tier-1 Resolution Steps
1. Check whether mail works in **Outlook on the web**. If not, check Microsoft 365 Service Health.
2. Confirm internet access and that **Work Offline** is off.
3. Check mailbox size and remove or shrink large items stuck in the Outbox.
4. Restart Outlook, then start it with `outlook.exe /safe` to rule out add-ins (classic Outlook).
5. Create a new Outlook profile if the problem remains.

## Escalation Criteria
- Escalate to **Messaging Team** if:
  - Multiple users are affected.
  - Mail also fails on the web.
  - The user finds unknown inbox rules or forwarding (escalate to SOC).
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
