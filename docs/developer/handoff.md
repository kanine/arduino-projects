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

## Next Up: Project Code, Docs & Tooling Backlog

Items identified during the full repo review that have not been changed yet:

1. **Documentation sync (`README.md`)**
   - Add the 5 missing ESP32 sketches (`httpcore`, `httpbasic`, `timeofflightbasic`, `timeofflightwebhook2`, `touch-sensor`).
   - Update VL53L1X library setup instructions from `Adafruit VL53L1X` to Pololu `VL53L1X` (matching `timeofflightwebhook2`).
   - Mark `Mega_2560/4digits/sonic-mm-display` as tested (`✅` — `tested.ok` is present).

2. **Reconcile `http_core.h` header drift**
   - `ESP32_dev/timeofflightbasic/http_core.h` and `ESP32_dev/timeofflightwebhook2/http_core.h` added `httpLastBody`.
   - Backport `httpLastBody` into the canonical `ESP32_dev/httpcore/http_core.h` (and `httpbasic/http_core.h`) so all copies match.

3. **Wiring doc & filename cleanup**
   - Add missing `docs/wiring.md` for `ESP32_dev/otacore`, `ESP32_dev/sketch_mar20a`, `ESP32_dev/wifitester`, and `Mega_2560/4digits/counter-0-9`.
   - Standardize Mega wiring filenames (`wiring-sonic.md`, `wiring-sonic-light.md` → `docs/wiring.md`) and rename `Mega_2560/4digits/counter-00-99/docs/readme.me` → `README.md`.

4. **CLI & script improvements**
   - `bash/deploy.sh`: auto-append `/home/kanine/arduino-local/bin` to `PATH` when `arduino-cli` isn't found (matching `bash/watch_tof_test_mode.sh`).
   - `bash/watch_tof_test_mode.sh`: read `LOGS_DIR` default from `bash/.env` instead of hardcoding `/home/kanine/ourSites/processcontrol/logs/json`.
   - Install `arduino:avr` core via `arduino-cli core install arduino:avr` so Mega 2560 sketches can compile via CLI.
   - Add a `bash/check_all.sh` (and optionally a GitHub Actions workflow) to compile-verify all sketches.
   - Decide whether `UnoQ/` support should be wired into `bash/deploy.sh` and `bash/new_sketch.sh` or deferred until the first Uno Q sketch is created.
