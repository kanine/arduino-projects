ATN-IO v3
Project: WiFi + NTP + HTTP/HTTPS Endpoint Tester – ESP32 WROOM

[BOARD]
TYPE  = ESP32 WROOM
LOGIC = 3.3V

[OUTPUTS]
STATUS_LED -> D2    # onboard blue status LED (GPIO2, active HIGH)

[COMPONENTS]
LED1 = LED, BLUE, onboard    # integrated on ESP32 dev board (GPIO2)

[WIRING]
# ── Power ─────────────────────────────────────────────────────
USB_5V -> BOARD.VIN          # powered via USB

# ── Status LED (onboard) ──────────────────────────────────────
D2 -> LED1.A                 # internal current-limiting resistor on dev board
LED1.K -> GND

[NOTES]
# No external wiring required
# Blink codes: 1x request start, 2x HTTP response received, 3x DNS/TCP/HTTP error
# Serial monitor baud rate: 115200
