"""Checks: names, numbers, faces against normals, tints, free road (0.06 to 4.6 m above the asphalt between the edges, 0.35 to 4.6 m up to the barriers)"""
from iro import *
J = {n: tex(n+'.json') for n in ('materials', 'signs', 'rooms', 'leaves')}; tot = lamps_ = 0; T_ = {}
for f in sorted(glob.glob(DIR+'/*.npz')):
    m = Mesh.load(f); n = os.path.basename(f)[:-4]; msg = []; tot += sum(m.count().values()); L = json.load(open(f[:-4]+'.json'))['lights']; lamps_ += len(L)
    for b, B in m.arrays().items():
        for i in np.unique(B['mat']):
            k = m.names[i]; ok = dict(solid=k in J['materials'] or k in ('water', 'mist'), sign=k in J['signs'], leaf=k in J['leaves'], glass=k[5:] in J['rooms'])[b]
            if not ok: msg.append(f'unknown {b} {k}')
        p, t = B['pos'].astype(float), B['tri']; c = np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]]); a = np.linalg.norm(c, axis=1); d = (c*B['nrm'][t].mean(1)).sum(1)/np.maximum(a, 1e-12); bad = (d < -.05) & (a > 1e-6)
        if b != 'leaf' and bad.any(): msg.append(f'{b}: {bad.sum()} faces against normals {sorted({m.names[int(k)] for k in B["mat"][t[bad][:, 0], 0]})}')
        for k in ('pos', 'nrm', 'uv', 'tint', 'glow'):
            if not np.isfinite(B[k]).all(): msg.append(f'{b}: bad numbers in {k}')
        if (a < 1e-9).any(): msg.append(f'{b}: {(a < 1e-9).sum()} empty faces')
        if B['tint'].max() > 2: msg.append('tint over 2')
        for r in np.unique(np.c_[B['mat'], (B['tint']*100).round()], axis=0): T_.setdefault((b, m.names[int(r[0])]), set()).add(tuple(r[1:]))
        q = p[t].mean(1); q = np.r_[p, q]; s, D = C.sd(q); z = q[:, 2]-C.at('z', s); h = np.where(D > 0, C.at('hwL', s), C.at('hwR', s)); low = (z < 4.6) & (((np.abs(D) < h) & (z > .06)) | ((np.abs(D) < h+.3) & (z > .35)))
        if low.any(): i = np.nonzero(low)[0][0]; msg.append(f'{b}: {low.sum()} points in the road, e.g. s {s[i]:.0f} d {D[i]:.1f} u {z[i]:.2f}')
    print('%-14s %6d  lamps %3d  %s' % (n, sum(m.count().values()), len(L), '; '.join(msg) or 'ok'))
print('sum', tot, 'lamps', lamps_, 'tint pairs', sum(map(len, T_.values())), {k[1]: len(v) for k, v in sorted(T_.items()) if len(v) > 5})
