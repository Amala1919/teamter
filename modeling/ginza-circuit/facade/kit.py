"""Parts for building fronts. Local frame of a front: u = to the right along p0->p1 (seen from the street), v = up from the floor level, w = out over the pavement."""
import sys, os, json, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
TEX = WORK+'/tex'
# name -> (layer, tint). The only solid materials the fronts use.
PAL = dict(
    white=('stone_light', (1.25, 1.24, 1.2)), cream=('stone_light', (1.05, .99, .88)), grey=('stone_light', (.62, .64, .66)), warm=('stone_warm', (1, 1, 1)), pale=('stone_warm', (1.3, 1.27, 1.2)),
    dark=('stone_dark', (1, 1, 1)), black=('stone_dark', (.4, .4, .42)), rough=('granite_rough', (1, 1, 1)), roughd=('granite_rough', (.45, .45, .47)),
    twhite=('tile_white', (1, 1, 1)), tgrey=('tile_white', (.45, .47, .5)), tdark=('tile_white', (.14, .15, .17)), tbrown=('tile_brown', (1, 1, 1)), terra=('terracotta', (1, 1, 1)), wine=('terracotta', (.5, .3, .32)), brick=('brick_red', (1, 1, 1)),
    plaster=('plaster', (1, 1, 1)), plasterg=('plaster', (.5, .5, .5)), board=('concrete_board', (1, 1, 1)), conc=('concrete_panel', (1, 1, 1)), concd=('concrete_panel', (.5, .51, .53)),
    panel=('metal_panel', (1, 1, 1)), panelw=('metal_panel', (1.5, 1.5, 1.48)), panelb=('metal_panel', (.42, .5, .6)), panelg=('metal_panel', (.75, .85, .8)), copper=('metal_panel', (1.1, .62, .4)), pink=('metal_panel', (1.0, .62, .62)),
    metal=('metal_dark', (1, 1, 1)), bronze=('metal_dark', (1.9, 1.35, .85)), gold=('brass', (.8, .7, .55)), perf=('metal_perf', (1, 1, 1)), louver=('louver', (1, 1, 1)), stoneperf=('metal_perf', (1.1, 1.0, .85)),
    gdark=('glass_dark', (1, 1, 1)), gblue=('glass_dark', (1.6, 2, 2)), ggreen=('glass_dark', (1.5, 1.9, 1.6)),
    fblack=('steel_paint', (.045, .045, .05)), fgrey=('steel_paint', (.3, .31, .33)), fwhite=('plastic', (.85, .85, .83)), fnavy=('steel_paint', (.05, .08, .16)), fred=('steel_paint', (.55, .06, .05)), fgreen=('steel_paint', (.05, .16, .11)), fbrown=('steel_paint', (.16, .1, .07)),
    galv=('galvanized', (1, 1, 1)), chrome=('chrome', (1, 1, 1)), brass=('brass', (1, 1, 1)), wood=('wood', (1, 1, 1)), rubber=('rubber', (1, 1, 1)), milk=('plastic', (.8, .84, .84)), lamp=('plastic', (1, 1, 1)), pblack=('plastic', (.05, .05, .055)),
    awred=('fabric', (.5, .05, .06)), awnavy=('fabric', (.05, .08, .2)), awcream=('fabric', (.85, .8, .68)), awgreen=('fabric', (.05, .2, .13)), awblack=('fabric', (.05, .05, .055)), corr=('louver', (1.5, 1.5, 1.5)), corrd=('corrugated', (.45, .47, .5)), pave=('paving_granite', (1, 1, 1)), roof=('roof', (1, 1, 1)))
def _load(n):
    f = TEX+'/'+n; return json.load(open(f)) if os.path.exists(f) else {}
USED = {}
SIGNS, ROOMS = _load('signs.json'), _load('rooms.json')
def items(sheet, *kinds):
    """[(name, item)] of a sheet whose kind (or name) starts with one of kinds"""
    q = SIGNS.get(sheet, {}).get('items', {}); return sorted((n, i) for n, i in q.items() if not kinds or any(i.get('kind', '').startswith(k) or n.startswith(k) for k in kinds))
def rooms(*kinds):
    if kinds and kinds[0] in ROOMS: return [k for k in kinds if k in ROOMS]
    return sorted(n for n, r in ROOMS.items() if r.get('kind') in kinds) or [k+'_1' for k in kinds]
_PIC, _BR = {}, {}
def bright(sh, i):
    """mean brightness (linear) of the picture of a sign, so that white signs do not burn out"""
    k = (sh, *i['uv'])
    if k not in _BR:
        if sh not in _PIC: from PIL import Image; Image.MAX_IMAGE_PIXELS = None; a = np.asarray(Image.open(WORK+'/tex/'+SIGNS[sh]['file']).convert('RGB').reduce(4), float)/255; _PIC[sh] = np.where(a < .04045, a/12.92, ((a+.055)/1.055)**2.4)
        a = _PIC[sh]; h, w = a.shape[:2]; u0, v0, u1, v1 = i['uv']; _BR[k] = float(a[int((1-v1)*h):max(int((1-v0)*h), int((1-v1)*h)+1), int(u0*w):max(int(u1*w), int(u0*w)+1)].mean())
    return _BR[k]
class Kit:
    def __init__(s, f, top, seed=0):
        s.f = f; s.L = f['len']; s.p0 = np.array(f['p0']); s.n = np.array(f['n']); s.t = (np.array(f['p1'])-s.p0)/s.L; s.r = np.random.default_rng(zlib.crc32(f"{f['b']}{f['id']}{seed}".encode()))
        U = np.linspace(0, s.L, max(3, int(s.L))); g = ground(s.p0+U[:, None]*s.t+s.n*.4); s.z = float(g.max()); s.lo = float(g.min())-s.z-.12; s.H = top-s.z     # v = 0: highest pavement point; plinths go down to lo
        s.Q = {}; s.N = []; s.G = []; s.S = []; s.lights = []; s.uo = float(s.r.uniform(0, 2.4)); s.use = 'office'; s.plit = .6; s._fl = {}; s.end = [.0, .0]
    # ---- solid faces
    def q(s, a, b, c, d, P, glow=0., uv=None): s.Q.setdefault((P, float(glow)), []).append((a, b, c, d) if uv is None else (a, b, c, d, uv))
    def face(s, u0, v0, u1, v1, w, P, glow=0.):
        if u1-u0 > 1e-4 and v1-v0 > 1e-4: s.q((u0, v0, w), (u1, v0, w), (u1, v1, w), (u0, v1, w), P, glow)
    def box(s, u0, v0, w0, u1, v1, w1, P, skip='w', glow=0.):
        if u1-u0 < 1e-4 or v1-v0 < 1e-4: return
        for f in 'uUvVwW':
            if f in skip: continue
            s.q(*dict(W=((u0, v0, w1), (u1, v0, w1), (u1, v1, w1), (u0, v1, w1)), w=((u1, v0, w0), (u0, v0, w0), (u0, v1, w0), (u1, v1, w0)), U=((u1, v0, w1), (u1, v0, w0), (u1, v1, w0), (u1, v1, w1)), u=((u0, v0, w0), (u0, v0, w1), (u0, v1, w1), (u0, v1, w0)), V=((u0, v1, w1), (u1, v1, w1), (u1, v1, w0), (u0, v1, w0)), v=((u0, v0, w0), (u1, v0, w0), (u1, v0, w1), (u0, v0, w1)))[f], P, glow)
    def smooth(s, pos, tri, uv, nrm, P, glow=0.): s.N.append((np.asarray(pos, float), np.asarray(tri, int), np.asarray(uv, float), np.asarray(nrm, float), P, glow))
    def cyl(s, u, w, r, v0, v1, P, n=8, glow=0., r1=None, cap=False):
        """upright round bar"""
        a = np.arange(n+1)*2*np.pi/n; c = np.c_[np.sin(a), np.cos(a)]; r1 = r if r1 is None else r1; p = [(u+x*R, v, w+y*R) for v, R in ((v0, r), (v1, r1)) for x, y in c]; nr = [(x, 0, y) for _ in (0, 1) for x, y in c]
        s.smooth(p, [t for i in range(n) for t in ((i, i+1, i+n+2), (i, i+n+2, i+n+1))], [(i*2*np.pi*r/n, v) for v in (v0, v1) for i in range(n+1)], nr, P, glow)
        if cap:
            for v, R, d in ((v1, r1, 1), (v0, r, -1)): s.smooth([(u, v, w)]+[(u+x*R, v, w+y*R) for x, y in c], [(0, i+1, i+2) if d > 0 else (0, i+2, i+1) for i in range(n)], [(0, 0)]+[(x*R, y*R) for x, y in c], [(0, d, 0)]*(n+2), P, glow)
    def rod(s, a, b, r, P, n=6):
        """round bar between two points"""
        a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); d /= l; x = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); g = np.arange(n+1)*2*np.pi/n; c = np.cos(g)[:, None]*x+np.sin(g)[:, None]*y
        s.smooth(np.r_[a+c*r, b+c*r], [t for i in range(n) for t in ((i, i+1, i+n+2), (i, i+n+2, i+n+1))], [(i*r, v) for v in (0, l) for i in range(n+1)], np.r_[c, c], P)
    def grad(s, a, b, c, d, P, g0, g1):
        """four-cornered face whose own light goes from g0 (edge a-b) to g1 (edge c-d)"""
        p = np.array([a, b, c, d], float); n = np.cross(p[1]-p[0], p[3]-p[0]); n /= np.linalg.norm(n); s.N.append((p, np.array([(0, 1, 2), (0, 2, 3)]), p[:, :2], np.repeat([n], 4, 0), P, np.array([g0, g0, g1, g1], float)))
    def bar_v(s, u, v0, v1, w0, wd, dp, P): s.box(u-wd/2, v0, w0, u+wd/2, v1, w0+dp, P, 'wvV')
    def bar_h(s, v, u0, u1, w0, wd, dp, P): s.box(u0, v-wd/2, w0, u1, v+wd/2, w0+dp, P, 'wuU')
    def wall(s, u0, u1, v0, v1, w, ops, P):
        """flat wall with rectangular holes ops = [(u0, u1, v0, v1)]"""
        U = np.unique(np.round([u0, u1]+[x for o in ops for x in o[:2] if u0 < x < u1], 4)); V = np.unique(np.round([v0, v1]+[x for o in ops for x in o[2:4] if v0 < x < v1], 4)); M = np.ones((len(V)-1, len(U)-1), bool); cu, cv = (U[1:]+U[:-1])/2, (V[1:]+V[:-1])/2
        for a, b, c, e in [o[:4] for o in ops]: M[np.ix_((cv > c)&(cv < e), (cu > a)&(cu < b))] = 0
        for j in range(M.shape[1]):      # tall strips first, then widen
            for i in range(M.shape[0]):
                if not M[i, j]: continue
                k = i
                while k+1 < M.shape[0] and M[k+1, j]: k += 1
                l = j
                while l+1 < M.shape[1] and M[i:k+1, l+1].all() and (i == 0 or not M[i-1, l+1]) and (k == M.shape[0]-1 or not M[k+1, l+1]): l += 1
                M[i:k+1, j:l+1] = 0; s.face(U[j], V[i], U[l+1], V[k+1], w, P)
    def reveal(s, a, b, c, e, w, d, P, skip=''):
        """the four inner sides of a hole, d deep"""
        x = w-d
        if 'l' not in skip: s.q((a, c, w), (a, c, x), (a, e, x), (a, e, w), P)
        if 'r' not in skip: s.q((b, c, x), (b, c, w), (b, e, w), (b, e, x), P)
        if 'b' not in skip: s.q((a, c, w), (b, c, w), (b, c, x), (a, c, x), P)
        if 't' not in skip: s.q((a, e, x), (b, e, x), (b, e, w), (a, e, w), P)
    def mould(s, u0, u1, prof, P, ends=True, glow=0.):
        """profile [(w, v)] from bottom to top, drawn along u"""
        for (w0, v0), (w1, v1) in zip(prof, prof[1:]):
            s.q((u0, v0, w0), (u1, v0, w0), (u1, v1, w1), (u0, v1, w1), P, glow)
            if ends and abs(v1-v0) > 1e-4: s.q((u0, v0, 0), (u0, v0, w0), (u0, v1, w1), (u0, v1, 0), P); s.q((u1, v0, w0), (u1, v0, 0), (u1, v1, 0), (u1, v1, w1), P)
    def strip(s, pts, v0, v1, P, glow=0., sm=False):
        """upright band over a plan line [(u, w)] (left to right)"""
        p = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if not sm:
            for i in range(len(p)-1): (a, b), (c, d) = p[i], p[i+1]; s.q((a, v0, b), (c, v0, d), (c, v1, d), (a, v1, b), P, glow, uv=((p[0, 0]+l[i], v0), (p[0, 0]+l[i+1], v0), (p[0, 0]+l[i+1], v1), (p[0, 0]+l[i], v1)))
        else:
            t = np.gradient(p, axis=0); n = np.c_[-t[:, 1], np.zeros(len(p)), t[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; k = len(p)
            s.smooth([(a, v, b) for v in (v0, v1) for a, b in p], [t for i in range(k-1) for t in ((i, i+1, i+1+k), (i, i+1+k, i+k))], [(p[0, 0]+x, v) for v in (v0, v1) for x in l], np.r_[n, n], P, glow)
    def slab(s, pts, wb, v0, v1, P, sm=False, glow=0., under=None):
        """floor plate: front over pts, top and underside back to w = wb"""
        s.strip(pts, v0, v1, P, sm=sm)
        for (a, b), (c, d) in zip(pts, pts[1:]): s.q((a, v1, b), (c, v1, d), (c, v1, wb), (a, v1, wb), P); s.q((a, v0, wb), (c, v0, wb), (c, v0, d), (a, v0, b), under or P, glow)
    # ---- windows
    def lit(s, fl, u=0.):
        """(room, tint) for a room on floor fl: whole floors are lit or dark, with a few exceptions"""
        r = s.r
        if fl not in s._fl: x = r.random(); s._fl[fl] = dict(p=.93 if x < s.plit*.6 else .5 if x < s.plit*1.2 else .08, k=r.choice({'office': ['office']*5+['lobby'], 'mixed': ['shop', 'cafe', 'office', 'office', 'store'], 'shop': ['shop', 'shop_big', 'shop'], 'hotel': ['home', 'home', 'cafe'], 'food': ['cafe', 'cafe', 'office']}[s.use]), c=r.uniform(.4, .95) if s.use in ('office', 'hotel') else r.uniform(.6, 1.1), h=r.random())
        F = s._fl[fl]; on = r.random() < F['p']; dark = rooms('office_dark')
        if not on:               # unlit: mostly rooms with only the street light in them, a few with the green exit lamp
            if r.random() < .16: return r.choice(dark), tuple((np.array((1., .7, .82))*r.choice([.35, .5, .7])).round(3))
            return r.choice(rooms('office')), tuple((np.array((.8, .92, 1.15) if r.random() < .7 else (1.1, .9, .7))*r.choice([.012, .02, .035, .06])).round(4))
        n = r.choice(rooms(F['k'])); F_ = F['c']*r.choice([.8, 1., 1., 1.15]); return n, tuple(round(F_*x, 2) for x in ((1, 1, 1) if F['h'] < .6 else (1.05, .97, .85) if F['h'] < .85 else (.92, 1, 1.06)))
    def panes(s, U, v0, v1, w, room, tint, tilt=.0045, vs=None):
        """one room behind panes with edges U (and heights vs)"""
        a, b = U[0], U[-1]; V = [v0, v1] if vs is None else vs
        for x, y in zip(U, U[1:]):
            for c, e in zip(V, V[1:]): s.G.append((((x, c, w), (y, c, w), (y, e, w), (x, e, w)), [((x-a)/(b-a), (c-v0)/(v1-v0)), ((y-a)/(b-a), (c-v0)/(v1-v0)), ((y-a)/(b-a), (e-v0)/(v1-v0)), ((x-a)/(b-a), (e-v0)/(v1-v0))], room, tint, (b-a, v1-v0), s.r.normal(0, tilt, 2)))
    def gstrip(s, pts, v0, v1, room, tint):
        """one room behind glass over a plan line"""
        p = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for i in range(len(p)-1): (a, b), (c, d) = p[i], p[i+1]; x, y = l[i]/l[-1], l[i+1]/l[-1]; s.G.append((((a, v0, b), (c, v0, d), (c, v1, d), (a, v1, b)), [(x, 0), (y, 0), (y, 1), (x, 1)], room, tint, (l[-1], v1-v0), s.r.normal(0, .004, 2)))
    def row(s, U, v0, v1, w, fl, wide=4.4, vs=None):
        """a floor of window panes with edges U: rooms of about `wide` metres"""
        U = list(U); i = 0
        while i < len(U)-1:
            j = i+1
            while j < len(U)-1 and U[j+1]-U[i] <= wide: j += 1
            if len(U)-1-j == 1 and U[-1]-U[i] < wide*1.4: j = len(U)-1
            s.panes(U[i:j+1], v0, v1, w, *s.lit(fl, U[i]), vs=vs); i = j
    def frame(s, a, b, c, e, w, P, wd=.05, dp=.06, sides=True, out=False):
        """four bars round a..b x c..e; out: stands proud of the wall, so the outer sides are needed too"""
        k = 'wvV' if sides else 'wvVuU'; h = 'wuU' if sides else 'wuUvV'; q = (lambda x: '') if out else (lambda x: x)
        s.box(a, c, w, a+wd, e, w+dp, P, k+q('u') if not out else 'w'); s.box(b-wd, c, w, b, e, w+dp, P, k+q('U') if not out else 'w'); s.box(a+wd, c, w, b-wd, c+wd, w+dp, P, h+q('v')); s.box(a+wd, e-wd, w, b-wd, e, w+dp, P, h+q('V'))
    def win(s, a, b, c, e, d=.2, w=0., wallP='white', fr='fblack', nm=0, tr=(), fl=0, sill=True, room=None, wd=.05, rev=True):
        """window in a hole: reveals, frame, bars, panes, sill"""
        if rev: s.reveal(a, b, c, e, w, d, wallP)
        x = w-d; far = c > 28; s.frame(a, b, c, e, x, fr, wd, .06, not far); U = np.linspace(a, b, nm+2)
        for u in U[1:-1]: s.bar_v(u, c+wd, e-wd, x, wd*.9, .06, fr)
        for t in tr: s.bar_h(c+(e-c)*t, a+wd, b-wd, x, wd*.8, .05, fr)
        rm = room or s.lit(fl, a); s.panes(U, c, e, x+.004, *rm)
        if sill and not far: s.box(a-.05, c-.05, w-.02, b+.05, c+.004, w+.05, fr if sill is True else sill, 'w')
    # ---- signs and lamps
    def sign(s, a, b, c, d, it, glow=3., tint=(1, 1, 1)):
        """it = (sheet, item) or None (blank light face until the sheets are there)"""
        if it is None: return s.q(a, b, c, d, 'lamp', glow*.6)
        sh, i = it[:2]; glow = min(glow, 1.15/max(bright(sh, i), .05)) if glow > 1 else glow; u0, v0, u1, v1 = i['uv']; s.S.append(((a, b, c, d), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], sh, tint, glow))
    def pick(s, sheet, kinds, asp=None, far=1.):
        """(sheet, item, name) of these kinds whose width / height is near asp; prefers the one last used farthest away"""
        q = items(sheet, *kinds)
        if not q: return None
        if asp: m = min(abs(np.log(x[1]['w']/x[1]['h']/asp)) for x in q); q = [x for x in q if abs(np.log(x[1]['w']/x[1]['h']/asp)) < max(m+.12, .4)]
        c = s.p0+s.t*s.L/2; sc = [min([260.]+[float(np.hypot(*(c-p))) for p in USED.get((sheet, n), [])])-25*len(USED.get((sheet, n), []))+s.r.uniform(0, 60) for n, _ in q]; n, i = q[int(np.argmax(sc))]; USED.setdefault((sheet, n), []).append(c); return sheet, i, n
    def lamp(s, u, v, w, r=.05, glow=30.): s.q((u-r, v, w-r), (u+r, v, w-r), (u+r, v, w+r), (u-r, v, w+r), 'lamp', glow)       # down-light in a soffit, seen from below
    def light(s, u, v, w, col, power, radius=.1, kind='shop', down=False, angle=100):
        p = s.world(np.array([(u, v, w)]))[0]; q = dict(pos=[round(float(x), 2) for x in p], color=list(col), power=power, radius=radius, kind=kind)
        if down: q.update(dir=[0, 0, -1], angle=angle)
        s.lights.append(q)
    def world(s, p): p = np.asarray(p, float); xy = s.p0+p[:, :1]*s.t+p[:, 2:3]*s.n; return np.c_[xy, p[:, 1]+s.z]
    # ---- to a Mesh
    def mesh(s):
        m = Mesh(); R = np.c_[np.r_[s.t, 0], [0, 0, 1], np.r_[s.n, 0]].T     # rows: images of u, v, w
        for (P, g), Q in s.Q.items():
            mat, tint = PAL[P]; q = np.array([x[:4] for x in Q], float); a1 = np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1) > 2e-6; a2 = np.linalg.norm(np.cross(q[:, 2]-q[:, 0], q[:, 3]-q[:, 0]), axis=1) > 2e-6; k_ = a1|a2; Q = [x for x, y in zip(Q, k_) if y]; q, a1, a2 = q[k_], a1[k_], a2[k_]
            if not len(q): continue
            n = np.cross(q[:, 1]-q[:, 0], q[:, 3]-q[:, 0]); bad = np.linalg.norm(n, axis=1) < 1e-9; n[bad] = np.cross(q[bad, 2]-q[bad, 1], q[bad, 3]-q[bad, 1]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            a = np.abs(n); U, V, W = q[..., 0]+s.uo, q[..., 1], q[..., 2]; k = np.argmax(a*[1, 1.0001, 1.0002], 1); sg = np.sign(n[np.arange(len(n)), k])[:, None]
            uv = np.where((k == 2)[:, None, None], np.stack([U*sg, V], -1), np.where((k == 0)[:, None, None], np.stack([-W*sg+U, V], -1), np.stack([U, -W*sg], -1)))
            for i, x in enumerate(Q):
                if len(x) > 4: uv[i] = np.array(x[4])+[s.uo, 0]
            o = np.arange(len(q))[:, None]*4; m.add('solid', s.world(q.reshape(-1, 3)), np.concatenate([(o+[0, 1, 2])[a1], (o+[0, 2, 3])[a2]]), uv.reshape(-1, 2), mat, nrm=np.repeat(n@R, 4, 0), tint=tint, glow=g)
        for p, tri, uv, n, P, g in s.N: m.add('solid', s.world(p), tri, uv, PAL[P][0], nrm=n@R, tint=PAL[P][1], glow=g)
        for p, uv, rm, tint, size, tl in s.G:
            p = np.array(p); n = np.cross(p[1]-p[0], p[3]-p[0]); n /= np.linalg.norm(n); e = (p[1]-p[0])/np.linalg.norm(p[1]-p[0]); n = n+e*tl[0]+np.array([0, tl[1], 0]); n /= np.linalg.norm(n); m.add('glass', s.world(p), [(0, 1, 2), (0, 2, 3)], uv, 'room:'+str(rm), nrm=np.repeat([n@R], 4, 0), tint=tint, size=size)
        for p, uv, sh, tint, g in s.S: m.add('sign', s.world(p), [(0, 1, 2), (0, 2, 3)], uv, sh, tint=tint, glow=g)
        return m
