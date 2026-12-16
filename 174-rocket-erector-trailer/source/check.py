from erector import *
import itertools
static = {"deck": deck(), "screw": screw(), "shaft": drive_shaft(),
          "hpinL": pin(KN_OUT, PL_IN + 0.5, X_H, Z_H), "hpinR": pin(-KN_OUT, -PL_IN - 0.5, X_H, Z_H)}
cl = cradle_local(); lo, up, no = rocket_local()
pairs_bad = {}
for th in range(0, 91, 5):
    mv = {"cradle": place_cradle_frame(cl, th), "rocket": place_cradle_frame(lo + up + no, th),
          "slider": slider(th), "linkL": link_at(th, 1), "linkR": link_at(th, -1)}
    allp = {**static, **mv}
    names = list(allp)
    for a, b in itertools.combinations(names, 2):
        if a in static and b in static: continue
        v = (allp[a] ^ allp[b]).volume()
        if v > 0.5:
            pairs_bad.setdefault((a, b), []).append((th, round(v, 1)))
for k, v in pairs_bad.items():
    print(k, v[:6], '...' if len(v) > 6 else '')
print("slider x:", [round(slider_x(t), 1) for t in (0, 45, 90)])
