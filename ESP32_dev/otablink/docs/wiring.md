ATN-IO v3
Project: OTA Bringup & Blink – ESP32 WROOM

[BOARD]
TYPE  = ESP32 WROOM
LOGIC = 3.3V

[OUTPUTS]
OTA_LED -> D2       # onboard blue status LED (GPIO2, active HIGH)

[COMPONENTS]
LED1 = LED, BLUE, onboard    # integrated on ESP32 dev board (GPIO2, internal series resistor)

[WIRING]
# ── Status LED (onboard) ──────────────────────────────────────
D2 -> LED1.A
LED1.K -> GND

[NOTES]
# No external wiring required; powered via USB 5V (onboard 3.3V regulator)
# GPIO2 is a boot-strapping pin (must not be pulled HIGH externally during boot)
# Serial monitor baud rate: 115200
# Boot LED sequence: 2x fast blink (OTA init), 3 s solid ON (ready), then 1 s toggle
