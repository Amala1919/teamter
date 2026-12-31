"""Small things of the working crew and the evening before: cables, sandbags, pallets, bags, toilets, stalls, feather flags"""
import numpy as np
from geo import *
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
def cables(seed, L=4., n=4):
    def f(g, lod):
        rs = np.random.default_rng(seed); t = np.linspace(-L/2, L/2, 9 if not lod else 4)
        for i in range(n):
            r = rs.choice([.011, .016, .022]); w = np.sin((t+L/2)/L*np.pi)*rs.uniform(-.10, .10)+np.sin((t+L/2)/L*2*np.pi)*rs.uniform(-.05, .05); x = (i-(n-1)/2)*.055
            g.tube(np.c_[x+w, t, np.full(len(t), r+.001)], r, 'rubber', 5, caps=False, tint=[(1, 1, 1), (1, 1, 1), (1.6, .9, .25), (.4, .7, 1.8)][i % 4])
        for y in (-L*.27, L*.22): g.rbox((-.17, y-.035, 0), (.17, y+.035, .052), 'rubber', .012, skip='z', tint=(3., 2.4, .3))
    return f
LIBF['cables_a'] = cables(1); LIBF['cables_b'] = cables(2, n=3)
def pillow(g, p, yaw, w, d, h, mat, tint, k=8):
    """soft closed bag"""
    u = np.linspace(0, 1, 5); P = []; A = np.linspace(0, 2*np.pi, k+1)[:-1]; sq = lambda c: np.sign(c)*np.abs(c)**.62
    for z, r in ((0., .80), (.22, .99), (.55, 1.), (.86, .80)): P.append(np.c_[sq(np.cos(A))*w/2*r, sq(np.sin(A))*d/2*r, np.full(k, z*h)])
    P = np.concatenate(P); P *= 1+np.random.default_rng(int(abs(p[0]*91+p[1]*37+p[2]*11)*100)).normal(0, .045, (len(P), 1))*[1, 1, .4]; V = np.r_[P, [[0, 0, h]]]; F = []
    for j in range(3):
        for i in range(k): a, b = j*k+i, j*k+(i+1) % k; F += [(a, b, b+k), (a, b+k, a+k)]
    F += [(3*k+i, 3*k+(i+1) % k, 4*k) for i in range(k)]; N = V/np.array([w*w/4, d*d/4, h*h*.6]) - np.array([0, 0, .55*h/(h*h*.6)]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; N[-1] = (0, 0, 1)
    with g(move(*p)@rot('z', yaw)): g.add('solid', V, F, V[:, :2], mat, nrm=N, tint=tint)
@prop
def sandbags(g, lod):
    """seven sandbags used as weights"""
    rs = np.random.default_rng(7)
    for (x, y, z), a in (((0, -.42, 0), .1), ((.02, .02, 0), -.08), ((-.02, .46, 0), .05), ((.0, -.2, .13), 1.4), ((.02, .26, .13), 1.7), ((.0, .02, .25), .2), ((.42, .3, 0), .9)): pillow(g, (x, y, z), a+rs.normal(0, .05), .56, .36, .15, 'fabric', tuple(np.array((.62, .60, .54))*rs.uniform(.8, 1.1)), 8 if not lod else 6)
    g.coll((-.3, -.65, 0), (.3, .7, .38))
@prop
def bag_pile(g, lod):
    """bags of the shops waiting for the collection, under a blue net"""
    rs = np.random.default_rng(9)
    for x, y, z, s in ((0, -.5, 0, .62), (.05, .08, 0, .66), (-.02, .62, 0, .56), (.42, -.18, 0, .5), (.40, .42, 0, .54), (.1, -.2, .36, .5), (.12, .35, .34, .48)):
        c = [(.72, .74, .74), (.60, .65, .68), (.50, .58, .66)][rs.integers(3)]; pillow(g, (x, y, z), rs.uniform(0, 3), s, s*.86, s*.74, 'plastic', c, 9); a = rs.uniform(0, 6.3); g.tube([(x, y, z+s*.70), (x+.01, y, z+s*.77), (x+.05*np.cos(a), y+.05*np.sin(a), z+s*.90)], (.06, .016, .034), 'plastic', 6, tint=c)
    g.rbox((-.30, 1.0, 0), (.12, 1.48, .30), 'fabric', .012, tint=(.55, .40, .24)); g.rbox((-.26, 1.02, .30), (.08, 1.40, .52), 'fabric', .012, tint=(.60, .45, .28)); g.coll((-.4, -.85, 0), (.75, 1.5, .7))
@prop
def pallet_panels(g, lod):
    """pallet with spare advertising panels, strapped"""
    for y in (-.5, 0, .5): g.rbox((-.4, y-.05, 0), (.4, y+.05, .10), 'wood', .004, skip='z')
    for x in np.linspace(-.35, .35, 5): g.rbox((x-.05, -.6, .10), (x+.05, .6, .122), 'wood', .003)
    rs = np.random.default_rng(3); z = .124
    for i in range(9): h = .022; o = rs.normal(0, .008, 2); g.rbox((-.40+o[0], -.98+o[1], z), (.40+o[0], .98+o[1], z+h), 'plastic', .003, tint=[(.8, .8, .8), (.55, .56, .58), (.85, .85, .82)][i % 3]); z += h+.002
    g.face((-.38, .95, z+.001) if 0 else (.38, -.95, z+.001), (0, 1.9, 0), (-.76, 0, 0), 'race', 'board_kizami')
    for y in (-.45, .45): g.rbox((-.415, y-.02, .10), (.415, y+.02, z+.006), 'fabric', .003, tint=(.9, .35, .02))
    g.coll((-.42, -1, 0), (.42, 1, z))
@prop
def toilet_cabin(g, lod):
    """portable cabin with translucent roof, door at the front"""
    C = (.24, .42, .50); g.rbox((-1.1, -.55, 0), (0, .55, .14), 'plastic', .02, skip='z', tint=(.25, .25, .26)); g.rbox((-1.08, -.53, .14), (-.03, .53, 2.16), 'plastic', .04, tint=C); g.rbox((-1.12, -.57, 2.13), (.01, .57, 2.22), 'plastic', .03, tint=(.85, .87, .86)); g.lathe([(.0, 0)], 'plastic') if 0 else None
    with g(move(-.55, 0, 2.2)): g.rbox((-.42, -.42, 0), (.42, .42, .12), 'plastic', .08, tint=(1.1, 1.1, 1.05), glow=.25)
    g.rbox((-.034, -.36, .22), (-.008, .36, 2.05), 'plastic', .008, tint=(.70, .73, .73)); g.rbox((-.012, .24, 1.02), (.022, .30, 1.22), 'plastic', .008, tint=(.1, .1, .1)); g.rbox((-.010, .235, 1.30), (.0, .305, 1.35), 'plastic', .002, tint=(.05, .5, .12)); g.rbox((-.010, -.22, 1.62), (-.002, .22, 1.84), 'plastic', .002, tint=(.92, .92, .9))
    for i in range(6): g.rbox((-.010, -.26, .32+i*.035), (.0, .26, .345+i*.035), 'plastic', .003, tint=(.45, .48, .48)) if not lod else None
    for s in (-1, 1): [g.rbox((-.95+i*.30, min(s*.53, s*.545), .3), (-.75+i*.30, max(s*.53, s*.545), 2.0), 'plastic', .006, tint=tuple(np.array(C)*.94)) for i in range(3)]
    g.tube([(-.98, -.45, 2.2), (-.98, -.45, 2.62)], .045, 'plastic', 8, tint=(.25, .25, .26)); g.coll((-1.1, -.55, 0), (0, .55, 2.25))
@prop
def stall(g, lod):
    """3 x 3 m sales tent with pointed roof, counter, crates and lamps; closed for the night, one light left on"""
    W = 3.; h = 2.35; T = (1.05, 1.04, 1.0); y = W/2
    for x in (-W+.05, -.05):
        for s in (-1, 1): g.rbox((x-.03, s*(y-.05)-.03, 0), (x+.03, s*(y-.05)+.03, h), 'galvanized', .006, skip='z'); g.rbox((x-.12, s*(y-.05)-.12, 0), (x+.12, s*(y-.05)+.12, .10), 'concrete', .012, skip='z')
    n = 6; A = np.array([(-W, -y), (0, -y), (0, y), (-W, y)]); ap = np.array([-W/2, 0, h+1.25])      # roof hangs in a curve
    for i in range(4):
        a, b = np.r_[A[i], h], np.r_[A[(i+1) % 4], h]; t = np.linspace(0, 1, n)[:, None]; L = a+(ap-a)*t; R = b+(ap-b)*t; sag = -.30*np.sin(np.pi*t[:, 0])**1.*(1-.35*t[:, 0]); L[:, 2] += sag; R[:, 2] += sag
        o = np.cross(b-a, ap-a); o = o if o[2] > 0 else -o; V = np.r_[L, R]; F = np.array([q for k in range(n-1) for q in ((k, n+k, n+k+1), (k, n+k+1, k+1))]); c = np.cross(V[F[0, 1]]-V[F[0, 0]], V[F[0, 2]]-V[F[0, 0]]); F = F if c@o > 0 else F[:, ::-1]; d = np.gradient(L, axis=0)+np.gradient(R, axis=0); nn = np.cross(d, b-a); nn *= np.sign(nn[:, 2:3]); nn /= np.linalg.norm(nn, axis=1)[:, None]; U = np.r_[np.c_[t*1.9, t*0], np.c_[t*1.9, t*0+W]]
        g.add('solid', V, F, U, 'tarp', nrm=np.r_[nn, nn], tint=T); g.add('solid', V-(0, 0, .008), F[:, ::-1], U, 'tarp', nrm=-np.r_[nn, nn], tint=(.8, .8, .78))
        w = (b-a)/W; nr = np.array([w[1], -w[0], 0]); w = w*.0125; g.quad('solid', [a-w-(0, 0, .32)+nr*.012, b+w-(0, 0, .32)+nr*.012, b+w+nr*.012, a-w+nr*.012], 'tarp', tint=(.62, .05, .05)); g.quad('solid', [b-(0, 0, .32), a-(0, 0, .32), a, b], 'tarp', tint=(.5, .05, .05))
        if not lod: g.tube([a, b], .02, 'galvanized', 5, caps=False)
    g.face((.026, -1.2, h-.30), (0, 2.4, 0), (0, 0, .27), 'race', 'garage_board', uv=(lambda q: q)(item('race', 'garage_board')['uv']))
    for s in (-1, 1): q = [(-W+.02, s*(y-.02), .05), (-.02, s*(y-.02), .05), (-.02, s*(y-.02), h-.02), (-W+.02, s*(y-.02), h-.02)]; g.quad('solid', q if s < 0 else q[::-1], 'tarp', tint=T); q = np.array(q)-(0, s*.012, 0); g.quad('solid', q[::-1] if s < 0 else q, 'tarp', tint=(.8, .8, .78))
    q = np.array([(-W+.02, y-.02, .05), (-W+.02, -y+.02, .05), (-W+.02, -y+.02, h-.02), (-W+.02, y-.02, h-.02)]); g.quad('solid', q, 'tarp', tint=T); g.quad('solid', q[::-1]+(.012, 0, 0), 'tarp', tint=(.8, .8, .78))
    g.rbox((-.75, -1.3, .72), (-.10, 1.3, .76), 'wood', .006); g.rbox((-.14, -1.3, .04), (-.12, 1.3, .72), 'fabric', .004, tint=(.62, .05, .05)); g.face((-.1185, -1.2, .14), (0, 2.4, 0), (0, 0, .52), 'race', 'safety', uv=(lambda q: (q[0], q[1]+(q[3]-q[1])*.25, q[2], q[3]-(q[3]-q[1])*.25))(item('race', 'safety')['uv'])) if 0 else None
    pillow(g, (-.42, .1, .765), .1, .6, 2.1, .30, 'tarp', (.25, .33, .42), 10)
    for x, yy, z, c in ((-2.4, -.9, 0, (.7, .55, .1)), (-2.45, -.35, 0, (.1, .3, .6)), (-2.4, -.9, .31, (.7, .55, .1)), (-2.4, .8, 0, (.5, .5, .5))): g.rbox((x-.2, yy-.26, z), (x+.2, yy+.26, z+.30), 'plastic', .02, tint=c)
    g.lathe([(.0, 2.02), (.05, 2.03), (.065, 2.08), (.05, 2.13), (0, 2.14)], 'plastic', 8, tint=(1, .86, .62), glow=24.) if 0 else None
    with g(move(-W/2, 0, 0)): g.tube([(0, 0, 2.2), (0, 0, 3.0)], .006, 'rubber', 3, caps=False); g.lathe([(0, 2.10), (.045, 2.115), (.06, 2.16), (.04, 2.21), (.02, 2.24), (0, 2.24)], 'plastic', 8, tint=(1, .84, .60), glow=26.)
    g.light((-W/2, 0, 2.05), (1, .84, .60), 14., .06, 'led'); g.coll((-W, -y, 0), (0, y, h))
def feather(nm):
    def f(g, lod):
        """curved pole flag on a cross foot"""
        for k in range(2):
            with g(rot('z', k*np.pi/2+.4)): g.rbox((-.42, -.025, 0), (.42, .025, .03), 'galvanized', .006, skip='z')
        z = np.linspace(.03, 3.75, 8); g.tube(np.r_[np.c_[z*0, z*0, z], [(0, .16, 4.05), (0, .42, 4.22), (0, .74, 4.24)]], .012, 'plastic', 6, tint=(.9, .9, .9)); a, b, c, d = item('race', nm)['uv']; m = 6; ys = np.linspace(.03, .84, m); zt = np.interp(ys, [0, .16, .42, .84], [3.80, 4.03, 4.20, 4.22]); w = .05*np.sin(ys*7.); z0 = .75+ys*.35
        for i in range(m-1):
            u0, u1 = a+(c-a)*i/(m-1), a+(c-a)*(i+1)/(m-1); q = np.array([(w[i], ys[i], z0[i]), (w[i+1], ys[i+1], z0[i+1]), (w[i+1], ys[i+1], zt[i+1]), (w[i], ys[i], zt[i])]); uv = [(u0, b), (u1, b), (u1, d), (u0, d)]; g.quad('sign', q, 'race', uv=uv); g.quad('sign', q[::-1]-(.003, 0, 0), 'race', uv=[(a+c-u, v) for u, v in uv][::-1])
        g.coll((-.05, -.05, 0), (.05, .05, 4))
    return f
for q in ('kurogane', 'hinode', 'kizami', 'suzuran', 'amatsu', 'tomaru'): LIBF['feather_'+q] = feather('flag_'+q)
@prop
def sweep_kit(g, lod):
    """brooms, shovel and a tub of absorbent of the marshals, leaning on a rack"""
    g.rbox((-.05, -.6, .55), (0, .6, .60), 'wood', .005); [g.rbox((-.05, y-.03, 0), (0, y+.03, 1.0), 'wood', .005, skip='z') for y in (-.55, .55)]; [g.tube([(-.35, y, .02), (-.02, y, .8)], .016, 'wood', 5) for y in (-.55, .55)]
    for y, c in ((-.35, (.75, .08, .05)), (-.1, (.1, .3, .7))): g.tube([(.22, y, .12), (.02, y+.03, 1.45)], .013, 'wood', 6); g.rbox((.14, y-.20, .05), (.30, y+.20, .12), 'wood', .01); g.rbox((.15, y-.19, 0), (.29, y+.19, .06), 'fabric', .012, tint=c)
    g.tube([(.18, .18, .32), (.02, .2, 1.35)], .015, 'wood', 6); g.rbox((.16, .05, .02), (.19, .31, .36), 'steel_paint', .008, tint=(.3, .32, .34))
    with g(move(.30, .52, 0)): g.lathe([(.14, 0), (.17, .34), (.18, .345), (.18, .36), (.0, .36)], 'plastic', 12, tint=(.85, .85, .82))
    g.coll((-.35, -.65, 0), (.45, .7, 1.2))
