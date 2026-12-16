"""Interference / clearance checks for the cabinet jig, using the STEP outputs."""
import os, trimesh, cadquery as cq
import jig as J
O = J.OUT
def S(n): return cq.importers.importStep(os.path.join(O, n + ".step")).val()
def inter(a, b):
    try: return round(a.intersect(b).Volume(), 3)
    except Exception as e: return f"err {e}"

rail, car, arm, pin = S("rail_body"), S("carrier_body"), S("setback_arm"), S("index_pin")
print("== carrier at every index position (expect 0 overlap with rail) ==")
bad = []
for x in J.STEPS:
    v = inter(rail, car.translate(cq.Vector(x, 0, 0)))
    if v: bad.append((x, v))
print("overlaps:", bad or "none")
print("carrier pair 32 c-c (x=+/-16):", inter(car.translate(cq.Vector(-16, 0, 0)), car.translate(cq.Vector(16, 0, 0))))
bb = car.BoundingBox(); print(f"carrier z {bb.zmin:.2f}..{bb.zmax:.2f} (key bottom must be 0 = wood)")
print(f"slot clearance per side: {(J.SLOT_W - 2*J.KEY_Y)/2:.2f} mm; carrier at 112 reaches x={112+J.CAR_X} < end block {J.END_X0}")
# index pin through carrier into rail at x=64
p = pin.rotate(cq.Vector(0,0,0), cq.Vector(1,0,0), 180).translate(cq.Vector(64, J.PIN_Y, J.RAIL_T + J.CAR_T + 5))
print("pin vs rail:", inter(p, rail), " pin vs carrier:", inter(p, car.translate(cq.Vector(64, 0, 0))))
pb = p.BoundingBox(); print(f"pin tip z={pb.zmin:.2f} (below 0 = pokes slightly past wood face, should be > -1.5)")
print("== setback arms over full range ==")
for d in (20, 45, 70):
    for s in (-1, 1):
        a = arm.translate(cq.Vector(s * J.ARM_X, -d, J.END_T))
        v = inter(rail, a)
        bb = a.BoundingBox()
        print(f"d={d} side={s}: overlap {v}  lip face y={-d}  lip bottom z={bb.zmin:.1f}  arm top z={bb.zmax:.1f}")
print("== hinge guide ==")
hg = S("hinge_guide_body"); bb = hg.BoundingBox()
print(f"bbox x {bb.xmin:.1f}..{bb.xmax:.1f} y {bb.ymin:.1f}..{bb.ymax:.1f} z {bb.zmin:.1f}..{bb.zmax:.1f}")
# probe: is there material at the cup centre / screw holes / peg holes?
def solid_at(sh, x, y, z): return sh.isInside(cq.Vector(x, y, z))
print("cup centre empty:", not solid_at(hg, 0, J.CUP_C, 6), " cup wall near edge solid:", solid_at(hg, 0, 1.2, 6))
print("screw 45/9.5 empty:", not solid_at(hg, 22.5, J.CUP_C + 9.5, 6), " screw 48/6 empty:", not solid_at(hg, 24, J.CUP_C + 6, 6))
print("peg hole empty:", not solid_at(hg, 25, -2, -6), " lip solid beside it:", solid_at(hg, 32, -2, -6))
for n in ("rail_body","rail_markers","carrier_body","carrier_markers","index_pin","setback_arm","knob_m5",
          "hinge_guide_body","hinge_guide_markers","shim_K4","shim_K5","shim_K6","bushing_fit_coupon"):
    m = trimesh.load(os.path.join(O, n + ".stl"))
    print(f"{n:22s} watertight={m.is_watertight}  vol={m.volume/1000:7.2f} cm3  ext={[round(e,1) for e in m.extents]}")
