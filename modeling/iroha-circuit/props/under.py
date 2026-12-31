"""Undergrowth: small plants, rocks, branches and leaf drifts. python3 under.py lib | place | all"""
from kit import *
from trees import Cards, path, unitv, SHADE
U = 'undergrowth'
def card(g, p, x, y, w, h, name, sheet=U, nrm=None, tint=1., flip=False, rect=None):
    """card standing on p (bottom centre) with its right along x and its height along y"""
    a, b, a2, b2 = item(sheet, name)['uv'] if rect is None else rect; a, a2 = (a2, a) if flip else (a, a2); p, x, y = [np.asarray(v, float) for v in (p, x, y)]; q = np.array([p-x*w/2, p+x*w/2, p+x*w/2+y*h, p-x*w/2+y*h]); n = np.tile((0, 0, 1.), (4, 1)) if nrm is None else nrm
    g.add('leaf', q, [(0, 1, 2), (0, 2, 3)], [(a, b), (a2, b), (a2, b2), (a, b2)], sheet, nrm=n, tint=(tint,)*3)
def clump(names, n, R, size, seed, lean=.18, tall=1., ring=True, foot=.05):
    """n cards standing in a small group, each turned another way"""
    def f(g, lod):
        rs = np.random.default_rng(seed)
        for i in range(n if not lod else max(n//3, 2)):
            a = i*2.4+rs.uniform(-.4, .4); r = R*np.sqrt((i+.5)/n) if n > 2 else 0; c, s = np.cos(a), np.sin(a); b = rs.uniform(0, 3.14); x = np.array([np.cos(b), np.sin(b), 0]); y = unitv(np.array([c*lean*r/max(R, .01)+rs.normal(0, .06), s*lean*r/max(R, .01)+rs.normal(0, .06), 1.])); w = size*rs.uniform(.82, 1.18)*(1.5 if lod else 1); p = np.array([c*r, s*r, -foot]); o = np.array([c, s, 0])*min(r/max(R, .01), 1)*.55
            nr = unitv(np.array([o+x*k+(0, 0, 1.) for k in (-.30, .30, .30, -.30)])); card(g, p, x, y, w, w*tall, names[rs.integers(len(names))], nrm=nr, tint=float(SHADE[[2, 3, 3, 4][rs.integers(4)]]), flip=rs.random() < .5)
    return f
def rosette(names, n, L, seed, up=(60, 82), hang=(45, 78), green=0.):
    """fern: n fronds from one root, each bent in two pieces, so that it is round from every side"""
    def f(g, lod):
        rs = np.random.default_rng(seed); k = n if not lod else max(n//2, 3); m = 2
        for i in range(k):
            a = i*6.283/k+rs.uniform(-.25, .25); l = L*rs.uniform(.78, 1.12); w = l*.46*(1 if not lod else 1.5); e0 = np.radians(rs.uniform(*up)); b = np.radians(rs.uniform(*hang)); o = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-np.sin(a), np.cos(a), 0]); nm = names[1 if rs.random() < green else 0]+('_b' if rs.random() < .5 else ''); u0, v0, u1, v1 = item('spray', nm)['uv']; tw = s*np.cos(.2*rs.normal())+np.array([0, 0, .2*rs.normal()]); P = [o*.02-(0, 0, .08)]
            E = [e0-b*(j+.5)/m*1.0 for j in range(m)]; P += [None]*m
            for j in range(m): P[j+1] = P[j]+(o*np.cos(E[j])+np.array([0, 0, np.sin(E[j])]))*l/m*(1 if j else 1.12)
            sh = float(SHADE[[2, 3, 4][rs.integers(3)]]); V, U_, N = [], [], []
            for j, (q, t) in enumerate(((P[0], 0.), (P[1], .5), (P[2], 1.))): up_ = unitv(np.array([*(o[:2]*(.15+.55*t)), 1.])); h = w/2; V += [q-tw*h, q+tw*h] if j < 2 else [q]; U_ += [(u0, v0+(v1-v0)*t), (u1, v0+(v1-v0)*t)] if j < 2 else [((u0+u1)/2, v1)]; N += [unitv(up_-s*.25), unitv(up_+s*.25)] if j < 2 else [up_]
            g.add('leaf', V, [(0, 1, 3), (0, 3, 2), (2, 3, 4)], U_, 'spray', nrm=np.array(N), tint=(sh*.86,)*3)      # the tip is one triangle
    return f
def rock(seed, L, sub, sink=.22, mat='moss_rock', flat=.72):
    """boulder: a ball cut by some planes, rough, sunk a little"""
    def f(g, lod):
        rs = np.random.default_rng(seed); t = (1+5**.5)/2; V = unitv(np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        for _ in range(max(sub-lod, 0)):
            E = {}; NF = []; V = list(V)
            def mid(a, b):
                k = (min(a, b), max(a, b))
                if k not in E: E[k] = len(V); V.append(unitv(V[a]+V[b]))
                return E[k]
            for a, b, c in F: d, e, h = mid(a, b), mid(b, c), mid(c, a); NF += [(a, d, h), (b, e, d), (c, h, e), (d, e, h)]
            V = np.array(V); F = np.array(NF)
        r = np.ones(len(V))
        for _ in range(9): n = unitv(rs.normal(0, 1, 3)*(1, 1, .8)); c = rs.uniform(.62, .9); k = V@n; r = np.where(k > .15, np.minimum(r, c/np.maximum(k, .15)), r)      # flat broken faces
        r *= 1+.05*np.sin(V@rs.normal(0, 5, 3)+1)+.035*np.sin(V@rs.normal(0, 9, 3)); P = V*r[:, None]*np.array([1, rs.uniform(.66, .85), flat])*L/2; P[:, 2] += L*flat*(.5-sink); lo = -.06*L-.05; P[:, 2] = np.maximum(P[:, 2], lo); keep = (P[F][:, :, 2] > lo+1e-6).any(1); F = F[keep]
        fn = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, i], fn) for i in range(3)]; N = unitv(N); fl = unitv(fn); T = P[F].reshape(-1, 3); Nr = unitv(np.repeat(fl, 3, 0)*.65+N[F].reshape(-1, 3)*.6); ax = np.abs(fl).argmax(1); uv = np.where(np.repeat(ax, 3)[:, None] == 2, T[:, :2], np.where(np.repeat(ax, 3)[:, None] == 0, T[:, [1, 2]], T[:, [0, 2]]))+seed*.37
        g.add('solid', T, np.arange(len(T)).reshape(-1, 3), uv, mat, nrm=Nr, tint=(1., 1., 1.)); L > .8 and g.caps((0, 0, 0), (0, 0, L*.3), L*.42)
    return f
def drift(seed, L, W, n, names=('litter_cards', 'litter_maple', 'litter_cards_b'), heap=.05):
    """leaves blown together: overlapping cards that lie a little uneven, long side along y"""
    def f(g, lod):
        rs = np.random.default_rng(seed)
        for i in range(n if not lod else max(n//2, 1)):
            y = (i+.5)/n*L-L/2+rs.uniform(-.1, .1); x = rs.uniform(-.3, .3)*W; a = rs.uniform(0, 6.3); w = rs.uniform(.75, 1.05)*min(W*1.25, 1.1); t = rs.normal(0, .035, 2); u = unitv(np.array([np.cos(a), np.sin(a), t[0]])); v = unitv(np.array([-np.sin(a), np.cos(a), t[1]])); z = .012+rs.uniform(0, 1)*heap
            card(g, np.array([x, y, z])-v*w/2, u, v, w, w, names[rs.integers(len(names))], tint=float(SHADE[[2, 3, 4][rs.integers(3)]]))
    return f
def strip(seed, name, L, grade=0.):
    """band of leaves from the decal sheet, against a wall or in the gutter; follows a grade along +y"""
    def f(g, lod): q = item('decals', name); h = L*q['h']/q['w']; e = L/2*grade; g.add('leaf', [(h*.5, -L/2, .034-e), (h*.5, L/2, .034+e), (-h*.5, L/2, .004+e), (-h*.5, -L/2, .004-e)], [(0, 1, 2), (0, 2, 3)], [(q['uv'][0], q['uv'][1]), (q['uv'][2], q['uv'][1]), (q['uv'][2], q['uv'][3]), (q['uv'][0], q['uv'][3])], 'decals', nrm=(0, 0, 1.), tint=(1., 1., 1.))
    return f
def loose(seed, grade, n=0):
    """a few leaves lying on the asphalt: one sparse card of maple leaves, or n single ones"""
    def f(g, lod):
        rs = np.random.default_rng(seed); y = lambda a: unitv(np.array([-np.sin(a), np.cos(a), np.cos(a)*grade])); x = lambda a: unitv(np.array([np.cos(a), np.sin(a), np.sin(a)*grade]))
        if not n: card(g, (0, -.4, .012-.4*grade), x(0), y(0), .8, .8, 'litter_maple'); return
        for i in range(n if not lod else n//2): p = rs.normal(0, 1, 2)*(.42, .62); a = rs.uniform(0, 6.3); w = rs.uniform(.075, .115); card(g, (p[0], p[1], .012+p[1]*grade), x(a), y(a), w, w, ('leaf_zelkova', 'leaf_katsura')[rs.integers(2)], 'leaves', tint=float(SHADE[rs.integers(1, 5)]))
    return f
GR = {q: f"_{'m' if q < 0 else 'p'}{abs(q)*3}" for q in range(-4, 5)}      # copies for grades in steps of 3 %
def branch(seed, L, moss=False):
    """fallen branch with a few side twigs"""
    def f(g, lod):
        rs = np.random.default_rng(seed); P = path(rs, (-L/2, 0, .07), (1, .05, 0), L, 3, .10, 0); P[:, 2] = np.clip(P[:, 2], .03, .16); R = np.array([.055, .045, .032, .014])*(L/2.4)**.7; g.tube(P, R, 'bark', 4 if not lod else 3, caps=True, tint=(1.1, 1.05, 1.) if not moss else (.8, 1.0, .55))
        if not lod: [g.tube([P[i], P[i]+np.array([rs.uniform(.2, .5), s*rs.uniform(.25, .6), rs.uniform(.0, .22)])*L*.35], (.016, .006), 'bark', 3, caps=False, tint=(1.1, 1.05, 1.)) for i, s in ((1, 1), (2, -1), (2, 1))]
    return f
def log(g, lod): rs = np.random.default_rng(5); g.tube([(-1.7, 0, .15), (-.4, .06, .17), (1.8, -.05, .14)], (.19, .17, .15), 'bark', 7 if not lod else 5, tint=(.8, .95, .55)); g.caps((-1.6, 0, .15), (1.7, 0, .15), .18)
KU = ('kumazasa', 'kumazasa_b')
LIBU = dict(sasa_a=clump(KU, 7, .75, 1.08, 1, .25, foot=.25), sasa_b=clump(KU, 11, 1.15, 1.08, 2, .22, foot=.25), sasa_low=clump(KU, 5, .55, .72, 3, .30, foot=.18),
 fern_a=rosette(('frond_brown', 'frond_green'), 6, .74, 4, green=.2), fern_b=rosette(('frond_green', 'frond_brown'), 8, .86, 5, green=.45),
 susuki_a=clump(('susuki', 'susuki_b'), 3, .18, 1.75, 6, .10), susuki_b=clump(('susuki', 'susuki_b', 'grass_tuft'), 6, .60, 1.55, 7, .16),
 grass_a=clump(('grass_tuft', 'grass_tuft_b'), 3, .16, .50, 8, .2), grass_b=clump(('grass_tuft', 'grass_tuft_b'), 7, .55, .46, 9, .25), grass_c=clump(('grass_tuft', 'grass_tuft_b', 'fern_brown', 'stems'), 6, .5, .55, 10, .25),
 shrub_red=clump(('bush_red', 'bush_red_b'), 6, .35, 1.05, 11, .45, foot=.14), shrub_yellow=clump(('bush_yellow', 'bush_yellow_b'), 6, .35, 1.0, 12, .45, foot=.14), shrub_low=clump(('bush_red', 'bush_yellow_b', 'bush_yellow'), 4, .25, .62, 13, .5), stems=clump(('stems',), 3, .2, 1.0, 14, .2),
 rock_s_a=rock(21, .38, 1), rock_s_b=rock(22, .30, 1, mat='rock'), rock_m_a=rock(23, .85, 1), rock_m_b=rock(24, 1.05, 1, flat=.6), rock_l_a=rock(25, 1.9, 2), rock_l_b=rock(26, 2.6, 2, flat=.62),
 drift_a=drift(31, 1.6, .9, 4), drift_b=drift(32, 2.6, 1.3, 7), drift_red=drift(33, 1.8, 1.2, 5, ('litter_maple', 'litter_maple', 'litter_cards')), 
 branch_a=branch(41, 2.4), branch_b=branch(42, 1.5), branch_c=branch(43, 3.2, True), log=log)
for _q, _n in GR.items(): LIBU['gutter_a'+_n] = strip(34, 'drift_a', 2.2, _q*.03); LIBU['gutter_b'+_n] = strip(35, 'drift_b', 2.6, _q*.03); LIBU['loose_a'+_n] = loose(51, _q*.03); LIBU['loose_b'+_n] = loose(52, _q*.03, 9); LIBU['loose_c'+_n] = loose(53, _q*.03, 6)
def lib():
    tot = 0
    for n, f in LIBU.items():
        g = G(); f(g, 0); k = write(n, g); tot += k; one = f'{LIB}/{n}@1.npz'; h = G(); f(h, 1); k1 = tris(h)
        if k1 < .7*k and k > 8: write(n, h, 1)
        elif os.path.exists(one): os.remove(one)
        print(f'{n}:{k}/{k1 if k1 < .7*k and k > 8 else "-"}', end='  ')
    print('\ntotal', tot, 'missing', MISSING)
def side(C, S, sd):
    """what stands beside the road at S on the side sd (+1 left): half width, wall height, rail, free of tunnel and bridge"""
    G_ = np.load(OUT+'/ground.npz'); q = np.load(OUT+'/sides.npz'); i = (np.asarray(S)%C.N).astype(int); k = 'L' if sd > 0 else 'R'
    return C.at('hw'+k, S), G_['wall'+k][i], q['rail'+k][np.minimum(i//2, len(q['rail'+k])-1)], ~(C.tunnel[i].astype(bool) | C.bridge[i].astype(bool))
def height(C, S, D, h, wall, _g=[None]):
    """ground beside the road: gravel, bank strip (the same rule as ground/slope.py), then the hillside"""
    a = np.abs(D); z = C.at('z', S); P = C.pos(S, D, 0.)[:, :2]; on = wall > .3; hh = np.maximum(wall, .6); x0 = np.where(on, h+1.42+hh*.22+.3, h+2.15); u0 = np.where(on, hh-.05, -.30); out = h+8.2; go = ground(C.pos(S, np.sign(D)*out, 0.)[:, :2])-z-.12; t = np.clip((a-x0)/np.maximum(out-x0, .3), 0, 1); b = u0+(go-u0)*t**.85
    near = np.where(a < h+.62, -.05, np.interp(a-h, [.62, 1.55, 2.3], [.02, -.03, -.35])); g = ground(P)-z; return z+np.where(a < x0, near, np.where(a < out, b, g))
def scatter():
    """places by rule: more on the outside of bends, on open ground beside the road and at the foot of walls"""
    C = Course(); rs = np.random.default_rng(77); names = list(LIBU); ix = {n: i for i, n in enumerate(names)}; OP, OY, OS, OK = [], [], [], []
    from scipy.spatial import cKDTree
    op = ~(C.tunnel.astype(bool) | C.bridge.astype(bool)); T = cKDTree(C.c); hw = np.maximum(C.hwL, C.hwR); k0 = np.convolve(np.r_[C.curv[-20:], C.curv, C.curv[:20]], np.ones(41)/41, 'valid'); fr = np.load(OUT+'/forest.npz'); near = fr['pos'][fr['tier'] == 0]
    town = lambda S: (S > 9000) & (S < 9900)
    def add(S, D, kinds, p, sc=(.75, 1.25), yaw=None, dz=0., clear=1.0, sink=0.):
        """kinds with their shares; keeps off any other part of the road, walls and bridges"""
        S, D = np.asarray(S, float)%C.N, np.asarray(D, float); ok = np.ones(len(S), bool); P = C.pos(S, D, 0.)
        d, j = T.query(P[:, :2]); ok &= d > hw[j]+clear; ok &= op[j]; z = np.empty(len(S))
        for sd in (1, -1):
            m = (D*sd) > 0
            if not m.any(): continue
            h, w, r, f = side(C, S[m], sd); ok[m] &= f; a = np.abs(D[m]); inwall = (w > .3) & (a > h+1.30) & (a < h+1.42+np.maximum(w, .6)*.22+.5); ok[m] &= ~inwall; z[m] = height(C, S[m], D[m], h, w)
        # where two parts of the lap are close the hillside height is used, if it is far from both
        far = np.abs(np.abs(D)-d) > .6; z = np.where(far & (d > hw[j]+3.2), ground(P[:, :2]), z); ok &= ~(far & (d <= hw[j]+3.2)); P[:, 2] = z+dz; n = int(ok.sum()); P = P[ok]; k = rs.choice(len(kinds), n, p=np.array(p)/np.sum(p)); w = (np.zeros(n) if yaw is None else np.asarray(yaw)[ok])+np.pi/2; i_ = S[ok].astype(int); g_ = (C.z[(i_+3) % C.N]-C.z[(i_-3) % C.N])/6*np.cos(w-C.yaw(S[ok])); q_ = np.clip(np.round(g_/.03), -4, 4).astype(int); k = np.array([ix[kinds[a]+(GR[b] if kinds[a].startswith(('gutter', 'loose')) else '')] for a, b in zip(k, q_)], int); s = rs.uniform(*sc, n); P[:, 2] -= sink*s; OP.append(P); OS.append(s); OK.append(k); OY.append(rs.uniform(0, 6.283, n) if yaw is None else np.asarray(yaw)[ok]+rs.normal(0, .035, n)); return n
    cnt = {}
    st = np.arange(0, C.N, 1.)
    # patches: slow waves along the lap decide what grows where
    wave = lambda S, a, f, q: np.sin(S*f+a)+.6*np.sin(S*f*2.7+a*3+q)
    for sd in (1, -1):
        h, w, r, f = side(C, st, sd); outside = np.clip(-k0*sd*22, 0, 1); inside = np.clip(k0*sd*22, 0, 1); low = np.where(town(st), .35, 1.)
        # a: the band right behind the gravel, 0.9 to 4 m from the gutter, on open ground
        free = (w <= .3) & f; lam = free*low*(1.02+1.0*outside+.25*inside); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); D = sd*(hh+1.75+rs.gamma(1.6, 1.25, len(S))); g = wave(S, sd*2., .035, 1.); a = g > .15
        cnt['edge'] = cnt.get('edge', 0)+add(S[a], D[a], ('sasa_a', 'sasa_b', 'sasa_low', 'fern_a', 'grass_b'), (5, 3, 4, 1, 1), sink=.03)+add(S[~a], D[~a], ('grass_a', 'grass_b', 'grass_c', 'fern_a', 'fern_b', 'susuki_a', 'susuki_b', 'shrub_low', 'shrub_red', 'shrub_yellow', 'stems'), (4, 6, 5, 2, 2, 2.2, 1.6, 1.2, .7, .7, 1), sink=.03)
        # b: under the trees, up to 13 m
        lam = f*low*(.49+.34*outside); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); D = sd*(hh+4.+rs.uniform(0, 1, len(S))**1.3*9.5); g = wave(S, sd*2.+.12*np.abs(D), .035, 1.); a = g > -.25
        cnt['wood'] = cnt.get('wood', 0)+add(S[a], D[a], ('sasa_a', 'sasa_b', 'sasa_low', 'fern_b'), (4, 5, 2, 1), (.85, 1.4), sink=.04)+add(S[~a], D[~a], ('fern_a', 'fern_b', 'shrub_red', 'shrub_yellow', 'shrub_low', 'grass_c', 'stems', 'drift_a'), (2, 2, 1.1, 1.1, 1.4, 2, 1, 1), sink=.04)
        # c: on top of the walls, hanging a little over the edge
        lam = ((w > .3) & f)*low*.85; n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh, ww, _r, _f = side(C, S, sd); D = sd*(hh+1.42+np.maximum(ww, .6)*.22+.55+rs.gamma(1.4, .6, len(S)))
        cnt['walltop'] = cnt.get('walltop', 0)+add(S, D, ('sasa_a', 'sasa_low', 'grass_b', 'grass_c', 'fern_a', 'fern_b', 'susuki_a', 'shrub_low'), (3, 3, 3, 3, 2, 1, 1, 1), sink=.03)
        # d: at the foot of walls: leaves blown together, some grass out of the joints
        yaw = C.yaw(st); lam = ((w > .3) & f)*(.26+.16*outside); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); cnt['wallfoot'] = cnt.get('wallfoot', 0)+add(S, sd*(hh+rs.uniform(.85, 1.02, len(S))), ('drift_a', 'drift_red', 'gutter_b', 'gutter_a'), (3, 2, 3, 3), (.55, .80), yaw=C.yaw(S)+np.pi/2, dz=.012, clear=.6)
        lam = ((w > .3) & f)*.10; n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); cnt['wallfoot'] += add(S, sd*(hh+rs.uniform(1.05, 1.25, len(S))), ('grass_a', 'fern_a', 'stems'), (4, 2, 1), (.5, .9), clear=.6)
        # e: leaves in the gutter, more at the low (inner) edge of bends and under the trees
        lam = f*np.where(town(st), .12, .34+.22*inside+.14*outside)*(.35+.65*(wave(st, sd, .021, 2.) > -.4)); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); cnt['gutter'] = cnt.get('gutter', 0)+add(S, sd*(hh+rs.uniform(.15, .20, len(S))), ('gutter_a', 'gutter_b'), (1, 1), (.55, .72), yaw=C.yaw(S)+np.pi/2+(np.pi if sd > 0 else 0), dz=.026, clear=.02)
        # leaves on the asphalt near the edges, more where the trees reach over and in the quiet inner side of bends
        lam = f*np.where(town(st), .06, .12+.12*inside+.06*outside)*(.5+.5*(wave(st, sd, .017, 1.) > 0)); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); D = hh-.42-rs.gamma(1.3, .32, len(S)); m = D > hh*.35; S, D, hh = S[m], D[m], hh[m]; cnt['road'] = cnt.get('road', 0)+add(S, sd*D, ('loose_a', 'loose_b', 'loose_c'), (1, 1.4, 1.4), (.8, 1.2), yaw=C.yaw(S)+np.pi/2+np.pi*(rs.random(len(S)) < .5), clear=-9., dz=.05*(1-np.abs(D/hh)**1.6)+.05)
        # f: drifts on the gravel and between the plants
        lam = free*(.10+.10*outside); n = rs.poisson(lam); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh = C.at('hwL' if sd > 0 else 'hwR', S); cnt['gravel'] = cnt.get('gravel', 0)+add(S, sd*(hh+rs.uniform(1.0, 1.7, len(S))), ('drift_a', 'drift_b', 'drift_red'), (3, 2, 2), (.7, 1.1), yaw=C.yaw(S)+np.pi/2, dz=.03, clear=.7)
        # g: rocks and fallen wood
        n = rs.poisson(f*low*.085); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh, ww, rr, _f = side(C, S, sd); D = sd*(hh+np.where(ww > .3, 5.5, 2.6)+rs.uniform(0, 1, len(S))*8.5); cnt['rocks'] = cnt.get('rocks', 0)+add(S, D, ('rock_s_a', 'rock_s_b', 'rock_m_a', 'rock_m_b', 'rock_l_a', 'rock_l_b'), (4, 3, 3, 3, 1.6, .9), (.7, 1.35), sink=.04)
        n = rs.poisson(f*low*.045); S = np.repeat(st, n)+rs.uniform(0, 1, n.sum()); hh, ww, rr, _f = side(C, S, sd); D = sd*(hh+np.where(ww > .3, 5., 3.)+rs.uniform(0, 1, len(S))*8.5); cnt['wood pieces'] = cnt.get('wood pieces', 0)+add(S, D, ('branch_a', 'branch_b', 'branch_c', 'log'), (4, 4, 2, 1.5), (.7, 1.2), sink=.02)
    # h: a tuft or fern at the foot of trees next to the road
    P, Y, S_, K = np.concatenate(OP), np.concatenate(OY), np.concatenate(OS), np.concatenate(OK).astype('i2'); q = ~cleared(P[:, :2], .04); import place as PLC; H = PLC.houses(); q &= H is None or H.query(P+[0, 0, .15], distance_upper_bound=.35)[0] > .35; P, Y, S_, K = P[q], Y[q], S_[q], K[q]; d, j = T.query(P[:, :2]); o = np.argsort(j, kind='stable')
    np.savez(PROPS+'/undergrowth.npz', pos=P[o].astype('f4'), yaw=Y[o].astype('f4'), scale=S_[o].astype('f4'), kind=K[o]); q = json.load(open(PROPS+'/kinds.json')); q['undergrowth'] = {str(i): [n] for i, n in enumerate(names)}; json.dump(q, open(PROPS+'/kinds.json', 'w'), indent=0)
    t = np.array([json.load(open(f'{LIB}/{n}.json'))['tris'] for n in names]); print(len(P), 'places', cnt, 'triangles in all', int(t[K].sum())); print({n: int((K == i).sum()) for i, n in enumerate(names)})
if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if a in ('lib', 'all'): lib()
    if a in ('place', 'all'): scatter()
