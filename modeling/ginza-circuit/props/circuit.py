"""Things of the race track. Front (the side towards the track) looks along +x, length along y."""
import numpy as np
from geo import *
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
def truss(g, p0, p1, w, mat='galvanized', bay=None, r=.03, rl=.014, h=None, n=6, tint=ONE, up=(0, 0, 1), lace=True):
    """four-chord lattice beam from p0 to p1, w wide (h high)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); h = h or w; L = np.linalg.norm(p1-p0); M = frame(p0, p1-p0, np.cross(up, p1-p0) if abs(unit(p1-p0)@np.asarray(up)) < .9 else (1, 0, 0)); k = max(1, int(round(L/(bay or w))))
    with g(M):
        c = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
        for x, y in c: g.tube([(x, y, 0), (x, y, L)], r, mat, n, tint=tint)
        if lace:
            for i in range(4):
                a, b = np.array(c[i]), np.array(c[(i+1) % 4])
                for j in range(k+1):
                    z = L*j/k
                    if j in (0, k) or i % 2 == 0: g.tube([(*a, z), (*b, z)], rl, mat, 4, caps=False, tint=tint)
                    if j < k: q0, q1 = (a, b) if j % 2 else (b, a); g.tube([(*q0, z), (*q1, L*(j+1)/k)], rl, mat, 4, caps=False, tint=tint)
def post_path(top=3.62, bend=3.0, z0=1.02, lean=.32, x=-.24): return [(x, 0, z0), (x, 0, bend-.08), (x+.03, 0, bend+.04), (x+lean, 0, top)]
def mesh_cards(g, y0, y1, P, dx=.075):
    """chain-link sheet along the fence line P (x, z), both sides"""
    L = 0
    for (xa, _, za), (xb, _, zb) in zip(P[:-1], P[1:]):
        l = np.hypot(xb-xa, zb-za); q = [(xa+dx, y0, za), (xa+dx, y1, za), (xb+dx, y1, zb), (xb+dx, y0, zb)]; u = [(y0/.4, L/.4), (y1/.4, L/.4), (y1/.4, (L+l)/.4), (y0/.4, (L+l)/.4)]; n = unit((zb-za, 0, -(xb-xa))); g.quad('leaf', q, 'fence', uv=u, nrm=n); g.quad('leaf', [q[1], q[0], q[3], q[2]], 'fence', uv=[u[1], u[0], u[3], u[2]], nrm=-n); L += l
def block(g, L, lod=0, tint=(1, 1, 1)):
    """concrete barrier element: upright front, wide foot at the back, fork slots"""
    h = L/2-.006
    if lod: g.ext([(-.6, -.12), (0, -.12), (0, .16), (-.05, 1.0), (-.08, 1.03), (-.36, 1.03), (-.42, .3), (-.6, .16)], (0, -h, 0), (0, h, 0), 'concrete', tint=tint, sharp=20); return
    up = [(-.60, .115), (0, .115), (0, .16), (-.052, .985), (-.060, 1.012), (-.080, 1.028), (-.33, 1.028), (-.350, 1.018), (-.358, .995), (-.42, .32), (-.60, .19)]; ft = [(-.6, -.14), (0, -.14), (0, .115), (-.6, .115)]
    g.ext(up, (0, -h, 0), (0, h, 0), 'concrete', tint=tint, sharp=50)
    s = [(-h, -h*.62), (-h*.45, h*.45), (h*.62, h)] if L > 1.5 else [(-h, h)]
    for a, b in s: g.ext(ft, (0, a, 0), (0, b, 0), 'concrete', tint=tint)
def fence_unit(g, L, lod=0, half=False, tint=ONE):
    P = post_path() if not half else post_path(2.35, 2.0, lean=.12); h = L/2; mt = 'galvanized'
    x = P[0][0]
    if lod:
        for a, b in ((P[0], P[1]), (P[1], P[3])): g.ext([(-.04, -.05), (.04, -.05), (.04, .05), (-.04, .05)], a, b, mt, up=(1, 0, 0))
    else:
        g.ext(ibeam(.09, .1, .012, .012), P[0], (P[1][0], 0, P[1][2]+.045), mt, up=(1, 0, 0)); g.ext(ibeam(.09, .1, .012, .012), (P[1][0], 0, P[1][2]+.012), P[3], mt, up=(1, 0, .2), sharp=5)
        g.rbox((x-.10, -.11, 1.026), (x+.10, .11, 1.046), mt, .004, skip='z'); [g.bolt((x+a, b, 1.046), r=.015, h=.022) for a in (-.07, .07) for b in (-.08, .08)]
        g.ext([(-.0, 0), (.09, 0), (0, .16)], (x-.05, -.005, 1.046), (x-.05, .005, 1.046), mt)      # stiffener behind
    n = 3 if lod else 6; top = np.array(P[-1])+(.055, 0, -.02)
    g.tube([(top[0], -h, top[2]), (top[0], h, top[2])], .026, mt, n, caps=not lod); g.tube([(x+.055, -h, 1.10), (x+.055, h, 1.10)], .022, mt, n, caps=not lod)
    mesh_cards(g, -h, h, P)
    if not lod:
        for z in ((1.55, 2.0, 2.45, 2.9) if not half else (1.5, 1.95)):
            g.tube([(x+.092, -h, z), (x+.092, h, z)], .0075, 'galvanized', 4, caps=False, tint=(.8, .8, .82)); g.rbox((x+.045, -.03, z-.03), (x+.115, .03, z+.03), mt, .006)
        for s in (-1, 1):       # edge tube of the panel with lacing clips
            g.tube([(x+.055, s*(h-.05), 1.1), (x+.055, s*(h-.05), P[1][2]), (top[0], s*(h-.05), top[2])], .017, mt, 5, caps=False)
def barrier(L, half=False, fence=True):
    def f(g, lod):
        block(g, L, lod)
        if not lod:
            for y in ((-L*.3, L*.3) if L > 1.5 else ()):     # lifting loops
                t = np.linspace(0, np.pi, 6); g.tube(np.c_[t*0-.21+(.0), y+.045*np.cos(t), 1.02+.055*np.sin(t)], .008, 'steel_rust', 5, caps=False)
            if L > 1.5: g.rbox((-.27, L/2-.11, 1.029), (-.13, L/2+.09, 1.039), 'galvanized', .003, skip='z'); [g.bolt((-.2, L/2+a, 1.039), r=.016, h=.018) for a in (-.07, .05)]
        if fence: fence_unit(g, L, lod, half)
        g.coll((-.6, -L/2, 0), (0, L/2, 3.6 if fence and not half else 2.3 if half else 1.03)); g.L = L
    return f
for nm, L in (('4', 4.), ('2', 2.), ('1', 1.)):
    LIBF['barrier_fence_'+nm] = barrier(L); LIBF['barrier_low_'+nm] = barrier(L, fence=False); LIBF['barrier_half_'+nm] = barrier(L, True)
def board(sheet, name, w=3.92, h=.80, z=.17):
    def f(g, lod):
        # follows the slightly leaning front, on 12 mm battens
        a = np.arctan2(.052, .825); M = move(.012, 0, z)@rot('y', -a)
        with g(M):
            if not lod: g.rbox((0, -w/2, 0), (.012, w/2, h), 'plastic', .003, tint=(.5, .5, .5), skip='xX')
            g.face((.0125, -w/2, 0), (0, w, 0), (0, 0, h), sheet, name)
    return f
@prop
def tyrewall(g, lod):
    """three tyres deep, five high, 3 m long, with a belt in front and a net of straps"""
    rs = np.random.default_rng(5); R, W = .33, .235; n = 5
    if lod:
        g.rbox((-1.9, -1.5, 0), (-.04, 1.5, n*.2), 'rubber', .02, skip='z')
    else:
        pr = [(.20, .0), (.30, .0), (R-.012, .025), (R, .06), (R, .15), (R-.012, .19), (.30, .212), (.20, .212)]
        for i in range(4):
            for z in range(n):
                y = -1.16+i*.773+rs.uniform(-.01, .01)
                for j in (0, 1, 2):
                    if j == 1 and z < n-1: continue        # hidden ones left out
                    with g(place((-.40-j*.62, y+(.2 if j == 1 and i < 3 else 0), z*.214), rs.uniform(0, 6))): g.lathe(pr, 'rubber', 12 if j == 0 else 9, tint=(1.1, 1.1, 1.1) if (i+z) % 3 else (.8, .8, .8))
                    with g(place((-.40-j*.62, y+(.2 if j == 1 and i < 3 else 0), z*.214))): g.lathe([(.2, .212), (.2, -.002)], 'rubber', 9, tint=(.5, .5, .5))
                    if z == n-1:
                        with g(place((-.40-j*.62, y+(.2 if j == 1 and i < 3 else 0), z*.214+.06))): g.lathe([(.2, .0), (0, .0)], 'rubber', 8, tint=(.25, .25, .25))
    # belt: 12 mm conveyor rubber with bolts and a painted face
    g.rbox((-.055, -1.5, .06), (-.035, 1.5, 1.02), 'rubber', .004, tint=(1.6, 1.6, 1.6))
    g.solidquad((-.034, -1.5, .30), (0, 3., 0), (0, 0, .48), 'kerb_paint', tint=RED if 0 else (.85, .85, .83))
    if not lod:
        for y in np.linspace(-1.35, 1.35, 5):
            for z in (.16, .92): g.bolt((-.035, y, z), (1, 0, 0), .02, .012)
        for y in (-.9, .9): g.tube([(-.03, y, 1.03), (-.35, y, 1.09), (-1.65, y, 1.09), (-1.98, y, .9), (-2., y, 0)], .012, 'fabric', 4, tint=ORANGE, caps=False)
    g.coll((-1.95, -1.5, 0), (-.03, 1.5, 1.07))
@prop
def eblock(g, lod):
    """energy-absorbing barrier element, 1.5 m long: plastic shell with rubber foot, straps and skin joint"""
    B = BLUE; g.rbox((-.92, -.745, .05), (0, .745, 1.12), 'plastic', .05 if not lod else .03, tint=(.85, .85, .83), skip='z' if lod else ''); g.solidquad((.004, -.70, .42), (0, 1.4, 0), (0, 0, .32), 'plastic', tint=BLUE)
    if lod: return
    for y in (-.5, 0, .5): g.rbox((-.94, y-.035, .06), (.012, y+.035, 1.135), 'fabric', .006, tint=BLACK, skip='z')
    for y in (-.55, .55): g.rbox((-.88, y-.1, -.02), (-.06, y+.1, .05), 'rubber', .01)
    for y in (-.25, .25): g.tube([(-.46, y-.09, 1.12), (-.46, y-.07, 1.17), (-.46, y+.07, 1.17), (-.46, y+.09, 1.12)], .012, 'rubber', 6)
    for z in (.2, .95): [g.bolt((.0, y, z), (1, 0, 0), .022, .012, 'plastic', tint=BLACK) for y in (-.62, .62, -.25, .25)]
    g.coll((-.92, -.75, 0), (.01, .75, 1.13))
@prop
def gate(g, lod):
    """removable opening 4 m wide: two steel leaves with mesh between heavy posts"""
    P = [(0, 0, .14), (0, 0, 2.5)]
    for s in (-1, 1):
        g.rbox((-.24, s*1.99-.07, 0), (-.10, s*1.99+.07, 2.75), 'steel_paint', .008, tint=YELLOW)
        for z in (.4, 1.4, 2.3): g.cyl((-.08, s*1.88, z-.07), (-.08, s*1.88, z+.07), .022, 'galvanized', 8)
        a, b = s*1.86, s*.02
        for z in (.16, 1.05, 2.5): g.tube([(-.08, a, z), (-.08, b, z)], .026, 'galvanized', 8 if not lod else 4)
        for y in (a, b): g.tube([(-.08, y, .14), (-.08, y, 2.52)], .026, 'galvanized', 8 if not lod else 4)
        g.rbox((-.072, min(a, b)+.03, .19), (-.06, max(a, b)-.03, 1.02), 'steel_paint', .003, tint=WHITE); g.rbox((-.10, min(a, b)+.03, .19), (-.088, max(a, b)-.03, 1.02), 'steel_paint', .003, tint=WHITE)
        for k in range(5): y = min(a, b)+.06+k*.36; g.ext([(y, .2), (y+.18, .2), (y+.36, 1.0), (y+.18, 1.0)] if s > 0 else [(y+.18, .2), (y+.36, .2), (y+.18, 1.0), (y, 1.0)], (-.0585, 0, 0), (-.0575, 0, 0), 'kerb_paint', tint=RED) if 0 else g.solidquad((-.0585, y, .2), (0, .17, 0), (0, 0, .8), 'kerb_paint', tint=RED)
        mesh_cards(g, min(a, b), max(a, b), [(-.155, 0, 1.05), (-.155, 0, 2.5)])
    if not lod:
        g.rbox((-.05, -.09, 1.0), (-.02, .09, 1.1), 'steel_paint', .006, tint=BLACK); g.tube([(-.02, -.07, 1.05), (.03, -.07, 1.05), (.03, .07, 1.05), (-.02, .07, 1.05)], .01, 'chrome', 6)
        for s in (-1, 1): g.cyl((-.08, s*.12, .0), (-.08, s*.12, .3), .012, 'galvanized', 6)
        g.wire((-.04, -.05, 1.0), (-.04, .05, 1.0), .1, .006, 'galvanized')
    g.coll((-.24, -2.06, 0), (-.02, 2.06, 2.75))
@prop
def startgantry(g, lod):
    """over the full width: lattice towers at y = +-9, beam with banner and the start lights; front looks at the cars that arrive"""
    Y = 9.1; T = DARK
    for s in (-1, 1):
        truss(g, (0, s*Y, .32), (0, s*Y, 7.2), .62, 'galvanized', .8, .032, .015, n=6 if not lod else 3, lace=True)
        g.rbox((-.9, s*Y-.75, 0), (.9, s*Y+.75, .34), 'concrete', .015, skip='z'); [g.rbox((a*.31-.09, s*Y+b*.31-.09, .34), (a*.31+.09, s*Y+b*.31+.09, .36), 'galvanized', .003, skip='z') for a in (-1, 1) for b in (-1, 1)]
        g.face((.33, s*Y-.29, 1.2), (0, .58, 0), (0, 0, 3.6), 'race', 'flag_kurogane'); g.solidquad((.324, s*Y+.29, 1.2), (0, -.58, 0), (0, 0, 3.6), 'fabric', tint=(.6, .42, .05))
        g.coll((-.9, s*Y-.75, 0), (.9, s*Y+.75, .34)); g.coll((-.35, s*Y-.35, 0), (.35, s*Y+.35, 7.2))
    truss(g, (0, -Y-.3, 6.45), (0, Y+.3, 6.45), .7, 'galvanized', .75, .032, .015, h=1.1, n=6 if not lod else 3)
    # banner cases front and back
    g.rbox((.36, -7.4, 5.86), (.42, 7.4, 7.04), 'steel_paint', .008, tint=DARK); g.face((.424, -7.35, 5.9), (0, 14.7, 0), (0, 0, 1.1), 'race', 'gantry_start', glow=3.0)
    g.rbox((-.42, -7.4, 5.86), (-.36, 7.4, 7.04), 'steel_paint', .008, tint=DARK); g.face((-.424, 7.35, 5.9), (0, -14.7, 0), (0, 0, 1.1), 'race', 'gantry_start', glow=3.0)
    # start lights: five black cases with two red lamps and one green
    for y in np.linspace(-2.4, 2.4, 5):
        g.rbox((.10, y-.24, 4.72), (.32, y+.24, 5.72), 'steel_paint', .02, tint=BLACK); g.tube([(.2, y, 5.7), (.2, y, 5.95)], .025, 'galvanized', 6)
        for k, z in enumerate((5.52, 5.22, 4.92)):
            with g(frame((.32, y, z), (1, 0, 0))):
                if not lod: g.lathe([(.125, -.01), (.125, .09), (.118, .09), (.118, .0)], 'plastic', 14, tint=BLACK)
                g.lathe([(.112, .004), (.10, .012), (0, .02)], 'plastic', 14 if not lod else 8, tint=(1., .03, .02) if k < 2 else (.02, .25, .12), glow=9. if k < 2 and lod >= 0 else .15)
        g.light((.55, y, 5.35), (1, .05, .03), 3., .12, 'signal')
    for y in np.linspace(-6.3, 6.3, 6):     # downlights
        g.rbox((-.12, y-.3, 5.78), (.12, y+.3, 5.86), 'steel_paint', .01, tint=BLACK); g.solidquad((-.1, y+.28, 5.778), (0, -.56, 0), (.2, 0, 0), 'plastic', tint=COOL, glow=22.); g.light((0, y, 5.7), COOL, 170., .25, 'led', (0, 0, -1), 130)
    if not lod:
        for s in (-1, 1): g.tube([(-.2, s*(Y-.33), 6.), (-.2, s*(Y-.36), 1.4), (-.25, s*(Y-.4), .36)], .016, 'rubber', 5, caps=False); g.rbox((-.55, s*Y-.2, .34), (-.36, s*Y+.2, .95), 'steel_paint', .012, tint=GREY)

for q in ('kurogane', 'hinode', 'kizami', 'suzuran', 'tomaru', 'amatsu', 'optika8', 'paripari', 'ondori', 'mitsutsuji', 'kumonet', 'tsukishiro'): LIBF['board_'+q] = board('race', 'board_'+q, 3.96, .90, .10)
