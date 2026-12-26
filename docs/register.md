# Device Register

Tracks each physical microcontroller board by its unique hardware identifier (ESP32 eFuse MAC, or a physical label for boards without a silicon ID such as Mega 2560), along with its environment, currently flashed sketch, and associated URLs.

> **Note:** Never record passwords, Wi-Fi keys, API tokens, or CA secrets in this file.

## Registered Devices

| Unique ID | Board / Chip | Environment | OTA Hostname | Last Seen IP | Active Sketch | Frontend URL | Status | Last Updated |
|---|---|---|---|---|---|---|---|---|
| `1c:c3:ab:fa:ba:b8` | ESP32 WROOM (`ESP32-D0WD-V3` rev `v3.1`) | Home | `esp32-ota.local` | `192.168.1.20` (DHCP) | [`ESP32_dev/timeofflightwebhook2`](../ESP32_dev/timeofflightwebhook2/) | https://wsl-home.99821895.xyz/processcontrol/extrudermonitor | Active (verified) | 2026-12-26 |

---

## Device Notes

### `1c:c3:ab:fa:ba:b8` — ESP32 WROOM (Home / Extruder ToF)

- **Hardware ID source:** Factory eFuse MAC (`ESP.getEfuseMac()` / `WiFi.macAddress()`), confirmed via `esptool`.
- **USB-to-UART bridge:** Silicon Labs CP210x (`VID:PID 10c4:ea60`).
- **Active firmware:** `ESP32_dev/timeofflightwebhook2` (VL53L1X Pololu sensor, speaker/LED feedback, HTTPS batch POST).
- **Frontend:** https://wsl-home.99821895.xyz/processcontrol/extrudermonitor
- **Webhook endpoint:** `https://wsl-home.99821895.xyz/processcontrol/api/extruder`
- **Notes:** Verified on 2026-12-26 via WSL2 `usbipd-win` USB flash, `pyserial` serial boot log, mDNS OTA auto-discovery, backend JSON batch logs, and live frontend UI.
