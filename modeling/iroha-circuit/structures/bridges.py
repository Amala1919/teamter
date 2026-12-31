"""The six bridges: slab, girders or arch, piers, abutments with the slope below, joints, railings, end posts"""
from iro import *
from tunnel import runs
STEEL = dict(tint=(.27, .13, .085)); GREEN = dict(tint=(.16, .27, .22)); CB = dict(tint=(.78, .77, .72)); CD = dict(tint=(.55, .54, .5)); RED = dict(tint=(.72, .1, .045)); GRA = dict(tint=(.74, .71, .64))
def ring(m, S, pts, mat, **k): ribbon(m, S, [*pts, pts[0]], mat, crease=30, **k)
def ibeam(d, z, H, f, t=.03, tf=.045): return [(d+t/2, z), (d+t/2, z-H+tf), (d+f/2, z-H+tf), (d+f/2, z-H), (d-f/2, z-H), (d-f/2, z-H+tf), (d-t/2, z-H+tf), (d-t/2, z)]
def bx(m, s0, s1, d0, d1, u0, u1, mat, skip='', **k): m.box((min(s0, s1), min(d0, d1), min(u0, u1)), (max(s0, s1), max(d0, d1), max(u0, u1)), mat, skip=skip, **k)
class Bridge:
    def __init__(s, a, b, colour=STEEL):
        s.a, s.b, s.q, s.col = a, b, Mesh(), colour; s.S = div(a-.3, b+.3, 2.6); s.h = {e: np.array([hw(x, e) for x in s.S]) for e in (1, -1)}; s.H = {e: float(s.h[e].max()) for e in (1, -1)}
    def gu(s, x, d): return float(gz(x, d)[0])
    def slab(s, t=.55, fascia='concrete_board'):
        L, R_ = s.h[1], s.h[-1]; ribbon(s.q, s.S, [(L+.6, -.02), (L+.6, .14), (L+2.45, .16), (L+2.45, -t+.06)], fascia, crease=20, **CB); ribbon(s.q, s.S, [(-R_-2.45, -t+.06), (-R_-2.45, .16), (-R_-.6, .14), (-R_-.6, -.02)], fascia, crease=20, **CB)
        ribbon(s.q, s.S, [(L+2.45, -t+.06), (L+2.3, -t+.06), (L+2.25, -t), (-R_-2.25, -t), (-R_-2.3, -t+.06), (-R_-2.45, -t+.06)], 'concrete', crease=20, **CD); s.t = t
        for x in np.arange(s.a+4, s.b-3, 8.):                                      # drain spouts with their stain
            for e in (1, -1): d = e*(s.H[e]+2.45); tube(s.q, [(x, d-e*.1, -t+.2), (x, d+e*.12, -t+.1)], .05, 'metal_dark', n=5); w = .45; p = [(x-w/2, d+e*.008, -t+.06), (x+w/2, d+e*.008, -t+.06), (x+w/2, d+e*.008, .1), (x-w/2, d+e*.008, .1)]; card(s.q, p if e < 0 else [p[1], p[0], p[3], p[2]], 'damp_run')
    def joints(s):
        f = np.linspace(-1, 1, 9); c = lambda x: .05*(1-np.abs(x)**1.6)
        for x in (s.a, s.b):
            i = 0 if x == s.a else -1; L, R_ = s.h[1][i], s.h[-1][i]; P = lambda o: [(np.where(y < 0, R_, L)*y, c(y)+o) for y in f]
            for u, v, mat, o, k in ((x-.2, x-.03, 'galvanized', .007, dict(tint=(.55, .55, .55))), (x+.03, x+.2, 'galvanized', .007, dict(tint=(.55, .55, .55))), (x-.03, x+.03, 'rubber', .004, dict(tint=(.4, .4, .4)))): ribbon(s.q, [u, v], P(o), mat, **k)
            for e in (1, -1): d = e*(s.H[e]+1.5); ribbon(s.q, [x-.1, x+.1], [(d-.9, .165), (d+.9, .167)], 'metal_dark')
    def rail(s, kind='pipe'):
        q = s.q
        for e in (1, -1):
            h = s.h[e]+2.28; k = s.col if kind == 'pipe' else RED
            if kind == 'pipe':
                for u, r in ((1.12, .045), (.82, .028), (.55, .028), (.3, .028)): t = np.linspace(0, 2*np.pi, 6); ribbon(q, s.S, [(e*h+r*np.cos(x), .16+u+r*np.sin(x)) for x in t][::-1], 'steel_paint', crease=80, **k)
                for x in np.arange(s.a+.6, s.b, 2.): d = e*(hw(x, e)+2.28); bx(q, x-.035, x+.035, d-.05, d+.05, .15, 1.24, 'steel_paint', 'z', **k); bx(q, x-.09, x+.09, d-.09, d+.09, .15, .175, 'steel_paint', 'z', **k)
            else:                                                                 # wooden balustrade of a shrine town: rails, posts with onion caps
                for u0, u1, w in ((1.02, 1.14, .11), (.68, .78, .08), (.24, .36, .11)): ring(q, s.S, [(e*h-w/2, .16+u1), (e*h+w/2, .16+u1), (e*h+w/2, .16+u0), (e*h-w/2, .16+u0)], 'steel_paint', **k)
                X = np.linspace(s.a+.5, s.b-.5, int((s.b-s.a)/2.6)+1)
                for i, x in enumerate(X):
                    d = e*(hw(x, e)+2.28); big = i % 3 == 0; r = .12 if big else .07; t = 1.42 if big else 1.02; lathe(q, [(r, .1), (r, .16+t)], (x, d, 0), 'steel_paint', n=8 if big else 6, **k)
                    if big: lathe(q, [(r+.02, 0), (r+.02, .13), (r-.03, .15), (r-.03, .2), (r+.03, .27), (r+.035, .36), (r-.02, .46), (.0, .56)], (x, d, .16+t), 'metal_dark', n=8, tint=(1, 1, 1))
        for x0, sg in ((s.a, -1), (s.b, 1)):                                          # end posts with a bronze plate
            for e in (1, -1):
                d = e*(hw(x0, e)+2.2); x = x0+sg*.45; k = GRA if kind != 'pipe' else CB; mt = 'granite_rough' if kind != 'pipe' else 'concrete'; bx(q, x-.3, x+.3, d-.3, d+.3, -.6, 1.25, mt, 'zZ', **k); bx(q, x-.36, x+.36, d-.36, d+.36, 1.25, 1.38, mt, 'z', **k); y = d-e*.306; p = [(x-.17, y, .55), (x+.17, y, .55), (x+.17, y, 1.05), (x-.17, y, 1.05)]; q.quad('solid', p if e > 0 else [p[1], p[0], p[3], p[2]], 'brass', tint=(.55, .42, .3))
    def abutment(s, x0, sg, depth, seat=.7, mat='concrete_board', **k):
        """wall that ends the road, wing walls, the slope under the bridge. sg +1: the bridge goes on towards larger s"""
        q = s.q; k = k or CB; x = x0+sg*seat; dl, dr = s.H[1]+2.45, s.H[-1]+2.45; D = np.linspace(-dr, dl, 6)
        lo = [min(s.gu(x0+sg*y, d) for y in (.2, 1.2, 2.4))-1.2 for d in D]; lo = [min(v, -depth-.8) for v in lo]
        for i in range(5): p = [(x, D[i], lo[i]), (x, D[i+1], lo[i+1]), (x, D[i+1], -s.t), (x, D[i], -s.t)]; q.quad('solid', p if sg > 0 else [p[1], p[0], p[3], p[2]], mat, uv=[(v[1], v[2]) for v in (p if sg > 0 else [p[1], p[0], p[3], p[2]])], **k)
        for e, d, z in ((1, dl, lo[-1]), (-1, dr, lo[0])):
            bx(q, x0-sg*4.5, x, e*d, e*(d-.3), z, .12, mat, 'z', **k)
        for i, w in enumerate(R.uniform(-3.5, 3.5, 3)): p = [(x+sg*.01, w-.7, -s.t-2.), (x+sg*.01, w+.7, -s.t-2.), (x+sg*.01, w+.7, -s.t), (x+sg*.01, w-.7, -s.t)]; card(q, p if sg > 0 else [p[1], p[0], p[3], p[2]], 'damp_run')
        X = [0, 1.2, 2.6, 4., 5.6, 7.4, 9.4, 11.6]; r1, r2 = bankrow(x0, 1), bankrow(x0, -1); Y = [r1[0][0], 6.9, 8.2, 9.6, 11., 12.4, 14., 15.6]
        rows = {}; s1 = np.floor((x0-1)/2.)*2 if sg > 0 else np.ceil((x0+1)/2.)*2       # last station of the road's own strip
        for e in (1, -1): rr = bankrow(s1, e); rows[e] = [[(s1, e*d, float(np.interp(d, *zip(*rr)))-(.3 if d > rr[-1][0] else 0)) for d in Y]]
        for y in X:
            f = lambda d: max(s.gu(x0+sg*max(y, .3), d), -40)-.05-.5*np.clip((y-8.6)/3, 0, 1)-.4*np.clip((abs(d)-11.8)/2, 0, 1); w = np.clip(y/2.6, 0, 1)
            for e, rr in ((1, r1), (-1, r2)): b = lambda d: float(np.interp(d, *zip(*rr))); rows.setdefault(e, []).append([(x0+sg*y, e*d, min(b(d)*(1-w)+f(e*d)*w, b(d)+.05 if y < 2 else 99.)) for d in Y])
            rows.setdefault(0, []).append([(x0+sg*max(y, seat-.05), d, f(d) if y > seat else f(d)) for d in np.linspace(-r2[0][0], r1[0][0], 7)])
        for e in (1, -1): ribs(q, rows[e], 'leaf_litter', tint=(1, .97, .92))
        ribs(q, rows[0], 'stone_wall', tint=(.72, .7, .64))
    def pier(s, x, H, w=6.2, t=1.3, kind='wall'):
        """concrete pier; H = underside of the girders"""
        q = s.q; g = min(s.gu(x, d) for d in (-3.5, 0, 3.5))-1.2; top = -H-.12; n = 8; bw = w if kind == 'wall' else 2.6; hb = .9 if kind == 'wall' else 2.; ang = np.linspace(-np.pi/2, np.pi/2, 5); pl = [(t/2*np.sin(a), bw/2-t/2+t/2*np.cos(a)) for a in ang[::-1]]+[(t/2*np.sin(a), -bw/2+t/2-t/2*np.cos(a)) for a in ang]
        us = div(g, top-hb, 2.); P = np.array(pl+[pl[0]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; aN, bN = smooth_line(P, 50.)
        for z0, z1 in zip(us, us[1:]):
            for i in range(len(P)-1): p = [(x+P[i, 0], P[i, 1], z0), (x+P[i+1, 0], P[i+1, 1], z0), (x+P[i+1, 0], P[i+1, 1], z1), (x+P[i, 0], P[i, 1], z1)]; q.add('solid', p, [(0, 1, 2), (0, 2, 3)], [(L[i], z0), (L[i+1], z0), (L[i+1], z1), (L[i], z1)], 'concrete_board', nrm=[(*aN[i], 0), (*bN[i], 0), (*bN[i], 0), (*aN[i], 0)], **CB)
        c = w/2+.55; pr = [(c, top), (c, top-.75), (bw/2, top-hb), (-bw/2, top-hb), (-c, top-.75), (-c, top)]; ribbon(q, [x-t/2-.12, x+t/2+.12], [*pr, pr[0]], 'concrete_board', crease=10, **CB)
        for sx, sg in ((x-t/2-.12, -1), (x+t/2+.12, 1)): p = [(sx, *v) for v in pr]; T = [(0, i, i+1) for i in range(1, 5)]; T = [v[::-1] for v in T] if np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[0]*sg < 0 else T; q.add('solid', p, T, [v for v in pr], 'concrete_board', **CB)
        for d in s.gd: bx(q, x-.25, x+.25, d-.25, d+.25, top, -H, 'rubber', 'z', tint=(.6, .6, .6))
        for sg in (-1, 1):
            for d in R.uniform(-w/2, w/2, 2): p = [(x+sg*(t/2+.13), d-.6, top-1.1), (x+sg*(t/2+.13), d+.6, top-1.1), (x+sg*(t/2+.13), d+.6, top), (x+sg*(t/2+.13), d-.6, top)]; card(q, p if sg > 0 else [p[1], p[0], p[3], p[2]], 'damp_run')
    def girders(s, H, n=4, kind='steel'):
        q = s.q; w = min(s.H.values())+.9; s.gd = np.linspace(-w, w, n); z = -s.t; S = s.S[(s.S > s.a+.6) & (s.S < s.b-.6)]; S = np.r_[s.a+.72, S, s.b-.72]; k = s.col
        for i, d in enumerate(s.gd):
            if kind == 'steel': ribbon(q, S, ibeam(d, z, H, .42), 'steel_paint', crease=10, **k)
            else: b = .24; ribbon(q, S, [(d+b, z), (d+b*.8, z-.25), (d+b*.8, z-H+.3), (d+b*1.15, z-H+.12), (d+b*1.15, z-H), (d-b*1.15, z-H), (d-b*1.15, z-H+.12), (d-b*.8, z-H+.3), (d-b*.8, z-.25), (d-b, z)], 'concrete', crease=20, **CB)
        if kind == 'steel':
            for x in np.arange(s.a+1.2, s.b-.8, 1.3): [bx(q, x-.01, x+.01, e*(w+.015), e*(w+.17), z-H+.05, z, 'steel_paint', 'zZ', **k) for e in (1, -1)]
            for x in np.arange(s.a+1.2, s.b-.8, 5.2):
                for d0, d1 in zip(s.gd, s.gd[1:]): beam(q, (x, d0, z-.15), (x, d1, z-H+.2), .09, .09, 'steel_paint', skip='yY', **k); beam(q, (x, d1, z-.15), (x, d0, z-H+.2), .09, .09, 'steel_paint', **k); beam(q, (x, d0, z-H+.15), (x, d1, z-H+.15), .1, .1, 'steel_paint', **k)
            ribbon(q, S, [(w+.06, z-H*.55), (w+.06, z-H*.55+.09), (w-.0, z-H*.55+.09)][::-1], 'galvanized', flip=True)
        else:
            for x in np.linspace(s.a+.9, s.b-.9, max(2, int((s.b-s.a)/8))): bx(q, x-.12, x+.12, -w, w, z-H+.35, z, 'concrete', 'yYZ', **CD)
        s.depth = s.t+H
    def arch(s, x0, x1, us, uc):
        """two steel ribs under the deck with posts and bracing"""
        q = s.q; k = s.col; w = 3.5; xm, L = (x0+x1)/2, (x1-x0)/2; f = lambda x: uc-(uc-us)*((x-xm)/L)**2; X = np.linspace(x0, x1, 25); s.gd = np.array([-w, w]); z = -s.t; S = np.r_[s.a+.72, s.S[(s.S > s.a+.9) & (s.S < s.b-.9)], s.b-.72]
        for e in (-1, 1):
            for i in range(24): p, r = A(X[i], e*w, f(X[i])), A(X[i+1], e*w, f(X[i+1])); beam(q, p, r, .55, .85-.2*(1-abs((X[i]+X[i+1])/2-xm)/L), 'steel_paint', skip='xX', **k)
            ribbon(q, S, ibeam(e*w, z, .75, .36), 'steel_paint', crease=10, **k)
        N = np.linspace(x0, x1, 13)
        for i, x in enumerate(N):
            for e in (-1, 1):
                if f(x)+.4 < z-.8: beam(q, (x, e*w, f(x)+.3), (x, e*w, z-.72), .26, .26, 'steel_paint', up=(1, 0, 0), skip='xX', **k)
            beam(q, (x, -w, z-.35), (x, w, z-.35), .2, .5, 'steel_paint', skip='xX', **k); beam(q, (x, -w, f(x)), (x, w, f(x)), .24, .24, 'steel_paint', skip='xX', **k)
            if f(x) < z-3.2: beam(q, (x, -w, f(x)+.3), (x, w, z-.8), .12, .12, 'steel_paint', skip='xX', **k); beam(q, (x, w, f(x)+.3), (x, -w, z-.8), .12, .12, 'steel_paint', skip='xX', **k)
            if i < 12: y = N[i+1]; beam(q, (x, -w, f(x)), (y, w, f(y)), .13, .13, 'steel_paint', skip='xX', **k); beam(q, (x, w, f(x)), (y, -w, f(y)), .13, .13, 'steel_paint', skip='xX', **k)
        for x, sg in ((x0, 1), (x1, -1)):                                             # springing blocks
            for e in (-1, 1): bx(q, x-sg*2.4, x+sg*.35, e*w-1., e*w+1., us-2.6, us+.75, 'concrete_board', 'z', **CB)
        s.depth = 1.6
    def stone(s, x0, x1, us, uc):
        """masonry bridge: one flat arch, walls of dressed stone, arch ring"""
        q = s.q; xm, L = (x0+x1)/2, (x1-x0)/2; rise = uc-us; r = (L*L+rise*rise)/(2*rise); zc = uc-r; an = np.arcsin(L/r); n = 21; t = np.linspace(-an, an, n+1); X, Z = xm+r*np.sin(t), zc+r*np.cos(t); k = GRA; dl, dr = s.H[1]+2.42, s.H[-1]+2.42; lo = us-2.; s.gd = []
        for e, d in ((1, dl), (-1, dr)):
            Q = lambda p: p if e < 0 else [p[1], p[0], p[3], p[2]]
            def wq(a0, z0, a1, z1, t0, t1): p = Q([(a0, e*d, z0), (a1, e*d, z1), (a1, e*d, t1), (a0, e*d, t0)]); q.quad('solid', p, 'granite_rough', uv=[(v[0], v[2]) for v in p], **k)
            for i in range(n): wq(X[i], Z[i], X[i+1], Z[i+1], -.45, -.45)
            for a0, a1 in ((s.a-4., x0), (x1, s.b+4.)): [wq(u, z0, v, z0, z1, z1) for u, v in zip(div(a0, a1, 2.5)[:-1], div(a0, a1, 2.5)[1:]) for z0, z1 in zip(div(lo, -.45, 2.)[:-1], div(lo, -.45, 2.)[1:])]
            for i in range(n):                                                       # arch stones
                o = d+.07+(.05 if i == n//2 else 0); h = .62 if i % 2 else .52; g = .004; ta, tb = t[i]+g, t[i+1]-g; f = lambda a, rr, y: (xm+rr*np.sin(a), e*y, zc+rr*np.cos(a)); kk = dict(tint=(.74, .71, .64) if i % 2 else (.56, .55, .5))
                q.quad('solid', Q([f(ta, r-.02, o), f(tb, r-.02, o), f(tb, r+h, o), f(ta, r+h, o)]), 'granite_rough', **kk); q.quad('solid', Q([f(ta, r+h, o), f(tb, r+h, o), f(tb, r+h, d), f(ta, r+h, d)]), 'granite_rough', **kk); q.quad('solid', Q([f(ta, r-.02, d-.3), f(tb, r-.02, d-.3), f(tb, r-.02, o), f(ta, r-.02, o)]), 'granite_rough', **kk)
        for i in range(n): m0, m1 = (np.sin(t[i]), np.cos(t[i])), (np.sin(t[i+1]), np.cos(t[i+1])); q.add('solid', [(X[i], -dr, Z[i]), (X[i], dl, Z[i]), (X[i+1], dl, Z[i+1]), (X[i+1], -dr, Z[i+1])], [(0, 1, 2), (0, 2, 3)], [(0, t[i]*r), (dl+dr, t[i]*r), (dl+dr, t[i+1]*r), (0, t[i+1]*r)], 'granite_rough', nrm=[(-m[0], 0, -m[1]) for m in (m0, m0, m1, m1)], tint=(.56, .55, .5))
        for x, sg in ((x0, 1), (x1, -1)): p = [(x, -dr, lo), (x, dl, lo), (x, dl, us), (x, -dr, us)]; q.quad('solid', p if sg > 0 else [p[1], p[0], p[3], p[2]], 'granite_rough', tint=(.56, .55, .5))
        s.depth = 1.
def main():
    kinds = ['wallpiers', 'arch', 'stone', 'concrete', 'steel', 'curved']; B_ = runs(C.bridge > 0)
    for i, (a, b) in enumerate(B_):
        k = kinds[i]; B = Bridge(a, b, GREEN if k in ('steel',) else STEEL); L = b-a
        if k == 'stone': B.slab(.5, 'granite_rough'); B.stone(a+3.5, b-3.5, -4.3, -1.0); B.joints(); B.rail('wood')
        else:
            B.slab()
            if k == 'wallpiers': B.girders(1.15, 5, 'concrete'); [B.pier(a+L*f, B.depth) for f in (.335, .665)]
            if k == 'arch': B.arch(a+6.5, b-6.5, -7.4, -1.75)
            if k == 'concrete': B.girders(1.2, 4, 'concrete'); B.pier(a+L*.5, B.depth)
            if k == 'steel': B.girders(1.9, 4)
            if k == 'curved': B.girders(1.5, 4); [B.pier(a+L*f, B.depth, kind='tee', t=1.7) for f in (.34, .68)]
            B.joints(); B.rail()
        if k != 'stone': [B.abutment(x, sg, B.depth) for x, sg in ((a, 1), (b, -1))]
        else: [B.abutment(x, sg, 1.2, seat=1.5, mat='granite_rough', **GRA) for x, sg in ((a, 1), (b, -1))]
        m = Mesh(); lay(B.q, m); out('bridge_%d' % (i+1), m, [])
main() if __name__ == '__main__' else None
