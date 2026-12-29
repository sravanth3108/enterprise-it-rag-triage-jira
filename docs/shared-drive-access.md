# Runbook: Access Request for Shared Drive, Mailbox or Group

**Category:** Access Management  
**Severity:** Low  
**Escalation Required:** Yes (owner approval required)

## Overview
A user needs access to a file share, SharePoint site, shared mailbox or security group.

## Tier-1 Resolution Steps
1. Record the exact resource, access level (read or edit) and business reason.
2. Identify the resource owner and get **written approval**.
3. A technician adds the user to the correct group, not directly to the resource.
4. Ask the user to sign out and back in, then confirm access.

## Escalation Criteria
- Escalate to **Resource Owner / IAM** if:
  - The data is HR, finance, legal or otherwise sensitive.
  - Admin or full control is requested.
  - The owner is unknown.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
