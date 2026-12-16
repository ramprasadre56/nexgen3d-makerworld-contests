from erector import *
import itertools
for legs in (True, False):
  for th in (0, 90):
    p = assembly(th, legs_deployed=legs)
    bad=[]
    for a,b in itertools.combinations(p,2):
        v=(p[a]^p[b]).volume()
        if v>0.5: bad.append((a,b,round(v,1)))
    print('legs',legs,'theta',th, bad)
    # CG
    tot=0; mx=0
    for k,v in p.items():
        vol=v.volume(); bb=v.bounding_box()
        # centroid approx via mesh
        import trimesh
        mm=v.to_mesh(); t=trimesh.Trimesh(mm.vert_properties[:,:3], mm.tri_verts)
        c=t.center_mass if t.is_volume else t.centroid
        tot+=vol; mx+=vol*c
    print('   CG', (mx/tot).round(1), 'total vol cm3', round(tot/1000,1))
# truck envelope clearance (straight and +-30 deg articulation about kingpin)
p = assembly(0, legs_deployed=False)
trailer = union(list(p.values()))
for yaw in (-30, -15, 0, 15, 30):
    rear = box(X_KP-83, X_KP+70, -46, 46, 0, 54.2)
    fw = box(X_KP-25, X_KP+25, -30, 30, 0, 60.2)   # fifth wheel plate (top 60.2)
    truck = (rear + fw).translate((-X_KP,0,0)).rotate((0,0,yaw)).translate((X_KP,0,0))
    v=(truck ^ (trailer - kingpin_part())).volume()
    print('yaw',yaw,'interference',round(v,1))
