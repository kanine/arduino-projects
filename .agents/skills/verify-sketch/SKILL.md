---
name: verify-sketch
description: >-
  Compile-verify or deploy an Arduino sketch using bash/deploy.sh and arduino-cli.
  Use when checking that an ESP32 or Mega 2560 sketch compiles after edits, or when
  the user asks to build, verify, or upload firmware to a board.
---

# Verify or Deploy a Sketch

Use `bash/deploy.sh` to compile-verify sketches and (only when explicitly requested) upload them to hardware.

## Steps

1. **Check prerequisites for ESP32 sketches**:
   - Confirm `secrets.h` exists in the sketch folder if the sketch includes `secrets.h` or `ota_core.h`. If missing, do not invent credentials — tell the user to copy `secrets.h.example` to `secrets.h`.
2. **Run a compile-only check first**:
   ```bash
   bash bash/deploy.sh <sketch_name> --no-sync --no-upload
   ```
   - `deploy.sh` automatically adds `/home/kanine/arduino-local/bin` to `PATH` if needed and infers the board family (`ESP32_dev/*` → `esp32:esp32:esp32`, `Mega_2560/*` → `arduino:avr:mega`).
   - To compile-verify the entire repo (or one board family), run `bash bash/check_all.sh [all|esp32|mega]`.
   - If compilation fails due to a missing core or library, report the exact core/library needed (check with `PATH="$PATH:/home/kanine/arduino-local/bin" arduino-cli core list` / `lib list`).
3. **Upload only when explicitly requested by the user**:
   - Confirm the target sketch and port/IP (from `bash/.env` or `--port <ip_or_tty>`).
   - Run:
     ```bash
     bash bash/deploy.sh <sketch_name> --no-sync
     ```
     (omit `--no-sync` if the user also wants the sketch synced to Arduino IDE 2).
4. **Validation**:
   - Confirm exit code `0` and report flash/RAM usage summary from `arduino-cli` output (and upload confirmation if flashed).
