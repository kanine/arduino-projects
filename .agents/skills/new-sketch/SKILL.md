---
name: new-sketch
description: >-
  Scaffold a new self-contained Arduino sketch using bash/new_sketch.sh.
  Use when the user asks to create, start, or scaffold a new ESP32 or Mega 2560 sketch.
---

# Create a New Sketch

Scaffold a new self-contained sketch folder with the standard layout, optional OTA boilerplate, and an ATN-IO v3 wiring doc stub.

## Steps

1. **Gather required parameters** (ask the user if any are missing):
   - Sketch name (lowercase, no spaces; hyphens allowed)
   - Target board: `esp32` or `mega`
   - For `esp32`: whether to include `ota_core.h` (`--ota` or `--no-ota`)
   - For `mega`: optional category subfolder under `Mega_2560/` (e.g. `4digits`)
2. **Run the non-interactive scaffold script**:
   ```bash
   # ESP32 with OTA
   bash bash/new_sketch.sh --name <name> --board esp32 --ota

   # ESP32 without OTA
   bash bash/new_sketch.sh --name <name> --board esp32 --no-ota

   # Mega 2560 (with optional category)
   bash bash/new_sketch.sh --name <name> --board mega --category <category>
   ```
3. **Follow-up files**:
   - Populate `<sketch_dir>/docs/wiring.md` using the `wiring-doc` skill as soon as pin assignments are known.
   - If the sketch uses `http_core.h`, copy it from `ESP32_dev/httpcore/http_core.h` (check `docs/developer/handoff.md` for any pending header sync notes).
   - Add the new sketch to the table in `README.md` (and `AGENTS.md` structure list if notable).
4. **Validation**:
   - Run a compile-only check (`verify-sketch` skill) to confirm the scaffolded sketch compiles cleanly.
   - Confirm `secrets.h` (if created) is ignored by git (`git status`).
