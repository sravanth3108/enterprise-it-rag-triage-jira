# Runbook: Windows 11 VPN Drops / Frequent Disconnects

**Category:** Network  
**Severity:** Medium  
**Escalation Required:** No (unless unresolved after Tier-1 checks)

## Overview
Covers users on Windows 11 experiencing intermittent VPN disconnects (e.g., dropping every 10–15 minutes) while working remotely.

## Tier-1 Troubleshooting Steps
1. **Check local internet stability:** Ask the user to run a continuous ping test or switch from Wi-Fi to a wired Ethernet connection temporarily.
2. **Power management settings:**
   - Open **Device Manager** -> **Network adapters**.
   - Select the Wi-Fi/Ethernet adapter -> **Properties** -> **Power Management**.
   - Uncheck *"Allow the computer to turn off this device to save power."*
3. **Restart the VPN client & DNS flush:**
   - Disconnect the VPN, quit the client completely, and run `ipconfig /flushdns` in Command Prompt.
   - Reconnect and verify stability for 15 minutes.
4. **Check Windows 11 updates:** Ensure the latest cumulative network driver and OS patches are installed.

## Escalation Criteria
- Escalate to **Network Engineering (Tier-2)** if:
  - Three or more users report drops simultaneously (possible VPN gateway issue).
  - Disconnects continue on a wired connection after power-management changes and a client reinstall.