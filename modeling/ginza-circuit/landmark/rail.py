"""Railway viaducts beside and across the course, with trains"""
import railkit as R
from railkit import *
from trains import *
W = sys.argv[1:] or ['lane', 'kaji', 'harumi', 'trains']; STEEL2 = (.42, .45, .46)
WEST = [(-24.1, 437.), (-37.8, 398.), (-50.2, 371.2), (-65.4, 342.3), (-84.8, 313.2), (-97.1, 296.3), (-108.6, 282.8), (-135.1, 255.6), (-150.2, 242.)]
FILL = 'bar shutter bar glass storage bar passage bar shutter glass bar brick storage bar glass shutter bar storage bar glass brick bar shutter bar glass bar'.split()
def frames(pts, m, L, fills, zd=9.73, h=2.0, wallh=1.9, tint=(.85, .84, .82)):
    """concrete frames of the high-speed line: columns, beam with haunches, noise wall between steel posts"""
    P = Path(pts, smooth=40); k = dict(tint=tint); C = 'concrete_board'
    for i in range(len(P.l)):
        a, b = P.U[i], P.U[i+1]; q = Mesh(); g = ground((P.p[i:i+2].mean(0)-P.nin[i]*.8))[0]; zb = zd-1.5; hw = .45; x0, x1 = a+hw, b-hw
        for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], div(g-.2, zb, 1.5), C, **k)
        for u, s in ((x0, 1), (x1, -1)): r = [(u, 0, g-.2), (u, 1.1, g-.2), (u, 1.1, zb), (u, 0, zb)]; q.quad('solid', r if s > 0 else r[::-1], C, **k)
        from shapely.geometry import Polygon
        front(q, Polygon([(a, zb), (x0, zb-.75), (x0+1.2, zb), (x1-1.2, zb), (x1, zb-.75), (b, zb), (b, zd+.1), (a, zd+.1)]), C, **k)
        for r in ([(x0, 0, zb-.75), (x0, 1.1, zb-.75), (x0+1.2, 1.1, zb), (x0+1.2, 0, zb)], [(x0+1.2, 0, zb), (x0+1.2, 1.1, zb), (x1-1.2, 1.1, zb), (x1-1.2, 0, zb)], [(x1-1.2, 0, zb), (x1-1.2, 1.1, zb), (x1, 1.1, zb-.75), (x1, 0, zb-.75)]): q.quad('solid', r, C, **k)
        sweep(q, [(0, zd+.1), (.35, zd+.14), (.35, zd+.34), (.1, zd+.36), (.1, zd+.9), (-.1, zd+.9)], [a, (a+b)/2, b], 'concrete', caps=False, **CON); n = max(1, int(round((b-a)/2)))
        for j in range(n):
            u0, u1 = a+(b-a)*j/n, a+(b-a)*(j+1)/n; bar(q, u0-.06, u0+.06, -.12, .06, zd+.5, zd+.9+wallh, 'galvanized', 'Y', **GAL); q.quad('solid', [(u0+.06, -.02, zd+.9), (u1-.06, -.02, zd+.9), (u1-.06, -.02, zd+.88+wallh), (u0+.06, -.02, zd+.88+wallh)], 'metal_panel', tint=(.7, .72, .72))
        tube(q, [(a+.45, -.3, zd+.1), (a+.45, -.09, zd-.4), (a+.45, -.09, g+.1)], .06, 'plastic', n=6, tint=(.6, .6, .56))
        for z in (-.55, -.68): tube(q, [(a, -.06, zd+z), (b, -.06, zd+z)], .035, 'metal_dark', n=5, ends=False, **DK)
        f = fills[i % len(fills)]; y = 1.05; T = [(.7, .7, .66), (.5, .55, .55)][i % 2]
        if f == 'shutter':
            w = (x1-x0)/2
            for j in range(2): q.quad('solid', [(x0+j*w+.1, y-.1, g), (x0+(j+1)*w-.1, y-.1, g), (x0+(j+1)*w-.1, y-.1, g+2.9), (x0+j*w+.1, y-.1, g+2.9)], 'corrugated', uv=[(0, 0), (0, w), (2.9, w), (2.9, 0)], tint=T)
            grid(q, div(x0, x1, 2.5), [g+2.9, g+3.3, zb], 'concrete_panel', y-.12, **k); grid(q, [x0, x0+.1], [g-.2, g+2.9], 'concrete', y-.12, **k); grid(q, [x1-.1, x1], [g-.2, g+2.9], 'concrete', y-.12, **k)
        elif f == 'fence':
            for u in div(x0, x1, .16): tube(q, [(u, y, g), (u, y, g+2.3)], .011, 'galvanized', n=3, ends=False, **GAL)
            for z in (.15, 1.2, 2.3): tube(q, [(x0, y, g+z), (x1, y, g+z)], .02, 'galvanized', n=4, ends=False, **GAL)
            grid(q, div(x0, x1, 3), div(g-.2, zb, 3), 'concrete', 7., tint=(.5, .5, .5)); [q.quad('solid', r, 'concrete', tint=(.5, .5, .5)) for r in ([(x0, 1.1, zb), (x0, 7, zb), (x1, 7, zb), (x1, 1.1, zb)], [(x0, 1.1, g), (x0, 7, g), (x0, 7, zb), (x0, 1.1, zb)], [(x1, 7, g), (x1, 1.1, g), (x1, 1.1, zb), (x1, 7, zb)])]
        else: grid(q, div(x0, x1, 2.5), div(g-.2, zb, 1.6), 'concrete_panel', y-.12, **k); q.quad('solid', [((x0+x1)/2-.45, y-.13, g), ((x0+x1)/2+.45, y-.13, g), ((x0+x1)/2+.45, y-.13, g+2.05), ((x0+x1)/2-.45, y-.13, g+2.05)], 'steel_paint', tint=(.3, .38, .4))
        x = (x0+x1)/2; bar(q, x-.5, x+.5, y-.24, y-.13, g+3.35, g+3.45, 'plastic', '', tint=(.7, .7, .7)); q.quad('solid', [(x-.48, y-.15, g+3.345), (x+.48, y-.15, g+3.345), (x+.48, y-.23, g+3.345), (x-.48, y-.23, g+3.345)], 'plastic', tint=(.92, 1, .95), glow=14.); p, o, nn, t = P.at([x]); L.append(lamp([*(p[0]+nn[0]*(y-.4)), g+3.2], (.92, 1, .95), 60, .3, 'tube')); bend(q, P, m)
def lift(p, z): return [(*x, z) for x in p]
E_AST = [(-17.8, 378.7), (2.6, 426.3), (4.4, 428.1)]
def off(p, q, d):
    """point on the line p q that lies at offset d from the course"""
    p, q = A(*p), A(*q); t = np.linspace(-1.2, 2.2, 2000); x = p+(q-p)*t[:, None]; S_, D_ = course.sd(x); i = np.abs(D_-d)+.0*t; return x[i.argmin()]
def clear(m, name):
    """nothing low inside the barriers"""
    for b, B in m.arrays().items():
        p = B['pos']; s, d = course.sd(p); i = np.clip(s, 0, course.N-1).astype(int); bad = (d < course.barL[i]) & (d > -course.barR[i]) & (p[:, 2]-course.z[i] < 4.6) & (p[:, 2]-course.z[i] > -1); print('  inside the barriers below 4.6 m:', name, b, int(bad.sum()), (s[bad][:4].round(), d[bad][:4].round(1), p[bad][:4, 2].round(1)) if bad.any() else '')
# street under the viaduct at the end of the lane
p = A(-150.2, 242.); q = A(-210.5, 195.1); e = (q-p)/np.linalg.norm(q-p); u = np.arange(-12, 60, .5); xy = p+e*u[:, None]; k = surface(xy+A(-e[1], e[0])*3.); road = u[k == 1]; print('street at', road.min() if len(road) else None, road.max() if len(road) else None)
S0, S1 = p+e*(road.min()-1.8), p+e*(road.max()+1.8)
if 'lane' in W:
    m, L = Mesh(), []; pts = spline(WEST[:-1]+[tuple(S0)], 9.3); a = Arcade(pts, m, L); print('lane bays', a.n)
    for i in range(a.n): a.bay(i, FILL[i % len(FILL)], i)
    end = p+e*(road.max()+1.8+28.); b = Arcade(spline([S1, end], 9.3), m, L); [b.bay(i, ['bar', 'shutter', 'glass'][i], i+3) for i in range(b.n)]
    n = -A(e[1], -e[0])*0+A(-e[1], e[0]); n = n if (n@(A(-80, 260)-p)) > 0 else -n; F0, F1 = S0+n*24, S1+n*24; bridge(m, L, S0, S1, F0, F1, 7.6, 9.73, 10, [], lamps=3)
    abutment(m, L, S0, S0+n*24, 7.6); abutment(m, L, S1+n*24, S1, 7.6)
    ends = spline(WEST, 45.); zr = 10.2
    for i in range(len(pts)):
        if i % 5 == 3: c = pts[i]; t = a.P.t[min(i, len(a.P.t)-1)]; nn = A(-t[1], t[0]); portal(m, c+nn*.55, c+nn*22, 9.73)
    P_ = Path(pts, smooth=40); 
    for o in (3.4, 7.4): wires(m, np.array([(P_.p[i]+P_.m[i]*o) for i in range(3, len(pts), 5)]), zr)
    signal(m, pts[14]+P_.m[14]*1.1, 9.9, -P_.t[14]); signal(m, pts[4]+P_.m[4]*1.1, 9.9, -P_.t[4], 1); clear(m, 'lane'); out('rail_lane', m, L)
if 'kaji' in W:
    m, L = Mesh(), []; W0, E0, W1, E1 = (-24.1, 437.), (4.4, 428.1), (-12.7, 476.5), (20.7, 464.9)
    bridge(m, L, W0, W1, E0, E1, 8.1, 9.73, 13, [.17, .72], lamps=4); abutment(m, L, E0, W0, 8.1); abutment(m, L, W1, E1, 8.1)
    a = Arcade(spline([(-1., 515.), W1], 9.5), m, L); [a.bay(i, ['shutter', 'bar', 'storage', 'glass'][i % 4], i+2) for i in range(a.n)]
    a = Arcade(spline(E_AST[::-1][::-1], 9.5), m, L); [a.bay(i, ['shutter', 'storage', 'brick', 'shutter', 'bar'][i % 5], i+4) for i in range(a.n)]
    qq = Mesh(); PP = Path([E1, (31., 489.)]); wall(qq, 0, PP.len, 2.6, 10.7, [], 'brick_red', du=2.5, dz=2, tint=(1, 1, 1)); bend(qq, PP, m)
    w0, e0, w1, e1 = (20.4, 429.2), (30.8, 425.7), (38.8, 458.5), (49.2, 454.8)                    # high-speed line
    bridge(m, L, w0, w1, e0, e1, 7.95, 9.73, 5, [.1, .9], colour=STEEL2, lamps=2); abutment(m, L, e0, w0, 7.95, mat='concrete_board', k=CON); abutment(m, L, w1, e1, 7.95, mat='concrete_board', k=CON)
    frames(spline([w0, (-7., 385.4)], 7.4), m, L, ['shutter', 'fence', 'door']); frames(spline([(-3., 371.5), e0], 7.4), m, L, ['door', 'shutter', 'fence']); frames(spline([e1, (66., 481.)], 7.8), m, L, ['shutter', 'fence']); frames(spline([(56., 486.), w1], 7.8), m, L, ['door', 'shutter'])
    for f in (0., ): portal(m, A(*W0)*.55+A(*W1)*.45, A(*E0)*.55+A(*E1)*.45, 9.9); portal(m, A(*w0)*.02+A(*w1)*.98, A(*e0)*.02+A(*e1)*.98, 9.9, 6.9)
    portal(m, A(-7, 385.4), A(-3, 371.5)*.0+A(3, 381.), 9.9, 6.9)
    wm = lambda f: [tuple(A(*a_)*(1-f)+A(*b_)*f) for a_, b_ in (((-7, 385.4), (3, 381.)), (w1, e1), ((56, 486), (66, 481)))]; [wires(m, np.array(wm(f)), 10.2) for f in (.28, .72)]
    signal(m, A(*W0)*.7+A(*W1)*.3+A(1.5, -.4), 9.9, A(-.3, -1)); clear(m, 'kaji'); out('rail_kaji', m, L)
if 'harumi' in W:
    m, L = Mesh(), []; w, e_ = ((-385., 18.4), (-355., 48.)), ((-355.6, -4.6), (-331., 21.)); W0, W1, E0, E1 = off(*w, -15.5), off(*w, 16.), off(*e_, -15.5), off(*e_, 16.); print('harumi', W0, W1, E0, E1)
    best = lambda lo, hi: next(b for b in (np.linspace(lo, hi, 60)) if (lambda S_, D_: (np.abs(D_)-np.where(D_ > 0, course.barL[np.clip(S_, 0, course.N-1).astype(int)], course.barR[np.clip(S_, 0, course.N-1).astype(int)])).min() > .75)(*course.sd(np.linspace((W0*(1-b)+W1*b)*1.02-.02*(E0*(1-b)+E1*b), (E0*(1-b)+E1*b)*1.02-.02*(W0*(1-b)+W1*b), 30))))
    b0, b1 = best(.45, 0.), best(.55, 1.); print('columns at', b0, b1); bridge(m, L, W0, W1, E0, E1, 7.75, 9.73, 13, [b0, b1], lamps=4); abutment(m, L, E0, W0, 7.75); abutment(m, L, W1, E1, 7.75); d = (A(-420.8, -23.6)-A(-385.2, 19.2)); d /= np.linalg.norm(d); a = Arcade(spline([W0, W0+d*28.], 9.3), m, L); [a.bay(i, ['bar', 'glass', 'shutter'][i], i+1) for i in range(a.n)]
    a = Arcade(spline([W1+A(.7, .71)*38., W1], 9.4), m, L); [a.bay(i, ['shutter', 'bar', 'storage', 'bar'][i], i+5) for i in range(a.n)]
    a = Arcade(spline([E0+A(-.68, -.735)*28, E0], 9.3), m, L); [a.bay(i, ['shutter', 'storage', 'bar'][i], i+6) for i in range(a.n)]
    a = Arcade(spline([E1, E1+A(.72, .69)*38.], 9.4), m, L); [a.bay(i, ['glass', 'bar', 'shutter', 'bar'][i], i+2) for i in range(a.n)]
    portal(m, W0*.95+W1*.05, E0*.95+E1*.05, 9.9); portal(m, W1+A(.7, .71)*20, E1+A(.7, .71)*20, 9.9); [wires(m, np.array([W0*(1-f)+E0*f, (W1*(1-f)+E1*f)+A(.7, .71)*20]), 10.2) for f in (.1, .22, .5)]
    signal(m, W0*.2+W1*.8+A(.7, -.7), 9.9, A(-.7, -.7), 0); clear(m, 'harumi'); out('rail_harumi', m, L)
if 'trains' in W:
    m, L = Mesh(), []; P_ = Path(spline([(-6.2, 499.), (-12.7, 476.5)]+WEST[:-1], 6.), smooth=60); line = P_.p+P_.m*3.5; cars = [(commuter(1 if i == 0 else -1 if i == 5 else 0, i % 3 == 1), 19.6) for i in range(6)]
    for M in train(m, line, 10.2, cars, .5, 4.): [L.append(lamp((M@A(x, s*2.0, 2.4, 1))[:3], (1, .95, .85), 25, .5, 'spill')) for x in (-6, 0, 6) for s in (-1, 1)]
    d = A(38.8, 458.5)-A(-7., 385.4); d /= np.linalg.norm(d); c = (A(20.4, 429.2)*.72+A(30.8, 425.7)*.28); l2 = np.array([c+d*62, c+d*20, c-d*40, c-d*120]); cars = [(fast('nose'), 25.), (fast('mid', True), 25.), (fast('mid'), 25.)]
    for M in train(m, l2, 10.2, cars, .15, 27.): [L.append(lamp((M@A(x, s*2.2, 2.2, 1))[:3], (1, .88, .7), 14, .5, 'spill')) for x in (-7, 0) for s in (-1, 1)]
    clear(m, 'trains'); out('trains', m, L)
