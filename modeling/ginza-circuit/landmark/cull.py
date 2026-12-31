"""Drops small triangles nobody on the course can see (eye points on the lap at 1.2, 5 and 14 m; faces over .75 m, neighbours of seen ones and glass stay). python3 cull.py [name ...]"""
from lib import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W3 = A((.34, .33, .33), (.94, .03, .03), (.03, .94, .03), (.03, .03, .94), (.49, .49, .02), (.49, .02, .49), (.02, .49, .49), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6))
def main(names, big=.75, dry=False):
    F = {os.path.basename(f)[:-4]: Mesh.load(f) for f in sorted(glob.glob(DIR+'/*.npz'))}; V, T, o = [], [], 0
    for m in F.values():
        for B in m.arrays().values(): V.append(B['pos']); T.append(B['tri']+o); o += len(B['pos'])
    bvh = BVHTree.FromPolygons(np.concatenate(V).astype(float).tolist(), np.concatenate(T).tolist(), all_triangles=True)
    E = A(*[course.pos(s, d, z) for s in np.arange(0, course.L if hasattr(course, 'L') else 2304, 7) for d in (-4.5, 0, 4.5) for z in (1.2, 5, 14)])
    for name, m in F.items():
        if names and name not in names: continue
        n0 = sum(m.count().values())
        for b, B in m.b.items():
            if b == 'glass': continue
            a = {k: np.concatenate(v) for k, v in B.items() if k != 'n'}; p = a['pos'].astype(float); t = a['tri']; q = p[t]; c = q.mean(1); n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; e = np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1); keep = e > big; last = []
            near = E[(np.abs(E[:, :2]-p[:, :2].mean(0)).max(1) < 260+np.ptp(p[:, :2], axis=0).max()/2)]
            for i in np.where(~keep)[0]:
                for w3 in W3:
                    c_ = w3@q[i]; v = near-c_; d = np.linalg.norm(v, axis=1); ok = np.where((v@n[i] > .01*d) & (d < 230))[0]
                    if not len(ok): break
                    ok = [*[k for k in last if k in ok], *ok[np.argsort(d[ok])][::max(1, len(ok)//90)]]; s0 = Vector(c_+n[i]*.012)
                    for k in ok:
                        w = Vector(near[k])-s0; l = w.length
                        if bvh.ray_cast(s0, w/l, l-.02)[0] is None: keep[i] = True; last = [k, *[x for x in last if x != k]][:6]; break
                    if keep[i]: break
            key = np.unique(np.round(p, 3), axis=0, return_inverse=True)[1].reshape(-1)[t]; on = np.zeros(key.max()+1, bool); on[key[keep].ravel()] = True     # neighbours of what is seen stay too
            keep |= on[key].any(1) & (e > .2)
            t = t[keep]; u, inv = np.unique(t, return_inverse=True); B.update({k: [a[k][u]] for k in m.COLS}, tri=[inv.reshape(-1, 3)], n=[len(u)])
        print(name, n0, '->', sum(m.count().values()), flush=True)
        if not dry: m.save(DIR+'/%s.npz' % name)
if __name__ == '__main__': main([a for a in sys.argv[1:] if a != 'dry'], dry='dry' in sys.argv)
