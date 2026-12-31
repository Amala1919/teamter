"""more checks: stored normals against the faces, uv scale of solid faces, walls behind that lie in the plane of a front"""
import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
from collections import Counter
FD = os.environ.get('FACADE', WORK+'/facade'); bad = Counter(); sc = Counter(); nt = Counter(); B = []
for f in sorted(glob.glob(FD+'/fronts/*.npz')+glob.glob(FD+'/back/*.npz')):
    m = Mesh.load(f); kind = f.split('/')[-2]
    for b, A in m.arrays().items():
        t = A['tri']; P = A['pos'][t].astype(float); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-6; s = (n*A['nrm'][t].mean(1)).sum(1)/np.maximum(a, 1e-9); mt = np.array(m.names)[A['mat'][t[:, 0], 0]]; nt[kind] += len(t); bad[kind, 'degenerate'] += (~ok).sum()
        for x in mt[ok&(s < .2)]: bad[kind, b, x] += 1
        l = np.linalg.norm(A['nrm'], axis=1); bad[kind, 'normal length'] += (np.abs(l-1) > .02).sum()
        if b == 'solid':
            U = A['uv'][t].astype(float); e = U[:, 1]-U[:, 0]; g = U[:, 2]-U[:, 0]; ua = np.abs(e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0]); r = ua/np.maximum(a, 1e-9); w = (a > .04)&((r < .4)|(r > 2.5))
            for x in mt[w]: sc[kind, x] += 1
            if kind == 'back' and 'near' in f: B.append(np.c_[P.mean(1), n/np.maximum(a, 1e-9)[:, None], a/2])
B = np.concatenate(B); F = fronts()+json.load(open(FD+'/extra.json')); z = 0; W = []
for f in F:
    p = FD+f'/fronts/{f["id"]}.json'
    if not os.path.exists(p): continue
    J = json.load(open(p)); p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; t = (p1-p0)/f['len']; d = (B[:, :2]-p0)@n; u = (B[:, :2]-p0)@t; k = (np.abs(d) < .05)&(u > .1)&(u < f['len']-.1)&(B[:, 2] > J['z0']+.2)&(B[:, 3:5]@n > .9)&(B[:, 2] < np.array([next((c for a_, b_, c in J['tops'] if a_ <= x <= b_), J['z1']) for x in np.clip(u, 0, f['len'])])-.2)
    if k.any(): W.append((round(B[k, 6].sum(), 1), f['id'], int(k.sum())))
print('triangles', dict(nt)); print('normals', bad.most_common(12)); print('uv scale off', sc.most_common(12)); print('walls behind in the plane of a front (m2, id, triangles)', sorted(W, reverse=True)[:15], len(W))
