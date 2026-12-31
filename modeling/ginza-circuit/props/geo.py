"""Building blocks for props: rounded boxes, turned parts, tubes, extrusions, bolts, sign faces, cut-out cards. All one-sided, uv in metres."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import Mesh, place, WORK, OUT
PROPS = WORK+'/props'; LIB = PROPS+'/lib'; TEX = WORK+'/tex'; os.makedirs(LIB, exist_ok=True)
# ---- the few tints used (one list for all props)
WHITE = (.86, .86, .84); GREY = (.42, .43, .44); DARK = (.085, .09, .095); BLACK = (.03, .03, .032); BRONZE = (.12, .095, .07); RED = (.62, .035, .03); BLUE = (.03, .11, .36); NAVY = (.02, .035, .09); YELLOW = (.85, .55, .03); GREEN = (.03, .16, .09); ORANGE = (.9, .24, .02); CREAM = (.78, .72, .6); WARM = (1., .70, .40); COOL = (.80, .92, 1.); ONE = (1, 1, 1)
_S = {}
def sheets():
    if not _S:
        for f in (TEX+'/signs.json', TEX+'/leaves.json', PROPS+'/sheets.json'):
            if os.path.exists(f):
                for k, v in json.load(open(f)).items():
                    if isinstance(v, dict) and 'items' in v: _S[k] = v
    return _S
MISSING = set()
def item(sheet, name):
    """uv box and size of a sheet item; a name ending in * takes any that begins so"""
    it = sheets().get(sheet, {}).get('items', {})
    if name in it: return it[name]
    if name.endswith('*'):
        c = sorted(k for k in it if k.startswith(name[:-1]))
        if c: return it[c[0]]
    MISSING.add((sheet, name)); return dict(uv=[0, 0, 1, 1], w=1., h=1., kind='?')
def rot(axis, a):
    c, s = np.cos(a), np.sin(a); M = np.eye(4); i, j = dict(x=(1, 2), y=(2, 0), z=(0, 1))[axis]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
def move(x, y=0., z=0.): M = np.eye(4); M[:3, 3] = (x, y, z); return M
def unit(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-12)
def frame(p, z, x=(1, 0, 0)):
    """4x4 with local z along `z` at p"""
    z = unit(z); x = np.asarray(x, float); x = x-z*(x@z)
    if np.linalg.norm(x) < 1e-3: x = np.cross((0, 1, 0), z)
    x = unit(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
def earclip(P):
    P = np.asarray(P, float); idx = list(range(len(P))); T = []; cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); guard = 0
    while len(idx) > 3 and guard < 9999:
        guard += 1; ok = False
        for k in range(len(idx)):
            i, j, l = idx[k-1], idx[k], idx[(k+1) % len(idx)]
            if cr(P[i], P[j], P[l]) <= 1e-12: continue
            if any(cr(P[i], P[j], P[m]) >= 0 and cr(P[j], P[l], P[m]) >= 0 and cr(P[l], P[i], P[m]) >= 0 for m in idx if m not in (i, j, l)): continue
            T.append((i, j, l)); idx.pop(k); ok = True; break
        if not ok: idx.pop(0)
    if len(idx) == 3: T.append(tuple(idx))
    return T
class G(Mesh):
    def __init__(s, coarse=False): super().__init__(); s.M = np.eye(4); s._st = []; s.lights = []; s.solid = []; s.cov = {}; s.coarse = coarse      # coarse: plain boxes, thin bars with three sides, no bolts
    def __call__(s, M): s._next = M; return s
    def __enter__(s): s._st.append(s.M); s.M = s.M@s._next; return s
    def __exit__(s, *a): s.M = s._st.pop()
    def add(s, bucket, pos, tri, uv, mat, nrm=None, **k):
        pos = np.asarray(pos, float).reshape(-1, 3)@s.M[:3, :3].T+s.M[:3, 3]; tri = np.asarray(tri, int).reshape(-1, 3)
        if np.linalg.det(s.M[:3, :3]) < 0: tri = tri[:, ::-1]
        if nrm is not None: nrm = np.asarray(nrm, float).reshape(-1, 3)@np.linalg.inv(s.M[:3, :3]); nrm = nrm/np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)[:, None]
        super().add(bucket, pos, tri, uv, mat, nrm=nrm, **k)
    def pt(s, p): return (s.M[:3, :3]@np.asarray(p, float)+s.M[:3, 3])
    def light(s, p, color, power, radius=.1, kind='lamp', dir=None, angle=None):
        q = dict(pos=[round(float(v), 3) for v in s.pt(p)], color=list(color), power=power, radius=radius, kind=kind)
        if dir is not None: q['dir'] = [round(float(v), 3) for v in unit(s.M[:3, :3]@np.asarray(dir, float))]; q['angle'] = angle or 120
        s.lights.append(q)
    def coll(s, lo, hi): s.solid.append(dict(type='box', lo=list(map(float, lo)), hi=list(map(float, hi))))
    def caps(s, p0, p1, r): s.solid.append(dict(type='capsule', p0=list(map(float, p0)), p1=list(map(float, p1)), r=r))
    # ---- shapes
    def rbox(s, lo, hi, mat, r=.008, skip='', bucket='solid', **k):
        """box with bevelled edges that shade round (44 triangles)"""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); r = min(r, (hi-lo).min()*.45); L = 'xyz'; sk = {(L.index(c.lower()), 1 if c.isupper() else 0) for c in skip}
        faces = [(a, g) for a in range(3) for g in (0, 1) if (a, g) not in sk]; V, N, U, T = [], [], [], []
        if s.coarse:
            for a, g in faces:
                b, c = (a+1) % 3, (a+2) % 3; P = []
                for sb, sc in ((0, 0), (1, 0), (1, 1), (0, 1)): p = np.zeros(3); p[a] = hi[a] if g else lo[a]; p[b] = hi[b] if sb else lo[b]; p[c] = hi[c] if sc else lo[c]; P.append(p)
                o = len(V); V += P; N += [np.eye(3)[a]*(1 if g else -1)]*4; U += [(p[1], p[2]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1]) for p in P]; T += [(o, o+1, o+2), (o, o+2, o+3)] if g else [(o, o+2, o+1), (o, o+3, o+2)]
            s.add(bucket, V, T, U, mat, nrm=N, **k); return
        def corner(a, g, sb, sc):
            p = np.zeros(3); p[a] = hi[a] if g else lo[a]
            for ax, sd in zip(((a+1) % 3, (a+2) % 3), (sb, sc)): p[ax] = (hi[ax]-(0 if (ax, 1) in sk else r)) if sd else (lo[ax]+(0 if (ax, 0) in sk else r))
            return p
        def uv(a, p): return (p[1], p[2]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1])
        n_ = lambda a, g: np.eye(3)[a]*(1 if g else -1)
        def poly(P, Ns, ax):
            o = len(V); V.extend(P); N.extend(Ns); U.extend(uv(ax, p) for p in P); P = np.array(P); q = np.cross(P[1]-P[0], P[2]-P[0]); f = q@np.sum(Ns, 0) < 0
            for i in range(1, len(P)-1): T.append((o, o+i+1, o+i) if f else (o, o+i, o+i+1))
        for a, g in faces: poly([corner(a, g, 0, 0), corner(a, g, 1, 0), corner(a, g, 1, 1), corner(a, g, 0, 1)], [n_(a, g)]*4, a)
        for i, (a, g) in enumerate(faces):
            for b, h in faces[i+1:]:
                if a == b: continue
                c = 3-a-b
                def cn(fa, ga, other, go, sc):   # corner of face fa next to face (other,go) at side sc of axis c
                    sd = {other: go, c: sc}; return corner(fa, ga, sd[(fa+1) % 3], sd[(fa+2) % 3])
                poly([cn(a, g, b, h, 0), cn(a, g, b, h, 1), cn(b, h, a, g, 1), cn(b, h, a, g, 0)], [n_(a, g)]*2+[n_(b, h)]*2, a)
        for gx in (0, 1):
            for gy in (0, 1):
                for gz in (0, 1):
                    if {(0, gx), (1, gy), (2, gz)} & sk: continue
                    poly([corner(0, gx, gy, gz), corner(1, gy, gz, gx), corner(2, gz, gx, gy)], [n_(0, gx), n_(1, gy), n_(2, gz)], 0)
        s.add(bucket, V, T, U, mat, nrm=N, **k)
    def lathe(s, prof, mat, n=12, sharp=38, bucket='solid', arc=None, vscale=1., flat=False, **k):
        """turned part around z; prof = [(r, z), ...] upwards with the outside to the right"""
        n = min(n, 9) if s.coarse and arc is None else n; P = np.asarray(prof, float); d = np.diff(P, axis=0); L = np.hypot(*d.T); keep = L > 1e-9; P = np.vstack([P[:1], P[1:][keep]]); d = np.diff(P, axis=0); L = np.hypot(*d.T); nn = np.c_[d[:, 1], -d[:, 0]]/L[:, None]
        cs = np.cos(np.radians(sharp)); A = np.linspace(0, 2*np.pi, n+1) if arc is None else np.linspace(arc[0], arc[1], n+1); C, S = np.cos(A), np.sin(A); R = max(P[:, 0].max(), 1e-3); V, Nn, U, T = [], [], [], []; o = 0; cum = np.r_[0, np.cumsum(L)]
        for i in range(len(d)):
            na = nn[i]+nn[i-1] if i and nn[i]@nn[i-1] > cs else nn[i]; nb = nn[i]+nn[i+1] if i+1 < len(d) and nn[i]@nn[i+1] > cs else nn[i]
            for (r, z), q, v in ((P[i], na, cum[i]), (P[i+1], nb, cum[i+1])):
                q = q/np.linalg.norm(q); V.append(np.c_[r*C, r*S, np.full(n+1, z)]); Nn.append(np.c_[q[0]*C, q[0]*S, np.full(n+1, q[1])]); U.append(np.c_[A*R*vscale, np.full(n+1, v)])
            a = np.arange(n)+o; b = a+n+1
            if P[i, 0] > 1e-9: T.append(np.c_[a, a+1, b+1] if P[i+1, 0] > 1e-9 else np.c_[a, a+1, b])
            if P[i+1, 0] > 1e-9: T.append(np.c_[a, b+1, b])
            o += 2*(n+1)
        s.add(bucket, np.concatenate(V), np.concatenate(T), np.concatenate(U), mat, nrm=None if flat else np.concatenate(Nn), **k)
    def cyl(s, p0, p1, r, mat, n=10, bev=0., caps=True, **k):
        """round bar from p0 to p1 with flat ends"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); h = np.linalg.norm(p1-p0); pr = [(r, 0), (r, h)] if not bev else [(r-bev, 0), (r, bev), (r, h-bev), (r-bev, h)]
        if caps: pr = [(0, 0)]+pr+[(0, h)]
        with s(frame(p0, p1-p0)): s.lathe(pr, mat, n, **k)
    def tube(s, path, r, mat, n=8, caps=True, **k):
        n = max(n, 3); P = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), (len(P),))
        if s.coarse and r.max() < .05: n = 3; caps = False; i = np.unique(np.r_[np.arange(0, len(P), 2), len(P)-1]) if len(P) > 6 else np.arange(len(P)); P, r = P[i], r[i]
        m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; t = np.vstack([d[:1], d[:-1]+d[1:], d[-1:]]); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
        x = frame((0, 0, 0), t[0])[:3, 0]; A = np.linspace(0, 2*np.pi, n+1); V, N, U = [], [], []; cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for i in range(m):
            x = unit(x-t[i]*(x@t[i])); y = np.cross(t[i], x); q = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y; ms = 1. if i in (0, m-1) else 1/max(np.sqrt((1+d[i-1]@d[i])/2), .5); V.append(P[i]+q*r[i]*ms); N.append(q); U.append(np.c_[A*r.max(), np.full(n+1, cum[i])])
        a = (np.arange(m-1)[:, None]*(n+1)+np.arange(n)).ravel(); T = [np.c_[a, a+1, a+n+2], np.c_[a, a+n+2, a+n+1]]; s.add('solid', np.concatenate(V), np.concatenate(T), np.concatenate(U), mat, nrm=np.concatenate(N), **k)
        if caps:
            f = np.array([(0, i, i+1) for i in range(1, n-1)])
            s.add('solid', V[0][:n], f[:, ::-1], U[0][:n]*0+V[0][:n, :2], mat, nrm=-t[0], **k); s.add('solid', V[-1][:n], f, V[-1][:n, :2], mat, nrm=t[-1], **k)
    def ext(s, prof, p0, p1, mat, up=(0, 0, 1), caps=True, sharp=30, closed=True, uvs=1., **k):
        """prof (a, b) counter-clockwise seen from p0, pushed from p0 to p1; b = up, a = direction x up (for a push along +y: a = +x)"""
        P = np.asarray(prof, float); p0, p1 = np.asarray(p0, float), np.asarray(p1, float); w = p1-p0; h = np.linalg.norm(w); w = w/h; b = unit(np.asarray(up, float)-w*(np.asarray(up, float)@w)); a = np.cross(w, b); m = len(P); e = np.roll(P, -1, 0)-P
        if not closed: e = e[:-1]
        L = np.hypot(*e.T); nn = np.c_[e[:, 1], -e[:, 0]]/np.maximum(L, 1e-9)[:, None]; cs = np.cos(np.radians(sharp)); V, N, U, T = [], [], [], []; cum = 0.; W = lambda q: a*q[0]+b*q[1]; K = len(e)
        for i in range(K):
            if L[i] < 1e-7: continue
            pr, nx = (i-1) % K, (i+1) % K; na = nn[i]+nn[pr] if (closed or i) and nn[i]@nn[pr] > cs else nn[i]; nb = nn[i]+nn[nx] if (closed or i < K-1) and nn[i]@nn[nx] > cs else nn[i]; q0, q1 = W(P[i]), W(P[(i+1) % m]); o = len(V)
            V += [p0+q0, p0+q1, p1+q1, p1+q0]; na, nb = unit(W(na)), unit(W(nb)); N += [na, nb, nb, na]; U += [(0, cum), (0, cum+L[i]), (h, cum+L[i]), (h, cum)] if abs(w[2]) < .7 else [(cum, 0), (cum+L[i], 0), (cum+L[i], h), (cum, h)]; T += [(o, o+2, o+1), (o, o+3, o+2)]; cum += L[i]
        s.add('solid', V, T, np.array(U)*uvs, mat, nrm=N, **k)
        if caps:
            f = np.array(earclip(P)); Q = P@np.array([a, b]); s.add('solid', p1+Q, f[:, ::-1], P, mat, nrm=w, **k); s.add('solid', p0+Q, f, P, mat, nrm=-w, **k)
    def bolt(s, p, n=(0, 0, 1), r=.012, h=.01, mat='galvanized', **k):
        if s.coarse: return
        with s(frame(p, n)): s.lathe([(r, 0), (r, h), (0, h)], mat, 6, sharp=10, **k)
    def wire(s, p0, p1, sag=.1, r=.006, mat='rubber', n=3, seg=6, **k):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = np.linspace(0, 1, seg+1)[:, None]; P = p0+(p1-p0)*t; P[:, 2] -= (4*sag*t*(1-t))[:, 0]; s.tube(P, r, mat, n, caps=False, **k)
    def face(s, p, u, v, sheet, name, glow=0., tint=ONE, bucket='sign', both=False, uv=None):
        """sheet item on a flat face: p = lower left corner, u = width vector, v = height vector (seen from the visible side)"""
        p, u, v = (np.asarray(q, float) for q in (p, u, v)); a, b, c, d = uv or item(sheet, name)['uv']; q = [p, p+u, p+u+v, p+v]; w = [(a, b), (c, b), (c, d), (a, d)]
        s.quad(bucket, q, sheet, uv=w, glow=glow, tint=tint, nrm=np.cross(u, v)/max(np.linalg.norm(np.cross(u, v)), 1e-9))
        if both: s.quad(bucket, [q[1], q[0], q[3], q[2]], sheet, uv=[w[1], w[0], w[3], w[2]], glow=glow, tint=tint, nrm=-np.cross(u, v)/max(np.linalg.norm(np.cross(u, v)), 1e-9))
    def shape(s, p, u, v, sheet, name, pts, **k):
        """sign face cut to a polygon: pts in 0..1 of the item"""
        p, u, v = (np.asarray(q, float) for q in (p, u, v)); a, b, c, d = item(sheet, name)['uv']; pts = np.asarray(pts, float); n = len(pts); s.add('sign', p+np.outer(pts[:, 0], u)+np.outer(pts[:, 1], v), [(0, i, i+1) for i in range(1, n-1)], np.c_[a+(c-a)*pts[:, 0], b+(d-b)*pts[:, 1]], sheet, nrm=np.cross(u, v)/np.linalg.norm(np.cross(u, v)), **k)
    def solidquad(s, p, u, v, mat, both=False, **k):
        p, u, v = (np.asarray(q, float) for q in (p, u, v)); u, v = (v, u) if k.get('glow') and np.cross(u, v)[2] > .9*np.linalg.norm(np.cross(u, v)) else (u, v); s.quad('solid', [p, p+u, p+u+v, p+v], mat, **k)      # lamp panels look down
        if both: s.quad('solid', [p+u, p, p+v, p+u+v], mat, **k)
    # ---- hand-over
    def done(s, name, note=''):
        A = s.arrays(); bad = 0
        for b, B in A.items():
            if b in ('leaf',): continue
            p = B['pos'][B['tri']]; n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); bad += int(((n*B['nrm'][B['tri']].sum(1)).sum(1) < -1e-9).sum())
        t = sum(s.count().values()); s.save(f'{LIB}/.{name}.npz'); os.replace(f'{LIB}/.{name}.npz', f'{LIB}/{name}.npz')
        if '@' not in name: lo = np.min([B['pos'].min(0) for B in A.values()], 0); hi = np.max([B['pos'].max(0) for B in A.values()], 0); json.dump(dict(lights=s.lights, solid=s.solid, tris=t, lo=lo.round(3).tolist(), hi=hi.round(3).tolist(), note=note), open(f'{LIB}/{name}.json', 'w'))
        print(f'{name:28s} {t:6d} tris', s.count(), 'REVERSED %d' % bad if bad else ''); return t
def circ(r, n=12, a0=0., a1=2*np.pi): a = np.linspace(a0, a1, n, endpoint=abs(a1-a0) < 6.28); return np.c_[r*np.cos(a), r*np.sin(a)]
def rrect(w, h, r=.01, n=2):
    """rounded rectangle, counter-clockwise, centred"""
    q = []
    for cx, cy, a in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for t in np.radians(np.linspace(a, a+90, n+1)): q.append((cx+r*np.cos(t), cy+r*np.sin(t)))
    return q
def ibeam(w, h, t=.008, f=.01): return [(-w/2, -h/2), (w/2, -h/2), (w/2, -h/2+f), (t/2, -h/2+f), (t/2, h/2-f), (w/2, h/2-f), (w/2, h/2), (-w/2, h/2), (-w/2, h/2-f), (-t/2, h/2-f), (-t/2, -h/2+f), (-w/2, -h/2+f)]
