"""The town at the lake: houses along the road, poles with wires, the great red gate over the road, landing stage with boats, the lake"""
from houses import *
VER = dict(tint=(.78, .085, .035)); BLK = dict(tint=(.03, .03, .035)); WL = 1268.95
KEEP = []                                                                          # (s0, s1, d0, d1) no trees here
def lamps(L, M): return [lamp((M @ A(*l[1], 1))[:3].tolist(), l[2], l[3], l[4], 'lamp') for l in L]
def site(m, L, s0, side, d0, f, w, dep, ap=2.6, xl=.5, xr=.5, **k):
    """puts a house of width w, its middle at s0, its front at distance d0 from the centre line"""
    e = side; smp = [(s0+x, e*(d0+y)) for x in np.linspace(-w/2, w/2, 4) for y in np.linspace(-ap, dep, 5)]; g = np.array([float(gz(a, b)[0])+C.at('z', a)-C.at('z', s0) for a, b in smp]); up = max(.03, float(np.quantile(g, .8))+.06, float(g[[i for i, (a, b) in enumerate(smp) if abs(b) <= d0+.1]].max())+.04); drop = float(up-g.min())+.7
    t, n = C.at('t', s0), C.at('n', s0); c = C.pos(float(s0), e*d0, 0); X = e*t; Y = e*n; M = np.eye(4); M[:2, 0] = X; M[:2, 1] = Y; M[:3, 3] = c-np.r_[X, 0]*w/2+[0, 0, up]; q = Mesh(); l = []; plinth(q, w, dep, drop, ap, xl, xr, low=lambda x: float(gz(s0+e*(x-w/2), e*(d0-ap))[0])+C.at('z', s0+e*(x-w/2))-C.at('z', s0)-up); f(q, l, w=w, d=dep, **k); m.join(q, M); L += lamps(l, M); KEEP.append((s0-w/2-2.5, s0+w/2+2.5, *sorted((e*(d0-ap-1.), e*(d0+dep+3.))))); return M, up
PAVE = ((1, 9302, 9506), (1, 9596, 9748), (-1, 9302, 9524), (-1, 9590, 9748)); LOTS = ((1, 9351.2, 9364.8, 16.6), (-1, 9419.2, 9433.6, 16.4))     # pavements; car parks between the houses (side, s0, s1, depth)
def lot_at(s, e): return max([np.clip(min(s-a, b-s)/1.2+1, 0, 1) for f, a, b, _ in LOTS if f == e]+[0.])
_B = {}
def backline(s, e):
    """height of the rear edge of the pavement: over the ground, smoothed along the road"""
    if e not in _B: S = np.arange(9290, 9762, 2.); g = np.array([max(float(gz(v, e*(6.3+hw(v, e)-3.55))[0]), float(gz(v, e*(5.4+hw(v, e)-3.55))[0]))+.05 for v in S]); g = np.maximum(np.maximum(g, np.r_[g[1:], 0]), np.r_[0, g[:-1]]); _B[e] = S, np.convolve(np.pad(np.maximum(g, .19), 2, 'edge'), [.2]*5, 'valid')
    return float(np.interp(s, *_B[e]))
def pz(s, e, D):
    """surface of the pavement and what lies behind it, D = distance on the standard road"""
    k = .17-.05*lot_at(s, e); return k+(backline(s, e)-k)*np.clip((D-4.36)/1.94, 0, 1)
ASIDE = {(1, 9694): 9692.5, (1, 9374): 9371.8, (1, 9616): 9612.8, (-1, 9636): 9638., (-1, 9714): 9712.4, (1, 9668): 9665.6, (-1, 9740): 9742.5, (1, 9441): 9443.2}      # boxes and lamps that make room for the arrow posts, flags and post markers of the prop kit
def pave(m):
    """raised pavement: granite kerb, block paving, covered gutter at its rear edge; lamps, planters"""
    q = Mesh(); r = np.random.default_rng(8)
    for e, a, b in PAVE:
        S = np.unique(np.r_[div(a, b, 2.4), [v for f, x, y, _ in LOTS if f == e for v in (x-1.2, x, y, y+1.2)]]); h = [hw(s, e)-3.55 for s in S]; Z = lambda D: [pz(s, e, D) for s in S]
        row = lambda *P: [[(s, e*(D+k), z(s, D) if callable(z) else z) for D, z in P] for s, k in zip(S, h)]; f = lambda s, D: pz(s, e, D); dn = lambda s, D: float(gz(s, e*(D+hw(s, e)-3.55))[0])-.25
        ribs(q, row((4.155, .06), (4.16, f)), 'kerb_granite', tint=(.8, .79, .76)); ribs(q, row((4.16, f), (4.36, f)), 'kerb_granite', tint=(.86, .85, .82)); ribs(q, row((4.36, f), (5.3, f), (6.3, f)), 'paving_tile', tint=(.95, .92, .88)); ribs(q, row((6.71, f), (6.95, dn)), 'concrete', tint=(.6, .58, .54)); C_ = div(a, b, .8)
        for i, (x, y) in enumerate(zip(C_, C_[1:])):                                 # gutter: concrete covers, a grating now and then
            p = [(v, e*(D+hw(v, e)-3.55), pz(v, e, 6.3)) for v, D in ((x, 6.3), (y, 6.3), (y, 6.71), (x, 6.71))]; p = p if e > 0 else p[::-1]; t = r.uniform(.62, .86); q.quad('solid', p[::-1] if np.cross(A(*p[1])-p[0], A(*p[2])-p[0])[2] < 0 else p, 'grate' if i % 7 == 0 else 'concrete', tint=(.8, .8, .8) if i % 7 == 0 else (t, t*.98, t*.93))
        ends = lambda s, w: q.quad('solid', [(s, e*(D+hw(s, e)-3.55), z) for D, z in ((4.16, -.1), (6.71, -.2), (6.71, f(s, 6.71)), (4.16, f(s, 4.16)))][::w*e], 'kerb_granite', tint=(.8, .79, .76)); ends(a, -1); ends(b, 1); KEEP.append((a-1, b+1, *sorted((e*4., e*7.2))))
        for i, s in enumerate(np.arange(a+9., b-4, 26.)):                            # small lamps in an old style, flower boxes between
            v = ASIDE.get((e, int(s)), s); lot_at(s, e) == 0 and (s < 9590) == (e > 0) and lantern(m, v, e*(4.72+hw(v, e)-3.55), pz(v, e, 4.72), e)
            if lot_at(s+11., e) == 0 and s+11. < b-2: v = ASIDE.get((e, int(s+11.)), s+11.); box_(m, v, e*(4.72+hw(v, e)-3.55), pz(v, e, 4.72), i)
    lay(q, m)
def lantern(m, s, d, z, e):
    """black post with two milk-glass lamps and a cloth"""
    q = Mesh(); lathe(q, [(.17, 0), (.17, .1), (.1, .2), (.075, .8), (.05, .95), (.042, 3.4), (.06, 3.45), (.03, 3.8), (.0, 3.86)], (0, 0, 0), 'steel_paint', n=8, **BLK); tube(q, [(0, -.52, 3.42), (0, -.3, 3.55), (0, 0, 3.5), (0, .3, 3.55), (0, .52, 3.42)], .022, 'steel_paint', n=5, **BLK)
    for y in (-.52, .52): lathe(q, [(.03, -.06), (.14, .0), (.17, .14), (.15, .3), (.08, .38)], (0, y, 3.02), 'plastic', n=8, tint=(1, .93, .8), glow=1.5); lathe(q, [(.09, .37), (.19, .4), (.05, .5), (.0, .52)], (0, y, 3.02), 'steel_paint', n=8, **BLK)
    uv, w, h = sign('nobori_momiji', 'rest'); w, h = .42, .42*h/w; x0, x1 = sorted((-e*.07, -e*(.07+w))); z0 = 1.5
    for x_, y_, U in (((x0, x1), -.004, (uv[0], uv[2])), ((x1, x0), .004, (uv[0], uv[2]))): q.quad('sign', [(x_[0], y_, z0), (x_[1], y_, z0), (x_[1], y_, z0+h), (x_[0], y_, z0+h)], 'rest', uv=[(U[0], uv[1]), (U[1], uv[1]), (U[1], uv[3]), (U[0], uv[3])])
    [tube(q, [(0, 0, v), (-e*(.1+w), 0, v)], .012, 'steel_paint', n=4, **BLK) for v in (z0-.01, z0+h+.01)]; m.join(q, to(s, d, z))
def box_(m, s, d, z, k): q = Mesh(); q.box((-.24, -.6, 0), (.24, .6, .42), 'wood', skip='z', **WOOD); q.box((-.27, -.63, .42), (.27, .63, .47), 'wood', skip='z', tint=(.5, .42, .34)); [tuft(q, (0, y, .4), ['bush_red', 'bush_yellow', 'kumazasa', 'fern_brown'][(k+i) % 4], .62, n=2) for i, y in enumerate((-.36, 0, .36))]; m.join(q, to(s, d, z))
def lots(m):
    """small car parks: asphalt, white bays, wheel stops, board"""
    q = Mesh(); gg = lambda s, d: float(gz(s, d)[0])+.115
    for e, a, b, dp in LOTS:
        S = div(a, b, 2.3); D = [6.71, 8.2, 10.4, 13., dp-.3, dp]; z = lambda s, d: max(gg(s, e*d), 0) if d > 6.8 else pz(s, e, 6.71); ribs(q, [[(s, e*d, z(s, d)-(.4 if j == len(D)-1 else 0)) for j, d in enumerate(D)] for s in S], 'asphalt_old', tint=(1.05, 1.05, 1.05)); n = int((b-a-.6)/2.55); x0 = (a+b)/2-n*1.275; dz = lambda s, d: float(np.interp(d, D[:5], [z(s, v) for v in D[:5]]))+.012
        def stripe(s0, s1, d0, d1):
            t = div(d0, d1, 1.3)
            for u, v in zip(t, t[1:]): p = [(s0, e*u, dz(s0, u)), (s1, e*u, dz(s1, u)), (s1, e*v, dz(s1, v)), (s0, e*v, dz(s0, v))]; q.quad('solid', p if e > 0 else p[::-1], 'line_white', tint=(.8, .8, .78))
        for i in range(n+1): x = x0+i*2.55; stripe(x-.06, x+.06, dp-5.6, dp-.7)
        stripe(x0, x0+n*2.55, dp-.82, dp-.7) if 0 else None
        for i in range(n):
            x = x0+(i+.5)*2.55; [q.box((x+g-.3, min(e*(dp-1.45), e*(dp-1.32)), dz(x, dp-1.4)-.02), (x+g+.3, max(e*(dp-1.45), e*(dp-1.32)), dz(x, dp-1.4)+.1), 'concrete', skip='z', tint=(.75, .74, .7)) for g in (-.55, .55)]
        KEEP.append((a-1, b+1, *sorted((e*4., e*(dp+1.5)))))
    lay(q, m)
def spots():
    """loose props of the kit before the shops: world x, y, z, yaw (they look along +x at yaw 0)"""
    o = []
    def put(k, s, D, e, u=None, turn=0.):
        t = np.ravel(C.at('t', s))[:2]; n = np.ravel(C.at('n', s))[:2]*-e; p = np.ravel(C.pos(float(s), e*(D+hw(s, e)-3.55), 0)); z = pz(s, e, D) if D < 6.7 else float(gz(s, e*D)[0])+.115 if u is None else u; o.append([k, *[round(float(v), 3) for v in (p[0], p[1], p[2]+z, np.arctan2(n[1], n[0])+turn)]])
    for k, s, D, e, *t in (('bench_wood', 9313.6, 5.95, 1), ('vending_b', 9325.0, 7.6, 1), ('vending_a', 9326.1, 7.6, 1), ('bench_wood', 9339.6, 5.95, 1), ('r_park_p', 9350.6, 5.95, 1), ('bin_pair', 9327.3, 7.6, 1), ('bench_wood', 9378.8, 5.95, 1), ('vending_c', 9380., 7.8, 1), ('vending_a', 9381.1, 7.8, 1), ('bench_iron', 9390.5, 5.95, 1), ('r_menu_board', 9366.9, 5.9, 1, .3), ('bench_wood', 9489.6, 5.95, 1), ('vending_b', 9476.6, 7.8, 1), ('nobori_amazake', 9366.0, 5.9, 1), ('nobori_dango', 9312.4, 5.9, 1), ('r_menu_board', 9323.4, 5.9, 1, -.2),
                           ('bench_wood', 9334.4, 5.95, -1), ('vending_a', 9346.8, 7.7, -1), ('vending_c', 9347.9, 7.7, -1), ('bin_pair', 9349.2, 7.7, -1), ('bench_wood', 9352.6, 5.95, -1), ('picnic', 9361.8, 8.2, -1, .2), ('nobori_yuba', 9345.4, 5.9, -1), ('bench_iron', 9392.6, 5.95, -1), ('r_menu_board', 9403.2, 5.9, -1, .2), ('nobori_coffee', 9393.4, 5.9, -1), ('r_park_p', 9418.6, 5.95, -1), ('vending_b', 9434.8, 7.7, -1), ('bench_wood', 9723.4, 5.95, -1), ('vending_a', 9734.2, 7.7, -1), ('nobori_momiji', 9722.6, 5.9, -1), ('bench_wood', 9619.4, 5.95, 1), ('nobori_oden', 9608.8, 5.9, 1)): put(k, s, D, e, None, *t)
    # what props/place.py sets on the old verge gives way to the pavement; the same things again, at the height of the paving
    for k, s, D, e in (('post_chuzenjiko', 9306.6, 5.85, -1), ('vending_a', 9307.7, 5.8, -1), ('vending_c', 9308.9, 5.8, -1), ('bin_pair', 9310.1, 5.8, -1), ('nobori_soba', 9340.8, 4.9, 1), ('nobori_dango', 9341.9, 4.9, 1), ('nobori_amazake', 9343., 4.9, 1), ('phone_booth', 9400.8, 5.75, -1), ('vending_b', 9436.6, 5.8, 1), ('vending_a', 9437.7, 5.8, 1), ('bin_pair', 9439., 5.8, 1), ('nobori_coffee', 9440.2, 4.9, 1), ('nobori_momiji', 9490.6, 4.9, -1), ('nobori_momiji', 9491.7, 4.9, -1), ('nobori_kaji', 9492.9, 4.9, -1),
                       ('vending_c', 9612.6, 5.8, -1), ('vending_b', 9613.7, 5.8, -1), ('bin_pair', 9615., 5.8, -1), ('r_menu_board', 9616.4, 5.8, -1), ('nobori_dango', 9668.6, 5., 1), ('nobori_yuba', 9669.7, 5., 1), ('nobori_soba', 9670.9, 5., 1), ('r_menu_board', 9672.2, 5.4, 1), ('post_kegon', 9716.6, 5.85, -1), ('nobori_coffee', 9719.8, 4.9, -1)): put(k, s, D, e)
    for s, e in ((9375, 1), (9455, 1), (9615, 1), (9695, 1), (9315, -1), (9395, -1), (9475, -1), (9635, -1), (9715, -1)): put('snowarrow', s, 4.73, e)
    for e, a, b, dp, V in ((*LOTS[0], ((0, 'van_grey', 1), (3, 'van_service', 0))), (*LOTS[1], ((1, 'van_grey', 0), (2, 'van_grey', 1), (4, 'van_service', 1)))):   # parked: nose out or nose in
        n = int((b-a-.6)/2.55); x0 = (a+b)/2-n*1.275
        for i, k, out_ in V: put(k, x0+(i+.5)*2.55, dp-5.75 if out_ else dp-1., e, float(gz(x0+(i+.5)*2.55, e*(dp-3.2))[0])+.12, 0. if out_ else np.pi)
    json.dump(o, open(DIR+'/.keep_spots', 'w'))
def yards(m):
    """what lies between the houses: forecourts of old asphalt behind the pavement, block walls, fences, hedges"""
    q = Mesh(); gg = lambda s, d: float(gz(s, d)[0])
    for e, a, b in ((1, 9306, 9350.2), (1, 9365.8, 9414), (-1, 9329, 9408), (1, 9460, 9494), (-1, 9434.4, 9448), (1, 9605, 9622), (-1, 9624, 9641), (1, 9696, 9716), (-1, 9721, 9737)):
        S = div(a, b, 2.5); D = [6.71, 7.4, 8.8, 10.2]; T = np.clip(np.minimum(S-a, b-S)/1.2, 0, 1); rows = []
        for s, t in zip(S, T): h = hw(s, e)-3.55; rows.append([(s, e*(d+h), (pz(s, e, 6.7)-.01 if i == 0 else gg(s, e*(d+h))+.11) if t > 0 else gg(s, e*(d+h))-.12) for i, d in enumerate(D)])
        for r in rows: r[-1] = (*r[-1][:2], r[-1][2]-.12)
        ribs(q, rows, 'asphalt_old', tint=(1, 1, 1))
    def run(s0, s1, d0, d1, e, kind):
        n = max(1, int(np.hypot(s1-s0, d1-d0)/2.)); P = [(s0+(s1-s0)*i/n, e*(d0+(d1-d0)*i/n)) for i in range(n+1)]; Z = [gg(*p) for p in P]
        for i in range(n):
            (sa, da), (sb, db), za, zb = P[i], P[i+1], Z[i], Z[i+1]; z = max(za, zb); lo = min(za, zb)-.4; u = A(sb-sa, db-da); l = np.linalg.norm(u); u /= l; M = A([u[0], -u[1], 0, sa], [u[1], u[0], 0, da], [0, 0, 1, z], [0, 0, 0, 1]); g = Mesh()
            if kind == 'block': g.box((0, -.06, lo-z), (l, .06, 1.4), 'concrete_panel', skip='xXz', tint=(.72, .7, .64)); g.box((0, -.085, 1.4), (l, .085, 1.47), 'concrete', skip='xX', tint=(.62, .6, .55)); i % 2 == 0 and g.box((-.1, -.1, lo-z), (.1, .1, 1.5), 'concrete', skip='z', tint=(.62, .6, .55))
            if kind == 'fence': [g.box((j*l/9+.01, -.015, .1), ((j+1)*l/9-.01, .015, 1.35-.02*(j % 2)), 'wood', skip='', **WOOD) for j in range(9)]; [g.box((0, .015, h), (l, .055, h+.07), 'wood', skip='xX', **WOOD) for h in (.3, 1.05)]; g.box((-.05, -.05, lo-z), (.05, .05, 1.45), 'wood', skip='z', **WOOD)
            if kind == 'hedge': [tuft(g, (l*(j+.5)/3, R.uniform(-.1, .1), -.05), ['bush_red', 'bush_yellow', 'bush_red_b', 'kumazasa'][(i+j) % 4], R.uniform(.9, 1.35), n=2) for j in range(3)]
            q.join(g, M)
    for a in ((9324.2, 9326.6, 10.2, 10.2, 1, 'fence'), (9337, 9340., 10.8, 10.8, 1, 'block'), (9350.6, 9365.6, 17.6, 17.6, 1, 'hedge'), (9350.6, 9350.6, 10., 19., 1, 'block'), (9365.4, 9365.4, 10, 19, 1, 'fence'), (9378.6, 9393., 11, 11, 1, 'fence'), (9311.6, 9311.6, 11, 20, 1, 'fence'), (9410.6, 9426, 10.5, 10.5, 1, 'hedge'), (9426, 9446, 10.2, 10.2, 1, 'block'), (9474, 9478, 10.5, 10.5, 1, 'fence'),
              (9346, 9351.5, 10.4, 10.4, -1, 'fence'), (9361.5, 9377.5, 10., 10., -1, 'block'), (9390, 9392.8, 10.4, 10.4, -1, 'fence'), (9404, 9418.6, 10., 10., -1, 'hedge'), (9418.6, 9434., 17.4, 17.4, -1, 'hedge'), (9318, 9333, 10.2, 10.2, -1, 'hedge'), (9445, 9466, 10., 10., -1, 'fence'), (9592, 9607.5, 10., 10., 1, 'hedge'), (9638, 9654, 10., 10., -1, 'fence'), (9680, 9696, 10.4, 10.4, 1, 'block'), (9716, 9732, 10.4, 10.4, 1, 'hedge'), (9735, 9752, 10., 10., -1, 'block')): run(*a)
    lay(q, m)
def torii(m, L, s0, span=6.7, H=12.2):
    """ryobu-type gate: two leaning pillars with small posts before and behind, double lintel with raised ends, tie beam, name board"""
    q = Mesh(); r = .62; lean = .035; zt = H-1.55; f = lambda z: span-lean*z
    base = {e: float(gz(s0, -e*(span+.1))[0]) for e in (1, -1)}
    for e in (1, -1):
        zz = np.array([.0, .9, .901, 2.4, 4.2, 6., 7.8, 9.4, zt]); X = lambda z: e*f(z)
        lathe(q, [(1.06, base[e]-1.), (1.06, .28), (.98, .36), (.0, .36)][:3], (X(0), 0, 0), 'concrete', n=18, tint=(.3, .3, .31)); q.add('solid', [(X(0)+1.012*np.cos(a), 1.012*np.sin(a), .344) for a in np.linspace(0, 2*np.pi, 18, endpoint=False)], [(0, i, i+1) for i in range(1, 17)], np.zeros((18, 2)), 'concrete', nrm=(0, 0, 1), tint=(.3, .3, .31))
        tube(q, [(X(z), 0, z) for z in (.36, .8, 1.3)], [r+.05]*3, 'steel_paint', n=20, ends=False, **BLK); lathe(q, [(r, 0), (r+.05, 0)][::-1], (X(1.3), 0, 1.3), 'steel_paint', n=20, **BLK)
        z = np.linspace(1.3, zt, 9); tube(q, [(X(v), 0, v) for v in z], r-.012*(z-1.3), 'steel_paint', n=20, ends=False, **VER)
        lathe(q, [(r-.1, 0), (r+.12, .02), (r+.16, .22), (r+.02, .26)], (X(zt), 0, zt-.26), 'steel_paint', n=20, **BLK)
        for y in (-1, 1):                                                          # small posts and their tie bars
            Y = y*2.25; tube(q, [(X(0), Y*1.05, base[e]-.8), (X(0), Y*1.05, .5)], .5, 'concrete', n=12, tint=(.3, .3, .31)); tube(q, [(X(0), Y*1.05, .5), (X(1.), Y*1.03, 1.1)], .345, 'steel_paint', n=12, ends=False, **BLK); tube(q, [(X(1), Y*1.03, 1.1), (X(2.4), Y, 2.5), (X(4.6), Y*.97, 4.7)], .3, 'steel_paint', n=12, ends=False, **VER)
            q.box((X(4.7)-.5, Y*.97-.5, 4.7), (X(4.7)+.5, Y*.97+.5, 4.82), 'metal_dark', **BLK); q.add('solid', [(X(4.7)+a*.5, Y*.97+b*.5, 4.82) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(X(4.7), Y*.97, 5.12)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], np.zeros((5, 2)), 'metal_dark', nrm=[(-.4, -.4, .8), (.4, -.4, .8), (.4, .4, .8), (-.4, .4, .8), (0, 0, 1)], **BLK)
        for z in (1.75, 3.75): q.box((X(z)-.12, -2.62, z), (X(z)+.12, 2.62, z+.42), 'steel_paint', **VER)
    zn = zt-1.9; X1 = f(zn)+1.55; q.box((-X1, -.2, zn), (X1, .2, zn+.72), 'steel_paint', **VER)                   # tie beam with wedges
    for e in (1, -1): [q.box((min(e*(f(zn)+a), e*(f(zn)+a+.3)), -.28, zn+.72), (max(e*(f(zn)+a), e*(f(zn)+a+.3)), .28, zn+.86), 'steel_paint', **BLK) for a in (-.95, .62)]
    n = 22; W2 = span+2.5; U = np.linspace(-1, 1, n+1); rise = lambda u: .72*np.abs(u)**2.6
    def lintel(z0, h, w0, w1, len0, len1, mat, k):
        for i in range(n):
            c = []
            for u in (U[i], U[i+1]): c.append([(u*len0, -w0, z0+rise(u)), (u*len1, -w1, z0+h+rise(u)*1.05), (u*len1, w1, z0+h+rise(u)*1.05), (u*len0, w0, z0+rise(u))])
            a, b = c
            for p in ([a[0], b[0], b[1], a[1]], [a[1], b[1], b[2], a[2]], [a[2], b[2], b[3], a[3]], [a[3], b[3], b[0], a[0]]): q.quad('solid', p, mat, **k)
            if i == 0: q.quad('solid', [a[0], a[1], a[2], a[3]], mat, **k)
            if i == n-1: q.quad('solid', [b[3], b[2], b[1], b[0]], mat, **k)
    lintel(zt, .62, .32, .34, W2-.35, W2-.22, 'steel_paint', VER); lintel(zt+.62, .5, .4, .46, W2-.1, W2+.12, 'steel_paint', VER); lintel(zt+1.12, .13, .66, .7, W2+.3, W2+.36, 'metal_dark', BLK); lintel(zt+1.25, .16, .7, .16, W2+.36, W2+.3, 'metal_dark', BLK)
    gz0, gz1 = zn+.5, zt+.35; q.box((-.72, -.62, gz0), (.72, -.44, gz1), 'steel_paint', skip='', **BLK); [q.box(a, b, 'brass', tint=(.75, .6, .3)) for a, b in (((-.78, -.68, gz0-.06), (.78, -.6, gz0+.08)), ((-.78, -.68, gz1-.08), (.78, -.6, gz1+.06)), ((-.78, -.68, gz0), (-.64, -.6, gz1)), ((.64, -.68, gz0), (.78, -.6, gz1)))]; q.box((-.1, -.5, zn+.72), (.1, .2, zt), 'steel_paint', skip='zZ', **VER)
    uv, w, h = sign('post_chuzenjiko'); q.quad('sign', [(-.16, -.626, gz0+.14), (.16, -.626, gz0+.14), (.16, -.626, gz1-.14), (-.16, -.626, gz1-.14)], 'iroha', uv=[(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])
    m.join(q, np.array([[*(-C.at('n', s0)), 0, 0], [*C.at('t', s0), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]).T @ np.eye(4) if 0 else to(s0)); KEEP.append((s0-7, s0+7, -10, 10))
def to(s0, d=0., u=0., yaw=0.):
    """matrix: x to the right of the course, y along it"""
    t, n = C.at('t', s0), C.at('n', s0); M = np.eye(4); M[:2, 0] = -n; M[:2, 1] = t; M[:3, 3] = C.pos(float(s0), float(d), 0)+[0, 0, u]; return M @ move(0, 0, 0, yaw)
def pole(m, L, s, d, H=9.2, arm=True, light=True):
    """concrete pole with cross arms, transformer or lamp"""
    g = float(gz(s, d)[0]); q = Mesh(); tube(q, [(0, 0, -.6), (0, 0, H*.5), (0, 0, H)], [.17, .14, .11], 'concrete', n=8, tint=(.72, .71, .67)); e = np.sign(d); lathe(q, [(.17, 1.5), (.175, 1.5), (.175, 1.9), (.17, 1.9)], (0, 0, 0), 'plastic', n=9, tint=(.8, .65, .1))
    for z, w in ((H-.3, .9), (H-1.15, .7)): q.box((-w, -.05, z-.05), (w, .05, z+.05), 'galvanized'); [lathe(q, [(.03, .05), (.05, .1), (.03, .15), (.05, .2), (.02, .24), (0, .24)], (x, 0, z), 'plastic', n=5, tint=(.85, .85, .82)) for x in (-w+.08, 0 if w > .8 else .25, w-.08)]
    if light: tube(q, [(e*.05, 0, 6.2), (e*.8, 0, 6.6), (e*1.6, 0, 6.65)], .035, 'galvanized', n=5); q.box((e*1.95-.35, -.12, 6.58), (e*1.95+.35, .12, 6.72), 'metal_panel', skip='z', tint=(.6, .6, .58)); q.quad('solid', [(e*1.95-.32, .1, 6.578), (e*1.95+.32, .1, 6.578), (e*1.95+.32, -.1, 6.578), (e*1.95-.32, -.1, 6.578)], 'plastic', tint=(.9, .95, 1), glow=.4)
    else: lathe(q, [(.0, -.0), (.24, .0), (.25, .05), (.25, .72), (.2, .8), (.0, .82)], (.42*e, 0, H-2.6), 'metal_panel', n=10, tint=(.6, .6, .58)); q.box((min(0, .42*e), -.03, H-2.3), (max(0, .42*e), .03, H-2.2), 'galvanized')
    M = to(s, d, g); m.join(q, M); return [(M @ A(x, 0, z, 1))[:3] for x, z in ((-.82, H-.02), (0, H-.02), (.82, H-.02), (-.62, H-.87), (.62, H-.87))]+[(M @ A(0, 0, H-1.9, 1))[:3]]
def wires(m, a, b):
    for i, (p, q) in enumerate(zip(a, b)):
        n = 5; t = np.linspace(0, 1, n+1); l = np.linalg.norm(q-p); P = p+(q-p)*t[:, None]; P[:, 2] -= 4*l*l*.00042*(1+.5*(i > 4))*t*(1-t); r = .011 if i < 5 else .03; d = (q-p)/l; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); u = np.cross(s, d); V = [s*np.cos(x)+u*np.sin(x) for x in (np.pi/2, np.pi*7/6, np.pi*11/6)]
        for j in range(3): v0, v1 = V[j], V[(j+1) % 3]; X = np.r_[P+v0*r, P+v1*r]; k = np.arange(n); m.add('solid', X, np.r_[np.c_[k, k+n+1, k+n+2], np.c_[k, k+n+2, k+1]][:, ::-1], np.zeros((len(X), 2)), 'rubber', nrm=np.r_[np.tile(v0, (n+1, 1)), np.tile(v1, (n+1, 1))], tint=(.5, .5, .5))
def rowboat(m, M, k):
    q = Mesh(); X = np.linspace(-1.9, 1.9, 9); w = .66*np.sqrt(np.clip(1-np.abs(X/2.05)**2.6, 0, 1)); w[-1] = .05; w[0] = .42; z = .42+.1*np.abs(X/1.9)**2.; sec = lambda i: [(X[i], -w[i], z[i]), (X[i], -w[i]*.72, .0), (X[i], w[i]*.72, .0), (X[i], w[i], z[i])]
    for i in range(8):
        a, b = sec(i), sec(i+1)
        for j in range(3): p = [a[j], a[j+1], b[j+1], b[j]]; q.quad('solid', p[::1], 'plastic', **k); c = [(v[0], v[1]*.93, v[2]+(.04 if v[2] < .1 else 0)) for v in p]; q.quad('solid', c[::-1], 'wood', tint=(.7, .6, .45))
        for s in (0, 3): p = [a[s], b[s], (b[s][0], b[s][1]*.9, b[s][2]+.03), (a[s][0], a[s][1]*.9, a[s][2]+.03)]; q.quad('solid', p if s == 0 else p[::-1], 'wood', **WOOD2)
    q.quad('solid', [(X[0], -w[0], z[0]), (X[0], w[0], z[0]), (X[0], w[0]*.72, 0), (X[0], -w[0]*.72, 0)], 'plastic', **k); q.quad('solid', [(X[0]+.03, -w[0]*.72, 0), (X[0]+.03, w[0]*.72, 0), (X[0]+.03, w[0], z[0]), (X[0]+.03, -w[0], z[0])], 'wood', tint=(.7, .6, .45)); [q.box((x-.14, -.56, .27), (x+.14, .56, .3), 'wood', **WOOD2) for x in (-1.1, 0, 1.05)]; [beam(q, (-.5, y, .36), (1.4, y*.6, .4), .05, .03, 'wood', **WOOD2) for y in (-.35, .35)]; m.join(q, M)
def swan(m, M, eye=True):
    """pedal boat in the shape of a swan"""
    W_ = dict(tint=(.93, .93, .9)); q = Mesh(); n, k = 13, 12; X = np.linspace(-1.45, 1.35, n); f = np.sqrt(np.clip(1-np.abs((X+.05)/1.5)**2.4, .02, 1)); t = np.linspace(-.62, np.pi+.62, k+1); P = np.array([[(x, .82*a*np.cos(v), .2+(.52 if np.sin(v) > 0 else .4)*a*np.sin(v)+.12*max(0, -x-.6)) for v in t] for x, a in zip(X, f)])
    N = P-A(-.05, 0, .2); N /= np.linalg.norm(N, axis=-1)[..., None]; I = np.array([(i*(k+1)+j, i*(k+1)+j+1, (i+1)*(k+1)+j+1, (i+1)*(k+1)+j) for i in range(n-1) for j in range(k) if not (3 <= i <= 7 and 4 <= j <= 7)]); T = np.r_[I[:, [0, 1, 2]], I[:, [0, 2, 3]]]; Q = P.reshape(-1, 3); T = T if np.einsum('ij,ij', np.cross(Q[T[:, 1]]-Q[T[:, 0]], Q[T[:, 2]]-Q[T[:, 0]]), N.reshape(-1, 3)[T[:, 0]]) > 0 else T[:, ::-1]; q.add('solid', Q, T, Q[:, :2], 'plastic', nrm=N.reshape(-1, 3), **W_)
    q.box((-.75, -.55, .12), (.55, .55, .16), 'plastic', skip='', tint=(.2, .35, .5)); q.box((-.7, -.52, .16), (-.35, .52, .5), 'plastic', skip='z', tint=(.15, .3, .55)); q.box((-.8, -.52, .5), (-.68, .52, 1.), 'plastic', tint=(.15, .3, .55))
    for y in (-.6, .6): [tube(q, [(x, y, .5), (x, y*.97, 1.62)], .022, 'galvanized', n=5) for x in (-.8, .5)]
    slab4(q, [(-1., -.78, 1.6), (.72, -.78, 1.6), (.72, 0, 1.76), (-1., 0, 1.76)], .04, 'plastic', 'plastic', W_, 'plastic', W_, **W_); slab4(q, [(.72, .78, 1.6), (-1., .78, 1.6), (-1., 0, 1.76), (.72, 0, 1.76)], .04, 'plastic', 'plastic', W_, 'plastic', W_, **W_)
    tube(q, [(.95, 0, .45), (1.3, 0, .85), (1.38, 0, 1.3), (1.2, 0, 1.7), (1.22, 0, 2.02), (1.42, 0, 2.14), (1.6, 0, 2.08)], [.3, .22, .15, .13, .14, .15, .1], 'plastic', n=9, **W_); tube(q, [(1.6, 0, 2.08), (1.78, 0, 2.02), (1.92, 0, 1.96)], [.075, .06, .015], 'plastic', n=7, tint=(.95, .42, .06))
    for y in (-1, 1): q.box((1.42, y*.128-.012, 2.13), (1.5, y*.128+.012, 2.19), 'plastic', tint=(.03, .03, .03))
    m.join(q, M)
def lake(m):
    """the water: all of the DEM's flat lake plus a kilometre beyond the edge of the map"""
    G = np.load(OUT+'/ground.npz'); Z = G['z'].astype(float); x0, y0, st = float(G['x0']), float(G['y0']), float(G['step'])
    from scipy.ndimage import label, zoom, binary_dilation
    k = 6; ny, nx = Z.shape[0]//k, 72; W_ = Z[:ny*k, :nx*k].reshape(ny, k, nx, k).min((1, 3)) < WL+.25; lb, n = label(W_); c = np.bincount(lb[:, 0][lb[:, 0] > 0]).argmax(); on = binary_dilation(lb == c); w = k*st; y, x = np.nonzero(on); print('lake cells', len(x), 'x', x0+x.min()*w, x0+(x.max()+1)*w, 'y', y0+y.min()*w, y0+(y.max()+1)*w)
    for j in np.unique(y):                                                         # one strip per run of cells
        xs = np.sort(x[y == j]); br = np.r_[0, np.nonzero(np.diff(xs) > 1)[0]+1, len(xs)]
        for a, b in zip(br, br[1:]): X = div(x0+xs[a]*w, x0+(xs[b-1]+1)*w, 45.); [m.quad('solid', [(u, y0+j*w, WL), (v, y0+j*w, WL), (v, y0+(j+1)*w, WL), (u, y0+(j+1)*w, WL)], 'water') for u, v in zip(X, X[1:])]
    j0, j1 = y[x == 0].min(), y[x == 0].max()+1; Y = np.linspace(y0+j0*w-160, y0+j1*w+160, 9); X = [x0-1100, x0-650, x0-300, x0-100, x0]; [m.quad('solid', [(a, c, WL), (b, c, WL), (b, e, WL), (a, e, WL)], 'water') for a, b in zip(X, X[1:]) for c, e in zip(Y, Y[1:])]
    return Z, x0, y0, st
def shore_plants(m):
    """reeds along the near shore, a dark line of trees round the far one where the forest of the page ends"""
    from scipy.ndimage import label, binary_dilation, map_coordinates, distance_transform_edt as edt; from scipy.spatial import cKDTree
    D = np.load(WORK+'/data/dem.npz'); fx, fy, A_ = D['fx'], D['fy'], D['far']; r = np.random.default_rng(21); G = np.load(OUT+'/ground.npz'); gx, gy = float(G['x0']), float(G['y0']); st = 8.; X, Y = np.meshgrid(np.arange(-2700, -1440, st), np.arange(-900, 1300, st))
    H = map_coordinates(A_.astype(float), [(Y-fy[0])/(fy[1]-fy[0]), (X-fx[0])/(fx[1]-fx[0])], order=1); k = X > gx+4; H[k] = ground(np.c_[X[k], Y[k]]); w = H < np.where(k, WL+.25, 1269.12); lb, n = label(w); w = lb == lb[int((120+900)/st), int((-1700+2700)/st)]; e = edt(~w)*st
    old = cKDTree(np.load(OUT+'/forest.npz')['pos'][:, :2]); road = cKDTree(C.c[:, :2]); nt = 0
    for lo, hi, pr in ((3, 12, .75), (14, 26, .6), (28, 44, .42), (46, 70, .28)):
        for j, i in zip(*np.nonzero((e > lo) & (e < hi))):
            p = A(X[j, i], Y[j, i])+r.uniform(-4, 4, 2)
            if r.random() > pr*(1 if p[0] > -2200 else .7) or (p[0] > -1660 and abs(p[1]-174) < 85) or old.query(p)[0] < 9 or road.query(p)[0] < 26: continue
            nm = ['cedar_green_a', 'cedar_green_b', 'cedar_green_a', 'maple_red_a', 'beech_gold_a', 'larch_gold_a'][int(r.integers(6)) if lo < 28 else int(r.integers(3))]; nm = nm if leaf(nm) else 'cedar_green_b'; t = r.uniform(.6, .95); q = leaf(nm)[1]; h = r.uniform(13, 21); z = H[j, i]-.8; b = r.uniform(0, 3.14); ww = h*q['w']/q['h']/2; nt += 1
            for g in (b, b+np.pi/2): c, s_ = np.cos(g)*ww, np.sin(g)*ww; card(m, [(p[0]-c, p[1]-s_, z), (p[0]+c, p[1]+s_, z), (p[0]+c, p[1]+s_, z+h), (p[0]-c, p[1]-s_, z+h)], nm, tint=(t, t, t), nrm=(0, 0, 1))
    st = 2.; X, Y = np.meshgrid(np.arange(gx+6, -1448, st), np.arange(-240, 310, st)); H = ground(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape); w = H < WL-.02; e = edt(w)*st; f = edt(~w)*st; nr = 0; big = binary_dilation(edt(w) > 6, iterations=8)
    for j, i in zip(*np.nonzero(big & (e < 2.5) & (f < 2.5))):
        p = A(X[j, i], Y[j, i])+r.uniform(-1, 1, 2); gap = np.sin(p[1]*.11+1)+np.sin(p[0]*.07)+.6*np.sin(p[1]*.31)
        if r.random() > (.85 if gap > -.2 else .1) or abs(p[1]-172) < 7 or (abs(p[1]-174) < 30 and r.random() < .6): continue
        tuft(m, (p[0], p[1], max(float(H[j, i]), WL-.5)-.1), ['susuki', 'susuki_b', 'grass_tuft', 'susuki'][int(r.integers(4))], r.uniform(1.3, 2.3), n=2); nr += 1
    print('shore: trees', nt, 'reeds', nr)
def stream(m):
    """the outlet between lake and stone bridge: a flat ribbon wide enough to run under both banks"""
    P = A((-1504, 226), (-1484, 225), (-1470, 224), (-1455, 222), (-1440, 221), (-1420, 221), (-1400, 222), (-1383, 221), (-1366, 221), (-1352, 216), (-1341, 207), (-1335, 196), (-1330, 184), (-1323, 170)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; bed = np.array([min(float(ground([p+k*u])[0]) for u in np.arange(-6, 7, 2.)) for p, k in zip(P, n)]); lv = bed+.42; lv[:2] = WL+.01; lv[2:] = np.maximum(np.convolve(np.pad(lv, 1, 'edge'), (.25, .5, .25), 'valid')[2:], bed[2:]+.25); w = np.where(np.arange(len(P)) > 9, 6., 8.)
    for i in range(len(P)-1): a, b = P[i], P[i+1]; m.quad('solid', [(*(a-n[i]*w[i]), lv[i]), (*(b-n[i+1]*w[i+1]), lv[i+1]), (*(b+n[i+1]*w[i+1]), lv[i+1]), (*(a+n[i]*w[i]), lv[i])], 'water')
def shore(Z, x0, y0, st, y):
    i = int((y-y0)/st); r = Z[i]; j = int((-1420-x0)/st)
    while j > 0 and r[j] > WL: j -= 1
    return x0+(j+1)*st
def landing(m, L, x, y):
    """wooden stage out into the lake, boats on both sides, a booth on the shore"""
    q = Mesh(); n = 13; z = .62; l = 26.
    for i in range(int(l/.5)): q.box((-l+i*.5+.01, -1.1, z-.05), (-l+i*.5+.49, 1.1, z), 'wood', skip='z', tint=(.62, .52, .4) if i % 3 else (.5, .42, .34))
    [q.box((-l, a-.07, z-.25), (0, a+.07, z-.05), 'wood', skip='Z', **WOOD) for a in (-.9, .9)]
    for i in range(8): xx = -l+.4+i*3.6; [tube(q, [(xx, a, -2.4), (xx, a, z+(.75 if i % 2 == 0 else .05))], .11, 'wood', n=7, **WOOD2) for a in (-1.12, 1.12)]; i % 2 == 0 and [tube(q, [(xx, a, z+.45), (xx, a, z+.5)], .135, 'rubber', n=8) for a in (-1.12, 1.12)]
    q.box((-l-3.4, -3.4, z-.05), (-l, 3.4, z), 'wood', skip='z', tint=(.62, .52, .4)); [tube(q, [(a, b, -2.4), (a, b, z+.75)], .11, 'wood', n=7, **WOOD2) for a in (-l-3.3, -l-.1) for b in (-3.3, 3.3)]; q.box((-l-3.4, -3.4, z-.3), (-l, 3.4, z-.05), 'wood', skip='zZ', **WOOD)
    swan(q, move(-l+2.2, 2.6, .0, 172)); swan(q, move(-l+6.2, 2.5, 0., 186)); swan(q, move(-l-5.1, 1.2, .0, 88))
    for i, (a, b, w) in enumerate(((-l+11., 2.2, 4), (-l+15.4, 2.1, -3), (-l+4, -2.1, 2), (-l+8.4, -2.2, -4), (-l+13., -2.1, 5), (-l+17.6, -2.15, 1))): rowboat(q, move(a, b, -.1, w), [dict(tint=(.15, .35, .55)), dict(tint=(.75, .72, .66)), dict(tint=(.5, .12, .08))][i % 3])
    M = move(x, y, WL); m.join(q, M); q = Mesh(); l_ = []
    g = float(ground([[x+9, y+6]])[0])-WL; stand(q, l_, 4.6, 3.6) if 0 else None; b = Mesh(); body(b, 4.4, 3.4, 2.6, 'wood', dict(f=[(.6, 3., 1., 2., lambda w: shutter(w, .6, 3., 1., 2., .1, CREAM)), (3.35, 4.1, 0, 2., lambda w: w.quad('solid', [(3.35, .1, 0), (4.1, .1, 0), (4.1, .1, 2.), (3.35, .1, 2.)], 'steel_paint', tint=(.3, .35, .4)))]), WOOD2); gable(b, 4.4, 3.4, 2.6, .9, mat='corrugated', wall_='wood', wk=WOOD2, **dict(tint=(.2, .34, .28))); fascia(b, .4, 2.08, 3., .5, 'fascia_boat', -.1); b.box((-.2, -1.4, -1.6), (4.6, 3.6, 0.), 'concrete', skip='z', tint=(.62, .6, .55)); m.join(b, move(x+7, y+9.5, WL+g+.15, -90))
    q = Mesh(); q.box((0, -1.5, -1.8), (4.4, 1.5, .62), 'concrete', skip='z', tint=(.55, .53, .48)); m.join(q, M)      # abutment on the shore
def main():
    H, L = Mesh(), []; S = lambda *a, **k: site(H, L, *a, **k); a = souvenir
    S(9318, 1, 9.4, a, 9., 9., v=0, early=True, wsign='nobori_yuba', flag='nobori_dango'); S(9331.5, 1, 9.2, block, 8., 10., v=0); S(9345, 1, 9.6, soba, 8., 10.5); S(9372, 1, 9.2, a, 10., 9., name='fascia_sayozuki', sh='shop', noren='noren_sayozuki', open_=2, v=1, early=True, front=2, wsign='nobori_dango', flag='nobori_amazake'); S(9402, 1, 10.4, inn, 14., 11.)
    S(9340, -1, 9.2, a, 9., 9., v=2, open_=0, early=True, name='fascia_fujigae', sh='shop', front=1, cl=((.07, .1, .22), (.8, .77, .68)), noren=None, wsign='nobori_kaji', flag='nobori_yuba'); S(9356, -1, 9.4, stand, 5.6, 4.2, xr=2.); S(9384, -1, 9.2, block, 9., 10., v=1); S(9398, -1, 9.3, a, 8.4, 9., v=3, name='fascia_suzuran', sh='shop', front=1, cl=((.3, .1, .06), (.3, .1, .06)), wsign='nobori_coffee', flag='nobori_coffee', noren='noren_chaya'); S(9440, -1, 9.6, soba, 8., 10.5)
    S(9468, 1, 9.4, block, 8., 10., v=2); S(9484, 1, 9.4, a, 9., 9., v=3, open_=0, early=True, name='fascia_sumigami', sh='shop', front=1, cl=((.1, .26, .16), (.82, .79, .7)), noren=None, wsign='nobori_momiji', flag='nobori_oden')
    S(9614, 1, 9.4, a, 9., 9., v=1, name='fascia_nishikigi', sh='shop', wsign='nobori_oden', flag='nobori_oden'); S(9632, -1, 9.4, block, 8.5, 10., v=0); S(9706, 1, 9.6, inn, 14., 11.); S(9728, -1, 9.3, a, 9., 9., v=0, open_=1, front=2, name='fascia_tenhomare', sh='shop', noren='noren_tenhomare', wsign='nobori_soba', flag='nobori_yuba')
    for s_, e, d0, w_, dp, v in ((9309, 1, 27, 8, 7.5, 0), (9326, 1, 25, 9, 8, 1), (9352, 1, 26, 8, 7, 2), (9385, 1, 14, 7, 7, 3), (9428, 1, 15, 9, 8, 0), (9448, 1, 24, 8, 7.5, 2), (9326, -1, 14, 8, 7, 1), (9368, -1, 17, 8, 8, 3), (9414, -1, 15, 8, 7.5, 0), (9428, -1, 24, 9, 8, 2), (9458, -1, 16, 8, 7, 1), (9598, 1, 15, 8, 7, 2), (9648, -1, 14, 8, 8, 3), (9688, 1, 16, 8, 7, 0), (9724, 1, 15, 8, 8, 1), (9745, -1, 18, 9, 8, 2)): S(s_, e, d0, home, w_, dp, ap=1.6, v=v)
    yards(H); pave(H); lots(H); spots()
    print('houses', H.count(), len(L)); out('town_houses', H, L)
    T, TL = Mesh(), []; torii(T, TL, 9206.); out('town_torii', T, TL)
    P, PL = Mesh(), []; prev = {}
    for run, side in ((list(range(9296, 9545, 31)), -1), (list(range(9600, 9650, 30))+list(range(9672, 9905, 32)), 1)):
        prev = None
        for i, s in enumerate(run):
            d = side*7.1; q = pole(P, PL, s, d, light=i % 2 == 0)
            if prev is not None: wires(P, prev, q)
            prev = q; KEEP.append((s-1.5, s+1.5, *sorted((side*5.8, side*8.8))))
    out('town_wires', P, PL)
    K, KL = Mesh(), []; Z, x0, y0, st = lake(K); stream(K); shore_plants(K); y = 172.; x = shore(Z, x0, y0, st, y); print('shore at', x, y); landing(K, KL, x, y); out('town_lake', K, KL); json.dump(dict(level=WL, landing=[float(x), float(y)]), open(DIR+'/lake.info', 'w'))
    json.dump(KEEP, open(DIR+'/.keep_town', 'w'))
main() if __name__ == '__main__' else None
