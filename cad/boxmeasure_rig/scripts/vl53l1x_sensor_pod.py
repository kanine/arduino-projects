from build123d import *

# ── Parametric Dimensions (mm) — Adafruit #3967 VL53L1X Sensor Pod ──────────
BEAM_Z = 28.0            # Optical axis height above table surface
BASE_W = 68.0            # X width
BASE_D = 56.0            # Y depth (extends from y=0 front face to y=-BASE_D)
BASE_T = 7.0             # Heavy baseplate thickness

BAFFLE_W = 56.0          # Front vertical baffle width
BAFFLE_H = 46.0          # Front baffle height (Z=0..46)
BAFFLE_T = 5.0           # Front baffle wall thickness (Y=0..-5)

# Adafruit #3967 PCB mounting hole pitch (0.8" x 0.5")
PCB_HOLE_DX = 20.32      # +/- 10.16 mm
PCB_HOLE_DZ = 12.70      # +/- 6.35 mm around BEAM_Z
BOSS_OD = 5.4            # Standoff outer diameter
BOSS_LEN = 4.5           # Standoff protrusion behind baffle (y=-5..-9.5)
M25_CLEAR_R = 1.35       # M2.5 bolt-through clearance (2.7 mm dia)

# Flared optical window (inner at y=-BAFFLE_T, outer flared at y=0)
# Sized to clear +/-10.16 mm M2.5 holes (R=1.35 -> inner hole edge at +/-8.81 mm)
WIN_IN_W = 11.0
WIN_IN_H = 9.0
WIN_FLARE = 2.0          # 15 x 13 mm at front face (~22-deg inward taper when printed front-down)

# Side stiffening gussets (open 44 mm central bay for Qwiic + Dupont connectors)
GUSSET_T = 5.0
GUSSET_X = 25.5          # Center X of left/right gussets (+/-25.5 -> inner gap 46 mm)
GUSSET_H = 38.0          # Height above baseplate (Z=7..45)
GUSSET_D = 44.0          # Depth behind baffle (y=-5..-49)

PAD_DIA = 10.5           # Underside silicone bumper recess
PAD_DEPTH = 1.5
M4_CLEAR_R = 2.2         # Baseboard mounting holes

with BuildPart() as pod:
    # 1. Baseplate: x in [-BASE_W/2, BASE_W/2], y in [-BASE_D, 0], z in [0, BASE_T]
    with Locations((0.0, -BASE_D / 2.0, BASE_T / 2.0)):
        Box(BASE_W, BASE_D, BASE_T)

    # 2. Front vertical baffle: x in [-BAFFLE_W/2, BAFFLE_W/2], y in [-BAFFLE_T, 0], z in [0, BAFFLE_H]
    with Locations((0.0, -BAFFLE_T / 2.0, BAFFLE_H / 2.0)):
        Box(BAFFLE_W, BAFFLE_T, BAFFLE_H)

    # 3. Left & right 45-deg side gussets (leaving central 46 mm bay open for Qwiic cables)
    for sign in (-1.0, 1.0):
        with BuildSketch(Plane.YZ.offset(sign * GUSSET_X - GUSSET_T / 2.0)):
            with BuildLine():
                p1 = (-BAFFLE_T, BASE_T)
                p2 = (-BAFFLE_T - GUSSET_D, BASE_T)
                p3 = (-BAFFLE_T, BASE_T + GUSSET_H)
                Line(p1, p2)
                Line(p2, p3)
                Line(p3, p1)
            make_face()
        extrude(amount=GUSSET_T)

    # 4. Rear cable retention saddle with 45-deg bed-facing ramps (for front-face-down printing!)
    # Two posts at y=-54..-46 (z=7..16) with 4.5 mm drop-in slot + 45-deg ramp down to y=-37 at z=7
    for sign in (-1.0, 1.0):
        post_x = sign * 6.25
        with Locations((post_x, -50.0, BASE_T + 4.5)):
            Box(8.0, 8.0, 9.0)
        # 45-deg ramp on +Y (bed-facing) side of each post: (y=-46, z=16) -> (y=-37, z=7)
        with BuildSketch(Plane.YZ.offset(post_x - 4.0)):
            with BuildLine():
                p1 = (-46.0, BASE_T)
                p2 = (-37.0, BASE_T)
                p3 = (-46.0, BASE_T + 9.0)
                Line(p1, p2)
                Line(p2, p3)
                Line(p3, p1)
            make_face()
        extrude(amount=8.0)

    # 5. Four Adafruit #3967 M2.5 standoff bosses (print straight up vertically when front-face-down!)
    hole_coords = [
        (-PCB_HOLE_DX / 2.0, BEAM_Z - PCB_HOLE_DZ / 2.0),
        ( PCB_HOLE_DX / 2.0, BEAM_Z - PCB_HOLE_DZ / 2.0),
        (-PCB_HOLE_DX / 2.0, BEAM_Z + PCB_HOLE_DZ / 2.0),
        ( PCB_HOLE_DX / 2.0, BEAM_Z + PCB_HOLE_DZ / 2.0),
    ]
    for (hx, hz) in hole_coords:
        with Locations(Location((hx, -BAFFLE_T - BOSS_LEN / 2.0, hz), (90, 0, 0))):
            Cylinder(radius=BOSS_OD / 2.0, height=BOSS_LEN)

    # 6. Cut M2.5 bolt-through clearance holes through baffle + bosses
    for (hx, hz) in hole_coords:
        with Locations(Location((hx, -(BAFFLE_T + BOSS_LEN) / 2.0, hz), (90, 0, 0))):
            Cylinder(radius=M25_CLEAR_R, height=BAFFLE_T + BOSS_LEN + 2.0, mode=Mode.SUBTRACT)

    # 7. Cut flared optical window (15x13 mm at front face y=0 -> 11x9 mm at sensor y=-5)
    # Tapers inward at ~22 deg when printed front-face-down (zero overhang, zero bridge, clear of M2.5 holes)
    with BuildPart(mode=Mode.PRIVATE) as win_cutter:
        with BuildSketch(Plane.XZ.offset(BAFFLE_T + 1.0)):  # y = -6.0
            with Locations((0.0, BEAM_Z)):
                Rectangle(WIN_IN_W, WIN_IN_H)
        with BuildSketch(Plane.XZ.offset(-1.0)):            # y = +1.0
            with Locations((0.0, BEAM_Z)):
                Rectangle(WIN_IN_W + 2 * WIN_FLARE, WIN_IN_H + 2 * WIN_FLARE)
        loft()
    add(win_cutter.part, mode=Mode.SUBTRACT)

    # 8. Centerline optical-axis alignment V-notches (top of baffle & front base edge)
    with Locations(Location((0.0, -BAFFLE_T / 2.0, BAFFLE_H), (0, 45, 0))):
        Box(2.2, BAFFLE_T + 2.0, 2.2, mode=Mode.SUBTRACT)
    with Locations(Location((0.0, 0.0, BASE_T), (0, 45, 0))):
        Box(2.2, 4.0, 2.2, mode=Mode.SUBTRACT)

    # 9. Baseboard M4 mounting holes in 3-point triangle (1 front-center + 2 rear left/right)
    for (mx, my) in [(0.0, -20.0), (-16.5, -44.0), (16.5, -44.0)]:
        with Locations((mx, my, BASE_T / 2.0)):
            Cylinder(radius=M4_CLEAR_R, height=BASE_T + 2.0, mode=Mode.SUBTRACT)

part = pod.part.rotate(Axis.X, -90)  # Front face (y=0) flat on Z=0 build plate for support-free printing
part.label = "Adafruit_3967_VL53L1X_Pod"
part.color = Color(0.18, 0.62, 0.36)
result = part
