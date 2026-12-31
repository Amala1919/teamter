"""everything behind the fronts: walls and roofs of the city model as light meshes -> work/facade/back/{near,far}_<x>_<y>.npz"""
import sys, os, glob, pickle, json, time, zlib, numpy as np, shapely
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from scipy.spatial import cKDTree
from PIL import Image
FD = os.environ.get('FACADE', WORK+'/facade'); NEAR = 150.; os.makedirs(FD+'/back', exist_ok=True); [os.remove(f) for f in glob.glob(FD+'/back/*.npz')]
LAND = ('16c8ae02', '00f674c6', 'f4d2e6dd', '40e1deda', '7a896f82', 'ba25142e')
def area(r): return np.cross(r[1:-1]-r[0], r[2:]-r[0]).sum(0)/2
t0 = time.time(); C = Course(); CT = cKDTree(C.c); objs = []; tex = {}
for p in sorted(glob.glob(DATA+'/bldg_*.pkl')): d = pickle.load(open(p, 'rb')); objs += d['objs']; tex.update(d['tex'])
seen = set(); objs = [o for o in objs if not (o['id'] in seen or seen.add(o['id']))]; print(len(objs), 'buildings', flush=True)
F = fronts(); X = json.load(open(FD+'/extra.json')) if os.path.exists(FD+'/extra.json') else []; TOP = json.load(open(FD+'/tops.json')); FL = []
for f0 in F+X:
    j_ = FD+f'/fronts/{f0["id"]}.json'; parts = json.load(open(j_))['tops'] if os.path.exists(j_) else [[0, f0['len'], TOP[str(f0['id'])]['hi']]]; t_ = (np.array(f0['p1'])-f0['p0'])/f0['len']
    for a_, b_, z_ in parts: FL.append((dict(f0, p0=(np.array(f0['p0'])+t_*a_).tolist(), p1=(np.array(f0['p0'])+t_*b_).tolist(), len=b_-a_), z_))
FQ, FL = FL, []
for f, z_ in FQ:
    p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; land = f['b'].endswith(LAND); FL.append(dict(up=f.get('up', -20.05)+.05, p0=p0, t=(p1-p0)/f['len'], n=n, L=f['len'], top=z_, b=f['b'], z0=f['z0'], land=land))
FM = np.array([(f['p0']+f['t']*f['L']/2) for f in FL]); FR = np.array([f['L']/2 for f in FL])
# roofs of all buildings: how high is the neighbour at a point
RP, RZ, RB = [], [], []
for k, o in enumerate(objs):
    for q in o['polys']:
        if q[1] == 'RoofSurface' and len(q[3]) > 2:
            g = shapely.Polygon(q[3][:, :2]); 
            if g.is_valid and g.area > .5: RP.append(g); RZ.append(float(np.median(q[3][:, 2]))); RB.append(k)
RT = shapely.STRtree(RP); RZ = np.array(RZ); RB = np.array(RB)
def roofz(pts, k):
    a, b = RT.query(shapely.points(pts), predicate='intersects'); z = np.full(len(pts), -99.); ok = RB[b] != k; np.maximum.at(z, a[ok], RZ[b[ok]]); return z
IM = {}
def pic(p):
    f = FD+'/img/'+os.path.basename(p)
    if f not in IM: IM[f] = np.asarray(Image.open(f).convert('RGB').reduce(2)) if os.path.exists(f) else None
    return IM[f]
def look(q, u, z):
    """mean colour (linear), spread, row and column rhythm of the wall picture"""
    if q[6] not in tex: return None
    im, uv = tex[q[6]]; g = pic(im)
    if g is None or len(uv) < len(u): return None
    M = np.c_[u, z, np.ones(len(u))]; A, *_ = np.linalg.lstsq(M, uv[:len(u)], rcond=None); U, V = np.meshgrid(np.linspace(u.min(), u.max(), 26)[1:-1], np.linspace(z.min(), z.max(), 34)[3:-1]); w = np.c_[U.ravel(), V.ravel(), np.ones(U.size)]@A; h, k = g.shape[:2]; c = (g[np.clip(((1-w[:, 1])*h).astype(int), 0, h-1), np.clip((w[:, 0]*k).astype(int), 0, k-1)]/255.)**2.2; l = c.mean(1).reshape(U.shape); return np.median(c, 0), l.std()/max(l.mean(), .01), l.mean(1).std(), l.mean(0).std()
# few tints per layer
TINT = dict(light=(1.75, 1.72, 1.62), mid=(1.15, 1.15, 1.13), dark=(.55, .56, .6), warm=(1.5, 1.32, 1.08), brown=(.85, .62, .48), cool=(1., 1.12, 1.25), one=(1., 1., 1.))
def choose(lk, w, h, seed, back):
    r = np.random.default_rng(seed)
    if lk is None: c, sp, rr, cc = np.array((.25, .25, .26))*r.uniform(.6, 1.5), .4, .1, .1
    else: c, sp, rr, cc = lk
    l = c.mean(); warm = c[0]/max(c[2], 1e-3); t = 'light' if l > .3 else 'mid' if l > .13 else 'dark'
    if warm > 1.12: t = 'warm' if l > .2 else 'brown' if l < .12 else 'warm'
    if w < 2.4 or h < 2.5 or (sp < .16 and lk is not None): return ('plaster' if r.random() < .6 else 'concrete_panel' if r.random() < .5 else 'tile_white'), t, False
    if warm > 1.3: return 'far_tile', 'one', True
    if l < .1 and warm < .9 and w > 9 and h > 14: return 'far_glass', 'one', True
    if back and w < 14: return 'far_back', t, True
    return ('far_strip' if rr > 1.5*cc else 'far_grid' if w > 16 and r.random() < .6 else 'far_office'), t, True
G = {}; cnt = dict(wall=0, hidden=0, inst=0, cut=0)
def M(kind, xy): k = (kind, int(np.floor(xy[0]/120)), int(np.floor(xy[1]/120))); return G.setdefault(k, Mesh())
def tris(g):
    """triangles of a flat 2-D polygon"""
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < .02: continue
        if len(p.exterior.coords) == 4 and not p.interiors: yield np.array(p.exterior.coords)[:3]; continue
        for t in shapely.constrained_delaunay_triangles(p).geoms: yield np.array(t.exterior.coords)[:3]
def put(m, poly2, P3, mat, uvf, tint, glow=0.):
    T = list(tris(poly2))
    if not T: return 0
    a = np.array(T); s = (a[:, 1, 0]-a[:, 0, 0])*(a[:, 2, 1]-a[:, 0, 1])-(a[:, 2, 0]-a[:, 0, 0])*(a[:, 1, 1]-a[:, 0, 1]); a[s < 0] = a[s < 0][:, ::-1]; q = a.reshape(-1, 2); m.add('solid', P3(q), np.arange(len(q)).reshape(-1, 3), uvf(q), mat, tint=tint, glow=glow); return len(T)
def poly(r, holes, f):
    g = shapely.Polygon(f(r), [f(h) for h in holes if len(h) > 2]); return g if g.is_valid else g.buffer(0)
rng = np.random.default_rng(5); ROOFTOP = []
def cylinder(m, c, r, h, mat, tint=(1, 1, 1), n=10, glow=0., cap=True):
    a = np.arange(n+1)*2*np.pi/n; q = np.c_[np.cos(a), np.sin(a)]; m.add('solid', np.r_[np.c_[c[:2]+q*r, np.full(n+1, c[2])], np.c_[c[:2]+q*r, np.full(n+1, c[2]+h)]], [t for i in range(n) for t in ((i, i+1, i+n+2), (i, i+n+2, i+n+1))], [(i*2*np.pi*r/n, z) for z in (0, h) for i in range(n+1)], mat, nrm=np.r_[np.c_[q, 0*a], np.c_[q, 0*a]], tint=tint, glow=glow)
    if cap: m.add('solid', np.r_[[[*c[:2], c[2]+h]], np.c_[c[:2]+q*r, np.full(n+1, c[2]+h)]], [(0, i+1, i+2) for i in range(n)], np.r_[[[0, 0]], q*r], mat, nrm=(0, 0, 1), tint=tint, glow=glow)
def roofgear(m, best, dist, zmax, seed, ct):
    """what the city model lacks on the roofs: water tanks, banks of outdoor units, railings, rods, red warning lights"""
    l, r, holes, z = best; g = shapely.Polygon(r[:, :2]).buffer(0).buffer(-1.6); R = np.random.default_rng(seed)
    if dist > 130 or g.is_empty: return
    g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); e = np.diff(r[:, :2], axis=0, append=r[:1, :2]); y = np.arctan2(*e[np.argmax(np.hypot(*e.T))][::-1])
    def spot(w): 
        for _ in range(12):
            p = np.array(g.bounds[:2])+R.random(2)*np.subtract(g.bounds[2:], g.bounds[:2])
            if g.buffer(-w).contains(shapely.Point(p)): return p
    if l > 60 and R.random() < .7:            # bank of outdoor units
        p = spot(1.8)
        if p is not None:
            T = place((*p, z), y); n = int(np.clip(l/60, 2, 5))
            for i in range(n):
                x = (i-n/2)*1.15; m.box((x, -.4, .25), (x+1.0, .4, 1.85), 'metal_panel', T, skip='z', tint=(.75, .75, .74)); m.box((x, -.4, 0), (x+1., .4, .25), 'galvanized', T, skip='zZ')
                a = np.arange(11)*2*np.pi/10; m.add('solid', (np.c_[x+.5+np.r_[0, .36*np.cos(a)], np.r_[0, .3*np.sin(a)], np.full(12, 1.862), np.ones(12)]@T.T)[:, :3], [(0, i_+1, i_+2) for i_ in range(10)], np.zeros((12, 2)), 'plastic', nrm=(0, 0, 1), tint=(.05, .05, .055))
    if 80 < l < 700 and R.random() < .3:       # round water tank on legs
        p = spot(1.6)
        if p is not None: cylinder(m, np.r_[p, z+1.2], 1.1, 2., 'plastic', (.8, .84, .84), 12); [cylinder(m, np.r_[p+np.array(q)*.75, z], .06, 1.2, 'galvanized', n=5, cap=False) for q in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
    if R.random() < .6:                       # lightning rod or aerial
        p = spot(.6)
        if p is not None:
            h = R.uniform(2.5, 6.); cylinder(m, np.r_[p, z], .035, h, 'galvanized', n=4, cap=False)
            if R.random() < .4: T = place((*p, z+h*.75), y+R.uniform(-1, 1)); [m.box((-.45+i*.02, i*.16-.5, -.01), (.45-i*.02, i*.16-.48, .01), 'galvanized', T) for i in range(6)]
    if zmax-3.5 > 58:                          # aircraft warning lights on the corners
        q = shapely.Polygon(r[:, :2]).buffer(0).minimum_rotated_rectangle; c = np.array(q.exterior.coords)[:4]; cc = c.mean(0)
        for x in c[:4 if l > 500 else 2]: x = cc+(x-cc)*.93; cylinder(m, np.r_[x, z], .05, 1.6, 'steel_paint', (.55, .06, .05), 5, cap=False); cylinder(m, np.r_[x, z+1.6], .16, .32, 'plastic', (1, .05, .03), 8, glow=22.); WARN.append([*np.round(x, 2).tolist(), round(z+1.75, 2)])
from landcut import cloud, covered
LMK = cloud(); WARN = []; import deep; SEEN = np.array(json.load(open(FD+'/seen.json'))) if os.path.exists(FD+'/seen.json') else None
KIOSK = ('f1fdbc', '9ff512')                   # stair shelters of the underground, standing on the pavement
def shelter(m, P):
    """glazed stair shelter on the footprint of points P: stone base, lit glass, roof slab, sign at the open end towards the course"""
    import shops; from kit import Kit, SIGNS
    R = np.array(shapely.MultiPoint(P[:, :2]).minimum_rotated_rectangle.exterior.coords)[:4]; R = R if shapely.Polygon(R).exterior.is_ccw else R[::-1]; e = np.hypot(*np.diff(np.r_[R, R[:1]], axis=0).T); z = float(ground(R).max()); H = 3.15; s_ends = [i for i in range(4) if e[i] < e.max()-.2] or [0]; op = s_ends[0]
    for i in range(4):
        p0, p1 = R[i], R[(i+1) % 4]; L = e[i]; t = (p1-p0)/L; k = Kit(dict(p0=p0.tolist(), p1=p1.tolist(), n=[t[1], -t[0]], len=float(L), b='kiosk', id=i, z0=z, z1=z+H), z+H, 1); n = max(1, int(round(L/1.3))); U = np.linspace(.09, L-.09, n+1); y = 0. if i == op else .95
        if y: k.face(0, k.lo, L, y, 0, 'grey'); k.box(-.03, y, -.1, L+.03, y+.06, .04, 'dark', 'w')
        [k.box(u-.04, max(y, 0), -.1, u+.04, 2.75, .02, 'metal', 'w') for u in U]; k.bar_h(2.45, 0, L, -.02, .05, .05, 'metal')
        k.face(.09, y+.06, L-.09, 2.75, -.03, 'milk', .4) if i != op else (k.face(.12, 0, L-.12, 2.45, -1.7, 'twhite', .22), k.reveal(.12, L-.12, 0, 2.45, 0, 1.7, 'twhite', 'bt'), k.face_down(.12, L-.12, 2.45, -1.7, 0, 'fwhite', 1.6), k.face(.12, 2.45, L-.12, 2.75, -.02, 'metal'), k.q((.1, .01, 0), (L-.1, .01, 0), (L-.1, .01, -1.7), (.1, .01, -1.7), 'pave'), [k.rod((u, .95, -.1), (u, .95, -1.6), .02, 'chrome', 6) for u in (.2, L-.2)])      # frosted panes; tiled passage to the stairs
        k.box(-.18, 2.75, -.3, L+.18, H, .18, 'panelg', 'w'); k.face_down(0, L, 2.749, -.12, .17, 'fwhite', .8)
        it = ('road', SIGNS['road']['items']['metro_entrance']) if 'metro_entrance' in SIGNS.get('road', {}).get('items', {}) else None
        if it and (i == op or L == e.max()): r_ = it[1]['w']/it[1]['h']; h = .3; w = min(h*r_, L*.8); h = w/r_; k.sign((L/2-w/2, 2.95-h/2, .19), (L/2+w/2, 2.95-h/2, .19), (L/2+w/2, 2.95+h/2, .19), (L/2-w/2, 2.95+h/2, .19), it, 2.)
        m.join(k.mesh())
    m.add('solid', np.c_[R, np.full(4, z+H)], [(0, 1, 2), (0, 2, 3)], R, 'roof', nrm=(0, 0, 1))
MATE = {}
for f_ in F+X:
    p_ = FD+f'/fronts/{f_["id"]}.json'
    if os.path.exists(p_): j_ = json.load(open(p_)); MATE.setdefault(f_['b'], []).append((np.array(f_['p0']), np.array(f_['p1']), j_.get('wall', 'conc')))
from kit import PAL
def mate(b, a, c):
    """wall material of the front of the same building that is nearest"""
    q = [(min(np.hypot(*(x-y)) for x in (p, p2) for y in (a, c)), w) for p, p2, w in MATE.get(b, ())]; return min(q)[1] if q else None
_w = [(area(q[3]), q[3].astype(float)) for o in objs for q in o['polys'] if len(q[3]) > 2]; _w = [(a/np.linalg.norm(a), r) for a, r in _w if np.linalg.norm(a) > 4 and abs(a[2]) < .3*np.linalg.norm(a)]; WN = np.array([a[:2] for a, r in _w]); WP = np.array([r[0] for a, r in _w]); WA = np.array([r.min(0) for a, r in _w]); WB = np.array([r.max(0) for a, r in _w])
def gap(O, t, nn, u0, u1, z0, z1):
    """free depth behind a wall before the next wall comes"""
    a, b = O+u0*t, O+u1*t; lo, hi = np.minimum(a, b)-.4, np.maximum(a, b)+.4; d = (O-WP[:, :2])@nn; k = np.where((np.abs(WN@nn) > .93)&(d > .01)&(d < .45)&(WA[:, :2] < hi).all(1)&(WB[:, :2] > lo).all(1)&(WA[:, 2] < z1-.5)&(WB[:, 2] > z0+.5))[0]; best = 9.
    for i in k:
        x = (_w[i][1][:, :2]-O)@t
        if min(x.max(), u1)-max(x.min(), u0) > .3: best = min(best, float(((O-_w[i][1][:, :2])@nn).min()))
    return best
for k, o in enumerate(objs):
    P = np.concatenate([q[3] for q in o['polys']]); near = CT.query(P[:, :2])[0].min() < NEAR; ct = P.mean(0); m = M('near' if near else 'far', ct); land = o['id'].endswith(LAND); lod1 = all(q[0] == 1 for q in o['polys']); seed = zlib.crc32(o['id'].encode()); zb = P[:, 2].min()
    fl = [f for f, a, b in zip(FL, FM, FR) if np.hypot(*(a-ct[:2])) < b+90]; big = max((np.linalg.norm(area(q[3])) for q in o['polys'] if q[1] == 'WallSurface'), default=0); best = None
    if o['id'].endswith(KIOSK): shelter(m, P); continue
    for q in o['polys']:
        r = q[3].astype(float); kind = q[1] or 'WallSurface'
        if len(r) < 3 or kind == 'GroundSurface': continue
        a = area(r); l = np.linalg.norm(a)
        if l < .05: continue
        n = a/l
        if land and covered(LMK, r, n) >= .5: cnt['landmark'] = cnt.get('landmark', 0)+1; continue        # the landmark meshes have this wall already
        if kind == 'BuildingInstallation' and not (near and l > 18 and abs(n[2]) < .2 and np.ptp(r[:, 2]) > 6):      # big ones are real walls
            if not near or l < .7: continue
            hit = False
            for f in fl:
                d = (r[:, :2]-f['p0'])@f['n']; u = (r[:, :2]-f['p0'])@f['t']
                if d.min() > -1.5 and d.max() < 5 and u.max() > -.3 and u.min() < f['L']+.3 and r[:, 2].min() < f['top']-.3: hit = True; break
            if hit: continue
            e = np.array((1., 0, 0)) if abs(n[2]) > .9 else np.array((-n[1], n[0], 0))/np.hypot(n[0], n[1]); w = np.cross(n, e); O = r[0]; f2 = lambda x: np.c_[(np.asarray(x, float)-O)@e, (np.asarray(x, float)-O)@w]; mt, ti = [('galvanized', (1, 1, 1)), ('metal_panel', (1, 1, 1)), ('plaster', (.62, .62, .62)), ('louver', (1, 1, 1)), ('concrete_panel', (1, 1, 1))][(seed+int(r[:, 2].max()*3)) % 5]; cnt['inst'] += put(m, poly(r, q[4], f2), lambda x: O+x[:, :1]*e+x[:, 1:]*w, mt, lambda x: x, ti); continue
        if abs(n[2]) > .35:                     # roofs, steep glass included
            if n[2] < 0: continue
            if n[2] > .97:
                A_ = np.c_[r[:, :2], np.ones(len(r))]; z = np.linalg.lstsq(A_, r[:, 2], rcond=None)[0]; f2 = lambda x: np.asarray(x, float)[:, :2]; back = lambda x: np.c_[x, x@z[:2]+z[2]]
                if l > 30 and (best is None or l > best[0]): best = (l, r, q[4], float(np.median(r[:, 2])))
            else: e = np.array((-n[1], n[0], 0))/np.hypot(n[0], n[1]); w = np.cross(n, e); O = r[0]; f2 = lambda x: np.c_[(np.asarray(x, float)-O)@e, (np.asarray(x, float)-O)@w]; back = lambda x: O+x[:, :1]*e+x[:, 1:]*w
            put(m, poly(r, q[4], f2), back, 'roof', lambda x: x, [(1., 1., 1.), (1.5, 1.5, 1.45), (.6, .62, .66)][seed % 3]); continue
        t = np.array((-n[1], n[0]))/np.hypot(n[0], n[1]); O = r[0, :2]; f2 = lambda x: np.c_[(np.asarray(x, float)[:, :2]-O)@t, np.asarray(x, float)[:, 2]]; g = poly(r, q[4], f2); u0, z0, u1, z1 = g.bounds; nn = n[:2]/np.hypot(n[0], n[1]); d0 = (r[:, :2]-O)@nn; tilt = np.abs(d0).max() > .3; wd = u1-u0
        # parts that a front replaces
        for f in fl:
            if nn@f['n'] < .9: continue
            d = (r[:, :2]-f['p0'])@f['n']; u = (r[:, :2]-f['p0'])@f['t']
            if np.abs(d).min() > 1. or u.max() < .1 or u.min() > f['L']-.1 or (d.max() > 1.6 or d.min() < -1.6): continue
            c0 = (f['p0']-O)@t; g = g.difference(shapely.box(c0-.35, f['up'], c0+f['L']+.35, f['top']+.06)); cnt['cut'] += 1
            if g.is_empty: break
        if g.is_empty: continue
        N_ = max(1, int(np.ceil(wd/1.2))); e_ = np.linspace(u0, u1, N_+1); s_ = (e_[1:]+e_[:-1])/2; hz = np.max([roofz(O+s_[:, None]*t+nn*w_, k) for w_ in (.35, .8, 1.3)], 0)      # what a neighbour hides, metre by metre
        if N_ > 2: hz = np.min([hz, np.r_[hz[1:], hz[-1]], np.r_[hz[0], hz[:-1]]], 0)
        if (hz >= z1-.4).all(): cnt['hidden'] += 1; continue
        i_ = 0
        while i_ < N_:                       # runs of nearly the same height
            j_ = i_+1
            while j_ < N_ and abs(hz[j_]-hz[i_]) < 1.5: j_ += 1
            h_ = hz[i_:j_].min()
            if h_ > z0+1: g = g.difference(shapely.box(e_[i_]-(1 if i_ == 0 else 0), -30, e_[j_]+(1 if j_ == N_ else 0), h_-.4 if h_ < z1-.4 else z1+2))
            i_ = j_
        if g.is_empty or g.area < .05: continue
        lk = look(q, f2(r)[:, 0], r[:, 2]) if near and l > 60 else None; mt, ti, win = choose(lk, wd, z1-z0, seed+int(np.degrees(np.arctan2(nn[1], nn[0]))/20) if lk is None else seed, l < .5*big); cnt['wall'] += 1
        if win: a_, b_ = max(1, round(wd/3.2))*3.2/wd, max(1, round((z1-z0)/3.7))*3.6/(z1-z0); uvf = lambda x: np.c_[(x[:, 0]-u0)*a_+3.2*(seed % 4), (x[:, 1]-z0)*b_+3.6*(seed % 3)]
        else: uvf = lambda x: x
        if tilt: e = np.r_[t, 0]; w = np.cross(n, e); O3 = r[0]; back = lambda x: (lambda y: np.c_[O+x[:, :1]*t+(-(x[:, 1:]-O3[2])*n[2]/np.hypot(n[0], n[1]))*nn, x[:, 1]])(0)
        else: back = lambda x: np.c_[O+x[:, :1]*t, x[:, 1]]
        pal = mate(o['id'], O+u0*t, O+u1*t) if near else None; tn = TINT[ti]
        if pal and not win: mt, tn = PAL[pal]
        px = 0.
        if near and not tilt and SEEN is not None and wd > (4.5 if win else .9) and z1-z0 > 6 and g.area > (25 if win else 8):
            q_ = (np.abs((SEEN[:, :2]-O)@nn) < .3)&(SEEN[:, 3:5]@nn > .95); x_ = (SEEN[:, :2]-O)@t; q_ &= (x_ > u0-.2)&(x_ < u1+.2)&(SEEN[:, 2] > z0-.2)&(SEEN[:, 2] < z1+.2); px = SEEN[q_, 6].sum()
        if px >= (45 if win else 30) and (ds := float(SEEN[q_, 7].min())) < ((140 if px > 500 else 105) if win else 90):
            xs = sorted({round(x, 2) for p_ in getattr(g, 'geoms', [g]) if p_.geom_type == 'Polygon' for x, _ in p_.exterior.coords}|{round(u0, 2), round(u1, 2)}); cells = []; g0 = g
            for xa, xb in zip(xs, xs[1:]):       # upright parts of a stepped wall
                if xb-xa < .05: continue
                st_ = g0.intersection(shapely.box(xa+.01, -50, xb-.01, 400))
                if st_.is_empty: continue
                hi = st_.bounds[3]; lo = st_.bounds[1]
                while lo < hi-5 and shapely.box(xa+.02, lo+.02, xb-.02, hi-.02).difference(st_).area > .06*(xb-xa): lo += .5
                if cells and abs(cells[-1][1]-xa) < .06 and abs(cells[-1][3]-hi) < .4 and min(cells[-1][3], hi)-max(cells[-1][2], lo) > 5: c_ = cells[-1]; cells[-1] = (c_[0], xb, max(c_[2], lo), min(c_[3], hi))
                else: cells.append((xa, xb, lo, hi))
            for xa, xb, zl, zt in cells:
                if zt-zl < 5.5 or xb-xa < (3. if win else .9): continue
                k_ = deep.kit(O, t, nn, xa, xb, zt, seed+int(abs(O.sum())*7)); (deep.windows(k_, zl, zt, mt, ti, ds, gap(O, t, nn, xa, xb, zl, zt), pal) if win else deep.blind(k_, zl, zt, ds, ds < 75 and px > 90)); m.join(k_.mesh()); c_ = 'deep' if win else 'blind'; cnt[c_] = cnt.get(c_, 0)+1
                if win: g = g.difference(shapely.box(xa-.01, zl, xb+.01, zt+.01))
        if not g.is_empty: put(m, g, back, mt, uvf, tn)
        if near and wd > 2.5 and z1-z0 > 4 and not tilt and CT.query(ct[:2])[0] < 130:   # coping on the wall top
            tops = [(p_, q_) for p_, q_ in zip(f2(r), np.roll(f2(r), -1, 0)) if abs(p_[1]-z1) < .05 and abs(q_[1]-z1) < .05 and abs(p_[0]-q_[0]) > 2]
            for p_, q_ in tops[:1]:
                a_, b_ = sorted((p_[0], q_[0])); W = lambda u, z, d: np.r_[O+u*t+nn*d, z]; m.quad('solid', [W(a_, z1-.16, .07), W(b_, z1-.16, .07), W(b_, z1+.12, .07), W(a_, z1+.12, .07)], 'galvanized'); m.quad('solid', [W(a_, z1+.12, .07), W(b_, z1+.12, .07), W(b_, z1+.12, -.3), W(a_, z1+.12, -.3)], 'galvanized'); m.quad('solid', [W(b_, z1-.02, -.3), W(a_, z1-.02, -.3), W(a_, z1+.12, -.3), W(b_, z1+.12, -.3)], 'plaster', tint=(.62, .62, .62))
    if near and best: roofgear(m, best, float(CT.query(ct[:2])[0]), P[:, 2].max(), seed, ct); ROOFTOP.append((k, *best, float(CT.query(ct[:2])[0]), P[:, 2].max()))
pickle.dump(ROOFTOP, open(FD+'/rooftops.pkl', 'wb')); json.dump(WARN, open(FD+'/warning_lights.json', 'w')); print(cnt, len(WARN), 'warning lights', round(time.time()-t0, 1), 's', flush=True)
tot = {'near': 0, 'far': 0}
for (kd, x, y), m in G.items():
    if m.b: m.save(FD+f'/back/{kd}_{x}_{y}.npz'); tot[kd] += sum(m.count().values())
print(tot, len(G), 'files', round(time.time()-t0, 1), 's')
