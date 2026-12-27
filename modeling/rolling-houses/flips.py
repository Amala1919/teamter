"""Which pieces have faces turned inward, or normals against their faces? python3 flips.py <kettle|lantern|crew>"""
import sys, bake, numpy as np
from mesh import weld
bad = {}
for p in bake.pieces(sys.argv[1]):
    m = p['m']; w = weld(m, .05)[0]; e = np.sort(np.r_[w.F[:, [0, 1]], w.F[:, [1, 2]], w.F[:, [2, 0]]], 1); _, c = np.unique(e, axis=0, return_counts=True); q = m.V[m.F]-m.V.mean(0); v = np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum()/6e9; n = (np.einsum('ijk,ik->ij', m.N[m.F], m.fn()) < 0).mean(); closed = (c == 2).all(); k = (p['look'], p['node'], p['zone'])
    d = np.r_[w.F[:, [0, 1]], w.F[:, [1, 2]], w.F[:, [2, 0]]]; same = len(d)-len(np.unique(d, axis=0)); op = (c == 1).sum()
    if same: bad.setdefault(('faces disagree',)+k, []).append(same)
    if op and p['look'] not in ('pane', 'jar', 'wing'): bad.setdefault(('open edges',)+k, []).append(int(op))
    if closed and v < 0: bad.setdefault(('inside out',)+k, []).append(round(v, 4))
    if n > .02: bad.setdefault(('normals',)+k, []).append(round(n, 2))
bad = {k: v for k, v in bad.items() if k[0] != 'open edges' or 'open' in sys.argv}; print(sys.argv[1], 'problems:', len(bad)); [print('  ', k, len(v), v[:4]) for k, v in bad.items()]
