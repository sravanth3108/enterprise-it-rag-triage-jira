# Runbook: Sign-in Blocked by Conditional Access

**Category:** Identity & Access (IAM)  
**Severity:** Medium  
**Escalation Required:** Yes (for any policy exception)

## Overview
A user sees "You cannot access this right now" or Entra ID error `53003`.

## Tier-1 Resolution Steps
1. Ask for the error code, correlation ID, application, device and location.
2. In Entra ID sign-in logs, open the **Conditional Access** tab and find the policy that blocked access.
3. Check whether the device is enrolled and compliant in **Intune**; if not, have the user sync it in Company Portal.
4. Retry from a managed device and an approved network.

## Escalation Criteria
- Escalate to **IAM Security** if:
  - A policy change or exception is requested (never disable a policy to fix one user).
  - Many users are blocked at once.
  - The blocked sign-in was not made by the user.
- **Human-in-the-loop rule:** AI triage only recommends. A technician performs any identity, access, mailbox or device change.
