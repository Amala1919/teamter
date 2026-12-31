"""numeric checks over all fronts: extent in u, v, w against the front line, signs over the pavement, normals, ids"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
FD = os.environ.get('FACADE', WORK+'/facade'); F = {f['id']: f for f in fronts()+json.load(open(FD+'/extra.json'))}; LAND = ('16c8ae02', '00f674c6', 'f4d2e6dd', '40e1deda', '7a896f82', 'ba25142e'); tot = 0; bad = 0; low = 0; NP = {}
for i, f in F.items():
    p = FD+f'/fronts/{i}.npz'
    if not os.path.exists(p):
        if not f['b'].endswith(LAND): print('MISSING', i)
        continue
    z = np.load(p, allow_pickle=True); J = json.load(open(p[:-3]+'json')); p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; t = (p1-p0)/f['len']
    if not NP: print(list(z.keys())[:20])
    for b in ('solid', 'glass', 'sign', 'leaf'):
        k = [x for x in z.keys() if x.startswith(b)]
        if not k: continue
        g = lambda s: z[[x for x in k if x.endswith(s)][0]]
        P = g('pos'); T = g('tri'); NP[b] = NP.get(b, 0)+len(T); u = (P[:, :2]-p0)@t; w = (P[:, :2]-p0)@n; h = P[:, 2]-J['z0']
        if not np.isfinite(P).all(): print(i, 'NaN'); bad += 1
        if u.min() < -1.3 or u.max() > f['len']+1.9 or w.max() > 2.6 or w.min() < -4.5 or h.min() < -.6: print(i, b, J['style'], 'u %.2f..%.2f of %.2f w %.2f..%.2f h %.2f' % (u.min(), u.max()-f['len'], f['len'], w.min(), w.max(), h.min())); bad += 1
        gz = ground(P[:, :2]); v = P[:, 2]-gz; m = (w > .75)&(v < 2.4)&(v > .5)
        if m.any(): low += 1; print(i, b, J['style'], 'low part over the pavement: v %.2f w %.2f, %d points' % (v[m].min(), w[m].max(), m.sum()))
        if b == 'sign': m = (w > .45)&(v < 3.4)&(v > .3); m.any() and print(i, 'low sign v %.2f w %.2f' % (v[m].min(), w[m].max()))
print(NP, 'sum', sum(NP.values()), 'odd', bad, 'low', low)
