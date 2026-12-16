import trimesh, zipfile, numpy as np, os, sys
O="out/"
def load(n, flip=False):
    m=trimesh.load(O+n+".stl"); m.merge_vertices()
    if flip: m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
    return m
def mesh_xml(m, oid, name):
    v="".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a,b,c in m.vertices)
    t="".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'
objs=[];build=[];cfg_obj=[];plates={1:[],2:[],3:[]};oid=[1]
def nid():
    i=oid[0]; oid[0]+=1; return i
def place(meshes):
    allv=np.vstack([m.vertices for m in meshes]); off=np.array([-(allv[:,0].min()+allv[:,0].max())/2,-(allv[:,1].min()+allv[:,1].max())/2,-allv[:,2].min()])
    out=[]
    for m in meshes:
        c=m.copy(); c.apply_translation(off); out.append(c)
    return out
def add(name, parts, x, y, plate):
    """parts: list of (partname, mesh, extruder)"""
    meshes=place([p[1] for p in parts])
    if len(parts)==1:
        i=nid(); objs.append(mesh_xml(meshes[0],i,name)); top=i
        cfg_obj.append(f'<object id="{i}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/><part id="1" subtype="normal_part"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/></part></object>')
    else:
        comp=[]; pc=[]
        for k,(pn,_,ex) in enumerate(parts):
            i=nid(); objs.append(mesh_xml(meshes[k],i,pn)); comp.append(f'<component objectid="{i}"/>')
            pc.append(f'<part id="{k+1}" subtype="normal_part"><metadata key="name" value="{pn}"/><metadata key="extruder" value="{ex}"/></part>')
        top=nid(); objs.append(f'<object id="{top}" name="{name}" type="model"><components>{"".join(comp)}</components></object>')
        cfg_obj.append(f'<object id="{top}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/>{"".join(pc)}</object>')
    build.append(f'<item objectid="{top}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>')
    plates[plate].append(top)
R=lambda n: load(n, True)
# plate 1: rail (grey body, white labels on top) + setback arms (grey, flipped so the lip points up)
add("Rail",[("Rail",load("rail_body"),1),("Rail labels",load("rail_markers"),2)],165,60,1)
add("Setback arm L",[("Setback arm L",R("setback_arm"),1)],110,200,1)
add("Setback arm R",[("Setback arm R",R("setback_arm"),1)],140,200,1)
# plate 2: hinge-cup guide printed face-down (white labels on first layers) + shims + bushing fit coupon
add("Hinge cup guide",[("Hinge cup guide",R("hinge_guide_body"),1),("Hinge guide labels",R("hinge_guide_markers"),2)],120,150,2)
add("Shim K4",[("Shim K4",load("shim_K4"),1)],230,120,2)
add("Shim K5",[("Shim K5",load("shim_K5"),1)],230,150,2)
add("Shim K6",[("Shim K6",load("shim_K6"),1)],230,180,2)
add("Bushing fit coupon",[("Bushing fit coupon",load("bushing_fit_coupon"),1)],120,230,2)
# plate 3: orange carriers (face-down, white pointer on first layers), index pins and M5 knobs
add("Bushing carrier A",[("Bushing carrier A",R("carrier_body"),3),("Carrier A pointer",R("carrier_markers"),2)],130,140,3)
add("Bushing carrier B",[("Bushing carrier B",R("carrier_body"),3),("Carrier B pointer",R("carrier_markers"),2)],180,140,3)
for i,x in enumerate((120,140,160)):
    add(f"Index pin {i+1}",[(f"Index pin {i+1}",load("index_pin"),3)],x,200,3)
add("M5 knob L",[("M5 knob L",load("knob_m5"),3)],210,200,3)
add("M5 knob R",[("M5 knob R",load("knob_m5"),3)],240,200,3)
model=('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
 '<metadata name="Title">NexGen3D Cabinet Handle &amp; Hinge Jig</metadata><metadata name="Designer">Ramprasad (NexGen3D)</metadata><resources>'+"".join(objs)+'</resources><build>'+"".join(build)+'</build></model>')
names=["","Rail and fence arms (grey + white labels)","Hinge-cup guide, K shims, fit coupon (grey + white labels)","Bushing carriers, index pins, knobs (orange + white pointers)"]
pl=""
for p,ids in plates.items():
    pl+=f'<plate><metadata key="plater_id" value="{p}"/><metadata key="plater_name" value="{names[p]}"/><metadata key="locked" value="false"/>'
    for i in ids: pl+=f'<model_instance><metadata key="object_id" value="{i}"/><metadata key="instance_id" value="0"/></model_instance>'
    pl+='</plate>'
cfg='<?xml version="1.0" encoding="UTF-8"?><config>'+"".join(cfg_obj)+pl+'</config>'
ct='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="text/xml"/></Types>'
rels='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
p=sys.argv[1]
with zipfile.ZipFile(p,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml",ct); z.writestr("_rels/.rels",rels); z.writestr("3D/3dmodel.model",model); z.writestr("Metadata/model_settings.config",cfg)
print(p, os.path.getsize(p))
import re
for pn,ids in plates.items():
    keep=set(ids)
    b="".join(x for x in build if int(re.search(r'objectid="(\d+)"',x).group(1)) in keep)
    mdl=model.replace("<build>"+"".join(build)+"</build>","<build>"+b+"</build>")
    co="".join(x for x in cfg_obj if int(re.search(r'<object id="(\d+)"',x).group(1)) in keep)
    c2='<?xml version="1.0" encoding="UTF-8"?><config>'+co+'</config>'
    q=p.replace(".3mf",f"_plate{pn}.3mf")
    with zipfile.ZipFile(q,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",ct); z.writestr("_rels/.rels",rels); z.writestr("3D/3dmodel.model",mdl); z.writestr("Metadata/model_settings.config",c2)
    print(q, len(keep))
