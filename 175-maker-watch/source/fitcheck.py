"""Interference check of the printed parts against Bambu's reference movement + crystal."""
import sys, math, os
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watch as W

REF = sys.argv[1]
O = W.OUT
def stl(n):
    return cq.importers.importStep(os.path.join(O, n + ".step")).val()

mv = cq.importers.importStep(os.path.join(REF, "Watch Movement Kit", "Watch Movement Kit.step"))
mv_solids = [s.translate(cq.Vector(0, 0, W.Z_MOV_TOP)) for s in mv.solids().vals()]
stem = [s for s in mv_solids if s.BoundingBox().xmax > 20]
body = [s for s in mv_solids if s.BoundingBox().xmax <= 20]
crys = cq.importers.importStep(os.path.join(REF, "Watch_crystal", "watch_crystal_40p5_reference.step")).val().translate(cq.Vector(0, 0, W.Z_CRYSTAL))

case = stl("case"); back = stl("case_back"); mount = stl("tpu_movement_mount")
dial = stl("dial_body").translate(cq.Vector(0, 0, W.Z_DIAL_BOT))
bz_d = stl("bezel_dive_body"); bz_f = stl("bezel_facet_body")
crown = stl("crown").rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90).translate(cq.Vector(W.CROWN_IN_R, 0, W.STEM_Z))

def inter(a, b):
    try:
        v = a.intersect(b).Volume()
    except Exception as e:
        return f"err {e}"
    return round(v, 3)

mvc = cq.Compound.makeCompound(body)
checks = {
    "case x movement body": inter(case, mvc),
    "case x stem": inter(case, stem[0]) if stem else "no stem",
    "mount x movement body": inter(mount, mvc),
    "mount x stem": inter(mount, stem[0]) if stem else "-",
    "case x mount": inter(case, mount),
    "back x movement": inter(back, mvc),
    "back x case": inter(back, case),
    "dial x movement": inter(dial, mvc),
    "dial x case": inter(dial, case),
    "crystal x case": inter(crys, case),
    "crystal x dial": inter(crys, dial),
    "crystal x movement(hands)": inter(crys, mvc),
    "bezel dive x case": inter(bz_d, case),
    "bezel dive x crystal": inter(bz_d, crys),
    "bezel facet x case": inter(bz_f, case),
    "bezel facet x crystal": inter(bz_f, crys),
    "crown x case": inter(crown, case),
    "crown x bezel": inter(crown, bz_d),
    "crown x stem (should be ~thread engagement)": inter(crown, stem[0]) if stem else "-",
}
for k, v in checks.items():
    print(f"{k:45s} {v}")
# hand clearances
hands = [s for s in body if s.BoundingBox().zmin > W.Z_MOV_TOP + 1.5]
hz = max(s.BoundingBox().zmax for s in hands) if hands else None
print("hands top z", hz, "dial top", W.Z_DIAL_TOP, "hands bottom", min(s.BoundingBox().zmin for s in hands) if hands else None)
print("stem tip x", stem[0].BoundingBox().xmax if stem else None, "crown hole bottom x", W.CROWN_IN_R + 4.5)
