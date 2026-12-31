"""Checks of the landmark files: names, numbers, faces against their normals, places"""
from lib import *
mats = tex('materials.json'); sg = tex('signs.json'); rm = tex('rooms.json'); tot = 0; tints = {}
for f in sorted(glob.glob(DIR+'/*.npz')):
    m = Mesh.load(f); n = os.path.basename(f)[:-4]; msg = []; tot += sum(m.count().values())
    for b, B in m.arrays().items():
        for i in np.unique(B['mat']):
            nm = m.names[i]; ok = (nm in mats) if b == 'solid' else (nm in sg) if b == 'sign' else (nm[5:] in rm)
            if not ok: msg.append('unknown %s %s' % (b, nm))
        p = B['pos']; T = B['tri']; c = np.cross(p[T[:, 1]]-p[T[:, 0]], p[T[:, 2]]-p[T[:, 0]]); a = np.linalg.norm(c, axis=1); d = (c*B['nrm'][T].mean(1)).sum(1)/np.maximum(a, 1e-12); bad = (d < -.05) & (a > 1e-6)
        if bad.any(): msg.append('%s: %d faces against their normals, e.g. %s mat %s' % (b, bad.sum(), p[T[bad][0, 0]].round(1).tolist(), sorted({m.names[k] for k in B['mat'][T[bad][:, 0], 0]})))
        if (a < 1e-9).sum(): msg.append('%s: %d empty faces' % (b, (a < 1e-9).sum()))
        for k in ('pos', 'nrm', 'uv', 'tint', 'glow'):
            if not np.isfinite(B[k]).all(): msg.append('%s: bad numbers in %s' % (b, k))
        ln = np.linalg.norm(B['nrm'], axis=1); 
        if (np.abs(ln-1) > .02).any(): msg.append('%s: %d normals not of length 1' % (b, (np.abs(ln-1) > .02).sum()))
        if B['tint'].max() > 2: msg.append('tint over 2')
        if b == 'solid':
            q = np.unique(np.c_[B['mat'], (B['tint']*100).round()], axis=0)
            for r in q: tints.setdefault(m.names[int(r[0])], set()).add(tuple((r[1:]/100).round(2).tolist()))
        s, D = course.sd(p); k = np.clip(s, 0, course.N-1).astype(int); low = (D < course.barL[k]) & (D > -course.barR[k]) & (p[:, 2]-course.z[k] < 4.6) & (p[:, 2]-course.z[k] > -1)
        if low.any(): msg.append('%s: %d points inside the barriers below 4.6 m, e.g. %s' % (b, low.sum(), p[low][0].round(1).tolist()))
    print('%-18s %6d  %s' % (n, sum(m.count().values()), '; '.join(msg) or 'ok'))
print('sum', tot)
if len(sys.argv) > 1: [print(k, len(v), sorted(v)) for k, v in sorted(tints.items())]
else: print('tints', {k: len(v) for k, v in sorted(tints.items())}, 'pairs', sum(map(len, tints.values())))
