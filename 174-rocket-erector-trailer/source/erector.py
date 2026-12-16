"""Rocket Erector Trailer for the CyberBrick Truck Series (CyberHauler).

Parametric source. Units mm. Trailer frame: x forward (towards truck), y left, z up, ground z=0.
Coupling data (CyberHauler, reference drawing + community-checked):
  kingpin d6.0 x 5 mm, trailer underside 60.5 mm above ground,
  front corners within 64 mm of the kingpin, truck rear 83 mm behind kingpin,
  truck rear top (fenders) 54.2 mm, truck width 92 mm.
"""
import math, json, os, sys
import numpy as np
import manifold3d as m3
from manifold3d import Manifold as M, CrossSection as CS

m3.set_circular_segments(64) if hasattr(m3, "set_circular_segments") else None
SEG = 64

# ---------------------------------------------------------------- parameters
ZU = 60.5            # deck underside (coupling plate height)
T = 5.0              # deck thickness
ZD = ZU + T          # deck top 65.5
L_DECK = 250.0
W2 = 46.0            # half width
X_KP = 210.0         # kingpin x
KP_D, KP_L = 6.0, 5.0

X_H, Z_H = 22.0, ZD + 20.0       # erector hinge axis
A_LINK, C_LINK = 30.0, 6.0       # link lug on cradle frame (u, v)
DH = 14.0                        # slider pivot below hinge
L_LINK = 60.0
Z_S = Z_H - DH                   # slider pivot height (ZD+6)
Z_SCR = ZD + 8.0                 # screw axis
PITCH = 3.0
R_SCR, E_SCR = 4.5, 0.9          # eccentric-twist thread: root 3.6, crest 5.4
CLR = 0.35                       # nut radial clearance
SL_LEN, SL_W2, SL_H = 24.0, 10.5, 16.0

PL_IN, PL_OUT = 15.5, 18.5       # cradle side plate |y|
KN_IN, KN_OUT = 19.0, 24.0       # hinge knuckles |y|
LK_IN, LK_OUT = 11.75, 14.75     # link plane |y|
R_ROCK = 13.0
V_ROCK = 16.0                    # rocket axis in cradle frame
U_ROCK0, U_ROCK1 = 6.0, 196.0
SADDLES = (45.0, 110.0, 175.0)

AXLES = (38.0, 86.0)
Z_AX = 21.0
R_WHEEL, W_WHEEL = 21.0, 13.0
FR_IN, FR_OUT = 30.0, 34.0       # bogie frame plate |y|
WH_IN = 35.2
X_LEG, Z_LEG = 150.0, ZD - 1.0   # landing-leg pivot (inside the deck edge curb)
CURB_H = 4.0

PIN_FREE, PIN_PRESS = 5.4, 4.85


# ---------------------------------------------------------------- helpers
def poly(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    if a < 0:
        pts = pts[::-1]
    return CS([[tuple(p) for p in pts]])

def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cyl_z(r, z0, z1, x=0, y=0, seg=SEG, r2=None):
    return M.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((x, y, z0))

def cyl_y(r, y0, y1, x, z, seg=SEG):
    # cylinder along +y from y0 to y1
    return M.cylinder(y1 - y0, r, r, seg).rotate((-90, 0, 0)).translate((x, y0, z))

def cyl_x(r, x0, x1, y, z, seg=SEG, r2=None):
    return M.cylinder(x1 - x0, r, r if r2 is None else r2, seg).rotate((0, 90, 0)).translate((x0, y, z))

def union(parts):
    parts = [p for p in parts if p is not None]
    return M.batch_boolean(parts, m3.OpType.Add)

def hexagon(af):
    r = af / math.sqrt(3)
    return CS([[(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]])

def thread(length, r, e, pitch, seg=48):
    cs = CS.circle(r, seg).translate((e, 0))
    turns = length / pitch
    return M.extrude(cs, length, int(turns * 24), -360.0 * turns)  # right-hand

def rounded_rect(w, h, r):
    return CS.square((w - 2 * r, h - 2 * r), True).offset(r, m3.JoinType.Round, 2.0, 24)

def snap_u_slot(x0, x1, zc, r_hole, wall, opening_deg=120):
    """U-shaped bearing block (open top) centred on y=0 at height zc, rising from deck top."""
    ro = r_hole + wall
    blk = box(x0, x1, -ro, ro, ZD - 0.01, zc)
    blk = blk + cyl_x(ro, x0, x1, 0, zc)
    blk = blk - cyl_x(r_hole, x0 - 1, x1 + 1, 0, zc)
    # top opening wedge (snap): chord narrower than the journal
    half = math.radians(opening_deg / 2)
    ow = 2 * r_hole * math.sin(half)
    blk = blk - box(x0 - 1, x1 + 1, -ow / 2, ow / 2, zc, zc + ro + 2)
    return blk


# ---------------------------------------------------------------- kinematics
def slider_x(theta_deg):
    th = math.radians(theta_deg)
    px = A_LINK * math.cos(th) - C_LINK * math.sin(th)
    pz = A_LINK * math.sin(th) + C_LINK * math.cos(th)
    dz = pz + DH
    return X_H + px + math.sqrt(L_LINK ** 2 - dz ** 2)

def cradle_xf(theta_deg):
    """4x3 affine: cradle frame (u -> x, y -> y, v -> z) rotated by theta about hinge."""
    th = math.radians(theta_deg)
    c, s = math.cos(th), math.sin(th)
    return [[c, 0, -s, X_H], [0, 1, 0, 0], [s, 0, c, Z_H]]


# ---------------------------------------------------------------- parts (built in assembly position, theta = 0)
def deck():
    d = box(0, L_DECK, -W2, W2, ZU, ZD)
    # chamfer the front corners a little (swing radius 64 to kingpin)
    for sy in (1, -1):
        cut = poly([[0, 0], [12, 0], [0, 12]]).extrude(T + CURB_H + 2).translate((0, 0, ZU - 1))
        cut = cut.mirror((1, 0, 0)).translate((L_DECK, 0, 0))
        d = d - (cut.mirror((0, 1, 0)).translate((0, W2, 0)) if sy > 0 else cut.translate((0, -W2, 0)))
    # edge curbs
    for sy in (1, -1):
        y0, y1 = (W2 - 3, W2) if sy > 0 else (-W2, -W2 + 3)
        d = d + box(2, L_DECK - 12, y0, y1, ZD - 0.01, ZD + CURB_H)
    # rear bumper / light bar
    d = d + box(0, 4, -W2, W2, ZD - 0.01, ZD + CURB_H)
    for sy in (1, -1):
        d = d - box(-0.1, 0.8, sy * 30 - 6, sy * 30 + 6, ZD + 0.8, ZD + CURB_H - 0.8)   # lamp recesses
    # slider key groove
    d = d - box(38, 126, -2.2, 2.2, ZD - 2.0, ZD + 0.1)
    # hinge knuckles
    for sy in (1, -1):
        y0, y1 = sorted((sy * KN_IN, sy * KN_OUT))
        k = box(X_H - 6, X_H + 6, y0, y1, ZD - 0.01, Z_H) + cyl_y(6, y0, y1, X_H, Z_H)
        k = k - cyl_y(PIN_FREE / 2, y0 - 1, y1 + 1, X_H, Z_H)
        d = d + k
    # screw bearing blocks (snap U-slots)
    d = d + snap_u_slot(34, 40, Z_SCR, 3.25, 2.2, 116)
    d = d + snap_u_slot(129, 135, Z_SCR, 3.25, 2.2, 116)
    d = d + snap_u_slot(222, 228, Z_SCR, 3.25, 2.2, 116)
    # kingpin socket (kingpin is a separate press-fit part)
    d = d - cyl_z(3.0 + 0.05, ZU - 1, ZD + 1, X_KP, 0)
    d = d - cyl_z(5.0, ZD - 1.6, ZD + 1, X_KP, 0)          # counterbore for flange
    # bogie-frame peg holes (blind, from underside)
    for sy in (1, -1):
        for x in (20, 62, 104):
            d = d - cyl_z(2.05, ZU - 1, ZU + 3.5, x, sy * (FR_IN + FR_OUT) / 2)
    # landing-leg pin holes (press) + detent dimples on the deck side faces
    for sy in (1, -1):
        y0, y1 = (W2 - 8, W2 + 1) if sy > 0 else (-W2 - 1, -W2 + 8)
        d = d - cyl_y(PIN_PRESS / 2, y0, y1, X_LEG, Z_LEG)
        for (dx, dz) in ((-3.5, 0.0), (0.0, -3.5)):
            d = d - M.sphere(1.0, 24).translate((X_LEG + dx, sy * W2, Z_LEG + dz))
    # cosmetic: deck planks (shallow grooves) between curbs, front zone only
    for i in range(8):
        y = -36 + i * 10.3
        if abs(y) < 26:
            continue
        d = d - box(140, 236, y - 0.4, y + 0.4, ZD - 0.4, ZD + 0.1)
    return d

def kingpin():
    return cyl_z(3.0, ZU - KP_L, ZD - 1.6, X_KP, 0) - box(X_KP - 4, X_KP + 4, -4, 4, ZU - KP_L - 1, ZU - KP_L) + \
        cyl_z(4.9, ZD - 1.6, ZD, X_KP, 0) + \
        cyl_z(3.0, ZU - KP_L - 0.0, ZU - KP_L + 0.6, X_KP, 0, r2=3.0)  # (tip chamfer added below)

def kingpin_part():
    body = cyl_z(3.0, ZU - KP_L + 0.6, ZD - 1.6, X_KP, 0)
    tip = cyl_z(2.4, ZU - KP_L, ZU - KP_L + 0.6, X_KP, 0, r2=3.0)
    flange = cyl_z(4.9, ZD - 1.6, ZD - 0.05, X_KP, 0)
    return body + tip + flange

def bogie_frame(sy):
    y0, y1 = sorted((sy * FR_IN, sy * FR_OUT))
    prof = poly([[9, ZU], [115, ZU], [115, ZU - 8], [104, 30], [96, 14], [28, 14], [20, 30], [9, ZU - 8]])
    p = prof.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))
    # lightening windows
    for (xa, xb) in ((48, 76),):
        p = p - box(xa, xb, y0 - 1, y1 + 1, 30, ZU - 6)
    for x in AXLES:
        yo0, yo1 = (y1, y1 + 1.0) if sy > 0 else (y0 - 1.0, y0)
        p = p + cyl_y(5.0, yo0 - 0.01, yo1 + 0.01, x, Z_AX)  # spacer boss (outer face)
        hx = hexagon(5.0 + 0.25).extrude(20).rotate((-90, 0, 0)).translate((x, y0 - 5, Z_AX))
        p = p - hx
    for x in (20, 62, 104):
        p = p + cyl_z(1.95, ZU - 0.01, ZU + 3.2, x, sy * (FR_IN + FR_OUT) / 2)
    return p

def axle(x):
    return hexagon(5.0).extrude(2 * 50.6).rotate((-90, 0, 0)).translate((x, -50.6, Z_AX))

def wheel(x, sy):
    y0 = sy * WH_IN
    yy0, yy1 = sorted((y0, y0 + sy * W_WHEEL))
    w = cyl_y(R_WHEEL, yy0, yy1, x, Z_AX, 96)
    # tread grooves
    for k in range(24):
        a = 360 * k / 24
        g = box(-0.7, 0.7, yy0 - 1, yy1 + 1, R_WHEEL - 1.2, R_WHEEL + 2).rotate((0, a, 0)).translate((x, 0, Z_AX))
        w = w - g
    # sidewall rim recess on outer face + hub
    face = yy1 if sy > 0 else yy0
    dirn = 1 if sy > 0 else -1
    rec = cyl_y(14.0, face - dirn * 2.0 if dirn > 0 else face, face if dirn > 0 else face + 2.0, x, Z_AX)
    w = w - rec
    w = w + cyl_y(7.0, *sorted((face - dirn * 2.0, face - dirn * 0.6)), x, Z_AX)
    for k in range(10):
        a = math.radians(36 * k)
        w = w - cyl_y(0.9, *sorted((face - dirn * 3.0, face + dirn * 0.1)), x + 10.5 * math.cos(a), Z_AX + 10.5 * math.sin(a), 16)
    w = w - cyl_y(3.1, yy0 - 1, yy1 + 1, x, Z_AX)            # bore 6.2 on hex 5 AF axle
    return w

def axle_cap(x, sy):
    y0 = sy * 48.4
    yy0, yy1 = sorted((y0, y0 + sy * 3.0))
    c = cyl_y(4.5, yy0, yy1, x, Z_AX)
    sock = hexagon(5.05).extrude(2.6).rotate((-90, 0, 0))
    sock = sock.translate((x, yy0 - 0.01, Z_AX)) if sy > 0 else sock.translate((x, yy1 - 2.59, Z_AX))
    return c - sock

def landing_leg(sy, deployed=True):
    # built deployed (pointing down), leg at |y| 46.3..50.3
    y0, y1 = sorted((sy * (W2 + 0.3), sy * (W2 + 4.3)))
    foot_z = 1.0
    leg = box(X_LEG - 4.5, X_LEG + 4.5, y0, y1, foot_z + 3, Z_LEG) + cyl_y(6.5, y0, y1, X_LEG, Z_LEG)
    leg = leg + box(X_LEG - 7, X_LEG + 7, y0 - (2 if sy > 0 else -1) * 0 , y1, foot_z, foot_z + 3)  # foot
    leg = leg - cyl_y(5.2 / 2, y0 - 1, y1 + 1, X_LEG, Z_LEG)
    # cross-brace look
    leg = leg - box(X_LEG - 2, X_LEG + 2, y0 - 1, y1 + 1, 14, 50)
    # detent bump (on inner face, 3.5 mm behind pivot)
    face = y0 if sy > 0 else y1
    leg = leg + M.sphere(0.8, 20).translate((X_LEG - 3.5, face, Z_LEG))
    if not deployed:
        leg = leg.translate((-X_LEG, 0, -Z_LEG)).rotate((0, -90, 0)).translate((X_LEG, 0, Z_LEG))
    return leg

def pin(y_head, y_tip, x, z, head_r=4.0, head_t=1.5, r=2.5):
    yy0, yy1 = sorted((y_head, y_tip))
    p = cyl_y(r, yy0, yy1, x, z)
    hy0, hy1 = (y_head, y_head + head_t) if y_head > y_tip else (y_head - head_t, y_head)
    return p + cyl_y(head_r, *sorted((hy0, hy1)), x, z)

# ---- erector cradle, built in its own frame (u -> x, v -> z), hinge at origin
def cradle_local():
    parts = []
    for sy in (1, -1):
        y0, y1 = sorted((sy * PL_IN, sy * PL_OUT))
        prof = poly([[-6, -6], [200, -6], [200, 12], [8, 12], [-6, 6]])
        pl = prof.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))
        pl = pl + cyl_y(6, y0, y1, 0, 0)
        pl = pl - cyl_y(PIN_PRESS / 2, y0 - 1, y1 + 1, 0, 0)
        # link stub (points inward) at (A, C)
        pl = pl + cyl_y(4.5, y0, y1, A_LINK, C_LINK)        # boss
        pl = pl - cyl_y(2.2, y0 - 1, y1 + 1, A_LINK, C_LINK) # link-pin hole (free)
        # weight-saving windows
        for (ua, ub) in ((52, 100), (120, 165)):
            pl = pl - box(ua, ub, y0 - 1, y1 + 1, -1.5, 7.5)
        parts.append(pl)
    # thrust plate (rocket base)
    tp = box(2, 6, -PL_OUT, PL_OUT, -6, V_ROCK + 12)
    tp = tp - cyl_x(3.0, 1, 7, 0, V_ROCK)                   # nozzle clearance hole
    parts.append(tp)
    # saddles: central web + 210 deg snap ring + side tabs
    for u in SADDLES:
        r_in, r_out = R_ROCK + 0.3, R_ROCK + 2.3
        ring = cyl_x(r_out, u - 1.5, u + 1.5, 0, V_ROCK) - cyl_x(r_in, u - 2, u + 2, 0, V_ROCK)
        # open top: remove 150 deg wedge centred on +v
        ang = math.radians(75)
        wedge = CS([[0, 0], [40 * math.sin(-ang), 40 * math.cos(ang)], [40 * math.sin(ang), 40 * math.cos(ang)]])
        wedge = CS([[0, 0], [-40 * math.sin(ang), 40 * math.cos(ang)], [-40, 40], [40, 40], [40 * math.sin(ang), 40 * math.cos(ang)]])
        wz = wedge.extrude(6).rotate((0, 90, 0))   # extrude along +x; local (a,b)->(y?,?)
        # build wedge explicitly in (y,v) plane instead
        wpts = [[0, 0], [-40 * math.sin(ang), 40 * math.cos(ang)], [-40, 45], [40, 45], [40 * math.sin(ang), 40 * math.cos(ang)]]
        wedge3 = poly(wpts).extrude(6)                         # in (X=y, Y=v), Z = extrusion
        wedge3 = M(wedge3.to_mesh()).transform([[0, 0, 1, u - 3], [1, 0, 0, 0], [0, 1, 0, V_ROCK]])
        ring = ring - wedge3
        web = box(u - 1.5, u + 1.5, -10.5, 10.5, -6, V_ROCK - r_in + 1.0) - cyl_x(r_in, u - 2, u + 2, 0, V_ROCK)
        tabs = box(u - 1.5, u + 1.5, 12.8, PL_IN + 0.01, 11, 20) + box(u - 1.5, u + 1.5, -PL_IN - 0.01, -12.8, 11, 20)
        tabs = tabs - cyl_x(r_in, u - 2, u + 2, 0, V_ROCK)
        parts.append(ring + web + tabs)
        # extend plates up to the tabs locally
        for sy in (1, -1):
            y0, y1 = sorted((sy * PL_IN, sy * PL_OUT))
            parts.append(box(u - 6, u + 6, y0, y1, 11, 20))
    return union(parts)

def link_local():
    # in the (along, across) plane, thickness along y
    prof = CS.batch_hull([CS.circle(3.6, 32), CS.circle(3.6, 32).translate((L_LINK, 0))])
    prof = prof - CS.circle(2.2, 32) - CS.circle(1.95, 32).translate((L_LINK, 0))   # slider end free, cradle end press
    return prof.extrude(LK_OUT - LK_IN)    # Z = thickness

def link_at(theta, sy):
    th = math.radians(theta)
    px = X_H + A_LINK * math.cos(th) - C_LINK * math.sin(th)
    pz = Z_H + A_LINK * math.sin(th) + C_LINK * math.cos(th)
    sx = slider_x(theta)
    ang = math.atan2(pz - Z_S, px - sx)
    k = link_local()   # (X along link, Y across, Z thickness)
    # map: local X -> direction (cos ang, 0, sin ang) from S; local Y -> (−sin, 0, cos); local Z -> y
    c, s = math.cos(ang), math.sin(ang)
    y0 = LK_IN if sy > 0 else -LK_OUT
    return k.transform([[c, -s, 0, sx], [0, 0, 1, y0], [s, c, 0, Z_S]])

def slider(theta=0.0):
    xc = slider_x(theta)
    s = box(xc - SL_LEN / 2, xc + SL_LEN / 2, -SL_W2, SL_W2, ZD + 0.3, ZD + 0.3 + SL_H)
    s = s + box(xc - SL_LEN / 2 + 2, xc + SL_LEN / 2 - 2, -1.8, 1.8, ZD - 1.7, ZD + 0.31)   # key
    for sy in (1, -1):
        s = s + cyl_y(2.0, *sorted((sy * (SL_W2 - 0.1), sy * 15.0)), xc, Z_S)
    # nut helix in phase with the screw helix (screw thread starts at x=41)
    nut = thread(150, R_SCR + CLR, E_SCR, PITCH).rotate((0, 90, 0)).translate((41 - 30, 0, Z_SCR))
    nut = nut ^ box(xc - SL_LEN / 2 - 1, xc + SL_LEN / 2 + 1, -10, 10, Z_SCR - 10, Z_SCR + 10)
    s = s - nut
    s = s - box(xc - 6, xc + 6, -SL_W2 - 1, SL_W2 + 1, ZD + 0.3 + SL_H - 3, ZD + 0.3 + SL_H + 1)  # grip notch (top)
    return s

def screw():
    # threaded section x 41..128, journals, collar with hex socket
    thr = thread(87, R_SCR, E_SCR, PITCH).rotate((0, 90, 0)).translate((41, 0, Z_SCR))
    j1 = cyl_x(3.0, 33, 41.2, 0, Z_SCR)
    j2 = cyl_x(3.0, 127.8, 136.2, 0, Z_SCR)
    collar = cyl_x(6.0, 136, 146, 0, Z_SCR)
    sock = hexagon(5.0 + 0.3).extrude(8.2).rotate((0, 90, 0)).translate((146 - 8.2 + 0.01, 0, Z_SCR))
    return thr + j1 + j2 + collar - sock

def drive_shaft():
    hexend = hexagon(5.0).extrude(8.0).rotate((0, 90, 0)).translate((138, 0, Z_SCR))
    shaft = cyl_x(4.0, 146.0, 216.1, 0, Z_SCR) + cyl_x(3.0, 216, 229.5, 0, Z_SCR)
    stop = cyl_x(5.0, 216, 221.6, 0, Z_SCR)
    knob = cyl_x(7.0, 229.3, 240, 0, Z_SCR, 48)
    for k in range(12):
        a = math.radians(30 * k)
        knob = knob - cyl_x(1.0, 229, 241, 7.0 * math.cos(a), Z_SCR + 7.0 * math.sin(a), 16)
    return hexend + shaft + stop + knob

def rocket_local():
    """Two-stage launcher, axis along +u at v=V_ROCK; returns (lower, upper, nose)."""
    def body(u0, u1, r=R_ROCK):
        return cyl_x(r, u0, u1, 0, V_ROCK, 72)
    lower = body(U_ROCK0, 106)
    # engine skirt detail
    lower = lower - cyl_x(9.0, U_ROCK0 - 0.1, U_ROCK0 + 1.5, 0, V_ROCK) + cyl_x(5.0, U_ROCK0, U_ROCK0 + 1.5, 0, V_ROCK, 32)
    # four fins at 45 degrees
    for k in range(4):
        a = (30, 150, 210, 330)[k]
        fin = poly([[0, 0], [13, 0], [17, 7], [0, 7]])          # (u, radial)
        f3 = fin.extrude(2.4).translate((0, 0, -1.2))
        f3 = M(f3.to_mesh()).transform([[1, 0, 0, U_ROCK0], [0, 0, 1, 0], [0, 1, 0, 0]])  # (u, radial->z, t->y)
        f3 = f3.translate((0, 0, R_ROCK - 0.5)).rotate((a, 0, 0)).translate((0, 0, V_ROCK))
        lower = lower + f3
    # stage rings (grooves)
    for u in (60.0, 102.0):
        lower = lower - (cyl_x(R_ROCK + 1, u, u + 0.8, 0, V_ROCK) - cyl_x(R_ROCK - 0.5, u - 1, u + 2, 0, V_ROCK))
    lower = lower + cyl_x(5.0, 105.99, 106 + 7.5, 0, V_ROCK, 32)       # peg (up when printed)
    upper = body(106, 166)
    upper = upper - cyl_x(5.2, 105.9, 106 + 8, 0, V_ROCK, 32)          # socket
    upper = upper - (cyl_x(R_ROCK + 1, 140, 140.8, 0, V_ROCK) - cyl_x(R_ROCK - 0.5, 139, 142, 0, V_ROCK))
    upper = upper + cyl_x(4.0, 165.99, 166 + 5.5, 0, V_ROCK, 32)       # peg into nose
    # ogive nose
    pts = [(0, 0)]
    N = 24
    for i in range(N + 1):
        t = i / N
        u = 30 * t
        r = R_ROCK * math.sqrt(max(0.0, 1 - t * t)) if t < 1 else 0.0
        r = R_ROCK * (1 - t ** 2.2) ** 0.55
        pts.append((r, u))
    pts.append((0, 30))
    nose = poly([[p[0], p[1]] for p in pts]).revolve(72)   # around Y axis of section -> Z
    nose = nose.rotate((0, 90, 0)).translate((166, 0, V_ROCK))
    nose = nose - cyl_x(4.2, 165.9, 166 + 6, 0, V_ROCK, 32)
    return lower, upper, nose


def place_cradle_frame(mf, theta):
    return mf.transform(cradle_xf(theta))


def assembly(theta=0.0, legs_deployed=False):
    parts = {}
    parts["deck"] = deck()
    parts["kingpin"] = kingpin_part()
    parts["frame_L"] = bogie_frame(1)
    parts["frame_R"] = bogie_frame(-1)
    for i, x in enumerate(AXLES):
        parts[f"axle_{i}"] = axle(x)
        for sy, nm in ((1, "L"), (-1, "R")):
            parts[f"wheel_{i}{nm}"] = wheel(x, sy)
            parts[f"cap_{i}{nm}"] = axle_cap(x, sy)
    for sy, nm in ((1, "L"), (-1, "R")):
        parts[f"leg_{nm}"] = landing_leg(sy, legs_deployed)
        parts[f"legpin_{nm}"] = pin(sy * (W2 + 4.6), sy * (W2 - 7.5), X_LEG, Z_LEG)
        parts[f"hingepin_{nm}"] = pin(sy * (KN_OUT + 0.3), sy * (PL_IN + 0.3), X_H, Z_H) if False else \
            pin(sy * (KN_OUT + 0.0), sy * (PL_IN + 0.5), X_H, Z_H)
    parts["cradle"] = place_cradle_frame(cradle_local(), theta)
    for sy, nm in ((1, "L"), (-1, "R")):
        parts[f"linkpin_{nm}"] = place_cradle_frame(pin(sy * PL_OUT, sy * (LK_IN - 0.2), A_LINK, C_LINK, head_r=3.6, head_t=1.2, r=2.0), theta)
    lo, up, no = rocket_local()
    parts["rocket_lower"] = place_cradle_frame(lo, theta)
    parts["rocket_upper"] = place_cradle_frame(up, theta)
    parts["rocket_nose"] = place_cradle_frame(no, theta)
    parts["slider"] = slider(theta)
    parts["link_L"] = link_at(theta, 1)
    parts["link_R"] = link_at(theta, -1)
    parts["screw"] = screw()
    parts["drive_shaft"] = drive_shaft()
    return parts


if __name__ == "__main__":
    import time
    t = time.time()
    p = assembly(0.0)
    for k, v in p.items():
        print(f"{k:14s} vol={v.volume():9.1f} genus={v.genus()} empty={v.is_empty()} status={v.status()}")
    print("built in", round(time.time() - t, 1), "s")
