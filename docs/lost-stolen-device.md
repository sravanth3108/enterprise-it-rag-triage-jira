# Runbook: Lost or Stolen Laptop or Phone

**Category:** Security  
**Severity:** Critical  
**Escalation Required:** Yes — Immediate SOC Escalation

## Overview
A company device, or a personal device with work email or an authenticator app, is lost or stolen.

## Tier-1 Resolution Steps
1. **Verify the user's identity** through a known phone number or their manager.
2. Record the device, last known location, time of loss and whether it was locked.
3. A technician revokes the user's sessions and resets the password.
4. In **Intune**, a technician locks, retires or wipes the device as policy allows. Confirm disk encryption status.
5. Remove the lost phone as an MFA method and register a replacement.

## Escalation Criteria
- Escalate to **SOC and IT Asset Management** if:
  - Always escalate, immediately.
  - The device held sensitive data, was unencrypted or belonged to a privileged user.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
