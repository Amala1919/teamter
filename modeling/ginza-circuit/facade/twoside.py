"""the scan (ray.py scan=..) lists the triangles which a player sees from behind; they get a second side here. python3 twoside.py -> changes work/facade/{fronts,back}/*.npz"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
from scipy.spatial import cKDTree
FD = os.environ.get('FACADE', WORK+'/facade'); D = json.load(open(FD+'/double.json')); tot = miss = 0
for f, c in D.items():
    if '/fronts/' not in f and '/back/' not in f: continue
    p = FD+'/'+'/'.join(f.split('/')[-2:])
    if not os.path.exists(p): continue
    q = dict(np.load(p, allow_pickle=False))
    if 'twoside' in q: continue             # done before
    left = np.array(c, float); used = np.zeros(len(left), bool); n = 0
    for b in [k[:-4] for k in q if k.endswith('.pos')]:
        T = q[b+'.tri']; P = q[b+'.pos']; ce = P[T].mean(1); d, j = cKDTree(ce).query(left, distance_upper_bound=.01); k = np.isfinite(d)&~used
        if not k.any(): continue
        used |= k; t = T[np.unique(j[k])]; i = t.ravel(); o = len(P); m = len(i)
        nr = np.cross(P[t[:, 1]]-P[t[:, 0]], P[t[:, 2]]-P[t[:, 0]]); nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-9)[:, None]
        for x in ('nrm', 'uv', 'tint', 'glow', 'size', 'mat', 'pos'):
            v = q[b+'.'+x][i].copy()
            if x == 'nrm': v = -np.repeat(nr, 3, 0).astype(v.dtype)
            if x == 'pos': v = v-(np.repeat(nr, 3, 0)*.004).astype(v.dtype)
            if x == 'glow': v[:] = 0
            q[b+'.'+x] = np.concatenate([q[b+'.'+x], v])
        q[b+'.tri'] = np.concatenate([T, (np.arange(m).reshape(-1, 3)[:, ::-1]+o).astype(T.dtype)]); n += len(t)
    np.savez_compressed(p, twoside=np.array(1), **q) if n else None; tot += n; miss += int((~used).sum())
print(tot, 'triangles got a second side,', miss, 'not found')
