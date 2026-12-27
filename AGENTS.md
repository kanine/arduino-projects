# AGENTS.md

Guidance for AI coding agents working in this Arduino monorepo.

## Repository Architecture

This is a monorepo of **self-contained Arduino sketches**. Each subfolder under a board-family directory is an independent project:

- **Do not** import, share, or cross-reference files between sibling sketch folders.
- Reusable headers (`ota_core.h`, `http_core.h`) are copied into each sketch folder that needs them rather than referenced via relative paths.
- Keep sketch logic lean ("sense, batch, ship" — see `docs/sketch-design-philosophy.md`).

```text
arduino-projects/
  ESP32_dev/                  # ESP32 WROOM sketches (esp32:esp32:esp32, OTA capable)
    otacore/                  # Canonical ota_core.h + reference sketch
    httpcore/                 # Canonical http_core.h + reference sketch
    otabasic/                 # Minimal WiFi + OTA recovery sketch
    otablink/                 # OTA bringup + LED blink
    httpbasic/                # Basic HTTPS POST sketch
    timeofflightbasic/        # VL53L1X basic sensor sketch
    timeofflightwebhook2/     # VL53L1X Pololu runtime + webhook + speaker/LED feedback
    touch-sensor/             # Capacitive touch sensor sketch
    wifitester/               # WiFi + NTP + HTTP/HTTPS endpoint tester
    sketch_mar20a/            # Minimal serial hello-world
  Mega_2560/                  # Arduino Mega 2560 sketches (arduino:avr:mega, USB only)
    4digits/
      counter-0-9/
      counter-00-99/          # tested.ok
      sonic-mm-display/       # tested.ok
      sonic-mm-detect/        # tested.ok
      sonic-mm-detect-light/  # wip.notok
  bash/                       # CLI deploy, scaffold, IDE sync, and log-watch scripts
  docs/                       # Wiring spec, device register (register.md), design philosophy, PRDs, journals
```

Status markers inside sketch folders: `tested.ok` = verified on hardware; `wip.notok` = work in progress, may not function.

## Board-Specific Context

Determine the active board from the parent folder of the `.ino` file being edited. If ambiguous, ask for the target `.ino` path before making architecture-specific suggestions.

- **`ESP32_dev/`**: ESP32 WROOM, **3.3V logic**, `esp32:esp32:esp32` core, **115200** serial baud. Do not assume AVR APIs are available. Respect input-only and boot-strapping pin constraints.
- **`Mega_2560/`**: AVR ATmega2560, **5V logic**, `arduino:avr:mega` core, **19200** serial baud. Confirmed pin conventions in `4digits/` projects: shift register on D8/D9/D10, digit select D2–D5, sensor inputs D6/D7, onboard LED D13.
- **Arduino Uno Q (sibling repo):** Dual-processor Uno Q App Lab projects (`arduino:zephyr` MCU + Linux MPU Python/Web UI) live in the companion repository `../uno1/arduinoq-projects` (`https://github.com/kanine/arduinoq-projects`), not inside this repo.

## Building, Verifying, and Uploading

Use `bash/deploy.sh` (wraps `arduino-cli`; config lives in gitignored `bash/.env`, template in `bash/.env.example`):

```bash
bash bash/deploy.sh <sketch_name> --no-sync --no-upload  # compile-only verification
bash bash/deploy.sh <sketch_name> --no-sync              # compile + upload
bash bash/deploy.sh <sketch_name>                        # IDE sync + compile + upload
bash bash/deploy.sh <sketch_name> --port <ip_or_tty>     # override upload target
bash bash/check_all.sh [all|esp32|mega]                  # compile-verify all sketches
```

`bash/deploy.sh` and `bash/check_all.sh` automatically add `/home/kanine/arduino-local/bin` to `PATH` when `arduino-cli` is not already on `PATH`.

- Always compile-verify (`--no-sync --no-upload`) after editing any `.ino` or `.h` file.
- Do **not** run a live hardware upload (OTA or USB) unless the user explicitly asks to flash/deploy.
- For Arduino IDE 2 sync: `bash bash/sync_to_ide.sh <sketch_name>`.

## Creating a New Sketch

Use the non-interactive form of `bash/new_sketch.sh` once name, board (`esp32` / `mega`), and OTA choice are known (see the `new-sketch` skill for the full procedure):

```bash
bash bash/new_sketch.sh --name <name> --board esp32 --ota
bash bash/new_sketch.sh --name <name> --board esp32 --no-ota
bash bash/new_sketch.sh --name <name> --board mega --category <cat>
```

## Reusable Modules

- **`ota_core.h`** (`ESP32_dev/otacore/ota_core.h`): Header-only WiFi + ArduinoOTA module. Optional `#define`s before `#include "ota_core.h"`: `OTA_LED_PIN`, `OTA_WIFI_TIMEOUT_MS` (`15000`), `OTA_RECONNECT_MS` (`5000`). Reads `WIFI_SSID`, `WIFI_PASSWORD`, `OTA_HOSTNAME`, and optional `OTA_PASSWORD` from gitignored `secrets.h`.
- **`http_core.h`** (`ESP32_dev/httpcore/http_core.h`): Header-only HTTPS POST helper for JSON webhook delivery.

## Coding Standards

- Prefer `millis()`-based scheduling and state machines; avoid `delay()` in normal control flow (`delayMicroseconds()` for tight hardware pulses like HC-SR04 `TRIG` is fine).
- Minimize dynamic memory allocation; prefer `const` / `constexpr` for configuration values.
- Use 2-space indentation.
- Organize `.ino` files with `// ── Section ──` banner comments, placing user-tunable settings at the top under `// ── User parameters` (or in `config.h` for larger sketches).
- Keep ISRs minimal and safe.
- Never commit `secrets.h` or `bash/.env`.

## Wiring Documentation (ATN-IO v3)

- Every sketch must have a `docs/wiring.md` in **ATN-IO v3** format (full spec: `docs/wiring-notation.md`; use the `wiring-doc` skill when authoring or updating wiring files).
- Before modifying a sketch's code or pin assignments, read its `docs/wiring.md` first for electrical context and pin constraints.

## Skills

- Repo-specific Arduino skills live in `.agents/skills/` (`verify-sketch`, `new-sketch`, `wiring-doc`), with `.claude/skills -> ../.agents/skills` symlinked for Claude Code discovery.
- Shared git/workflow skills and prompts (e.g., `prompts` / `$prompts journalit`) are maintained outside this repo in `~/projects/core-skills`.
