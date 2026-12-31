"""Large things: grandstand, timing bridge, screens, timing tower, hospitality, trucks, scaffold with banner, containers"""
import numpy as np
from geo import *
from circuit import truss, mesh_cards
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
ROW, RISE, N0 = .78, .36, .60       # seat row depth, step, height of the first deck
def stand_module(seatcol, W=6., n=9, roof=False):
    """grandstand module 6 m wide, nine rows; front edge at x=0 looking to +x, body towards -x"""
    def f(g, lod):
        D = n*ROW+.9; s = 6 if not lod else 3; al = 'galvanized'; Y = np.linspace(-W/2, W/2, 4) if not lod else (-W/2, W/2)
        X = [-.15-i*(D-.3)/4 for i in range(5)]; top = lambda x: N0+max(0, (-x-.9)//ROW+1)*RISE if -x > .9 else N0
        for y in Y:         # frames
            for x in X: h = N0+max(0., min(n-1, (-x-.55)/ROW))*RISE-.08; g.tube([(x, y, .02), (x, y, h)], .024, al, s, caps=False); (g.rbox((x-.09, y-.09, 0), (x+.09, y+.09, .025), 'wood', .004, skip='z') if not lod else None)
            g.tube([(-.05, y, N0-.07), (-.9, y, N0-.07), (-D+.05, y, N0+(n-1)*RISE-.07)], .028, al, s, caps=False)
            for z in (.35, 1.75): 
                xe = [x for x in X if N0+max(0., min(n-1, (-x-.55)/ROW))*RISE > z+.1]
                if len(xe) > 1: g.tube([(xe[0], y, z), (xe[-1], y, z)], .02, al, s-1, caps=False)
            if not lod: [g.tube([(X[i], y, .1), (X[i+1], y, min(1.9, N0+(-X[i]-.55)/ROW*RISE))], .018, al, 4, caps=False) for i in (1, 2, 3)]
        for x in X[1:]:
            for z in ((.35, 1.75, 3.) if not lod else (1.75,)):
                if N0+(-x-.55)/ROW*RISE > z: g.tube([(x, -W/2, z), (x, W/2, z)], .02, al, s-1, caps=False)
        if not lod: [g.tube([(X[4], Y[i], .15+j*1.4), (X[4], Y[i+1], 1.55+j*1.4)], .018, al, 4, caps=False) for i in range(3) for j in range(2)]
        # decks: front walkway and rows
        g.rbox((-.9, -W/2, N0-.05), (0, W/2, N0), 'metal_perf', .004)
        for i in range(n):
            x1 = -.9-i*ROW; z = N0+i*RISE; g.rbox((x1-ROW, -W/2, z-.045), (x1, W/2, z), 'metal_perf', .003)
            if i: g.solidquad((x1+.0, -W/2, z-RISE+.02), (0, W, 0), (0, 0, RISE-.065), 'metal_panel', tint=(.7, .72, .74)); g.solidquad((x1-.006, W/2, z-RISE+.02), (0, -W, 0), (0, 0, RISE-.065), 'metal_panel', tint=(.5, .52, .54))
            # seats: folded shells, an aisle of 1.1 m at -y
            ys = np.arange(-W/2+1.35, W/2-.1, .49); xs = x1-.42
            if lod: a, b = ys[0]-.22, ys[-1]+.22; g.rbox((xs-.05, a, z+.40), (xs+.33, b, z+.45), 'plastic', .01, tint=seatcol); g.rbox((xs-.10, a, z+.45), (xs-.04, b, z+.80), 'plastic', .01, tint=seatcol); continue
            g.tube([(xs+.05, ys[0]-.2, z+.30), (xs+.05, ys[-1]+.2, z+.30)], .018, al, 4, caps=False)
            for k, y in enumerate(ys):
                pr = np.array([(.36, .40), (.34, .432), (.06, .405), (.0, .44), (-.05, .60), (-.085, .80)]); w = [.19, .205, .20, .20, .205, .16]; V = np.concatenate([[(xs+p[0], y-q, z+p[1]), (xs+p[0], y+q, z+p[1])] for p, q in zip(pr, w)]); d = np.gradient(pr, axis=0); nn = np.repeat(np.c_[d[:, 1], d[:, 0]*0, -d[:, 0]]/np.linalg.norm(d, axis=1)[:, None], 2, 0); F = [t for j in range(5) for t in ((2*j, 2*j+1, 2*j+3), (2*j, 2*j+3, 2*j+2))]; U = np.c_[V[:, 1], np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))], 2)]
                g.add('solid', V, F, U, 'plastic', nrm=nn, tint=seatcol); B = [(a, c, b) for a, b, c in F[4:]]; g.add('solid', V-nn*.0015, B, U, 'plastic', nrm=-nn, tint=tuple(np.array(seatcol)*.8))
            if i < n-1: g.rbox((x1-.02, -W/2+.12, z), (x1+.28, -W/2+1.0, z+RISE/2), 'metal_perf', .004, skip='z') if i else None
        # front rail with sponsor cloth, back rail
        for y in Y: g.tube([(-.04, y, N0-.05), (-.04, y, N0+1.05)], .02, al, s-1); g.tube([(-D+.08, y, N0+(n-1)*RISE), (-D+.08, y, N0+(n-1)*RISE+1.15)], .02, al, s-1)
        for z in (.1, 1.05): g.tube([(-.04, -W/2, N0+z), (-.04, W/2, N0+z)], .02, al, s-1, caps=False); g.tube([(-D+.08, -W/2, N0+(n-1)*RISE+z), (-D+.08, W/2, N0+(n-1)*RISE+z)], .02, al, s-1, caps=False)
        for z in ((.35, .6, .83) if not lod else ()): g.tube([(-D+.08, -W/2, N0+(n-1)*RISE+z), (-D+.08, W/2, N0+(n-1)*RISE+z)], .012, al, 4, caps=False)
        g.rbox((-.018, -W/2, .06), (-.004, W/2, N0+.98), 'tarp', .003, tint=(.045, .05, .06)); g.face((-.0030, -W/2+.05, .28), (0, W-.10, 0), (0, 0, 1.0 if 0 else (W-.1)/4*.72), 'race', seat_ad[seatcol], uv=item('race', seat_ad[seatcol])['uv'])
        g.rbox((-D+.02, -W/2, .06), (-D+.035, W/2, N0+(n-1)*RISE+1.1), 'tarp', .003, tint=(.045, .05, .06))
        g.coll((-D, -W/2, 0), (0, W/2, N0+1.)); g.coll((-D, -W/2, 0), (-D/2, W/2, N0+(n-1)*RISE*.6))
    return f
SB, SR, SG = (.03, .13, .40), (.55, .035, .03), (.62, .64, .66); seat_ad = {SB: 'board_amatsu', SR: 'board_hinode', SG: 'board_tsukishiro'}
LIBF['stand_blue'] = stand_module(SB); LIBF['stand_red'] = stand_module(SR); LIBF['stand_grey'] = stand_module(SG)
def stand_end(g, lod):
    """closing side of a grandstand (placed at an end; its outside looks to +y): cloth, rails, front stairs"""
    n = 9; D = n*ROW+.9; s = 6 if not lod else 4; p = [(0, .06), (0, N0+1.05), (-.9, N0+1.05), (-D, N0+(n-1)*RISE+1.1), (-D, .06)]; P = np.array(p); z = np.zeros(len(P)); f = np.array(earclip(P[::-1])); V = np.c_[P[::-1, 0], z+.03, P[::-1, 1]]; g.add('solid', V, f, P[::-1], 'tarp', tint=(.045, .05, .06)) if 0 else None
    for y, nd in ((.045, 1), (.03, -1)):
        V = np.c_[P[:, 0], z+y, P[:, 1]]; q = np.array(earclip(P)); nn = np.cross(V[q[0, 1]]-V[q[0, 0]], V[q[0, 2]]-V[q[0, 0]]); q = q if nn[1]*nd > 0 else q[:, ::-1]; g.add('solid', V, q, P, 'tarp', tint=(.045, .05, .06))
    g.tube([(0, .06, .0), (0, .06, N0+1.05), (-.9, .06, N0+1.05), (-D, .06, N0+(n-1)*RISE+1.1), (-D, .06, 0)], .024, 'galvanized', s)
    if not lod: q_ = item('race', 'board_kurogane')['uv']; g.face((-3.0, .052, .55), (-3.4, 0, 0), (0, 0, .85), 'race', 'board_kurogane', uv=q_ if np.linalg.det(g.M[:3, :3]) > 0 else (q_[2], q_[1], q_[0], q_[3]))
    for i in range(4): g.rbox((-.85, .10+.25*(3-i), 0), (-.05, .10+.25*(4-i), .12*(4-i)+.0) if 0 else (-.05, .10+.25*(3-i)+.25, N0/4*(i+1)-.02), 'metal_perf', .005, skip='z')
    for x in (-.88, -.02): g.tube([(x, .08, N0+1.0), (x, 1.08, 1.05), (x, 1.08, 0)], .018, 'galvanized', s)
LIBF['stand_end_l'] = stand_end
def _mir(g, lod):
    with g(np.diag([1., -1., 1., 1.])): stand_end(g, lod)
LIBF['stand_end_r'] = _mir
@prop
def timing_bridge(g, lod):
    """bridge across the track with advertising and LED strip; front looks at arriving cars"""
    Y = 9.4
    for s in (-1, 1): truss(g, (0, s*Y, .3), (0, s*Y, 6.9), .6, 'galvanized', .8 if not lod else 2.4, .032, .014, n=6 if not lod else 3); g.rbox((-.85, s*Y-.7, 0), (.85, s*Y+.7, .32), 'concrete', .015, skip='z'); g.coll((-.85, s*Y-.7, 0), (.85, s*Y+.7, .32)); g.coll((-.35, s*Y-.35, 0), (.35, s*Y+.35, 7))
    truss(g, (0, -Y-.3, 6.2), (0, Y+.3, 6.2), .62, 'galvanized', .8 if not lod else 2.4, .03, .014, h=1.0, n=6 if not lod else 3)
    for k, sg in ((0, 1), (1, -1)):
        with g(rot('z', np.pi*k)): g.rbox((.33, -7.8, 5.62), (.40, 7.8, 7.24), 'steel_paint', .01, tint=BLACK); g.face((.4015, -7.7, 5.70), (0, 15.4, 0), (0, 0, 1.46), 'race', 'bridge_a' if k == 0 else 'bridge_c', glow=1.2); [g.tube([(.36, y, 7.2), (.75, y, 7.55), (.95, y, 7.5)], .014, 'steel_paint', 5, tint=BLACK) for y in np.linspace(-6.6, 6.6, 7)]; [g.rbox((.88, y-.22, 7.42), (1.02, y+.22, 7.49), 'steel_paint', .01, tint=BLACK) for y in np.linspace(-6.6, 6.6, 7)]; [g.solidquad((.9, y+.2, 7.418), (0, -.4, 0), (.1, 0, 0), 'plastic', tint=(1, .97, .92), glow=30.) for y in np.linspace(-6.6, 6.6, 7)]
    for y in (-5, 0, 5): g.light((.9, y, 7.3), (1, .97, .92), 60., .3, 'led', (-.3, 0, -1), 120); g.light((-.9, y, 7.3), (1, .97, .92), 60., .3, 'led', (.3, 0, -1), 120)
def led_screen(nm, W=8.0, H=4.5, z0=3.2):
    def f(g, lod):
        for y in (-W/2+.8, W/2-.8): truss(g, (-.75, y, .3), (-.75, y, z0+H), .5, 'galvanized', .7 if not lod else 2, .03, .013, n=6 if not lod else 3); g.rbox((-2.2, y-.6, 0), (.35, y+.6, .30), 'concrete', .015, skip='z'); g.tube([(-2.1, y, .3), (-1.0, y, z0+1.5)], .035, 'galvanized', 6); g.coll((-2.2, y-.6, 0), (.35, y+.6, .3)); g.coll((-1., y-.25, 0), (-.5, y+.25, z0+H))
        g.rbox((-.48, -W/2-.12, z0-.12), (-.03, W/2+.12, z0+H+.12), 'steel_paint', .012, tint=BLACK); g.face((-.0285, -W/2, z0), (0, W, 0), (0, 0, H), 'ads', nm, glow=6.); g.light((.8, 0, z0+H/2), (.75, .85, 1.), 330., 1.6, 'led', (1, 0, -.15), 160)
        if not lod:
            for i in range(9): g.rbox((-.50, -W/2+.1+i*(W-.2)/8-.02, z0), (-.47, -W/2+.1+i*(W-.2)/8+.02, z0+H), 'galvanized', .004)
            for z in np.linspace(z0+.4, z0+H-.4, 5): g.rbox((-.50, -W/2, z-.02), (-.475, W/2, z+.02), 'galvanized', .004)
            g.tube([(-.6, W/2-.6, z0+.3), (-.75, W/2-.5, z0-1), (-.8, W/2-.5, .35)], .025, 'rubber', 5, caps=False)
        g.rbox((-.15, -W/2, z0-1.05), (-.04, W/2, z0-.16), 'steel_paint', .01, tint=DARK); g.face((-.0385, -W/2+.1, z0-1.0), (0, W/2-.15, 0), (0, 0, .78), 'race', 'board_optika8', glow=.6); g.face((-.0385, .05, z0-1.0), (0, W/2-.15, 0), (0, 0, .78), 'race', 'board_kumonet', glow=.6)
    return f
LIBF['screen_a'] = led_screen('led_city'); LIBF['screen_b'] = led_screen('led_waves')
@prop
def timing_tower(g, lod):
    """slim tower with the running order, four sided, 9 m"""
    g.rbox((-1.1, -1.1, 0), (1.1, 1.1, .4), 'steel_paint', .015, tint=DARK, skip='z'); truss(g, (0, 0, .4), (0, 0, 9.4), .8, 'galvanized', .9 if not lod else 3, .03, .014, n=6 if not lod else 3)
    for k in range(4):
        with g(rot('z', k*np.pi/2)): g.rbox((.62, -.72, 2.6), (.74, .72, 9.0), 'steel_paint', .012, tint=BLACK); g.face((.7415, -.68, 2.68), (0, 1.36, 0), (0, 0, 5.44), 'race', 'tower', glow=5.); g.face((.7415, -.66, 8.2), (0, 1.32, 0), (0, 0, .74), 'race', 'dist_100', glow=0.) if 0 else g.rbox((.74, -.68, 8.2), (.752, .68, 8.92), 'steel_paint', .004, tint=RED)
    for k in (0, 2): 
        with g(rot('z', k*np.pi/2)): g.light((1.4, 0, 5.4), (.9, .8, .8), 45., .7, 'led')
    g.coll((-1.1, -1.1, 0), (1.1, 1.1, .4)); g.coll((-.75, -.75, 0), (.75, .75, 9))
@prop
def hospitality(g, lod):
    """two-storey hospitality pavilion 12 x 6 m, glass front, white roof, terrace; front to +x"""
    W, D = 12., 6.; al = (.80, .81, .82)
    for z0 in (.25, 3.25):
        g.rbox((-D, -W/2, z0-.25), (0, W/2, z0), 'metal_panel', .02, tint=(.75, .76, .78), skip='z' if z0 < 1 else '')
        for i in range(7): y = -W/2+i*W/6; g.rbox((-.14, y-.05, z0), (-.02, y+.05, z0+2.75), 'steel_paint', .008, tint=al); g.rbox((-D+.02, y-.05, z0), (-D+.14, y+.05, z0+2.75), 'steel_paint', .008, tint=al)
        for i in range(6):
            y = -W/2+i*W/6+.05; w = W/6-.10; g.quad('glass', [(-.09, y, z0), (-.09, y+w, z0), (-.09, y+w, z0+2.72), (-.09, y, z0+2.72)], 'room:lobby' if z0 < 1 else 'room:cafe', uv=[(i%2*.5, 0), (i%2*.5+.5, 0), (i%2*.5+.5, 1), (i%2*.5, 1)], size=(w*2, 2.72), tint=(1.2, 1.05, .85), glow=2.2, nrm=(1, 0, 0)); (g.rbox((-.10, y, z0+.98), (-.075, y+w, z0+1.02), 'steel_paint', .003, tint=al) if not lod else None)
        g.solidquad((-D+.01, W/2, z0), (0, -W, 0), (0, 0, 2.75), 'metal_panel', tint=(.9, .9, .9)); g.solidquad((-D, -W/2+.01, z0), (D, 0, 0), (0, 0, 2.75), 'metal_panel', tint=(.9, .9, .9)); g.solidquad((0, W/2-.01, z0), (-D, 0, 0), (0, 0, 2.75), 'metal_panel', tint=(.9, .9, .9))
    g.rbox((-D-.1, -W/2-.1, 6.0), (.15, W/2+.1, 6.28), 'steel_paint', .02, tint=WHITE); g.face((.152, -5.4, 6.02), (0, 10.8, 0), (0, 0, .24), 'race', 'pit_fascia') if 0 else None
    # terrace and vault roof
    g.rbox((0, -W/2, 3.05), (1.6, W/2, 3.25), 'metal_panel', .015, tint=(.75, .76, .78)); [g.rbox((1.42, y-.06, 0), (1.54, y+.06, 3.05), 'steel_paint', .008, tint=al) for y in np.linspace(-W/2+.1, W/2-.1, 5)]
    for z in (3.35, 4.3): g.tube([(0, -W/2+.05, z), (1.52, -W/2+.05, z), (1.52, W/2-.05, z), (0, W/2-.05, z)], .022, 'chrome', 6)
    if not lod: [g.tube([(1.52, y, 3.25), (1.52, y, 4.3)], .009, 'chrome', 4, caps=False) for y in np.linspace(-W/2+.15, W/2-.15, 80)]
    m = 12 if not lod else 6; a = np.linspace(0, np.pi, m+1); y = -np.cos(a)*W/2*1.01; z = 6.28+1.15*np.sin(a)
    for i in range(m): g.quad('solid', [(.15, y[i], z[i]), (.15, y[i+1], z[i+1]), (-D-.1, y[i+1], z[i+1]), (-D-.1, y[i], z[i])], 'tarp', tint=(.88, .88, .87), nrm=np.array([(0, -np.cos(b), np.sin(b)*1.3) for b in (a[i], a[i+1], a[i+1], a[i])]))
    for x, d in ((.15, 1), (-D-.1, -1)): V = np.c_[np.full(m+1, x), y, z]; F = np.array([(0, i, i+1) for i in range(1, m)]); g.add('solid', V, F[:, ::-1] if d > 0 else F, V[:, 1:], 'tarp', tint=(.88, .88, .87))
    g.face((.16, -4.0, 6.36), (0, 8, 0), (0, 0, .8), 'race', 'pit_fascia', glow=1.) if 0 else g.face((1.605, -2.6, 2.5) if 0 else (.156, -2.0, 6.32), (0, 4., 0), (0, 0, .9), 'race', 'board_mitsutsuji', glow=1.4)
    for yy in (-4, 0, 4): g.solidquad((.4, yy+.6, 3.048), (0, -1.2, 0), (.12, 0, 0), 'plastic', tint=(1, .86, .66), glow=16.); g.light((.7, yy, 2.9), (1, .86, .66), 55., .5, 'led')
    g.light((.8, 0, 5.3), (1, .86, .66), 60., 1., 'led'); g.coll((-D, -W/2, 0), (0, W/2, 6.3)); [g.coll((1.4, y0-.07, 0), (1.55, y0+.07, 3)) for y0 in np.linspace(-W/2+.1, W/2-.1, 5)]
def tyre_truck(g, x, y, s, R=.48, W=.28, lod=0):
    """wheel of a truck at x, outside at y (s = side)"""
    with g(frame((x, y-s*W/2, R), (0, s, 0))):
        k = 18 if not lod else 9; g.lathe([(0, -W/2+.03), (R*.55, -W/2), (R*.93, -W/2), (R, -W/2+.03), (R, W/2-.03), (R*.94, W/2), (R*.60, W/2+.005), (R*.57, W/2-.02)], 'rubber', k); g.lathe([(R*.57, W/2-.02), (R*.5, W/2-.10), (R*.30, W/2-.10), (R*.26, W/2-.02), (R*.12, W/2), (0, W/2)], 'steel_paint', k, tint=(.62, .63, .64))
        if not lod: [g.bolt((R*.36*np.cos(a), R*.36*np.sin(a), W/2-.10), r=.014, h=.02) for a in np.arange(8)*np.pi/4]
def cab(g, C, W, lod, L=1.9, H=2.75, z0=.55):
    """short nosed cab-over, front at x=0"""
    y = W/2; pr = [(0, z0), (.02, 1.45), (-.32, H-.12), (-.55, H), (-L, H), (-L, z0)]; P = np.array(pr); g.ext(P[:, ::1][::-1] if 0 else [(-a, b) for a, b in P][::1], (0, -y+.03, 0), (0, y-.03, 0), 'steel_paint', tint=C, sharp=28)
def boxtruck(k, L=8.4):
    """transporter in team colours: cab, box body, chassis, wheels; front of the vehicle +x"""
    C = [(.78, .10, .04), (.86, .87, .88), (.04, .042, .05), (.82, .80, .74), (.10, .045, .30), (.60, .03, .07)][k-1]
    def f(g, lod):
        W = 2.46; x1 = 0.; bx1 = -2.05; bx0 = bx1-L; y = W/2; z0 = 1.05; z1 = 3.65; n = 14 if not lod else 7
        # cab as a loft of side profile, with windscreen, windows, grille
        pr = [(-1.95, .62), (.0, .62), (.06, .9), (.05, 1.42), (-.30, 2.72), (-.52, 2.92), (-1.95, 2.95)]; g.ext([(-a, b) for a, b in pr][::-1], (0, -y+.05, 0), (0, y-.05, 0), 'steel_paint', tint=C, sharp=26) if 0 else None
        P = np.array(pr); q = np.c_[P[:, 0], P[:, 1]]; m = len(q); f3 = np.array(earclip(q))
        for s in (-1, 1): V = np.c_[q[:, 0], np.full(m, s*(y-.05)), q[:, 1]]; g.add('solid', V, f3 if s < 0 else f3[:, ::-1], q, 'steel_paint', nrm=(0, s, 0), tint=C)
        for i in range(m):
            j = (i+1) % m; a, b = q[i], q[j]; nn = unit((b[1]-a[1], 0, -(b[0]-a[0]))); g.quad('solid', [(a[0], -y+.05, a[1]), (a[0], y-.05, a[1]), (b[0], y-.05, b[1]), (b[0], -y+.05, b[1])] if 1 else 0, 'steel_paint', tint=C) if i not in (6,) else g.quad('solid', [(a[0], -y+.05, a[1]), (a[0], y-.05, a[1]), (b[0], y-.05, b[1]), (b[0], -y+.05, b[1])], 'steel_paint', tint=C)
        d = unit((-.35, 0, 1.30)); o = np.array([.05, 0, 1.42])+d*.05; nr = np.array([d[2], 0, -d[0]]); g.quad('solid', [o+(0, -y+.18, 0)+nr*.008, o+(0, y-.18, 0)+nr*.008, o+(0, y-.22, 0)+d*1.12+nr*.008, o+(0, -y+.22, 0)+d*1.12+nr*.008], 'glass_dark', tint=(1.3, 1.35, 1.4))
        for s in (-1, 1): Q = [(-1.35, s*(y-.044), 1.55), (-.10, s*(y-.044), 1.55), (-.36, s*(y-.044), 2.45), (-1.35, s*(y-.044), 2.45)]; g.quad('solid', Q if s < 0 else Q[::-1], 'glass_dark', tint=(1.3, 1.35, 1.4)); g.rbox((-1.42, s*(y-.05)-.02, .95), (-1.30, s*(y-.05)+.02, 1.0), 'steel_paint', .005, tint=BLACK); g.tube([(-.05, s*(y-.1), 1.5), (.12, s*(y+.12), 1.55), (.12, s*(y+.12), 2.25), (-.2, s*(y-.08), 2.4)], .012, 'steel_paint', 5, tint=BLACK); g.rbox((.05, s*(y+.12)-.1, 1.6), (.12, s*(y+.12)+.1, 2.15), 'plastic', .03, tint=BLACK)
        g.rbox((-.35, -y+.02, .36), (.12, y-.02, .66), 'plastic', .05, tint=(.12, .12, .125)); g.rbox((.055, -.72, .92), (.075, .72, 1.28), 'louver', .006, tint=(.3, .3, .3))
        for s in (-1, 1): g.rbox((.10, s*.86-.18, .46), (.128, s*.86+.18, .60), 'plastic', .02, tint=(.8, .85, .9)); g.rbox((.06, s*.98-.12, .95), (.085, s*.98+.08, 1.08), 'plastic', .015, tint=(.9, .4, .05)); g.rbox((bx0-.02, s*1.05-.10, .72), (bx0+.02, s*1.05+.10, .86), 'plastic', .015, tint=(.55, .02, .02))
        g.rbox((.121, -.24, .42), (.128, .24, .58), 'plastic', .003, tint=(.15, .42, .2)); 
        # chassis, body
        for s in (-1, 1): g.rbox((bx0+.1, s*.42-.04, .70), (-.6, s*.42+.04, .95), 'steel_paint', .008, tint=BLACK); g.rbox((bx0+3.0, min(s*(y-.06), s*(y-.02)), .42), (bx1-.7, max(s*(y-.06), s*(y-.02)), .98), 'galvanized', .01, tint=(.8, .8, .82))
        g.rbox((bx0, -y, z0), (bx1, y, z1), 'steel_paint', .025, tint=(.84, .84, .83)); g.rbox((bx0-.02, -y-.012, z0-.06), (bx1+.02, y+.012, z0+.05), 'galvanized', .008); 
        g.rbox((bx1+.12, -.9, 2.95) , (bx1+1.6, .9, 3.45), 'steel_paint', .12, tint=C)
        g.face((bx0+.15, -y-.0025-.012+.010, z0+.12), (L-.3, 0, 0), (0, 0, 2.4), 'prop', 'truck_%d' % k); g.face((bx1-.15, y+.0025, z0+.12), (-(L-.3), 0, 0), (0, 0, 2.4), 'prop', 'truck_%d' % k)
        for s in (-1, 1): g.rbox((bx0-.012, min(s*.02, s*(y-.06)), z0+.1), (bx0+.0, max(s*.02, s*(y-.06)), z1-.1), 'steel_paint', .004, tint=(.8, .8, .79)); [g.cyl((bx0-.03, s*yy, z0+.15), (bx0-.03, s*yy, z1-.15), .013, 'galvanized', 6) for yy in (.25, .85)]; g.rbox((bx0-.045, s*.25-.05, 1.75), (bx0-.02, s*.25+.12, 1.8), 'galvanized', .006)
        for x, dbl in ((-.95, 0), (bx0+1.75, 1), (bx0+.75 if 0 else bx0+2.75, 1)):
            for s in (-1, 1): tyre_truck(g, x, s*(y-.02), s, lod=lod)
            for s in (-1, 1): a = np.linspace(.08*np.pi, .92*np.pi, 7); g.tube(np.c_[x+.60*np.cos(a), a*0+s*(y-.14), .48+.60*np.sin(a)], .03, 'plastic', 4, caps=False, tint=BLACK)
        g.coll((bx0, -y, 0), (bx1, y, z1)); g.coll((bx1, -y, .3), (.1, y, 2.95))
    return f
for k in range(1, 7): LIBF['truck_%d' % k] = boxtruck(k)
def van(g, lod, C=(.86, .86, .85), sign='van_side'):
    """high-roof cab-over van of own shape: soft lofted body, dark glazing set on the skin"""
    W, L = 1.86, 5.0; hw = W/2
    st = np.array([(0, .74, .80), (-.035, .90, .84), (-.10, 1.02, .865), (-.22, 1.10, .885), (-.42, 1.19, .90), (-.70, 1.50, .915), (-1.00, 1.83, .925), (-1.20, 1.99, .93), (-1.45, 2.08, .93), (-1.9, 2.13, .93), (-3.2, 2.15, .93), (-4.6, 2.13, .93), (-4.86, 2.09, .925), (-4.95, 2.0, .915), (-5.0, 1.80, .90)])      # x, top, half width
    if lod: st = st[[0, 2, 4, 7, 9, 12, 14]]
    def half(x, z):      # half width of the skin
        w = np.interp(-x, -st[:, 0], st[:, 2]); t = np.interp(-x, -st[:, 0], st[:, 1]); r = .15; q = np.clip((z-(t-r))/r, 0, 1); return w-.02*np.clip((.55-z)/.25, 0, 1)-.085*np.clip((z-1.05)/1.05, 0, 1)-r*(1-np.sqrt(np.maximum(1-q*q, 0)))
    u = np.array([0, .10, .32, .52, .74, .87, .95, 1.]) if not lod else np.array([0, .5, .88, 1.]); G_ = []
    for x, t, w in st:
        z = np.minimum(.34+(t-.34)*u, t); z = np.where(u < .6, z, t-(1-u)*min(.55, (t-.34)*.9)/.45*.45) if False else z; h = half(x, z); h[-1] = max(h[-1], .02); s_ = np.c_[np.full(len(u), x), h, z]; top = [(x, h[-1]*k, t+.012*(1-k*k)) for k in ((.6, 0, -.6) if not lod else (0,))]; G_.append(np.r_[s_, top, (s_*(1, -1, 1))[::-1]])
    G_ = np.array(G_); n, m = G_.shape[:2]; du = np.gradient(G_, axis=0); dv = np.gradient(G_, axis=1); N_ = np.cross(dv, du); N_ /= np.maximum(np.linalg.norm(N_, axis=2), 1e-9)[..., None]; i = (np.arange(n-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.r_[np.c_[i, i+1, i+m+1], np.c_[i, i+m+1, i+m]]; P = G_.reshape(-1, 3); c = np.cross(P[F[0, 1]]-P[F[0, 0]], P[F[0, 2]]-P[F[0, 0]]); k0 = np.argmax(np.abs(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])@np.array([0, 1, 0]))); f = F[k0]; c = np.cross(P[f[1]]-P[f[0]], P[f[2]]-P[f[0]]); out = c[1]*P[f[0], 1] > 0; F = F if out else F[:, ::-1]; mid = (m//4); N_ = N_ if N_[n//2, mid, 1]*G_[n//2, mid, 1] > 0 else -N_
    g.add('solid', P, F, np.c_[P[:, 0], P[:, 2]], 'steel_paint', nrm=N_.reshape(-1, 3), tint=C)
    for r_, sx in ((G_[0], 1), (G_[-1], -1)): T_ = np.array([(0, k, k+1) for k in range(1, m-1)]); c = np.cross(r_[T_[3, 1]]-r_[0], r_[T_[3, 2]]-r_[0]); g.add('solid', r_, T_ if c[0]*sx > 0 else T_[:, ::-1], r_[:, 1:], 'steel_paint', nrm=(sx, 0, 0), tint=C)
    gl = dict(tint=(1.15, 1.2, 1.25))
    def patch(X, Zf, s, o=.007, mat='glass_dark', **k):      # strip on the side skin between heights Zf(x)
        for x0, x1 in zip(X[:-1], X[1:]):
            q = [(x, s*(float(half(x, z))+o), z) for x, z in ((x0, Zf(x0)[0]), (x1, Zf(x1)[0]), (x1, Zf(x1)[1]), (x0, Zf(x0)[1]))]; a_ = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); g.quad('solid', q if a_[1]*s > 0 else q[::-1], mat, **k)
    top = lambda x: float(np.interp(-x, -st[:, 0], st[:, 1])); xs = [-.50, -.72, -.95, -1.10] if not lod else [-.5, -1.10]
    xs = [-.47, -.70, -1.0, -1.13]; ky = (-1, -.5, 0, .5, 1); V = np.array([[(x-.0, k*w, top(x)+.013*(1-(k*w/.9)**2)+.017) for k in ky] for x, w in zip(xs, (.79, .78, .75, .73))]); du = np.gradient(V, axis=0); dv = np.gradient(V, axis=1); nn = np.cross(dv, du); nn = nn*np.sign(nn[1, 2, 2]); i = (np.arange(3)[:, None]*5+np.arange(4)).ravel(); F = np.r_[np.c_[i, i+1, i+6], np.c_[i, i+6, i+5]]; P = V.reshape(-1, 3); F = F if np.cross(P[F[0, 1]]-P[F[0, 0]], P[F[0, 2]]-P[F[0, 0]])[2] > 0 else F[:, ::-1]; g.add('solid', P, F, P[:, :2], 'glass_dark', nrm=nn.reshape(-1, 3), **gl)      # windscreen
    for s in (-1, 1):
        patch([-.92, -1.15, -1.4, -1.72], lambda x: (1.13, min(1.74, top(x)-.28)), s, **gl)
        if sign is None or True: patch([-1.84, -2.9], lambda x: (1.15, 1.74), s, **gl)
        if sign: p0 = (-4.80, s*(hw+.004), .50) if s < 0 else (-1.95, s*(hw+.004), .50); g.face(p0, (2.85*(1 if s < 0 else -1), 0, 0), (0, -s*.0, .58), 'prop', sign, uv=(lambda q: (q[0], q[1], q[2], q[1]+(q[3]-q[1])*.52))(item('prop', sign)['uv']))
        elif False: pass
        if not lod:
            for x in (-.80, -1.78, -2.98): patch([x-.005, x+.005], lambda x: (.46, 1.80 if x < -1.2 else 1.10), s, .003, 'rubber')
            patch([-1.8, -4.7], lambda x: (1.085, 1.10), s, .003, 'rubber'); patch([-1.25, -4.98], lambda x: (.36, .47), s, .006, 'plastic', tint=(.12, .12, .125))
            for x in (-1.68, -2.1): y_ = s*(float(half(x, 1.02))+.012); g.rbox((x-.08, min(y_-.012, y_+.012), 1.0), (x+.08, max(y_-.012, y_+.012), 1.03), 'plastic', .006, tint=(.2, .2, .2))
        y_ = s*(hw+.10); g.rbox((-.86, min(y_-.10, y_+.07), 1.12), (-.76, max(y_-.10, y_+.07), 1.36), 'plastic', .03, tint=BLACK); g.rbox((-.13, s*.72-.15, .74), (.012, s*.72+.13, .93), 'plastic', .035, tint=(.8, .85, .9)); g.rbox((-5.022, s*.80-.055, .86), (-4.97, s*.80+.055, 1.42), 'plastic', .014, tint=(.50, .02, .02)); g.rbox((-5.026, s*.80-.045, .92), (-5.018, s*.80+.045, 1.02), 'plastic', .004, tint=(.9, .4, .05))
        for x in (-.78, -3.95): tyre_truck(g, x, s*(hw+.004), s, R=.325, W=.2, lod=lod); a = np.linspace(-.02, np.pi+.02, 11 if not lod else 5); ring = np.array([(x+.39*np.cos(t), .32+.39*np.sin(t)) for t in a]); V = [(x, s*(hw+.0055), .30)]+[(p[0], s*(hw+.0055), p[1]) for p in ring]; T_ = np.array([(0, k, k+1) for k in range(1, len(ring))]); g.add('solid', V, T_ if s < 0 else T_[:, ::-1], np.array(V)[:, [0, 2]], 'rubber', nrm=(0, s, 0), tint=(.35, .35, .35)); g.tube(np.c_[ring[:, 0], ring[:, 0]*0+s*(hw+.0), ring[:, 1]], .018, 'steel_paint', 4, caps=False, tint=C)
    g.rbox((-.20, -.88, .32), (.055, .88, .56), 'plastic', .05, tint=(.12, .12, .125)); g.rbox((-5.07, -.88, .34), (-4.88, .88, .54), 'plastic', .04, tint=(.12, .12, .125)); g.rbox((-.02, -.50, .60), (.012, .50, .70), 'louver', .006, tint=(.28, .28, .28)); g.rbox((.05, -.17, .38), (.061, .17, .49), 'plastic', .003, tint=(.85, .85, .83)); g.rbox((-5.02, -.17, .62), (-5.008, .17, .73), 'plastic', .003, tint=(.85, .85, .83))
    o = np.array([-5.012, 0, 1.12]); g.quad('solid', [o+(0, .74, 0), o+(0, -.74, 0), (-5.012, -.71, 1.70), (-5.012, .71, 1.70)], 'glass_dark', **gl)      # rear window
    g.solidquad((-.1, .85, .33), (-4.8, 0, 0), (0, -1.7, 0), 'rubber') if False else None; g.tube([(-.52, -.35, 1.24), (-.70, .25, 1.475)], .010, 'rubber', 4, caps=False) if not lod else None; g.coll((-5.05, -hw, 0), (0, hw, 2.15))
LIBF['van_race'] = lambda g, lod: van(g, lod); LIBF['van_grey'] = lambda g, lod: van(g, lod, (.20, .215, .23), None)
def van_box(g, lod):
    van(g, lod, (.85, .85, .84), None); g.rbox((-2.2, -.65, 2.13), (-1.5, .65, 2.18), 'steel_paint', .01, tint=BLACK); g.rbox((-1.95, -.6, 2.18), (-1.72, .6, 2.30), 'plastic', .03, tint=(1., .35, .02), glow=1.5)
LIBF['van_service'] = van_box
def banner_frame(nm, W=8., H=3.2):
    """scaffold with a printed cloth that closes the view into a side street, 8 m"""
    def f(g, lod):
        Y = np.linspace(-W/2, W/2, 5); s = 6 if not lod else 3
        for y in Y:
            for x in (0, -1.2): g.tube([(x, y, .02), (x, y, H+.3 if x == 0 else H*.6)], .024, 'galvanized', s); g.rbox((x-.09, y-.09, 0), (x+.09, y+.09, .03), 'wood', .005, skip='z')
            g.tube([(-1.2, y, .3), (0, y, H*.75)], .02, 'galvanized', s-1, caps=False); g.tube([(0, y, .3), (-1.2, y, .3)], .02, 'galvanized', s-1, caps=False); g.rbox((-1.45, y-.3, .03), (-.95, y+.3, .28), 'concrete', .015) if not lod or y in (Y[0], Y[-1]) else None
        for z in (.35, 1.6, H+.1): g.tube([(0, -W/2-.15, z), (0, W/2+.15, z)], .024, 'galvanized', s)
        g.tube([(-1.2, -W/2, 1.5), (-1.2, W/2, 1.5)], .02, 'galvanized', s-1)
        m = 9 if not lod else 3; ys = np.linspace(-W/2, W/2, m); a, b, c, d = item('race', nm)['uv']; w = .03*np.sin(np.arange(m)*2.1)+.05; ph = W/4*1.02 if nm.startswith('board') else W/10
        for i in range(m-1):
            for (z0, z1), kind in (((.12, .12+(H-ph)), 0), ((H-ph+.12, H+.12), 1)):
                q = [(w[i], ys[i], z0), (w[i+1], ys[i+1], z0), (w[i+1], ys[i+1], z1), (w[i], ys[i], z1)]
                if kind: u0, u1 = a+(c-a)*i/(m-1), a+(c-a)*(i+1)/(m-1); g.quad('sign', q, 'race', uv=[(u0, b), (u1, b), (u1, d), (u0, d)])
                else: g.quad('solid', q, 'tarp', tint=(.05, .055, .065))
                g.quad('solid', np.array(q)[[1, 0, 3, 2]]-(.012, 0, 0), 'tarp', tint=(.05, .055, .065) if not kind else (.5, .5, .5))
        g.coll((-1.3, -W/2, 0), (.08, W/2, H))
    return f
for q in ('bridge_a', 'bridge_b', 'board_ondori', 'board_suzuran'): LIBF['screenwall_'+q] = banner_frame(q)
def container(C):
    def f(g, lod):
        """10 ft equipment container with corrugated sides"""
        L, W, H = 3.0, 2.44, 2.59
        for x in (-W+.05, -.05):
            for y in (-L/2+.05, L/2-.05): g.rbox((x-.08, y-.08, 0), (x+.08, y+.08, H), 'steel_paint', .008, tint=C, skip='')
        for x in (-W+.05, -.05): g.rbox((x-.05, -L/2+.1, .02), (x+.05, L/2-.1, .18), 'steel_paint', .006, tint=C); g.rbox((x-.05, -L/2+.1, H-.14), (x+.05, L/2-.1, H-.01), 'steel_paint', .006, tint=C)
        for y in (-L/2+.05, L/2-.05): g.rbox((-W+.1, y-.05, .02), (-.1, y+.05, .18), 'steel_paint', .006, tint=C); g.rbox((-W+.1, y-.05, H-.14), (-.1, y+.05, H-.01), 'steel_paint', .006, tint=C)
        def corr(p0, p1, nrm):
            p0, p1 = np.array(p0, float), np.array(p1, float); l = np.linalg.norm(p1-p0); d = (p1-p0)/l; k = int(l/.28); u = l/k; P = []
            for i in range(k): P += [(i*u, 0), (i*u+.07, 0), (i*u+.105, -.036), (i*u+u-.035, -.036)]
            P.append((l, 0)); P = np.array(P) if not lod else np.array([(0, -.01), (l, -.01)])
            for a, b in zip(P[:-1], P[1:]): A, B = p0+d*a[0]+nrm*a[1], p0+d*b[0]+nrm*b[1]; g.quad('solid', [A+(0, 0, .16), B+(0, 0, .16), B+(0, 0, H-.12), A+(0, 0, H-.12)], 'steel_paint', tint=C)
        corr((-.02, -L/2+.12, 0), (-.02, L/2-.12, 0), np.array([1, 0, 0])); corr((-W+.02, L/2-.12, 0), (-W+.02, -L/2+.12, 0), np.array([-1, 0, 0])); corr((-W+.12, -L/2+.02, 0), (-.12, -L/2+.02, 0), np.array([0, -1, 0]))
        for a, b in ((-.12, -W/2+.01), (-W/2-.01, -W+.12)):       # doors at +y
            g.rbox((b, L/2-.06, .18), (a, L/2-.02, H-.14), 'steel_paint', .006, tint=C); [g.cyl((x, L/2+.0, .1), (x, L/2+.0, H-.1), .017, 'galvanized', 6) for x in (a-.25, b+.25)]; [g.rbox((x-.02, L/2-.01, 1.05), (x+.22, L/2+.03, 1.09), 'galvanized', .005) for x in (b+.25,)]
        g.solidquad((-W+.05, -L/2+.05, H-.02), (W-.1, 0, 0), (0, L-.1, 0), 'steel_paint', tint=C); g.coll((-W, -L/2, 0), (0, L/2, H))
    return f
LIBF['container_blue'] = container((.05, .16, .30)); LIBF['container_white'] = container((.72, .72, .70)); LIBF['container_rust'] = container((.36, .10, .05))
@prop
def flightcases(g, lod):
    """stacked transport cases with aluminium edges"""
    for (x, y, z, w, d, h, a) in ((0, 0, .12, .6, 1.2, .7, 0), (.02, .1, .83, .6, .9, .5, .04), (-.05, 1.15, .12, .6, .8, .95, -.06)):
        with g(place((x, y, z), a)):
            g.rbox((-w/2, -d/2, 0), (w/2, d/2, h), 'plastic', .012, tint=(.035, .037, .042))
            for sx in (-1, 1):
                for sy in (-1, 1): g.rbox((sx*w/2-.016, sy*d/2-.016, .0), (sx*w/2+.016, sy*d/2+.016, h), 'galvanized', .004)
            for zz in (0, h*.7, h): [g.rbox((sx*w/2-.013, -d/2, zz-.013), (sx*w/2+.013, d/2, zz+.013), 'galvanized', .003) for sx in (-1, 1)]; [g.rbox((-w/2, sy*d/2-.013, zz-.013), (w/2, sy*d/2+.013, zz+.013), 'galvanized', .003) for sy in (-1, 1)]
            g.rbox((w/2, -.08, h*.35), (w/2+.012, .08, h*.35+.09), 'chrome', .003)
            if z < .2: [g.cyl((sx*(w/2-.08), sy*(d/2-.1)-.02, -.06), (sx*(w/2-.08), sy*(d/2-.1)+.02, -.06), .055, 'rubber', 9) for sx in (-1, 1) for sy in (-1, 1)]
    g.coll((-.35, -.6, 0), (.35, 1.55, 1.3))
@prop
def light_tower(g, lod):
    """small mobile work light: balloon lamp on a trailer mast"""
    g.rbox((-.6, -.5, .28), (.6, .5, .95), 'steel_paint', .03, tint=(.80, .5, .05)); [g.cyl((0, s*.52, .24), (0, s*.64, .24), .24, 'rubber', 14) for s in (-1, 1)]; g.tube([(-.9, 0, .4), (-1.3, 0, .4)], .03, 'galvanized', 6); [g.tube([(x, y, .4), (x*1.35, y*1.5, .03)], .025, 'galvanized', 5) for x in (-.55, .55) for y in (-.45, .45)]
    g.lathe([(.05, .95), (.045, 2.6), (.035, 2.6), (.03, 4.6), (0, 4.6)], 'galvanized', 9, sharp=20); g.lathe([(.05, 4.6), (.24, 4.67), (.37, 4.80), (.43, 4.97)], 'fabric', 16 if not lod else 8, sharp=60, tint=(1, .97, .92), glow=17.); g.lathe([(.43, 4.97), (.43, 5.05)], 'fabric', 16 if not lod else 8, tint=(.08, .08, .09)); g.lathe([(.43, 5.05), (.36, 5.21), (.22, 5.32), (0, 5.37)], 'fabric', 16 if not lod else 8, sharp=60, tint=(.75, .76, .78), glow=1.6)
    if not lod: [g.tube(np.c_[np.array([.06, .245, .375, .436])*np.cos(a), np.array([.06, .245, .375, .436])*np.sin(a), [4.60, 4.668, 4.798, 4.97]], .005, 'fabric', 3, caps=False, tint=(.10, .10, .11)) for a in np.arange(8)*np.pi/4]
    g.lathe([(.07, 4.52), (.10, 4.56), (.10, 4.63), (0, 4.63)], 'steel_paint', 10, tint=(.06, .06, .07)); g.light((0, 0, 5.0), (1, .97, .92), 260., .42, 'flood'); g.coll((-.6, -.65, 0), (.6, .65, 1.))
@prop
def barrow_rack(g, lod):
    """steel barrier fence, 2 m, crowd control type"""
    g.tube([(0, -.98, .18), (0, -.98, 1.0), (0, -.88, 1.1), (0, .88, 1.1), (0, .98, 1.0), (0, .98, .18)], .019, 'galvanized', 7); g.tube([(0, -.98, .22), (0, .98, .22)], .014, 'galvanized', 5, caps=False); [g.tube([(0, y, .22), (0, y, 1.1)], .008, 'galvanized', 4, caps=False) for y in np.linspace(-.86, .86, 15)]; [g.tube([(-.3, y, .02), (0, y, .2), (.3, y, .02)], .016, 'galvanized', 5) for y in (-.8, .8)]; g.coll((-.06, -1, 0), (.06, 1, 1.1))
