# Runbook: Printer Not Printing

**Category:** Endpoint  
**Severity:** Low  
**Escalation Required:** No (unless the whole printer is down)

## Overview
Print jobs are stuck, the printer shows offline or a user cannot add a network printer.

## Tier-1 Resolution Steps
1. Check power, paper, toner and error messages on the printer.
2. Confirm the user is on the office network or VPN and has selected the right printer.
3. Clear the print queue and restart the **Print Spooler** service (needs admin rights).
4. Remove and re-add the printer from the approved print server.

## Escalation Criteria
- Escalate to **Desktop Support (Tier-2)** if:
  - Several users cannot print to the same device.
  - A hardware fault or driver install failure continues.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
