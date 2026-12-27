from build123d import *

# ── Parametric Dimensions (mm) — ESP32-WROOM-32 USB-C DevKit Enclosure ──────
INNER_L = 66.0           # X internal length (fits 52-55 mm ESP32 + rear wire bend)
INNER_W = 38.0           # Y internal width (fits 28-30 mm ESP32 + side M3 bosses)
INNER_H = 22.0           # Z internal height (10 mm under-board + 1.6 PCB + 10.4 top)
WALL_T = 2.8             # Outer wall thickness (7 perimeters @ 0.4 mm nozzle)
FLOOR_T = 2.4            # Base floor thickness
LID_T = 3.0              # Lid top thickness (1.5 mm web under M3 counterbore)

OUTER_L = INNER_L + 2 * WALL_T   # 71.6 mm
OUTER_W = INNER_W + 2 * WALL_T   # 43.6 mm
BASE_H = FLOOR_T + INNER_H       # 24.4 mm

# PCB support rails (ESP32-WROOM resting at Z = FLOOR_T + 10.0 = 12.4 mm)
RAIL_H = 10.0            # Clearance underneath for soldered headers + Dupont plugs
RAIL_W = 3.2             # Support shelf width on +/-Y sides (inner span ~31.6 -> cradle)
PCB_W_GAP = 29.4         # Y distance between PCB locating lips
PCB_STOP_X = -INNER_L / 2.0 + 54.5  # Rear PCB end-stop lip

# M3 corner screw bosses
BOSS_X = INNER_L / 2.0 - 3.6
BOSS_Y = INNER_W / 2.0 - 3.6
BOSS_OD = 6.8
M3_PILOT_R = 1.38        # Self-tapping M3 pilot hole (2.76 mm dia)
M3_CLEAR_R = 1.65        # M3 clearance in lid (3.30 mm dia)
M3_CBORE_R = 3.0         # M3 SHCS head clearance
M3_CBORE_D = 1.5

# Lid alignment lip
LIP_CLEAR = 0.25         # Per-side FDM clearance
LIP_H = 2.0
LIP_W = 1.8

# Cutouts
USBC_W = 13.5            # Y width of USB-C opening
USBC_H = 8.5             # Z height of USB-C opening
USBC_Z = FLOOR_T + RAIL_H + 3.8  # Centered over USB-C port on top of PCB

CABLE_W = 12.0           # Rear 4-wire sensor exit slot
CABLE_H = 6.5
CABLE_Z = FLOOR_T + 5.5

# External mounting ears
EAR_W = 12.0
EAR_D = 10.0
EAR_T = 4.0

# ── 1. Enclosure Base Tray ──────────────────────────────────────────────────
with BuildPart() as base:
    # Outer shell block
    with Locations((0.0, 0.0, BASE_H / 2.0)):
        Box(OUTER_L, OUTER_W, BASE_H)
    # Hollow internal cavity
    with Locations((0.0, 0.0, FLOOR_T + INNER_H / 2.0 + 0.5)):
        Box(INNER_L, INNER_W, INNER_H + 1.0, mode=Mode.SUBTRACT)

    # Four corner M3 bosses rising from floor to BASE_H (stop 0.1 mm below top for flush lid)
    boss_pts = [
        (-BOSS_X, -BOSS_Y),
        ( BOSS_X, -BOSS_Y),
        (-BOSS_X,  BOSS_Y),
        ( BOSS_X,  BOSS_Y),
    ]
    for (bx, by) in boss_pts:
        with Locations((bx, by, FLOOR_T + INNER_H / 2.0)):
            Cylinder(radius=BOSS_OD / 2.0, height=INNER_H)

    # Two side PCB support shelves (between the bosses, X = -25..+23)
    shelf_len = 46.0
    shelf_x = -2.0
    for sign in (-1.0, 1.0):
        # Support shelf extending inward from inner wall
        sy = sign * (INNER_W / 2.0 - 2.4)
        with Locations((shelf_x, sy, FLOOR_T + RAIL_H / 2.0)):
            Box(shelf_len, 4.8, RAIL_H)

    # Two rear PCB end-stop pegs to prevent board sliding back when plugging USB-C
    for sign in (-1.0, 1.0):
        with Locations((PCB_STOP_X + 1.2, sign * 11.0, FLOOR_T + (RAIL_H + 2.5) / 2.0)):
            Box(2.4, 4.0, RAIL_H + 2.5)

    # Two external M3 mounting ears on +/-Y sides
    for sign in (-1.0, 1.0):
        with Locations((0.0, sign * (OUTER_W / 2.0 + EAR_D / 2.0 - 0.5), EAR_T / 2.0)):
            Box(EAR_W, EAR_D + 1.0, EAR_T)
        with Locations((0.0, sign * (OUTER_W / 2.0 + EAR_D / 2.0), EAR_T / 2.0)):
            Cylinder(radius=M3_CLEAR_R, height=EAR_T + 2.0, mode=Mode.SUBTRACT)

    # Cut M3 pilot holes into the 4 corner bosses (12 mm deep from top)
    for (bx, by) in boss_pts:
        with Locations((bx, by, BASE_H - 6.0)):
            Cylinder(radius=M3_PILOT_R, height=13.0, mode=Mode.SUBTRACT)

    # Cut USB-C opening on front wall (x = -OUTER_L / 2)
    with Locations((-OUTER_L / 2.0, 0.0, USBC_Z)):
        Box(WALL_T + 4.0, USBC_W, USBC_H, mode=Mode.SUBTRACT)

    # Cut rear sensor cable slot on back wall (x = +OUTER_L / 2)
    with Locations((OUTER_L / 2.0, 0.0, CABLE_Z)):
        Box(WALL_T + 4.0, CABLE_W, CABLE_H, mode=Mode.SUBTRACT)

base_part = base.part
base_part.label = "ESP32_Enclosure_Base"
base_part.color = Color(0.24, 0.27, 0.31)

# ── 2. Ventilated M3 Lid (seated at Z = BASE_H .. BASE_H + LID_T) ──────────
with BuildPart() as lid:
    # Top cover plate
    with Locations((0.0, 0.0, BASE_H + LID_T / 2.0)):
        Box(OUTER_L, OUTER_W, LID_T)

    # Two side locating strips underneath lid (clear of corner bosses!)
    # Located along +/-Y inner walls between x = -22..+22
    strip_len = 44.0
    for sign in (-1.0, 1.0):
        sy = sign * (INNER_W / 2.0 - LIP_CLEAR - LIP_W / 2.0)
        with Locations((0.0, sy, BASE_H - LIP_H / 2.0)):
            Box(strip_len, LIP_W, LIP_H)
    # Two short X-end locating strips between y = -11..+11
    for sign in (-1.0, 1.0):
        sx = sign * (INNER_L / 2.0 - LIP_CLEAR - LIP_W / 2.0)
        with Locations((sx, 0.0, BASE_H - LIP_H / 2.0)):
            Box(LIP_W, 20.0, LIP_H)

    # Cut 4x M3 clearance holes + shallow counterbores
    for (bx, by) in boss_pts:
        with Locations((bx, by, BASE_H + LID_T / 2.0)):
            Cylinder(radius=M3_CLEAR_R, height=LID_T + 2.0, mode=Mode.SUBTRACT)
        with Locations((bx, by, BASE_H + LID_T - M3_CBORE_D / 2.0 + 0.1)):
            Cylinder(radius=M3_CBORE_R, height=M3_CBORE_D + 0.2, mode=Mode.SUBTRACT)

    # Cut 5x ventilation louver slots over the ESP32 RF shield / regulator
    for vx in [-10.0, -4.0, 2.0, 8.0, 14.0]:
        with Locations((vx, 0.0, BASE_H + LID_T / 2.0)):
            Box(2.4, 22.0, LID_T + 2.0, mode=Mode.SUBTRACT)

    # Cut onboard status LED viewing window near USB-C end
    with Locations((-22.0, 0.0, BASE_H + LID_T / 2.0)):
        Cylinder(radius=2.5, height=LID_T + 2.0, mode=Mode.SUBTRACT)

lid_part = lid.part
lid_part.label = "ESP32_Enclosure_Lid"
lid_part.color = Color(0.18, 0.50, 0.72)

result = Compound(label="BoxMeasure_ESP32_Enclosure", children=[base_part, lid_part])
