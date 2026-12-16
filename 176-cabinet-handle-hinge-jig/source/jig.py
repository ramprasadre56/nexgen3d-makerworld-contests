"""NexGen3D Cabinet Handle & Hinge Jig  (CadQuery, units = mm)

Coordinate convention for the handle jig: rail lies along X, wood surface is z=0,
the jig sits on top (z>0). Door/drawer edge is on the -Y side.
"""
import os, cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------- parameters ----------------
BUSH_OD = 8.0        # DIN 179 drill bushing 5 x 8 x 12 (press fit; printed holes run ~0.1 undersize)
BUSH_LEN = 12.0
PIN_HOLE_RAIL = 4.2
PIN_HOLE_CAR = 4.3
PIN_D = 3.9
INLAY = 0.6          # depth of 2-colour text / markers

RAIL_HALF = 156.0    # rail is 312 long
RAIL_W = 40.0
RAIL_T = 8.0
END_X0 = 132.0       # end blocks from |x|=132..156
END_T = 14.0
SLOT_HALF = 123.0
SLOT_W = 14.4
PIN_Y = 13.0
LABEL_Y = -15.5
STEPS = [0] + [s for k in range(1, 8) for s in (16 * k, -16 * k)]   # 0, ±16 ... ±112
LABELS = {32: "64", 48: "96", 64: "128", 80: "160", 96: "192", 112: "224"}
ARM_X = 144.0        # centre of the cross channel / bolt in each end block
ARM_W = 16.0
ARM_T = 4.0
ARM_LEN = 85.0
LIP_T = 6.0
LIP_DROP = 12.0      # how far the fence lip hangs below the wood surface
D_MIN, D_MAX = 20.0, 70.0

CAR_X = 15.0         # carrier half-length along the rail
CAR_Y0, CAR_Y1 = -11.0, 18.0
CAR_T = 6.0
KEY_X, KEY_Y = 10.0, 7.0

HG_X = 40.0          # hinge guide half-width
HG_Y = 46.0
HG_T = 12.0
CUP_D = 35.4
CUP_C = 20.5         # cup centre from door edge with no shim (K = 3)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(d, z0, z1, x=0, y=0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def text(t, size, x, y, ztop, depth=INLAY, rot=0, halign="center"):
    w = cq.Workplane("XY").workplane(offset=ztop - depth).center(x, y)
    if rot:
        w = w.transformed(rotate=(0, 0, rot))
    return w.text(t, size, depth, combine=False, halign=halign, valign="center", font="Sans", kind="bold")


def tri(x, y, ztop, size, depth=INLAY, up=True):
    s = size
    pts = [(-s / 2, 0), (s / 2, 0), (0, s if up else -s)]
    return (cq.Workplane("XY").workplane(offset=ztop - depth).center(x, y)
            .polyline(pts).close().extrude(depth))


# ---------------- handle jig: rail ----------------
def rail():
    body = box(-RAIL_HALF, RAIL_HALF, -RAIL_W / 2, RAIL_W / 2, 0, RAIL_T)
    for s in (-1, 1):
        body = body.union(box(min(s * END_X0, s * RAIL_HALF), max(s * END_X0, s * RAIL_HALF),
                              -RAIL_W / 2, RAIL_W / 2, 0, END_T))
    body = body.edges("|Z").fillet(3)
    # carrier slot (through)
    body = body.cut(box(-SLOT_HALF, SLOT_HALF, -SLOT_W / 2, SLOT_W / 2, -1, RAIL_T + 1)
                    .edges("|Z").fillet(SLOT_W / 2 - 0.01))
    # index pin holes
    for x in STEPS:
        body = body.cut(cyl(PIN_HOLE_RAIL, -1, RAIL_T + 1, x, PIN_Y))
    for s in (-1, 1):
        x = s * ARM_X
        # cross channel for the setback arm
        body = body.cut(box(x - ARM_W / 2 - 0.2, x + ARM_W / 2 + 0.2, -RAIL_W / 2 - 1, RAIL_W / 2 + 1,
                            END_T - ARM_T, END_T + 1))
        # M5 bolt + hex head pocket from below
        body = body.cut(cyl(5.5, -1, END_T + 1, x, 0))
        body = body.cut(cq.Workplane("XY").center(x, 0).polygon(6, 8.3 / 0.866).extrude(4.0))
    # markers: labels, ticks and centre arrow (cut from body, kept as inlay parts)
    marks = []
    for x, lab in LABELS.items():
        for s in (-1, 1):
            marks.append(text(lab, 4.2, s * x, LABEL_Y, RAIL_T))
    for x in STEPS:
        marks.append(box(x - 0.4, x + 0.4, -RAIL_W / 2 + 0.8, -RAIL_W / 2 + 2.6, RAIL_T - INLAY, RAIL_T))
    marks.append(tri(0, LABEL_Y - 2.2, RAIL_T, 5.0))
    marks.append(text("NexGen3D", 3.6, -122, LABEL_Y, RAIL_T))
    marks.append(text("C-C mm", 3.6, 122, LABEL_Y, RAIL_T))
    inl = marks[0]
    for m in marks[1:]:
        inl = inl.union(m)
    body = body.cut(inl)
    return body, inl


# ---------------- handle jig: bushing carrier ----------------
def carrier():
    plate = box(-CAR_X, CAR_X, CAR_Y0, CAR_Y1, RAIL_T, RAIL_T + CAR_T).edges("|Z").fillet(2.5)
    plate = plate.faces(">Z").edges().fillet(1.0)
    key = box(-KEY_X, KEY_X, -KEY_Y, KEY_Y, 0.0, RAIL_T + 0.5).edges("|Z").fillet(KEY_Y - 0.01)
    body = plate.union(key)
    body = body.cut(cyl(BUSH_OD, -1, RAIL_T + CAR_T + 1))
    body = body.cut(cyl(PIN_HOLE_CAR, RAIL_T - 1, RAIL_T + CAR_T + 1, 0, PIN_Y))
    # grip grooves on the two ends
    for s in (-1, 1):
        for k in range(3):
            y = 0 + 5 * k
            body = body.cut(box(s * CAR_X - 0.8, s * CAR_X + 0.8, y - 0.6 + 2, y + 0.6 + 2,
                                RAIL_T + 1.5, RAIL_T + CAR_T + 1))
    ztop = RAIL_T + CAR_T
    inl = tri(0, CAR_Y0 + 0.6, ztop, 5.0, up=False).union(
        box(-0.4, 0.4, CAR_Y0 + 0.3, -5.5, ztop - INLAY, ztop))
    body = body.cut(inl)
    return body, inl


def index_pin():
    knob = cyl(10, 0, 5)
    for k in range(10):
        import math
        a = 2 * math.pi * k / 10
        knob = knob.cut(cyl(1.6, -1, 6, 5.2 * math.cos(a), 5.2 * math.sin(a)))
    shaft = cyl(PIN_D, 5, 5 + 13)          # carrier 6 + rail 8 = 14 incl. tip: ends flush with the wood face
    tip = cq.Workplane("XY").workplane(offset=18).circle(PIN_D / 2).workplane(offset=1.0).circle(PIN_D / 2 - 0.6).loft()
    return knob.union(shaft).union(tip)


# ---------------- handle jig: setback arm with fence lip ----------------
def arm():
    """Built in its own frame: s (distance from lip face) along +Y, lip face at y=0,
    arm top at z=0 (flush with end-block top), wood surface at z=-(END_T-0)."""
    wood = -END_T
    a = box(-ARM_W / 2, ARM_W / 2, 0, ARM_LEN, -ARM_T, 0)
    lip = box(-ARM_W / 2, ARM_W / 2, -LIP_T, 0, wood - LIP_DROP, 0)
    body = a.union(lip).edges("|Z").fillet(1.5)
    # adjustment slot: bolt sits at s = d
    slot = box(-2.8, 2.8, D_MIN, D_MAX, -ARM_T - 1, 1).edges("|Z").fillet(2.79)
    body = body.cut(slot)
    # scale: rail -Y edge is 20 mm from the bushing line, so reading d happens at s = d - 20
    marks = []
    for d in range(int(D_MIN), int(D_MAX) + 1, 5):
        s = d - RAIL_W / 2
        L = 3.5 if d % 10 == 0 else 2.0
        marks.append(box(ARM_W / 2 - L, ARM_W / 2, s - 0.35, s + 0.35, -0.5, 0.01))
        if d % 10 == 0 and d < D_MAX:
            marks.append(text(str(d), 3.0, -ARM_W / 2 + 4.2, s + 0.1, 0.0, 0.5, rot=-90))
    m = marks[0]
    for k in marks[1:]:
        m = m.union(k)
    return body.cut(m)


def knob():
    import math
    k = cyl(22, 0, 10)
    for i in range(6):
        a = 2 * math.pi * i / 6
        k = k.cut(cyl(7, -1, 11, 13.2 * math.cos(a), 13.2 * math.sin(a)))
    k = k.edges(">Z").fillet(1.2)
    k = k.cut(cyl(5.5, -1, 11))
    k = k.cut(cq.Workplane("XY").polygon(6, 8.3 / 0.866).extrude(4.4))
    return k


# ---------------- hinge-cup guide ----------------
def hinge_guide():
    """Door face is z=0 with the door below; door edge face at y=0 (door is y>0)."""
    blk = box(-HG_X, HG_X, -LIP_T, HG_Y, 0, HG_T).edges("|Z").fillet(3)
    lip = box(-HG_X, HG_X, -LIP_T, 0, -LIP_DROP, 0.5).edges("|Z").fillet(1.5)
    body = blk.union(lip)
    body = body.cut(cyl(CUP_D, -LIP_DROP - 1, HG_T + 1, 0, CUP_C))
    body = body.cut(cyl(CUP_D + 3, HG_T - 1.2, HG_T + 1, 0, CUP_C))          # lead-in chamfer step
    for sx in (-1, 1):
        body = body.cut(cyl(2.6, -1, HG_T + 1, sx * 22.5, CUP_C + 9.5))      # 45 / 9.5 screw pattern
        body = body.cut(cyl(2.6, -1, HG_T + 1, sx * 24.0, CUP_C + 6.0))      # 48 / 6 screw pattern
        # shim peg holes in the lip face
        body = body.cut(cq.Workplane("XZ").workplane(offset=0).center(sx * 25, -6).circle(1.55).extrude(4.5))
    # V-notches on the far edge and on both sides = cup centre line, for a pencil mark
    for p in ((0, HG_Y), ):
        body = body.cut(cq.Workplane("XY").center(*p).polygon(4, 6).extrude(HG_T + 1).translate((0, 0, -0.5)))
    for sx in (-1, 1):
        body = body.cut(cq.Workplane("XY").center(sx * HG_X, CUP_C).polygon(4, 6).extrude(HG_T + 1).translate((0, 0, -0.5)))
    marks = [text("35 mm", 4.0, 0, CUP_C + 21.8, HG_T),
             text("45/9.5", 3.0, -30, CUP_C + 15.0, HG_T),
             text("48/6", 3.0, 31, CUP_C + 0.5, HG_T),
             text("K3", 4.0, -31, 5.0, HG_T),
             text("NG3D", 3.2, 31, 5.0, HG_T)]
    inl = marks[0]
    for m in marks[1:]:
        inl = inl.union(m)
    body = body.cut(inl)
    return body, inl


def shim(t):
    """Flat shim in print orientation: XY = lip face plane, z = thickness. Pegs point up."""
    s = box(-35, 35, 0, 10, 0, t).edges("|Z").fillet(2)
    for sx in (-1, 1):
        s = s.union(cyl(2.9, t, t + 3.6, sx * 25, 6))
    lab = f"K{3 + t}"
    s = s.cut(text(lab, 5.0, 0, 5, t, min(0.4, t - 0.4) if t > 1 else 0.4))
    return s


def fit_coupon():
    c = box(0, 52, 0, 16, 0, 12).edges("|Z").fillet(2)
    for i, d in enumerate((7.8, 7.9, 8.0, 8.1)):
        c = c.cut(cyl(d, -1, 13, 7 + 12.5 * i, 9))
        c = c.cut(text(f"{d:.1f}", 2.8, 7 + 12.5 * i, 2.6, 12, 0.5))
    return c


if __name__ == "__main__":
    def save(name, shp):
        cq.exporters.export(shp, os.path.join(OUT, name + ".stl"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(shp, os.path.join(OUT, name + ".step"))
        print("saved", name)
    r, ri = rail();          save("rail_body", r); save("rail_markers", ri)
    c, ci = carrier();       save("carrier_body", c); save("carrier_markers", ci)
    save("index_pin", index_pin())
    save("setback_arm", arm())
    save("knob_m5", knob())
    h, hi = hinge_guide();   save("hinge_guide_body", h); save("hinge_guide_markers", hi)
    for t in (1, 2, 3):
        save(f"shim_K{3 + t}", shim(t))
    save("bushing_fit_coupon", fit_coupon())
