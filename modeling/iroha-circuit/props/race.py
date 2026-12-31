"""Race things on the cross-section of the mountain road: own pieces and those taken over from Ginza. python3 race.py [name ...]"""
from kit import *
import circuit, pit, big, extra
from circuit import truss
from road import build, plate, post, nobori
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
SP = ('kurogane', 'hinode', 'kizami', 'suzuran', 'tomaru', 'amatsu', 'optika8', 'paripari', 'ondori', 'mitsutsuji', 'kumonet', 'tsukishiro')
def gantry(front, back, lights):
    """portal over the narrow road: lattice legs at y = +-4.75, clear height 5.2 m; front looks at the cars that arrive"""
    def f(g, lod):
        Y = 4.75; T = DARK; n = 6 if not lod else 3
        for s in (-1, 1):
            truss(g, (0, s*Y, -.1), (0, s*Y, 6.9), .46, 'galvanized', .8, .03, .014, n=n, lace=True); g.rbox((-1.05, s*Y-.36, -.5), (1.05, s*Y+.36, .22), 'concrete', .015, skip='z'); [g.rbox((a*.23-.07, s*Y+b*.23-.07, .22), (a*.23+.07, s*Y+b*.23+.07, .24), 'galvanized', .003, skip='z') for a in (-1, 1) for b in (-1, 1)] if not lod else None
            z0 = 1.0; u = item('iroha', 'flag_iroha'); g.face((.258, s*Y-.26, z0), (0, .52, 0), (0, 0, 1.56), 'iroha', 'flag_iroha'); g.solidquad((.252, s*Y+.26, z0), (0, -.52, 0), (0, 0, 1.56), 'fabric', tint=(.5, .5, .5)); g.coll((-1.05, s*Y-.36, 0), (1.05, s*Y+.36, .22)); g.coll((-.3, s*Y-.3, 0), (.3, s*Y+.3, 6.9))
        truss(g, (0, -Y-.26, 6.15), (0, Y+.26, 6.15), .56, 'galvanized', .75, .03, .014, h=.95, n=n)
        w = 8.8; h = w/10; z = 5.55; g.rbox((.29, -w/2-.05, z-.04), (.34, w/2+.05, z+h+.04), 'steel_paint', .008, tint=T); g.face((.344, -w/2, z), (0, w, 0), (0, 0, h), 'iroha', front); g.rbox((-.34, -w/2-.05, z-.04), (-.29, w/2+.05, z+h+.04), 'steel_paint', .008, tint=T); g.face((-.344, w/2, z), (0, -w, 0), (0, 0, h), 'iroha', back)
        if lights:
            for y in np.linspace(-1.6, 1.6, 5):
                g.rbox((.08, y-.2, 4.62), (.28, y+.2, 5.44), 'steel_paint', .02, tint=BLACK); g.tube([(.18, y, 5.42), (.18, y, 5.75)], .022, 'galvanized', 6)
                for k, zz in enumerate((5.28, 5.03, 4.78)):
                    with g(frame((.28, y, zz), (1, 0, 0))):
                        if not lod: g.lathe([(.105, -.01), (.105, .08), (.098, .08), (.098, .0)], 'plastic', 14, tint=BLACK)
                        g.lathe([(.094, .004), (.085, .012), (0, .02)], 'plastic', 14 if not lod else 7, tint=(1., .03, .02) if k < 2 else (.02, .25, .12), glow=9. if k < 2 else .15)
        if not lod:
            for s in (-1, 1): g.tube([(-.2, s*(Y-.28), 5.9), (-.2, s*(Y-.3), 1.4), (-.25, s*(Y-.35), .24)], .014, 'rubber', 5, caps=False); g.rbox((-.5, s*Y-.18, .22), (-.33, s*Y+.18, .8), 'steel_paint', .012, tint=GREY)
    return f
LIBF['startgantry'] = gantry('gantry_start', 'gantry_back', True)
CR = lambda d, h=3.72: .05*(1-min(abs(d)/h, 1)**1.6)      # cross fall of the road, as in ground/road.py
def paint(g, x0, x1, d0, d1, up=.010, name=None, n=1, tint=(.92, .92, .9)):
    """painted patch on the crowned road"""
    ds = np.linspace(d0, d1, n+1)
    for a, b in zip(ds[:-1], ds[1:]):
        q = [(x0, a, CR(a)+up), (x1, a, CR(a)+up), (x1, b, CR(b)+up), (x0, b, CR(b)+up)]
        if name: u = item('race', name)['uv']; f = lambda d: u[0]+(u[2]-u[0])*(d-d0)/(d1-d0); g.quad('sign', q, 'race', uv=[(f(a), u[1]), (f(a), u[3]), (f(b), u[3]), (f(b), u[1])], nrm=(0, 0, 1.))
        else: g.quad('solid', q, 'line_white', tint=tint, nrm=(0, 0, 1.))
@prop
def startline(g, lod):
    """chequered band across the road with a white line; +x = against the travel"""
    paint(g, -.62, 0, -3.42, 3.42, .012, 'chequer', 12); paint(g, .10, .22, -3.42, 3.42, .012, None, 12)
def gridmark(s):
    def f(g, lod):
        d = 1.72*s; paint(g, -.10, .06, d-1.1, d+1.1, .011, None, 4); [paint(g, .06, 1.1, d+e*1.1-(.06 if e > 0 else -.0), d+e*1.1+(.0 if e > 0 else .06), .011) for e in (-1, 1)]
    return f
LIBF['gridmark_l'] = gridmark(-1); LIBF['gridmark_r'] = gridmark(1)
def grid(k):
    """starting position on a post beside the gutter, readable from the car"""
    def f(g, lod): post(g, 0, 1.35, .024); plate(g, 0, 0, .80, .52, .52, 'race', 'num_%d' % k)
    return f
for i in range(1, 17): LIBF['grid_%d' % i] = grid(i)
@prop
def tyres(g, lod):
    """wall one tyre deep, four high, 3 m long, with a painted belt; body from -.72 to 0"""
    rs = np.random.default_rng(5); R, n = .33, 4; pr = [(.20, .0), (.30, .0), (R-.012, .025), (R, .06), (R, .15), (R-.012, .19), (.30, .212), (.20, .212)]
    if lod: g.rbox((-.70, -1.49, 0), (-.04, 1.49, n*.213), 'rubber', .06, tint=(1., 1., 1.))
    else:
        for i in range(4):
            for z in range(n):
                y = -1.15+i*.768+rs.uniform(-.012, .012); x = -.385+rs.uniform(-.012, .012)
                with g(place((x, y, z*.214), rs.uniform(0, 6))): g.lathe(pr, 'rubber', 12, tint=(1.1, 1.1, 1.1) if (i+z) % 3 else (.8, .8, .8))
                if z == n-1:
                    with g(place((x, y, z*.214))): g.lathe([(.2, .212), (.2, .05), (0, .05)], 'rubber', 9, tint=(.35, .35, .35))
    C_ = (.62, .035, .03); g.rbox((-.052, -1.5, .06), (-.034, 1.5, .84), 'rubber', .004, tint=(1.6, 1.6, 1.6)); [g.solidquad((-.0335, -1.5+.75*i, .08), (0, .75, 0), (0, 0, .74), 'kerb_paint', tint=C_ if i % 2 else (.85, .85, .83)) for i in range(4)]
    if not lod: [g.tube([(-.034, y, .90), (-.38, y, .90), (-.735, y, .80), (-.735, y, .05)], .011, 'fabric', 4, tint=ORANGE, caps=False) for y in (-.77, .77)]
    g.coll((-.72, -1.5, 0), (-.03, 1.5, .87))
@prop
def foam(g, lod):
    """soft block 2 m long in a tarpaulin cover, laced to its neighbour"""
    g.rbox((-.62, -.995, .02), (0, .995, 1.06), 'tarp', .05 if not lod else .03, tint=(.72, .05, .04), skip='z' if lod else ''); g.face((.003, -.93, .32), (0, 1.86, 0), (0, 0, .465), 'iroha', 'board_iroha')
    if not lod:
        for y in (-.98, .98): [g.lathe([(.02, 0), (.02, .01)], 'chrome', 6) if 0 else g.bolt((.0, y-.05*np.sign(y), z), (1, 0, 0), .016, .006, 'chrome') for z in (.15, .38, .62, .9)]
        for y in (-.5, .5): g.tube([(-.31, y-.12, 1.06), (-.31, y-.08, 1.12), (-.31, y+.08, 1.12), (-.31, y+.12, 1.06)], .012, 'fabric', 4, tint=BLACK)
    g.coll((-.62, -1., 0), (0, 1., 1.06))
def railcloth(q):
    """sponsor cloth 3 m tied to the guard rail (origin on the ground under the beam's face)"""
    def f(g, lod):
        w, h = 2.96, .66; m = 5 if not lod else 2; ys = np.linspace(-w/2, w/2, m); a, b, c, d = item('race', 'board_'+q)['uv']; x = .012+.012*np.sin(np.arange(m)*2.2+len(q))
        for i in range(m-1):
            Q = np.array([(x[i], ys[i], .06), (x[i+1], ys[i+1], .06), (x[i+1], ys[i+1], .06+h), (x[i], ys[i], .06+h)]); u0, u1 = a+(c-a)*i/(m-1), a+(c-a)*(i+1)/(m-1); n = unit(np.cross(Q[1]-Q[0], Q[3]-Q[0])); g.quad('sign', Q, 'race', uv=[(u0, b), (u1, b), (u1, d), (u0, d)], nrm=n); g.quad('solid', Q[::-1]-(.006, 0, 0), 'tarp', tint=(.7, .7, .7), nrm=-n)
        if not lod: [g.tube([(.012, y, .70), (-.03, y, .74), (-.06, y, .69)], .006, 'fabric', 3, caps=False, tint=WHITE) for y in ys[::2]]
    return f
for q in SP: LIBF['rail_'+q] = railcloth(q)
def hangcloth(name, w, h, z):
    """printed cloth hung on a wall by ropes; the wall leans back .22 per metre"""
    def f(g, lod):
        m = 9 if not lod else 3; ys = np.linspace(-w/2, w/2, m); a, b, c, d = item('iroha', name)['uv']; wv = .02*np.sin(np.arange(m)*1.9)+.05; X = lambda zz: -.22*zz
        for i in range(m-1):
            Q = np.array([(X(z)+wv[i], ys[i], z), (X(z)+wv[i+1], ys[i+1], z), (X(z+h)+wv[i+1]*.6, ys[i+1], z+h), (X(z+h)+wv[i]*.6, ys[i], z+h)]); u0, u1 = a+(c-a)*i/(m-1), a+(c-a)*(i+1)/(m-1); g.quad('sign', Q, 'iroha', uv=[(u0, b), (u1, b), (u1, d), (u0, d)])
        for y in np.linspace(-w/2, w/2, 5): g.tube([(X(z+h)+.04, y, z+h), (X(z+h)-.10, y, z+h+.45)], .006, 'fabric', 3, caps=False, tint=WHITE)
    return f
for q in ('uphill', 'downhill', 'lake'): LIBF['cloth_'+q] = hangcloth('banner_'+q, 8., .8, 1.1)
def ministand(col, ad):
    """small grandstand 6 m wide, five rows on long scaffold legs that reach down a slope; front edge at x = 0 looking to +x, deck 0.5 m up"""
    def f(g, lod):
        W, n, RO, RI, N0 = 6., 5, .78, .36, .5; D = .95+n*RO; al = 'galvanized'; s = 6 if not lod else 3; Y = (-3, -1, 1, 3) if not lod else (-3, 3); X = [-.08, -1.3, -2.6, -3.9, -D+.05]; top = lambda x: N0+max(0, min(n-1, int((-x-.95)//RO)+(1 if -x > .95 else 0)-0))*RI
        for y in Y:
            for x in X: g.tube([(x, y, -6.5), (x, y, top(x)-.05)], .024, al, s, caps=False)
            for z in (.05, -1.5, -3., -4.5): g.tube([(X[0], y, z), (X[-1], y, z)], .02, al, s-1 if s > 3 else 3, caps=False)
            if not lod: [g.tube([(X[i], y, -1.5*k-1.45), (X[i+1], y, -1.5*k)], .018, al, 4, caps=False) for i in range(4) for k in range(-0, 4) if (i+k) % 2]
            for x, z0 in ((-.05, N0), (-D+.05, N0+(n-1)*RI)): g.tube([(x, y, z0-.05), (x, y, z0+1.1)], .02, al, s-1 if s > 3 else 3)
        for x in X:
            for z in (.05, -1.5, -3., -4.5): g.tube([(x, -3, z), (x, 3, z)], .02, al, s-1 if s > 3 else 3, caps=False)
        g.rbox((-.95, -3, N0-.05), (0, 3, N0), 'metal_perf', .004)
        for i in range(n):
            x1 = -.95-i*RO; z = N0+i*RI; g.rbox((x1-RO, -3, z-.045), (x1, 3, z), 'metal_perf', .003); xs = x1-.40
            if i: g.solidquad((x1, -3, z-RI), (0, 6, 0), (0, 0, RI-.045), 'metal_panel', tint=(.55, .57, .6)); g.solidquad((x1-.006, 3, z-RI), (0, -6, 0), (0, 0, RI-.045), 'metal_panel', tint=(.45, .47, .5))
            g.rbox((xs-.15, -2.0, z+.40), (xs+.15, 2.95, z+.445), 'wood' if col is None else 'plastic', .008, tint=(.62, .50, .38) if col is None else col)
            if not lod: [g.tube([(xs, y, z), (xs, y, z+.40)], .018, al, 4, caps=False) for y in (-1.8, .5, 2.7)]
            if i: g.rbox((x1-.0, -2.95, z-RI), (x1+.28, -2.15, z-RI/2), 'metal_perf', .004, skip='z')
        for x, z0 in ((-.05, N0), (-D+.05, N0+(n-1)*RI)):
            for z in ((.55, 1.1) if not lod else (1.1,)): g.tube([(x, -3, z0+z), (x, 3, z0+z)], .02, al, s-1 if s > 3 else 3, caps=False)
        for y in (-3, 3):
            for z in ((.55, 1.1) if not lod else (1.1,)): g.tube([(-.05, y, N0+z), (-.95, y, N0+z), (-D+.05, y, N0+(n-1)*RI+z)], .02, al, s-1 if s > 3 else 3, caps=False)
        g.rbox((-.030, -3, .02), (-.022, 3, N0+1.05), 'tarp', .003, tint=(.05, .055, .065)); g.face((-.0205, -2.55, .32), (0, 5.1, 0), (0, 0, 5.1/4.4*.9), 'race', ad); g.rbox((-D+.02, -3, N0+(n-1)*RI-.4), (-D+.03, 3, N0+(n-1)*RI+1.08), 'tarp', .003, tint=(.05, .055, .065)); g.coll((-D, -3, -1), (0, 3, N0+1.)); g.coll((-D, -3, -1), (-D/2, 3, N0+1.6))
        for y0 in ((-3,) if not lod else ()):      # steps at the side
            for i in range(3): g.rbox((-.85, y0-.30*(3-i), .0), (-.1, y0-.30*(2-i), N0/3*(i+1)-.02), 'metal_perf', .004, skip='z')
    return f
LIBF['ministand_wood'] = ministand(None, 'board_ondori'); LIBF['ministand_blue'] = ministand((.03, .13, .40), 'board_amatsu'); LIBF['ministand_red'] = ministand((.55, .035, .03), 'board_hinode')
@prop
def marshal_deck(g, lod):
    """scaffold table for a marshal post on falling ground: top at 0, legs to -5 m"""
    s = 6 if not lod else 3; X = (-.95, .0, .75); Y = (-1.3, 1.3)
    for x in X:
        for y in Y: g.tube([(x, y, -5.), (x, y, -.03)], .024, 'galvanized', s, caps=False)
        for z in (-.12, -1.6, -3.1): g.tube([(x, -1.3, z), (x, 1.3, z)], .02, 'galvanized', s-1 if s > 3 else 3, caps=False)
    for y in Y:
        for z in (-.12, -1.6, -3.1): g.tube([(-.95, y, z), (.75, y, z)], .02, 'galvanized', s-1 if s > 3 else 3, caps=False)
        if not lod: [g.tube([(-.95, y, z-1.4), (.75, y, z)], .018, 'galvanized', 4, caps=False) for z in (-.12, -1.6)]
    for i in range(6): g.rbox((-1.0+i*.30, -1.42, -.05), (-.715+i*.30, 1.42, .0), 'wood', .005, tint=(.70, .58, .45)) if not lod else None
    if lod: g.rbox((-1., -1.42, -.05), (.8, 1.42, 0), 'wood', .005, tint=(.70, .58, .45))
    g.coll((-1., -1.42, -.2), (.8, 1.42, 0))
@prop
def orange_board(g, lod):
    """fluorescent board with the number plate's bracket, on a post beside a marshal post"""
    post(g, 0, 1.9, .028); g.rbox((-.012, -.32, 1.12), (.0, .32, 1.76), 'steel_paint', .003, tint=(1., .30, .02)); g.rbox((-.018, -.35, 1.09), (-.012, .35, 1.79), 'steel_paint', .003, tint=BLACK)
@prop
def tent_deck(g, lod):
    """timber floor on blocks under a garage tent, 5.15 x 6.4 m; top at 0, skirt to -1.5 m; front edge at x = 0"""
    g.rbox((-6.4, -2.575, -.10), (0, 2.575, -.003), 'wood', .006, tint=(.66, .56, .45)); g.solidquad((-.02, -2.575, -.75), (0, 5.15, 0), (0, 0, .65), 'wood', tint=(.40, .34, .28)); g.solidquad((-6.38, 2.575, -1.5), (0, -5.15, 0), (0, 0, 1.4), 'wood', tint=(.40, .34, .28))
    for s in (-1, 1): g.solidquad((-6.4, -2.56, -1.5), (6.4, 0, 0), (0, 0, 1.4), 'wood', tint=(.40, .34, .28)) if s < 0 else g.solidquad((0, 2.56, -1.5), (-6.4, 0, 0), (0, 0, 1.4), 'wood', tint=(.40, .34, .28))
    if not lod: [g.solidquad((-6.35+.32*i, -2.57, .0005), (.012, 0, 0), (0, 5.14, 0), 'wood', tint=(.16, .13, .11)) for i in range(20)]
    g.coll((-6.4, -2.575, -1.5), (0, 2.575, 0))
# ---- taken over from Ginza
TAKE = {**{k: v for k, v in pit.LIBF.items() if k.startswith(('garage_', 'pitstand_', 'marshal_', 'light_', 'tool_chest')) or k in ('tyre_rack', 'tyre_stack', 'jack', 'trolley', 'generator', 'cable_ramp', 'tv_tower', 'tv_crane', 'water_barrier', 'podium')},
        **{k: v for k, v in big.LIBF.items() if k.startswith(('truck_', 'van_')) or k in ('screen_a', 'screen_b', 'flightcases', 'light_tower', 'barrow_rack')}, **{k: v for k, v in extra.LIBF.items() if k.startswith(('feather_', 'cables_')) or k in ('sandbags', 'bag_pile', 'pallet_panels', 'stall', 'sweep_kit')}, 'eblock': circuit.LIBF['eblock']}
TAKE.pop('podium', None)
def our_screen(nm):
    def f(g, lod):
        g.face = lambda p, u, v, sh, k, **q: type(g).face(g, p, u, v, *(('iroha_led', nm) if sh == 'ads' else (sh, k)), **q)
        try: big.led_screen('led_city')(g, lod)
        finally: del g.face
    return f
TAKE['screen_a'] = our_screen('led_iroha'); TAKE['screen_b'] = our_screen('led_map')
for k, v in TAKE.items(): LIBF.setdefault(k, v)
LIBF.pop('garage_board', None)
if __name__ == '__main__': build(LIBF, sys.argv[1:])
