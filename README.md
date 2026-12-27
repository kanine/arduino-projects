# Arduino Projects Monorepo

A collection of self-contained Arduino sketches for **ESP32** and **Arduino Mega 2560**, with a focus on clean code patterns, wireless OTA firmware updates, and a reproducible CLI-based deploy workflow.

> All projects are works in progress. A `tested.ok` marker in the folder name or project listing indicates the sketch has been verified on real hardware.

---

## Related Repository

- **[arduinoq-projects](https://github.com/kanine/arduinoq-projects)** (local sibling repo: `../uno1/arduinoq-projects`): Companion repository for **Arduino Uno Q** dual-processor App Lab applications (STM32/Zephyr MCU sketches + Linux MPU Python services and web UIs, synced via `rsync` and `arduino-app-cli` over SSH to `uno1`).
  - Use **this repo (`arduino-projects`)** for standalone MCU sketches on **ESP32 WROOM** and **Arduino Mega 2560** (`arduino-cli`, `bash/deploy.sh`, wireless OTA/USB).
  - Use **`arduinoq-projects`** for Arduino Uno Q App Lab projects (both repos share ATN-IO v3 wiring documentation conventions and cross-pollinate designs such as `timeofflightwebhook2`).

---

## What's in this repo

### ESP32

| Sketch | Description | OTA |
|---|---|---|
| [otablink](ESP32_dev/otablink/) | WiFi + OTA bringup — confirms connectivity with a 3 s LED hold then 1 Hz blink | ✅ |
| [otabasic](ESP32_dev/otabasic/) | Minimal WiFi + OTA server — use to recover a board or as a base for new projects | ✅ |
| [otacore](ESP32_dev/otacore/) | Reference sketch and source for `ota_core.h`, a reusable OTA module | ✅ |
| [httpcore](ESP32_dev/httpcore/) | Reference sketch and source for `http_core.h`, a reusable HTTPS JSON POST module | ✅ |
| [httpbasic](ESP32_dev/httpbasic/) | Basic HTTPS JSON POST sketch combining `ota_core.h` and `http_core.h` | ✅ |
| [timeofflightbasic](ESP32_dev/timeofflightbasic/) | VL53L1X (Adafruit) sensor polling, batching, buzzer feedback, and webhook POST | ✅ |
| [timeofflightwebhook2](ESP32_dev/timeofflightwebhook2/) | Standalone VL53L1X (Pololu) runtime with webhook test mode and speaker/LED feedback | ✅ |
| [touch-sensor](ESP32_dev/touch-sensor/) | Capacitive touch sensor sketch with OTA support | ✅ |
| [wifitester](ESP32_dev/wifitester/) | Connects to WiFi, syncs NTP, polls an HTTP/HTTPS endpoint on a timer | ❌ |
| [sketch_mar20a](ESP32_dev/sketch_mar20a/) | Hello-world — prints to serial every second | ❌ |

### Mega 2560

| Sketch | Description | Tested |
|---|---|---|
| [sonic-mm-display](Mega_2560/4digits/sonic-mm-display/) | HC-SR04 ultrasonic sensor → 4-digit 7-segment display, mm readout | ✅ |
| [sonic-mm-detect](Mega_2560/4digits/sonic-mm-detect/) | HC-SR04 detection with LED timeout | ✅ |
| [sonic-mm-detect-light](Mega_2560/4digits/sonic-mm-detect-light/) | E18-D80NK IR sensor variant | wip |
| [counter-00-99](Mega_2560/4digits/counter-00-99/) | Button-controlled 0–99 counter on 4-digit display | ✅ |
| [counter-0-9](Mega_2560/4digits/counter-0-9/) | Single-digit button counter | — |

---

## Tooling Overview (Windows + WSL2)

Because this repo is developed on **Windows with WSL2 (Ubuntu)**, USB serial devices attach to Windows (`COMx`) while the CLI scripts run in WSL2:

| Tool | Runs on | Use it for |
|---|---|---|
| **Arduino IDE 2** | Windows | First-time USB bringup, reading USB Serial Monitor (`COMx`), and USB flashing without WSL passthrough |
| **`arduino-cli` / `bash/deploy.sh`** | WSL2 | Compiling, `check_all.sh` verification, and wireless **ESP32 OTA** uploads (auto-discovers mDNS with `--discovery-timeout 10s`) |
| **`usbipd-win`** _(optional)_ | Windows → WSL2 | Attaching a USB board into WSL2 as `/dev/ttyUSB0` so `arduino-cli` or an AI agent can read serial / flash over USB directly |
| **Arduino App Lab** | Windows | **Arduino Uno Q only** — not used for ESP32 WROOM or Mega 2560 sketches |

> **Keeping cores in sync:** Arduino IDE 2 manages its own Windows Boards Manager separately from WSL2 `arduino-cli`. When IDE 2 prompts for board updates, it's safe to update `esp32` and `Arduino AVR Boards` to stay aligned with `arduino-cli core list`.

---

## OTA Firmware Updates (ESP32)

All ESP32 sketches that include `ota_core.h` support wireless firmware uploads via **ArduinoOTA**. No USB cable needed after the first flash.

### First flash (USB)

Use **Arduino IDE 2** on Windows (select **ESP32 Dev Module** and its `COMx` port), or attach the USB device to WSL2 with `usbipd-win` and run:

```bash
bash bash/deploy.sh otablink --no-sync --port /dev/ttyUSB0
```

### All subsequent uploads (OTA over WiFi)

```bash
bash bash/deploy.sh otablink
```

`deploy.sh` compiles and uploads over the network using `--discovery-timeout 10s`. If `ESP32_OTA_PORT` in `bash/.env` is unset or stale after a DHCP IP change, it automatically falls back to `arduino-cli board list` / `esp32-ota.local` mDNS discovery.

### How it works

When the board boots it connects to WiFi and calls `ArduinoOTA.begin()`. The Arduino IDE and `arduino-cli` detect it via mDNS and can push a new binary wirelessly. If WiFi drops, the sketch reconnects automatically and re-registers for OTA.

### HTTPS / TLS Root CA Pinning

Sketches that define `HTTP_CA_CERT` in `secrets.h` pass it to `WiFiClientSecure::setCACert()`, which accepts **multiple concatenated PEM root certificates**. If your reverse proxy (such as Caddy) rotates between Let's Encrypt and ZeroSSL, bundle both `ISRG Root X1` and `USERTrust ECC/RSA` roots so certificate renewals don't cause transport-layer POST failures.

---

## Reusable OTA Module (`ota_core.h`)

[`ESP32_dev/otacore/ota_core.h`](ESP32_dev/otacore/ota_core.h) is a header-only drop-in that handles WiFi connection, reconnection, and ArduinoOTA — copy it into any sketch folder and add three lines:

```cpp
#define OTA_LED_PIN 2        // optional status LED
#include "ota_core.h"

void setup() { otaCoreSetup(); }
void loop()  { otaCoreHandle(); if (!otaCoreReady()) return; /* your code */ }
```

Credentials and hostname come from `secrets.h` (gitignored, copy from `secrets.h.example`).

---

## Creating a New Sketch

```bash
# Guided interactive prompt
bash bash/new_sketch.sh

# Or fully non-interactive
bash bash/new_sketch.sh --name myproject --board esp32 --ota
bash bash/new_sketch.sh --name myproject --board mega --category 4digits
```

This scaffolds the folder, skeleton `.ino`, `secrets.h`, `ota_core.h` (if OTA), and a `docs/wiring.md` stub in ATN-IO v3 format.

---

## Project Structure

```
arduino-projects/
  ESP32_dev/
    otacore/              # ota_core.h source + reference sketch
    httpcore/             # http_core.h source + reference sketch
    otablink/             # OTA bringup + blink demo
    otabasic/             # minimal OTA server / recovery sketch
    httpbasic/            # basic HTTPS POST sketch
    timeofflightbasic/    # VL53L1X (Adafruit) batching + webhook
    timeofflightwebhook2/ # VL53L1X (Pololu) standalone webhook + speaker/LED
    touch-sensor/         # capacitive touch sensor + OTA
    wifitester/           # HTTP/HTTPS endpoint tester
    sketch_mar20a/        # hello-world
  Mega_2560/
    4digits/
      sonic-mm-display/       # HC-SR04 → 7-seg display
      sonic-mm-detect/        # HC-SR04 detect + LED
      sonic-mm-detect-light/  # E18-D80NK IR sensor variant (wip)
      counter-00-99/          # button counter
      counter-0-9/            # single-digit counter
  bash/
    deploy.sh             # compile + upload (OTA or USB)
    check_all.sh          # compile-verify all sketches
    new_sketch.sh         # scaffold a new sketch
    sync_to_ide.sh        # sync files to Arduino IDE directory
    watch_tof_test_mode.sh # watch ToF webhook JSON logs + optional serial
  docs/
    wiring-notation.md    # ATN-IO v3 wiring doc format spec
    sketch-design-philosophy.md
```

Each sketch is fully self-contained — no cross-folder dependencies.

---

## Deploy Script

`bash/deploy.sh` wraps `arduino-cli` to handle compile and upload in one command. Board family and upload method are inferred from the sketch path.

```bash
bash bash/deploy.sh <sketch_name>              # sync + compile + upload
bash bash/deploy.sh <sketch_name> --no-sync    # skip Arduino IDE sync
bash bash/deploy.sh <sketch_name> --no-upload  # compile only
bash bash/deploy.sh <sketch_name> --port <ip>  # override upload target
bash bash/check_all.sh                         # compile-verify all sketches
```

Copy `bash/.env.example` to `bash/.env` and set your network and port config before first use. `deploy.sh` and `check_all.sh` automatically add `/home/kanine/arduino-local/bin` to `PATH` when `arduino-cli` is not already on `PATH`.

---

## Requirements

> **Environment:** This project was developed on **Windows with WSL2 (Ubuntu) and VS Code** with the Claude Code CLI. All shell scripts and `arduino-cli` commands run inside WSL. The workflow is equally compatible with native Linux or macOS — no Windows-specific tools are required.

### arduino-cli

```bash
# Install (downloads binary to ./bin/arduino-cli)
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | sh

# Move binary into place
mv bin/arduino-cli ~/arduino-local/bin/

# Add to PATH (append to ~/.bashrc)
echo 'export PATH="$PATH:/home/kanine/arduino-local/bin"' >> ~/.bashrc

# Reload shell config
source ~/.bashrc

# Initialise config (creates ~/.arduino15/arduino-cli.yaml)
arduino-cli config init

# ESP32 core
arduino-cli config add board_manager.additional_urls \
  https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
arduino-cli core update-index
arduino-cli core install esp32:esp32

# Mega core
arduino-cli core install arduino:avr

# Libraries
arduino-cli lib install "VL53L1X"           # Pololu (used by timeofflightwebhook2)
arduino-cli lib install "Adafruit VL53L1X"  # Adafruit (used by timeofflightbasic)
```

### Arduino IDE 2

Open any `.ino` file directly on Windows (for USB Serial Monitor at `115200` baud on ESP32 / `19200` baud on Mega, or USB flashing). Use `bash/sync_to_ide.sh <sketch_name>` to push files from this repo to your IDE sketchbook directory first.

### Optional: WSL2 USB Passthrough & Headless Simulation

- **USB serial inside WSL2 (`usbipd-win`):** From an elevated Windows PowerShell, run `usbipd list` and `usbipd attach --wsl --busid <BUSID>` to expose the board as `/dev/ttyUSB0` in WSL2 for direct `arduino-cli monitor` or USB uploads.
- **Headless simulation (`wokwi-cli`):** Useful for automated testing of sketch state machines (LED patterns, batching, 7-segment logic) without connecting physical hardware.

---

## Coding Standards

- `millis()`-based scheduling and state machines — no `delay()` in normal control flow
- `const`/`constexpr` for configuration values
- Sections separated by `// ── Section ──` banner comments
- User-tunable parameters at the top of the file under `// ── User parameters`
- Every project has a `docs/wiring.md` in [ATN-IO v3](docs/wiring-notation.md) format

---

## Wiring Documentation

Each project includes a `docs/wiring.md` describing the full electrical schematic in [ATN-IO v3](docs/wiring-notation.md) format — a plain-text notation for pin assignments and wiring paths.
