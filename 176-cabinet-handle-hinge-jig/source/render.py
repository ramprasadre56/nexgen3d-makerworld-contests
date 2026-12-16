import os, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import jig as J
O = J.OUT
def L(n, dx=0, dy=0, dz=0, rot=None):
    m = trimesh.load(os.path.join(O, n + ".stl"))
    if rot is not None: m.apply_transform(rot)
    m.apply_translation([dx, dy, dz]); return m
def draw(ax, parts, elev, azim, c, span):
    import matplotlib.colors as mc
    parts = [(m.subdivide_to_size(max_edge=5, max_iter=12), col) for m, col in parts]
    tris = np.vstack([m.vertices[m.faces] for m, _ in parts])
    base = np.vstack([np.tile(mc.to_rgb(col), (len(m.faces), 1)) for m, col in parts])
    nrm = np.vstack([m.face_normals for m, _ in parts])
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    shade = 0.55 + 0.45 * np.clip(nrm @ light, 0, 1)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=base * shade[:, None], edgecolor="none"))
    cx, cy, cz = c
    ax.set_xlim(cx - span, cx + span); ax.set_ylim(cy - span, cy + span); ax.set_zlim(cz - span * 0.5, cz + span * 0.5)
    ax.set_box_aspect((1, 1, 0.5)); ax.view_init(elev=elev, azim=azim); ax.axis("off")
G, OR, W, WOOD = "#3a3d42", "#f57c00", "#f2f2f2", "#d9b98c"
# --- handle jig assembled on a door, carriers at 128 c-c, fence at 40 mm ---
d = 40
door = trimesh.creation.box(extents=(360, 200, 18)); door.apply_translation((0, -d + 100, -9))
asm = [(door, WOOD), (L("rail_body"), G), (L("rail_markers"), W)]
for x in (-64, 64):
    asm += [(L("carrier_body", x), OR), (L("carrier_markers", x), W),
            (L("index_pin", x, J.PIN_Y, J.RAIL_T + J.CAR_T + 5, trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])), OR)]
for s in (-1, 1):
    asm += [(L("setback_arm", s * J.ARM_X, -d, J.END_T), G), (L("knob_m5", s * J.ARM_X, 0, J.END_T), OR)]
# --- hinge guide on a door edge with the K5 shim ---
door2 = trimesh.creation.box(extents=(140, 120, 18)); door2.apply_translation((0, 60 + 2, -9))
sh = L("shim_K5", rot=trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
sh.apply_translation([0, 2 - sh.bounds[1][1] + 0.0, -1 - sh.bounds[1][2]])
hg = [(door2, WOOD), (L("hinge_guide_body", 0, 0, 0), G), (L("hinge_guide_markers"), W)]
fig = plt.figure(figsize=(16, 8))
ax = fig.add_subplot(121, projection="3d"); draw(ax, asm, 32, -62, (0, 0, 0), 165)
ax.set_title("Handle jig: carriers at 128 mm c-c, fence set to 40 mm", fontsize=12)
ax2 = fig.add_subplot(122, projection="3d"); draw(ax2, hg, 38, -55, (0, 20, 0), 55)
ax2.set_title("35 mm hinge-cup guide (K3 base; clip-on K4/K5/K6 shims)", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(O), "jig_preview.png"), dpi=110)
print("ok")
