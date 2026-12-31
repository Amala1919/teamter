"""Few distinct tints per material (each pair becomes one material in Unity): near ones are merged to the most used, over all files"""
from lib import *
def main(r=.1, glass=.12):
    F = sorted(glob.glob(DIR+'/*.npz')); M = {f: Mesh.load(f) for f in F}; use = {}
    for f, m in M.items():
        for b, B in m.arrays().items():
            for i in np.unique(B['mat']):
                k = B['mat'][:, 0] == i; t, c = np.unique(B['tint'][k].round(3), axis=0, return_counts=True); g = ('glass',) if b == 'glass' else (b, m.names[i])
                for a, n in zip(t.tolist(), c.tolist()): d = use.setdefault(g, {}); d[tuple(a)] = d.get(tuple(a), 0)+n
    pal = {}
    for g, d in use.items():
        keep = []
        for t, n in sorted(d.items(), key=lambda x: -x[1]):
            q = [k for k in keep if max(abs(a-b) for a, b in zip(t, k)) <= (glass if g[0] == 'glass' else r)*max(max(t), .35)]; pal[g, t] = min(q, key=lambda k: sum(abs(a-b) for a, b in zip(t, k))) if q else t
            if not q: keep.append(t)
    print('tints before', sum(map(len, use.values())), 'after', len({(g, v) for (g, t), v in pal.items()}))
    for f, m in M.items():
        for b, B in m.b.items():
            T = B['tint'][0]; S = np.unique(np.c_[B['mat'][0], T.round(3)], axis=0)
            for s in S: i = int(s[0]); t = tuple(float(x) for x in np.float32(s[1:]).round(3)); g = ('glass',) if b == 'glass' else (b, m.names[i]); v = min((k for k in use[g]), key=lambda k: max(abs(x-y) for x, y in zip(k, t))); sel = (B['mat'][0][:, 0] == i) & (np.abs(T-s[1:]).max(1) < 2e-3); T[sel] = pal[g, v]
        m.save(f)
if __name__ == '__main__': main()
