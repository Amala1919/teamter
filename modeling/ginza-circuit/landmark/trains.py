"""Two standing trains, own design: silver commuter cars with a coloured stripe, long white high-speed train"""
from lib import *
SIL, STR1, STR2 = (.78, .8, .82), (.02, .42, .5), (.95, .55, .08)
def commuter(end=0, panto=False):
    """one car, x along the track (middle = 0), y = 0 centre, z = 0 rail top. end: +1 cab at the +x end, -1 at the other"""
    m = Mesh(); L_, W, zb, zt = 19.6, 1.475, .92, 3.08; side = Mesh(); D = [-7.2, -2.4, 2.4, 7.2]; H = []
    for c in D: H += [(c-.6, c-.07, 1.85, 2.88), (c+.07, c+.6, 1.85, 2.88)]
    for a, b in zip(D[:-1], D[1:]): H += [(a+.95, b-.95, 1.9, 2.86)]
    H += [(-9.4, D[0]-.95, 1.9, 2.86), (D[3]+.95, 9.4, 1.9, 2.86)]
    wall(side, -L_/2, L_/2, zb, zt, H, 'steel_paint', y=0, du=20, dz=3, depth=.05, tint=SIL)
    for z0, z1, c in ((1.42, 1.6, STR1), (1.34, 1.41, STR2), (2.93, 3.0, STR1)): side.quad('solid', [(-L_/2, -.006, z0), (L_/2, -.006, z0), (L_/2, -.006, z1), (-L_/2, -.006, z1)], 'steel_paint', tint=c)
    for c in D:
        for u in (-.72, 0, .72): side.quad('solid', [(c+u-.012, -.012, zb+.05), (c+u+.012, -.012, zb+.05), (c+u+.012, -.012, zt-.1), (c+u-.012, -.012, zt-.1)], 'rubber')
        None
    for h in H: 
        for x in (h[0], h[1]-.035): bar(side, x, x+.035, -.006, .02, h[2], h[3], 'rubber', 'YzZ')
        if h[1]-h[0] > 1.6: x = (h[0]+h[1])/2; bar(side, x-.03, x+.03, 0, .04, h[2], h[3], 'metal_dark', 'YzZ')
    sweep(side, [(0, zt), (-.02, zt+.1), (-.12, zt+.24), (-.34, zt+.38), (-.75, zt+.49), (-1.475, zt+.54)], [-L_/2, 0, L_/2], 'galvanized', tint=(.75, .77, .78), caps=False)
    # inside, seen through the windows of this side
    y1 = 2.75; side.quad('solid', [(-9.7, y1, 1.05), (9.7, y1, 1.05), (9.7, y1, 3.0), (-9.7, y1, 3.0)], 'plastic', tint=(.86, .84, .78), glow=1.1)
    for h in H:
        if h[1]-h[0] > 1: side.quad('solid', [(h[0], y1-.01, h[2]), (h[1], y1-.01, h[2]), (h[1], y1-.01, h[3]), (h[0], y1-.01, h[3])], 'glass_dark', glow=.0); bar(side, h[0]+.1, h[1]-.1, y1-.35, y1, 1.05, 1.95, 'fabric', 'Yz', tint=(.05, .22, .3), glow=.35); tube(side, [(h[0]-.1, y1-.32, 2.72), (h[1]+.1, y1-.32, 2.72)], .018, 'chrome', n=4, ends=False, glow=.6)
        else: side.quad('solid', [(h[0], y1-.01, h[2]), (h[1], y1-.01, h[2]), (h[1], y1-.01, h[3]), (h[0], y1-.01, h[3])], 'glass_dark')
    for x in np.arange(-9, 9.1, .75): bar(side, x-.012, x+.012, .52, .53, 2.4, 2.72, 'plastic', '', tint=(.9, .9, .88), glow=.5) if abs(((x+7.2) % 4.8)-2.4) < 1.6 else None
    m.join(side, place((0, -W, 0))); m.join(side, place((0, W, 0), np.pi)); m.quad('solid', [(-9.7, W-.05, 3.02), (9.7, W-.05, 3.02), (9.7, -W+.05, 3.02), (-9.7, -W+.05, 3.02)], 'plastic', tint=(.9, .9, .88), glow=1.3)
    for y in (-.62, .62): m.quad('solid', [(-9.4, y+.09, 3.008), (9.4, y+.09, 3.008), (9.4, y-.09, 3.008), (-9.4, y-.09, 3.008)], 'plastic', tint=(1, .97, .9), glow=11.)
    m.box((-9.6, -1.35, .55), (9.6, 1.35, .93), 'metal_dark', skip='Z'); m.box((-3.4, -.95, zt+.5), (.4, .95, zt+.86), 'galvanized', skip='z', tint=(.6, .62, .63)); m.box((3.5, -.95, zt+.5), (6, .95, zt+.72), 'galvanized', skip='z', tint=(.6, .62, .63))
    for x in (-6.8, 6.8):
        m.box((x-1.5, -1.15, .28), (x+1.5, 1.15, .62), 'metal_dark', skip='zZ')
        for w in (-1.05, 1.05):
            for s in (-1, 1): lathe(m, [(.43, -.05), (.43, .05), (.1, .06), (0, .09)], (0, 0, 0), 'steel_rust', n=12, M=A([1, 0, 0, x+w], [0, 0, s, s*.72], [0, -s, 0, .43], [0, 0, 0, 1]))
    for e in (-1, 1):
        q = Mesh(); from shapely.geometry import Polygon
        sec = [(-W, zb), (W, zb), (W, zt), (W-.02, zt+.1), (W-.12, zt+.24), (W-.34, zt+.38), (W-.75, zt+.49), (0, zt+.54), (-W+.75, zt+.49), (-W+.34, zt+.38), (-W+.12, zt+.24), (-W+.02, zt+.1), (-W, zt)]
        if e == end:
            front(q, Polygon(sec), 'steel_paint', y=-L_/2-.0, tint=SIL); bar(q, -1.3, 1.3, -L_/2-.05, -L_/2, 1.95, 3.15, 'glass_dark'); bar(q, -1.36, 1.36, -L_/2-.04, -L_/2, 1.2, 1.85, 'steel_paint', tint=STR1); bar(q, -.62, .62, -L_/2-.056, -L_/2-.05, 3.0-.02, 3.14, 'plastic', tint=(1, .6, .15), glow=4.)
            for s in (-1, 1): lathe(q, [(.13, 0), (.13, .02), (.1, .03), (0, .035)], (0, 0, 0), 'plastic', n=12, M=A([1, 0, 0, s*1.05], [0, 0, -1, -L_/2-.04], [0, 1, 0, 1.52], [0, 0, 0, 1]), tint=(1, .05, .03), glow=12.)
        else: front(q, Polygon(sec), 'metal_dark', y=-L_/2, tint=(.7, .7, .7)); bar(q, -.65, .65, -L_/2-.22, -L_/2, .95, 3.0, 'rubber', 'Y')
        m.join(q, place((0, 0, 0), np.pi/2 if e > 0 else -np.pi/2))
    if panto: pantograph(m, 6.6 if end <= 0 else -6.6, zt+.75, 5.1)
    return m
def pantograph(m, x, z0, z1):
    k = dict(tint=(.8, .8, .8)); m.box((x-.9, -.75, z0), (x+.9, .75, z0+.1), 'galvanized', **k); j = (x-1.0, (z0+z1)/2); 
    for y in (-.35, .35): tube(m, [(x+.6, y, z0+.1), (j[0], y*.8, j[1])], .035, 'galvanized', n=5, **k); tube(m, [(j[0], y*.8, j[1]), (x+.1, y*.9, z1-.06)], .025, 'galvanized', n=5, **k)
    for d in (-.18, .18): tube(m, [(x+.1+d, -.95, z1-.16), (x+.1+d, -.75, z1-.03), (x+.1+d, .75, z1-.03), (x+.1+d, .95, z1-.16)], .022, 'galvanized', n=5, **k)
# half outline of the white train: (half width, height)
SEC = [(0, .35), (1.05, .35), (1.45, .55), (1.62, .95), (1.68, 1.5), (1.66, 2.1), (1.56, 2.65), (1.34, 3.12), (.95, 3.42), (.45, 3.55), (0, 3.58)]
WHITE, BAND, LINE = (1.0, 1.0, 1.0), (.03, .1, .16), (.8, .3, .1)
def loft(m, st, xs, mats):
    """skin over sections: st = list of (n,2) half outlines (y, z), both sides"""
    st = np.asarray(st, float); n = st.shape[1]; T = np.gradient(st, axis=1); X = np.asarray(xs, float); DX = np.gradient(st, X, axis=0) if len(X) > 2 else np.zeros_like(st); N = np.stack([-(DX[..., 0]*T[..., 1]-DX[..., 1]*T[..., 0]), T[..., 1], -T[..., 0]], -1); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    P_ = np.stack([np.broadcast_to(X[:, None], st.shape[:2]), st[..., 0], st[..., 1]], -1); L_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(st[0], axis=0), axis=1)])
    for j in range(n-1):
        mat, tn = mats[j]
        for s in (1, -1):
            f = A(1, s, 1); i = np.arange(len(X)-1); a = len(X); V = np.r_[P_[:, j], P_[:, j+1]]*f; Q = np.r_[N[:, j], N[:, j+1]]*f; t = np.r_[np.c_[i, i+1, i+1+a], np.c_[i, i+1+a, i+a]]; t = t[:, ::-1] if s > 0 else t; m.add('solid', V, t, np.c_[V[:, 0], np.r_[np.full(a, L_[j]), np.full(a, L_[j+1])]], mat, nrm=Q, tint=tn)
def fast(kind='mid', panto=False):
    """one car 25 m long, middle = 0. kind 'nose': the +x end is the pointed front"""
    m = Mesh(); S_ = A(*[[a, b] for a, b in SEC]); mats = [('metal_dark', (.6, .6, .6)), ('metal_dark', (.6, .6, .6)), ('steel_paint', BAND), ('steel_paint', WHITE), ('steel_paint', WHITE), ('steel_paint', WHITE), ('steel_paint', WHITE), ('steel_paint', WHITE), ('steel_paint', (.82, .84, .86)), ('steel_paint', (.82, .84, .86))]; H = 12.45; x1 = H if kind != 'nose' else 2.4
    loft(m, [S_]*4, np.linspace(-H, x1, 4), mats)
    for s in (1, -1):
        M = place((0, 0, 0), 0 if s < 0 else np.pi); q = Mesh(); f = lambda z: np.interp(z, S_[:, 1], S_[:, 0]); a0, a1 = (-H, x1) if s < 0 else (-x1, H)
        def strip(u0, u1, z0, z1, mat, o=.007, zs=None, **k):
            for za, zb in zip((zs or [z0, z1])[:-1], (zs or [z0, z1])[1:]): q.quad('solid', [(u0, -f(za)-o, za), (u1, -f(za)-o, za), (u1, -f(zb)-o, zb), (u0, -f(zb)-o, zb)], mat, **k)
        strip(a0, a1, 1.5, 1.58, 'steel_paint', tint=LINE); strip(a0, a1, 1.08, 1.4, 'steel_paint', tint=BAND)
        w0, w1 = a0+2.6, a1-2.6; strip(w0, w1, 1.95, 2.62, 'glass_dark', zs=[1.95, 2.1, 2.62]); n = int((w1-w0)/1.04)
        for i in range(n):
            u = w0+.17+i*1.04; strip(u, u+.7, 2.0, 2.56, 'plastic', o=.012, zs=[2.0, 2.1, 2.56], tint=(1, .9, .74), glow=[2.6, 2.6, 1.9, 2.4][(i*7) % 4]); strip(u+.08, u+.3, 2.0, 2.24, 'fabric', o=.016, zs=[2.0, 2.1, 2.24], tint=(.12, .16, .3), glow=.4)
        for u in (a0+.8, a1-1.7): 
            for e in (0, .88): strip(u+e, u+e+.02, .75, 2.75, 'rubber', o=.009, zs=[.75, .95, 1.5, 2.1, 2.65, 2.75])
            strip(u+.27, u+.63, 1.95, 2.55, 'plastic', o=.012, zs=[1.95, 2.1, 2.55], tint=(1, .95, .85), glow=2.2)
        m.join(q, M)
    for e in (-1, 1):
        if e > 0 and kind == 'nose': continue
        from shapely.geometry import Polygon
        q = Mesh(); front(q, Polygon([*[(a, b) for a, b in SEC], *[(-a, b) for a, b in SEC[::-1]]]).buffer(0), 'metal_dark', y=-H, tint=(.6, .6, .6)); bar(q, -.75, .75, -H-.2, -H, .8, 3.0, 'rubber', 'Y'); m.join(q, place((0, 0, 0), np.pi/2 if e > 0 else -np.pi/2))
    if kind == 'nose':
        t = np.r_[0, .08, .18, .3, .42, .54, .66, .78, .88, .95, 1.]; st = []
        for v in t:
            top = 3.58-(3.58-1.05)*(v**1.7*.55+.45*(3*v*v-2*v**3)); w = 1-.12*v-.62*max(v-.45, 0)**1.8/.55**1.8*.95; q = S_.copy(); q[:, 0] *= w; q[:, 1] = .35+(q[:, 1]-.35)*(top-.35)/3.23; st.append(q)
        st.append(st[-1]*[.55, 1]*1.0); st[-1][:, 1] = .45+(st[-1][:, 1]-.35)*.62; loft(m, st, [*(2.4+9.8*t), 12.45], mats); q = np.array(st[-1]); c = (12.5, 0, q[:, 1].mean())
        for a, b in zip(q[:-1], q[1:]):
            for s in (1, -1): r = [c, (12.45, s*a[0], a[1]), (12.45, s*b[0], b[1])]; m.add('solid', r if s > 0 else r[::-1], [(0, 1, 2)], np.zeros((3, 2)), 'steel_paint', tint=WHITE)
        # cab window, lamps: patches lying on the skin
        A_ = np.array(st[:-1]); X = 2.4+9.8*t
        def at(x, z_): i = min(max(np.searchsorted(X, x)-1, 0), len(X)-2); v = (x-X[i])/(X[i+1]-X[i]); q_ = A_[i]*(1-v)+A_[i+1]*v; k = z_*(len(q_)-1); j = min(int(k), len(q_)-2); r = q_[j]*(1-(k-j))+q_[j+1]*(k-j); return A(x, r[0], r[1])
        def patch(x0, x1, a, b, mat, off, nx=5, nz=4, **k):
            for s in (1, -1):
                G = [[at(x, z) for z in np.linspace(a(x), b(x), nz+1)] for x in np.linspace(x0, x1, nx+1)]
                for i in range(nx):
                    for j in range(nz): r = A(*[G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]]); n = np.cross(r[2]-r[0], r[3]-r[1]); n /= max(np.linalg.norm(n), 1e-9); n = n if n[1]+n[2]*.3 > 0 else -n; r = (r+n*off)*[1, s, 1]; w = np.cross(r[1]-r[0], r[2]-r[0])@(n*[1, s, 1]); m.quad('solid', r if w > 0 else r[::-1], mat, **k)
        patch(4.6, 7.2, lambda x: .78+.02*(x-4.6), lambda x: 1., 'glass_dark', .012); patch(10.0, 11.1, lambda x: .56, lambda x: .66, 'plastic', .015, nx=2, nz=1, tint=(1, .97, .88), glow=26.); patch(2.6, 11.8, lambda x: .37, lambda x: .41, 'steel_paint', .008, nx=9, nz=1, tint=LINE)
    if panto: pantograph(m, -5, 3.5, 5.1); [m.box((-7.6, y-.05, 3.3), (-2.6, y+.05, 4.2), 'steel_paint', tint=WHITE) for y in (-1.2, 1.2)]
    m.box((-H+.2, -1.3, .1), (min(x1, H)-.2, 1.3, .36), 'metal_dark', skip='zZ'); return m
def train(dst, line, z, cars, gap, back=0.):
    """cars one behind the other along a track line (n,2); first car at the start, its +x end looks backwards along the line"""
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = lambda u: A(np.interp(u, l, line[:, 0]), np.interp(u, l, line[:, 1])); u = back; c_ = []
    for c, ln in cars: a, b = at(u+ln*.15), at(u+ln*.85); d = a-b; M = place((*((a+b)/2), z), np.arctan2(d[1], d[0])); dst.join(c, M); c_.append(M); u += ln+gap
    return c_
