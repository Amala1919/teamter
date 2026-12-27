"""Pieces and simple shapes. Millimetres. While building: +X toward the open side, +Y forward, +Z up; make.py turns it round for the export."""
import paths, numpy as np, shapely, functools, contextlib
from shapely.geometry import Polygon, Point, box as rect
from mesh import Mesh, join, sharp, grid, lathe as _lathe, plate as _plate, tube, turn, split, weld, SEG, outward, loft
R = np.random.default_rng(4); _S = R.bit_generator.state
def fresh(): R.bit_generator.state = _S       # the same house every time, whatever was built before it
def rot(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Z@Y@X
class House:
    """collects pieces: mesh, look, node it moves with, zone (ext or int: which texture it is painted on)"""
    def __init__(s, name): s.name = name; s.P = []; s.nodes = {'Body': (None, np.zeros(3))}; s.M = [(np.eye(3), np.zeros(3))]; s.node = 'Body'; s.zone = 'ext'; s.spots = {}; s.solid = []
    def pivot(s, name, at, parent='Body'): A, t = s.M[-1]; s.nodes[name] = (parent, A@np.asarray(at, float)+t); return name
    def spot(s, name, at): A, t = s.M[-1]; s.spots[name] = A@np.asarray(at, float)+t
    @contextlib.contextmanager
    def at(s, loc=(0, 0, 0), rx=0, ry=0, rz=0, node=None, zone=None):
        A, t = s.M[-1]; keep = s.node, s.zone; s.M.append((A@rot(rx, ry, rz), A@np.asarray(loc, float)+t)); s.node = node or s.node; s.zone = zone or s.zone
        try: yield s
        finally: s.M.pop(); s.node, s.zone = keep
    def add(s, m, look, loc=(0, 0, 0), rx=0, ry=0, rz=0, grain=None, node=None, zone=None, rnd=None):
        """grain: axis of the piece along which wood runs; its longest one if not given"""
        if grain is None: grain = int(np.ptp(m.V, axis=0).argmax())
        tc = m.V[:, [grain, (grain+1) % 3, (grain+2) % 3]]/1000; A, t = s.M[-1]; B = A@rot(rx, ry, rz); o = A@np.asarray(loc, float)+t
        s.P.append(dict(m=Mesh(m.V@B.T+o, m.F, m.N@B.T), look=look, tc=tc+R.uniform(-40, 40, 3), rnd=R.random() if rnd is None else rnd, node=node or s.node, zone=zone or s.zone)); return m
    def col(s, name, size, loc):
        """box for the game's collisions"""
        A, t = s.M[-1]; s.solid.append((name, np.asarray(size, float), A@np.asarray(loc, float)+t, A.copy()))
# ---------- shapes, each round its own origin
def puff(m, d):
    """a sheet moved out by d, its open edge left where it is, so that two of them back to back close"""
    k = np.unique(m.V.round(1), axis=0, return_inverse=True)[1].ravel(); E = np.sort(k[m.F][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); u, c = np.unique(E, axis=0, return_counts=True); rim = np.isin(k, u[c == 1]); V = m.move(d).V.copy(); V[rim] = m.V[rim]; return Mesh(V, m.F, m.N)
@functools.lru_cache(None)
def box(sx, sy, sz, b=None):
    """box with a chamfer b on every edge"""
    h = np.array([sx, sy, sz])/2; b = min(h)*.12 if b is None else b; b = min(b, min(h)*.95)
    if b <= 0: V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])*h; Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return sharp(Mesh(V, [t for q in Q for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]), 35)
    V = []; ix = {}
    for sg in np.ndindex(2, 2, 2):
        g = np.array(sg)*2-1
        for k in range(3): p = g*(h-b); p[k] = g[k]*h[k]; ix[sg+(k,)] = len(V); V.append(p)
    F = []
    def quad(a, b_, c, d, n):
        p = np.array([V[i] for i in (a, b_, c)]); F.extend([(a, b_, c), (a, c, d)] if np.cross(p[1]-p[0], p[2]-p[0])@n > 0 else [(a, c, b_), (a, d, c)])
    for k in range(3):
        i, j = (k+1) % 3, (k+2) % 3
        for s_ in (0, 1):
            f = lambda u, v: ix[tuple(np.insert([0, 0], 0, 0)*0+np.array([s_ if q == k else u if q == i else v for q in range(3)]))+(k,)]; n = np.zeros(3); n[k] = s_*2-1; quad(f(0, 0), f(1, 0), f(1, 1), f(0, 1), n)
        for u in (0, 1):
            for v in (0, 1):
                g = lambda e, q: ix[tuple(e if w == k else u if w == i else v for w in range(3))+(q,)]; n = np.zeros(3); n[i] = u*2-1; n[j] = v*2-1; quad(g(0, i), g(1, i), g(1, j), g(0, j), n)
    for sg in np.ndindex(2, 2, 2):
        t = [ix[sg+(k,)] for k in range(3)]; p = np.array([V[q] for q in t]); F.append(t if np.cross(p[1]-p[0], p[2]-p[0])@(np.array(sg)*2-1) > 0 else t[::-1])
    return sharp(Mesh(np.array(V), F), 50)
def lathe(prof, n=32, ang=38, axis=2):
    """profile [(radius, height)...] turned about the axis, from the bottom up along the outside"""
    m = _lathe([(h, r) for r, h in prof], n, axis=axis, ang=ang); c = np.array([p[0] for p in prof]); q = m.V[m.F].mean(1); a = [i for i in range(3) if i != axis]
    return m
def cyl(r, h, b=None, n=24, r2=None, axis=2, z0=None):
    """solid cylinder or cone, centred, chamfered"""
    r2 = r if r2 is None else r2; b = min(r, r2, h/2)*.14 if b is None else b; z = -h/2 if z0 is None else z0
    p = [(0, z), (r-b, z), (r, z+b), (r2, z+h-b), (r2-b, z+h), (0, z+h)] if b else [(0, z), (r, z), (r2, z+h), (0, z+h)]; return facing(lathe(p, n, axis=axis, ang=50 if b else 38))
def ring(r, w, h, b=None, n=32, axis=2):
    """flat ring: outer radius r, wall w, height h"""
    b = min(w, h)*.15 if b is None else b; q = r-w; z = h/2; return facing(lathe([(q, -z), (r-b, -z), (r, -z+b), (r, z-b), (r-b, z), (q+b, z), (q, z-b), (q, -z)], n, axis=axis, ang=50))
def facing(m):
    """outside out: the volume a closed shape encloses has to be positive"""
    q = m.V[m.F]-(m.V.max(0)+m.V.min(0))/2; v = np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum(); N = m.N if v > 0 else -m.N; F = m.F if v > 0 else m.F[:, ::-1]; r = Mesh(m.V, F, N); return r if (r.fn()*N[F[:, 0]]).sum(1).mean() > 0 else Mesh(m.V, F, -N)
def torus(r, t, n=32, k=8, a0=0, a1=360, axis=2):
    n = max(6, round(n*SEG[0])); full = a1-a0 >= 360; a = np.radians(np.linspace(a0, a1, n+(0 if full else 1), endpoint=not full)); p = np.c_[r*np.cos(a), r*np.sin(a), 0*a]
    c = np.linspace(0, 2*np.pi, max(5, round(k*SEG[0])), endpoint=False); P = np.stack([np.c_[(r+t*np.cos(x))*np.cos(a), (r+t*np.cos(x))*np.sin(a), t*np.sin(x)+0*a] for x in c], 1); m = facing(grid(P, closed_u=full, closed_v=True, ang=60)); return m if axis == 2 else Mesh(m.V[:, [2, 0, 1]], m.F, m.N[:, [2, 0, 1]]) if axis == 0 else Mesh(m.V[:, [1, 2, 0]], m.F, m.N[:, [1, 2, 0]])
def ball(rx, ry=None, rz=None, n=20, k=10):
    ry = ry or rx; rz = rz or rx; t = np.linspace(-np.pi/2, np.pi/2, max(5, round(k*SEG[0]))); m = lathe([(np.cos(x), np.sin(x)) for x in t], n, ang=70); V = m.V*[rx, ry, rz]; N = V/np.array([rx, ry, rz])**2; return Mesh(V, facing(Mesh(V, m.F)).F, N/np.linalg.norm(N, axis=1)[:, None])
def pipe(path, r, n=10, smooth=0, caps=True):
    """round bar along a path; smooth: extra points on a curve through the given ones"""
    p = np.asarray(path, float); p = curve(p, smooth) if smooth else p; m = tube(p, r, n); m = facing(m) if caps else m; return m
def curve(p, n):
    """n points on a smooth curve through p"""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)**.5)]; return CubicSpline(d, p)(np.linspace(0, d[-1], n))
def plate(poly, view, at, t, bevel=0, ang=40):
    """as in the kit, but the chamfer meets the flat face point for point, holes included"""
    if view != 'top': return _plate(poly, view, at, t, bevel, ang)
    rs = [np.array(r.coords)[:-1] for r in [poly.exterior]+list(poly.interiors)]; top = []
    for c in rs:
        e, f = np.roll(c, 1, 0), np.roll(c, -1, 0); u, v = c-e, f-c; u = u/(np.linalg.norm(u, axis=1)[:, None]+1e-9); v = v/(np.linalg.norm(v, axis=1)[:, None]+1e-9); n = np.c_[-u[:, 1], u[:, 0]]+np.c_[-v[:, 1], v[:, 0]]; k = np.clip(1+(u*v).sum(1), .35, 2); top.append(c+n/k[:, None]*bevel)
    q = Polygon(top[0], top[1:])
    if not q.is_valid: return _plate(poly, view, at, t, bevel, ang)
    out = []; T3 = [np.array(shapely.geometry.polygon.orient(a).exterior.coords)[:3] for a in shapely.get_parts(shapely.constrained_delaunay_triangles(q))]
    for z, s in ((at, -1), (at+t, 1)): out += [Mesh(np.c_[a if s > 0 else a[::-1], np.full(3, z)], [[0, 1, 2]]) for a in T3]
    lay = [(top, at), (rs, at+bevel), (rs, at+t-bevel), (top, at+t)] if bevel else [(rs, at), (rs, at+t)]
    for i in range(len(rs)):
        for (p, a), (r, b) in zip(lay[:-1], lay[1:]): out.append(grid(np.stack([np.c_[p[i], np.full(len(p[i]), a)], np.c_[r[i], np.full(len(r[i]), b)]]), closed_v=True, ang=ang).flip())
    return sharp(weld(join(out))[0], ang)
def slab(poly, t, b=0, ang=50):
    """flat plate lying in XY, its top at z=0"""
    out = [plate(shapely.geometry.polygon.orient(q), 'top', -t, t, bevel=b, ang=ang) for q in shapely.get_parts(poly) if q.area > 100]; return join(out)
def board(poly, t, b=0, ang=50):
    """plate standing in YZ (seen from the open side), its face at x=0"""
    m = slab(poly, t, b, ang); return Mesh(m.V[:, [2, 0, 1]], m.F, m.N[:, [2, 0, 1]])
def disc(r, n=48): return Point(0, 0).buffer(r, quad_segs=max(4, round(n/4)))
def planks(h, poly, z, look, w=430, t=130, b=14, along=1, gap=10, node=None, zone=None):
    """floor of boards cut to an outline"""
    x0, y0, x1, y1 = poly.bounds; a, e = (x0, x1) if along == 1 else (y0, y1); n = max(1, round((e-a)/w)); w = (e-a)/n
    for i in range(n):
        q = a+i*w; r = rect(q+gap/2, y0-1, q+w-gap/2, y1+1) if along == 1 else rect(x0-1, q+gap/2, x1+1, q+w-gap/2)
        for g in shapely.get_parts(poly.intersection(r)):
            if g.area > 4000: h.add(slab(g.simplify(4), t, b), look, (0, 0, z), grain=along, node=node, zone=zone)
def profile(pts, n=40):
    """radius as a smooth function of height through (r, z) points"""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    p = np.asarray(pts, float); return CubicSpline(p[:, 1], p[:, 0])
def shell(f, a0, a1, z0, z1, off=0, da=5., dz=300., inward=False, zs=None):
    """part of a body of revolution r=f(z)+off, angles from +X toward +Y"""
    a = np.radians(np.linspace(a0, a1, max(2, round((a1-a0)/da*SEG[0])+1))); z = np.linspace(z0, z1, max(2, round((z1-z0)/dz*max(SEG[0], .6))+1)) if zs is None else np.asarray(zs, float); r = f(z)+off
    P = np.stack([r[:, None]*np.cos(a), r[:, None]*np.sin(a), np.repeat(z[:, None], len(a), 1)], -1); dr = (f(z+1)-f(z-1))/2; N = np.stack([np.cos(a)[None]*np.ones((len(z), 1)), np.sin(a)[None]*np.ones((len(z), 1)), -dr[:, None]*np.ones((1, len(a)))], -1); N /= np.linalg.norm(N, axis=2)[..., None]
    n, k = P.shape[:2]; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); q = (i*k+j).ravel(); F = np.r_[np.c_[q, q+1, q+k+1], np.c_[q, q+k+1, q+k]]; m = Mesh(P.reshape(-1, 3), F, N.reshape(-1, 3)); return m.flip() if inward else m
def edge(f, a, z0, z1, t, side, dz=300.):
    """the cut face of a shell at angle a; side +1 looks toward larger angles"""
    z = np.linspace(z0, z1, max(2, round((z1-z0)/dz)+1)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); r = f(z); P = np.stack([np.c_[r*c, r*s, z], np.c_[(r-t)*c, (r-t)*s, z]], 1); m = grid(P); n = np.array([-s, c, 0])*side; return m if m.fn().mean(0)@n > 0 else m.flip()
def turned(m, a): B = rot(0, 0, a); return Mesh(m.V@B.T, m.F, m.N@B.T)
def pierce(m, a, poly):
    """cut an outline (y, z) out of a shell, looking at it from angle a. -> the shell without it, the piece"""
    t = turned(m, -a); r, I = split(t, poly, 'side', lambda c, n: c[:, 0] > 0); return turned(r.take(~I), a), turned(r.take(I), a)
@functools.lru_cache(None)
def _font():
    from fontTools.ttLib import TTFont
    f = TTFont(paths.FONT); return f, f.getGlyphSet(), f.getBestCmap()
def glyph(ch, size):
    """outline of a character, centred, size mm tall"""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f, gs, cm = _font(); pen = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); C = []; cur = []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            p = list(a); q = [p[0]]
            for u, v in zip(p[:-1], p[1:-1]): q += [((u[0]+v[0])/2, (u[1]+v[1])/2), v]
            q.append(p[-1]); s = cur[-1]
            for c, e in zip(q[::2], q[1::2]): cur += [tuple((1-t)**2*np.array(s)+2*t*(1-t)*np.array(c)+t*t*np.array(e)) for t in (.34, .67, 1)]; s = e
        elif op == 'curveTo': s, (c, d, e) = cur[-1], a; cur += [tuple((1-t)**3*np.array(s)+3*t*(1-t)**2*np.array(c)+3*t*t*(1-t)*np.array(d)+t**3*np.array(e)) for t in (.34, .67, 1)]
        elif op in ('closePath', 'endPath'): C.append(cur)
    g = None
    for c in sorted((Polygon(c).buffer(0) for c in C if len(c) > 2), key=lambda q: -q.area): g = c if g is None else g.symmetric_difference(c)
    e = f['head'].unitsPerEm; x0, y0, x1, y1 = g.bounds; g = shapely.affinity.translate(g, -(x0+x1)/2, -(y0+y1)/2); return shapely.affinity.scale(g, size/e, size/e, origin=(0, 0)).simplify(size*.004)
def moved(g, dx=0, dy=0, s=1, a=0): return shapely.affinity.translate(shapely.affinity.rotate(shapely.affinity.scale(g, s, s, origin=(0, 0)), a, origin=(0, 0)), dx, dy)
# ---------- things both houses use
def rivets(h, pts, r=38, look='brass', nrm=None):
    c = ball(r, n=7, k=5)
    for i, p in enumerate(pts): h.add(c, look, p, rnd=.5)
def ladder(h, x, y, z0, z1, w=640, look='oakD'):
    for s in (-1, 1): h.add(box(90, 80, z1-z0, 14), look, (x, y+s*w/2, (z0+z1)/2))
    for i in range(int((z1-z0-400)/330)+1): h.add(cyl(32, w, 6, 8, axis=1), 'oak', (x, y, z0+300+i*330))
def lamp(h, loc, drop=520, r=170, look='glow'):
    x, y, z = loc; h.add(cyl(16, drop, 0, 6), 'iron', (x, y, z-drop/2)); h.add(cyl(r*.55, 60, 12, 12), 'brass', (x, y, z-drop)); h.add(ball(r, r, r*.95, 16, 9), look, (x, y, z-drop-r)); h.add(torus(r*1.02, 14, 16, 6), 'brass', (x, y, z-drop-r)); h.spot('Light_%d' % (len(h.spots)), (x, y, z-drop-r))
def beams(h, ys, r, z, size, look, holes):
    """joists under a round floor. holes: rectangles (x0, y0, x1, y1) in it; a joist stops short of a hole, and every hole gets a frame"""
    w, t, b = size
    for y in ys:
        L = np.sqrt(max((r-60)**2-y*y, 0))-100; cut = sorted((x0-70, x1+70) for x0, y0, x1, y1 in holes if y0-w/2-20 < y < y1+w/2+20); x = -L
        for a, e in [*cut, (L, L)]:
            if min(a, L)-x > 250: h.add(box(min(a, L)-x, w, t, b), look, ((x+min(a, L))/2, y, z))
            x = max(x, e)
def frame_hole(h, q, z, t, look):
    x0, y0, x1, y1 = q; [h.add(box(60, y1-y0+120, t+50, 8), look, (x, (y0+y1)/2, z-(t+50)/2+4)) for x in (x0-30, x1+30)]; [h.add(box(x1-x0, 60, t+50, 8), look, ((x0+x1)/2, y, z-(t+50)/2+4)) for y in (y0-30, y1+30)]
def rail(h, pts, z, high=850, look='brass', post='oakD', r=34, top=None):
    p = np.asarray(pts, float); h.add(pipe(np.c_[p, np.full(len(p), z+high)], r*1.3, 8), top or look); h.add(pipe(np.c_[p, np.full(len(p), z+high*.5)], r*.7, 6), look); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for t in np.linspace(0, d[-1], max(2, round(d[-1]/800)+1)): q = [np.interp(t, d, p[:, k]) for k in (0, 1)]; h.add(box(80, 80, high, 12), post, (q[0], q[1], z+high/2))
def arcpts(r, a0, a1, n=24, c=(0, 0)): a = np.radians(np.linspace(a0, a1, n)); return np.c_[c[0]+r*np.cos(a), c[1]+r*np.sin(a)]
