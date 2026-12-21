---
name: wiring-doc
description: >-
  Create, update, or audit a sketch's docs/wiring.md file in ATN-IO v3 format.
  Use when documenting hardware connections, changing pin assignments, or checking
  a sketch's wiring documentation against the repo standard.
---

# Author or Update ATN-IO v3 Wiring Documentation

Every sketch in this monorepo documents its circuit in `<sketch_dir>/docs/wiring.md` using **ATN-IO v3** notation.

## Steps

1. **Load the full specification**:
   - Read `docs/wiring-notation.md` before writing or validating a wiring file so all section names, terminal conventions, and rules are exact.
2. **Read the sketch code**:
   - Inspect the sketch's `.ino` and `config.h` (if present) to extract every GPIO pin, logic voltage, peripheral, and active-high/low behavior.
   - Flag any board-specific pin hazards (e.g., ESP32 input-only pins GPIO 34–39, strapping pins GPIO 0/2/12/15, or 5V/3.3V level mismatch).
3. **Write `<sketch_dir>/docs/wiring.md`** with sections in required order:
   ```text
   ATN-IO v3
   Project: <short description>

   [BOARD]      -- required: TYPE, LOGIC
   [INPUTS]     -- optional: SIGNAL_NAME -> PIN (logical mapping only)
   [OUTPUTS]    -- optional: SIGNAL_NAME -> PIN (logical mapping only)
   [COMPONENTS] -- recommended: REF = DESCRIPTION
   [WIRING]     -- required: full electrical paths using -> chains
   [POWER]      -- optional: non-standard rails
   [NOTES]      -- optional: free-form
   ```
4. **Validate before finishing**:
   - `[INPUTS]` and `[OUTPUTS]` contain logical mappings only (no resistors or power rails).
   - Every current path in `[WIRING]` terminates at `GND` or a named power rail.
   - Every component `REF` used in `[WIRING]` is declared in `[COMPONENTS]`.
   - IC enable/OE/reset pins are explicitly wired, never left floating.
   - ICs use `.PIN<n>`; discrete components use named terminals (`.A`, `.K`, `.VCC`, `.GND`).
   - Pin numbers match the `.ino` / `config.h` definitions verbatim.
