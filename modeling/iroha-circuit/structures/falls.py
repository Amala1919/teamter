"""Waterfall left of the bridge s 15,011-15,051: rock wall with a cleft before the 50 m slope, water in four steps, plunge pool, stream under the bridge.
Own frame: u along the road (0 = s 15,036), d = metres left of the road, z above the road there. The rock is a sheet d(u, z), so it may overhang; where it lies behind the ground it is left out."""
from iro import *
S0 = 15036.; P0 = np.ravel(C.pos(S0, 0, 0)); T_, N_ = [np.ravel(C.at(k, S0))[:2] for k in 'tn']; OUTW = -N_
def F(u, d, z): return A(*(P0[:2]+T_*u+N_*d), P0[2]+z)
def gd(u, d): return ground(P0[:2]+T_*np.atleast_1d(u)[:, None]+N_*np.atleast_1d(d)[:, None])-P0[2]
_D = np.arange(26, 100, .5)
def slope_d(u):
    """how far away the slope is at each height, as two arrays; counted from the bottom of the hollow behind the mounds"""
    g = gd(np.full(len(_D), u), _D); k = (_D > 37) & (_D < 53); i = np.flatnonzero(k)[g[k].argmin()]; g[:i] = g[i]-np.arange(i, 0, -1)*.02-.5; g = np.maximum.accumulate(g); return g+np.arange(len(g))*1e-6, _D
WHITE = dict(tint=(.95, .97, .98)); LITE = dict(tint=(1, 1, 1)); DRY, DAMP, WET, CRACK, STONE, STONE2 = [dict(tint=(x, x*.985, x*.95)) for x in (1.5, .92, .5, .28, 1.8, 1.3)]
# profile in the middle of the cleft: height, distance; four lips
PZ, PD = np.array([(-9, 41.5), (-6, 43.4), (-3, 44.3), (-1.2, 44.4), (-.7, 44.7), (-.3, 47.), (.4, 47.9), (3, 48.6), (4.5, 48.4), (4.9, 49.4), (5.6, 52.4), (6.5, 53.4), (10, 55), (14.8, 56.8), (16.5, 56.4), (16.9, 57.4), (17.6, 61.9), (19, 62.6), (24, 64.4), (29.2, 65.5), (30.5, 65.), (30.9, 66.), (31.6, 69.4), (33, 70.2), (36, 71.2), (41, 72.4), (43, 72.), (44.3, 70.4), (44.9, 71.6), (45.6, 80), (48, 85), (52, 89)]).T
LIP = dict(a=(44.4, 70.4), b=(30.6, 65.), c=(16.6, 56.4), e=(4.6, 48.4), f=(-1., 44.5))
rk = np.random.default_rng(77)
UC = np.cumsum(np.r_[-14.5, rk.uniform(1., 2.3, 18)]); ZC = np.cumsum(np.r_[-8.5, rk.uniform(1.8, 3.6, 22)]); BL = rk.normal(0, .42, (len(UC)+1, len(ZC)+2)); SH = rk.uniform(-1.1, 1.1, len(UC)+1); BL2 = rk.normal(0, .5, len(UC)+1)
wav = lambda x, s: np.sin(x*.7+s)*.5+np.sin(x*1.63+2.1*s)*.3+np.sin(x*3.1+s*3.3)*.2
def mid(z): return .3+.5*wav(z*.22, 1.)                                             # the cleft winds a little
def rock(u, z, fine=True):
    """distance of the rock from the road at (u, z)"""
    k = int(np.searchsorted(UC, u)); zz = z+.10*u*np.clip(1-abs(u)/20, 0, 1)+.35*wav(u, 4.)*min(1., max(0., abs(u)-2.)/3)+SH[k]*min(1., abs(u-mid(z))/5); p = float(np.interp(zz, PZ, PD)); x = u-mid(z); a = abs(x); hwc = 3.4+.9*wav(z*.3, 2.)
    s = 1.1*np.exp(-(x/2.2)**2)-2.3*np.clip((a-hwc)/1.3, 0, 1)+1.25*max(0, a-7.-1.5*wav(z*.25, 5.))**1.12
    j = int(np.searchsorted(ZC, z+SH[k])); return p+s+(BL[k, j]+BL2[k])*np.clip(a/3., .35, 1)*(1 if z < 44 else .3)
def rockwall(m, wet):
    """blocks between upright joints and strata; dark cracks; ledges with moss"""
    U = np.unique(np.r_[UC-.05, UC+.05, [(a+b)/2 for a, b in zip(UC, UC[1:])]].round(3)); r = np.random.default_rng(5); Z = np.unique(np.r_[ZC-.05, ZC+.05, [(a+b)/2 for a, b in zip(ZC, ZC[1:])], [v[0]+x for v in LIP.values() for x in (.25, .6, -.4, 1.1)]].round(3)); Z = Z[(Z > -8.6) & (Z < 49)]; Z = Z[np.r_[True, np.diff(Z) > .07]]
    H = np.array([[rock(u, z) for u in U] for z in Z])+r.uniform(-.13, .13, (len(Z), len(U))); G = np.array([np.interp(Z, *slope_d(u)) for u in U]).T; low = np.array([Z < float(gd(u, 30)[0])-9 for u in U]).T; Hc = np.minimum(H, G+.9); hid = (H > G+.6) | low; n = 0
    for i in range(len(Z)-1):
        for j in range(len(U)-1):
            if hid[i:i+2, j:j+2].all(): continue
            p = [F(U[j+a], Hc[i+b, j+a], Z[i+b]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; v = np.cross(p[2]-p[0], p[3]-p[1]); l = np.linalg.norm(v)
            if l < 1e-5: continue
            v /= l; uu, zz = (U[j]+U[j+1])/2, (Z[i]+Z[i+1])/2; w = wet(uu, zz); crack = U[j+1]-U[j] < .11 or Z[i+1]-Z[i] < .11; flat = v[2] > .62; ax = int(np.argmax([abs(v[:2] @ T_)*.9, abs(v[:2] @ N_), abs(v[2])]))
            k = CRACK if crack and not flat else WET if w < 1.1 else DAMP if w < 3.1 else DRY; mt = 'moss_rock' if flat and w > .6 else 'rock'; m.quad('solid', p, mt, uv=[[(Hc[i+b, j+a], Z[i+b]), (U[j+a], Z[i+b]), (U[j+a], Hc[i+b, j+a])][ax] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], nrm=v.tolist(), **(LITE if mt == 'moss_rock' and w > 2 else k)); n += 2
    return n
NW = A(*(OUTW*.8), .6).tolist(); NF = A(*(OUTW*.72), .69).tolist()                  # one direction for all falling water: the threads of the shader stay upright
def water_d(u, z, zl, dl, v): h = max(zl-z, 0); return min(dl-v*np.sqrt(2*h/9.81), min(rock(u, z+x) for x in (-.5, 0, .5))-.22)
def fall(m, r, u0, u1, w0, w1, zl, zb, dl, v=1., n=12, side=()):
    """one fall: closed sheet with torn borders and free threads before it. u = middle at lip and foot, w = half widths"""
    K = max(4, int((zl-zb)/1.1)); t = np.linspace(0, 1, K+1); Z = zl-(zl-zb)*t; c = u0+(u1-u0)*t+.12*wav(Z*.8, u0); h = w0+(w1-w0)*t**.7; q = max(2, int(max(w0, w1)*2)); f = np.linspace(-1, 1, q+1); rows = []
    for i in range(K+1): us = c[i]+h[i]*f; us[0] += r.uniform(-.3, .22)*min(1, h[i]); us[-1] += r.uniform(-.22, .3)*min(1, h[i]); rows.append([F(x, water_d(x, Z[i], zl, dl, v)+r.uniform(-.07, .07), Z[i]) for x in us])
    for a, b in zip(rows, rows[1:]):
        for j in range(q): m.quad('solid', [b[j], b[j+1], a[j+1], a[j]], 'water', nrm=NW)
    for k in range(n):
        o = r.uniform(-1.15, 1.15); a = 0. if k % 3 else r.uniform(.05, .5); b = r.uniform(.75, 1.) if k % 4 == 0 else 1.; L = np.linspace(a, b, K+1); wd = r.uniform(.03, .1); off = r.uniform(.08, .3); x = u0+(u1-u0)*L+o*(w0+(w1-w0)*L**.7)*1.05+.06*wav(L*9, k); z = zl-(zl-zb)*L; V = [(F(x[i]-wd*g, y := water_d(x[i], z[i], zl, dl, v)-off, z[i]), F(x[i]+wd*g, y, z[i])) for i in range(K+1) for g in [(.25 if i in (0, K) else .6+.6*L[i])]]
        for (l0, r0), (l1, r1) in zip(V, V[1:]): m.quad('solid', [l1, r1, r0, l0], 'water', nrm=NW)
def thread(m, r, u, z0, z1, w=.09):
    """thin run of water that keeps to the rock"""
    Z = div(z1, z0, .9)[::-1]; x = u+.16*wav(Z*.45, u*3); y_ = np.array([min(rock(a, z+e) for e in (-1.2, -.6, 0, .6)) for a, z in zip(x, Z)])-.15; y_ = np.minimum(y_, np.convolve(np.pad(y_, 1, 'edge'), [.25, .5, .25], 'valid')); V = [(F(a-w*g, y, z), F(a+w*g, y, z)) for i, (a, z, y) in enumerate(zip(x, Z, y_)) for g in [.3 if i in (0, len(Z)-1) else r.uniform(.7, 1.4)]]
    for (l0, r0), (l1, r1) in zip(V, V[1:]): m.quad('solid', [l1, r1, r0, l0], 'water', nrm=NW)
def splash(m, r, u, d, z, w, n):
    """white tongues that jump up where water lands"""
    for _ in range(n): x, y, h, b = u+r.uniform(-w, w), d-r.uniform(-.2, .9), r.uniform(.25, .9), r.uniform(.12, .35); m.quad('solid', [F(x-b, y, z-.15), F(x+b*r.uniform(.3, 1), y, z-.15), F(x+b*.5, y-.25, z+h*r.uniform(.6, 1)), F(x-b*.4, y-.2, z+h)], 'water', nrm=NW)
_ICO = {}
def ico(k):
    """ball of 20*4^k triangles"""
    if k not in _ICO:
        if k == 0: g = (1+5**.5)/2; v = A((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)); f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        else:
            v0, f0 = ico(k-1); v = list(map(tuple, v0)); mid_ = {}; f = []
            def h(a, b):
                q = (min(a, b), max(a, b))
                if q not in mid_: mid_[q] = len(v); v.append(tuple((A(*v[a])+A(*v[b]))/2))
                return mid_[q]
            for a, b, c in f0: x, y, z = h(a, b), h(b, c), h(c, a); f += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
            v = A(*v)
        _ICO[k] = v/np.linalg.norm(v, axis=1)[:, None], f
    return _ICO[k]
def boulder(m, p, r, R_, k, lod=None):
    """ball cut by some planes, with softened edges; moss on what looks up"""
    u, f = ico((2 if r > 1.25 else 1 if r > .3 else 0) if lod is None else lod); n = R_.normal(size=(9, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; h = R_.uniform(.62, .95, 9); q = np.maximum(u @ n.T, 1e-3); rad = 1/((h/q)**-9.).sum(1).__add__(1.)**(1/9.); v = u*rad[:, None]*R_.uniform(.97, 1.03, (len(u), 1))*A(r*R_.uniform(.95, 1.4), r*R_.uniform(.85, 1.15), r*R_.uniform(.65, .9)); a = R_.uniform(0, 6.3); v[:, :2] = v[:, :2] @ A([np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]); f = np.array(f); e = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, j], e) for j in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None]; e /= np.linalg.norm(e, axis=1)[:, None]
    for t, g in zip(f, e):
        if g[2] < -.7: continue
        ax = np.argmax(abs(g)); moss = g[2] > .45; m.add('solid', v[t]+p, [(0, 1, 2)], np.delete(v[t], ax, 1), 'moss_rock' if moss else 'rock', nrm=N[t], **k)
def pool(m, pts, z, flow=False): v = [F(u, d, z) for u, d in pts]; c = np.mean(v, 0); w = v+[c]; k = len(v); m.add('solid', w, [(k, i, (i+1) % k) if np.cross(v[i]-c, v[(i+1) % k]-c)[2] > 0 else (k, (i+1) % k, i) for i in range(k)], np.array(w)[:, :2], 'water', nrm=NF if flow else (0, 0, 1))
ring = lambda r, u, d, ru, rd, n=14, j=.15: [(u+ru*np.cos(a)*x, d+rd*np.sin(a)*x) for a in np.arange(n)*2*np.pi/n for x in [r.uniform(1-j, 1+j)]]
# the falls: middle at lip and foot, half widths, lip, foot, speed, threads
FALLS = [(.5, .5, .75, 1.15, 'a', 31.3, 1.5, 18), (-1.1, -1.4, .95, 1.35, 'b', 17.3, 1.1, 14), (2.5, 2.8, .22, .4, 'b', 17.6, .9, 5), (-2.1, -2.3, .5, .75, 'c', 5.4, .9, 8), (.3, .4, .8, 1.05, 'c', 5.3, 1.1, 10), (2.6, 2.9, .3, .55, 'c', 5.6, .8, 5), (-1.0, -1.1, .5, .75, 'e', -.2, .8, 8), (.75, 1.0, .6, .95, 'e', -.1, 1., 9), (2.35, 2.7, .3, .5, 'e', -.2, .8, 6), (-.9, -1.1, .85, 1.1, 'f', -5.2, .7, 9), (1.3, 1.5, .75, 1.1, 'f', -5.2, .9, 9), (3., 3.3, .3, .45, 'f', -5.2, .7, 5)]
LW = -5.2                                                                          # level of the plunge pool
def main():
    m = Mesh(); r = np.random.default_rng(15)
    def wet(u, z):
        q = [abs(u-(a+(b-a)*.5))-max(w0, w1) for a, b, w0, w1, l, zb, *_ in FALLS if zb-1.4 < z < LIP[l][0]+1.2]; return max(0., min(q)) if q else abs(u)
    print('rock', rockwall(m, wet))
    edge = lambda l, u: min(rock(u, LIP[l][0]+x) for x in (-.4, -.15, .1, .3))-.12
    for a, b, w0, w1, l, zb, v, n in FALLS: fall(m, r, a, b, w0, w1, LIP[l][0]+.3, zb-.25, edge(l, a), v, n)
    for u, z0, z1, w in ((3.4, 43.8, 31.5, .1), (-2.9, 43.5, 33, .06), (4.6, 41, 24, .07), (-4.1, 30, 17.4, .09), (4.4, 29.6, 19, .06), (5.2, 16, 5, .08), (-4.6, 15.8, 1, .07), (4.4, 4.4, -4., .1), (-3.2, 4.4, -4., .08)): thread(m, r, u, z0, z1, w)
    for z, d0, l, u0, u1, w0, w1 in ((45., 79.5, 'a', .8, .5, .6, .75), (31.1, 69.5, 'b', .5, .6, 1.4, 2.2), (17.1, 61.8, 'c', .4, .4, 2.4, 2.8), (5.1, 52.2, 'e', .3, .6, 2.6, 2.3), (-.5, 47., 'f', .4, .9, 2.4, 2.6)):       # water on the ledges
        n = 4; d1 = edge(l, u1)+.1
        for i in range(n): f = [(i+x)/n for x in (0, 1)]; p = [F(u0+(u1-u0)*g+e*(w0+(w1-w0)*g), d0+(d1-d0)*g, z+(LIP[l][0]+.3-z)*g) for g, e in ((f[0], -1), (f[0], 1), (f[1], 1), (f[1], -1))][::-1]; m.quad('solid', p, 'water', nrm=NF)
    for u, d, z, w, n in ((.5, 68., 31.3, 1.5, 9), (-1.4, 60., 17.3, 1.5, 9), (2.8, 60., 17.5, .5, 3), (.2, 51., 5.4, 2.6, 12), (.4, 46.4, -.35, 2.4, 14), (1.1, 43.9, LW, 2.6, 10)): splash(m, r, u, d, z, w, n)
    # plunge pool with white water, sill of boulders, still reach down to the bridge
    pool(m, ring(r, 1.7, 41.1, 5.6, 4.5, 18, .06), LW); [pool(m, ring(r, u+r.uniform(-.2, .2), d, x, x*.62, 9, .28), LW+.02+.004*i, True) for i, (u, d, x) in enumerate(((-1.2, 43.3, 1.1), (.2, 43.6, .8), (1.5, 43.2, 1.3), (3.3, 43.4, .8), (-.2, 42.1, .55), (2.4, 42., .6), (.8, 41.5, .4), (-2.4, 42.3, .45), (3.9, 42., .4), (1.7, 40.6, .32), (-.9, 40.4, .4), (-.6, 38.6, .5)))]
    st = [(-.6, 37.5, LW+.01, .6), (-1.2, 36.5, LW-.12, .5), (-1.9, 34.9, -6.35, .75), (-3., 31.5, -6.45, 4.2), (-4., 27.5, -6.5, 4.8), (-5.6, 23.5, -6.55, 4.6), (-7.4, 19., -6.6, 4.), (-8.8, 14., -6.7, 3.4), (-9., 8., -7., 3.), (-9., 0, -7.1, 3.), (-12., -9., -7.2, 3.), (-18, -18, -7.3, 3.), (-28, -25, -7.4, 3.)]
    for i, ((u0, d0, z0, w0), (u1, d1, z1, w1)) in enumerate(zip(st, st[1:])):
        x = A(u1-u0, d1-d0); x /= np.linalg.norm(x); q = A(-x[1], x[0]); p = [F(u0+q[0]*w0, d0+q[1]*w0, z0), F(u0-q[0]*w0, d0-q[1]*w0, z0), F(u1-q[0]*w1, d1-q[1]*w1, z1), F(u1+q[0]*w1, d1+q[1]*w1, z1)]; p = p if np.cross(p[1]-p[0], p[2]-p[0])[2] > 0 else p[::-1]; m.quad('solid', p, 'water', nrm=NW if i < 2 else (0, 0, 1))
    splash(m, r, -1.9, 34.7, -6.35, .6, 3); [pool(m, ring(r, u, d, x, x*.7, 9, .3), -6.36+.004*x, True) for u, d, x in ((-2.4, 33.9, .9), (-3.3, 32.8, .45), (-1.9, 32.5, .35), (-2.8, 31.4, .3))]
    fall(m, r, .9, .7, .28, .4, LW+.02, -6.4, 36.5, .4, 3)
    for i, u in enumerate(np.arange(-4.4, 4.4, .74)):                                # sill
        d = 41.1-4.5*np.sqrt(max(0, 1-((u-1.7)/6.3)**2)); cut = min(abs(u+.9), abs(u-.9)) < .4
        boulder(m, F(u, d-.35, LW-(.62 if cut else r.uniform(.25, .4))), .85 if cut else r.uniform(.72, 1.), r, DAMP if cut else STONE2, 1); boulder(m, F(u+.3, d-1.1, LW-r.uniform(.95, 1.25)), r.uniform(.6, .85), r, STONE2 if i % 2 else DAMP, 1)
    B = lambda u, d, s, k=STONE, z=None, lod=None: boulder(m, F(u, d, (float(gd(u, d)[0]) if z is None else z)-s*.08), s, r, k, lod)
    for u, d, s, k in ((-3.8, 43.6, 1.9, STONE2), (-5., 41.2, 1.5, STONE), (-4., 38.4, 1.6, STONE2), (4.6, 36.4, 1.2, STONE), (4.8, 37.4, 1.3, STONE), (7., 39.4, 1.6, STONE), (7.6, 42.6, 1.9, STONE2), (6.4, 45.4, 1.7, STONE2), (-5.6, 46.2, 1.4, STONE), (4.8, 43.4, .8, DAMP), (-1.6, 41.6, .5, DAMP), (2.9, 41., .4, DAMP), (-.4, 33.6, 1., STONE2), (-4.4, 33.4, .9, STONE2), (1.4, 31., 1.1, STONE), (-8., 30., 1.2, STONE), (.8, 27.5, 1., STONE), (-1.4, 23.5, 1.1, STONE), (-9.8, 24.5, 1.1, STONE), (-5.2, 27., .5, STONE2), (-3.4, 29.6, .35, DAMP), (-6.8, 21., .45, STONE2), (-4., 17., 1., STONE), (-11.6, 17., .9, STONE), (-7.6, 16., .5, STONE2), (-5.6, 11., .9, STONE), (-12., 9., 1., STONE), (8.4, 34.4, 1., STONE), (-6.4, 38., .7, STONE), (-5.8, 34.6, .6, STONE), (3.4, 33.8, .7, STONE), (-7., 27.6, .5, STONE)): B(u, d, s, k)
    for i in range(46):                                                              # cobbles along both banks
        d = r.uniform(4, 35); c = float(np.interp(d, [8, 14, 23.5, 31.5, 35], [-9, -8.8, -5.6, -3, -2.2])); u = c+r.choice((-1, 1))*r.uniform(3.2, 6.)*(.55 if d > 32 else 1); B(u, d, r.uniform(.18, .5), STONE if i % 3 else STONE2, None, 0)
    for u, z, s in ((-2.9, 31.4, .9), (4., 31.5, .8), (-4.6, 17.6, 1.), (1.4, 17.4, .7), (4.2, 17.6, .7), (-.95, 5.6, .7), (1.75, 5.5, .6), (-4., 5.6, .9), (4.3, 5.4, 1.), (-2.2, 45.2, 1.), (2.6, 45.3, .9), (.2, -.5, .6), (2.3, -.6, .5), (-2.6, -.5, .7), (4.2, -.6, .8)): B(u, rock(u, z)-.2, s, DAMP, z)
    gu = {u: slope_d(u) for u in np.arange(4., 11., .5)}                             # stones and shrubs break up the slab on the right of the lowest step
    for i in range(34):
        u, z = r.uniform(4.4, 10.4), r.uniform(-5, 4.6); d = min(rock(u, z), float(np.interp(z, *gu[min(gu, key=lambda v: abs(v-u))]))+.5); s = r.uniform(.45, 1.15); boulder(m, F(u, d, z), s, r, STONE if i % 3 else STONE2, 1); i % 2 and tuft(m, F(u+r.uniform(-.5, .5), d-.2, z+s*.3), ['bush_red', 'fern_brown', 'kumazasa', 'bush_yellow'][i//2 % 4], r.uniform(.7, 1.3), n=2)
    lf = ['bush_red', 'fern_brown', 'kumazasa', 'bush_yellow', 'fern_brown_b', 'susuki', 'bush_red_b', 'grass_tuft']
    for i in range(74):                                                              # shrubs and fern on ledges and along the borders of the rock, some hang over
        z = [45.4, 31.5, 17.6, 5.8][i % 4]+r.uniform(-.2, .5) if i % 2 else r.uniform(0, 44); u = mid(z)+r.choice((-1, 1))*r.uniform(3.6, 10.5); q = rock(u, z); g = float(np.interp(z, *slope_d(u)))
        if q > g-.3: q = g
        tuft(m, F(u, q-.05, z-.25), lf[i % 8], r.uniform(.9, 1.9), n=2)
    for i in range(34): u, d = r.uniform(-12, 9), r.uniform(9, 46); g = float(gd(u, d)[0]); g > (LW+.2 if d > 36 else -6.1) and tuft(m, F(u, d, g-.06), lf[(i*3) % 8], r.uniform(.6, 1.3), n=2)
    MIST = [(1.2, 42.6, LW-.3, 8., 2.6, .62), (1.2, 41.2, LW-.2, 10., 6.5, .3), (-1., 38.6, LW-.6, 7., 3.4, .2), (3.4, 42.4, LW, 7., 9., .22), (-1.5, 34.4, -6.6, 3.4, 1.7, .4), (.3, 46.2, -.7, 7., 2.1, .5), (.4, 50.4, 4.7, 7.2, 2.6, .5), (.4, 49.6, 4.6, 7., 5., .2), (.3, 59.4, 16.7, 7., 2.6, .5), (.4, 68., 30.8, 5., 2.6, .5), (.2, 66.4, 30.6, 5.5, 5., .2)]
    for u, d, z, w, h, s in MIST:
        m.quad('solid', [F(u-w/2, d, z), F(u+w/2, d, z), F(u+w/2, d, z+h), F(u-w/2, d, z+h)], 'mist', uv=[(0, 0), (1, 0), (1, 1), (0, 1)], nrm=A(*OUTW, 0).tolist(), glow=s, tint=(.93, .96, 1))
    out('falls', m); sq = lambda *q: [F(u, d, 0)[:2].round(2).tolist() for u, d in q]; pg = [sq((-13, 42), (13, 42), (13, 64), (-13, 64)), sq((-13, 64), (13, 64), (13, 86), (-13, 86)), sq((-30, 8.5), (12, 8.5), (10, 26), (-21, 26)), sq((-21, 26), (10, 26), (11, 46), (-14, 46)), sq((-22, -9), (-3, -9), (-3, 9), (-22, 9)), sq((-2, 86), (4, 86), (4, 96), (-2, 96))]
    json.dump(pg, open(DIR+'/.keep_falls', 'w'))
main() if __name__ == '__main__' else None
