import numpy as np
def sim(a,c,dh,L):
    # H at origin; P in cradle frame (a,-c); S at height -dh relative to H (dh>0 below hinge)
    out=[]
    for th in np.radians(np.linspace(0,90,91)):
        Px=a*np.cos(th)+c*np.sin(th); Pz=a*np.sin(th)-c*np.cos(th)
        dz=Pz-(-dh)
        if abs(dz)>L: return None
        xs=Px+np.sqrt(L*L-dz*dz)   # slider in front of P
        # transmission: link angle vs cradle motion direction
        lx,lz=Px-xs,Pz+dh; ln=np.hypot(lx,lz)
        vx,vz=-a*np.sin(th)+c*np.cos(th), a*np.cos(th)+c*np.sin(th); vn=np.hypot(vx,vz)
        tr=abs(lx*vx+lz*vz)/ln/vn   # cos of angle between link and P velocity
        out.append((np.degrees(th),xs,Pz,tr))
    return np.array(out)
best=None
for a in range(30,71,5):
  for c in [0,3,6]:
    for dh in [6,8,10,12]:
      for L in range(40,111,5):
        r=sim(a,c,dh,L)
        if r is None: continue
        xs=r[:,1]
        if not np.all(np.diff(xs)<0): continue
        trmin=r[:,3].min(); travel=xs[0]-xs[-1]
        if travel>90: continue
        if r[:,2].min()< -dh-1: continue
        sc=trmin
        if best is None or sc>best[0]: best=(sc,a,c,dh,L,travel,xs[0],xs[-1])
print(best)
best=None
for a in range(30,81,5):
  for c in [-6,-3,0,3,6]:
    for dh in [8,10,12,14]:
      for L in range(40,121,5):
        r=sim(a,c,dh,L)
        if r is None: continue
        xs=r[:,1]
        if not np.all(np.diff(xs)<0): continue
        travel=xs[0]-xs[-1]
        if travel>75 or xs[-1]<26: continue
        sc=r[:,3].min()
        if best is None or sc>best[0]: best=(sc,a,c,dh,L,travel,xs[0],xs[-1])
print(best)
r=sim(*best[1:5]); print(r[::10].round(2))
