"""second sides for the landmark meshes: triangles which a player sees from behind (list from ray.py scan=.. out=..) and their direct neighbours of the same piece
python3 twoside_landmark.py [list.json ..]   lists default to work/facade/landmark_double.json; LANDMARK=<folder> writes there instead of work/landmark
room panes and signs get a plain back, no mirrored picture; a file that had the step before is left alone"""
import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
from scipy.spatial import cKDTree
OUT_ = os.environ.get('LANDMARK', WORK+'/landmark'); KEEP = WORK+'/facade/landmark_double.json'; D = {}
for p in sys.argv[1:] or [KEEP]:
    for f, c in json.load(open(p)).items():
        if 'landmark' in f: D.setdefault(os.path.basename(f), []).extend(c)
PLAIN = dict(glass=('glass_dark', 1.), sign=('steel_paint', .3)); ATT = ('pos', 'nrm', 'uv', 'tint', 'glow', 'size', 'mat')
def ring(P, T, M, N, on):
    """triangles that share an edge with a chosen one, same material, not round a corner"""
    v = np.unique(np.round(P*500).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)[T]; e = np.sort(np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]), 1); k = e[:, 0]*(v.max()+1)+e[:, 1]; t = np.tile(np.arange(len(T)), 3); o = np.argsort(k, kind='stable'); k, t = k[o], t[o]; new = on.copy(); s = np.r_[0, np.where(np.diff(k))[0]+1, len(k)]
    for a, b in zip(s, s[1:]):
        g = t[a:b]; h = g[on[g]]
        if 1 < b-a < 9 and len(h) and len(h) < len(g): new[g[((M[g][:, None] == M[h][None])&(N[g]@N[h].T > .5)).any(1)]] = True
    return new
tot = 0
for f in sorted(D):
    p = OUT_+'/'+f
    if not os.path.exists(p): print(f, 'is missing'); continue
    q = dict(np.load(p, allow_pickle=False))
    if 'twoside' in q: print(f, 'done before'); continue
    c = np.array(D[f], float)[:, :3]; nm = json.loads(str(q['names'])); add = {}; seen = ringed = 0; hit = np.zeros(len(c), bool); own = {k[:-4]: len(q[k]) for k in q if k.endswith('.tri')}; was = sum(own.values())      # own: triangles before this step, landcut.py uses only those
    for b in [k[:-4] for k in q if k.endswith('.pos') and k[:-4] != 'leaf']:
        T, P = q[b+'.tri'], q[b+'.pos'].astype(float); ce = P[T].mean(1); d, j = cKDTree(ce).query(c, distance_upper_bound=.01); k = np.isfinite(d); hit |= k
        if not k.any(): continue
        N = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; on = np.zeros(len(T), bool); on[j[k]] = True; n0 = on.sum(); on = ring(P, T, q[b+'.mat'][T[:, 0], 0], N, on); seen += int(n0); ringed += int(on.sum()-n0)
        t = T[on]; i = t.ravel(); n = np.repeat(N[on], 3, 0); A = {x: q[b+'.'+x][i].copy() for x in ATT}; A['pos'] = (P[i]-n*.004).astype(A['pos'].dtype); A['nrm'] = (-n).astype(A['nrm'].dtype); A['glow'][:] = 0; to = b
        if b in PLAIN:
            to = 'solid'; m, x = PLAIN[b]
            if m not in nm: nm.append(m)
            A['mat'][:] = nm.index(m); A['tint'][:] = x; h = np.where(np.abs(n[:, 2:]) > .9, [[1., 0, 0]], np.c_[-n[:, 1], n[:, 0], 0*n[:, 0]]); h /= np.linalg.norm(h, axis=1)[:, None]; A['uv'] = np.c_[(P[i]*h).sum(1), (P[i]*np.cross(n, h)).sum(1)].astype(A['uv'].dtype); A['size'][:] = 1
        add.setdefault(to, []).append(A)
    for to, L in add.items():
        for A in L:
            o = len(q[to+'.pos']); m = len(A['pos'])
            for x in ATT: q[to+'.'+x] = np.concatenate([q[to+'.'+x], A[x]])
            q[to+'.tri'] = np.concatenate([q[to+'.tri'], (np.arange(m).reshape(-1, 3)[:, ::-1]+o).astype(q[to+'.tri'].dtype)])
    q['names'] = np.array(json.dumps(nm)); np.savez_compressed(p[:-4]+'.tmp.npz', twoside=np.array(json.dumps(own)), **q); os.replace(p[:-4]+'.tmp.npz', p); now = sum(len(q[k]) for k in q if k.endswith('.tri')); tot += now-was; print(f'{f:22s} {was:6d} -> {now:6d}  seen from behind {seen}, neighbours {ringed}, not found {int((~hit).sum())}')
print(tot, 'triangles added')
if sys.argv[1:]: json.dump({'landmark/'+f: c for f, c in D.items()}, open(KEEP, 'w'))
