"""Mesh tools: smooth surfaces from a coarse cage, and clean cuts along outlines drawn in one view."""
import bpy, numpy as np, shapely
from shapely.geometry import Polygon, LineString
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
AX = {'side': (1, 2), 'top': (0, 1), 'front': (0, 2), 'rear': (0, 2)}
class Mesh:
    def __init__(s, V, F, N=None): s.V = np.asarray(V, float).reshape(-1, 3); s.F = np.asarray(F, int).reshape(-1, 3); s.N = face_smooth(s.V, s.F) if N is None else np.asarray(N, float)
    def fn(s): a = s.V[s.F]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); return n/(np.linalg.norm(n, axis=1)[:, None]+1e-12)
    def c(s): return s.V[s.F].mean(1)
    def take(s, m): u, i = np.unique(s.F[m], return_inverse=True); return Mesh(s.V[u], i.reshape(-1, 3), s.N[u])
    def move(s, d): return Mesh(s.V+s.N*d, s.F, s.N)
    def shift(s, v): return Mesh(s.V+np.asarray(v, float), s.F, s.N)
    def flip(s): return Mesh(s.V, s.F[:, ::-1], -s.N)
    def mirror(s): k = np.array([-1, 1, 1]); return Mesh(s.V*k, s.F[:, ::-1], s.N*k)
    def both(s): return join([s, s.mirror()])
def join(ms):
    ms = [m for m in ms if m is not None and len(m.F)]; o = np.cumsum([0]+[len(m.V) for m in ms])
    return Mesh(np.concatenate([m.V for m in ms]), np.concatenate([m.F+k for m, k in zip(ms, o)]), np.concatenate([m.N for m in ms]))
def face_smooth(V, F):
    a = V[F]; n = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/(np.linalg.norm(N, axis=1)[:, None]+1e-12)
def sharp(m, ang=35):
    """split normals where neighbouring faces meet at more than ang degrees"""
    fn = m.fn(); A = np.linalg.norm(np.cross(m.V[m.F[:, 1]]-m.V[m.F[:, 0]], m.V[m.F[:, 2]]-m.V[m.F[:, 0]]), axis=1); key = weld_ids(m.V, .02); K = key[m.F]; c = np.cos(np.radians(ang))
    o = np.argsort(K.ravel(), kind='stable'); f = np.repeat(np.arange(len(m.F)), 3)[o]; st = np.r_[0, np.cumsum(np.bincount(K.ravel(), minlength=key.max()+1))]; N = np.zeros((len(m.F)*3, 3)); inv = o
    for i in range(len(st)-1):
        g = f[st[i]:st[i+1]]
        if len(g): w = (fn[g]@fn[g].T > c)*A[g][None]; N[inv[st[i]:st[i+1]]] = w@fn[g]
    N /= np.linalg.norm(N, axis=1)[:, None]+1e-12; return dedupe(Mesh(m.V[m.F].reshape(-1, 3), np.arange(len(m.F)*3).reshape(-1, 3), N))
def dedupe(m):
    k = np.round(np.c_[m.V*50, m.N*100]).astype(np.int64); _, i, v = np.unique(k, axis=0, return_index=True, return_inverse=True); return Mesh(m.V[i], v.reshape(-1)[m.F], m.N[i])
def weld_ids(V, tol):
    p = cKDTree(V).query_pairs(tol, output_type='ndarray'); n = len(V)
    return connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), shape=(n, n)), directed=False)[1]
def weld(m, tol=.02):
    k = weld_ids(m.V, tol); _, first = np.unique(k, return_index=True); F = k[m.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); return Mesh(m.V[first], F[ok], m.N[first]), ok
# ---------- subdivision
def _sub(V, Q, lv, crease, limit=True):
    me = bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in q) for q in Q]); ob = bpy.data.objects.new('c', me); bpy.context.collection.objects.link(ob)
    if crease:
        at = me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        for e in me.edges: at.data[e.index].value = crease.get(tuple(sorted(e.vertices)), 0.)
    md = ob.modifiers.new('s', 'SUBSURF'); md.levels = lv; md.use_limit_surface = limit; md.quality = 4; md.boundary_smooth = 'PRESERVE_CORNERS'
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); n = len(em.vertices); co = np.empty(n*3); em.vertices.foreach_get('co', co); no = np.empty(n*3); em.vertices.foreach_get('normal', no)
    F = np.array([p.vertices[:] for p in em.polygons]); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return co.reshape(-1, 3), F, no.reshape(-1, 3)
def subdiv(V, Q, lv=2, crease=None, fit=4, sym=True):
    """smooth surface that passes (nearly) through the cage points. sym: the cage is the +x half and x=0 is its mirror line"""
    V = np.asarray(V, float); Q = np.asarray(Q); crease = crease or {}
    if sym:
        mid = np.abs(V[:, 0]) < 1e-6; idx = np.arange(len(V)); mi = idx.copy(); mi[~mid] = len(V)+np.arange((~mid).sum()); W = np.r_[V, V[~mid]*[-1, 1, 1]]; QQ = np.r_[Q, mi[Q][:, ::-1]]
        cr = dict(crease); cr.update({tuple(sorted((mi[a], mi[b]))): v for (a, b), v in crease.items()})
    else: W, QQ, cr = V, Q, crease
    P = W.copy()
    for _ in range(fit): co, _, _ = _sub(P, QQ, 1, cr); P += .8*(W-co[:len(W)])
    co, F, no = _sub(P, QQ, lv, cr); d1 = np.linalg.norm(co[F[:, 0]]-co[F[:, 2]], axis=1); d2 = np.linalg.norm(co[F[:, 1]]-co[F[:, 3]], axis=1); a = (d1 <= d2)[:, None]
    T = np.r_[np.where(a, F[:, [0, 1, 2]], F[:, [0, 1, 3]]), np.where(a, F[:, [0, 2, 3]], F[:, [1, 2, 3]])]; return Mesh(co, T, no)
# ---------- cutting
def as_poly(p):
    if hasattr(p, 'geom_type'): return p
    q = Polygon(p); return q if q.is_valid else q.buffer(0)
def split(m, poly, view, sel=None):
    """cut the faces along the outline. returns the new mesh and which faces lie inside"""
    poly = as_poly(poly); ax = AX[view]; k = 3-sum(ax); fn = m.fn(); s = np.abs(fn[:, k]) > .03
    if sel is not None: s &= sel(m.c(), fn)
    P = m.V[:, ax]; ids = np.where(s)[0]; T = shapely.polygons(P[m.F[ids]]); shapely.prepare(poly); hit = shapely.intersects(poly, T); full = shapely.contains(poly, T); inside = np.zeros(len(m.F), bool); inside[ids[full]] = True
    part = hit & ~full; pid = ids[part]; keep = np.ones(len(m.F), bool); V = [m.V]; N = [m.N]; F = []; I = []; n = len(m.V)
    for i, t in zip(pid, T[part]):
        a = shapely.intersection(t, poly); b = shapely.difference(t, poly); f = m.F[i]; p = P[f]; D = (p[1]-p[0])[0]*(p[2]-p[0])[1]-(p[1]-p[0])[1]*(p[2]-p[0])[0]
        if a.area < 1e-3: continue
        if b.area < 1e-3: inside[i] = True; continue
        keep[i] = False
        for g, z in ((a, True), (b, False)):
            for q in shapely.get_parts(g):
                if q.geom_type != 'Polygon' or q.area < 1e-4: continue
                for tr in shapely.get_parts(shapely.constrained_delaunay_triangles(q)):
                    c = np.array(tr.exterior.coords)[:3]; w = c-p[0]; u = (w[:, 0]*(p[2]-p[0])[1]-w[:, 1]*(p[2]-p[0])[0])/D; v = ((p[1]-p[0])[0]*w[:, 1]-(p[1]-p[0])[1]*w[:, 0])/D; B = np.stack([1-u-v, u, v], 1)
                    if np.linalg.det(np.c_[c, np.ones(3)])*D < 0: B = B[::-1]
                    V.append(B@m.V[f]); nn = B@m.N[f]; N.append(nn/np.linalg.norm(nn, axis=1)[:, None]); F.append([n, n+1, n+2]); I.append(z); n += 3
    if not F: return m, inside
    r = Mesh(np.concatenate(V), np.r_[m.F[keep], np.array(F)], np.concatenate(N)); r, ok = weld(r); I = np.r_[inside[keep], np.array(I)][ok]; return r, I
def rim(m, I):
    """directed edges of the faces outside I that border faces inside I"""
    F = m.F[~I]; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); G = m.F[I]; H = np.concatenate([G[:, [1, 0]], G[:, [2, 1]], G[:, [0, 2]]]); n = len(m.V); return E[np.isin(E[:, 0]*n+E[:, 1], H[:, 0]*n+H[:, 1])]
def wall(m, E, d, direction=None):
    """strip that turns inward from the edges E, d mm deep (one number, or one for each point of m)"""
    a, b = m.V[E[:, 0]], m.V[E[:, 1]]; D = (-m.N if direction is None else np.tile(np.asarray(direction, float), (len(m.V), 1)))*np.broadcast_to(d, len(m.V))[:, None]; a2, b2 = a+D[E[:, 0]], b+D[E[:, 1]]; n = len(E); V = np.concatenate([a, b, b2, a2]); i = np.arange(n)
    return sharp(Mesh(V, np.r_[np.c_[i+n, i, i+2*n], np.c_[i, i+3*n, i+2*n]]), 40)
def opening(m, poly, view, sel=None, depth=20, direction=None):
    """-> mesh with the hole, the cut-out piece, the wall round the hole"""
    r, I = split(m, poly, view, sel); return r.take(~I), r.take(I), (wall(r, rim(r, I), depth, direction) if depth else None)
def recess(m, poly, view, sel, depth):
    """press the skin in by depth(V) mm inside the outline. -> mesh, floor, wall round it"""
    r, I = split(m, poly, view, sel); d = depth(r.V); g = Mesh(r.V-r.N*d[:, None], r.F, r.N).take(I); return r.take(~I), Mesh(g.V, g.F), wall(r, rim(r, I), d)
def gap(m, line, view, sel=None, w=3.6, depth=8, closed=False):
    """panel joint: a narrow groove. -> mesh, groove"""
    g = line if hasattr(line, 'geom_type') else LineString(np.r_[line, line[:1]] if closed else line); r, I = split(m, g.buffer(w/2, cap_style='flat', join_style='mitre'), view, sel)
    if not I.any(): return m, None
    return r.take(~I), join([wall(r, rim(r, I), depth), r.take(I).move(-depth)])
# ---------- simple solids
def grid(P, closed_u=False, closed_v=False, ang=40):
    """surface through a (n,m,3) array of points"""
    P = np.asarray(P, float); n, k = P.shape[:2]; i, j = np.meshgrid(np.arange(n if closed_u else n-1), np.arange(k if closed_v else k-1), indexing='ij'); a = (i*k+j).ravel(); b = (((i+1) % n)*k+j).ravel(); c = (((i+1) % n)*k+(j+1) % k).ravel(); d = (i*k+(j+1) % k).ravel()
    m = Mesh(P.reshape(-1, 3), np.r_[np.c_[a, b, c], np.c_[a, c, d]]); q = m.V[m.F]; ok = np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1) > 1e-6; return sharp(Mesh(m.V, m.F[ok], m.N), ang)
SEG = [1.]      # lower it for the distant versions: fewer sides on round parts
def lathe(prof, n=48, axis=0, ang=35):
    """profile (axial, radius) turned about an axis through the origin"""
    n = max(8, round(n*SEG[0]))
    p = np.asarray(prof, float); t = np.linspace(0, 2*np.pi, n, endpoint=False); o = [i for i in range(3) if i != axis]; P = np.zeros((len(p), n, 3)); P[..., axis] = p[:, :1]; P[..., o[0]] = p[:, 1:]*np.cos(t); P[..., o[1]] = p[:, 1:]*np.sin(t); return grid(P, closed_v=True, ang=ang)
def plate(poly, view, at, t, bevel=0, ang=40):
    """flat plate: outline in one view, from at to at+t along the other axis"""
    poly = as_poly(poly); ax = AX[view]; k = 3-sum(ax); sg = 1 if k != 1 else -1; out = []
    lay = [(poly, at), (poly, at+t)] if not bevel else [(poly.buffer(-bevel), at), (poly, at+bevel), (poly, at+t-bevel), (poly.buffer(-bevel), at+t)]
    def V3(c, h): v = np.zeros((len(c), 3)); v[:, ax[0]] = c[:, 0]; v[:, ax[1]] = c[:, 1]; v[:, k] = h; return v
    for p, h, s in ((lay[0][0], lay[0][1], -1), (lay[-1][0], lay[-1][1], 1)):
        for tr in shapely.get_parts(shapely.constrained_delaunay_triangles(p)):
            c = np.array(shapely.geometry.polygon.orient(tr).exterior.coords)[:3]; out.append(Mesh(V3(c if s*sg > 0 else c[::-1], h), [[0, 1, 2]]))
    for g in shapely.get_parts(poly):
        for r in [g.exterior]+list(g.interiors):
            for (p, h), (q, h2) in zip(lay[:-1], lay[1:]):
                c = np.array(r.coords)[:-1]; e = c if p is poly else near(c, p); f = c if q is poly else near(c, q); ccw = r.is_ccw
                P = np.stack([V3(e, h), V3(f, h2)]); w = grid(P, closed_v=True, ang=ang); inside = r is not g.exterior; good = (ccw != inside) == (sg > 0); out.append(w if good else w.flip())
    r = weld(join(out))[0]; r = sharp(r, ang); return r
def near(c, p): b = p.boundary; return np.array([b.interpolate(b.project(shapely.Point(q))).coords[0] for q in c])
def tube(path, r, n=10, closed=False):
    n = max(4, round(n*SEG[0]))
    p = np.asarray(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [0, 0, 1.]); bad = np.linalg.norm(u, axis=1) < .1; u[bad] = np.cross(t[bad], [1., 0, 0]); u /= np.linalg.norm(u, axis=1)[:, None]
    for i in range(1, len(u)): u[i] *= np.sign(u[i]@u[i-1]) or 1
    v = np.cross(t, u); a = np.linspace(0, 2*np.pi, n, endpoint=False)[None, :, None]; R = np.broadcast_to(np.asarray(r, float), len(p))[:, None, None]; P = p[:, None]+R*(np.cos(a)*u[:, None]+np.sin(a)*v[:, None]); P = np.concatenate([p[:1, None]+0*P[:1], P, p[-1:, None]+0*P[:1]]); return outward(grid(P, closed_v=True, ang=60))
def outward(m):
    """turn a closed solid so that its faces point out"""
    a = m.V[m.F]; return m.flip() if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() < 0 else m
def capped(S, ang=40):
    g = grid(S, closed_v=True, ang=ang); c = [grid(np.stack([np.repeat(s.mean(0)[None], len(s), 0), s]), closed_v=True, ang=ang) for s in (S[0], S[-1])]; return join([g, c[0], c[1].flip()])
def loft(secs, **k):
    """closed solid through a row of closed sections"""
    return outward(capped(np.array(secs, float), **k))
def turn(m, axis):
    """a part built along +x, turned so that +x points along axis"""
    n = np.asarray(axis, float); n = n/np.linalg.norm(n); u = np.cross([0, 0, 1.] if abs(n[2]) < .95 else [0, 1., 0], n); u /= np.linalg.norm(u); R = np.stack([n, u, np.cross(n, u)]); return Mesh(m.V@R, m.F, m.N@R)
def caster(m):
    """f(origin, direction) -> point and normal where the line first meets the mesh, or None"""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons(m.V.tolist(), m.F.tolist())
    def f(o, d): h = T.ray_cast(tuple(map(float, o)), tuple(map(float, d))); return None if h[0] is None else (np.array(h[0]), np.array(h[1]))
    return f
