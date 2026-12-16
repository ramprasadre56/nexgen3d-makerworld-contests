"""NexGen3D Modular Maker Watch - swappable twist-lock bezels.
Design direction by Ramprasad (NexGen3D): modular watch with twist-lock bezel ring
and quick-swap TPU strap, built around Bambu Lab's ZC037 movement kit and 40.5 mm
domed crystal. Dimensions from Bambu's published 2D drawings / reference models.
All units mm. Case frame: z=0 = case back outer face (wrist side), +x = 3 o'clock
(crown), +y = 12 o'clock.
"""
import math, os, sys
import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------- stack heights ----------------
BACK_T   = 1.4            # case back thickness (recess depth)
MOV_T    = 3.16           # ZC037 movement thickness (drawing/STEP)
Z_MOV_TOP = BACK_T + 0.10 + MOV_T      # 4.66  movement dial-side face
DIAL_GAP = 0.40           # Bambu guide: movement to dial back
DIAL_T   = 0.80
Z_DIAL_BOT = Z_MOV_TOP + DIAL_GAP      # 5.06
Z_DIAL_TOP = Z_DIAL_BOT + DIAL_T       # 5.86
Z_CRYSTAL  = Z_DIAL_TOP + 0.04         # 5.90 crystal base plane
CRYSTAL_D  = 40.5
Z_RIM      = Z_CRYSTAL + 1.30          # 7.20 case rim top
STEM_Z     = Z_MOV_TOP - 1.10          # stem axis (1.1 below dial-side face)

# ---------------- radii ----------------
R_CASE     = 22.5
R_CAVITY   = 17.6         # below dial
R_DIAL_B   = 19.10        # dial bore
R_DIAL     = 19.00
R_CRYS     = CRYSTAL_D / 2 + 0.0   # 20.25 bore (tune +/-0.05 for snap)
R_BACK     = 18.0         # case-back recess
# bezel bayonet
BZ_TOP     = Z_RIM + 1.8            # 9.0
BZ_SKIRT_Z = 5.40
R_BZ_OUT   = 23.5
R_SKIRT_IN = R_CASE + 0.15
TAB_Z0, TAB_Z1 = 5.45, 6.25
R_TAB_IN   = 21.85
GRV_Z0, GRV_Z1 = 5.35, 6.35
R_GRV      = 21.75
TAB_ARC    = 18.0         # degrees
TWIST      = 30.0
NOTCH_ANG  = [60.0, 180.0, 300.0]      # case notch centres
# lugs / strap
STRAP_W    = 20.0
LUG_GAP    = STRAP_W + 0.4
LUG_T      = 2.6
LUG_TIP_Y  = 28.0
PIN_Y      = 25.6
PIN_Z      = 2.8
LUG_H      = 5.0
LUG_HOLE_D = 1.9
# crown
CROWN_IN_R = 20.6          # crown inner face radius when pushed in
CROWN_HEAD_D, CROWN_SHANK_D = 3.2, 2.0
STEM_THREAD_START = 7.645  # radius where stem thread begins (drawing)


def sector(r_in, r_out, z0, z1, a0, a1):
    """annular sector between angles a0..a1 (deg, CCW from +x)."""
    ring = (cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(z1 - z0))
    R = r_out * 2 + 5
    pts = [(0, 0)]
    n = max(2, int(abs(a1 - a0) / 5) + 1)
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((R * math.cos(a), R * math.sin(a)))
    wedge = cq.Workplane("XY").workplane(offset=z0 - 1).polyline(pts).close().extrude(z1 - z0 + 2)
    return ring.intersect(wedge)


# ---------------- movement outline (from Bambu reference STEP) ----------------
def movement_outline_solid(step_path, z0, h, grow=0.15):
    mv = cq.importers.importStep(step_path)
    # movement frame: z=0 dial face, body to -3.16. Project body cross-sections.
    faces = []
    for zz in (-0.3, -1.0, -1.8, -2.4, -2.75):
        sec = mv.section(zz)
        for f in sec.faces().vals():
            bb = f.BoundingBox()
            if bb.xmax > 9.0:      # skip the stem
                continue
            faces.append(f)
    solid = None
    for f in faces:
        e = cq.Workplane("XY").add(f).wires().toPending().extrude(1.0)
        s = e.val()
        solid = s if solid is None else solid.fuse(s)
    # 2D hull-ish: offset by extruding outer wire of fused shape
    solid = solid.clean()
    bb = solid.BoundingBox()
    print("movement footprint", round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2))
    # make a prism of the footprint and grow it
    top = cq.Workplane("XY").add(solid).faces(">Z").wires().vals()
    outer = max(top, key=lambda w: w.BoundingBox().xlen * w.BoundingBox().ylen)
    off = outer.offset2D(grow, "arc")[0]
    prism = cq.Workplane("XY").workplane(offset=z0).add(cq.Face.makeFromWires(off.translate(cq.Vector(0, 0, -off.BoundingBox().zmin + z0)))).wires().toPending().extrude(h)
    return prism


def case(mount_cut):
    body = cq.Workplane("XY").circle(R_CASE).extrude(Z_RIM)
    body = body.edges(">Z").fillet(0.6)
    # lugs
    for sy in (1, -1):
        for sx in (1, -1):
            x0 = LUG_GAP / 2 if sx > 0 else -(LUG_GAP / 2 + LUG_T)
            y0 = 16.0 if sy > 0 else -LUG_TIP_Y
            lug = (cq.Workplane("XY").box(LUG_T, LUG_TIP_Y - 16.0, LUG_H, centered=False)
                   .translate((x0, y0, 0)))
            lug = lug.edges("|X and >Z").fillet(1.2)
            body = body.union(lug)
    # crown guards + cradle under the crown
    for gy in (2.0, -3.6):
        g = cq.Workplane("XY").box(3.0, 1.6, 5.2 - 1.2, centered=False).translate((21.4, gy, 1.2))
        body = body.union(g.edges("|Y and >X").fillet(0.6))
    cradle = cq.Workplane("XY").box(2.6, 3.6, STEM_Z - CROWN_HEAD_D / 2 - 0.25, centered=False).translate((21.4, -1.8, 0))
    body = body.union(cradle)
    # --- interior ---
    body = body.cut(cq.Workplane("XY").circle(R_BACK).extrude(BACK_T))                    # back recess
    body = body.cut(cq.Workplane("XY").workplane(offset=BACK_T - 0.01).circle(R_CAVITY).extrude(Z_DIAL_BOT - BACK_T + 0.01))
    body = body.cut(cq.Workplane("XY").workplane(offset=Z_DIAL_BOT).circle(R_DIAL_B).extrude(Z_CRYSTAL - Z_DIAL_BOT))
    body = body.cut(cq.Workplane("XY").workplane(offset=Z_CRYSTAL).circle(R_CRYS).extrude(Z_RIM - Z_CRYSTAL + 1))
    # crystal snap relief (bead sits 1.0 above crystal base)
    body = body.cut(cq.Workplane("XY").workplane(offset=Z_CRYSTAL + 0.85).circle(R_CRYS + 0.2).extrude(0.3))
    # dial anti-rotation notch at 9 o'clock
    body = body.cut(cq.Workplane("XY").box(1.2, 2.2, Z_CRYSTAL - Z_DIAL_BOT, centered=(False, True, False))
                    .translate((-R_DIAL_B - 0.9, 0, Z_DIAL_BOT)))
    # stem hole + crown shank bore at 3 o'clock
    body = body.cut(cq.Workplane("YZ").circle(0.7).extrude(R_CASE + 4).translate((R_CAVITY - 1, 0, STEM_Z)))
    body = body.cut(cq.Workplane("YZ").circle(CROWN_SHANK_D / 2 + 0.3).extrude(R_CASE + 4).translate((CROWN_IN_R - 1.0, 0, STEM_Z)))
    # bezel bayonet: groove arcs + entry notches
    for a in NOTCH_ANG:
        body = body.cut(sector(R_GRV, R_CASE + 1, GRV_Z0, GRV_Z1, a - TWIST - TAB_ARC / 2 - 2, a + TAB_ARC / 2 + 0.3))
        body = body.cut(sector(R_GRV, R_CASE + 1, GRV_Z1 - 0.01, Z_RIM + 1, a - TAB_ARC / 2 - 0.3, a + TAB_ARC / 2 + 0.3))
    # case-back bayonet in the back recess wall
    for a in NOTCH_ANG:
        body = body.cut(sector(R_BACK - 0.01, R_BACK + 0.7, 0.45, 1.15, a - TWIST - 12, a + 10.3))
        body = body.cut(sector(R_BACK - 0.01, R_BACK + 0.7, -0.1, 0.46, a - 10.3, a + 10.3))
    # lug holes (blind, on inner lug faces)
    for sy in (1, -1):
        for sx in (1, -1):
            x_face = sx * LUG_GAP / 2
            h = cq.Workplane("YZ").circle(LUG_HOLE_D / 2).extrude(1.5)
            h = h.translate((x_face - (0 if sx > 0 else 1.5), sy * PIN_Y, PIN_Z)) if sx < 0 else h.translate((x_face, sy * PIN_Y, PIN_Z))
            body = body.cut(h)
    return body


def case_back():
    d = cq.Workplane("XY").circle(R_BACK - 0.12).extrude(BACK_T)
    for a in NOTCH_ANG:
        tab = sector(R_BACK - 0.5, R_BACK + 0.55, 0.5, 1.1, a - 10 - TWIST, a + 10 - TWIST)
        d = d.union(tab)
    # coin/twist slots on the outside
    for ang in (0, 90):
        slot = cq.Workplane("XY").box(16, 1.4, 0.6, centered=(True, True, False)).rotate((0, 0, 0), (0, 0, 1), ang)
        d = d.cut(slot)
    # NexGen3D mark
    try:
        txt = cq.Workplane("XY").text("NEXGEN3D", 2.4, 0.3, kind="bold", halign="center", valign="center").mirror("YZ").translate((0, -9, 0))
        d = d.cut(txt)
    except Exception as e:
        print("text skipped", e)
    return d


def tpu_mount(outline):
    ring = cq.Workplane("XY").workplane(offset=BACK_T).circle(R_CAVITY - 0.2).extrude(Z_MOV_TOP - 0.25 - BACK_T)
    ring = ring.cut(outline)
    # extra clearance around the drive coil (9 o'clock side, -x)
    ring = ring.cut(cq.Workplane("XY").box(1.6, 9.0, 10, centered=(False, True, False)).translate((-6.95, 0, 0)))
    # stem slot at 3 o'clock, open towards the case back
    ring = ring.cut(cq.Workplane("XY").box(12, 2.2, STEM_Z + 1.0 - BACK_T, centered=(False, True, False)).translate((6.0, 0, BACK_T - 0.1)))
    # tweezer notch for stem removal access
    ring = ring.cut(cq.Workplane("XY").box(4, 4, 10, centered=(True, True, False)).translate((8.5, 6.0, 0)))
    return ring


def dial():
    d = cq.Workplane("XY").circle(R_DIAL).circle(0.9).extrude(DIAL_T)     # centre hole 1.8 (Bambu guide)
    key = cq.Workplane("XY").box(0.75, 2.0, DIAL_T, centered=(False, True, False)).translate((-R_DIAL - 0.7, 0, 0))
    return d.union(key)


def dial_inlay():
    """flush colour markers on the dial face (dial printed face-down)."""
    depth = 0.4
    z0 = DIAL_T - depth
    out = None
    def add(w):
        nonlocal out
        out = w if out is None else out.union(w)
    for i in range(12):
        ang = 90 - i * 30
        if i == 0:
            for dx in (-0.85, 0.85):
                b = cq.Workplane("XY").box(1.0, 3.2, depth, centered=(True, False, False)).translate((dx, 14.8, z0))
                add(b)
            continue
        L = 3.0 if i % 3 == 0 else 2.0
        w = 1.4 if i % 3 == 0 else 0.9
        b = (cq.Workplane("XY").box(w, L, depth, centered=(True, False, False)).translate((0, 18.0 - L, z0))
             .rotate((0, 0, 0), (0, 0, 1), ang - 90))
        add(b)
    # minute track ring
    add(cq.Workplane("XY").workplane(offset=z0).circle(18.55).circle(18.05).extrude(depth))
    return out


def dial_with_pockets():
    return dial().cut(dial_inlay())


def bezel_body(shape="round"):
    zr0, zr1 = Z_RIM, BZ_TOP
    if shape == "facet":
        af = 2 * R_BZ_OUT + 0.4
        top = cq.Workplane("XY").workplane(offset=zr0).polygon(12, af / math.cos(math.radians(15))).extrude(zr1 - zr0)
        top = top.rotate((0, 0, 0), (0, 0, 1), 15)
    else:
        top = cq.Workplane("XY").workplane(offset=zr0).circle(R_BZ_OUT).extrude(zr1 - zr0)
    # conical bore that clears the domed crystal and keeps it captive
    cone = cq.Solid.makeCone(20.50, 20.15, zr1 - zr0 + 0.002, pnt=cq.Vector(0, 0, zr0 - 0.001))
    top = top.cut(cq.Workplane("XY").add(cone))
    top = top.faces(">Z").edges().fillet(0.5) if shape == "round" else top
    skirt = cq.Workplane("XY").workplane(offset=BZ_SKIRT_Z).circle(R_BZ_OUT).circle(R_SKIRT_IN).extrude(zr0 - BZ_SKIRT_Z + 0.01)
    if shape == "facet":
        poly = cq.Workplane("XY").workplane(offset=BZ_SKIRT_Z).polygon(12, (2 * R_BZ_OUT + 0.4) / math.cos(math.radians(15))).extrude(zr0 - BZ_SKIRT_Z + 0.01).rotate((0, 0, 0), (0, 0, 1), 15)
        skirt = poly.cut(cq.Workplane("XY").workplane(offset=BZ_SKIRT_Z - 1).circle(R_SKIRT_IN).extrude(5))
    b = top.union(skirt)
    for a in NOTCH_ANG:
        b = b.union(sector(R_TAB_IN, R_SKIRT_IN + 0.05, TAB_Z0, TAB_Z1, a - TWIST - TAB_ARC / 2, a - TWIST + TAB_ARC / 2))
    if shape == "round":
        # 60 grip flutes on the outer edge
        for i in range(60):
            a = math.radians(i * 6)
            fl = cq.Workplane("XY").workplane(offset=zr0 + 0.3).circle(0.45).extrude(zr1 - zr0).translate((R_BZ_OUT * math.cos(a), R_BZ_OUT * math.sin(a), 0))
            b = b.cut(fl)
    return b


def bezel_inlay(shape="round"):
    depth = 0.4
    z0 = BZ_TOP - depth
    out = None
    def add(w):
        nonlocal out
        out = w if out is None else out.union(w)
    # 12 o'clock triangle
    tri = cq.Workplane("XY").workplane(offset=z0).polyline([(-1.3, 22.9), (1.3, 22.9), (0, 20.9)]).close().extrude(depth)
    add(tri)
    if shape == "round":
        for i in range(1, 12):
            ang = 90 - i * 30
            L = 1.8 if i % 3 == 0 else 1.1
            w = 1.2 if i % 3 == 0 else 0.8
            b = (cq.Workplane("XY").box(w, L, depth, centered=(True, False, False)).translate((0, 22.8 - L, z0))
                 .rotate((0, 0, 0), (0, 0, 1), ang - 90))
            add(b)
    else:
        for i in range(1, 12):
            ang = math.radians(90 - i * 30)
            r = 1.0 if i % 3 == 0 else 0.7
            add(cq.Workplane("XY").workplane(offset=z0).circle(r).extrude(depth).translate((21.95 * math.cos(ang), 21.95 * math.sin(ang), 0)))
    return out


def bezel(shape):
    return bezel_body(shape).cut(bezel_inlay(shape))


def crown():
    # local: axis along +z; shank end at z=0 (faces the case), head outward
    shank_l, head_l = 2.4, 2.8
    c = cq.Workplane("XY").circle(CROWN_SHANK_D / 2).extrude(shank_l)
    head = cq.Workplane("XY").workplane(offset=shank_l).circle(CROWN_HEAD_D / 2).extrude(head_l)
    head = head.faces(">Z").edges().fillet(0.4)
    for i in range(12):
        a = math.radians(i * 30)
        head = head.cut(cq.Workplane("XY").workplane(offset=shank_l + 0.4).circle(0.3).extrude(head_l)
                        .translate((CROWN_HEAD_D / 2 * math.cos(a), CROWN_HEAD_D / 2 * math.sin(a), 0)))
    c = c.union(head)
    c = c.cut(cq.Workplane("XY").circle(0.55).extrude(4.5))                  # 1.1 mm for 0.4 nozzle (Bambu guide)
    return c


def crown_guide():
    L = CROWN_IN_R - STEM_THREAD_START     # thread start -> crown inner face
    blk = cq.Workplane("XY").box(L + 8, 7, 3, centered=False).translate((-8, -3.5, 0))
    blk = blk.cut(cq.Workplane("XY").box(L + 10, 1.25, 1.0, centered=False).translate((-9, -0.625, 2.0)))
    # reference line where the thread starts (x=0); crown face goes flush with the far edge x=L
    blk = blk.cut(cq.Workplane("XY").box(0.6, 7.2, 0.5, centered=False).translate((-0.3, -3.6, 2.5)))
    return blk


def strap(kind):
    W, T = STRAP_W, 2.2
    def end_tube(body):
        R, PR = 1.3, 0.85
        tube = cq.Workplane("YZ").circle(R).extrude(W).translate((-W / 2, 0, R))
        body = body.union(tube)
        for sx in (1, -1):
            pin = cq.Workplane("YZ").circle(PR).extrude(1.1).translate(((W / 2) if sx > 0 else (-W / 2 - 1.1), 0, R))
            body = body.union(pin)
        return body
    if kind == "long":
        L = 125.0
        b = cq.Workplane("XY").box(W, L, T, centered=(True, False, False))
        b = b.edges("|Z and >Y").fillet(W / 2 - 0.01)
        for i in range(9):
            y = 58 + i * 7
            b = b.cut(cq.Workplane("XY").circle(1.2).extrude(T).translate((0, y, 0)))
    else:
        L = 78.0
        b = cq.Workplane("XY").box(W, L, T, centered=(True, False, False))
        b = b.edges("|Z and >Y").fillet(4)
        # pin-and-tuck stud
        b = b.union(cq.Workplane("XY").workplane(offset=T).circle(1.05).extrude(1.9).translate((0, L - 9, 0)))
        b = b.union(cq.Workplane("XY").workplane(offset=T + 1.9).circle(1.55).extrude(0.7).translate((0, L - 9, 0)))
    b = end_tube(b)
    return b


def keeper():
    k = cq.Workplane("XY").rect(STRAP_W + 3.6, 2 * 2.2 + 3.4).rect(STRAP_W + 0.6, 2 * 2.2 + 0.4).extrude(5.0)
    return k


if __name__ == "__main__":
    step = sys.argv[1]
    outline = movement_outline_solid(step, BACK_T - 1, 20, grow=0.15)
    parts = {
        "case": case(outline),
        "case_back": case_back(),
        "tpu_movement_mount": tpu_mount(outline),
        "dial_body": dial_with_pockets(),
        "dial_markers": dial_inlay(),
        "bezel_dive_body": bezel("round"),
        "bezel_dive_markers": bezel_inlay("round"),
        "bezel_facet_body": bezel("facet"),
        "bezel_facet_markers": bezel_inlay("facet"),
        "crown": crown(),
        "crown_depth_guide": crown_guide(),
        "strap_long": strap("long"),
        "strap_short": strap("short"),
        "strap_keeper": keeper(),
    }
    for n, wp in parts.items():
        v = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound([s for s in wp.vals()])
        bb = v.BoundingBox()
        cq.exporters.export(wp, os.path.join(OUT, n + ".stl"), tolerance=0.01, angularTolerance=0.05)
        cq.exporters.export(wp, os.path.join(OUT, n + ".step"))
        print(f"{n}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}  z[{bb.zmin:.2f},{bb.zmax:.2f}] vol {v.Volume():.1f} valid={v.isValid()}")
    print("Z_MOV_TOP", Z_MOV_TOP, "Z_DIAL_TOP", Z_DIAL_TOP, "Z_CRYSTAL", Z_CRYSTAL, "STEM_Z", STEM_Z, "crown guide L", CROWN_IN_R - STEM_THREAD_START)
