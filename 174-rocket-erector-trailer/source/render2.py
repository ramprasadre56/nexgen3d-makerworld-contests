import sys, numpy as np, subprocess, matplotlib.colors as mc
from PIL import Image
from erector import *
from render import col
def look(elev, azim):
    e,a=np.radians(elev),np.radians(azim)
    d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])   # from target to eye
    f=-d; r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    return r,u,f
def render(parts, fn, elev=24, azim=-55, W=1600, H=1100, ss=2, extra_lights=True, colors=None):
    r,u,f=look(elev,azim)
    L1=np.array([0.3,-0.5,0.85]); L1/=np.linalg.norm(L1); L2=-f*0.6+np.array([0,0,0.3]); L2/=np.linalg.norm(L2)
    tris=[];cols=[]
    for k,mf in parts.items():
        mm=mf.to_mesh(); V=mm.vert_properties[:,:3].astype(np.float64); F=mm.tri_verts
        T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        base=np.array(mc.to_rgb((colors or {}).get(k, col(k))))
        dif=0.30+0.55*np.clip(n@L1,0,1)+0.25*np.clip(n@L2,0,1)
        hv=(L1-f); hv/=np.linalg.norm(hv); spec=0.18*np.clip(n@hv,0,1)**24
        c=np.clip(base[None]*dif[:,None]+spec[:,None],0,1)*255
        tris.append(T); cols.append(c)
    T=np.vstack(tris); C=np.vstack(cols)
    P=np.stack([T@r, T@u, T@f],-1)   # screen x, y, depth
    mn=P[...,:2].reshape(-1,2).min(0); mx=P[...,:2].reshape(-1,2).max(0)
    Ws,Hs=W*ss,H*ss; sc=min((Ws*0.9)/(mx[0]-mn[0]),(Hs*0.9)/(mx[1]-mn[1]))
    cx=(mn+mx)/2
    X=(P[...,0]-cx[0])*sc+Ws/2; Y=Hs/2-(P[...,1]-cx[1])*sc; Z=P[...,2]*sc
    buf=np.zeros((len(T),12),np.float32); buf[:,0:9:3]=X; buf[:,1:9:3]=Y; buf[:,2:9:3]=Z; buf[:,9:]=C
    with open('/tmp/tri.bin','wb') as fh:
        fh.write(np.int32(len(T)).tobytes()); fh.write(buf.tobytes())
    subprocess.run(['./rast',str(Ws),str(Hs),'/tmp/tri.bin','/tmp/out.ppm'],check=True)
    im=Image.open('/tmp/out.ppm').resize((W,H),Image.LANCZOS); im.save(fn)
if __name__=="__main__":
    th=float(sys.argv[1]); legs=sys.argv[2]=='legs'; el=float(sys.argv[3]); az=float(sys.argv[4]); fn=sys.argv[5]
    render(assembly(th,legs_deployed=legs), fn, el, az)
