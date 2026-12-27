# Device Register

Tracks each physical microcontroller board by its unique hardware identifier (ESP32 eFuse MAC, or a physical label for boards without a silicon ID such as Mega 2560), along with its environment, currently flashed sketch, and associated URLs.

> **Note:** Never record passwords, Wi-Fi keys, API tokens, or CA secrets in this file.

## Registered Devices

| Unique ID | Board / Chip | Environment | OTA / SSH Hostname | Last Seen IP | Active Sketch / App | Frontend URL | Status | Last Updated |
|---|---|---|---|---|---|---|---|---|
| `1c:c3:ab:fa:ba:b8` | ESP32 WROOM (`ESP32-D0WD-V3` rev `v3.1`) | Home | `esp32-ota.local` | `192.168.1.41` (DHCP) | [`ESP32_dev/timeofflightwebhook2`](../ESP32_dev/timeofflightwebhook2/) | https://wsl-home.99821895.xyz/processcontrol/boxmeasure | Active (verified) | 2026-12-27 |
| `14:b5:cd:11:72:b3` | Arduino Uno Q (`QRB2210` MPU + `STM32U585` MCU, `arduino:zephyr:unoq`) | Home | `uno1` (SSH) | `192.168.1.241` (DHCP) | [`arduinoq-projects/timeofflightwebhook2`](../../uno1/arduinoq-projects/timeofflightwebhook2/) | https://wsl-home.99821895.xyz/processcontrol/boxmeasure | Active (verified) | 2026-12-27 |

---

## Device Notes

### `1c:c3:ab:fa:ba:b8` — ESP32 WROOM (Home / Extruder ToF)

- **Hardware ID source:** Factory eFuse MAC (`ESP.getEfuseMac()` / `WiFi.macAddress()`), confirmed via `esptool`.
- **USB-to-UART bridge:** Silicon Labs CP210x (`VID:PID 10c4:ea60`).
- **Active firmware:** `ESP32_dev/timeofflightwebhook2` (VL53L1X Pololu sensor, speaker/LED feedback, HTTPS batch POST).
- **Frontend:** https://wsl-home.99821895.xyz/processcontrol/boxmeasure
- **Webhook endpoint:** `https://wsl-home.99821895.xyz/processcontrol/api/box/ingest` (Axis X / Width)
- **Notes:** Verified on 2026-12-26 via WSL2 `usbipd-win` USB flash, `pyserial` serial boot log, mDNS OTA auto-discovery, backend JSON batch logs, and live frontend UI.

### `14:b5:cd:11:72:b3` — Arduino Uno Q (`uno1`)

- **Hardware ID source:** Onboard Wi-Fi (`wlan0`, WCBN3536A) MAC address, confirmed via `ssh uno1 ip link`.
- **Architecture:** Dual-processor — Qualcomm `QRB2210` Linux MPU + `STM32U585` Zephyr MCU (`arduino:zephyr:unoq`).
- **Companion repo:** [`../uno1/arduinoq-projects`](../../uno1/arduinoq-projects/) (`https://github.com/kanine/arduinoq-projects`).
- **Board software (as of 2026-12-27):** App Lab `0.13.0`, `arduino-app-cli` `0.15.0` (daemon `0.8.3`), `arduino-cli` `1.6.0`, `arduino:zephyr` `0.90.0`.
- **Deploy workflow:** `./scripts/sync_to_uno1.sh <app>` + `ssh uno1 arduino-app-cli app restart "/home/arduino/ArduinoApps/<app>"`.
- **Active app:** `timeofflightwebhook2` (VL53L1X Pololu sensor on `Wire1` Qwiic, `Arduino_RouterBridge` `0.4.4` / `Arduino_RPClite` `0.4.0`, HTTPS batch POST to `https://wsl-home.99821895.xyz/processcontrol/api/box/ingest`, host `uno1-tof`, Axis Y / Depth).
- **Frontend:** https://wsl-home.99821895.xyz/processcontrol/boxmeasure
- **Notes:** Updated on 2026-12-27 after ~9 months offline (reclaimed ~2.55 GB of old on-board dev tooling on `/home/arduino`: now 22% / 2.7 GB free, plus 2.2 GB free on `/`; all 19 user apps preserved on `/home/arduino/ArduinoApps/`); end-to-end verified on `KPASUSWIFI` via SSH `arduino-app-cli` compile/SWD flash + live Web UI toggle (`copy-of-blink-led-with-ui`), confirmed untethered boot on USB power bank (`31.5s`), and verified end-to-end VL53L1X ToF ranging + HTTPS batch delivery (`timeofflightwebhook2`, HTTP `201 ok`, 50 readings / ~10s).
