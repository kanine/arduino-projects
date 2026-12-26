# Agentic Tooling & MCP Reference for Embedded Development

> Captured: 2026-12-26  
> Scope: Practical reference for modern agentic Arduino / ESP32 workflows (MCP servers, headless simulation, and hardware-in-the-loop debugging) and how they apply to `arduino-projects`.

---

## Why Closed-Loop Tooling Matters

Early agentic coding for microcontrollers stopped at code generation + manual copy-paste into an IDE. Modern embedded agent workflows close the loop:

```text
Edit sketch → Compile (arduino-cli / PlatformIO) → Simulate (Wokwi) or Flash (OTA / USB) → Read Serial / Telemetry → Fix & Repeat
```

This repo already covers the first two stages well (`AGENTS.md`, `.agents/skills/`, `bash/deploy.sh`, `bash/check_all.sh`, `ota_core.h`, and ATN-IO v3 `docs/wiring.md`). The main remaining gap is **direct serial log inspection and headless simulation** from inside WSL2.

---

## 1. Host-Side MCP Servers (Build, Flash, Serial Monitor)

Host-side MCP servers wrap CLI toolchains so coding agents can invoke build/board/serial actions as structured tools instead of ad-hoc shell commands:

| Tool | Toolchain | Key Capabilities |
|---|---|---|
| **`mcp-arduino-server`** | `arduino-cli` | Sketch creation, library search/install, board detection, compile/verify, upload, and non-blocking `serial_monitor_start` / `serial_monitor_read` |
| **`platformio-mcp`** | PlatformIO (`pio`) | `init_project`, `build_project`, `upload_firmware`, `pio device monitor` |

Example MCP configuration snippet (for clients using `mcpServers`):

```json
{
  "mcpServers": {
    "arduino": {
      "command": "mcp-arduino-server"
    }
  }
}
```

**Fit for this repo:** Since this repo is standardized on `arduino-cli` and `bash/deploy.sh`, `mcp-arduino-server` is the closest fit — primarily for **non-blocking serial monitor access** once USB passthrough is enabled.

---

## 2. Headless Hardware Simulation (`wokwi-cli` + MCP)

**Wokwi CLI** (`wokwi-cli`) lets an agent take a compiled `arduino-cli` binary and run it in a virtual ESP32 or AVR Mega circuit without physical hardware:

- Uses `wokwi.toml` (points to the compiled firmware `.bin`/`.elf`) and `diagram.json` (virtual board, LEDs, sensors, wiring).
- Supports a built-in MCP server mode:

```json
{
  "mcpServers": {
    "wokwi": {
      "command": "wokwi-cli",
      "args": ["mcp"],
      "env": {
        "WOKWI_CLI_TOKEN": "YOUR_WOKWI_CLI_TOKEN"
      }
    }
  }
}
```

**Fit for this repo:** High value for testing non-network logic without plugging in boards — e.g. LED blink state machines (like the triple-flash off-by-one in `timeofflightwebhook2`), batching/buffer logic, and Mega 2560 4-digit 7-segment display sketches — and runnable in CI alongside `bash/check_all.sh`.

---

## 3. Hardware-in-the-Loop (HIL) & WSL2 USB Serial Access

On **Windows + WSL2**, USB-to-serial devices (`COMx`) attach to Windows by default, which is why Arduino IDE 2 on Windows can see them while WSL2 `/dev/ttyUSB0` cannot.

### Enabling Direct WSL2 Serial Access (`usbipd-win`)

From an elevated Windows PowerShell:

```powershell
winget install --exact dorssel.usbipd-win
# Open a new elevated PowerShell, then:
usbipd list
usbipd bind --busid <BUSID>        # one-time per USB device
usbipd attach --wsl --busid <BUSID>
```

> **Note:** Close Arduino IDE 2 (or any Windows serial terminal) before `usbipd attach`, otherwise Windows holds the COM port and `attach` fails with `Device busy`. Avoid `usbipd bind --force` as a workaround: it keeps the board unavailable to Windows even when it is not attached to WSL. If you have already used it, run `usbipd unbind --busid <BUSID>` to give the board back to Windows, then `bind` again without `--force`.

In WSL2, grant your user permission to open `/dev/ttyUSB0` without `sudo`:

```bash
sudo usermod -aG dialout "$USER"
# For the current session (before restarting WSL2):
sudo chmod a+rw /dev/ttyUSB0
```

Once attached, the board appears as `/dev/ttyUSB0` (or `/dev/ttyACM0`) inside WSL2, allowing:
- Interactive monitoring via `arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200`.
- Non-blocking timed serial capture from scripts/agents via Python `pyserial` (note: `arduino-cli monitor` ignores `SIGTERM` in non-interactive shells, so `pyserial` is preferred for automated boot-log capture; opening `/dev/ttyUSB0` via `cp210x` also toggles DTR/RTS and resets the ESP32, which is useful for capturing clean boot logs).
- Direct USB flashing via `bash bash/deploy.sh <sketch> --no-sync --port /dev/ttyUSB0`.
- Closed-loop HIL debugging (flash → read serial boot/runtime output → verify webhook logs in `/home/kanine/ourSites/processcontrol/logs/json/`).

### Safety Gate Recommendation

When pairing live hardware flashing with agentic workflows, keep a deterministic confirmation gate (`PreToolUse` hook in `.agents/hooks.json` — see `HANDOFF.md`) so compile-only checks run freely while live OTA/USB uploads always require explicit approval.

---

## 4. Device-Side MCP on ESP32 (`ESP32-MCP`, `mcpesp`)

Lightweight C++ libraries allow an ESP32 on Wi-Fi to expose its own GPIOs, I²C sensors, or actuators directly as **MCP tools** over HTTP/WebSockets:

- Designed for constrained MCUs (minimal/zero heap allocation on hot paths).
- Useful if a future project wants an AI agent to query live sensor state or trigger outputs directly over the LAN without an intermediate web backend.
- **Fit for this repo:** Not needed for existing "sense, batch, ship" webhook sketches (which intentionally keep firmware lean per `docs/sketch-design-philosophy.md`), but worth keeping in mind for interactive test-bench or diagnostic sketches.

---

## Recommended Next Steps for `arduino-projects`

1. **Immediate (no new dependencies):** Keep using `bash/deploy.sh` (with `--discovery-timeout 10s` and mDNS auto-discovery) for ESP32 OTA + Arduino IDE 2 on Windows for occasional USB bringup.
2. **Next upgrade for agent debugging:** Install `usbipd-win` on Windows so WSL2 agents can read `/dev/ttyUSB0` directly when troubleshooting boot/Wi-Fi issues.
3. **Optional automated testing:** Add `wokwi-cli` (`wokwi.toml` + `diagram.json`) to 1–2 representative sketches (`timeofflightwebhook2` or `sonic-mm-display`) to validate headless simulation before rolling it out further.
4. **Safety hooks:** Implement `.agents/hooks.json` (secrets commit guard + live hardware flash gate) as tracked in `HANDOFF.md`.
