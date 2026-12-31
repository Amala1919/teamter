"""Things beside a mountain road. Front = +x (towards who should read it), origin on the ground. python3 road.py [name ...]"""
from kit import *
import fnmatch
from street import plate, vending, bench_iron, bench_granite, bin_pair, phone_booth, cone, cone_bar
from circuit import mesh_cards
from extra import toilet_cabin
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
IR = sheets()['iroha']['items']; GAL = 'galvanized'; BROWN = (.16, .09, .05)
def post(g, y, h, r=.03, x=-.045, mat=GAL, tint=ONE, z0=-.8, n=7, cap=True): g.tube([(x, y, z0), (x, y, h)], r, mat, n, caps=False, tint=tint); cap and g.lathe if 0 else None; g.quad('solid', [(x-r*.7, y-r*.7, h), (x+r*.7, y-r*.7, h), (x+r*.7, y+r*.7, h), (x-r*.7, y+r*.7, h)], mat, tint=tint); g.caps((x, y, 0), (x, y, h), r+.01)
def clamps(g, y, zs, r=.03): [g.rbox((-.085, y-.045, z-.018), (-.006, y+.045, z+.018), GAL, .003) for z in zs] if not g.coarse else None
def sign(sheet, name, w, h, z, posts=(0.,), r=.03, back=True, frame_=None):
    """flat sign on one or two posts, its lower edge at z"""
    def f(g, lod):
        plate(g, 0, 0, z, w, h, sheet, name)
        for y in posts: post(g, y*w, z+h-.04, r); clamps(g, y*w, (z+h*.22, z+h*.78), r)
        if frame_: [g.rbox((-.02, y0, z0), (.02, y1, z1), 'wood', .006, tint=frame_) for y0, y1, z0, z1 in ((-w/2-.05, w/2+.05, z-.05, z), (-w/2-.05, w/2+.05, z+h, z+h+.05), (-w/2-.05, -w/2, z, z+h), (w/2, w/2+.05, z, z+h))]
    return f
def kana(k):
    """letter board of a bend: tall plate on two posts, the bend number below"""
    def f(g, lod):
        plate(g, 0, 0, 1.25, .9, 1.2, 'iroha', 'kana_%02d' % k); plate(g, 0, 0, .74, .6, .45, 'iroha', 'turn_%02d' % k)
        for y in (-.24, .24): post(g, y, 2.38, .032); clamps(g, y, (.96, 1.5, 2.2))
        for z in (1.45, 2.25): g.rbox((-.05, -.42, z-.02), (-.013, .42, z+.02), GAL, .003) if not lod else None
    return f
for k in range(1, 49): LIBF['kana_%02d' % k] = kana(k)
for c in ('red', 'yellow'):
    for s in 'lr': LIBF[f'chev_{c}_{s}'] = sign('iroha', f'chevron_{c}_{s}', .6, .75, .78); LIBF[f'chevw_{c}_{s}'] = sign('iroha', f'chevron_{c}_wide_{s}', 2.4, .6, .82, (-.36, .36))
def diamond(name, sub=None):
    """yellow warning sign, corner down"""
    def f(g, lod):
        z = 1.95; w = .80; P = [(0, -w/2, z+w/2), (0, 0, z), (0, w/2, z+w/2), (0, 0, z+w)]; g.shape((.0015, -w/2, z), (0, w, 0), (0, 0, w), 'iroha', name, [(0, .5), (.5, 0), (1, .5), (.5, 1)]); b = np.array(P)-(.012, 0, 0); g.quad('solid', b[::-1] if np.cross(b[1]-b[0], b[2]-b[0])[0] > 0 else b, GAL, tint=(.8, .8, .8))
        for i in range(4): a, c = np.array(P[i]), np.array(P[(i+1) % 4]); q = np.array([a, c, c-(.012, 0, 0), a-(.012, 0, 0)]); n = np.cross(q[1]-q[0], q[2]-q[0]); o = (a+c)/2-(0, 0, z+w/2); g.quad('solid', q if n@o > 0 else q[::-1], GAL)
        post(g, 0, z+w-.10, .032); clamps(g, 0, (z+.22, z+.58), .032)
        if sub: plate(g, 0, 0, z-.44, .60, .40, 'iroha', sub)
    return f
for n in ('hairpin_l', 'hairpin_r', 'curve_l', 'curve_r', 's_l', 's_r', 'winding'): LIBF['bend_'+n] = diamond('bend_'+n)
for n in ('rocks', 'slope', 'monkey', 'ice'): LIBF['warn_'+n] = diamond('warn_'+n)
for n in IR:
    if n.startswith('height_'): LIBF[n] = sign('iroha', n, .8, .56, 1.45)
    if n.startswith('km_'): LIBF[n] = sign('iroha', n, .3, .45, .62, r=.022)
    if n.startswith('place_'): LIBF[n] = sign('iroha', n, 2.4, .8, 1.75, (-.36, .36), .045, frame_=BROWN)
    if n.startswith('notice_'): LIBF[n] = sign('iroha', n, .9, .6, 1.15, (-.3, .3))
    if n.startswith('dist_'): LIBF['i'+n] = sign('iroha', n, .8, 1.1 if IR[n]['h'] > IR[n]['w'] else .8*IR[n]['h']/IR[n]['w'], .95, (-.3, .3))
for n, w, h, z in (('notice_bear', .9, .9, 1.1), ('notice_litter', .6, .8, 1.0), ('notice_chain', 1.2, .6, 1.6), ('notice_winter', 1.2, .6, 1.6), ('park_p', .6, .6, 2.0), ('park_board', 1.6, .9, 1.3), ('toilet', .6, .6, 2.0), ('view_board', 1.6, .6, 1.1), ('menu_board', .6, .9, .25)): LIBF['r_'+n] = sign('rest', n, w, h, z, (-.36, .36) if w > .7 else (0.,))
def place_post(n):
    """square timber post with the name cut in, slanted top"""
    def f(g, lod):
        g.ext([(-.16, -.3), (.16, -.3), (.16, 1.86), (0, 1.96), (-.16, 1.86)], (.16, 0, 0), (-.16, 0, 0), 'wood', tint=(.62, .48, .36)); g.face((.162, -.15, .2), (0, .3, 0), (0, 0, 1.6), 'iroha', n); g.face((-.162, .15, .2), (0, -.3, 0), (0, 0, 1.6), 'iroha', n); g.rbox((-.3, -.3, -.2), (.3, .3, .08), 'granite_rough', .02, skip='z'); g.coll((-.17, -.17, 0), (.17, .17, 1.95))
    return f
for n in ('post_chuzenjiko', 'post_kegon', 'post_akechidaira'): LIBF[n] = place_post(n)
@prop
def km_map(g, lod):
    """big map of the course under a small roof"""
    sign('iroha', 'course_map', 2.4, 1.8, .75, (-.47, .47), .05, frame_=BROWN)(g, lod); g.ext([(-.42, 0), (0, .24), (.42, 0), (.42, .05), (0, .30), (-.42, .05)], (0, -1.55, 2.68), (0, 1.55, 2.68), 'roof', tint=(.45, .38, .34))
def mirror(k):
    """orange road mirror: post bent forward, convex glass 0.8 m in a hooded pan"""
    def f(g, lod):
        O = (.92, .27, .02); n = 10 if lod else 20
        def head(M):
            with g(M):
                g.lathe([(0, -.13), (.22, -.11), (.40, -.02), (.42, .0), (.42, .035), (.405, .035)], 'steel_paint', n, tint=O); R = 1.1; a = np.linspace(.402, 0, 5 if not lod else 3); z = .012+np.sqrt(R*R-a*a)-np.sqrt(R*R-.402**2); g.lathe([(r, zz) for r, zz in zip(a, z)], 'chrome', n)
                q = np.linspace(-1.25, 1.25, 9 if not lod else 5); V = []      # hood over the upper half
                for t in q: V += [(.425*np.cos(t), .425*np.sin(t), .0), (.425*np.cos(t), .425*np.sin(t), .10+.10*np.cos(t))]
                V = np.array(V); T = [(2*i, 2*i+2, 2*i+3) for i in range(len(q)-1)]+[(2*i, 2*i+3, 2*i+1) for i in range(len(q)-1)]; N = V*(1, 1, 0); N = N/np.linalg.norm(N, axis=1)[:, None]; g.add('solid', V, T, V[:, 1:], 'steel_paint', nrm=N, tint=O); g.add('solid', V-N*.006, np.array(T)[:, ::-1], V[:, 1:], 'steel_paint', nrm=-N, tint=O)
        g.tube([(-.18, 0, -1.9), (-.18, 0, 2.55 if k == 2 else 2.2), (-.18, 0, 3.0 if k == 2 else 2.62)], .045, 'steel_paint', 9 if not lod else 4, tint=O); g.lathe([(.05, 0), (0, .02)], 'steel_paint', 6, tint=O) if 0 else None; g.rbox((-.4, -.22, -2.1), (.04, .22, .04), 'concrete', .01, skip='z'); g.caps((-.18, 0, 0), (-.18, 0, 2.6), .06)
        for i in range(k):
            z = 2.35+.0*i if k == 1 else 2.55; ya = 0 if k == 1 else (-.62, .62)[i]; yaw = 0 if k == 1 else (-.55, .55)[i]
            head(place((0, ya, z), yaw)@rot('y', np.pi/2+.13)@rot('z', np.pi)); g.tube([(-.18, 0, z), (-.10, ya, z)], .022, 'steel_paint', 5, tint=O) if k == 2 else None; g.rbox((-.2, ya-.03, z-.05), (-.07, ya+.03, z+.05), GAL, .004)
    return f
LIBF['mirror_1'] = mirror(1); LIBF['mirror_2'] = mirror(2)
@prop
def deline(g, lod):
    """white marker post with an orange reflector to the front and a white one to the back"""
    g.tube([(0, 0, -.3), (0, 0, .86)], .032, 'plastic', 7 if not lod else 4, caps=False, tint=(.86, .86, .84)); g.lathe([(.032, .86), (.0, .885)], 'plastic', 7 if not lod else 4, tint=(.86, .86, .84)); a = np.arange(8)*np.pi/4; R = np.c_[.5+.46*np.cos(a), .5+.46*np.sin(a)]
    g.rbox((-.012, -.055, .70), (.034, .055, .81), 'plastic', .004, tint=(.2, .2, .2)); g.shape((.0355, -.05, .705), (0, .10, 0), (0, 0, .10), 'way', 'refl', R); g.shape((-.0135, .05, .705), (0, -.10, 0), (0, 0, .10), 'way', 'reflw', R)
    g.caps((0, 0, 0), (0, 0, .85), .04)
@prop
def rail_refl(g, lod):
    """reflector on top of the guard rail beam (origin on the ground under the beam)"""
    a = np.arange(8)*np.pi/4; R = np.c_[.5+.46*np.cos(a), .5+.46*np.sin(a)]; g.rbox((-.005, -.02, .66), (.005, .02, .76), GAL, .001); g.rbox((-.012, -.05, .73), (.012, .05, .83), 'plastic', .003, tint=(.85, .85, .83)); g.shape((.0135, -.05, .73), (0, .10, 0), (0, 0, .10), 'way', 'refl', R); g.shape((-.0135, .05, .73), (0, -.10, 0), (0, 0, .10), 'way', 'reflw', R)
@prop
def snowpole(g, lod):
    """red and white pole that shows the road edge in snow"""
    z = np.linspace(-.2, 2.6, 8)
    for i in range(7): g.tube([(0, 0, z[i]), (0, 0, z[i+1])], .021, 'steel_paint', 6 if not lod else 3, caps=False, tint=(.72, .04, .03) if i % 2 == 0 else WHITE)
    g.lathe([(.021, 2.6), (0, 2.62)], 'steel_paint', 6, tint=(.72, .04, .03)); g.caps((0, 0, 0), (0, 0, 2.6), .03)
@prop
def snowarrow(g, lod):
    """tall post with an arm; the arrow at its end hangs over the road edge (+x) and points down at it"""
    g.tube([(0, 0, -.4), (0, 0, 4.7), (.12, 0, 4.92), (1.05, 0, 5.02)], (.05, .042, .036, .03), GAL, 8 if not lod else 4); g.rbox((-.2, -.2, -.3), (.2, .2, .03), 'concrete', .01, skip='z')
    with g(move(.95, 0, 0)): g.face((-.11, -.012, 4.06), (.22, 0, 0), (0, 0, .92), 'way', 'arrow'); g.face((.11, .012, 4.06), (-.22, 0, 0), (0, 0, .92), 'way', 'arrow'); g.rbox((-.112, -.011, 4.055), (.112, .011, 4.985), GAL, .002)
    g.caps((0, 0, 0), (0, 0, 4.8), .06)
@prop
def drain_g(g, lod):
    """grating in the gutter, long side along the road"""
    g.rbox((-.17, -.32, -.10), (.17, .32, .004), 'grate', .003, skip='z'); g.solidquad((-.19, -.34, .0015), (.38, 0, 0), (0, .68, 0), 'metal_dark', tint=(.55, .5, .47)); g.solidquad((-.165, -.31, .0055), (.33, 0, 0), (0, .62, 0), 'grate')
@prop
def rocknet(g, lod):
    """rockfall fence 6 m: steel posts with ropes and a net; +x looks to the road"""
    for y in (-3., 0, 3.):
        if y == 3.: continue
        g.ext(ibeam(.10, .12, .008, .01), (0, y, -.6), (0, y, 2.5), 'steel_paint', up=(1, 0, 0), tint=(.42, .30, .22)) if not lod else g.rbox((-.05, y-.05, -.6), (.05, y+.05, 2.5), 'steel_paint', .01, tint=(.42, .30, .22)); g.wire((0, y, 2.45), (-1.7, y, .0), 0, .009, GAL, 3, 1); g.coll((-.06, y-.06, 0), (.06, y+.06, 2.5))
    for z in (.25, .8, 1.35, 1.9, 2.42): g.wire((.065, -3, z), (.065, 3, z), .035, .009, GAL, 3, 4 if not lod else 2)
    mesh_cards(g, -3., 3., [(0, 0, .1), (0, 0, 2.42)], .075); g.coll((-.02, -3, 0), (.08, 3, 2.4))
@prop
def sos(g, lod):
    """emergency telephone: yellow box on a post under a small sign"""
    post(g, 0, 2.5, .038); g.rbox((-.22, -.2, .95), (.12, .2, 1.55), 'steel_paint', .02, tint=(.86, .58, .04)); g.rbox((-.25, -.23, 1.55), (.17, .23, 1.59), 'steel_paint', .01, tint=(.86, .58, .04)); g.face((.122, -.18, 1.13), (0, .36, 0), (0, 0, .36), 'way', 'sos'); g.rbox((.118, .12, 1.0), (.14, .16, 1.09), 'chrome', .004)
    plate(g, 0, 0, 2.0, .45, .45, 'way', 'sos'); plate(g, 0, .31, 1.95, .13, .56, 'way', 'phone_v'); g.coll((-.24, -.22, 0), (.16, .22, 1.6))
@prop
def gritbox(g, lod):
    """yellow box with sand for icy days"""
    Y = (.86, .55, .03); g.ext([(-.34, .06), (.34, .06), (.36, .62), (-.36, .74)], (0, .46, 0), (0, -.46, 0), 'plastic', up=(0, 0, 1), tint=Y); g.ext([(-.39, .62), (-.39, .77), (.39, .64), (.39, .60)][::-1], (0, .49, .01), (0, -.49, .01), 'plastic', up=(0, 0, 1), tint=(.78, .47, .02)); [g.rbox((x-.05, y-.05, -.05), (x+.05, y+.05, .07), 'plastic', .008, tint=BLACK) for x in (-.25, .25) for y in (-.36, .36)]
    g.face((.359, -.36, .20), (0, .72, 0), (.012, 0, .31), 'way', 'grit'); g.coll((-.38, -.48, 0), (.38, .48, .76))
def _jizo(g, h, seed, lod=0, cap=True):
    """stone figure: robe, joined hands, round head; red bib and knitted cap"""
    s = h/.8; T = (.72, .73, .70); n = 12 if not lod else 7; st = 'granite_rough'
    g.lathe([(.17*s, 0), (.19*s, .03*s), (.17*s, .07*s), (.135*s, .09*s), (.150*s, .20*s), (.158*s, .34*s), (.150*s, .44*s), (.118*s, .52*s), (.062*s, .555*s), (.055*s, .575*s)], st, n, sharp=60, tint=T); a = np.linspace(-1.25, 1.571, 7 if not lod else 4); g.lathe([(max(.098*s*np.cos(t), 0), .665*s+.108*s*np.sin(t)) for t in a], st, n, sharp=80, tint=(.78, .78, .75))
    if not lod: g.rbox((.085*s, -.05*s, .37*s), (.175*s, .05*s, .43*s), st, .012*s, tint=T); [g.lathe([(.022*s, -.03*s), (.025*s, .0), (.018*s, .03*s)], st, 6, tint=T) if 0 else g.rbox((-.02*s, y*s-.012*s, .63*s), (.03*s, y*s+.012*s, .72*s), st, .008*s, tint=T) for y in (-.103, .103)]
    A = np.linspace(-1.35, 1.35, 7 if not lod else 4); V, U = [], []; b = item('way', 'bibA')['uv']      # bib: a cone piece over the chest
    for i, t in enumerate(A): f = i/(len(A)-1); d = .40+.0*t; V += [((.186 if abs(t) < 1. else .17)*s*np.cos(t), .19*s*np.sin(t), (.345+.05*abs(t)**2)*s), (.085*s*np.cos(t), .085*s*np.sin(t), .565*s)]; U += [(b[0]+(b[2]-b[0])*f, b[1]), (b[0]+(b[2]-b[0])*(.2+.6*f), b[3])]
    V = np.array(V); Tq = [(2*i, 2*i+2, 2*i+3) for i in range(len(A)-1)]+[(2*i, 2*i+3, 2*i+1) for i in range(len(A)-1)]; N = V*(1, 1, 0); N = N/np.linalg.norm(N, axis=1)[:, None]+(0, 0, .5); N /= np.linalg.norm(N, axis=1)[:, None]; g.add('sign', V, Tq, U, 'way', nrm=N); g.lathe([(.088*s, .55*s), (.092*s, .565*s), (.08*s, .585*s)], 'fabric', n, tint=(.62, .035, .03))
    if cap: a = np.linspace(.05, 1.571, 5 if not lod else 3); g.lathe([(.112*s, .675*s)]+[(max(.110*s*np.cos(t), 0), .675*s+.118*s*np.sin(t)) for t in a], 'fabric', n, sharp=80, tint=(.62, .035, .03))
@prop
def jizo_a(g, lod):
    g.rbox((-.30, -.32, -.2), (.30, .32, .16), 'stone_wall', .03, tint=(.8, .8, .76)); g.rbox((-.24, -.25, .16), (.24, .25, .34), 'granite_rough', .02, tint=(.75, .76, .72))
    with g(move(0, 0, .34)): _jizo(g, .95, 1, lod)
    for y in (-.21, .21):      # flowers in stone cups, coins on the step
        with g(move(.21, y*1.15, .16)): g.lathe([(.035, 0), (.045, .13), (.035, .13), (.0, .10)], 'granite_rough', 7); [g.tube([(0, 0, .1), (.03*np.cos(a), .04*np.sin(a), .30)], .004, 'plastic', 3, caps=False, tint=GREEN) for a in (0, 2, 4)] if not lod else None; [g.rbox((.03*np.cos(a)-.022, .04*np.sin(a)-.022, .28), (.03*np.cos(a)+.022, .04*np.sin(a)+.022, .32), 'fabric', .008, tint=c) for a, c in ((0, YELLOW), (2, WHITE), (4, (.6, .05, .2)))]
    g.coll((-.3, -.32, 0), (.3, .32, 1.3))
@prop
def jizo_six(g, lod):
    """row of six small ones on a long stone under a lean roof"""
    g.rbox((-.28, -1.45, -.25), (.28, 1.45, .22), 'granite_rough', .02, tint=(.72, .73, .70))
    for i in range(6):
        with g(place((0, -1.17+i*.468, .22), .04*(-1)**i)): _jizo(g, .60+.03*((i*5) % 3), i, lod, i % 3 != 1)
    for y in (-1.5, 1.5): g.rbox((-.32, y-.04, -.2), (-.24, y+.04, 1.62), 'wood', .006, tint=(.42, .34, .28)); g.rbox((.24, y-.04, -.2), (.32, y+.04, 1.42), 'wood', .006, tint=(.42, .34, .28)); g.rbox((-.5, y-.035, 1.48), (.5, y+.035, 1.55), 'wood', .005, tint=(.42, .34, .28)) if 0 else None
    g.ext([(-.62, 1.70), (.62, 1.38), (.62, 1.44), (-.62, 1.76)], (0, 1.75, 0), (0, -1.75, 0), 'roof', tint=(.40, .34, .30)); g.solidquad((-.40, -1.6, .2), (0, 3.2, 0), (0, 0, 1.45), 'wood', both=True, tint=(.38, .31, .26)); g.coll((-.4, -1.5, 0), (.32, 1.5, 1.6))
@prop
def hokora(g, lod):
    """small wooden shrine on stones: gabled copper roof, lattice doors, rope with paper strips, offering box"""
    W = (.40, .30, .22); D = (.30, .22, .16); g.rbox((-.62, -.72, -.4), (.72, .72, .30), 'stone_wall', .04, tint=(.85, .85, .8)); g.rbox((-.5, -.58, .30), (.5, .58, .40), 'wood', .008, tint=D)
    g.rbox((-.38, -.44, .40), (.30, .44, 1.22), 'wood', .006, tint=W); [g.rbox((x-.035, y-.035, .40), (x+.035, y+.035, 1.24), 'wood', .006, tint=D) for x in (-.38, .30, .52) for y in (-.45, .45)]; g.rbox((.27, -.5, 1.18), (.55, .5, 1.25), 'wood', .006, tint=D)
    for y in (-.21, .21):
        g.rbox((.30, y-.19, .46), (.318, y+.19, 1.14), 'wood', .004, tint=(.52, .40, .29)); g.solidquad((.3185, y-.15, .72), (0, .30, 0), (0, 0, .36), 'wood', tint=(.05, .04, .035))
        if not lod: [g.rbox((.318, y-.15+.06*i-.006, .72), (.328, y-.15+.06*i+.006, 1.08), 'wood', .002, tint=(.52, .40, .29)) for i in range(6)]; [g.rbox((.318, y-.15, .72+.09*i-.006), (.330, y+.15, .72+.09*i+.006), 'wood', .002, tint=(.52, .40, .29)) for i in range(5)]
    R = (.36, .50, .42); pr = [(-.78, 1.30), (-.40, 1.52), (-.03, 1.86), (.40, 1.52), (.90, 1.22), (.90, 1.275), (.42, 1.58), (-.03, 1.93), (-.42, 1.58), (-.78, 1.355)]; g.ext(pr, (0, .78, 0), (0, -.78, 0), 'steel_paint', up=(0, 0, 1), tint=R); g.rbox((-.11, -.80, 1.90), (.05, .80, 1.99), 'steel_paint', .01, tint=R)
    for s in (-1, 1):
        q = np.array([(-.40, s*.46, 1.24), (.33, s*.46, 1.24), (-.03, s*.46, 1.80)]); g.add('solid', q if s < 0 else q[::-1], [(0, 1, 2)], q[:, [0, 2]] if s < 0 else q[::-1][:, [0, 2]], 'wood', tint=W)
        if not lod: [g.rbox((-.05+t*.17-.02, s*.80-.02, 1.96), (-.05+t*.17+.02, s*.80+.02, 2.2), 'wood', .004, tint=D) for t in ()]
    a = np.linspace(-1, 1, 9 if not lod else 5); g.tube([(.56, .47*t, 1.14-.10*(1-t*t)) for t in a], [.016+.014*(1-abs(t)) for t in a], 'fabric', 6, tint=(.72, .60, .34)); [g.quad('solid', q, 'fabric', tint=WHITE) for y in (-.26, 0, .26) for q in ([(.585, y-.03, 1.03), (.585, y+.03, 1.03), (.585, y+.03, .93), (.585, y-.03, .93)][::-1], [(.592, y-.005, .94), (.592, y+.055, .94), (.592, y+.055, .84), (.592, y-.005, .84)][::-1])]
    plate(g, .55, 0, 1.25, .34, .16, 'way', 'gaku'); g.rbox((.56, -.26, .30), (.80, .26, .54), 'wood', .008, tint=D) if 0 else None; g.rbox((.74, -.27, 0), (1.02, .27, .34), 'wood', .008, tint=D); g.face((1.0215, -.23, .09), (0, .46, 0), (0, 0, .16), 'way', 'saisen'); [g.rbox((.75, -.25+.1*i, .335), (1.01, -.22+.1*i, .355), 'wood', .003, tint=W) for i in range(6)] if not lod else None
    g.coll((-.62, -.72, 0), (1.02, .72, 1.9))
@prop
def torii(g, lod):
    """small red gate, 1.9 m wide, 2.4 m high"""
    T = (.62, .08, .03); n = 12 if not lod else 6
    for s in (-1, 1): g.tube([(0, s*.86, -.4), (0, s*.78, 2.2)], (.075, .062), 'steel_paint', n, tint=T); g.lathe if 0 else None; g.caps((0, s*.85, 0), (0, s*.78, 2.2), .08); g.tube([(0, s*.862, -.05), (0, s*.852, .22)], (.092, .088), 'steel_paint', n, tint=BLACK)
    g.rbox((-.045, -1.0, 1.72), (.045, 1.0, 1.84), 'steel_paint', .008, tint=T); g.rbox((-.04, -.05, 1.84), (.04, .05, 2.16), 'steel_paint', .006, tint=T); x = np.linspace(-1, 1, 7); Z = 2.18+.07*np.abs(x)**2.4
    for i in range(6): a, b = x[i]*1.24, x[i+1]*1.24; g.ext([(-.07, 0), (.07, 0), (.07, .11), (-.07, .11)], (0, b, Z[i+1]), (0, a, Z[i]), 'steel_paint', tint=T, caps=i in (0, 5)); g.ext([(-.095, .11), (.095, .11), (.10, .165), (-.10, .165)], (0, b*1.03, Z[i+1]), (0, a*1.03, Z[i]), 'steel_paint', tint=BLACK, caps=i in (0, 5))
    plate(g, .078, 0, 1.87, .30, .14, 'way', 'gaku') if 0 else None
@prop
def nobori_base(g, lod): g.lathe([(.18, 0), (.19, .02), (.17, .10), (.05, .14), (.0, .14)], 'plastic', 10, tint=(.2, .2, .2))
def nobori(n, sheet='rest', w=.6, h=1.8):
    """cloth flag on a thin pole, the foot filled with water"""
    def f(g, lod):
        nobori_base(g, lod); g.tube([(0, 0, .1), (0, 0, 2.75)], .011, 'plastic', 5 if not lod else 3, tint=WHITE); g.tube([(0, -.02, 2.70), (0, w+.03, 2.70)], .007, 'plastic', 4 if not lod else 3, tint=WHITE); a, b, c, d = item(sheet, n)['uv']; m = 5 if not lod else 3; k = 5 if not lod else 3
        X = lambda u, v: np.array([.05*np.sin(u*3.5+v*2.2+len(n))*(u)*(1-.6*v), .015+u*w, 2.69-h*(1-v)]); P = np.array([X(i/(m-1), j/(k-1)) for j in range(k) for i in range(m)]); T = [t for j in range(k-1) for i in range(m-1) for t in ((j*m+i, j*m+i+1, j*m+m+i+1), (j*m+i, j*m+m+i+1, j*m+m+i))]; U = [(a+(c-a)*i/(m-1), b+(d-b)*j/(k-1)) for j in range(k) for i in range(m)]; g.add('sign', P, T, U, sheet, nrm=(1, 0, 0)); g.add('sign', P-(.003, 0, 0), np.array(T)[:, ::-1], [(a+c-u, v) for u, v in U], sheet, nrm=(-1, 0, 0)); g.caps((0, 0, 0), (0, 0, 2.7), .03)
    return f
for n in ('dango', 'soba', 'yuba', 'amazake', 'oden', 'coffee', 'momiji', 'kaji'): LIBF['nobori_'+n] = nobori('nobori_'+n)
LIBF['flag_iroha'] = nobori('flag_iroha', 'iroha', .75, 2.25)
@prop
def bus_stop(g, lod):
    g.lathe([(.26, 0), (.27, .03), (.22, .10), (.05, .13), (.0, .13)], 'concrete', 12); g.tube([(0, 0, .1), (0, 0, 2.35)], .028, 'steel_paint', 7, tint=WHITE); g.rbox((-.018, .034, .82), (.018, .504, 2.24), 'steel_paint', .004, tint=WHITE); g.face((.0195, .044, .83), (0, .45, 0), (0, 0, 1.4), 'rest', 'bus_stop'); g.face((-.0195, .494, .83), (0, -.45, 0), (0, 0, 1.4), 'rest', 'bus_stop'); [g.rbox((-.034, -.034, z-.02), (.034, .045, z+.02), GAL, .004) for z in (.95, 2.1)]; g.coll((-.25, -.25, 0), (.25, .25, 2.3))
@prop
def bench_wood(g, lod):
    """log bench without a back"""
    for y in (-.62, .62): g.rbox((-.17, y-.08, -.05), (.17, y+.08, .36), 'wood', .02, tint=(.36, .29, .23))
    g.ext([(-.21, .0), (.21, 0), (.20, .08), (-.20, .08)], (0, .95, .36), (0, -.95, .36), 'wood', tint=(.55, .44, .34)); g.coll((-.21, -.95, 0), (.21, .95, .45))
@prop
def picnic(g, lod):
    """timber table with two benches"""
    T = (.52, .42, .33)
    for i in range(5): g.rbox((-.36+i*.148, -.9, .70), (-.225+i*.148, .9, .745), 'wood', .006, tint=T)
    for s in (-1, 1):
        for i in range(2): g.rbox((s*.70-.135+i*.14, -.9, .42), (s*.70-.005+i*.14, .9, .465), 'wood', .006, tint=T)
    for y in (-.62, .62): g.rbox((-.82, y-.03, .33), (.82, y+.03, .42), 'wood', .005, tint=T); g.rbox((-.35, y-.03, .62), (.35, y+.03, .70), 'wood', .005, tint=T); [g.ext([(-.045, 0), (.045, 0), (.045, .8), (-.045, .8)], (s*.52, y-.025, -.05), (s*.52, y+.025, -.05), 'wood', up=(-s*.33, 0, 1), tint=T) for s in (-1, 1)]
    g.coll((-.85, -.9, 0), (.85, .9, .74))
@prop
def logfence(g, lod):
    """3 m of concrete log fence at a viewpoint"""
    T = (.62, .47, .34); n = 8 if not lod else 5
    for y in (-1.5, 0): g.tube([(0, y, -.4), (0, y, 1.08)], .065, 'wood', n, tint=T)
    for z in (.45, .90): g.tube([(0, -1.5, z), (0, 1.5, z)], .048, 'wood', n, caps=False, tint=T)
    g.coll((-.07, -1.5, 0), (.07, 1.5, 1.05))
@prop
def binocular(g, lod):
    """coin telescope on a pedestal; looks along -x"""
    B = (.10, .26, .42); g.lathe([(.20, 0), (.20, .04), (.075, .07), (.06, .9), (.075, 1.12), (.0, 1.12)], 'steel_paint', 14, tint=B); g.rbox((-.24, -.17, 1.14), (.18, .17, 1.40), 'steel_paint', .05, tint=(.70, .72, .72)); [g.cyl((-.24, s*.085, 1.28), (-.40, s*.085, 1.285), .062, 'steel_paint', 12, tint=BLACK) for s in (-1, 1)]; [g.cyl((.18, s*.04, 1.28), (.26, s*.04, 1.28), .028, 'rubber', 9) for s in (-1, 1)]; g.rbox((-.10, -.10, .72), (.13, .10, .98), 'steel_paint', .012, tint=(.70, .72, .72)); g.face((.131, -.09, .755), (0, .18, 0), (0, 0, .18), 'way', 'binoc'); g.rbox((.05, -.35, 0), (.45, .35, .16), 'concrete', .01, skip='z'); g.coll((-.4, -.2, 0), (.2, .2, 1.4))
@prop
def heightgate(g, lod):
    """height limit bar over the entrance of a parking place"""
    for s in (-1, 1): g.tube([(0, s*2.6, -.3), (0, s*2.6, 3.0)], .057, 'steel_paint', 9 if not lod else 5, tint=YELLOW); g.caps((0, s*2.6, 0), (0, s*2.6, 3), .07); [g.tube([(0, s*2.6, z), (0, s*2.6, z+.2)], .0585, 'steel_paint', 9 if not lod else 5, caps=False, tint=BLACK) for z in (.4, .8, 1.2)]
    g.tube([(0, -2.6, 2.92), (0, 2.6, 2.92)], .045, 'steel_paint', 8 if not lod else 5, tint=YELLOW); plate(g, .05, 0, 2.30, 3.0, .6, 'rest', 'park_gate'); g.face((-.0, 1.5, 2.30), (0, -3., 0), (0, 0, .6), 'rest', 'park_gate') if 0 else None
@prop
def lantern_chaya(g, lod):
    g.lathe([(.0, .30), (.12, .30), (.13, .33), (.22, .42), (.26, .60), (.26, .78), (.22, .98), (.13, 1.07), (.12, 1.10), (0, 1.10)], 'fabric', 14, tint=(.75, .10, .04), sharp=60)
@prop
def closed_board(g, lod):
    """folding barrier with the notice that the road is closed for the race"""
    for s in (-1, 1): g.tube([(-.22, s*.62, 0), (.02, s*.62, 1.02)], .02, 'steel_paint', 5, tint=ORANGE); g.tube([(.26, s*.62, 0), (.02, s*.62, 1.02)], .02, 'steel_paint', 5, tint=ORANGE)
    g.rbox((.0, -.75, .72), (.04, .75, .98), 'steel_paint', .006, tint=ORANGE); [g.solidquad((.0415, -.72+i*.30, .73), (0, .13, 0), (0, 0, .24), 'kerb_paint', tint=BLACK) for i in range(5)]; plate(g, .10, 0, .22, .9, .45, 'way', 'num_race'); g.coll((-.2, -.75, 0), (.25, .75, 1.))
for k, T in (('a', (.80, .80, .79)), ('b', RED), ('c', BLUE)): LIBF['vending_'+k] = vending('vend_'+k, T)
LIBF.update(bench_iron=bench_iron, bench_granite=bench_granite, bin_pair=bin_pair, phone_booth=phone_booth, cone=cone, cone_bar=cone_bar, toilet_cabin=toilet_cabin); del LIBF['nobori_base']
DAY = (('screen_', 16.), ('startgantry', 12.), ('light_', 10.), ('vending', 6.), ('phone_booth', 3.), ('pitstand', 12.))      # lit faces: Ginza's values are dimmed for the evening
def day(g, n):
    for k, f in DAY:
        if n.startswith(k) and n != 'light_tower':
            for B in g.b.values(): B['glow'] = [np.asarray(v)*f for v in B['glow']]
def build(T, a):
    tot = 0; n_ = 0
    for n, f in T.items():
        if a and not any(fnmatch.fnmatchcase(n, x) for x in a): continue
        g = G(); f(g, 0); day(g, n); k = write(n, g); tot += k; n_ += 1; one = f'{LIB}/{n}@1.npz'; h = G(True); f(h, 1); day(h, n); k1 = tris(h)
        bad = 0
        for b, B in g.arrays().items():
            if b != 'leaf': p = B['pos'][B['tri']]; q = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); bad += int(((q*B['nrm'][B['tri']].sum(1)).sum(1) < -1e-9).sum())
        if k > 60 and k1 < .7*k: write(n, h, 1)
        elif os.path.exists(one): os.remove(one); k1 = 0
        if not n.startswith(('kana_', 'height', 'km_')) or bad: print(f'{n}:{k}/{k1 if k > 60 and k1 < .7*k else "-"}{" REVERSED %d" % bad if bad else ""}', end='  ')
    print('\n', n_, 'kinds', tot, 'triangles; missing', sorted(MISSING))
if __name__ == '__main__': build(LIBF, sys.argv[1:])
