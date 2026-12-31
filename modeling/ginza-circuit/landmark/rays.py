"""Looks for holes: rays from eye points on the course that pass the back of a face and then see nothing (or something far behind). python3 rays.py s0 s1 file ..."""
from lib import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter, defaultdict
s0, s1 = map(float, sys.argv[1:3]); F = sys.argv[3:]; V, T, tag = [], [], []; o = 0
for f in F:
    m = Mesh.load(DIR+'/%s.npz' % f)
    for b, B in m.arrays().items(): V.append(B['pos']); T.append(B['tri']+o); o += len(B['pos']); tag += [(f, m.names[i]) for i in B['mat'][B['tri'][:, 0], 0]]
V = np.concatenate(V).astype(float); T = np.concatenate(T); bvh = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); N = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
hit, where = Counter(), defaultdict(list); n = 0
for s in np.arange(s0, s1, 8):
    for d in (-3.5, 0, 3.5):
        c = course.pos(s, d, 1.6)
        for az in np.arange(0, 360, 3.):
            for el in (-1, 1, 3, 6, 9, 13, 18, 25, 33, 42, 55, 70):
                a, e = np.radians(az), np.radians(el); v = Vector((np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e))); p = Vector(c); n += 1; first = None; t0 = 0
                for _ in range(12):
                    x, _n, i, t = bvh.ray_cast(p, v, 260)
                    if x is None: break
                    if N[i]@A(*v) < 0: break
                    first = first or (i, x, t0+t); t0 += t+.004; p = x+v*.004
                if first and (x is None or t0+t-first[2] > 12): k = tag[first[0]]; hit[k] += 1; where[k].append((*[round(q, 1) for q in first[1]], int(s), round(first[2])))
print(n, 'rays'); 
for k, c in hit.most_common(18): w = where[k]; print(c, k, w[0], w[len(w)//2], w[-1])
