"""Which props show open backs: every library prop (both levels) seen from 14 directions, share of rays that meet a back face first (PYTHONPATH as quick.py)"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
LIB = WORK+'/props/lib'; R = []
for f in sorted(glob.glob(LIB+'/*.npz')):
    n = os.path.basename(f)[:-4]
    if len(sys.argv) > 1 and not any(n.startswith(a) for a in sys.argv[1:]): continue
    q = np.load(f); V, T, o = [], [], 0
    for b in ('solid', 'sign', 'glass'):
        if b+'.pos' in q.files: V.append(q[b+'.pos']); T.append(q[b+'.tri']+o); o += len(V[-1])
    if not V: continue
    V = np.concatenate(V).astype(np.float32); T = np.concatenate(T).astype(np.int32); sc = rtcs.EmbreeScene(); TriangleMesh(sc, V, T); lo, hi = V.min(0), V.max(0); c = (lo+hi)/2; r = np.linalg.norm(hi-lo)/2; tot = bad = 0; pts = []
    for az in range(0, 360, 45):
        for el in (4, 24) if az % 90 else (4, 24, -12):
            a, e = np.radians(az+7), np.radians(el); d = np.array([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); x = np.array([-np.sin(a), np.cos(a), 0]); y = np.cross(d, x); g = np.linspace(-r, r, 140); X, Y = np.meshgrid(g, g); O = c+d*r*3+X.reshape(-1, 1)*x+Y.reshape(-1, 1)*y; O = O[O[:, 2]-d[2]*0 > -99]; D = np.repeat(-d[None], len(O), 0); h = sc.run(O.astype(np.float32), D.astype(np.float32), output=1); i = np.where(h['primID'] >= 0)[0]; t = T[h['primID'][i]]; ng = np.cross(V[t[:, 1]]-V[t[:, 0]], V[t[:, 2]]-V[t[:, 0]]); ng /= np.maximum(np.linalg.norm(ng, axis=1), 1e-12)[:, None]; P = O[i]+D[i]*h['tfar'][i][:, None]; b = ((ng*D[i]).sum(1) > .03) & (P[:, 2] > .02); tot += len(i); bad += b.sum(); pts += [(az, el, *np.round(p, 2)) for p in P[b][:400:40]]
    if tot and bad/tot > .002: R.append((bad/tot, n, pts[:: max(len(pts)//4, 1)][:4]))
for s, n, p in sorted(R, reverse=True): print(f'{s*100:5.1f} % {n:22s}', ' '.join('az%d el%d (%.2f %.2f %.2f)' % q for q in p))
