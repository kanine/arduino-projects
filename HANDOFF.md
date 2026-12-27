# Developer Handoff — Agentic Modernization & Repo Cleanup

> Started: 2026-12-21  
> Context: Modernization pass after returning to `arduino-projects` (last commit `d7f1dbd`).

---

## Completed in Phase 1 (Agentic Config)

- Consolidated `CLAUDE.md` and `.github/copilot-instructions.md` into a single root `AGENTS.md`.
- Removed repo-local git workflow skills (`pushit`, `journalit`) from `.agents/skills/` — these are now maintained centrally in `~/projects/core-skills`.
- Added domain-specific Arduino skills under `.agents/skills/`:
  - `verify-sketch` (compile-verify & gated deploy via `bash/deploy.sh`)
  - `new-sketch` (scaffolding via `bash/new_sketch.sh`)
  - `wiring-doc` (ATN-IO v3 authoring/validation referencing `docs/wiring-notation.md`)
- Untracked `.claude/settings.local.json` from git and added `.claude/*.local.json` to `.gitignore`.

---

## Deferred: Lifecycle Hooks (`.agents/hooks.json`)

Not implemented yet — revisit once the new `AGENTS.md` + skills workflow settles in.

### Candidate hooks to implement

1. **Secrets commit guard (`PreToolUse` on `run_command`)**
   - Inspect git staging/commit commands (`git add`, `git commit`) and return `{"decision": "deny", "reason": "..."}` if `secrets.h` or `bash/.env` would be staged or committed.
   - Replaces prompt-only secret-safety reminders with a deterministic check.

2. **Live hardware flash confirmation gate (`PreToolUse` on `run_command`)**
   - Match `bash/deploy.sh` or `arduino-cli upload` when `--no-upload` is **not** present.
   - Return `{"decision": "ask", "reason": "Live OTA/USB firmware upload requested."}` so an agent can freely run compile-only checks without ever flashing a board unexpectedly.

3. **Compile-check reminder (`PostToolUse` on `edit_file` / `write_file`)**
   - Optional: when `.ino` or `.h` files are modified, remind or trigger a compile verification step before finishing the turn.

*Reference:* Antigravity `hooks.json` schema lives in the `agy-customizations` skill (`docs/hooks.md`). All hook stdin/stdout payloads use camelCase JSON.

---

## Completed in Phase 2 (Code, Docs & Tooling Cleanup)

- Updated `README.md` with all 5 newer ESP32 sketches (`httpcore`, `httpbasic`, `timeofflightbasic`, `timeofflightwebhook2`, `touch-sensor`), Pololu + Adafruit `VL53L1X` library instructions, and `sonic-mm-display` tested status.
- Reconciled `http_core.h` drift by backporting `httpLastBody` into `ESP32_dev/httpcore/http_core.h` and `ESP32_dev/httpbasic/http_core.h`.
- Added missing ATN-IO v3 `docs/wiring.md` files for `otacore`, `sketch_mar20a`, `wifitester`, and `counter-0-9`; standardized Mega wiring filenames to `docs/wiring.md` and renamed `counter-00-99/docs/readme.me` to `README.md`.
- Updated `bash/deploy.sh` to auto-add `/home/kanine/arduino-local/bin` to `PATH`.
- Updated `bash/watch_tof_test_mode.sh` to read `TOF_LOGS_DIR` and `ESP32_FQBN` from `bash/.env` (documented in `bash/.env.example`).
- Added `bash/check_all.sh` to compile-verify all ESP32 and Mega 2560 sketches, and installed the `arduino:avr` core locally.

---

## Completed in Phase 3 (2026-12-26 — OTA, TLS Resilience & Workflow Docs)

- Moved handoff doc from `docs/developer/handoff.md` to root `HANDOFF.md`.
- Hardened `bash/deploy.sh` for ESP32 OTA: added `--discovery-timeout 10s` (`ESP32_OTA_DISCOVERY_TIMEOUT`), automatic mDNS fallback (`arduino-cli board list` → `esp32-ota.local`) when `ESP32_OTA_PORT` is unset/stale after DHCP changes, and automatic `serial` protocol selection when `--port /dev/...` or `COMx` is passed; updated `bash/.env.example`.
- Fixed `timeofflightwebhook2` TLS failure after Caddy ACME renewed with ZeroSSL: bundled `ISRG Root X1` + `USERTrust ECC/RSA` roots in `secrets.h` (verified live HTTP 202 webhook delivery), fixed the triple-flash off-by-one (`ledFlashesRemaining = 3`) in `timeofflightwebhook2.ino`, and documented multi-root CA pinning in `secrets.h.example` and `ESP32_dev/httpcore/http_core.h`.
- Updated `README.md` with the Windows + WSL2 tooling split (Arduino IDE 2 vs `arduino-cli` / `deploy.sh` vs `usbipd-win` vs Uno Q App Lab) and HTTPS multi-CA pinning notes.
- Captured MCP / agentic embedded tooling research (`mcp-arduino-server`, `platformio-mcp`, `wokwi-cli mcp`, `usbipd-win` HIL, device-side ESP32 MCP) in `docs/developer/agentic-embedded-tooling.md`.

---

## Completed in Phase 4 (2026-12-26 — WSL2 USB HIL, `otablink` & ToF End-to-End Verification)

- Installed `usbipd-win` on Windows and attached the ESP32-WROOM (`Silicon Labs CP210x`, `COM7`) into WSL2 as `/dev/ttyUSB0`; added `kanine` to `dialout` for non-root serial access.
- Verified full closed-loop **USB flash → `pyserial` serial boot log → wireless OTA flash** on `otablink`, fixed the stale header comment in `ESP32_dev/otablink/otablink.ino`, and completed `ESP32_dev/otablink/docs/wiring.md` in ATN-IO v3 format.
- Cleared `ESP32_OTA_PORT=` in local `bash/.env` so `bash/deploy.sh` uses clean mDNS auto-discovery without stale DHCP IP warnings.
- Flashed `timeofflightwebhook2` back onto the ESP32-WROOM via OTA auto-discovery and confirmed end-to-end telemetry: serial boot + NTP sync + VL53L1X init, backend JSON batch logs (`/home/kanine/ourSites/processcontrol/logs/json/extruder-*.json`, `success: True`, 50 readings), and live frontend rendering at `https://wsl-home.99821895.xyz/processcontrol/extrudermonitor`.
- Updated `docs/developer/agentic-embedded-tooling.md` with verified WSL2 `usbipd-win` + `dialout` + `pyserial` findings (`Device busy` when Arduino IDE 2 holds `COMx`, `arduino-cli monitor` ignoring `SIGTERM` in non-interactive shells, and `cp210x` DTR/RTS reset on port open).

---

## Completed in Phase 5 (2026-12-27 — Toolchain Upgrade, Companion Uno Q Repo Alignment & `uno1` Bringup)

- Upgraded all WSL2 `arduino-cli` cores to latest: `arduino:avr` (`1.8.7` → `1.8.8`), `arduino:zephyr` (`0.53.1` → `1.1.0`), and `esp32:esp32` (`3.3.7` → `4.0.0`).
- Verified all 15 sketches in `arduino-projects` (`ESP32_dev/` + `Mega_2560/`) compile cleanly on the upgraded cores via `bash/check_all.sh` (`15 passed, 0 failed`).
- Cross-linked `arduino-projects` and the companion Arduino Uno Q repo (`../uno1/arduinoq-projects`, `https://github.com/kanine/arduinoq-projects`) in both `README.md` files and `AGENTS.md`.
- Modernized `arduinoq-projects` agent configuration to match this repo: consolidated `CLAUDE.md`, `GEMINI.md`, and `.github/copilot-instructions.md` into a single root `AGENTS.md`, and symlinked `.claude/skills -> ../.agents/skills`.
- Completed Arduino App Lab (`0.13.0`) + `uno1` board update (`arduino-app-cli` `0.15.0`, `arduino-cli` `1.6.0`, `arduino:zephyr` `0.90.0`, fresh `0.14.1` App Bricks Docker images; 2.0 GB free on `/`).
- Registered `uno1` (`14:b5:cd:11:72:b3`, `192.168.1.241`, `KPASUSWIFI`) in `docs/register.md` and verified full end-to-end operation with `copy-of-blink-led-with-ui` (SSH `arduino-app-cli` compile + OpenOCD SWD flash + Docker container + live browser UI LED toggle at `http://192.168.1.241:7000`).
- Brought up `arduinoq-projects/timeofflightwebhook2` end-to-end on `uno1`: cleaned up `sketch/sketch.yaml` for `arduino:zephyr >0.54.1` (dropped legacy `Arduino_RouterBridge` / `Arduino_RPClite (0.2.0)` pins so it compiles cleanly against bundled `Arduino_RouterBridge@0.4.4` + `Arduino_RPClite@0.4.0` + `VL53L1X@1.3.1`), synced via `sync_to_uno1.sh`, restarted on `uno1`, and verified live VL53L1X `Wire1` Qwiic ranging (`~81–82 mm`, `range_status: 0`) + HTTPS batch POSTs (`201 ok`, 50 readings / ~10s) landing in `/home/kanine/ourSites/processcontrol/logs/json/request-*.json`.

---

## Completed in Phase 6 (2026-12-27 — `filamentmonitor` Parity, Interactive Settings UX & Multi-ToF Box Dimensioner)

- Added a normalized `sensor_config` change guard in `arduinoq-projects/timeofflightwebhook2/python/main.py` (`c184e07`) so `uno1` no longer restarts VL53L1X continuous ranging on identical server config echoes.
- Upgraded `processcontrol` `filamentmonitor` to full `extrudermonitor` parity (`6b3b2b7`): migration `007_tof_batch_summary.sql`, `median()` + OLS linear regression + stall detection + `predicted_empty_at`, rotating `logs/json/tof-*.json` logs, Capture Window (s) UX, and a shared split-pane interactive Settings visualizer (`public/js/settings-visualizer.js`) with dynamic focus highlighting across Spool, Timing, and 16×16 SPAD ROI views.
- Built and verified the multi-sensor **Box Dimensioner** web app at `https://wsl-home.99821895.xyz/processcontrol/boxmeasure` (`6b3b2b7`, `a2c97d6`):
  - Unified `POST /api/box/ingest` endpoint (zero firmware schema changes; `range_status == 0` median + IQR stability), migrations `008_box_measure_tables.sql` & `009_box_calibrations.sql`.
  - Live top-down CAD blueprint SVG, `partial` / Axis Missed alignment alert banner, 1-click **Zero / Tare (L-Wall)**, capture log + CSV export, and 4-step **Guided 3-Box OLS Calibration (Small → Medium → Large)** wizard with per-axis scatter plots and residuals.
  - Pointed both `esp32-ota` (`192.168.1.41`, Axis X / Width) and `uno1-tof` (`192.168.1.241`, Axis Y / Depth) to `/api/box/ingest` and verified live bench accuracy off an empty L-wall tare: Corn Flakes (`320 × 220 mm`) measured `322.0 × 217.5 mm` (`+2.0 / -2.5 mm`).
- Ordered a `TOF400C-VL53L1X` test module for **Axis Z (Height)** on a spare ESP32 and installed the **CAD and Simulation** plugin for designing parametric 3D-printable mounts/enclosures.

---

## Completed in Phase 7 (2026-12-27 — 3D-Printed Box Dimensioner Core 2-Axis Rig CAD)

- Provisioned the local zero-sudo open-source **Build123d (`0.12.0`) + OpenCASCADE (`7.9.3`)** CAD kernel via the CAD & Simulation plugin.
- Designed, DFM-verified (`gemcad_check_step`, `process="fdm"`), visually inspected, and exported the core 2-axis metrology rig for the **Bambu Lab P1S (`256×256 mm` bed)** under `cad/boxmeasure_rig/` (`scripts/`, `step/`, `stl/`), and staged copies to `D:\MyFiles\MakerFiles\3D Printing\Keith\MeasureBox`:
  - **Modular 90° L-Corner Datum Backstop** (`l_corner_datum_hub.stl`, `190×190×65 mm` + dovetail-keyed `datum_extension_wall_160mm.stl`, `169.8×30×65 mm`): `6 mm` walls with rear 45° gussets, `2.5 mm` inner apex corner relief, M4 baseboard holes, and 100% flat undersides for Boxsweden non-slip liner mat.
  - **Adafruit `#3967` VL53L1X Sensor Pod** (`vl53l1x_sensor_pod.stl`, `68×46×56 mm`, pre-oriented **front-face-down** for support-free P1S printing — `0.27%` overhang): `Z = 28.0 mm` optical axis, inward-tapering `15×13 → 11×9 mm` optical window, vertical M2.5 bolt-through standoffs (`20.32 × 12.70 mm` pitch), 45°-ramped rear cable retention saddle, 100% flat underside, and 3-point M4 baseboard triangle (`(0, -20)` + `(±16.5, -44)` inside rear bay).
  - **ESP32-WROOM Enclosure** (`esp32_enclosure_base.stl` + `esp32_enclosure_lid.stl`): `10 mm` under-board Dupont/header clearance, USB-C + rear 4-wire sensor cutouts, external M3 mounting ears, and `3.0 mm` ventilated M3 lid (`1.5 mm` web under counterbores).

---

## Next Session Focus

1. **Box Dimensioner — P1S Test Print, Fit-Check & Axis Z (`TOF400C`) Integration (Priority):**
   - Print the core 2-axis rig on the **Bambu Lab P1S** (`0.20 mm` layers, `3–4` walls, zero supports; flip `esp32_enclosure_lid.stl` 180°), fit-check Adafruit `#3967` + ESP32-WROOM + dovetail joint, add Boxsweden non-slip liner mat underneath, and run a 3-Box OLS calibration on the rigid rig.
   - Once the `TOF400C-VL53L1X` arrives, design the overhead Z-axis arm/mount (matching `cad/boxmeasure_rig/`), wire `TOF400C` to a spare ESP32 (`VIN/GND/GPIO21/GPIO22`), flash `ESP32_dev/timeofflightwebhook2` with a unique `OTA_HOSTNAME` (e.g. `esp32-z`), assign it to **Axis Z** in `/boxmeasure`, and verify full 3D `W × D × H` + volume.
   - *(Small tooling follow-up)* Fix `bash/deploy.sh` OTA auto-discovery so `esp32-ota.local` is resolved before `arduino-cli board list` (preventing `uno1` from being picked as the first network port).
2. **Modern Tooling Setup & Dev Environment Cookbook:**
   - Evaluate/install `mcp-arduino-server` and `wokwi-cli` (and write a reusable setup cookbook for other dev environments — see `docs/developer/agentic-embedded-tooling.md`).
3. **Lifecycle Hooks (`.agents/hooks.json`)** — see deferred section above.
4. **GitHub Actions CI (optional)** — run `bash/check_all.sh` on push/PR if remote CI verification is desired.
