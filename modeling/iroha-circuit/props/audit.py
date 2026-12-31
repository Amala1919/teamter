"""Checks placed.json: nothing over the road or its gutter below 4.5 m, nothing in the air or deep in the ground, big things not inside each other"""
from kit import *
from scipy.spatial import cKDTree
from under import side, height
C = Course(); T = cKDTree(C.c); P = json.load(open(PROPS+'/placed.json')); hwL, hwR = C.hwL, C.hwR; bad = {}; box = []
OVER = ('startgantry', 'snowarrow', 'startline', 'gridmark_l', 'gridmark_r', 'drain_g'); FLOAT = ('garage_', 'pitstand', 'rocknet', 'cloth_', 'rail_', 'marshal_post', 'tyre_', 'tool_', 'jack', 'trolley', 'drain')
def SD(q):
    d, j = T.query(q[:, :2]); j2 = j; D = ((q[:, :2]-C.c[j])*C.n[j]).sum(1); return j, D
for k, L in P.items():
    V = np.concatenate([B['pos'] for B in Mesh.load(f'{LIB}/{k}.npz').arrays().values()]).astype(float); V = V[np.random.default_rng(0).permutation(len(V))[:260]]; lo, hi = V.min(0), V.max(0)
    for i, l in enumerate(L):
        M = place(l[:3], l[3], l[4]); q = V@M[:3, :3].T+M[:3, 3]; j, D = SD(q); h = np.where(D > 0, hwL[j], hwR[j]); up = q[:, 2]-C.z[j]; ins = (np.abs(D) < h+(.0 if k == 'drain_g' else .60)) & (up > .03) & (up < 4.5)
        if ins.any() and k not in OVER: bad.setdefault('over the road', {}).setdefault(k, []).append((int(j[ins][0]), round(float((h+.62-np.abs(D))[ins].max()), 2)))
        c = np.array(l[:3]); jj, DD = SD(c[None]); s = float(jj[0]); d = float(DD[0]); sd = 1 if d > 0 else -1
        if not k.startswith(FLOAT) and k not in OVER:
            h_, w, r, f = side(C, np.array([s]), sd); g = float(height(C, np.array([s]), np.array([d]), h_, w)[0]); e = c[2]-g
            if abs(e) > .35 and abs(d) > h_[0]: bad.setdefault('height', {}).setdefault(k, []).append((int(s), round(e, 2)))
            if C.tunnel[int(s)] or C.bridge[int(s)]: bad.setdefault('tunnel or bridge', {}).setdefault(k, []).append(int(s))
        if (hi-lo)[:2].max() > .5: box.append((k, int(s), c[:2], max(min((hi-lo)[0], (hi-lo)[1])/2, .15)))
X = np.array([b[2] for b in box]); K = cKDTree(X)
for a, b in K.query_pairs(2.2):
    A, B = box[a], box[b]
    same = lambda *w: any(A[0].startswith(x) for x in w) and any(B[0].startswith(x) for x in w)
    if same('garage', 'tent_deck', 'tyre_', 'tool', 'trolley', 'jack') or same('foam') or same('tyres') or same('rail_') or same('rocknet') or same('marshal', 'orange') or 'drain_g' in (A[0], B[0]) or same('mini'): continue
    if np.hypot(*(A[2]-B[2])) < (A[3]+B[3])*.85: bad.setdefault('close', {}).setdefault(A[0]+' x '+B[0], []).append((A[1], round(float(np.hypot(*(A[2]-B[2]))), 2)))
for k, v in bad.items(): print('==', k); [print('  ', a, len(b), b[:4]) for a, b in sorted(v.items(), key=lambda t: -len(t[1]))[:28]]
