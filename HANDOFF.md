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

## Remaining Open Items

1. **Next Session — Modern Tooling Setup & Dev Environment Cookbook:** Install/configure modern embedded agentic tooling (e.g., `usbipd-win`, `mcp-arduino-server`, `wokwi-cli`) and write a reusable setup cookbook for setting up other dev environments (see `docs/developer/agentic-embedded-tooling.md`).
2. **Lifecycle Hooks (`.agents/hooks.json`)** — see deferred section above.
3. **Uno Q (`UnoQ/`) support** — decide whether to wire `UnoQ/` (`arduino:zephyr`) into `bash/deploy.sh` and `bash/new_sketch.sh` once the first Uno Q sketch is created.
4. **GitHub Actions CI (optional)** — run `bash/check_all.sh` on push/PR if remote CI verification is desired.
