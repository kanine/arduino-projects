ATN-IO v3
Project: OTA Core Reference Sketch – ESP32 WROOM

[BOARD]
TYPE  = ESP32 WROOM
LOGIC = 3.3V

[OUTPUTS]
OTA_LED -> D2       # onboard blue status LED (GPIO2, active HIGH)

[COMPONENTS]
LED1 = LED, BLUE, onboard    # integrated on ESP32 dev board (GPIO2)

[WIRING]
# ── Power ─────────────────────────────────────────────────────
USB_5V -> BOARD.VIN          # powered via USB

# ── Status LED (onboard) ──────────────────────────────────────
D2 -> LED1.A                 # internal current-limiting resistor on dev board
LED1.K -> GND

[NOTES]
# No external wiring required; reference sketch for ota_core.h
# GPIO2 is a strapping pin (must not be pulled HIGH externally during boot)
# Serial monitor baud rate: 115200
