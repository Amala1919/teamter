"""Building kit for the landmarks. Facades are built flat in local metres (x = along the front, to the right seen from outside; y = into the building, so what sticks out has y < 0; z up)
and then laid along a ground line with bend()."""
import os, sys, json, glob, pickle, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from core import *
DIR = os.environ.get('LMDIR', WORK+'/landmark'); os.makedirs(DIR, exist_ok=True); course = Course(); A = lambda *a: np.array(a, float); rng = np.random.default_rng(7)
def building(tail, kind='bldg'):
    for f in sorted(glob.glob(DATA+'/%s_*.pkl' % kind)):
        for o in pickle.load(open(f, 'rb'))['objs']:
            if o['id'].endswith(tail): return o
def footprint(o): return max((p[3] for p in o['polys'] if p[1] == 'GroundSurface'), key=len)[:, :2].astype(float)
def clean(m):
    """drops empty faces; faces that look away from their own normals get flat ones"""
    for b, B in m.b.items():
        a = {k: np.concatenate(v) for k, v in B.items() if k != 'n'}; T, p = a['tri'], a['pos'].astype(float); n = np.cross(p[T[:, 1]]-p[T[:, 0]], p[T[:, 2]]-p[T[:, 0]]); l = np.linalg.norm(n, axis=1); ok = l > 1e-7; T, n = T[ok], n[ok]/l[ok][:, None]
        bad = (np.einsum('ij,ij->i', n, a['nrm'][T].mean(1)) < .02); i = T[bad].ravel(); o = len(p); new = {k: a[k][i].copy() for k in m.COLS}; new['nrm'] = np.repeat(n[bad], 3, 0).astype('f4'); T = T.copy(); T[bad] = np.arange(len(i)).reshape(-1, 3)+o
        a = {k: np.concatenate([a[k], new[k]]) for k in m.COLS}; u, inv = np.unique(T, return_inverse=True); B.update({k: [a[k][u]] for k in m.COLS}, tri=[inv.reshape(-1, 3)], n=[len(u)])
def out(name, m, lights=(), lightmap='vertex', **k):
    for B in m.b.values(): B['nrm'] = [v/np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None] for v in B['nrm']]
    if 'glass' in m.b: B = m.b['glass']; B['tint'] = [np.maximum(t, .001)**.4*np.clip((g/3.4)**1.3, .02, 1.7) for t, g in zip(B['tint'], B['glow'])]; B['glow'] = [g*0 for g in B['glow']]      # the renderer takes a room's strength from the tint
    os.makedirs(os.path.dirname(DIR+'/'+name), exist_ok=True); clean(m); m.save(DIR+'/%s.npz' % name); json.dump(dict(lightmap=lightmap, lights=[{a: (np.round(np.asarray(b, float), 3).tolist() if not isinstance(b, str) else b) for a, b in l.items()} for l in lights], **k), open(DIR+'/%s.json' % name, 'w')); print(name, m.count(), 'sum', sum(m.count().values()), 'lights', len(lights), flush=True)
def lamp(pos, color, power, radius=.05, kind='lamp', dir=None, angle=None):
    d = dict(pos=pos, color=color, power=power, radius=radius, kind=kind)
    if dir is not None: d.update(dir=dir, angle=angle or 60.)
    return d
WARM, NEUTRAL, COOL = (1, .72, .42), (1, .86, .68), (.86, .94, 1)
# ---- ground line of a facade -----------------------------------------------------------------
class Path:
    """polyline p0 -> p1 .. with the outside on its right. Corners below `smooth` degrees are taken as one round wall."""
    def __init__(s, pts, smooth=25., closed=False):
        p = s.p = np.asarray(pts, float)[:, :2]; d = np.diff(p, axis=0); s.l = np.linalg.norm(d, axis=1); s.t = d/s.l[:, None]; s.U = np.r_[0, np.cumsum(s.l)]; s.len = s.U[-1]
        n = s.nin = np.c_[-s.t[:, 1], s.t[:, 0]]                                   # into the building (left)
        a = np.r_[n[:1], n]; b = np.r_[n, n[-1:]]
        if closed: a[0] = n[-1]; b[-1] = n[0]
        m = a+b; m /= np.linalg.norm(m, axis=1)[:, None]; cs = (m*b).sum(1); s.m = m/np.maximum(cs, .3)[:, None]; s.sm = np.degrees(2*np.arccos(np.clip(cs, -1, 1))) < smooth
        s.sm &= np.degrees(2*np.arccos(np.clip(cs, -1, 1))) > .05; s.v = m
    def at(s, u, side=None):
        """point, offset vector (into the building), unit normal (in). side: u values telling which segment to use at a joint"""
        u = np.asarray(u, float); w = u if side is None else np.asarray(side, float); i = np.clip(np.searchsorted(s.U, w, 'right')-1, 0, len(s.l)-1); f = (u-s.U[i]); g = np.clip(f/s.l[i], 0, 1)[:, None]
        P = s.p[i]+s.t[i]*f[:, None]; A_, B_ = s.sm[i][:, None], s.sm[i+1][:, None]
        N = np.where(A_, s.v[i], s.nin[i])*(1-g)+np.where(B_, s.v[i+1], s.nin[i])*g; N /= np.linalg.norm(N, axis=1)[:, None]
        O = np.where(A_ | B_, np.where(A_, s.m[i], s.nin[i])*(1-g)+np.where(B_, s.m[i+1], s.nin[i])*g, s.nin[i]); O = np.where(g < 1e-5, s.m[i], np.where(g > 1-1e-5, s.m[i+1], O)); return P, O, N, s.t[i]
    def breaks(s, a, b, du=None):
        q = [a, b]+[x for x in s.U if a+1e-4 < x < b-1e-4]; q = sorted(q)
        if du: q = np.concatenate([np.linspace(x, y, max(1, int(np.ceil((y-x)/du-1e-6)))+1)[:-1] for x, y in zip(q[:-1], q[1:])]+[[b]])
        return np.array(q)
    def near(s, xy):
        """u of the point on the line nearest to xy"""
        r = np.asarray(xy, float)[:2]-s.p[:-1]; k = np.clip((r*s.t).sum(1), 0, s.l); i = np.linalg.norm(s.p[:-1]+s.t*k[:, None]-np.asarray(xy, float)[:2], axis=1).argmin(); return s.U[i]+k[i]
def bend(src, path, dst, z0=0., u0=0.):
    """lay a flat mesh along a ground line and add it to dst"""
    for b, B in src.arrays().items():
        p = B['pos'].astype(float); T = B['tri']; cu = np.zeros(len(p)); cu[T.ravel()] = np.repeat(p[T].mean(1)[:, 0], 3); u = p[:, 0]+u0
        P, O, N, t = path.at(u, u+(cu-p[:, 0])*1e-3+np.sign(cu-p[:, 0])*1e-4); q = np.c_[P+O*p[:, 1:2], p[:, 2]+z0]
        tt = np.c_[N[:, 1], -N[:, 0]]; n = B['nrm']; w = np.c_[tt*n[:, 0:1]+N*n[:, 1:2], n[:, 2]]
        mt = np.array([dst._m(x) for x in src.names]+[0])[B['mat']]; C = dst.b.setdefault(b, {k: [] for k in [*dst.COLS, 'tri', 'n']}); off = sum(C['n']); C['n'].append(len(p))
        for k, v in dict(B, pos=q, nrm=w, mat=mt).items():
            if k != 'tri': C[k].append(np.asarray(v, dst.COLS[k][1]))
        C['tri'].append(T+off)
def frame(p0, p1, z=0.):
    """4x4 for a straight front: local x p0 -> p1, y into the building"""
    p0, p1 = np.asarray(p0, float)[:2], np.asarray(p1, float)[:2]; t = (p1-p0)/np.linalg.norm(p1-p0); return np.array([[t[0], -t[1], 0, p0[0]], [t[1], t[0], 0, p0[1]], [0, 0, 1, z], [0, 0, 0, 1]])
# ---- pieces ----------------------------------------------------------------------------------
def smooth_line(p, crease=42.):
    """normals (left of the direction) at both ends of each part of a line, rounded over at bends below crease degrees"""
    p = np.asarray(p, float); d = np.diff(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; a, b = n.copy(), n.copy()
    for i in range(len(n)-1):
        if (d[i]*d[i+1]).sum() > np.cos(np.radians(crease)): v = n[i]+n[i+1]; v /= np.linalg.norm(v); b[i] = a[i+1] = v
    return a, b
def sweep(m, prof, us, mat, caps=True, crease=42., v0=0., **k):
    """moulding along x: prof = [(out, z), ...] from the bottom up, seen from outside (left of its direction is the air when going up with out > 0)"""
    p = np.asarray(prof, float); us = np.asarray(us, float); a, b = smooth_line(np.c_[p[:, 0], p[:, 1]], crease); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]+v0; n = len(us)
    for i in range(len(p)-1):
        if np.allclose(p[i], p[i+1]): continue
        P = np.concatenate([np.c_[us, np.full(n, -p[j, 0]), np.full(n, p[j, 1])] for j in (i, i+1)]); N = np.concatenate([np.tile((0, w[0], -w[1]), (n, 1)) for w in (a[i], b[i])]); j = np.arange(n-1); T = np.concatenate([np.c_[j, j+1, j+1+n], np.c_[j, j+1+n, j+n]])
        m.add('solid', P, T, np.c_[np.tile(us, 2), np.r_[np.full(n, L[i]), np.full(n, L[i+1])]], mat, nrm=N, **k)
    if caps:
        from shapely.geometry import Polygon
        q = [tuple(x) for x in p]+[(0, p[-1, 1]), (0, p[0, 1])]; g = Polygon(q).buffer(0)
        for t in tris(g):
            for x, sg in ((us[0], 1), (us[-1], -1)): r = np.c_[np.full(3, x), -t[:, 0], t[:, 1]]; m.add('solid', r[::sg], [(0, 1, 2)], np.c_[t[:, 0], t[:, 1]][::sg], mat, **k)
def tris(g):
    """triangles (counter-clockwise) of a shapely polygon"""
    import shapely
    if g.is_empty: return []
    r = []
    for h in getattr(g, 'geoms', [g]):
        if h.geom_type != 'Polygon' or h.area < 1e-9: continue
        for t in shapely.constrained_delaunay_triangles(h).geoms:
            q = np.array(t.exterior.coords)[:3]; r.append(q if np.cross(np.r_[q[1]-q[0], 0], np.r_[q[2]-q[0], 0])[2] > 0 else q[::-1])
    return r
def flat(m, g, mat, z=0., up=True, bucket='solid', **k):
    """horizontal sheet from a shapely polygon in x y"""
    for t in tris(g): t = t if up else t[::-1]; m.add(bucket, np.c_[t, np.full(3, z)], [(0, 1, 2)], t, mat, **k)
def front(m, g, mat, y=0., **k):
    """upright sheet from a shapely polygon in x z, seen from outside"""
    for t in tris(g): m.add('solid', np.c_[t[:, 0], np.full(3, y), t[:, 1]], [(0, 1, 2)], t, mat, **k)
def extrude(m, g, z0, z1, mat, bottom=False, top=True, **k):
    from shapely.geometry.polygon import orient
    for h in getattr(g, 'geoms', [g]):
        h = orient(h)
        for r in [h.exterior, *h.interiors]:
            q = np.array(r.coords); u = 0
            for a, b in zip(q[:-1], q[1:]): l = np.linalg.norm(b-a); m.quad('solid', [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat, uv=[(u, z0), (u+l, z0), (u+l, z1), (u, z1)], **k); u += l
        if top: flat(m, h, mat, z1, **k)
        if bottom: flat(m, h, mat, z0, up=False, **k)
def grid(m, xs, zs, mat, y=0., skip=None, **k):
    """flat wall x z made of cells; skip(xc, zc) -> True leaves a hole"""
    xs, zs = np.unique(np.round(xs, 4)), np.unique(np.round(zs, 4)); P = np.stack(np.meshgrid(xs, zs), -1).reshape(-1, 2); n = len(xs); T = []
    for j in range(len(zs)-1):
        for i in range(n-1):
            if skip and skip((xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2): continue
            a = j*n+i; T += [(a, a+1, a+1+n), (a, a+1+n, a+n)]
    if T: u = np.unique(T); r = np.zeros(len(P), int); r[u] = np.arange(len(u)); m.add('solid', np.c_[P[u, 0], np.full(len(u), y), P[u, 1]], r[np.array(T)], P[u], mat, nrm=(0, -1, 0), **k)
def div(a, b, d): return np.linspace(a, b, max(1, int(np.ceil((b-a)/d-1e-6)))+1)
def wall(m, x0, x1, z0, z1, holes, mat, y=0., du=3., dz=3., depth=.3, reveal=None, extra=(), rk=None, **k):
    """wall with openings. holes: (x0, x1, z0, z1) or (x0, x1, z0, zs, 'arch') (half round top starting at zs). Reveals go `depth` in."""
    xs = [*div(x0, x1, du), *extra]; zs = [*div(z0, z1, dz)]; hs = []; H = []
    for h in holes:
        a, b, c, d = h[:4]; r = (b-a)/2; H.append((a, b, c, d+(r if len(h) > 4 else 0))); xs += [a, b]; zs += [c, H[-1][3]]
        if len(h) > 4: zs.append(d)
    xs = [x for x in xs if x0-1e-6 <= x <= x1+1e-6 and (x in (x0, x1) or not any(abs(x-e) < .12 and x != e for q in H for e in q[:2]))]; zs = [z for z in zs if z0-1e-6 <= z <= z1+1e-6 and (z in (z0, z1) or not any(abs(z-e) < .12 and z != e for q in H for e in q[2:4]))]
    grid(m, xs, zs, mat, y, lambda x, z: any(q[0] < x < q[1] and q[2] < z < q[3] for q in H), **k); rm = reveal or mat; rk = k if rk is None else rk
    for h, q in zip(holes, H):
        a, b, c, d = h[:4]; w = depth
        m.quad('solid', [(a, y, c), (a, y+w, c), (a, y+w, d), (a, y, d)], rm, **rk); m.quad('solid', [(b, y+w, c), (b, y, c), (b, y, d), (b, y+w, d)], rm, **rk)
        m.quad('solid', [(a, y, c), (b, y, c), (b, y+w, c), (a, y+w, c)], rm, **rk)
        if len(h) > 4:
            r = (b-a)/2; xc = (a+b)/2; n = max(8, int(r*10)); t = np.linspace(np.pi, 0, n+1); X = xc+r*np.cos(t); Z = d+r*np.sin(t); I = np.arange(n)
            P = np.r_[np.c_[X, np.full(n+1, y), Z], np.c_[X, np.full(n+1, y), np.full(n+1, d+r)]]; T = np.r_[np.c_[I, I+1, I+1+n+1], np.c_[I, I+n+2, I+n+1]]; m.add('solid', P, T, P[:, [0, 2]], mat, nrm=(0, -1, 0), **k)
            P = np.r_[np.c_[X, np.full(n+1, y), Z], np.c_[X, np.full(n+1, y+w), Z]]; N = np.tile(np.c_[-np.cos(t), 0*t, -np.sin(t)], (2, 1)); T = np.r_[np.c_[I, I+n+1, I+n+2], np.c_[I, I+n+2, I+1]]; m.add('solid', P, T, np.c_[np.tile(t*r, 2), np.repeat([0, w], n+1)], rm, nrm=N, **rk)
        else: m.quad('solid', [(a, y+w, d), (b, y+w, d), (b, y, d), (a, y, d)], rm, **rk)
def arch_mould(m, xc, zs, r, prof, mat, y=0., n=None, a0=np.pi, a1=0., legs=0., **k):
    """moulding round an arch: prof = [(distance outward from the arch edge, out), ...] going outward"""
    n = n or max(10, int(r*10)); t = np.linspace(a0, a1, n+1); C, S = np.cos(t), np.sin(t); p = np.asarray(prof, float); pa, pb = smooth_line(p); X = np.r_[C]; I = np.arange(n)
    for i in range(len(p)-1):
        q = []
        for j, w in ((i, pa[i]), (i+1, pb[i])): R = r+p[j, 0]; q.append((np.c_[xc+R*C, np.full(n+1, y-p[j, 1]), zs+R*S], np.c_[w[0]*C, np.full(n+1, -w[1]), w[0]*S], np.c_[t*r, np.full(n+1, p[j, 0]+p[j, 1])]))
        o = n+1; m.add('solid', np.r_[q[0][0], q[1][0]], np.r_[np.c_[I, I+1, I+1+o], np.c_[I, I+1+o, I+o]], np.r_[q[0][2], q[1][2]], mat, nrm=np.r_[q[0][1], q[1][1]], **k)
def lathe(m, prof, at, mat, n=12, M=None, arc=None, crease=42., vaxis=2, **k):
    """turned piece: prof = [(radius, z), ...] from the bottom up"""
    p = np.asarray(prof, float); pa, pb = smooth_line(p, crease); t = np.linspace(0, 2*np.pi, n+1) if arc is None else np.linspace(*arc, n+1); C, S = np.cos(t), np.sin(t); I = np.arange(n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = n+1
    q = Mesh()
    for i in range(len(p)-1):
        P = np.r_[np.c_[p[i, 0]*C, p[i, 0]*S, np.full(o, p[i, 1])], np.c_[p[i+1, 0]*C, p[i+1, 0]*S, np.full(o, p[i+1, 1])]]; N = np.r_[np.c_[-pa[i, 0]*C, -pa[i, 0]*S, np.full(o, -pa[i, 1])], np.c_[-pb[i, 0]*C, -pb[i, 0]*S, np.full(o, -pb[i, 1])]]
        T = ([np.c_[I, I+1, I+1+o]] if p[i, 0] > 1e-6 else [])+([np.c_[I, I+1+o, I+o]] if p[i+1, 0] > 1e-6 else []); R = max(p[:, 0].max(), .05)
        if T: q.add('solid', P, np.concatenate(T), np.c_[np.tile(t*R, 2), np.r_[np.full(o, L[i]), np.full(o, L[i+1])]], mat, nrm=N, **k)
    m.join(q, (M if M is not None else np.eye(4))@place(at))
def tube(m, pts, r, mat, n=6, closed=False, ends=True, bucket='solid', **k):
    """round bar along a line"""
    p = np.asarray(pts, float); d = np.gradient(p, axis=0) if len(p) > 2 else np.repeat(p[1:]-p[:1], 2, 0); d /= np.linalg.norm(d, axis=1)[:, None]; r = np.broadcast_to(r, len(p))
    up = A(0, 0, 1) if np.abs(d[:, 2]).max() < .95 else (A(1, 0, 0) if np.abs(d[:, 0]).max() < .9 else A(0, 1, 0)); a = np.cross(up, d); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); t = np.linspace(0, 2*np.pi, n+1)
    N = a[:, None]*np.cos(t)[None, :, None]+b[:, None]*np.sin(t)[None, :, None]; P = p[:, None]+N*r[:, None, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = n+1; j, i = np.meshgrid(np.arange(len(p)-1), np.arange(n), indexing='ij'); q = (j*o+i).ravel()
    m.add(bucket, P.reshape(-1, 3), np.r_[np.c_[q, q+1, q+1+o], np.c_[q, q+1+o, q+o]], np.stack([np.broadcast_to(t*r[:, None], (len(p), o)), np.broadcast_to(L[:, None], (len(p), o))], -1).reshape(-1, 2), mat, nrm=N.reshape(-1, 3), **k)
    if ends:
        for e, s in ((0, -1), (-1, 1)): c = P[e][:-1]; m.add(bucket, c[::s], [(0, x, x+1) for x in range(1, n-1)], np.zeros((n, 2)), mat, nrm=d[e]*s, **k)
def beam(m, p, q, w, h, mat, up=(0, 0, 1), skip='', kind='box', t=.02, **k):
    """straight bar from p to q: w across, h along up. kind box, I (rolled section), T"""
    p, q, up = map(lambda v: np.asarray(v, float), (p, q, up)); d = q-p; l = np.linalg.norm(d); d /= l; a = np.cross(up, d); a /= np.linalg.norm(a); u = np.cross(d, a); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, a, u, p
    if kind == 'box': m.box((0, -w/2, -h/2), (l, w/2, h/2), mat, M, skip=skip, **k)
    if kind == 'I': m.box((0, -w/2, -h/2), (l, w/2, -h/2+t), mat, M, skip=skip, **k); m.box((0, -w/2, h/2-t), (l, w/2, h/2), mat, M, skip=skip, **k); m.box((0, -t/2, -h/2+t), (l, t/2, h/2-t), mat, M, skip='xXzZ', **k)
def bar(m, x0, x1, y0, y1, z0, z1, mat, skip='Y', **k): m.box((x0, y0, z0), (x1, y1, z1), mat, skip=skip, **k)
def window(m, x0, x1, z0, z1, y, mat, nx=2, nz=3, fr=.07, th=.05, room='room:office', light=(1, .9, .75), glow=1., fy=.06, k={}, bars=None):
    """pane with a room behind it plus frame and bars standing `fy` in front of the glass (y = glass plane)"""
    pane(m, x0, x1, z0, z1, y, None, 0, light, glow, name=room[5:]); f = y-fy; s = 'Y'
    bar(m, x0, x0+fr, f, y, z0, z1, mat, 'Yxz Z'.replace(' ', ''), **k); bar(m, x1-fr, x1, f, y, z0, z1, mat, 'YXzZ', **k); bar(m, x0+fr, x1-fr, f, y, z0, z0+fr, mat, 'YxXz', **k); bar(m, x0+fr, x1-fr, f, y, z1-fr, z1, mat, 'YxXZ', **k)
    for i in range(1, nx): x = x0+(x1-x0)*i/nx; bar(m, x-th/2, x+th/2, f+.008, y, z0+fr, z1-fr, mat, 'YzZ', **k)
    for z in ([z0+(z1-z0)*i/nz for i in range(1, nz)] if bars is None else bars): bar(m, x0+fr, x1-fr, f+.014, y, z-th/2, z+th/2, mat, 'YxX', **k)
def sheet(name): 
    f = WORK+'/tex/signs.json'; return json.load(open(f)).get(name) if os.path.exists(f) else None
# ---- rooms and printed sheets ----------------------------------------------------------------
_J = {}
def tex(n):
    if n not in _J: f = WORK+'/tex/'+n; _J[n] = json.load(open(f)) if os.path.exists(f) else {}
    return _J[n]
def room(kinds, i=0):
    """name of the i-th room of these kinds, first kind first"""
    kinds = kinds.split(); r = [n for k in kinds for n, v in sorted(tex('rooms.json').items()) if v['kind'] == k]; return 'room:'+(r[i % len(r)] if r else kinds[0])
def pick(sheet, w, h, i=0, kinds=None, top=6, word=None):
    s = tex('signs.json').get(sheet)
    if not s: return None
    r = [(abs(np.log((v['w']/v['h'])/(w/h))), n) for n, v in s['items'].items() if (not kinds or v['kind'] in kinds.split()) and (not word or word in n)]; r = sorted(r); r = [x for x in r if x[0] < r[0][0]+.35][:top] if r else r; return s['items'][r[i % len(r)][1]]['uv'] if r else None
def plate(m, p, sheet, uv, glow=0., tint=(1, 1, 1), back=(.8, .75, .65)):
    """printed or lit sheet on four corners (lower left first). Without a picture: a plain sheet"""
    if uv is None: m.quad('solid', p, 'plastic', tint=back, glow=glow*.5); return
    u0, v0, u1, v1 = uv; m.quad('sign', p, sheet, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], glow=glow, tint=tint)
def board(m, x0, x1, z0, z1, y, d, sheet, uv, glow=0., mat='metal_dark', tint=(1, 1, 1), rim=.02, back=(.8, .75, .65), skip='Y'):
    """box with a printed front: y = front plane, d = depth"""
    m.box((x0, y, z0), (x1, y+d, z1), mat, skip=skip+'y', tint=tint); r = rim
    for a, b, c, e in ((x0, x1, z0, z0+r), (x0, x1, z1-r, z1), (x0, x0+r, z0+r, z1-r), (x1-r, x1, z0+r, z1-r)): m.quad('solid', [(a, y, c), (b, y, c), (b, y, e), (a, y, e)], mat, tint=tint)
    plate(m, [(x0+r, y+.004, z0+r), (x1-r, y+.004, z0+r), (x1-r, y+.004, z1-r), (x0+r, y+.004, z1-r)], sheet, uv, glow, back=back)
def rivets(m, p, q, n, mat, step=.16, r=.022, **k):
    """rows of rivet heads (flat pyramids) from p to q, n = way they look"""
    p, q, n = A(*p), A(*q), A(*n); l = np.linalg.norm(q-p); d = (q-p)/l; e = np.cross(n, d); c = p+d*np.arange(step/2, l, step)[:, None]; k_ = len(c); P_ = np.concatenate([c+d*r, c+e*r, c-d*r, c-e*r, c+n*r*.7]); i = np.arange(k_)
    T = np.concatenate([np.c_[i+a*k_, i+b*k_, i+4*k_] for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]); N = np.concatenate([np.tile(v/np.linalg.norm(v), (k_, 1)) for v in (d+n, e+n, -d+n, -e+n, n)]); m.add('solid', P_, T, np.zeros((len(P_), 2)), mat, nrm=N, **k)
def pane(m, x0, x1, z0, z1, y, kinds, i=0, tint=(1, 1, 1), glow=1., wide=None, name=None):
    """glass front showing one room after the other in its true proportions; cuts the picture instead of squeezing it. Several rooms if the front is wider than `wide` metres"""
    n = max(1, int(round((x1-x0)/wide))) if wide else 1; w = (x1-x0)/n; h = z1-z0
    for j in range(n):
        r = 'room:'+name if name else room(kinds, i+j); v = tex('rooms.json').get(r[5:], dict(w=4.8, h=3.6)); a = v['w']/v['h']; a0 = x0+j*w
        if w/h < a: W_, H_ = h*a, h; u = (1-w/W_)/2; uv = [(u, 0), (1-u, 0), (1-u, 1), (u, 1)]
        else: W_, H_ = w, w/a; t = h/H_; uv = [(0, 0), (1, 0), (1, t), (0, t)]
        m.add('glass', [(a0, y, z0), (a0+w, y, z0), (a0+w, y, z1), (a0, y, z1)], [(0, 1, 2), (0, 2, 3)], uv, r, tint=tint, glow=glow, size=(W_, H_))
