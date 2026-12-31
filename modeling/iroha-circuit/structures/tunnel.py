"""The four tunnels: lining in cast rings, painted wall foot, side walks, sodium lamps, trays, fans, niches; portals of stone and concrete with the ground over them"""
from iro import *; from falls import boulder
from shapely.geometry import Polygon, Point, box as sbox
ZS = 1.95; UW = .22                                                                # spring line, side walk
def runs(m): return [(int(p), int(q)) for p, q in np.nonzero(np.diff(np.r_[0, m.astype(int), 0]))[0].reshape(-1, 2)]
def prof(rad, n=16, z0=-.35): t = np.linspace(0, np.pi, n+1); return [(rad, z0), (rad, UW), (rad, UW+.38), (rad, 1.15), *[(rad*np.cos(x), ZS+rad*np.sin(x)) for x in t], (-rad, 1.15), (-rad, UW+.38), (-rad, UW), (-rad, z0)]
CON = dict(tint=(.82, .8, .75)); CO2 = dict(tint=(.68, .66, .61)); DARK = dict(tint=(.3, .29, .27)); PAINT = dict(tint=(.98, .97, .92)); DIRT = dict(tint=(.5, .47, .41)); GAL = dict(tint=(1, 1, 1))
class Bore:
    def __init__(s, a, b, m, L, kind):
        s.a, s.b, s.m, s.L, s.kind = a, b, m, L, kind; s.r = max(hw(q, 1) for q in range(a, b, 5))+1.25; s.q = Mesh(); s.main = b-a > 300
        p = A(*prof(s.r)); s.p = p; s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s.top = ZS+s.r
    def on(s, L, off=0.):
        """point of the lining at girth L, moved inwards"""
        x = np.interp(L, s.l, s.p[:, 0]); y = np.interp(L, s.l, s.p[:, 1]); n = A(-x, 0) if y < ZS else A(-x, ZS-y); n = n/np.linalg.norm(n); return x+n[0]*off, y+n[1]*off, n
    def lining(s):
        a, b, r, q = s.a, s.b, s.r, s.q; ring = 10.5; J = np.r_[a, np.arange(a+ring, b-3, ring), b]; du = 2.65 if s.main else 1.8; s.J = J; nich = s.niches = [x for x in np.arange(a+110, b-60, 190.)] if s.main else []; P = [tuple(x) for x in s.p]
        for i, (u, v) in enumerate(zip(J, J[1:])):
            S = div(u, v, du); k = CON if (i*7+3) % 5 < 3 else CO2; ribbon(q, S, P[3:-3], 'concrete_board', **k)
            for w in (P[:4], P[-4:]):
                left = w[0][0] > 0; hole = [x for x in nich if u <= x < v and left]
                for (w0, w1), mat, kk in (((w[0], w[1]), 'concrete', DARK), ((w[1], w[2]), 'plaster', DIRT), ((w[2], w[3]), 'plaster', PAINT)) if left else (((w[0], w[1]), 'plaster', PAINT), ((w[1], w[2]), 'plaster', DIRT), ((w[2], w[3]), 'concrete', DARK)):
                    if hole and mat == 'plaster': x = min(max(hole[0], u+1.5), v-2.5); s.nx = getattr(s, 'nx', []); s.nx += [x] if x not in s.nx else []; [ribbon(q, div(c, d, du), [w0, w1], mat, **kk) for c, d in ((u, x), (x+1.7, v)) if d-c > .05]
                    else: ribbon(q, S, [w0, w1], mat, **kk)
            for e in (1, -1): ribbon(q, S, [(e*(r-.004), 1.13), (e*(r-.004), 1.19)][::e], 'plaster', tint=(.62, .2, .1))          # red line on the paint
        for j, u in enumerate(J[1:-1]):                                             # joint between two rings, with the marks water leaves there
            pp = [((r-.006)*np.sign(x) if abs(abs(x)-r) < 1e-6 else x*(r-.006)/r, y if y <= ZS else ZS+(y-ZS)*(r-.006)/r) for x, y in P[1:-1]]; ribbon(q, [u-.03, u+.03], pp, 'concrete', tint=(.16, .15, .14))
            for side in (0, 1):
                if R.random() < .62: s.stain(u+R.uniform(-.15, .15), side, R.uniform(1.2, 2.2), R.uniform(2.2, 4.2))
            if R.random() < .3: s.crack(u+R.uniform(2, 8), R.uniform(.25, .6))
        for x in getattr(s, 'nx', []): s.niche(x)
    def stain(s, u, side, w, h):
        """water marks on the lining: a few narrow runs of different length that end at the side walk, bent with the wall"""
        base = s.l[1]+.05; e = 1 if side == 0 else -1
        for x in u+R.uniform(-w/2, w/2, int(3+w*2.5)):
            n = 5; top = h*R.uniform(.35, 1); g = np.linspace(base, base+top, n+1); g = g if side == 0 else s.l[-1]-g; pt = [s.on(v, .012+.004*R.random()) for v in g]; b = R.uniform(.025, .085); wd = b*np.array([1.5, 1.05, .9, .8, .6, .12])*R.uniform(.8, 1.2, 6); c = x+np.cumsum(R.uniform(-.012, .012, 6)); tn = R.uniform(.6, .82)
            for i in range(n):
                (d0, z0, n0), (d1, z1, n1) = pt[i], pt[i+1]; Q = [(c[i]-wd[i], d0, z0), (c[i]+wd[i], d0, z0), (c[i+1]+wd[i+1], d1, z1), (c[i+1]-wd[i+1], d1, z1)]; s.q.quad('solid', Q if e > 0 else Q[::-1], 'concrete_board', tint=(tn, tn*.98, tn*.93), nrm=[(0, *n0)]*2+[(0, *n1)]*2 if e > 0 else [(0, *n1)]*2+[(0, *n0)]*2)
    def crack(s, u, f, w=.5):
        """sealed crack across the vault"""
        sh, it = leaf('seal_a'); U0, V0, U1, V1 = it['uv']; g0 = s.l[-1]*f; n = 6; pt = [s.on(g0+4.*i/n, .01) for i in range(n+1)]
        for i in range(n):
            (d0, z0, n0), (d1, z1, n1) = pt[i], pt[i+1]; u0, u1 = [U0+(U1-U0)*x/n for x in (i, i+1)]; s.q.add('leaf', [(u, d0, z0), (u+w, d0, z0), (u+w, d1, z1), (u, d1, z1)], [(0, 1, 2), (0, 2, 3)], [(u0, V1), (u0, V0), (u1, V0), (u1, V1)], sh, nrm=[(0, *n0), (0, *n0), (0, *n1), (0, *n1)])
    def niche(s, x):
        """emergency telephone behind the wall face, left side"""
        q = s.q; r = s.r; k = dict(tint=(.9, .9, .86)); x1 = x+1.7; h0, h1 = UW, 1.15; y0, y1 = r, r+.75; f = lambda *p: p
        q.quad('solid', [(x1, y1, h0), (x, y1, h0), (x, y1, h1), (x1, y1, h1)][::-1], 'plaster', **k)
        q.quad('solid', [(x, y0, h0), (x, y1, h0), (x, y1, h1), (x, y0, h1)], 'plaster', **k); q.quad('solid', [(x1, y1, h0), (x1, y0, h0), (x1, y0, h1), (x1, y1, h1)], 'plaster', **k)
        q.quad('solid', [(x, y0, h1), (x1, y0, h1), (x1, y1, h1), (x, y1, h1)][::-1], 'plaster', **k); q.quad('solid', [(x, y0, h0), (x1, y0, h0), (x1, y1, h0), (x, y1, h0)], 'concrete', **CON)
        q.box((x+.2, r+.4, .5), (x+.75, r+.75, 1.05), 'steel_paint', skip='Yz', tint=(.75, .06, .04)); q.box((x+1.0, r+.45, .5), (x+1.4, r+.75, 1.0), 'steel_paint', skip='Yz', tint=(.1, .4, .2))
        q.box((x+.1, r-.16, 1.62), (x+1.6, r-.02, 2.02), 'metal_dark', skip='Y'); q.quad('solid', [(x+1.57, r-.166, 1.65), (x+.13, r-.166, 1.65), (x+.13, r-.166, 1.99), (x+1.57, r-.166, 1.99)][::-1], 'plastic', tint=(.1, .85, .42), glow=9.); q.quad('solid', [(x+.95, r-.17, 1.72), (x+.75, r-.17, 1.72), (x+.75, r-.17, 1.92), (x+.95, r-.17, 1.92)][::-1], 'plastic', tint=(1, 1, 1), glow=9.)
        s.L.append(lamp(W(x+.85, r-.5, 1.8), (.25, 1, .6), 60, .2, 'sign')); s.stain(x+3.2, 0, 1.3, 2.4)
    def fittings(s):
        q = s.q; a, b, r = s.a, s.b, s.r; S = div(a, b, 4.2)
        for e in (1, -1):                                                          # kerb, side walk, grating of the drain
            h = np.array([hw(x, e) for x in S]); k0 = e*(h+.33); pr = [(k0, -.1), (k0, UW-.03), (k0+e*.03, UW), (e*(r+.01), UW)]; ribbon(q, S, pr if e > 0 else pr[::-1], 'concrete', crease=30, tint=(.62, .6, .55)); g = [(e*(h+.04), -.002), (e*(h+.33), -.002)]; ribbon(q, S, g if e > 0 else g[::-1], 'grate', tint=(.7, .7, .7))
        d, u, n = s.on(s.l[4]+1.2); up = 1                                         # cable tray on the left haunch, two pipes on the right
        ribbon(q, S, [(d-.42, u+.0), (d-.42, u+.09), (d-.4, u+.09), (d-.4, u+.02), (d+.1, u+.02)], 'galvanized', crease=20); ribbon(q, S, [(d+.1, u-.005), (d-.42, u-.005)], 'galvanized', crease=20)
        for o, rr in ((-.32, .03), (-.22, .04), (-.12, .025)): t = np.linspace(-.4, np.pi+.4, 5)[::-1]; ribbon(q, S, [(d+o+rr*np.cos(x), u+.02+rr+rr*np.sin(x)) for x in t][::-1], 'rubber', crease=80, tint=(.5, .5, .5))
        for x in np.arange(a+1, b-1, 4.2): q.quad('solid', [(x, d-.42, u-.01), (x+.05, d-.42, u-.01), (x+.05, d+.12, u-.3), (x, d+.12, u-.3)][::-1], 'galvanized')
        for g, rr in ((s.l[-1]-s.l[4]-.5, .055), (s.l[-1]-s.l[4]-.72, .035)):
            d2, u2, n2 = s.on(g, .09); t = np.linspace(0, 2*np.pi, 7); ribbon(q, S, [(d2+rr*np.cos(x), u2+rr*np.sin(x)) for x in t][::-1], 'steel_paint', crease=80, tint=(.55, .12, .08) if rr > .05 else (.7, .7, .68))
        lit = np.arange(a+3, b-1, 12.); GL = [s.l[4]+4.1, s.l[-1]-s.l[4]-4.1]         # sodium lamps in pairs
        for x in lit:
            for g in GL:
                d0, u0, n = s.on(g, .16); e = A(n[1], -n[0]); c = A(d0, u0); f = lambda x_, i, o: (x_, *(c+e*i+n*o)); w, h, t = .5, .17, .07
                P8 = lambda i, o: [f(x-w, i, o), f(x+w, i, o)]
                for (i0, o0), (i1, o1) in (((-h, -.09), (-h, t)), ((h, t), (h, -.09))): q.quad('solid', [f(x-w, i0, o0), f(x+w, i0, o0), f(x+w, i1, o1), f(x-w, i1, o1)], 'metal_panel', tint=(.6, .6, .58))
                for x_, sg in ((x-w, -1), (x+w, 1)): p = [f(x_, -h, -.09), f(x_, h, -.09), f(x_, h, t), f(x_, -h, t)]; q.quad('solid', p if sg > 0 else p[::-1], 'metal_panel', tint=(.6, .6, .58))
                q.quad('solid', [f(x-w, -h, t), f(x+w, -h, t), f(x+w, h, t), f(x-w, h, t)], 'metal_panel', tint=(.6, .6, .58)); q.quad('solid', [f(x-w+.07, -h+.05, t+.006), f(x+w-.07, -h+.05, t+.006), f(x+w-.07, h-.05, t+.006), f(x-w+.07, h-.05, t+.006)], 'plastic', tint=SOD, glow=120.)
                p = c+n*.45; s.L.append(lamp(W(x, p[0], p[1]), SOD, 3000 if min(x-a, b-x) < 50 and s.main else 1500, .25, 'lamp'))
        if s.main:
            for x in (a+150, a+440, a+730):                                          # jet fans under the crown
                for d_ in (-1.25, 1.25): s.fan(x, d_, s.top-1.12-.12*abs(d_))
        for x in np.arange(a+6, b, 12.):                                             # cat's eyes on both walls
            for e in (1, -1): y = e*(r-.03); q.quad('solid', [(x+.05, y, .78), (x-.05, y, .78), (x-.05, y, .92), (x+.05, y, .92)][::-e], 'plastic', tint=(1, .6, .1) if e < 0 else (.95, .95, .95), glow=.6)
    def fan(s, x, d, u):
        q = Mesh(); M = A([0, 0, 1, x], [1, 0, 0, d], [0, 1, 0, u], [0, 0, 0, 1]); k = dict(tint=(.9, .92, .9)); lathe(q, [(.5, -.02), (.56, -2.1), (.6, -2.14), (.63, -2.1), (.62, -1.2), (.57, -1.15), (.57, 1.15), (.62, 1.2), (.63, 2.1), (.6, 2.14), (.56, 2.1), (.5, .02)][1:-1], (0, 0, 0), 'metal_panel', n=14, M=M, **k)
        for z, sg in ((-1.6, -1), (1.6, 1)): lathe(q, [(0, z-.02), (.56, z)] if sg < 0 else [(.56, z), (0, z+.02)], (0, 0, 0), 'metal_perf', n=14, M=M, tint=(.4, .4, .4))
        for z, sg in ((-2.1, 1), (2.1, -1)): lathe(q, [(.56, z), (.56, z+sg*.5)] if sg < 0 else [(.56, z+sg*.5), (.56, z)][::-1], (0, 0, 0), 'metal_dark', n=14, M=M)
        for z in (-1., 1.): [beam(q, (x+z, d+e*.45, u+.45), (x+z, d+e*.5, s.top-.02), .08, .02, 'galvanized', up=(1, 0, 0)) for e in (-1, 1)]
        s.q.join(q)
def ivy(q, x, y, z, w, h):
    """ivy that comes over an edge and hangs: wide and thick at the top, single strands below"""
    n = int(4+w*3)
    for i in range(n):
        k = i/n; a = R.uniform(.45, .75)*(1-.45*k); cx = x+R.uniform(-.5, .5)*w*(1-.55*k); cz = z+.12-a-(h-a)*max(k-.25, 0)/.75*R.uniform(.7, 1); yy = y-.03-.012*i; l, r_ = (-a/2, a/2) if i % 2 else (a/2, -a/2); p = [(cx+l, yy, cz), (cx+r_, yy, cz), (cx+r_, yy+.04, cz+a), (cx+l, yy+.04, cz+a)]
        sh, it = leaf('ivy_a'); u0, v0, u1, v1 = it['uv']; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; o = slice(None) if l < r_ else slice(None, None, -1); g_ = R.uniform(.75, 1.1); q.quad('leaf', p[o], sh, uv=uv[o], nrm=(0, -.8, .6), tint=(g_, g_, g_*.9))
def cover(d): return 7.9-.8*max(abs(d)-4.2, 0)
def rockedge(s0, sg, sd):
    """upper edge of the rock face in the strips of ground/slope.py before a portal: rows (distance from the portal, d, u)"""
    o = {}
    for k in {int(s0-sg*x)//120 for x in (0, 6, 12)}:
        f = WORK+'/ground/bank_%s_%03d.npz' % ('L' if sd > 0 else 'R', k % (C.N//120+1))
        if not os.path.exists(f): continue
        m = Mesh.load(f); q = m.arrays().get('solid')
        if q is None or 'rock' not in m.names: continue
        P = q['pos'].astype(float); T = q['tri']; mt = np.ravel(q['mat'][T[:, 0]]) == m.names.index('rock'); s, d = C.sd(P[:, :2]); x = (s0-s)*sg; ok = (x > -.5) & (x < 13) & (np.abs(d) < 13); c = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); st = np.abs(c[:, 2])/np.maximum(np.linalg.norm(c, axis=1), 1e-9); key = lambda i: tuple(P[i].round(2)); rk = {key(i) for i in T[mt & (st < .75)].ravel() if ok[i]}
        for i in np.unique(T[~mt].ravel()):
            if ok[i] and key(i) in rk: h = round(float(x[i])/.5); z = P[i, 2]-C.at('z', s[i]); h in o and o[h][2] < z or o.__setitem__(h, (float(x[i]), float(abs(d[i])), float(z)))
    return np.array(sorted(o.values())).reshape(-1, 3)
def portal(B, s0, sg, style, name=None):
    """wall round the mouth, wings, plate, plants, and the ground behind the wall that joins the slope"""
    r = B.r; q = Mesh(); M = frame_at(s0, sg); d_ = lambda x: -sg*x; st = style == 'stone'; WH = 6.4 if st else 6.1; TOP = B.top+(1.75 if st else 1.45); foot = lambda x: float(min(gz(s0+sg*y, d_(x))[0] for y in (-1.5, 0, .8)))
    hole = Polygon([(-r, -3), (-r, ZS), *[(-r*np.cos(t), ZS+r*np.sin(t)) for t in np.linspace(0, np.pi, 25)], (r, -3)]); mat, k = ('granite_rough', dict(tint=(.62, .6, .54))) if st else ('concrete_board', dict(tint=(.74, .73, .68)))
    lo = min(0., *(foot(x) for x in (-WH, WH)))-1.1; body = sbox(-WH, lo, WH, TOP).difference(hole)
    for z0, z1 in zip(div(lo, TOP, 2.2)[:-1], div(lo, TOP, 2.2)[1:]):                # cells for the baked light
        for x0, x1 in zip(div(-WH, WH, 2.2)[:-1], div(-WH, WH, 2.2)[1:]):
            g = body.intersection(sbox(x0, z0, x1, z1)); [front(q, p, mat, y=0., **k) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1e-3]
    q.quad('solid', [(-WH, .8, TOP), (-WH, 0, TOP), (-WH, 0, lo), (-WH, .8, lo)][::-1], mat, **k); q.quad('solid', [(WH, 0, TOP), (WH, .8, TOP), (WH, .8, lo), (WH, 0, lo)][::-1], mat, **k)
    if st:
        n = 21; t = np.linspace(np.pi, 0, n+1)                                      # arch stones, every second one longer; keystone
        for i in range(n):
            key = i == n//2; h = .95 if key else .72 if i % 2 else .56; o = .2 if key else .09; g = .012; a0, a1 = t[i]-g/2, t[i+1]+g/2; f = lambda a, rr, y: (rr*np.cos(a), y, ZS+rr*np.sin(a)); kk = dict(tint=(.74, .71, .64) if i % 3 else (.56, .55, .5))
            for p in ([f(a0, r-.02, -o), f(a1, r-.02, -o), f(a1, r+h, -o), f(a0, r+h, -o)], [f(a0, r+h, -o), f(a1, r+h, -o), f(a1, r+h, 0), f(a0, r+h, 0)], [f(a0, r-.02, .3), f(a1, r-.02, .3), f(a1, r-.02, -o), f(a0, r-.02, -o)], [f(a0, r-.02, 0), f(a0, r-.02, -o), f(a0, r+h, -o), f(a0, r+h, 0)], [f(a1, r-.02, -o), f(a1, r-.02, 0), f(a1, r+h, 0), f(a1, r+h, -o)]): q.quad('solid', p, 'granite_rough', **kk)
        for e in (-1, 1):
            for i, z in enumerate(np.arange(-.3, ZS-.2, .56)): x0, x1 = sorted((e*(r-.02), e*(r+(.72 if i % 2 else .56)))); q.box((x0, -.09, z+.006), (x1, .3, min(z+.55, ZS)), 'granite_rough', skip='Yz', tint=(.74, .71, .64) if i % 2 else (.56, .55, .5))
            x0, x1 = sorted((e*(WH-.95), e*(WH+.06))); q.box((x0, -.22, lo), (x1, .8, TOP-.62), 'granite_rough', skip='zZ', **k); q.box((min(x0, x1)-.08, -.3, TOP-.62), (max(x0, x1)+.08, .8, TOP-.38), 'granite_rough', skip='Y', tint=(.74, .71, .64)); q.box((x0-.06, -.3, -.4), (x1+.06, .1, .55), 'granite_rough', skip='Yz', tint=(.56, .55, .5))
        sweep(q, [(0, TOP-.4), (.12, TOP-.36), (.14, TOP-.22), (.34, TOP-.12), (.36, TOP+.1), (.3, TOP+.14)], div(-WH-.1, WH+.1, 2.2), 'granite_rough', tint=(.74, .71, .64)); q.quad('solid', [(-WH-.1, -.3, TOP+.14), (WH+.1, -.3, TOP+.14), (WH+.1, .85, TOP+.16), (-WH-.1, .85, TOP+.16)], 'moss_rock', tint=(.8, .85, .7)); q.quad('solid', [(WH+.1, .85, TOP-.4), (-WH-.1, .85, TOP-.4), (-WH-.1, .85, TOP+.16), (WH+.1, .85, TOP+.16)], 'granite_rough', **k); cp = 'granite_rough'
    else:
        ribbon_ = [(0, 0), (.0, .7), (.12, .78), (.5, .78), (.55, .7), (.55, 0)]                     # thick collar round the mouth, leaning forward
        t = np.linspace(np.pi, 0, 25); pr = [(-.0, -.35), (-.0, .72), (.1, .8), (.52, .8), (.6, .72), (.6, 0)]; arch_mould(q, 0, ZS, r, pr, 'concrete', n=24, tint=(.8, .79, .74))
        for e in (-1, 1): x0, x1 = sorted((e*r, e*(r+.6))); q.box((x0, -.72, lo), (x1, .35, ZS), 'concrete', skip='YzZ', tint=(.8, .79, .74))
        sweep(q, [(0, TOP-.35), (.1, TOP-.3), (.1, TOP), (-.8, TOP+.02)], div(-WH, WH, 2.2), 'concrete', tint=(.62, .61, .56)); cp = 'concrete'
        for x in (-5.9, 5.9): q.box((x-.02, -.012, 2.4), (x+.02, .0, TOP-.4), 'concrete', skip='YzZ', tint=(.3, .3, .28))
    if name:
        uv, w, h = sign(name); w, h = w*1.25, h*1.25; z = B.top+(1.06 if st else 1.0) if st else B.top+.86; z = z-.02; y = -.24 if st else -.1; board(q, -w/2, w/2, z-(.0 if st else .1), z+h-(.0 if st else .1), y, .24 if st else .1, 'iroha', uv, mat='brass' if st else 'metal_dark', tint=(.5, .45, .35), rim=.03)
    uv, w, h = sign('notice_light'); q.box((r+.68, -.3 if st else -.12, 2.05), (r+.72+.0, .0, 2.09), 'galvanized', skip='Y'); board(q, r+.72, r+.72+w, 1.75, 1.75+h, -.36 if st else -.16, .03, 'iroha', uv, mat='galvanized')
    row = {}; s1 = int(np.ceil(s0/2.)*2) if sg < 0 else int(np.floor((s0-1)/2.)*2)    # the road's own strip ends here; join it to the wall
    for sd in (1, -1):
        if wall_h(s1-sg*4, sd) > .3:                                                 # the road's wall sinks over its last metres; this one runs on to the portal at full height
            Sw = np.linspace(s1-sg*7., s0+sg*.05, 5)[::sg]; hh = np.array([wall_h(x if (s1-x)*sg > 0 else s1, sd)-(.04 if (s1-x)*sg > 5 else 0) for x in Sw]); hb = np.array([hw(x, sd) for x in Sw])+1.47; F = [(sd*hb, -.25), (sd*(hb+hh*.22), hh), (sd*(hb+hh*.22+.45), hh), (sd*(hb+hh*.22+.5), hh-.7)]; ribbon(B.q, Sw, F if sd > 0 else F[::-1], wall_kind(s1-sg*5, sd), crease=20, tint=(.86, .85, .8), flip=False)
        row[sd] = bankrow(s1, sd); X_ = [s0+sg*.05, s1, *[s1-sg*x for x in (2, 4, 6, 8, 10)]]; rows = []
        for i, x in enumerate(X_):
            r0 = bankrow(x, sd); a0, u0 = r0[0]; D = a0+np.array([0, .5, 1.2, 2.1, 3.2, 4.6, 6.2, 8.]); b_ = np.interp(D, *zip(*r0)); g = np.array([gz(x, sd*d)[0] for d in D]); w = np.clip((D-a0)/2.2, 0, 1); w = w*w*(3-2*w); z = b_+np.maximum(g-b_, 0)*w; k = [0, 0, .0, .0, .0, .04, .12, .3][i] if i < 8 else .3; z = z+.05-k-np.array([0, 0, 0, 0, 0, .05, .12, .3]); z[0] = u0+.01-k; rows.append([(x, sd*d, v) for d, v in zip(D, z)])
        E_ = rockedge(s0, sg, sd)
        if len(E_):                                                                  # the bank has a rock face here: close the gap to the wall with rock, and let the sheet of leaves start behind the edge
            K = np.array(rows, float); ribs(B.q, K[:2, :4], 'rock', tint=(1.14, 1.1, 1.05)); K[1:, 3, 2] -= .3; K[0, 3, 2] -= .05; ribs(B.q, K[:, 3:], 'leaf_litter', tint=(1, .97, .92))
        else: ribs(B.q, rows, 'leaf_litter', tint=(1, .97, .92))
        row[sd] = [(d*sd, max(v, 0*v+v)) for _, d, v in rows[0]]
        for i in range(14):                                                          # stones and bushes where strip, slope and wing meet
            x, v = R.uniform(.35, 3.2), R.uniform(1.6, 5.4); q_ = [np.interp(x, [abs(r[2][0]-s0) for r in rows], [np.interp(v, range(8), [c[j] for c in r]) for r in rows]) for j in (1, 2)]; s_ = R.uniform(.35, .85)
            if i < 6: t_ = Mesh(); boulder(t_, A(0, 0, 0), s_, R, dict(tint=(1, 1, 1)) if i % 2 else dict(tint=(.7, .7, .68))); B.q.join(t_, A([1, 0, 0, s0-sg*x], [0, 1, 0, q_[0]], [0, 0, 1, q_[1]+.1*s_], [0, 0, 0, 1]))
            else: tuft(B.q, (s0-sg*x, q_[0], q_[1]-.08), ['bush_red', 'bush_yellow', 'bush_red_b', 'kumazasa'][i % 4], R.uniform(1., 1.7))
        # a row of stones and shrubs on the edge between rock face and slope
        for i, x in enumerate(np.arange(.2, 11.5, .55) if len(E_) else []):
            j = np.abs(E_[:, 0]-x).argmin()
            if abs(E_[j, 0]-x) > 1.3: continue
            h = np.clip(np.searchsorted(E_[:, 0], x), 1, len(E_)-1); c_ = [np.interp(x, E_[:, 0], E_[:, v]) for v in (1, 2)] if np.abs(E_[h]-E_[h-1])[1:].max() < 2.6 else E_[j, 1:]; s_ = R.uniform(.26, .5); t_ = Mesh()
            if c_[1] < .15: continue
            boulder(t_, A(0, 0, 0), s_, R, dict(tint=(1.35, 1.33, 1.28)) if i % 3 else dict(tint=(.9, .89, .86)), 0 if s_ < .4 else 1); B.q.join(t_, A([1, 0, 0, s0-sg*(x+R.uniform(-.12, .12))], [0, 1, 0, sd*c_[0]+R.uniform(-.1, .1)], [0, 0, 1, c_[1]+R.uniform(-.12, .06)], [0, 0, 0, 1])); tuft(B.q, (s0-sg*(x+R.uniform(-.3, .3)), sd*(c_[0]+R.uniform(-.1, .5)), c_[1]-.12), ['bush_red', 'fern_brown', 'bush_yellow', 'kumazasa', 'fern_brown_b', 'bush_red_b'][int(R.integers(6))], R.uniform(.55, 1.1))
        for i in range(20): x, k = R.uniform(.5, 9.5), R.integers(2, 8); q_ = [np.interp(x, [abs(r[k][0]-s0) for r in rows], [r[k][j] for r in rows]) for j in (1, 2)]; tuft(B.q, (s0-sg*x, q_[0], q_[1]-.06), ['bush_red', 'kumazasa', 'fern_brown', 'bush_yellow', 'susuki', 'kumazasa_b'][i % 6], R.uniform(.5, 1.0)+(.6 if k > 4 else 0))
    low = lambda x: min(foot(x), float(np.interp(abs(x), *zip(*row[1 if d_(x) > 0 else -1]))))
    # wings: stepped down with the slope behind them
    for e in (-1, 1):
        X = [WH]; top = lambda x: min(cover(x)+.62, TOP-.9)
        while X[-1] < 15.4 and top(X[-1]) > low(e*X[-1])-.1: X.append(X[-1]+1.1)
        if len(X) < 2: X.append(WH+1.1)
        for x0, x1 in zip(X, X[1:]):
            z0, z1 = [min(low(e*x), 0. if x < WH+1.5 else 99.)-.9 for x in (x0, x1)]; t0, t1 = max(top(x0), z0+.4), max(top(x1), z1+.4); n = max(1, int((max(t0, t1)-min(z0, z1))/2.2)); lean = .1
            for i in range(n):
                g = lambda x, z, t, j: (e*x, lean*0, z+(t-z)*j/n); P = [g(x0, z0, t0, i), g(x1, z1, t1, i), g(x1, z1, t1, i+1), g(x0, z0, t0, i+1)]; P = P if e > 0 else [P[1], P[0], P[3], P[2]]; q.quad('solid', P, 'stone_wall', uv=[(p[0], p[2]) for p in P], tint=(.86, .85, .8))
            c = [(e*x0, -.1, t0), (e*x1, -.1, t1), (e*x1, -.1, t1+.26), (e*x0, -.1, t0+.26)]; c = c if e > 0 else [c[1], c[0], c[3], c[2]]; q.quad('solid', c, cp, tint=(.62, .6, .54)); c = [(e*x0, -.1, t0+.26), (e*x1, -.1, t1+.26), (e*x1, .55, t1+.26), (e*x0, .55, t0+.26)]; c = c if e > 0 else [c[1], c[0], c[3], c[2]]; q.quad('solid', c, 'moss_rock', tint=(.8, .85, .7))
            c = [(e*x0, .0, t0), (e*x1, .0, t1), (e*x1, -.1, t1), (e*x0, -.1, t0)][::-1]; c = c if e > 0 else c[::-1]; q.quad('solid', c, cp, tint=(.62, .6, .54))
        if e == 1 or st:                                                             # plants that hang over the coping
            for i in range(5): x = R.uniform(WH+.3, max(X[-1]-.5, WH+.6)); ivy(q, e*x, -.1, top(x)+.26, R.uniform(.6, 1.4), R.uniform(.6, 1.4))
    for i in range(16): x = R.uniform(-WH, WH); tuft(q, (x, R.uniform(.5, 1.), TOP+.1), ['fern_brown', 'grass_tuft', 'kumazasa', 'bush_red', 'susuki', 'fern_brown_b'][i % 6], R.uniform(.4, .95))
    for i in range(5): x = R.uniform(1.5, WH-.6)*(1 if i % 2 else -1); ivy(q, x, -.38 if st else -.11, TOP+(.12 if st else .02), R.uniform(.7, 2.2), R.uniform(.6, 1.7))
    for i in range(12): e = R.choice((-1, 1)); x = e*R.uniform(r+.7, WH-.05); w = R.uniform(.7, 1.3); z = R.choice((R.uniform(0, 1.2), R.uniform(TOP-2.2, TOP-1.5))); card(q, [(x-w/2, -.012, z), (x+w/2, -.012, z), (x+w/2, -.012, z+w), (x-w/2, -.012, z+w)], ['moss_a', 'moss_b', 'damp_run'][i % 3])
    qq = Mesh(); 
    # ground over the first metres; dives under the real slope where that begins
    X = np.arange(-15.4, 15.5, 1.1); Y = np.array([.35, 1.6, 3., 4.4, 5.8, 7.2, 8.6, 10., 11.4, 12.8]); Z = np.zeros((len(Y), len(X)))
    for j, y in enumerate(Y):
        g = gz(np.full(len(X), s0+sg*y), 0) if 0 else np.array([gz(s0+sg*y, d_(x))[0] for x in X]); c = np.array([cover(x) if abs(x) < 14 else -99. for x in X]); far = np.clip((y-5.5)/2.5, 0, 1); Z[j] = np.maximum(g-.10-.1*far, c-.12-.3*far)
        if y < 3.5: Z[j] = np.where(np.abs(X) > r+1.5, Z[j], np.maximum(Z[j], c-.1))
    n = len(X); P = np.array([(x, y, z) for y, zr in zip(Y, Z) for x, z in zip(X, zr)]); I = np.array([(b*n+a, b*n+a+1, (b+1)*n+a+1, (b+1)*n+a) for b in range(len(Y)-1) for a in range(n-1)]); T = np.r_[I[:, [0, 1, 2]], I[:, [0, 2, 3]]]; f = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); N = np.zeros_like(P); [np.add.at(N, T[:, j], f) for j in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None]; q.add('solid', P, T, P[:, :2], 'leaf_litter', nrm=N, tint=(1, .97, .92))
    for i in range(34):
        x, y = R.uniform(-13, 13), R.uniform(1., 9.5); z = float(np.interp(x, X, Z[int(np.abs(Y-y).argmin())])); tuft(q, (x, y, z-.05), ['bush_red', 'kumazasa', 'fern_brown', 'bush_yellow', 'susuki', 'kumazasa_b', 'grass_tuft_b'][i % 7], R.uniform(.6, 1.5))
    B.q.join(q, M)
def main():
    for i, (a, b) in enumerate(runs(C.tunnel > 0)):
        m, L = Mesh(), []; B = Bore(a, b, m, L, i); B.lining(); B.fittings(); st = {0: 'concrete', 1: 'stone', 2: 'concrete', 3: 'stone'}[i]; nm = {1: 'tunnel_1', 2: 'tunnel_2'}.get(i); portal(B, a, 1, st, nm); portal(B, b, -1, st, nm); lay(B.q, m); out('tunnel_%d' % (i+1), m, L)
main() if __name__ == '__main__' else None
