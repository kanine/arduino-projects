ATN-IO v3
Project: Single-Digit Counter (0–9) – 5641AS + 74HC595 + Mega 2560

[BOARD]
TYPE  = Arduino Mega 2560
LOGIC = 5V

[OUTPUTS]
DATA  -> D8
LATCH -> D9
CLK   -> D10
DIG1  -> D2
DIG2  -> D3
DIG3  -> D4
DIG4  -> D5

[COMPONENTS]
R1  = 220R    # segment A current limit
R2  = 220R    # segment B current limit
R3  = 220R    # segment C current limit
R4  = 220R    # segment D current limit
R5  = 220R    # segment E current limit
R6  = 220R    # segment F current limit
R7  = 220R    # segment G current limit
R8  = 220R    # segment DP current limit
U1  = 74HC595
DSP = 5641AS, 4-digit 7-segment, common cathode

[WIRING]
# ── 74HC595 power ─────────────────────────────────────────────
5V  -> U1.PIN16              # VCC
GND -> U1.PIN8               # GND
5V  -> U1.PIN10              # MR/SRCLR – must be HIGH (no reset)
GND -> U1.PIN13              # OE       – must be LOW  (outputs enabled)

# ── Arduino -> 74HC595 control lines ──────────────────────────
D8  -> U1.PIN14              # DS   / DATA
D10 -> U1.PIN11              # SHCP / CLK
D9  -> U1.PIN12              # STCP / LATCH

# ── 74HC595 outputs -> resistors -> display segments ──────────
U1.PIN15 -> R1 -> DSP.PIN11  # Q0 -> A
U1.PIN1  -> R2 -> DSP.PIN7   # Q1 -> B
U1.PIN2  -> R3 -> DSP.PIN4   # Q2 -> C
U1.PIN3  -> R4 -> DSP.PIN2   # Q3 -> D
U1.PIN4  -> R5 -> DSP.PIN1   # Q4 -> E
U1.PIN5  -> R6 -> DSP.PIN10  # Q5 -> F
U1.PIN6  -> R7 -> DSP.PIN5   # Q6 -> G
U1.PIN7  -> R8 -> DSP.PIN3   # Q7 -> DP

# ── Digit select (active LOW) ─────────────────────────────────
D2 -> DSP.PIN12              # DIG1 – leftmost (held OFF)
D3 -> DSP.PIN9               # DIG2 (held OFF)
D4 -> DSP.PIN8               # DIG3 (held OFF)
D5 -> DSP.PIN6               # DIG4 – rightmost (held ON)

[NOTES]
# Segment bit order in shift register byte: bit0=A … bit7=DP
# Display is common cathode: digit pin LOW = ON, HIGH = OFF
# Sketch holds DIG4 LOW to count 0–9 on the rightmost digit only
