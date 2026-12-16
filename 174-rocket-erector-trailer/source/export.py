import numpy as np, trimesh, json, os
from erector import *
def rot_to_z(up):
    up=np.array(up,float); up/=np.linalg.norm(up); z=np.array([0,0,1.])
    v=np.cross(up,z); c=up@z
    if np.linalg.norm(v)<1e-9:
        return np.eye(3) if c>0 else np.diag([1,-1,-1])
    vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    return np.eye(3)+vx+vx@vx*(1/(1+c))
def tm(mf):
    mm=mf.to_mesh(); return trimesh.Trimesh(mm.vert_properties[:,:3].astype(float), mm.tri_verts.astype(int), process=True)
p=assembly(0, legs_deployed=True)
spec = [  # name, source part, up vector, qty
 ("01_Deck","deck",(0,0,1),1),
 ("02_Erector_Cradle","cradle",(0,0,1),1),
 ("03_Bogie_Frame","frame_L",(0,1,0),2),
 ("04_Wheel","wheel_0L",(0,1,0),4),
 ("05_Axle_Hex","axle_0",(1,0,0),2),
 ("06_Axle_Cap","cap_0L",(0,-1,0),4),
 ("07_Landing_Leg_L","leg_L",(0,-1,0),1),
 ("08_Landing_Leg_R","leg_R",(0,1,0),1),
 ("09_Slider_Nut","slider",(1,0,0),1),
 ("10_Lead_Screw","screw",(-1,0,0),1),
 ("11_Drive_Shaft_Knob","drive_shaft",(-1,0,0),1),
 ("12_Link","link_L",(0,1,0),2),
 ("13_Hinge_Pin","hingepin_L",(0,-1,0),2),
 ("14_Leg_Pin","legpin_L",(0,-1,0),2),
 ("15_Link_Pin","linkpin_L",(0,-1,0),2),
 ("16_Kingpin","kingpin",(0,0,-1),1),
 ("17_Rocket_Stage1","rocket_lower",(1,0,0),1),
 ("18_Rocket_Stage2","rocket_upper",(1,0,0),1),
 ("19_Rocket_Nose","rocket_nose",(1,0,0),1),
]
os.makedirs("stl",exist_ok=True)
info=[]
for name,src,up,q in spec:
    t=tm(p[src]); R=rot_to_z(up); T=np.eye(4); T[:3,:3]=R; t.apply_transform(T)
    b=t.bounds; t.apply_translation([-(b[0][0]+b[1][0])/2,-(b[0][1]+b[1][1])/2,-b[0][2]])
    assert t.is_watertight, name
    t.export(f"stl/{name}.stl")
    ext=(t.bounds[1]-t.bounds[0]).round(1)
    info.append(dict(name=name,qty=q,size=ext.tolist(),vol_cm3=round(t.volume/1000,2)))
    print(f"{name:24s} x{q}  {ext}  {t.volume/1000:.2f} cm3")
json.dump(info,open("stl/parts.json","w"),indent=1)
