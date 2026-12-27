from build123d import *

# ── Parametric Dimensions (mm) — Bambu Lab P1S (256x256 bed) ────────────────
LEG_LEN = 160.0          # Each arm of the 90-deg corner hub (fits P1S comfortably)
EXT_LEN = 160.0          # Straight extension wall length (total 320 mm per leg)
WALL_H = 65.0            # Tall enough for 28 mm beam height + tare margin
WALL_T = 6.0             # Rigid datum wall thickness
BASE_W = 24.0            # Outward base flange width behind datum wall
BASE_T = 5.0             # Base flange thickness
RIB_T = 4.0              # External 45-deg gusset rib thickness
RIB_H = 42.0             # Gusset height
RIB_W = 18.0             # Gusset depth on base flange
CORNER_RELIEF_R = 2.5    # Inner 90-deg apex relief so sharp box corners seat flush
PAD_DIA = 10.5           # Underside silicone anti-slip bumper recess
PAD_DEPTH = 1.5
M4_CLEAR_R = 2.2         # M4 baseboard mounting hole radius
M3_CLEAR_R = 1.65        # M3 joint bolt clearance radius

# Dovetail interlock geometry (0.20 mm FDM clearance per side)
DT_DEPTH = 10.0
DT_NECK = 9.0
DT_WIDE = 15.0
DT_H = 38.0
DT_CLEAR = 0.20

# ── Helper: Build a triangular gusset prism ─────────────────────────────────
def make_gusset_x(x_pos):
    """Gusset behind X-wall (wall at y=0..-WALL_T, flange extends toward -Y)."""
    with BuildPart() as g:
        with BuildSketch(Plane.YZ.offset(x_pos - RIB_T / 2.0)):
            with BuildLine():
                l1 = Line((-WALL_T, BASE_T), (-WALL_T - RIB_W, BASE_T))
                l2 = Line((-WALL_T - RIB_W, BASE_T), (-WALL_T, BASE_T + RIB_H))
                l3 = Line((-WALL_T, BASE_T + RIB_H), (-WALL_T, BASE_T))
            make_face()
        extrude(amount=RIB_T)
    return g.part

def make_gusset_y(y_pos):
    """Gusset behind Y-wall (wall at x=0..-WALL_T, flange extends toward -X)."""
    with BuildPart() as g:
        with BuildSketch(Plane.XZ.offset(-y_pos - RIB_T / 2.0)):
            with BuildLine():
                l1 = Line((-WALL_T, BASE_T), (-WALL_T - RIB_W, BASE_T))
                l2 = Line((-WALL_T - RIB_W, BASE_T), (-WALL_T, BASE_T + RIB_H))
                l3 = Line((-WALL_T, BASE_T + RIB_H), (-WALL_T, BASE_T))
            make_face()
        extrude(amount=RIB_T)
    return g.part

# ── 1. 90-Degree Corner Datum Hub ───────────────────────────────────────────
# Datum planes are X=0 (for Y>=0) and Y=0 (for X>=0). Material extends into -X and -Y.
with BuildPart() as hub:
    # X-leg vertical wall: x in [-WALL_T, LEG_LEN], y in [-WALL_T, 0], z in [0, WALL_H]
    with Locations(((-WALL_T + LEG_LEN) / 2.0, -WALL_T / 2.0, WALL_H / 2.0)):
        Box(LEG_LEN + WALL_T, WALL_T, WALL_H)
    # Y-leg vertical wall: x in [-WALL_T, 0], y in [-WALL_T, LEG_LEN], z in [0, WALL_H]
    with Locations((-WALL_T / 2.0, (-WALL_T + LEG_LEN) / 2.0, WALL_H / 2.0)):
        Box(WALL_T, LEG_LEN + WALL_T, WALL_H)

    # X-leg outward base flange: x in [-BASE_W - WALL_T, LEG_LEN], y in [-BASE_W - WALL_T, 0], z in [0, BASE_T]
    flange_span = LEG_LEN + BASE_W + WALL_T
    with Locations(((LEG_LEN - BASE_W - WALL_T) / 2.0, -(BASE_W + WALL_T) / 2.0, BASE_T / 2.0)):
        Box(flange_span, BASE_W + WALL_T, BASE_T)
    # Y-leg outward base flange: x in [-BASE_W - WALL_T, 0], y in [-BASE_W - WALL_T, LEG_LEN], z in [0, BASE_T]
    with Locations((-(BASE_W + WALL_T) / 2.0, (LEG_LEN - BASE_W - WALL_T) / 2.0, BASE_T / 2.0)):
        Box(BASE_W + WALL_T, flange_span, BASE_T)

    # External corner stiffening pillar at (-WALL_T - RIB_W/2, -WALL_T - RIB_W/2)
    for xp in [25.0, 75.0, 125.0]:
        add(make_gusset_x(xp))
    for yp in [25.0, 75.0, 125.0]:
        add(make_gusset_y(yp))

    # Inner 90-degree apex corner relief groove so sharp box corners never bind
    with Locations((0.0, 0.0, WALL_H / 2.0)):
        Cylinder(radius=CORNER_RELIEF_R, height=WALL_H + 2.0, mode=Mode.SUBTRACT)

    # Dovetail female sockets at the end of both legs (for interlocking extension walls)
    # X-leg end face at x = LEG_LEN, centered at y = -(WALL_T + BASE_W/2)
    dt_y_center = -(WALL_T + 10.0)
    with BuildSketch(Plane.XY.offset(0.0)):
        with Locations((0.0, 0.0)):
            with BuildLine():
                # Socket opening at x = LEG_LEN, extending inward to LEG_LEN - DT_DEPTH
                n2 = (DT_NECK + 2 * DT_CLEAR) / 2.0
                w2 = (DT_WIDE + 2 * DT_CLEAR) / 2.0
                p1 = (LEG_LEN + 0.5, dt_y_center - n2)
                p2 = (LEG_LEN - DT_DEPTH, dt_y_center - w2)
                p3 = (LEG_LEN - DT_DEPTH, dt_y_center + w2)
                p4 = (LEG_LEN + 0.5, dt_y_center + n2)
                Line(p1, p2)
                Line(p2, p3)
                Line(p3, p4)
                Line(p4, p1)
            make_face()
    extrude(amount=BASE_T + 0.5, mode=Mode.SUBTRACT)

    # Y-leg end face at y = LEG_LEN, centered at x = -(WALL_T + 10.0)
    dt_x_center = -(WALL_T + 10.0)
    with BuildSketch(Plane.XY.offset(0.0)):
        with BuildLine():
            n2 = (DT_NECK + 2 * DT_CLEAR) / 2.0
            w2 = (DT_WIDE + 2 * DT_CLEAR) / 2.0
            p1 = (dt_x_center - n2, LEG_LEN + 0.5)
            p2 = (dt_x_center - w2, LEG_LEN - DT_DEPTH)
            p3 = (dt_x_center + w2, LEG_LEN - DT_DEPTH)
            p4 = (dt_x_center + n2, LEG_LEN + 0.5)
            Line(p1, p2)
            Line(p2, p3)
            Line(p3, p4)
            Line(p4, p1)
        make_face()
    extrude(amount=BASE_T + 0.5, mode=Mode.SUBTRACT)

    # M4 mounting holes through base flange (clear of gussets)
    m4_pts = [
        (-WALL_T - 12.0, -WALL_T - 12.0),
        (50.0, -WALL_T - 12.0),
        (100.0, -WALL_T - 12.0),
        (-WALL_T - 12.0, 50.0),
        (-WALL_T - 12.0, 100.0),
    ]
    for (mx, my) in m4_pts:
        with Locations((mx, my, BASE_T / 2.0)):
            Cylinder(radius=M4_CLEAR_R, height=BASE_T + 2.0, mode=Mode.SUBTRACT)

hub_part = hub.part
hub_part.label = "L_Corner_Datum_Hub"
hub_part.color = Color(0.22, 0.26, 0.30)

# ── 2. 160 mm Straight Extension Wall (mates to X-leg end at x = LEG_LEN) ───
with BuildPart() as ext:
    # Vertical datum wall
    with Locations((LEG_LEN + EXT_LEN / 2.0, -WALL_T / 2.0, WALL_H / 2.0)):
        Box(EXT_LEN, WALL_T, WALL_H)
    # Outward base flange
    with Locations((LEG_LEN + EXT_LEN / 2.0, -(BASE_W + WALL_T) / 2.0, BASE_T / 2.0)):
        Box(EXT_LEN, BASE_W + WALL_T, BASE_T)
    # Stiffening gussets
    for xp in [LEG_LEN + 30.0, LEG_LEN + 80.0, LEG_LEN + 130.0]:
        add(make_gusset_x(xp))
    # Male dovetail tenon protruding into hub socket (x = LEG_LEN .. LEG_LEN - DT_DEPTH + 0.2)
    with BuildSketch(Plane.XY.offset(0.0)):
        with BuildLine():
            n2 = DT_NECK / 2.0
            w2 = DT_WIDE / 2.0
            p1 = (LEG_LEN + 0.5, dt_y_center - n2)
            p2 = (LEG_LEN - DT_DEPTH + DT_CLEAR, dt_y_center - w2)
            p3 = (LEG_LEN - DT_DEPTH + DT_CLEAR, dt_y_center + w2)
            p4 = (LEG_LEN + 0.5, dt_y_center + n2)
            Line(p1, p2)
            Line(p2, p3)
            Line(p3, p4)
            Line(p4, p1)
        make_face()
    extrude(amount=BASE_T)

    # M4 mounting holes (100% flat underside for clean P1S bed adhesion)
    for mx in [LEG_LEN + 55.0, LEG_LEN + 105.0]:
        with Locations((mx, -WALL_T - 12.0, BASE_T / 2.0)):
            Cylinder(radius=M4_CLEAR_R, height=BASE_T + 2.0, mode=Mode.SUBTRACT)

ext_part = ext.part
ext_part.label = "Datum_Extension_Wall_160mm"
ext_part.color = Color(0.32, 0.38, 0.44)

# Combine into an assembly Compound (zero interference — 0.20 mm dovetail clearance)
result = Compound(label="BoxMeasure_L_Corner_Datum", children=[hub_part, ext_part])
