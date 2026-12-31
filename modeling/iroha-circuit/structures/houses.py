"""House kit of the mountain towns: walls with openings, sliding doors, shutters, tiled and sheet roofs, balconies, what hangs on the walls. Front at y = 0, x to the right, y into the house, z up from the floor of the plinth."""
from iro import *
WOOD = dict(tint=(.36, .24, .16)); WOOD2 = dict(tint=(.6, .43, .29)); WHITE = dict(tint=(.9, .88, .82)); CREAM = dict(tint=(.84, .74, .56)); GREY = dict(tint=(.62, .61, .58)); ALU = dict(tint=(.62, .6, .57)); TILE = dict(tint=(.42, .43, .46)); BRN = dict(tint=(.34, .2, .13)); GRN = dict(tint=(.2, .34, .28)); DKM = dict(tint=(.5, .5, .5))
ROT = {'f': lambda w, d: np.eye(4), 'r': lambda w, d: A([0, -1, 0, w], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]), 'b': lambda w, d: A([-1, 0, 0, w], [0, -1, 0, d], [0, 0, 1, 0], [0, 0, 0, 1]), 'l': lambda w, d: A([0, 1, 0, 0], [-1, 0, 0, d], [0, 0, 1, 0], [0, 0, 0, 1])}
_wall, _window = wall, window
PAPER = dict(tint=(1, .64, .33))
def lit(m, x0, x1, z0, z1, y, glow, kind='blind'):
    """light behind the glass that shows by day too: paper or cloth just in front of the pane (the page draws all room glass dark)"""
    if glow < .5: return
    f = lambda a, b, c, d, mat='fabric': m.quad('solid', [(a, y-.014, c), (b, y-.014, c), (b, y-.014, d), (a, y-.014, d)], mat, glow=5.*glow, **PAPER)
    w, h = x1-x0, z1-z0
    if kind == 'paper': f(x0, x1, z0, z1, 'plaster')
    elif kind == 'curtain': f(x0, x0+w*.27, z0, z1); f(x1-w*.27, x1, z0, z1)
    else: f(x0, x1, z1-h*.38, z1)
def window(m, x0, x1, z0, z1, y, mat, **k): _window(m, x0, x1, z0, z1, y, mat, **k); k.get('fy') != .05 and lit(m, x0, x1, z0, z1, y, k.get('glow', 1.))
def wall(m, x0, x1, z0, z1, holes, *a, **k):
    """the landmark kit's wall, but refuses openings whose edges lie so close that the kit would drop a line of the grid"""
    holes = [(*(round(float(v), 4) for v in h[:4]), *h[4:]) for h in holes]; x0, x1, z0, z1 = [round(float(v), 4) for v in (x0, x1, z0, z1)]
    for i, j in ((0, 1), (2, 3)):
        e = sorted({round(float(h[v]), 4) for h in holes for v in (i, j)} | ({x0, x1} if i == 0 else {z0, z1})); bad = [(p, q) for p, q in zip(e, e[1:]) if 1e-6 < q-p < .12]
        if bad: print('edges too close', 'x' if i == 0 else 'z', bad, 'wall', x0, x1, z0, z1)
    _wall(m, x0, x1, z0, z1, holes, *a, **k)
def move(x, y, z=0., yaw=0.): c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); return A([c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1])
def slab4(m, P, t, mat, under='wood', uk=WOOD, edge=None, ek=WOOD, vs=None, **k):
    """roof plane: four corners seen from above ccw (eaves left, eaves right, ridge right, ridge left), thickness t"""
    P = A(*P); d = A(0, 0, -t); w = np.linalg.norm(P[1]-P[0]); h = np.linalg.norm(P[3]-P[0]); e = (P[1]-P[0])/w; U = [(np.dot(p-P[0], e), np.linalg.norm((p-P[0])-e*np.dot(p-P[0], e))) for p in P]; nx, ny = max(1, round(w/3)), max(1, round(h/3))
    f = lambda a, b: (P[0]*(1-a)+P[1]*a)*(1-b)+(P[3]*(1-a)+P[2]*a)*b; g = lambda a, b: tuple((A(*U[0])*(1-a)+A(*U[1])*a)*(1-b)+(A(*U[3])*(1-a)+A(*U[2])*a)*b)
    for i in range(nx):
        for j in range(ny): a0, a1, b0, b1 = i/nx, (i+1)/nx, j/ny, (j+1)/ny; c = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; m.quad('solid', [f(*v) for v in c], mat, uv=[g(*v) for v in c], **k); m.quad('solid', [f(*v)+d for v in c[::-1]], under, uv=[g(*v)[::-1] for v in c[::-1]], **uk)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): m.quad('solid', [P[a]+d, P[b]+d, P[b], P[a]], edge or under, **ek)
def gable(m, w, d, z, rise, eave=.8, side=.55, t=.14, mat='roof', axis='x', wall_=None, wk={}, front_only=False, **k):
    """saddle roof; axis x: ridge along the front. Gable walls included. Ridge cap, gutters, pipes"""
    k = k or TILE; q = Mesh(); W_, D = (w, d) if axis == 'x' else (d, w); sl = rise/(D/2); y0, y1 = -eave, D+eave; zr = z+rise; ze = z-eave*sl; o = t*.9
    slab4(q, [(-side, y0, ze+o), (W_+side, y0, ze+o), (W_+side, D/2, zr+o), (-side, D/2, zr+o)], t, mat, **k); slab4(q, [(W_+side, y1, ze+o), (-side, y1, ze+o), (-side, D/2, zr+o), (W_+side, D/2, zr+o)], t, mat, **k)
    if mat == 'roof': ex = np.linspace(-side-.04, W_+side+.04, 3); tube(q, [(x, D/2, zr+o+.05) for x in ex], .15, 'roof', n=6, **k); [q.box((x-.12, D/2-.2, zr+o-.1), (x+.12, D/2+.2, zr+o+.34), 'roof', skip='z', **k) for x in (-side+.02, W_+side-.02)]
    else: q.box((-side, D/2-.18, zr+o-.03), (W_+side, D/2+.18, zr+o+.05), mat, skip='z', **k)
    if wall_:
        for x, n in ((0, -1), (W_, 1)): p = [(x, 0, z), (x, D, z), (x, D/2, zr)]; p = p[::-1] if n < 0 else p; q.add('solid', p, [(0, 1, 2)], [(v[1], v[2]) for v in p], wall_, nrm=(n, 0, 0), **wk)
        for x, n in ((-side+.03, -1), (W_+side-.03, 1)):                              # barge boards
            for a, b in ((y0, D/2), (D/2, y1)): za, zb = [(ze if v != D/2 else zr)+o-t for v in (a, b)]; p = [(x, a, za-.16), (x, b, zb-.16), (x, b, zb+.03), (x, a, za+.03)]; q.quad('solid', p if n > 0 else p[::-1], 'wood', **WOOD); q.quad('solid', [(v[0]-n*.03, *v[1:]) for v in (p[::-1] if n > 0 else p)], 'wood', **WOOD)
    for y, s in ((y0, -1), (y1, 1)): c = [(y+s*.02, ze+.02), (y+s*.02, ze-.06), (y+s*.12, ze-.08), (y+s*.15, ze+.03)]; X = (-side, W_+side); [q.quad('solid', ([(X[0], *a), (X[1], *a), (X[1], *b), (X[0], *b)] if s < 0 else [(X[1], *a), (X[0], *a), (X[0], *b), (X[1], *b)]), 'metal_dark', **BRN) for a, b in zip(c, c[1:])]; q.quad('solid', [(X[0], c[3][0], c[3][1]), (X[1], c[3][0], c[3][1]), (X[1], c[0][0], c[0][1]), (X[0], c[0][0], c[0][1])][::-s], 'metal_dark', **DKM)
    n = int(W_/1.2)
    for i in range(n+1): x = -side+.15+(W_+2*side-.3)*i/n; [beam(q, (x, a, za), (x, b, zb), .05, .09, 'wood', skip='xXZ', **WOOD) for a, za, b, zb in ((y0+.02, ze+o-t-.045, .0, z+o-t-.045), (D+.0, z+o-t-.045, y1-.02, ze+o-t-.045))]        # rafters
    M = np.eye(4) if axis == 'x' else A([0, -1, 0, w], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]); m.join(q, M)
def pent(m, x0, x1, z, dep, drop, mat='roof', t=.08, y=0., br=True, **k):
    """small roof on the wall above the shop front"""
    k = k or TILE; slab4(m, [(x0, y-dep, z-drop), (x1, y-dep, z-drop), (x1, y, z), (x0, y, z)], t, mat, **k); n = max(2, int((x1-x0)/1.8)+1)
    if br: [beam(m, (x, y, z-t-.08), (x, y-dep+.06, z-drop-t-.06), .05, .08, 'wood', skip='xXZ', **WOOD) for x in np.linspace(x0+.12, x1-.12, n)]
    if mat == 'roof': tube(m, [(x0, y-.06, z+.06), (x1, y-.06, z+.06)], .09, 'roof', n=5, **k)
def shutter(m, x0, x1, z0, z1, y, k=GREY, sheet_=None, uv=None):
    """rolled steel shutter with its box and rails"""
    m.quad('solid', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], 'corrugated', uv=[(z0, x0), (z0, x1), (z1, x1), (z1, x0)], **k); [bar(m, x-.04, x+.04, y-.05, y, z0, z1, 'metal_panel', 'YzZ', **ALU) for x in (x0+.04, x1-.04)]; bar(m, x0, x1, y-.06, y, z0, z0+.07, 'metal_panel', 'Yz', **ALU)
    if uv: w = min(.6, x1-x0-.3); xc = (x0+x1)/2; m.quad('sign', [(xc-w/2, y-.02, z0+1.), (xc+w/2, y-.02, z0+1.), (xc+w/2, y-.02, z0+1.+w*1.4), (xc-w/2, y-.02, z0+1.+w*1.4)], sheet_, uv=[(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])
def sliding(m, x0, x1, z0, z1, y, n=2, room='tatami', glow=1.2, k=WOOD, lat=5, low=.55):
    """lattice sliding doors with warm light behind"""
    pane(m, x0, x1, z0+low, z1, y, None, 0, (1, .82, .55), glow, name=room); lit(m, x0, x1, z0+low, z1, y, glow, 'paper'); w = (x1-x0)/n
    for i in range(n):
        a, b = x0+i*w, x0+(i+1)*w; f = y-.05-.03*(i % 2); bar(m, a, b, f, y, z0, z0+low, 'wood', 'Yz', **k); bar(m, a, a+.06, f, y, z0+low, z1, 'wood', 'YzZ', **k); bar(m, b-.06, b, f, y, z0+low, z1, 'wood', 'YzZ', **k); bar(m, a, b, f, y, z1-.07, z1, 'wood', 'YZ', **k)
        for j in range(1, lat): x = a+w*j/lat; bar(m, x-.011, x+.011, f+.012, y, z0+low, z1-.07, 'wood', 'YzZ', **k)
        bar(m, a+.06, b-.06, f+.016, y, (z0+low+z1)/2-.012, (z0+low+z1)/2+.012, 'wood', 'YxX', **k)
def sash(m, x0, x1, z0, z1, y, room='home', glow=0., light=(1, .8, .55), k=ALU, rail=False, curtain=True):
    """aluminium window, two leaves"""
    window(m, x0, x1, z0, z1, y, 'metal_panel', nx=2, nz=1, fr=.05, th=.05, room='room:'+room, light=light, glow=glow, fy=.05, k=k); lit(m, x0, x1, z0, z1, y, glow, 'curtain'); bar(m, x0-.06, x1+.06, y-.16, y-.05, z0-.05, z0, 'metal_panel', 'Y', **k)
    if rail:
        for z in (z0+.12, z0+.55): bar(m, x0-.05, x1+.05, y-.3, y-.27, z, z+.03, 'wood', '', **WOOD)
        for x in np.linspace(x0, x1, int((x1-x0)/.18)+1): bar(m, x-.01, x+.01, y-.295, y-.275, z0+.0, z0+.55, 'wood', 'zZ', **WOOD)
        [bar(m, x-.03, x+.03, y-.3, y, z0-.02, z0+.02, 'wood', 'Y', **WOOD) for x in (x0+.05, x1-.05)]
def aircon(m, x, z, y=0., foot=True):
    m.box((x, y-.36, z), (x+.8, y-.04, z+.58), 'metal_panel', skip='', tint=(.8, .79, .74)); art(m, [(x, y-.362, z), (x+.8, y-.362, z), (x+.8, y-.362, z+.58), (x, y-.362, z+.58)], 'aircon', sh='shopfit'); foot and [m.box((x+a, y-.4, z-.05), (x+a+.05, y, z), 'galvanized', skip='Y') for a in (.1, .65)]
def meter(m, x, z, y=0.): m.box((x, y-.12, z), (x+.2, y, z+.32), 'plastic', skip='Y', tint=(.6, .6, .56)); tube(m, [(x+.1, y-.04, z+.32), (x+.1, y-.04, z+2.6)], .015, 'plastic', n=5, tint=(.5, .5, .48))
def gas(m, x, y=0.):
    """two cylinders in a chain, typical for a place without a gas main"""
    for i in (0, 1): lathe(m, [(.0, .03), (.17, .03), (.18, .06), (.18, 1.02), (.13, 1.16), (.06, 1.2), (.06, 1.3), (.0, 1.3)][1:], (x+i*.42, y-.24, 0), 'steel_paint', n=14, tint=(.62, .62, .6))
    m.box((x-.2, y-.05, .7), (x+.62, y-.03, .73), 'galvanized'); m.box((x+.1, y-.14, 1.45), (x+.36, y, 1.7), 'plastic', skip='Y', tint=(.6, .6, .56)); tube(m, [(x, y-.24, 1.3), (x+.1, y-.1, 1.5), (x+.4, y-.08, 1.6), (x+.4, y-.04, 2.4)], .014, 'rubber', n=5)
def pipe(m, x, z0, z1, y=0., k=BRN): tube(m, [(x, y-.09, z0), (x, y-.09, z1-.35), (x, y-.5, z1)], .04, 'plastic', n=6, ends=False, **k)
def fascia(m, x0, z0, w, h, name, y, d=.06, sheet_='rest', glow=0., mat='wood', tint=(.36, .24, .16)): uv = sign(name, sheet_)[0]; board(m, x0, x0+w, z0, z0+h, y, d, sheet_, uv, glow, mat=mat, tint=tint, rim=.05)
def cloth(m, x0, x1, z0, z1, y, name, sheet_, n=6, rod=True):
    """noren: cloth in folds, split into strips"""
    uv = sign(name, sheet_)[0]; X = np.linspace(x0, x1, n+1)
    for i in range(n):
        for j in range(2): a, b = [X[i]+(X[i+1]-X[i])*(j+v)/2 for v in (0, 1)]; ya, yb = [y+.03*(1 if (j+v) % 2 else -1) for v in (0, 1)]; ua, ub = [uv[0]+(uv[2]-uv[0])*(v-x0)/(x1-x0) for v in (a, b)]; g = .012 if j == 0 else 0; h = .012 if j == 1 else 0; m.quad('sign', [(a+g, ya, z0), (b-h, yb, z0), (b, y, z1), (a, y, z1)], sheet_, uv=[(ua, uv[1]), (ub, uv[1]), (ub, uv[3]), (ua, uv[3])]); m.quad('solid', [(a+g, ya+.005, z0), (a, y+.005, z1), (b, y+.005, z1), (b-h, yb+.005, z0)], 'fabric', tint=(.12, .16, .28))
    if rod: tube(m, [(x0-.15, y, z1), (x1+.15, y, z1)], .018, 'wood', n=5, **WOOD2)
def body(m, w, d, H, mat, holes={}, k=WHITE, sides=None, sk=None, y=0., depth=.14, z0=0., back=True):
    """four walls; holes per face f r b l"""
    for f in 'frbl':
        if f == 'b' and not back: continue
        L = w if f in 'fb' else d; q = Mesh(); wall(q, 0, L, z0, H, [h[:4] for h in holes.get(f, [])], mat if f == 'f' or not sides else sides, du=3., dz=3., depth=depth, **(k if f == 'f' or not sk else sk)); [h[4](q) for h in holes.get(f, []) if len(h) > 4]; m.join(q, ROT[f](w, d))
def posts(m, xs, z0, z1, w=.13, y=0., k=WOOD): [bar(m, x-w/2, x+w/2, y-.035, y, z0, z1, 'wood', 'YzZ', **k) for x in xs]
def sill(m, x0, x1, z, h=.13, y=0., k=WOOD): bar(m, x0, x1, y-.04, y, z-h/2, z+h/2, 'wood', 'YxX', **k)
def plinth(m, w, d, drop, ap=2.6, xl=.6, xr=.6, low=None):
    """concrete base, a landing with one step, then paving that runs down to the road; low(x) = height of the ground at the road's side"""
    low = low or (lambda x: -.1); m.box((-.12, -.12, -drop), (w+.12, d+.12, .0), 'concrete', skip='zZ', tint=(.62, .6, .55)); X = div(-xl, w+xr, 2.4); y1 = -min(1., ap*.4); K = dict(tint=(.72, .7, .64)); K2 = dict(tint=(.55, .53, .48)); f = [min(-.02, low(x)+.03) for x in X]; st = [max(-.15, v) for v in f]
    for a, b, fa, fb, sa, sb in zip(X, X[1:], f, f[1:], st, st[1:]): m.quad('solid', [(a, y1, -.0), (b, y1, -.0), (b, .0, .0), (a, .0, .0)], 'concrete', **K); m.quad('solid', [(a, y1, sa-.05), (b, y1, sb-.05), (b, y1, 0), (a, y1, 0)], 'concrete', **K2); m.quad('solid', [(a, -ap, fa), (b, -ap, fb), (b, y1, sb), (a, y1, sa)], 'paving_sett', **K); m.quad('solid', [(a, -ap, fa-.5), (b, -ap, fb-.5), (b, -ap, fb), (a, -ap, fa)], 'concrete', **K2)
    for x, e, fa, sa in ((-xl, 1, f[0], st[0]), (w+xr, -1, f[-1], st[-1])):
        for p in ([(x, 0, -drop), (x, y1, -drop), (x, y1, 0), (x, 0, 0)], [(x, y1, -drop), (x, -ap, -drop), (x, -ap, fa), (x, y1, sa)]): m.quad('solid', p if e > 0 else p[::-1], 'concrete', **K2)
def lampion(m, x, y, z, L, name='lantern_chaya', glow=2.5):
    """paper lantern"""
    u0, v0, u1, v1 = sign(name, 'rest')[0]; n = 20; o = n+1; h = .36*np.sin(np.linspace(-1, 1, 11)*np.pi/2); e = lambda q: np.maximum(.25*np.sqrt(np.maximum(1-(np.abs(q)/.36)**4.5, 0)), .05); g = (e(h+.004)-e(h-.004))/.008; g[[0, -1]] = g[[1, -2]]; u = np.linspace(0, 1, o); a = np.pi+2*np.pi*u; I = np.arange(n)
    P = np.concatenate([np.c_[x+q*np.cos(a), y+q*np.sin(a), np.full(o, z+k)] for q, k in zip(e(h), h)]); N = np.concatenate([np.c_[np.cos(a), np.sin(a), np.full(o, -k)] for k in g]); m.add('sign', P, np.concatenate([np.r_[np.c_[I, I+1, I+1+o], np.c_[I, I+1+o, I+o]]+o*k for k in range(10)]), np.concatenate([np.c_[u0+(u1-u0)*u, np.full(o, v0+(v1-v0)*(k+.36)/.72)] for k in h]), 'rest', nrm=N/np.linalg.norm(N, axis=1)[:, None], glow=glow)
    m.box((x-.07, y-.07, z+.34), (x+.07, y+.07, z+.4), 'metal_dark'); L.append(('p', (x, y-.45, z), (1, .62, .3), 25, .15))
GOODS = [dict(tint=(.62, .12, .08)), dict(tint=(.85, .7, .3)), dict(tint=(.88, .84, .74)), dict(tint=(.2, .32, .24))]
# ---- goods of the souvenir shops; pictures: tex/signs_goods.py ----------------------------------------
KINDS = ['momiji', 'kuri', 'kurumi', 'yuba', 'manju', 'kogen', 'ringo', 'choco', 'soba', 'mizu', 'karinto', 'arare', 'dango', 'miso']; BAGS = ['senbei', 'karinto', 'konpeito', 'shiitake', 'mame', 'ume', 'ame', 'okaki']; JARS = dict(hachimitsu=(.62, .34, .06), kokemomo=(.36, .03, .06), nameko=(.20, .12, .07), ponzu=(.20, .13, .04), jizake=(.30, .42, .44)); TOWELS = ['leaf', 'wave', 'hemp', 'arrow', 'check', 'word']
def art(m, p, name, part=(0, 0, 1, 1), sh='goods', **k): u0, v0, u1, v1 = sign(name, sh)[0]; a, b, c, d = u0+(u1-u0)*part[0], v0+(v1-v0)*part[1], u0+(u1-u0)*part[2], v0+(v1-v0)*part[3]; m.quad('sign', p, sh, uv=[(a, b), (c, b), (c, d), (a, d)], **k)
def pile(m, x, y, z, k, n, r, w=.26, d=.2, h=.05):
    """n flat boxes on each other, front at y; every one a little out of line"""
    for i in range(n):
        o = x+r.uniform(-.006, .006); a, b, c, e = o-w/2, o+w/2, z+i*h, z+(i+1)*h-.002; y0 = y+r.uniform(0, .008); y1 = y0+d
        art(m, [(a, y0, c), (b, y0, c), (b, y0, e), (a, y0, e)], 'edge_'+k); art(m, [(b, y0, c), (b, y1, c), (b, y1, e), (b, y0, e)], 'edge_'+k, (0, 0, .7, 1)); art(m, [(a, y1, c), (a, y0, c), (a, y0, e), (a, y1, e)], 'edge_'+k, (.3, 0, 1, 1))
    art(m, [(a, y0, e), (b, y0, e), (b, y1, e), (a, y1, e)], 'lid_'+k); return z+n*h
def upright(m, x, y, z, k, w=.26, lean=.06):
    """a lid set up for show, leaning back"""
    h = w*.2/.26; f = (x-w/2, x+w/2); art(m, [(f[0], y, z), (f[1], y, z), (f[1], y+lean, z+h), (f[0], y+lean, z+h)], 'lid_'+k); art(m, [(f[0], y+lean, z+h), (f[1], y+lean, z+h), (f[1], y+lean+.05, z+h-.012), (f[0], y+lean+.05, z+h-.012)], 'edge_'+k); [art(m, [(a, y+.05*(e < 0)+.0, z), (a, y+.05*(e > 0), z), (a, y+lean+.05*(e > 0), z+h-.012*(e > 0)), (a, y+lean+.05*(e < 0), z+h-.012*(e < 0))], 'edge_'+k, (0, 0, .2, 1)) for a, e in zip(f, (-1, 1))]
def bagrow(m, x, y, z, k, n, r, w=.155, step=.05):
    """filled bags one behind the other, bulging in the middle"""
    h = w*.24/.17
    for i in range(n):
        o, yy = x+r.uniform(-.008, .008), y+i*step; b = r.uniform(.02, .032); l = r.uniform(.02, .05); a, c = o-w/2, o+w/2; zz = z+h*.45
        for q, (z0, z1, y0, y1, v0, v1) in enumerate(((z, zz, yy, yy-b, 0, .45), (zz, z+h, yy-b, yy+l, .45, 1))): art(m, [(a, y0+.012, z0), (c, y0+.012, z0), (c, y1+.012, z1), (a, y1+.012, z1)], 'bag_'+k, (0, v0, 1, v1))
def jar(m, x, y, z, k, h=.12, r=.038, n=9):
    """glass with a printed label and a metal lid; tall ones are bottles"""
    c = dict(tint=JARS[k]); tall = h > .17; hb = h*.62 if tall else h*.86; lathe(m, [(r, 0), (r, hb), (r*.38, h*.80), (r*.36, h*.9)] if tall else [(r, 0), (r, hb*.94), (r*.86, hb)], (x, y, z), 'plastic', n=n, **c); lathe(m, [(r*.42, h*.9), (r*.42, h), (0, h)] if tall else [(r*.93, hb), (r*.93, h), (0, h)], (x, y, z), 'metal_panel', n=n, tint=(.62, .5, .2) if tall else (.55, .5, .42)); z0, z1 = z+hb*.16, z+hb*.8; R_ = r+.0012
    for i in range(n): t0, t1 = [2*np.pi*v/n-np.pi/2 for v in (i, i+1)]; art(m, [(x+R_*np.cos(t0), y+R_*np.sin(t0), z0), (x+R_*np.cos(t1), y+R_*np.sin(t1), z0), (x+R_*np.cos(t1), y+R_*np.sin(t1), z1), (x+R_*np.cos(t0), y+R_*np.sin(t0), z1)], 'label_'+k, ((i/n+.75) % 1, 0, (i/n+.75) % 1+1/n, 1) if (i/n+.75) % 1+1/n <= 1 else (1-1/n, 0, 1, 1))
def note(m, x, y, z, k, w=.11, lean=.035): h = w*(.08/.13 if k.startswith('price') else .16/.22); art(m, [(x-w/2, y, z), (x+w/2, y, z), (x+w/2, y+lean, z+h), (x-w/2, y+lean, z+h)], k); m.quad('solid', [(x+w/2, y+.002, z), (x-w/2, y+.002, z), (x-w/2, y+lean+.002, z+h), (x+w/2, y+lean+.002, z+h)], 'plaster', tint=(.8, .78, .7))
def spread(m, x0, x1, y, z, dep, r, kind, seed, up=1.):
    """fills one table or shelf: 0 boxes in piles, 1 bags in trays, 2 jars and boxes. y = its front edge"""
    n = max(1, int((x1-x0)/.29)); X = [x0+(x1-x0)*(i+.5)/n for i in range(n)]
    for i, x in enumerate(X):
        k = KINDS[(seed*5+i) % 14]; b = BAGS[(seed*3+i) % 8]
        if kind == 1: m.box((x-.135, y+.03, z), (x+.135, y+min(dep-.02, .34), z+.07), 'wood', skip='z', **WOOD2); [bagrow(m, x+e*.066, y+.07, z+.03, BAGS[(seed*3+i+(e > 0)*(i % 2)) % 8], max(2, int((dep-.12)/.055)), r, w=.128) for e in (-1, 1)]; note(m, x, y+.022, z+.004, 'price_%d' % ((seed+i) % 6), .10, .003)
        elif kind == 2 and i % 2 == 0:
            for a in (-.085, 0., .085):
                for q in range(max(1, int((dep-.06)/.095))): jar(m, x+a, y+.07+q*.09, z, list(JARS)[(seed+i//2) % 5], .12 if (seed+i//2) % 5 < 3 else .22, n=8)
            note(m, x, y+.012, z, 'price_%d' % ((seed+i+3) % 6), .10)
        elif dep > .42: q = 1+(seed+i) % 2; t = pile(m, x, y+.05, z, k, q, r); pile(m, x, y+.27, z, k, int(r.integers(3, 6)*up), r); note(m, x+.04, y+.10, t, 'price_%d' % ((seed+i) % 6), .10)
        else:
            t = pile(m, x, y+.05, z, k, max(1, int(r.integers(2, 5)*up)), r, d=min(.2, dep-.07)); upright(m, x, y+.08, t, k, .235) if i % 2 == seed % 2 else note(m, x, y+.07, t, 'price_%d' % ((seed+i) % 6), .10)
def towel(m, x, y, z, k, w=.2, L=.6):
    """printed cotton over a rod, both sides"""
    a = [(x+w*(i/3-.5), y+.012*(-1)**i) for i in range(4)]
    for i in range(3): (p, u), (q, v) = a[i], a[i+1]; art(m, [(p, u, z-L), (q, v, z-L), (q, y, z), (p, y, z)], 'towel_'+k, (i/3, 0, (i+1)/3, 1)); art(m, [(q, v+.003, z-L), (p, u+.003, z-L), (p, y+.003, z), (q, y+.003, z)], 'towel_'+k, (i/3, 0, (i+1)/3, 1))
def vboard(m, x, z0, w, name, y=0., sheet_='rest', d=.05, mat='wood'):
    """upright board flat on the wall"""
    uv, a, b = sign(name, sheet_); board(m, x, x+w, z0, z0+w*b/a, y-d, d, sheet_, uv, mat=mat, tint=WOOD['tint'] if mat == 'wood' else ALU['tint'], rim=.03)
def flagsign(m, x, z0, w, name, out=.12, sheet_='rest', glow=0., th=.12):
    """box sign that stands out from the front, both sides printed"""
    (u0, v0, u1, v1), a, b = sign(name, sheet_); h = w*b/a; y1, y0 = -out, -out-w; m.box((x-th/2, y0, z0), (x+th/2, y1, z0+h), 'metal_dark', skip='xX', **BRN); m.quad('sign', [(x-th/2, y1, z0), (x-th/2, y0, z0), (x-th/2, y0, z0+h), (x-th/2, y1, z0+h)], sheet_, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], glow=glow); m.quad('sign', [(x+th/2, y0, z0), (x+th/2, y1, z0), (x+th/2, y1, z0+h), (x+th/2, y0, z0+h)], sheet_, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], glow=glow); [m.box((x-.025, y1, z), (x+.025, 0, z+.05), 'metal_dark', skip='yY', **BRN) for z in (z0+h*.15, z0+h*.82)]
def back(m, x0, x1, y, seed):
    """shelves with goods along the back wall"""
    r = np.random.default_rng(seed+90)
    for j, z in enumerate((.95, 1.4, 1.85)): m.box((x0+.1, y-.3, z-.03), (x1-.1, y, z), 'wood', skip='YxX', **WOOD2); spread(m, x0+.16, x1-.16, y-.29, z, .28, r, (0, 2, 0)[(j+seed) % 3], seed+j*2, .8)
    m.box((x0+.1, y-.34, 0), (x1-.1, y, .9), 'wood', skip='zYxX', **WOOD)
def openshop(m, L, x0, x1, h, dep=2.3, seed=0):
    """a shop that is already open: real room behind the front, stepped tables with goods, towels hanging from the beam, posters on the side walls"""
    r = np.random.default_rng(seed+5); q = lambda p, mat, **k: m.quad('solid', p, mat, **k); f = dict(tint=(.62, .6, .55)); w = dict(tint=(.84, .74, .56))
    q([(x0, 0, 0), (x1, 0, 0), (x1, dep, 0), (x0, dep, 0)], 'concrete', **f); q([(x0, dep, h), (x1, dep, h), (x1, 0, h), (x0, 0, h)], 'wood', **WOOD2); q([(x0, dep, 0), (x0, 0, 0), (x0, 0, h), (x0, dep, h)][::-1], 'plaster', **w); q([(x1, 0, 0), (x1, dep, 0), (x1, dep, h), (x1, 0, h)][::-1], 'plaster', **w); q([(x0, dep, 0), (x1, dep, 0), (x1, dep, h), (x0, dep, h)], 'plaster', glow=2., **w); back(m, x0, x1, dep, seed)
    P = ['road', 'lake', 'fall', 'gate']; art(m, [(x0+.006, .75, 1.32), (x0+.006, 1.27, 1.32), (x0+.006, 1.27, 2.06), (x0+.006, .75, 2.06)], 'poster_'+P[seed % 4]); art(m, [(x1-.006, 1.27, 1.32), (x1-.006, .75, 1.32), (x1-.006, .75, 2.06), (x1-.006, 1.27, 2.06)], 'poster_'+P[(seed+1) % 4])
    b = (x1-x0-.7)/2
    for g, (a, c) in enumerate(((x0+.05, x0+.05+b), (x1-.05-b, x1-.05))):          # tables left and right, a passage between
        for j, (y0, y1, z) in enumerate(((.12, .72, .62), (.72, 1.3, .92))): m.box((a, y0, 0), (c, y1, z), 'wood', skip='zY', **WOOD2); spread(m, a+.02, c-.02, y0, z, .56, r, (seed+g+j) % 2, seed*2+g+j*3)
    for i in range(6): towel(m, x0+(x1-x0)*(i+.5)/6, .30+.12*(i % 2), h-.09, TOWELS[(i+seed) % 6])
    tube(m, [(x0+.05, .36, h-.085), (x1-.05, .36, h-.085)], .012, 'wood', n=5, ends=False, **WOOD); m.quad('solid', [(x0+.3, .95, h-.05), (x0+.3, .8, h-.05), (x1-.3, .8, h-.05), (x1-.3, .95, h-.05)][::-1], 'plastic', tint=(1, .84, .6), glow=70.); L.append(('p', ((x0+x1)/2, .85, h-.25), WARM, 1800, .3))
def boards(m, w, h=1.05, y=0., k=WOOD, x0=0.):
    """dark boarding round the foot of a wall, rail on top"""
    bar(m, x0, w, y-.022, y, 0, h, 'wood', 'YzZ', **k); bar(m, x0, w, y-.05, y, h, h+.07, 'wood', 'YxX', **k)
def frame_side(m, d, H, n=4, y=0., k=WOOD):
    """posts and beams that show on a plastered side wall"""
    [bar(m, x-.06, x+.06, y-.02, y, 0, H, 'wood', 'YzZ', **k) for x in np.linspace(.06, d-.06, n+1)]; [bar(m, 0, d, y-.022, y, z-.07, z+.07, 'wood', 'YxX', **k) for z in (2.9, H-.08)]
def duct(m, x, z0, z1, y=0.): m.box((x-.14, y-.3, z0), (x+.14, y-.02, z1), 'galvanized', skip='zY'); m.box((x-.2, y-.36, z1), (x+.2, y+.04, z1+.16), 'galvanized', skip=''); m.box((x-.3, y-.34, z0-.4), (x+.3, y, z0), 'metal_panel', skip='Y', **ALU)
def stairs(m, x0, n, y=0., w=.9, rise=.19, run=.24, z0=0., k=dict(tint=(.45, .5, .48))):
    """steel stair along a side wall, landing with rail at the top"""
    for i in range(n): m.box((x0+i*run, y-w, z0+(i+1)*rise-.03), (x0+i*run+run+.02, y-.03, z0+(i+1)*rise), 'steel_paint', skip='Y', **k)
    x1, z1 = x0+n*run, z0+n*rise; [beam(m, (x0, y-a, z0+.02), (x1, y-a, z1+.0), .04, .2, 'steel_paint', **k) for a in (.03, w)]; m.box((x1, y-w, z1-.06), (x1+1.3, y, z1), 'steel_paint', skip='Y', **k)
    for a, b in (((x0, z0), (x1, z1)), ((x1, z1), (x1+1.3, z1))): [tube(m, [(a[0], y-w, a[1]+h), (b[0], y-w, b[1]+h)], .02, 'steel_paint', n=5, ends=False, **k) for h in (.55, 1.05)]
    [tube(m, [(x, y-w, z), (x, y-w, z+1.05)], .02, 'steel_paint', n=5, ends=False, **k) for x, z in [(x0+(x1-x0)*t, z0+(z1-z0)*t) for t in (0, .33, .66, 1.)]+[(x1+1.3, z1)]]; [m.box((x1+1.2, y-w+.02, 0), (x1+1.28, y-w+.1, z1), 'steel_paint', skip='zZ', **k)]
def antenna(m, x, y, z): tube(m, [(x, y, z), (x, y, z+2.)], .02, 'galvanized', n=4); [m.box((x-.6, y-.01, z+h), (x+.6, y+.01, z+h+.02), 'galvanized') for h in (1.5, 1.85)]; m.box((x-.01, y-.45, z+1.7), (x+.01, y+.45, z+1.72), 'galvanized')
def planter(m, x, y, k=0): m.box((x-.3, y-.14, 0), (x+.3, y+.14, .24), 'terracotta', skip='z'); [tuft(m, (x+a, y, .2), ['bush_red', 'bush_yellow', 'grass_tuft'][(k+j) % 3], .5, n=2) for j, a in enumerate((-.15, .15))]
def crates(m, x, y, n=3):
    """stacked drink crates, printed on three sides, bottles showing in the top one"""
    for i in range(n):
        o = x+.02*(i % 2); a, b, c, d, z, e = o-.27, o+.27, y-.2, y+.2, .3*i, .3*i+.28; k = dict(name='crate_'+('yellow', 'red')[(i+n) % 2], sh='shopfit'); m.box((a, c, z), (b, d, e), 'plastic', skip='xXyzZ' if i == n-1 else 'xXyz', tint=[(.5, .33, .07), (.33, .06, .04)][(i+n) % 2])
        art(m, [(a, c, z), (b, c, z), (b, c, e), (a, c, e)], **k); art(m, [(b, c, z), (b, d, z), (b, d, e), (b, c, e)], part=(0, 0, .74, 1), **k); art(m, [(a, d, z), (a, c, z), (a, c, e), (a, d, e)], part=(.26, 0, 1, 1), **k)
    art(m, [(a, c, e), (b, c, e), (b, d, e), (a, d, e)], 'crate_top', sh='shopfit')
# ---- types ---------------------------------------------------------------------------------------
def awning(m, x0, x1, cl):
    """striped cloth on steel arms"""
    n = int(round((x1-x0)/.55)); X = np.linspace(x0, x1, n+1); P = [(-.03, 3.36), (-.95, 3.0), (-1.75, 2.62)]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        k = dict(tint=cl[i % 2])
        for (y0, z0), (y1, z1) in zip(P, P[1:]): m.quad('solid', [(a, y1, z1), (b, y1, z1), (b, y0, z0), (a, y0, z0)], 'fabric', **k); m.quad('solid', [(b, y1, z1-.008), (a, y1, z1-.008), (a, y0, z0-.008), (b, y0, z0-.008)], 'fabric', tint=tuple(v*.55+.05 for v in cl[i % 2]))
        c = (a+b)/2; m.quad('solid', [(a, -1.75, 2.46), (b, -1.75, 2.46), (b, -1.75, 2.62), (a, -1.75, 2.62)], 'fabric', **k); m.quad('solid', [(b, -1.745, 2.46), (a, -1.745, 2.46), (a, -1.745, 2.62), (b, -1.745, 2.62)], 'fabric', **k); m.add('solid', [(a, -1.75, 2.46), (c, -1.75, 2.38), (b, -1.75, 2.46)], [(0, 1, 2)], [(0, 0), (.3, -.1), (.55, 0)], 'fabric', nrm=(0, -1, 0), **k)
    for x in (x0+.06, (x0+x1)/2, x1-.06): tube(m, [(x, -1.74, 2.58), (x, -.05, 2.5)], .018, 'galvanized', n=5, ends=False)
    for x, e in ((x0, 1), (x1, -1)): m.add('solid', [(x, -.03, 3.36), (x, -.95, 3.0), (x, -1.75, 2.62), (x, -.03, 2.62)], [(0, 1, 2), (0, 2, 3)] if e < 0 else [(0, 2, 1), (0, 3, 2)], [(0, .7), (.9, .4), (1.7, 0), (0, 0)], 'fabric', nrm=(-e, 0, 0), tint=cl[0])
def goods(m, bays, b, seed):
    """tables before the front with printed cloths, goods on them, a turning stand with picture cards"""
    r = np.random.default_rng(seed+31); C2 = [(.42, .03, .03), (.05, .09, .22), (.10, .21, .09), (.52, .33, .07)]; F = ['meibutsu', 'omiyage', 'kashi', 'asa']; t = 0
    for j, x0 in enumerate(bays):
        for a, c in ((x0+.2, x0+b*.5-.42), (x0+b*.5+.42, x0+b-.2)):
            f = (seed+t) % 4; m.box((a, -.95, .0), (c, -.4, .62), 'fabric', skip='zZ', tint=C2[f]); art(m, [(a, -.952, .02), (c, -.952, .02), (c, -.952, .62), (a, -.952, .62)], 'front_'+F[f]); m.box((a-.03, -.98, .62), (c+.03, -.37, .66), 'wood', skip='z', **WOOD2)
            spread(m, a, c, -.96, .66, .57, r, (0, 1, 2, 1)[(t+seed) % 4], seed*3+t*2+1); x_ = (a+c)/2; tube(m, [(x_, -.415, .66), (x_, -.415, 1.05)], .006, 'galvanized', n=4, ends=False); note(m, x_, -.425, .95, ['pop_try', 'pop_best', 'pop_season'][(t+seed) % 3], .2, .0); t += 1
        if j == 0:
            x = x0+b-.05; tube(m, [(x, -1.25, 0), (x, -1.25, 1.75)], .02, 'galvanized', n=5); lathe(m, [(.22, 0), (.2, .03), (.03, .05)], (x, -1.25, 0), 'metal_dark', n=8, tint=(.2, .2, .2))
            for q, z in enumerate((.55, .9, 1.25)):
                for i in range(8): t0, t1 = [2*np.pi*(i+g)/8 for g in (.05, .95)]; p = [(x+k*np.cos(t_), -1.25+k*np.sin(t_), v) for k, t_, v in ((.24, t0, z), (.24, t1, z), (.26, t1, z+.3), (.26, t0, z+.3))]; art(m, p, 'card_%d' % ((i*2+q*3+seed) % 6)); m.quad('solid', p[::-1], 'plastic', tint=(.7, .68, .62))
def souvenir(m, L, w=9., d=9., name='fascia_omiyage', open_=1, v=0, sh='rest', noren='noren_chaya', early=False, wsign=None, flag='nobori_dango', front=0, cl=None):
    """two storeys, eaves to the street; shop front 0: board under a small roof, 1: striped awning, board on the wall above, 2: small roof, long cloth before two bays, board on the roof"""
    K = [WHITE, CREAM][v % 2]; h1, H = 3.0, 5.9; n = 3; b = w/n; doors = []; up_ = .32 if front == 1 else 0.
    for i in range(n):
        x0, x1 = i*b+.14, (i+1)*b-.14
        if (i == open_ or front == 1 and i == 1) and early: doors.append((x0, x1, .0, 2.45, lambda q, a=x0, c=x1: openshop(q, L, a, c, 2.45, seed=v)))
        elif i == open_: doors.append((x0, x1, .0, 2.45, lambda q, a=x0, c=x1: sliding(q, a, c, 0, 2.45, .14, n=2, room='stationery' if v % 2 else 'patisserie', glow=1.5, low=.3)))
        else: doors.append((x0, x1, .0, 2.45, lambda q, a=x0, c=x1, i=i: shutter(q, a, c, 0, 2.45, .14, [GREY, GRN, CREAM][(i+v) % 3], 'shopfit', sign('notice_iroha', 'shopfit')[0] if i == (open_+1) % n else None)))
    up = [(x, x+1.8, 3.95+up_, 5.1+up_, lambda q, a=x, i=i: sash(q, a, a+1.8, 3.95+up_, 5.1+up_, .14, glow=1.1 if (i+v) % 3 == 0 else .02, rail=True)) for i, x in enumerate(np.arange(w/6-.9, w-1.5, w/3))]
    s = [(2., 3.2, 4.0, 5.0, lambda q: sash(q, 2., 3.2, 4., 5., .14)), (5.6, 6.4, 1.3, 2.2, lambda q: sash(q, 5.6, 6.4, 1.3, 2.2, .14))]
    body(m, w, d, H, 'plaster', dict(f=doors+up, l=s, r=s), K); posts(m, [.065, *[b*i for i in range(1, n)], w-.065], 0, H-.05); sill(m, 0, w, 2.62); sill(m, 0, w, 3.6, .1) if front != 1 else None; sill(m, 0, w, H-.12); pent(m, -.35, w+.35, 3.5, 1.35, .55, 'roof' if v % 2 == 0 else 'corrugated', **(TILE if v % 2 == 0 else BRN)) if front != 1 else awning(m, .1, w-.1, cl); gable(m, w, d, H, 1.75, wall_='plaster', wk=K, **(TILE if v < 2 else dict(tint=(.5, .36, .28)))); uv_, sw, sh_ = sign(name, sh); fw = min(w-1.2, sw*1.15)
    if front == 0: fascia(m, w/2-fw/2, 3.02+.06, fw, fw*sh_/sw, name, -1.42, sheet_=sh); [beam(m, (w/2+e*fw*.4, -1.36, 3.12), (w/2+e*fw*.4, -.02, 3.44), .05, .05, 'wood', **WOOD) for e in (-1, 1)]
    elif front == 1: fh = .74; fw = fh*sw/sh_; fascia(m, w/2-fw/2, 3.42, fw, fh, name, -.09, sheet_=sh)
    else: fh = .86; fw = fh*sw/sh_; x = [w/2-fw/2, .25, w-.25-fw][open_]; fascia(m, x, 3.32, fw, fh, name, -1.0, sheet_=sh, d=.09); [beam(m, (x+g*fw, -.96, 3.95), (x+g*fw, -.02, 4.15), .05, .05, 'wood', **WOOD) for g in (.1, .9)]; [beam(m, (x+g*fw, -.97, 3.0), (x+g*fw, -.97, 3.4), .07, .07, 'wood', up=(1, 0, 0), **WOOD) for g in (.1, .9)]
    early and goods(m, [i*b for i in range(n) if i == open_ or front == 1 and i == 1], b, v)
    x0, x1 = (open_*b+.3, (open_+1)*b-.3) if front != 2 else (min(open_, 1)*b+.2, (min(open_, 1)+2)*b-.2); noren and cloth(m, x0, x1, 1.9 if early else 1.75, 2.4, -.08 if front != 2 else -.16, noren, 'rest' if noren == 'noren_chaya' else 'shop', n=6 if front != 2 else 10); pipe(m, w-.2, 0, H-.35); q = Mesh(); aircon(q, 3.6, .1); gas(q, 1., 0); meter(q, 5., 1.5); boards(q, d); frame_side(q, d, H); wsign and vboard(q, d-1.9, 1.4, 1.1, wsign, -.03); m.join(q, ROT['l'](w, d)); q = Mesh(); boards(q, d); frame_side(q, d, H); wsign and vboard(q, .8, 1.4, 1.1, wsign, -.03); duct(q, 6.9, 3.2, H-.2); m.join(q, ROT['r'](w, d))
    flagsign(m, .35, 3.75, .55, flag); antenna(m, w*.7, d*.5, H+1.8); planter(m, (open_ != 0)*.0+(.6 if open_ else w-.7), -.4, v); crates(m, w-.55 if open_ != n-1 else .55, -.3, 2+v % 2); L.append(('p', (open_*b+b/2, -.9, 2.3), WARM, 40, .15)); [m.quad('solid', [(x+.12, -.5, 2.93), (x-.12, -.5, 2.93), (x-.12, -.74, 2.93), (x+.12, -.74, 2.93)][::-1], 'plastic', tint=(1, .8, .5), glow=30.) for x in (b*.5, b*1.5, b*2.5)]
def soba(m, L, w=8., d=10.5):
    """gable end to the street, dark boards, white field in the gable"""
    H = 5.4; h = [(1.1, 4.1, 0, 2.3, lambda q: sliding(q, 1.1, 4.1, 0, 2.3, .16, n=2, room='tatami', glow=1.7, lat=7)), (5., 7.2, .9, 2.3, lambda q: (sash(q, 5., 7.2, .9, 2.3, .16, 'restaurant', 1.4), [bar(q, x-.02, x+.02, -.05, 0, .8, 2.3, 'wood', 'Y', **WOOD) for x in np.arange(4.95, 7.3, .13)])), (2.4, 5.6, 3.7, 4.85, lambda q: sash(q, 2.4, 5.6, 3.7, 4.85, .16, 'tatami', .9, rail=True))]
    s = [(1.5, 3.1, 1., 2.1, lambda q: sash(q, 1.5, 3.1, 1., 2.1, .14, 'restaurant', 1.2)), (6., 7.4, 1.3, 2.1, lambda q: sash(q, 6., 7.4, 1.3, 2.1, .14)), (4., 5.8, 3.7, 4.8, lambda q: sash(q, 4., 5.8, 3.7, 4.8, .14))]; body(m, w, d, H, 'wood', dict(f=h, l=s, r=s), WOOD); q = Mesh()
    for z in np.arange(.4, 5.3, .45): bar(q, 0, 1.0, -.012, 0, z, z+.02, 'wood', 'YxX', **WOOD)
    m.join(q); gable(m, w, d, H, 2.5, axis='y', eave=.8, side=.9, wall_='plaster', wk=WHITE); posts(m, [.08, w/2, w-.08], 2.7, H, .16); [beam(m, (w/2, -.03, H+.1+z), (w/2+e*(w/2-.4), -.03, H+.1+z), .05, .16, 'wood', skip='xX', **WOOD) for e in (-1, 1) for z in (0,)]; beam(m, (w/2, -.03, H), (w/2, -.03, H+2.2), .05, .18, 'wood', up=(1, 0, 0), skip='xX', **WOOD); sill(m, 0, w, 2.78, .2); sill(m, 0, w, H, .22)
    m.box((4.16, -.035, 1.36), (4.94, 0, 1.80), 'wood', skip='Y', **WOOD2); art(m, [(4.17, -.037, 1.37), (4.93, -.037, 1.37), (4.93, -.037, 1.79), (4.17, -.037, 1.79)], 'tanzaku', (0, 0, .5, 1), 'shopfit')
    pent(m, .5, 4.7, 3.15, 1.25, .5, 'roof'); [beam(m, (x, -1.1, 0), (x, -1.1, 2.62), .13, .13, 'wood', up=(1, 0, 0), **WOOD) for x in (.65, 4.55)]; cloth(m, 1.4, 3.8, 1.55, 2.25, -.2, 'noren_sarashina', 'shop'); board(m, 5., 7.4, 2.72, 3.2, -.14, .1, 'shop', sign('fascia_sarashina', 'shop')[0], mat='wood', tint=WOOD['tint'], rim=.04); lampion(m, 4.9, -.75, 2.15, L); pipe(m, w-.12, 0, H-.25); L.append(('p', (2.6, -.8, 2.35), WARM, 45, .15)); q = Mesh(); aircon(q, 3.4, .12); aircon(q, 3.4, .75); gas(q, 6.4); duct(q, 8.6, 3., H-.1); vboard(q, .7, 1.3, 1.1, 'nobori_soba', -.03); m.join(q, ROT['r'](w, d)); q = Mesh(); vboard(q, d-1.9, 1.3, 1.1, 'nobori_soba', -.03); crates(q, 3., -.3, 4); crates(q, 3.7, -.3, 2); m.join(q, ROT['l'](w, d)); flagsign(m, w-.25, 3.4, .6, 'nobori_soba'); planter(m, .3, -.35, 1); planter(m, 6.1, -.3, 2); m.box((5.05, -.75, 0), (7.2, -.35, .42), 'wood', **WOOD2)
def inn(m, L, w=14., d=11., name='fascia_mizunara'):
    """three storeys with balconies, low hipped entrance roof"""
    h1, h2, H = 3.3, 6.2, 9.1; f = [(1., 4.2, .5, 2.6, lambda q: window(q, 1., 4.2, .5, 2.6, .2, 'wood', nx=4, nz=1, room='room:lobby', light=(1, .85, .6), glow=1.7, k=WOOD)), (5.4, 8.6, 0, 2.6, lambda q: sliding(q, 5.4, 8.6, 0, 2.6, .2, n=4, room='lobby', glow=1.9, lat=3, low=.25)), (10.1, 13.1, .5, 2.6, lambda q: window(q, 10.1, 13.1, .5, 2.6, .2, 'wood', nx=4, nz=1, room='room:tatami', light=(1, .85, .6), glow=1.3, k=WOOD))]; gl = [.05, 1.4, .03, .05, .05, 1., .05, .05]; j = 0
    for z in (h1, h2):
        for x in (.6, 3.9, 7.2, 10.5): g = gl[j]; f.append((x, x+2.9, z+.15, z+2.2, lambda q, x=x, z=z, g=g, j=j: sash(q, x, x+2.9, z+.15, z+2.2, .2, 'tatami' if j % 2 else 'home', g, k=dict(tint=(.36, .3, .26))))); j += 1
    s = [(x, x+1.3, z+.9, z+2., lambda q, x=x, z=z: sash(q, x, x+1.3, z+.9, z+2., .14, 'home', .9 if (x+z) % 2 < .5 else .02)) for x in (2., 6., 8.8) for z in (0., h1, h2)]; body(m, w, d, H, 'plaster', dict(f=f, l=s, r=s, b=s), CREAM)
    for z in (h1, h2):                                                             # balconies
        m.box((-.05, -1.15, z-.12), (w+.05, 0, z+.02), 'concrete', skip='Y', tint=(.62, .6, .55)); y = -1.1; [bar(m, 0, w, y-.03, y+.03, z+a, z+a+.06, 'wood', 'xX', **BRN) for a in (.18, .95)]; [bar(m, x-.012, x+.012, y-.012, y+.012, z+.24, z+.95, 'wood', 'zZY', **BRN) for x in np.arange(.15, w, .24)]; [bar(m, x-.05, x+.05, y-.05, y+.05, z, z+1.06, 'wood', 'z', **BRN) for x in np.linspace(.05, w-.05, 5)]; [m.box((x-.04, -1.1, z+.02), (x+.04, 0, z+2.45), 'plaster', skip='zY', **CREAM) for x in (3.7, 7., 10.3)]
    r = Mesh(); gable(r, w, d, H, 2.3, eave=1.35, side=.7, wall_='plaster', wk=CREAM, mat='corrugated', tint=(.42, .16, .12)); m.join(r); q = Mesh(); pent(q, 4.6, 9.4, 3.2, 2.6, .55, 'roof'); [q.box((x-.1, -2.45, 0), (x+.1, -2.25, 2.55), 'wood', skip='zZ', **WOOD) for x in (4.85, 9.15)]; bar(q, 4.6, 9.4, -2.46, -2.3, 2.38, 2.6, 'wood', '', **WOOD); m.join(q); fascia(m, 4.9, 2.64-.0, 4.2, .59, name, -2.72, .06); L += [('p', (7., -1.4, 2.3), WARM, 70, .2), ('p', (2.6, .9, 2.), WARM, 10, .2)]
    q = Mesh(); [aircon(q, x, .1) for x in (3.6, 4.7, 5.8)]; meter(q, 7.8, 1.5); boards(q, d, 1.2); vboard(q, .5, 3.6, 1.35, 'nobori_yuba', -.02); m.join(q, ROT['r'](w, d)); q = Mesh(); boards(q, d, 1.2); stairs(q, 1.2, 17, k=dict(tint=(.45, .4, .36))); vboard(q, d-1.9, 3.6, 1.35, 'nobori_yuba', -.02); m.join(q, ROT['l'](w, d)); lampion(m, 5.1, -2.1, 2.05, L); lampion(m, 8.9, -2.1, 2.05, L); [planter(m, x, -.4, i) for i, x in enumerate((1.4, 2.9, 10.6, 12.2))]; boards(m, 5.2, .45, 0., WOOD); antenna(m, 4., d*.5, H+2.3); [pipe(m, x, 0, H-.55) for x in (.1, w-.1)]
def block(m, L, w=8., d=10., v=0):
    """three-storey concrete house of the seventies: strip windows, shutter, tank and rail on the roof"""
    H = 9.3; mt, K = [('tile_brown', dict(tint=(.9, .85, .8))), ('plaster', dict(tint=(.72, .75, .72))), ('tile_white', dict(tint=(.85, .83, .76)))][v % 3]; f = [(.3, w*.62, 0, 2.5, lambda q: shutter(q, .3, w*.62, 0, 2.5, .2, [GRN, GREY, CREAM][v % 3], 'shopfit', sign('notice_iroha', 'shopfit')[0])), (w*.68, w-.5, 0, 2.3, lambda q: window(q, w*.68, w-.5, 0, 2.3, .2, 'metal_panel', nx=2, nz=1, room='room:lobby', glow=1., light=(1, .9, .7), k=ALU))]
    for i, z in enumerate((3.3, 6.3)): b = (w-.8)/2; f += [(x, x+b-.2, z+.8, z+2.1, lambda q, x=x, z=z, i=i, j=j: sash(q, x, x+b-.2, z+.8, z+2.1, .2, ['home', 'office_dark', 'storage', 'tatami'][(i*2+j+v) % 4], [1.2, .02, .04, .02][(i*2+j+v) % 4])) for j, x in enumerate((.5, .5+b))]
    s = [(x, x+1.2, z+1., z+2., lambda q, x=x, z=z: sash(q, x, x+1.2, z+1., z+2., .14)) for x in (2., 6.) for z in (0., 3.2, 6.2)]; body(m, w, d, H, mt, dict(f=f, l=s, r=s), K, sides='plaster', sk=dict(tint=(.68, .66, .6)))
    [bar(m, -.05, w+.05, -.12, 0, z, z+.16, 'concrete', '', tint=(.62, .6, .55)) for z in (2.95, 5.98)]; X = div(0, w, 3); Y = div(0, d, 3); [m.quad('solid', [(a, c, H-.3), (b, c, H-.3), (b, e, H-.3), (a, e, H-.3)], 'concrete', tint=(.4, .41, .4)) for a, b in zip(X, X[1:]) for c, e in zip(Y, Y[1:])]
    for a, b in (((0, 0), (w, 0)), ((w, 0), (w, d)), ((w, d), (0, d)), ((0, d), (0, 0))): dx, dy = np.sign(b[0]-a[0]), np.sign(b[1]-a[1]); p0, p1 = A(*a, H), A(*b, H); n = A(-dy, dx, 0)*.16; m.quad('solid', [p1+n-[0, 0, .3], p0+n-[0, 0, .3], p0+n, p1+n], 'concrete', tint=(.5, .49, .45)); m.quad('solid', [p0, p1, p1+n, p0+n], 'metal_panel', tint=(.55, .55, .52))
    for x in (.3, w-.3): tube(m, [(x, .3, H-.3), (x, .3, H+.8)], .025, 'galvanized', n=5)
    for z in (H+.45, H+.8): tube(m, [(.3, .3, z), (w-.3, .3, z)], .022, 'galvanized', n=5, ends=False)
    lathe(m, [(.0, 1.2), (.62, 1.15), (.7, 1.02), (.7, -.02)][::-1], (w*.7, d*.62, H+.55), 'plastic', n=12, tint=(.8, .78, .68)); [m.box((w*.7+a-.05, d*.62+b-.05, H-.3), (w*.7+a+.05, d*.62+b+.05, H+.55), 'galvanized', skip='zZ') for a in (-.5, .5) for b in (-.5, .5)]; m.box((w*.7-.7, d*.62-.7, H+.5), (w*.7+.7, d*.62+.7, H+.56), 'galvanized')
    nm = ['blade_kissa', 'blade_camera', 'blade_hair'][v % 3]; uv = sign(nm, 'shop')[0]; q = Mesh(); q.box((.1, -.95, 3.6), (.28, -.15, 7.2), 'metal_dark', skip='xX'); u0, v0, u1, v1 = uv; q.quad('sign', [(.1, -.15, 3.6), (.1, -.95, 3.6), (.1, -.95, 7.2), (.1, -.15, 7.2)], 'shop', uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); q.quad('sign', [(.28, -.95, 3.6), (.28, -.15, 3.6), (.28, -.15, 7.2), (.28, -.95, 7.2)], 'shop', uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); [q.box((.16, -.15, z), (.22, 0, z+.08), 'galvanized') for z in (3.9, 6.8)]; m.join(q)
    q = Mesh(); [aircon(q, x, .1) for x in (3.6, 4.6)]; aircon(q, 3.6, 3.4); gas(q, 7.6); pipe(q, 5.2, 0, H); duct(q, 1.2, 3., H-.3); m.join(q, ROT['l'](w, d)); q = Mesh(); stairs(q, .8, 17); pipe(q, 9.2, 0, H); aircon(q, 8., 3.5); m.join(q, ROT['r'](w, d)); antenna(m, .9, d-1., H-.3); planter(m, w-.45, -.35, v); crates(m, .55, -.35, 3); flagsign(m, w-.3, 3.3, .6, ['nobori_coffee', 'nobori_oden', 'nobori_kaji'][v % 3]); [m.quad('solid', [(.5+.0, -1.25, 2.62), (w*.62, -1.25, 2.62), (w*.62, -.02, 2.95), (.5, -.02, 2.95)], 'fabric', tint=[(.12, .3, .2), (.45, .08, .06), (.75, .7, .6)][v % 3]), m.quad('solid', [(w*.62, -1.25, 2.612), (.5, -1.25, 2.612), (.5, -.02, 2.942), (w*.62, -.02, 2.942)], 'fabric', tint=(.3, .3, .28)), m.quad('solid', [(.5, -1.25, 2.4), (w*.62, -1.25, 2.4), (w*.62, -1.25, 2.62), (.5, -1.25, 2.62)], 'fabric', tint=[(.12, .3, .2), (.45, .08, .06), (.75, .7, .6)][v % 3])]
def bigcone(m, x, y):
    """advertising cone: foot, waffle, a rope of ice wound to a tip"""
    lathe(m, [(.05, 0), (.3, .03), (.3, .1), (.06, .14)], (x, y, 0), 'steel_paint', n=20, tint=(.5, .5, .5)); lathe(m, [(.27, 1.0), (.305, 1.02), (.305, 1.1), (.28, 1.115), (.2, 1.115)], (x, y, 0), 'plastic', n=28, tint=(.62, .36, .13)); n = 28; t = np.linspace(0, 2*np.pi, n+1); o = n+1; I = np.arange(n)
    u0, v0, u1, v1 = sign('waffle', 'shopfit')[0]; P = np.concatenate([np.c_[x+q*np.cos(t), y+q*np.sin(t), np.full(o, z)] for q, z in ((.075, .12), (.275, 1.01))]); N = np.tile(np.c_[np.cos(t), np.sin(t), np.full(o, -.22)], (2, 1)); a = np.abs(np.linspace(-1, 1, o)); m.add('sign', P, np.r_[np.c_[I, I+1, I+1+o], np.c_[I, I+1+o, I+o]], np.r_[np.c_[u0+(u1-u0)*a, np.full(o, v0)], np.c_[u0+(u1-u0)*a, np.full(o, v1)]], 'shopfit', nrm=N/np.linalg.norm(N, axis=1)[:, None])
    k = 40; h = np.linspace(0, 1, k); H, A_ = np.meshgrid(h, t, indexing='ij'); R = .315*(1-H)**.72*(.8+.2*np.abs(np.sin(A_/2+np.pi*3.6*H))**.65)+.002; P = np.stack([x+R*np.cos(A_)+.035*H**4, y+R*np.sin(A_), 1.1+.8*H], -1); dh = np.gradient(P, axis=0); da = np.gradient(P, axis=1); da[:, 0] = da[:, -1] = (P[:, 1]-P[:, -2])/2; N = np.cross(da, dh); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]; j, i = np.meshgrid(np.arange(k-1), I, indexing='ij'); q = (j*o+i).ravel()
    m.add('solid', P.reshape(-1, 3), np.r_[np.c_[q, q+1, q+1+o], np.c_[q, q+1+o, q+o]], np.stack([A_*.3, H], -1).reshape(-1, 2), 'plastic', nrm=N.reshape(-1, 3), tint=(.9, .87, .78))
def door(m, x0, x1, z0, z1, y):
    """steel door over a flat leaf at y: frame, small window, handle, kicking plate"""
    [bar(m, a, b, y-.05, y, c, d, 'metal_panel', 'Y', **ALU) for a, b, c, d in ((x0, x0+.045, z0, z1), (x1-.045, x1, z0, z1), (x0+.045, x1-.045, z1-.045, z1), (x0+.09, x1-.09, z0+.03, z0+.24))]; a, b, c, d = x0+.2, x1-.2, z0+1.2, z0+1.86; pane(m, a, b, c, d, y-.004, None, 0, (1, .85, .6), .02, name='storage'); [bar(m, *q, 'steel_paint', 'Y', tint=(.4, .48, .5)) for q in ((a-.035, a, y-.022, y, c-.035, d+.035), (b, b+.035, y-.022, y, c-.035, d+.035), (a, b, y-.022, y, c-.035, c), (a, b, y-.022, y, d, d+.035))]
    m.box((x1-.13, y-.012, z0+.92), (x1-.085, y, z0+1.10), 'metal_panel', skip='Y', **ALU); tube(m, [(x1-.107, y-.01, z0+1.03), (x1-.107, y-.055, z0+1.03), (x1-.13, y-.06, z0+1.03), (x1-.23, y-.06, z0+1.03)], .009, 'metal_panel', n=6, **ALU)
def stand(m, L, w=5.6, d=4.2):
    """ice-cream stand, one storey, counter closed by a flap; big cone beside it"""
    H = 2.75; f = [(.5, 3.7, 1.05, 2.15, lambda q: (pane(q, .5, 3.7, 1.05, 2.15, .12, None, 0, (1, .85, .6), 1.3, name='coffee'), lit(q, .5, 3.7, 1.05, 2.15, .12, 1.3), [bar(q, x-.03, x+.03, .04, .12, 1.05, 2.15, 'metal_panel', 'Y', **ALU) for x in (.53, 1.57, 2.63, 3.67)])), (4.3, 5.2, 0, 2.15, lambda q: q.quad('solid', [(4.3, .1, 0), (5.2, .1, 0), (5.2, .1, 2.15), (4.3, .1, 2.15)], 'steel_paint', tint=(.5, .6, .62)))]
    body(m, w, d, H, 'wood', dict(f=f), dict(tint=(.72, .82, .84))); bar(m, .35, 3.85, -.32, .1, .98, 1.05, 'wood', '', **WOOD2); slab4(m, [(-.35, -1.3, 2.62), (w+.35, -1.3, 2.62), (w+.35, d+.3, 3.3), (-.35, d+.3, 3.3)], .1, 'corrugated', tint=(.5, .16, .12)); fascia(m, .7, 2.66, 3.6, .54, 'fascia_boat', -1.36, .05); [beam(m, (x, -1.15, 0), (x, -1.15, 2.5), .09, .09, 'wood', up=(1, 0, 0), **WOOD2) for x in (0, w)]
    bigcone(m, w+1., -.7); door(m, 4.3, 5.2, 0, 2.15, .1)
    m.box((1.34, -.03, .27), (2.86, 0, .91), 'wood', skip='Y', **WOOD2); art(m, [(1.36, -.032, .29), (2.84, -.032, .29), (2.84, -.032, .89), (1.36, -.032, .89)], 'menu_ice', sh='shopfit'); art(m, [(3.79, -.012, 1.12), (4.21, -.012, 1.12), (4.21, -.012, 2.02), (3.79, -.012, 2.02)], 'ice_flag', sh='shopfit')
    L.append(('p', (2.1, -.8, 2.35), WARM, 35, .15)); q = Mesh(); aircon(q, 1.2, .1); gas(q, 2.6); m.join(q, ROT['r'](w, d))
def home(m, L, w=8., d=7.5, v=0):
    """dwelling of the second row"""
    H = [5.4, 5.6, 3.1, 5.4][v]; K = [CREAM, WHITE, WOOD, GREY][v]; mt = ['plaster', 'plaster', 'wood', 'corrugated'][v]; f = [(.8, 2.6, .5, 2.1, lambda q: sash(q, .8, 2.6, .5, 2.1, .12, 'home', 1. if v % 2 == 0 else .03)), (w-2.9, w-1.2, 0, 2.1, lambda q: sliding(q, w-2.9, w-1.2, 0, 2.1, .12, room='home', glow=.8, k=WOOD, lat=4))]
    if H > 4: f += [(x, x+1.7, 3.4, 4.6, lambda q, x=x, i=i: sash(q, x, x+1.7, 3.4, 4.6, .12, 'home', 1.1 if (i+v) % 2 == 0 else .03, rail=True)) for i, x in enumerate((1.1, w-2.9))]
    s = [(x, x+1.2, z, z+1., lambda q, x=x, z=z: sash(q, x, x+1.2, z, z+1., .12)) for x in (1.5, 4.8) for z in ((1.1, 3.6) if H > 4 else (1.1,))]; body(m, w, d, H, mt, dict(f=f, l=s, r=s), K); gable(m, w, d, H, 1.6, eave=.6, side=.45, axis='x' if v != 1 else 'y', mat='roof' if v < 3 else 'corrugated', wall_=mt, wk=K, **[TILE, dict(tint=(.5, .36, .28)), TILE, dict(tint=(.2, .34, .28))][v]); pent(m, w-3.4, w-1., 2.75, .95, .3, 'roof' if v < 3 else 'corrugated', **(TILE if v < 3 else BRN))
    q = Mesh(); aircon(q, 3.2, .1); gas(q, 5.9); v != 2 and boards(q, d, .8); m.join(q, ROT['l'](w, d)); q = Mesh(); meter(q, 3., 1.4); pipe(q, .2, 0, H-.2); v != 2 and boards(q, d, .8); m.join(q, ROT['r'](w, d)); H > 4 and antenna(m, w*.6, d/2, H+1.5)
