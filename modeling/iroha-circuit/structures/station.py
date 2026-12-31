"""Akechidaira: car park on the flat spur outside the hairpin at s 7150, rest house, ropeway station with a cabin at the platform, ropes over the road up to the lookout. World directions: x east, y north."""
from houses import *; from town import lamps
X0, X1, Y0, Y1, ZP = 277., 333.5, -33., 2., 1273.52                                   # car park
STW = dict(tint=(.84, .82, .76)); COP = dict(tint=(.72, .7, .64)); BRO = dict(tint=(.27, .13, .085)); KEEP = []
def fence(q, a, b, z):
    """railing of brown pipes from a to b"""
    a, b = A(*a), A(*b); l = np.linalg.norm(b-a); n = max(1, round(l/2.)); [tube(q, [(*a, z+u), (*b, z+u)], r, 'steel_paint', n=5, **BRO) for u, r in ((1.02, .04), (.72, .024), (.44, .024), (.16, .024))]
    for i in range(n+1): p = a+(b-a)*i/n; q.box((p[0]-.035, p[1]-.035, z-.1), (p[0]+.035, p[1]+.035, z+1.05), 'steel_paint', skip='z', **BRO)
def retain(q, a, b, z, rail=True, mat='stone_wall', cop=.2):
    """wall from a to b (outside on the right), top at z, down into the ground"""
    a, b = A(*a), A(*b); l = np.linalg.norm(b-a); t = (b-a)/l; o = A(t[1], -t[0]); n = max(1, round(l/2.6)); P = a+(b-a)*np.linspace(0, 1, n+1)[:, None]; lo = np.minimum(np.min([ground(P+o*x) for x in (0, 1.2, 2.6)], 0)-1., z-.6); U = np.linspace(0, l, n+1); k = max(1, int(np.ceil((z-lo.min())/2.4)))
    for i in range(n):
        for j in range(k): f = lambda c, e: (*P[c], lo[c]+(z-lo[c])*e/k); p = [f(i, j), f(i+1, j), f(i+1, j+1), f(i, j+1)]; q.quad('solid', p, mat, uv=[(U[i], p[0][2]-z), (U[i+1], p[1][2]-z), (U[i+1], p[2][2]-z), (U[i], p[3][2]-z)], **STW)
    c = [(.08, z-.08), (.08, z+cop), (-.32, z+cop), (-.32, z-.1)]
    for (o0, z0), (o1, z1) in zip(c, c[1:]): [q.quad('solid', [(*(P[i]+o*o0), z0), (*(P[i+1]+o*o0), z0), (*(P[i+1]+o*o1), z1), (*(P[i]+o*o1), z1)], 'concrete', **COP) for i in range(n)]
    if rail: fence(q, a-o*.12+t*.15, b-o*.12-t*.15, z+cop)
def carpark(q):
    X, Y = div(X0, X1, 4.), div(Y0, Y1, 4.); [q.quad('solid', [(a, c, ZP), (b, c, ZP), (b, e, ZP), (a, e, ZP)], 'asphalt_old') for a, b in zip(X, X[1:]) for c, e in zip(Y, Y[1:])]
    retain(q, (X0, Y0), (X1, Y0), ZP); retain(q, (X1, Y0), (X1, Y1), ZP); retain(q, (X1, Y1), (311., Y1), ZP); retain(q, (282., Y1), (X0, Y1), ZP, rail=False); retain(q, (X0, Y1), (X0, -9.), ZP, rail=False, mat='concrete'); retain(q, (X0, -26.), (X0, Y0), ZP, rail=False, mat='concrete')
    ent = Mesh(); S = np.linspace(7142.5, 7156.5, 8); w = np.array([ZP-C.at('z', s) for s in S]); xs = [max(6.3, float((X0+.4-W(s, 0, 0)[0])/max(-np.ravel(C.at('n', s))[0], .6))) for s in S]; ribbon(ent, S, [(-np.array(xs), w), (-np.array(xs)*.5-3., w*.5+.0), (-6.*np.ones(8), 0*w-.02)], 'asphalt_old'); ribbon(ent, S, [(-6.*np.ones(8), 0*w-.02), (-6.*np.ones(8), 0*w-.6)], 'concrete', **COP); [ent.quad('solid', ([(s, -xs[k], -.6), (s, -6., -.6), (s, -6., -.02), (s, -xs[k], w[k])])[::e], 'concrete', **COP) for s, k, e in ((S[0], 0, -1), (S[-1], -1, 1))]; lay(ent, q)
    lines = [(x, Y0+.9, 5.) for x in np.arange(X0+3, X1-16, 2.7)]+[(x, -17.5, 5.) for x in np.arange(X0+8, X1-17, 2.7)]
    for x, y, l in lines: q.quad('solid', [(x, y, ZP+.008), (x+.12, y, ZP+.008), (x+.12, y+l, ZP+.008), (x, y+l, ZP+.008)], 'line_white', tint=(.78, .78, .76))
    for x, y, l in lines[:14]: [q.box((x+a, y+.35, ZP-.02), (x+a+.6, y+.5, ZP+.12), 'concrete', skip='z', **COP) for a in (.5, 1.65)]
    # walk in front of the rest house
    q.box((282.4, -11.9, ZP-.1), (311., -8.9, ZP+.13), 'concrete', skip='zZY', **COP); [q.quad('solid', [(a, -11.9, ZP+.13), (b, -11.9, ZP+.13), (b, -8.9, ZP+.13), (a, -8.9, ZP+.13)], 'paving_tile', tint=(.8, .74, .66)) for a, b in zip(div(282.4, 311., 3.)[:-1], div(282.4, 311., 3.)[1:])]
def resthouse(q, L, w=25., d=11.):
    """drive-in of the sixties: concrete frame, long windows, red sheet roof with deep eaves; terrace over the valley"""
    H = 6.9; f = [(1.2, 5.1, 0, 2.7, lambda m: shutter(m, 1.2, 5.1, 0, 2.7, .25, GRN, 'shopfit', sign('notice_iroha', 'shopfit')[0])), (5.725, 11.4, .0, 2.7, lambda m: window(m, 5.725, 11.4, 0, 2.7, .25, 'metal_panel', nx=6, nz=1, room='room:patisserie', light=(1, .85, .6), glow=1.7, k=ALU)), (12.2, 15.4, 0, 2.7, lambda m: sliding(m, 12.2, 15.4, 0, 2.7, .25, n=4, room='lobby', glow=2., k=WOOD, lat=3, low=.2)), (16.2, 19.9, .8, 2.7, lambda m: window(m, 16.2, 19.9, .8, 2.7, .25, 'metal_panel', nx=4, nz=1, room='room:restaurant', light=(1, .85, .6), glow=1.5, k=ALU)), (20.6, 23.8, 0, 2.7, lambda m: shutter(m, 20.6, 23.8, 0, 2.7, .25, GREY))]
    up = [(x, x1, 4.2, 6.1, lambda m, x=x, x1=x1, i=i: window(m, x, x1, 4.2, 6.1, .2, 'metal_panel', nx=4, nz=1, room='room:'+['restaurant', 'tatami', 'office_dark', 'restaurant', 'storage'][i], light=(1, .84, .58), glow=[1.2, 1.4, .03, .9, .03][i], k=ALU)) for i, (x, x1) in enumerate(((1., 4.7), (6.3, 11.1), (12.4, 15.2), (16.4, 19.6), (20.8, 24.)))]
    bk = [(x, x+4.3, z, z+2., lambda m, x=x, z=z: window(m, x, x+4.3, z, z+2., .2, 'metal_panel', nx=4, nz=1, room='room:restaurant', light=(1, .84, .58), glow=.5, k=ALU)) for x in np.linspace(.8, 19.9, 5) for z in (.7, 4.1)]; sd = [(2., 4.2, 4.2, 6., lambda m: sash(m, 2., 4.2, 4.2, 6., .14)), (6.5, 8.5, 1., 2.4, lambda m: sash(m, 6.5, 8.5, 1., 2.4, .14, 'restaurant', 1.))]
    body(q, w, d, H, 'plaster', dict(f=f+up, b=bk, l=sd, r=sd), CREAM); [bar(q, x-.17, x+.17, -.12, 0, 0, H, 'concrete', 'YzZ', tint=(.7, .68, .62)) for x in (.17, 5.5, 11.8, 15.8, 20.2, w-.17)]; bar(q, 0, w, -.14, 0, 3.05, 3.4, 'concrete', 'Y', tint=(.7, .68, .62)); gable(q, w, d, H, 1.9, eave=1.5, side=1.1, mat='corrugated', wall_='plaster', wk=CREAM, tint=(.5, .13, .085))
    slab4(q, [(5.4, -2.4, 2.86), (20.4, -2.4, 2.86), (20.4, 0, 3.05), (5.4, 0, 3.05)], .12, 'corrugated', edge='metal_panel', ek=dict(tint=(.6, .16, .1)), tint=(.5, .13, .085)); [tube(q, [(x, -2.2, 0), (x, -2.2, 2.78)], .06, 'steel_paint', n=8, ends=False, tint=(.75, .73, .66)) for x in (5.8, 10.6, 15.4, 20.)]; fascia(q, 8.8, 3.06, 7.8, 1.04, 'fascia_yonjuhachi', -2.3, .08); [beam(q, (x, -2.2, 3.9), (x, -.1, 4.6), .05, .05, 'galvanized') for x in (9.4, 16.)]
    [lampion(q, x, -1.9, 2.3, L) for x in (11.7, 16.0)]; cloth(q, 12.5, 15.1, 1.95, 2.65, .12, 'noren_chaya', 'rest'); L += [('p', (x, -1.3, 2.6), NEUTRAL, 60, .2) for x in (8.6, 18.2)]; m_ = Mesh(); [aircon(m_, x, .1) for x in (.8, 4.6, 5.6)]; [aircon(m_, x, 3.7) for x in (4.6,)]; gas(m_, 9.); gas(m_, 9.9); q.join(m_, ROT['l'](w, d)); [pipe(q, x, 0, H-.3) for x in (.42, w-.42)]
    lathe(q, [(.18, 0), (.18, 1.3), (.26, 1.32), (.26, 1.42), (.05, 1.6)], (4., 7.5, H+.9), 'metal_panel', n=10, tint=(.5, .5, .48))
def cabin(q, M, k):
    """cable car for about twenty people: rounded box, windows all round, hanger with carriage. Origin = top of the carriage on the track rope, x along the rope"""
    c = Mesh(); W2, L2 = 1.05, 1.5; z0, z1 = -5.3, -3.1; pr = [(0, z0-.12, .82), (1, z0, .95), (2, z0+.75, 1.), (3, z0+.82, 1.), (4, z1-.45, .98), (5, z1-.12, .93), (6, z1, .8)]; n = 8
    def ringp(s): t = np.linspace(0, 2*np.pi, 33)[:-1]+np.pi/32; e = .32; return [(s*L2*np.sign(np.cos(a))*abs(np.cos(a))**e, s*W2*np.sign(np.sin(a))*abs(np.sin(a))**e) for a in t]
    for i in range(6):
        a, b = ringp(pr[i][2]), ringp(pr[i+1][2]); za, zb = pr[i][1], pr[i+1][1]; mt, kk = ('plastic', dict(tint=(.1, .16, .2))) if i == 3 else ('steel_paint', [k, k, dict(tint=(.85, .84, .8)), 0, dict(tint=(.85, .84, .8)), k][i])
        for j in range(32): p, r = a[j], a[(j+1) % 32]; p1, r1 = b[j], b[(j+1) % 32]; u = lambda v: A(v[0]/L2**2, v[1]/W2**2, .05); c.quad('solid', [(*p, za), (*r, za), (*r1, zb), (*p1, zb)], mt, nrm=[u(v)/np.linalg.norm(u(v)) for v in (p, r, r1, p1)], **kk)
    for z, s, sg in ((z0-.12, .82, -1), (z1, .8, 1)): p = [(*v, z) for v in ringp(s)][::sg]; c.add('solid', p, [(0, i, i+1) for i in range(1, 31)], np.zeros((32, 2)), 'steel_paint', nrm=(0, 0, sg), **k)
    for x in (-.95, -.32, .32, .95): [c.box((x-.025, y-.012, z0+.8), (x+.025, y+.012, z1-.43), 'metal_panel', tint=(.8, .8, .78)) for y in (-W2*.985, W2*.985)]
    for x in (-L2*.985, L2*.985): c.box((x-.012, -.03, z0+.8), (x+.012, .03, z1-.43), 'metal_panel', tint=(.8, .8, .78))
    beam(c, (0, .0, z1-.05), (0, .35, z1+.7), .16, .1, 'steel_paint', tint=(.4, .42, .42)); beam(c, (0, .35, z1+.65), (0, .35, -.5), .16, .1, 'steel_paint', up=(1, 0, 0), tint=(.4, .42, .42)); beam(c, (0, .38, -.55), (0, -.02, -.3), .16, .12, 'steel_paint', tint=(.4, .42, .42)); c.box((-1.25, -.1, -.38), (1.25, .1, -.14), 'steel_paint', tint=(.5, .1, .06)); [lathe(c, [(0, -.05), (.13, -.05), (.13, .05), (0, .05)], (0, 0, 0), 'metal_dark', n=9, M=A([1, 0, 0, x], [0, 0, 1, 0], [0, -1, 0, -.11], [0, 0, 0, 1])) for x in np.linspace(-1.1, 1.1, 6)]
    q.join(c, M)
def ropes(m, a, b, sag=.03):
    n = 14; t = np.linspace(0, 1, n+1); l = np.linalg.norm(b-a); P = a+(b-a)*t[:, None]; P[:, 2] -= 4*l*sag*t*(1-t); return P
def station(q, L, w=11., d=17.):
    """ropeway building: hall below, open platform with the wheels above. Local y = away from the road, ropes leave towards -x (up the course)"""
    H = 4.; T = 9.6; k = dict(tint=(.72, .7, .64)); f = [(1., 4., 0, 2.6, lambda m: window(m, 1., 4., 0, 2.6, .25, 'metal_panel', nx=4, nz=1, room='room:lobby', glow=1.8, light=(1, .9, .7), k=ALU)), (5., 10., .9, 2.6, lambda m: window(m, 5., 10., .9, 2.6, .25, 'metal_panel', nx=5, nz=1, room='room:office_b', glow=.9, k=ALU))]; bk = [(x, x+3.5, 1., 2.8, lambda m, x=x: sash(m, x, x+3.5, 1., 2.8, .2, 'office_dark', .03)) for x in (1., 6.)]
    body(q, w, d, H, 'concrete_board', dict(f=f, b=bk, l=[(1.2, 3., 1., 2.6, lambda m: sash(m, 1.2, 3., 1., 2.6, .2)), (8.2, 11., 1.05, 2.2, lambda m: window(m, 8.2, 11., 1.05, 2.2, .2, 'metal_panel', nx=3, nz=1, room='room:office_b', glow=2.2, light=(1, .88, .68), k=ALU)), (12.2, 15.6, 0, 2.6, lambda m: sliding(m, 12.2, 15.6, 0, 2.6, .25, n=4, room='lobby', glow=2.2, k=ALU))], r=[(5, 7, 1., 2.6, lambda m: sash(m, 5, 7, 1., 2.6, .2))]), k)
    X, Y = div(0, w, 2.8), div(0, d, 2.9); [q.quad('solid', [(a, c, H+.06), (b, c, H+.06), (b, e, H+.06), (a, e, H+.06)], 'concrete', tint=(.6, .58, .52)) for a, b in zip(X, X[1:]) for c, e in zip(Y, Y[1:])]
    # upper hall: three walls, open towards the ropes (x = 0)
    g = Mesh(); hs = [(1., 4.4, 5.2, 7.6), (6.2, 9.8, 5.2, 7.6)]; wall(g, 0, w, H, T, hs, 'metal_panel', du=2.8, dz=2.8, depth=.15, tint=(.84, .82, .74)); [sash(g, *h, .15, 'office_dark', .05) for h in hs]; q.join(g)
    for f_, W_ in (('b', w), ('r', d)):                                                # south and east: open above the breast wall, only posts and a rail, the morning shines through
        g = Mesh(); hs = [(x, min(x+3.9, W_-.5), 5.3, 8.7) for x in np.arange(.5, W_-1.5, 4.1)]; wall(g, 0, W_, H, T, hs, 'metal_panel', du=2.9, dz=2.8, depth=.3, tint=(.84, .82, .74)); [bar(g, x0, x1, .1, .16, z, z+.05, 'steel_paint', '', tint=(.75, .6, .08)) for x0, x1, *_ in hs for z in (5.6,)]; [bar(g, (x0+x1)/2-.04, (x0+x1)/2+.04, .1, .2, 5.3, 8.7, 'metal_panel', 'zZ', **ALU) for x0, x1, *_ in hs]; q.join(g, ROT[f_](w, d))
        g = Mesh(); wall(g, 0, W_, H, T, [(W_-h[1], W_-h[0], *h[2:]) for h in hs], 'concrete', du=2.9, dz=2.8, depth=.0, tint=(.6, .59, .54)); q.join(g, ROT[f_](w, d) @ A([-1, 0, 0, W_], [0, -1, 0, .3], [0, 0, 1, 0], [0, 0, 0, 1]))
    g = Mesh(); wall(g, 0, w, H, T, [], 'concrete', du=2.9, dz=2.8, tint=(.6, .59, .54)); q.join(g, A([-1, 0, 0, w], [0, -1, 0, .3], [0, 0, 1, 0], [0, 0, 0, 1]))
    for y in (.15, d-.15): q.box((-.02, y-.15, H), (.3, y+.15, T), 'concrete', skip='zZ', **k)
    slab4(q, [(-3.4, d+.7, T+.75), (-3.4, -.7, T+.75), (w+.6, -.7, T+.05), (w+.6, d+.7, T+.05)], .22, 'corrugated', 'metal_panel', dict(tint=(.6, .6, .57)), 'metal_panel', dict(tint=(.12, .24, .4)), tint=(.16, .28, .42))
    for y, e in ((0, 1), (d, -1)): p = [(0, y, T), (w, y, T), (w, y, T+.0), (0, y, T+.55)]; p = p if e > 0 else p[::-1]; q.quad('solid', p, 'metal_panel', tint=(.84, .82, .74)); q.quad('solid', [(v[0], y+e*.02, v[2]) for v in p[::-1]], 'metal_panel', tint=(.5, .5, .47))
    for yc in (d/2-2.6, d/2+2.6):                                                    # wheels, frame, buffers of each lane
        lathe(q, [(.35, -.14), (1.05, -.14), (1.18, -.18), (1.1, 0), (1.18, .18), (1.05, .14), (.35, .14)], (6.6, yc, 8.2), 'steel_paint', n=22, M=A([1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]), tint=(.6, .48, .05)); beam(q, (1.2, yc, 9.0), (8.6, yc, 8.55), .3, .42, 'steel_paint', kind='I', tint=(.42, .43, .42)); beam(q, (7.6, yc, H), (7.6, yc, 8.4), .32, .32, 'steel_paint', up=(1, 0, 0), tint=(.42, .43, .42)); beam(q, (1.6, yc-1.9, 9.25), (1.6, yc+1.9, 9.25), .24, .34, 'steel_paint', tint=(.42, .43, .42))
    # platform in the lower half on both sides of a pit is only hinted at: edge with yellow line and rail
    q.box((.0, 0, H-.2), (.02, d, H+.08), 'concrete', skip='XyY', tint=(.75, .6, .08)); [tube(q, [(.18, a, H+z), (.18, b, H+z)], .03, 'steel_paint', n=6, tint=(.75, .6, .08)) for a, b in ((.4, d/2-4.2), (d/2-1., d/2+1.), (d/2+4.2, d-.4)) for z in (.55, 1.1)]
    uv, a, b = sign('place_akechidaira'); board(q, 1.6, 6.4, 7.8, 9.4, -.1, .1, 'iroha', uv, mat='metal_panel', tint=(.7, .7, .68)); L += [('p', (4., d/2, 9.0), COOL, 2500, .4), ('p', (2.5, -1., 2.7), NEUTRAL, 60, .2)]
    [aircon(q, x, .1) for x in (7.,)]; g = Mesh(); aircon(g, 9.5, .1); aircon(g, 10.6, .1); meter(g, 12., 1.6); q.join(g, ROT['r'](w, d)); pipe(q, w-.15, 0, T-.1); g, l_ = Mesh(), []; counter(g, l_); K = ROT['l'](w, d); q.join(g, K); L += [(a[0], tuple((K @ A(*a[1], 1))[:3]), *a[2:]) for a in l_]
def counter(q, L):
    """side of the ropeway hall towards the car park: name, ticket windows, doors under a canopy, boards, bench, queue rails (x along the wall, y < 0 outside)"""
    slab4(q, [(7.6, -2.6, 2.98), (16.4, -2.6, 2.98), (16.4, 0, 3.1), (7.6, 0, 3.1)], .14, 'metal_panel', edge='metal_panel', ek=dict(tint=(.12, .24, .4)), tint=(.84, .82, .74)); [tube(q, [(x, -2.4, 0), (x, -2.4, 2.86)], .055, 'steel_paint', n=8, ends=False, tint=(.12, .24, .4)) for x in (7.9, 12., 16.1)]
    uv, a, b = sign('place_akechidaira'); board(q, 8.4, 12., 4.45, 5.55, -.14, .12, 'iroha', uv, mat='metal_panel', tint=(.84, .82, .74)); uv = sign('view_board', 'rest')[0]; board(q, 4., 6.9, 2.2, 3.29, -.08, .07, 'rest', uv, mat='metal_panel', tint=(.84, .82, .74))
    [board(q, x, x+w, z, z+h, -.05, .05, sh, sign(n, sh)[0], mat='metal_panel', tint=(.84, .82, .74)) for x, w, z, h, n, sh in ((3.5, 1.2, .7, 1.4, 'exhibition', 'ads'), (4.9, 1.2, .7, 1.4, 'theatre', 'ads'), (6.4, .9, .95, .9, 'notice_bear', 'rest'), (7.5, .5, 1.2, .7, 'plate_hours', 'shop'), (11.25, .6, 1.1, .8, 'menu_board', 'rest'), (15.8, .9, 1.1, .45, 'notice_winter', 'rest'))]
    q.box((8., -.42, .98), (11.2, 0, 1.03), 'metal_panel', skip='Y', tint=(.84, .82, .74)); [q.box((x, -.6, .36), (x+1.5, -.18, .42), 'wood', **WOOD2) for x in (3.6, 5.4)]; [q.box((x, -.55, 0), (x+.06, -.23, .36), 'steel_paint', skip='z', tint=(.12, .24, .4)) for x in (3.7, 4.94, 5.5, 6.74)]
    for y in (-1., -1.9): tube(q, [(8.3, y, 0), (8.3, y, .92), (11.1, y, .92), (11.1, y, 0)], .022, 'galvanized', n=5, ends=False)
    [q.quad('solid', [(x-.5, -1.1, 2.84), (x+.5, -1.1, 2.84), (x+.5, -1.24, 2.84), (x-.5, -1.24, 2.84)], 'plastic', tint=(1, .9, .75), glow=40.) for x in (9.6, 13.9)]; L += [('p', (x, -1.2, 2.6), NEUTRAL, 150, .3) for x in (9.6, 13.9)]
    [q.box((a, -.14, 3.94), (b, -.0, 4.2), 'metal_panel', skip='Y', tint=(.12, .24, .4)) for a, b in ((0, 8.5), (8.5, 17.))]
def block_at(m, L, M, w, dep, f):
    """house at the matrix M; all ground below its floor is closed by a concrete base"""
    q = Mesh(); l = []; f(q, l); g = min(float(ground([(M @ A(a, b, 0, 1))[:2]])[0])-M[2, 3] for a in np.linspace(-1, w+1, 6) for b in np.linspace(-.5, dep+1.5, 6)); Z = div(g-1., 0, 2.4)
    for a, b in zip(Z, Z[1:]):
        for F, W_ in (('f', w), ('r', dep), ('b', w), ('l', dep)): g_ = Mesh(); X = div(0, W_, 2.8); [g_.quad('solid', [(u, 0, a), (v, 0, a), (v, 0, b), (u, 0, b)], 'concrete_board', tint=(.66, .64, .58)) for u, v in zip(X, X[1:])]; q.join(g_, ROT[F](w, dep))
    m.join(q, M); L += lamps(l, M)
def mirror(t, w=11.):
    """same mesh seen in a mirror x -> w - x, lettering stays readable"""
    if 'sign' in t.b:
        for u in t.b['sign']['uv']: q = u.reshape(len(u)//4, 4, -1); q[:, :, 0] = q[:, :, 0].min(1)[:, None]+q[:, :, 0].max(1)[:, None]-q[:, :, 0]
    o = Mesh(); o.join(t, A([-1, 0, 0, w], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1])); return o
def wc(q, L, w=5.6, d=4.):
    """public toilet"""
    body(q, w, d, 2.7, 'plaster', dict(f=[(.6, 1.5, 0, 2.1, lambda m: m.quad('solid', [(.6, .1, 0), (1.5, .1, 0), (1.5, .1, 2.1), (.6, .1, 2.1)], 'steel_paint', tint=(.25, .35, .5))), (4.1, 5., 0, 2.1, lambda m: m.quad('solid', [(4.1, .1, 0), (5., .1, 0), (5., .1, 2.1), (4.1, .1, 2.1)], 'steel_paint', tint=(.6, .22, .2))), (2.1, 3.5, 1.5, 2.1, lambda m: sash(m, 2.1, 3.5, 1.5, 2.1, .1, 'office_dark', .05))]), GREY); gable(q, w, d, 2.7, 1.2, mat='corrugated', wall_='plaster', wk=GREY, tint=(.5, .13, .085)); board(q, 2.5, 3.1, .85, 1.45, -.03, .03, 'rest', sign('toilet', 'rest')[0], mat='metal_panel')
def main():
    m, L = Mesh(), []; carpark(m); w, d = 11., 17.
    block_at(m, L, move(284., -8.9, ZP+.13), 25., 11., resthouse); block_at(m, L, move(279.2, -3.6, ZP+.05), 5.6, 4., wc) if 0 else None
    M2 = np.diag([-1., -1., 1., 1.]); M2[:3, 3] = (333.4, -15.6, ZP+.05)              # front to the north, mouth to the west
    flip = lambda f: (lambda q, l: (lambda t, ll: (f(t, ll), q.join(mirror(t)), l.extend([(a[0], (w-a[1][0], a[1][1], a[1][2]), *a[2:]) for a in ll])))(Mesh(), [])); block_at(m, L, M2, w, d, flip(station))
    # line: both lanes to the best summit in the west
    c = A(333.4-w, -15.6-d/2); best = max(((float(ground([c+r*A(np.sin(a), np.cos(a))])[0])-abs(np.degrees(a)-268)*.8, r, a) for a in np.radians(np.arange(256, 281, 1.)) for r in np.arange(290., 365., 5.))); r_, a_ = best[1], best[2]; t = A(np.sin(a_), np.cos(a_)); n = A(-t[1], t[0]); top = c+t*r_; zt = float(ground([top])[0]); print('line', r_, round(np.degrees(a_)), 'top', top.round(1), round(zt, 1)); r = Mesh(); col = [dict(tint=(.72, .1, .045)), dict(tint=(.85, .55, .06))]
    for i, o in enumerate((-2.6, 2.6)):
        a = A(c[0]+1.2, c[1]+(-o if n[1] < 0 else o), ZP+9.35); b = A(*(top+n*o), zt+8.2); P = ropes(r, a, b); g = [float((P[k]-[0, 0, 7.5])[2]-ground([P[k, :2]])[0]) for k in range(1, 13)]; print('room under the cabin', min(g))
        for f, rr in (((0, 0, 0), .026), ((0, 0, -.55), .016)): tube(r, P+A(*f), rr, 'rubber', n=4, ends=False, tint=(.5, .5, .5))
        k, f = (0, .13) if i == 0 else (len(P)-2, .8); p = P[k]*(1-f)+P[k+1]*f; g = A(*t, 0); K = np.eye(4); K[:3, 0] = g; K[:3, 1] = np.cross((0, 0, 1), g); K[:3, 3] = p; cabin(r, K, col[i])
    # top station with the lookout on its roof
    q = Mesh(); body(q, 9., 9., 4.6, 'concrete_board', {}, dict(tint=(.7, .68, .62)), z0=-9.); q.quad('solid', [(-1, -1, 4.75), (10, -1, 4.75), (10, 10, 4.75), (-1, 10, 4.75)], 'concrete', tint=(.6, .58, .52)); q.box((-1, -1, 4.3), (10, 10, 4.75), 'concrete', skip='Z', tint=(.72, .7, .64)); [q.box((x-.12, y-.12, 4.6), (x+.12, y+.12, 9.4), 'steel_paint', skip='zZ', tint=(.42, .43, .42)) for x in (.4, 8.6) for y in (.4, 8.6)]; slab4(q, [(-1.6, -.6, 9.3), (9.6, -.6, 9.3), (9.6, 9.6, 9.8), (-1.6, 9.6, 9.8)], .2, 'corrugated', tint=(.16, .28, .42)); [fence(q, a, b, 4.75) for a, b in (((-.9, -.9), (9.9, -.9)), ((9.9, -.9), (9.9, 9.9)), ((9.9, 9.9), (-.9, 9.9)))]
    K = np.eye(4); K[:3, 0] = np.r_[t, 0]; K[:3, 1] = np.r_[n, 0]; K[:3, 3] = (*(top-n*4.5), zt-.2); r.join(q, K); m.join(r); out('station', m, L)
    box = lambda a, b, c_, d_: [[a, c_], [b, c_], [b, d_], [a, d_]]; json.dump([box(X0-6, X1+4, Y0-5, Y1+3), box(282, 312, -14, 6), [(top+t*u+n*v).tolist() for u, v in ((-14, -9), (12, -9), (12, 9), (-14, 9))]]+[[(c+t*u+n*v).tolist() for u, v in ((x, -5), (x+r_/6, -5), (x+r_/6, 5), (x, 5))] for x in ()], open(DIR+'/.keep_station', 'w'))
main() if __name__ == '__main__' else None
