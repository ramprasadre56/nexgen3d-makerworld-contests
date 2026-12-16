"""Truck roof rack + light bar (adjustable, magnet mount).
Design decisions by Ramprasad: adjustable fit for any truck roof (~50-90 mm wide),
6x2 mm magnet mounting, two light-bar options (real 3 mm LEDs / printed AMS lenses).
All dimensions in mm. Every part prints flat without supports.
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------- parameters ----------------
TOL = 0.2            # sliding clearance per side
# basket
B_L, B_W = 80.0, 56.0     # basket length (x, front-back) and width (y)
WALL, WALL_H = 2.4, 9.0
FLOOR_T = 2.0
WIN_Z0, WIN_Z1 = 3.0, 7.0  # side window cut-outs (rack-rail look)
# cross bars (feet slide along these)
BAR_SPAN = 100.0          # total bar length across the truck (y)
BAR_W, BAR_H = 10.0, 5.0
BAR_X = 25.0              # bars at x = +/-25
# dovetail slot in bar underside
DT_MOUTH, DT_TOP, DT_DEPTH = 4.0, 6.0, 3.0
# feet
FOOT_X, FOOT_Y, FOOT_H = 12.0, 10.0, 7.0
MAG_D, MAG_H = 6.0, 2.0
MAG_POCKET_D, MAG_POCKET_H = MAG_D + 0.3, MAG_H + 0.2
# roof pads
PAD = 14.0
PAD_T = 3.0
# light bar
LB_LEN, LB_DEPTH, LB_H = 52.0, 8.0, 11.0
N_LEDS, LED_PITCH = 5, 9.0
LED_HOLE = 3.1


def basket_rack():
    # floor lattice
    floor = cq.Workplane("XY").box(B_L, B_W, FLOOR_T, centered=(True, True, False))
    # slots in floor (leave 3 mm slats)
    slot_w, slat = 7.0, 3.0
    n = int((B_L - 2 * WALL) // (slot_w + slat))
    x0 = -((n - 1) * (slot_w + slat)) / 2
    for i in range(n):
        x = x0 + i * (slot_w + slat)
        floor = floor.cut(
            cq.Workplane("XY").box(slot_w, B_W - 2 * WALL - 6, FLOOR_T, centered=(True, True, False)).translate((x, 0, 0)))
    # perimeter walls
    outer = cq.Workplane("XY").box(B_L, B_W, WALL_H, centered=(True, True, False))
    inner = cq.Workplane("XY").box(B_L - 2 * WALL, B_W - 2 * WALL, WALL_H, centered=(True, True, False))
    walls = outer.cut(inner)
    # window cut-outs along long sides (y walls) and short sides (x walls)
    win_h = WIN_Z1 - WIN_Z0
    for (L, axis) in ((B_L, "x"), (B_W, "y")):
        nwin = 4 if axis == "x" else 3
        post = 3.0
        win_len = (L - 2 * WALL - (nwin + 1) * post) / nwin
        start = -L / 2 + WALL + post + win_len / 2
        for i in range(nwin):
            c = start + i * (win_len + post)
            if axis == "x":
                cutter = cq.Workplane("XY").box(win_len, B_W + 2, win_h, centered=(True, True, False)).translate((c, 0, WIN_Z0))
            else:
                cutter = cq.Workplane("XY").box(B_L + 2, win_len, win_h, centered=(True, True, False)).translate((0, c, WIN_Z0))
            walls = walls.cut(cutter)
    rack = floor.union(walls)
    # cross bars with dovetail slot underneath (open at both ends)
    for sx in (-BAR_X, BAR_X):
        bar = cq.Workplane("XY").box(BAR_W, BAR_SPAN, BAR_H, centered=(True, True, False)).translate((sx, 0, 0))
        bar = bar.edges("|Y and >Z").fillet(1.2)
        rack = rack.union(bar)
        # dovetail profile in XZ, extruded along Y
        prof = (cq.Workplane("XZ").polyline([
            (sx - DT_MOUTH / 2, -0.01), (sx + DT_MOUTH / 2, -0.01),
            (sx + DT_TOP / 2, DT_DEPTH), (sx - DT_TOP / 2, DT_DEPTH)]).close()
            .extrude(BAR_SPAN / 2 + 1, both=True))
        rack = rack.cut(prof)
        # end stops: small bumps so feet can't slide off the outer ends by accident? keep open; add chamfer lead-in
    return rack


def foot():
    body = cq.Workplane("XY").box(FOOT_X, FOOT_Y, FOOT_H, centered=(True, True, False))
    body = body.edges("|Z").fillet(1.5)
    # magnet pocket in the bottom
    body = body.cut(cq.Workplane("XY").circle(MAG_POCKET_D / 2).extrude(MAG_POCKET_H))
    # dovetail tongue on top (runs along Y, the bar direction)
    m, t, h = DT_MOUTH - 2 * TOL, DT_TOP - 2 * TOL, DT_DEPTH - 0.2
    tongue = (cq.Workplane("XZ").polyline([(-m / 2, FOOT_H), (m / 2, FOOT_H), (t / 2, FOOT_H + h), (-t / 2, FOOT_H + h)])
              .close().extrude(FOOT_Y / 2, both=True))
    return body.union(tongue)


def roof_pad():
    pad = cq.Workplane("XY").box(PAD, PAD, PAD_T, centered=(True, True, False))
    pad = pad.edges(">Z").chamfer(0.8)
    pad = pad.cut(cq.Workplane("XY").circle(MAG_POCKET_D / 2).extrude(MAG_POCKET_H).translate((0, 0, PAD_T - MAG_POCKET_H)))
    return pad


def light_bar_body(groove=True):
    # local: x 0 (back) .. LB_DEPTH (front), y along bar, z 0 (bottom) .. LB_H
    b = cq.Workplane("XY").box(LB_DEPTH, LB_LEN, LB_H, centered=(False, True, False))
    b = b.edges("|Y and >Z").fillet(2.0)
    b = b.edges("|X").fillet(1.5)
    # groove that sits over the basket's front wall top rail
    g = WALL + 2 * TOL
    b = b.cut(cq.Workplane("XY").box(g, LB_LEN + 2, 4.0, centered=(True, True, False)).translate((LB_DEPTH / 2, 0, 0)))
    return b


def led_ys():
    return [(-(N_LEDS - 1) / 2 + i) * LED_PITCH for i in range(N_LEDS)]


def light_bar_led():
    b = light_bar_body()
    zc = 7.25
    # internal wire channel along the bar
    ch_x0, ch_x1, ch_z0, ch_z1 = 1.5, 5.5, 5.5, 9.0
    b = b.cut(cq.Workplane("XY").box(ch_x1 - ch_x0, LB_LEN - 6, ch_z1 - ch_z0, centered=(False, True, False))
              .translate((ch_x0, 0, ch_z0)))
    # LED holes from the front face into the channel
    for y in led_ys():
        b = b.cut(cq.Workplane("YZ").circle(LED_HOLE / 2).extrude(LB_DEPTH - ch_x0 + 1).translate((ch_x0 - 0.5, y, zc)))
    # wire exit through the back face at one end
    y_exit = -(LB_LEN - 6) / 2 + 2.5
    b = b.cut(cq.Workplane("YZ").circle(1.6).extrude(ch_x0 + 1).translate((-0.5, y_exit, zc)))
    return b


LENS_D, LENS_IN, LENS_PROUD = 4.0, 1.6, 0.4


def light_bar_lens_body():
    b = light_bar_body()
    zc = 7.25
    for y in led_ys():
        b = b.cut(cq.Workplane("YZ").circle(LENS_D / 2).extrude(LENS_IN + 0.01).translate((LB_DEPTH - LENS_IN, y, zc)))
    return b


def lenses():
    zc = 7.25
    out = None
    for y in led_ys():
        l = cq.Workplane("YZ").circle(LENS_D / 2).extrude(LENS_IN + LENS_PROUD).translate((LB_DEPTH - LENS_IN, y, zc))
        out = l if out is None else out.union(l)
    return out


if __name__ == "__main__":
    parts = {
        "rack_basket": basket_rack(),
        "foot": foot(),
        "roof_pad": roof_pad(),
        "lightbar_LED": light_bar_led(),
        "lightbar_lens_body": light_bar_lens_body(),
        "lightbar_lenses": lenses(),
    }
    for name, wp in parts.items():
        cq.exporters.export(wp, os.path.join(OUT, f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = wp.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, vol {wp.val().Volume()/1000:.2f} cm3, valid={wp.val().isValid()}")
