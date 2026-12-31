"""Where the things of the mountain course stand, by rule from bends, walls, rails and the ground -> placed.json {kind: [[x, y, z, yaw, scale, tint index]]}, tints.json, clear.json (no trees or plants inside)"""
from kit import *
from under import side, height
C = Course(); N = C.N; B = json.load(open(OUT+'/bends.json')); rs = np.random.default_rng(48); PL, CLEAR, OCC, LOG = {}, [], {}, {}
TINTS = [[1, 1, 1], [.90, .90, .90], [1.08, 1.08, 1.06], [1.0, .95, .88], [.92, .97, 1.0], [.80, .80, .80]]
_SD = {sd: side(C, np.arange(N), sd) for sd in (1, -1)}
hw = lambda s, sd: float(np.interp(s % N, np.arange(N), _SD[sd][0])); wall = lambda s, sd: float(_SD[sd][1][int(s) % N]); rail = lambda s, sd: bool(_SD[sd][2][int(s) % N]); open_ = lambda s: bool(_SD[1][3][int(s) % N])
yaw = lambda s: float(C.yaw(float(s) % N)); TR = lambda s: C.pos(float(s) % N, 0., 0.)
def zat(s, D): sd = 1 if D > 0 else -1; return float(height(C, np.array([float(s) % N]), np.array([float(D)]), np.array([hw(s, sd)]), np.array([wall(s, sd)]))[0])
def xyz(s, D, z=None): p = C.pos(float(s) % N, float(D), 0.); p = np.array(p, float); p[2] = zat(s, D) if z is None else z; return p
def taken(p, r):
    c = np.floor(p[:2]/8).astype(int)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for q, a in OCC.get((c[0]+i, c[1]+j), ()):
                if np.hypot(*(q-p[:2])) < r+a: return True
    return False
def keep(p, r): OCC.setdefault(tuple(np.floor(p[:2]/8).astype(int)), []).append((p[:2].copy(), r))
def put(kind, p, y, r=0., scale=1., tint=0, force=False):
    """r: radius that nothing else may enter; 0 = not checked"""
    if r and not force and taken(p, r): return False
    if r: keep(p, r)
    PL.setdefault(kind, []).append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[2]), 3), round(float((y+np.pi) % (2*np.pi)-np.pi), 4), scale, int(tint)]); return True
LEAN = {}
def lean(kind, s, y, u=.02):
    """name of a copy that follows the grade of the road at s (height += a x + b y, steps of u); written at the end"""
    i = int(s) % N; g = float(C.z[(i+4) % N]-C.z[(i-4) % N])/8.; a = y-yaw(s); q = int(round(g*np.cos(a)/u)), int(round(-g*np.sin(a)/u))
    if q == (0, 0): return kind
    k = f"{kind}_g{q[0]*u*200:+.0f}{q[1]*u*200:+.0f}".replace('+', 'p').replace('-', 'm'); LEAN[k] = (kind, q[0]*u, q[1]*u); return k
def write_leaning():
    for f in glob.glob(LIB+'/*_g[pm]*[pm]*.*'): os.remove(f)
    for k, (b, a, c) in LEAN.items():
        for l in ('', '@1'):
            if not os.path.exists(f'{LIB}/{b}{l}.npz'): continue
            m = Mesh.load(f'{LIB}/{b}{l}.npz')
            for B in m.b.values(): B['pos'] = [np.asarray(p)+np.c_[0*p[:, 0], 0*p[:, 0], p[:, 0]*a+p[:, 1]*c].astype('f4') for p in B['pos']]; n = [np.asarray(v)-np.outer(v[:, 2], (a, c, 0)) for v in B['nrm']]; B['nrm'] = [(v/np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]).astype('f4') for v in n]
            m.save(f'{LIB}/.{k}{l}.npz'); os.replace(f'{LIB}/.{k}{l}.npz', f'{LIB}/{k}{l}.npz')
        q = json.load(open(f'{LIB}/{b}.json')); X = [abs(v) for v in (q['lo'][0], q['hi'][0])]; Y = [abs(v) for v in (q['lo'][1], q['hi'][1])]; e = abs(a)*max(X)+abs(c)*max(Y); q['lo'][2] -= e; q['hi'][2] += e; json.dump(q, open(f'{LIB}/{k}.json', 'w'))
_H = []
def built():
    if not _H: _H.append(houses())
    return _H[0]
def houses():
    """points every .3 m on all that the structures worker built, up to 2.6 m above the ground"""
    from scipy.spatial import cKDTree
    O = []
    for f in sorted(glob.glob(WORK+'/structures/*.npz')):
        try: A = Mesh.load(f).arrays()
        except Exception as e: LOG.setdefault('not read', []).append(os.path.basename(f)); continue
        for B in A.values():
            t = B['pos'][B['tri']].astype(float); t = t[t[:, :, 2].min(1) < t[:, :, 2].min()+60]; n = np.clip(np.ceil(np.maximum(np.linalg.norm(t[:, 1]-t[:, 0], axis=1), np.linalg.norm(t[:, 2]-t[:, 0], axis=1))/.3), 1, 60).astype(int)
            for m in np.unique(n):
                u = [(i/m, j/m) for i in range(m+1) for j in range(m+1-i)]; u = np.array(u); T = t[n == m]; O.append((T[:, None, 0]*(1-u.sum(1))[None, :, None]+T[:, None, 1]*u[None, :, :1]+T[:, None, 2]*u[None, :, 1:]).reshape(-1, 3))
    if not O: return None
    P = np.concatenate(O); _, i = np.unique(np.round(P/.3).astype(int), axis=0, return_index=True); P = P[i]; near = cKDTree(C.c).query(P[:, :2]); g = ground(P[:, :2]); up = P[:, 2]-np.where(near[0] < 8, np.maximum(C.z[near[1]]-.4, np.minimum(g, C.z[near[1]])), g); P = P[(up > -.3) & (up < 2.6)]; LOG['structure points'] = len(P); return cKDTree(P)
def keep_off(gap=.6):
    """the houses win: whatever stands in a structure or nearer than gap is taken away"""
    H = built()
    if H is None: return
    q = np.load(OUT+'/forest.npz')['pos'].astype(float); b = H.query(q+[0, 0, 1.2], distance_upper_bound=1.4)[0] < 1.4      # trees that stand in or against something built: a small square each
    CLEAR.extend([[round(float(x+a*.4), 2), round(float(y+c*.4), 2)] for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, _ in q[b]); LOG['trees in structures'] = int(b.sum())
    for k in list(PL):
        if k.startswith(('startline', 'gridmark', 'drain_g', 'rail_refl')): e = .05
        else: e = gap if not k.startswith(('deline', 'snowpole', 'rail_', 'chev')) else .15
        V = np.concatenate([B['pos'] for B in Mesh.load(f"{LIB}/{LEAN[k][0] if k in LEAN else k}.npz").arrays().values()]).astype(float); V = V[(V[:, 2] > -.05) & (V[:, 2] < 2.6)]; V = V[np.random.default_rng(1).permutation(len(V))[:150]]; out = []
        for l in PL[k]: M = place(l[:3], l[3], l[4]); d = H.query(V@M[:3, :3].T+M[:3, 3], distance_upper_bound=e)[0]; (out.append(l) if not (d < e).any() else LOG.setdefault('gave way', {}).setdefault(k, []).append(int(np.hypot(*(C.c-np.array(l[:2])).T).argmin())))
        PL[k] = out
        if not out: del PL[k]
def look(p, q): return float(np.arctan2(q[1]-p[1], q[0]-p[0]))
def inward(s, sd): return yaw(s)-sd*np.pi/2
def back(s, sd, turn=.12): return yaw(s)+np.pi+sd*turn
def turn_to(y, base, lim): d = (y-base+np.pi) % (2*np.pi)-np.pi; return base+float(np.clip(d, -lim, lim))
def beside(s, sd, extra=0.):
    """room for a narrow thing beside the road: in front of a wall, behind the rail, or on the open shoulder"""
    return sd*(hw(s, sd)+(1.0 if wall(s, sd) > .3 else 1.55 if rail(s, sd) else 1.25)+(extra if wall(s, sd) <= .3 else 0))
def roadz(s): return float(C.at('z', float(s) % N))
def rect(s0, s1, d0, d1):
    """clear ground between two places of the lap"""
    S = np.arange(s0, s1+.1, 4.); CLEAR.append([xyz(s, d0, 0)[:2].round(2).tolist() for s in S]+[xyz(s, d1, 0)[:2].round(2).tolist() for s in S[::-1]])
def near(s, step=1, n=40, ok=open_):
    """next place from s on that satisfies ok"""
    for k in range(n):
        if ok(s+k*step): return s+k*step
        if ok(s-k*step): return s-k*step
    return None
def arc(a, b, D, L):
    """middles of units of length L set end to end from a to b at the distance D: (s, yaw of the unit's length)"""
    out = []; s = float(a)
    while True:
        p = xyz(s, D, 0)[:2]; t = s
        while np.hypot(*(xyz(t, D, 0)[:2]-p)) < L and t < b+8: t += .1
        if t > b: return out
        q = xyz(t, D, 0)[:2]; out.append(((s+t)/2, float(np.arctan2(*(q-p)[::-1])), (p+q)/2)); s = t
# ---- 1 bends: letter board, arrows, warning signs, mirrors, soft walls
heavy = {}; race = [b['no'] for i, b in enumerate(B)]
def bends():
    for i, b in enumerate(B):
        sd = 1 if b['side'] == 'R' else -1; a, e, r = b['a'], b['b'], b['r']; L = e-a; prev = B[i-1]['b'] if i else 0; W_ = lambda s: wall(s, sd) > .3      # sd: the outside
        # letter board where the driver looks when he turns in
        s = near(a+.30*L, 1, 25); D = beside(s, sd, .25); p = xyz(s, D); p[2] = max(p[2], roadz(s)-.25); y = look(p, TR(s-24)); kind = 'tyres' if i % 3 == 0 or b['no'] in (1, 2, 20, 21, 48) else 'foam' if i % 3 == 1 else None
        if W_(s) and kind: p = xyz(s, sd*(hw(s, sd)+1.48), roadz(s)); y = turn_to(y, inward(s, sd), .4)
        elif W_(s): y = turn_to(y, inward(s, sd), .9)
        put('kana_%02d' % b['no'], p, y, .55, force=True)
        # soft walls at the bends that are braked for
        tall = 0.
        if kind:
            U = 3.03 if kind == 'tyres' else 2.01; m = 0; off = lambda s: (.68 if W_(s) else 1.18); s0, s1 = a+.22*L, a+.92*L; D0 = sd*(hw(a+L*.5, sd)+off(a+L*.5))
            for s, y, q in arc(s0, s1, D0, U):
                D = sd*(hw(s, sd)+off(s)); 
                if not open_(s): continue
                p = np.r_[C.pos(s % N, D+0., 0.)[:2], 0]; p = np.r_[q, 0] if abs(D-D0) < .25 else p; p[2] = zat(s, D+sd*.3)+.0; f = y-np.pi/2 if sd > 0 else y+np.pi/2; put(kind, p, f, 0, 1., m % 2); m += 1
            LOG[kind] = LOG.get(kind, 0)+m; tall = .32 if m else 0.
        # mirror on the outside, a little past the middle
        if i % 3 != 2 or r < 9.6 and i % 2: s = a+.64*L; D = beside(s, sd, .85) if not (W_(s) and kind) else sd*(hw(s, sd)+1.42+wall(s, sd)*.22+.35); p = xyz(s, D); p[2] = max(p[2], roadz(s)-.4) if wall(s, sd) <= .3 or not kind else p[2]-(1.2 if wall(s, sd) > 1.6 else 0); open_(s) and put('mirror_2' if i % 5 == 0 else 'mirror_1', p, look(p, TR(s-16)), .4)
        # arrows round the outside
        s = a+.12*L; c = 'chev_yellow_' if i % 2 else 'chev_red_'; w = 'l' if b['side'] == 'L' else 'r'; wide = r < 12 and not kind
        while s < e-.08*L:
            on = W_(s); Dn = beside(s, sd, 1.05 if wide else .55 if kind else .35) if not on else sd*(hw(s, sd)+(1.48 if kind else 1.2)); p = xyz(s, Dn); y = look(p, TR(s-max(14, r*1.1)))
            if on: p[2] = roadz(s)+(.34 if kind else 0); y = turn_to(y, inward(s, sd), .12 if wide else .5)
            else: p[2] = max(p[2]+tall, roadz(s)-.2+tall)
            if open_(s): put(('chevw_yellow_' if i % 2 else 'chevw_red_')+w if wide else c+w, p, y, 1.0 if wide else .38)
            s += (7.5 if wide else 6.4)/(1+abs(Dn)/r)
        # warning sign before the bend, on the left (or the right where the left has no room)
        gap = a-prev; s = a-(55 if gap > 95 else max(gap*.55, 12)); s = near(s, 1, 30, lambda q: open_(q) and not rail(q, 1)) or s
        if gap > 34: p = xyz(s, beside(s, 1)); put(('bend_hairpin_' if b['deg'] > 125 else 'bend_curve_')+w, p, back(s, 1), .5)
        # sponsors on the rail where there is no soft wall
        if not kind or i % 4 == 0:
            q = ('kurogane', 'hinode', 'kizami', 'suzuran', 'tomaru', 'amatsu', 'optika8', 'paripari', 'ondori', 'mitsutsuji', 'kumonet', 'tsukishiro'); m = 0
            for s, y, xy in arc(a-14 if gap > 40 else a-3, e+4, sd*(hw(a+L*.5, sd)+.893), 3.0):
                if not (rail(s-2, sd) and rail(s+2, sd) and open_(s)) or abs(hw(s, sd)-hw(a+L*.5, sd)) > .12: continue
                f = y-np.pi/2 if sd > 0 else y+np.pi/2; put(lean('rail_'+q[(i*5+(m//3)) % 12], s, f, .025), np.r_[xy, roadz(s)], f); m += 1
# ---- 2 along the lap
def along():
    for h in (870, 900, 1000, 1100, 1200, 1300):
        for x in np.flatnonzero(np.diff(np.sign(C.z-h)) != 0):
            if 15000 < x or x < 400 and h == 870 and x < 300: continue
            s = near(x, 1, 60, lambda q: open_(q) and abs(C.curv[int(q) % N]) < .03 and not taken(xyz(q, beside(q, 1)), .5)); s is not None and put('height_%04d' % h, xyz(s, beside(s, 1)), back(s, 1), .5)
    for k in range(1, 16):
        s = near(k*1000, 1, 30, lambda q: open_(q) and not taken(xyz(q, beside(q, 1)), .3)); s is not None and put('km_%02d' % k, xyz(s, beside(s, 1, -.1)), back(s, 1), .25)
    def board(kind, s, sd=1, r=1.35, turn=.10, e=.75, y=None, n=60):
        s0 = s
        for sd, m, w0 in ((sd, 60, r < 1), (-sd, 60, r < 1), (sd, 120, r < 1), (sd, 60, True), (-sd, 60, True)):
            s = near(s0, 1, m, lambda q: open_(q) and (w0 or wall(q, sd) <= .3) and abs(C.curv[int(q) % N]) < .05 and not taken(xyz(q, beside(q, sd, e)), r))
            if s is not None: break
        if s is None: LOG['no room '+kind] = 1; return
        p = xyz(s, beside(s, sd, e)); p[2] = max(p[2], roadz(s)-.35); ow = wall(s, sd) > .3 and (r > 1 or 'chain' in kind or 'winter' in kind); p = xyz(s, sd*(hw(s, sd)+1.25), roadz(s)) if ow else p; put(kind, p, inward(s, sd) if ow else back(s, sd, turn), r)
    for k, s in (('place_umagaeshi', 560), ('place_daini', 690), ('place_kurokamidaira', 5245), ('place_akechidaira', 7090), ('place_chuzenjiko', 8900), ('place_kegon', 9700), ('place_daiichi', 10330), ('place_hannya', 12580)): board(k, s, 1)
    for k, s in (('bend_winding', 655), ('bend_winding', 10420), ('warn_slope', 10480), ('warn_rocks', 1420), ('warn_rocks', 5450), ('warn_rocks', 11050), ('warn_rocks', 13000), ('warn_monkey', 2620), ('warn_monkey', 6900), ('warn_monkey', 10250), ('warn_monkey', 12750), ('warn_ice', 6640), ('warn_ice', 8480), ('warn_ice', 14850), ('notice_monkey', 7060), ('notice_ice', 1500), ('notice_ice', 10200), ('notice_light', 7330), ('notice_oneway', 730-70), ('notice_oneway', 10360), ('r_notice_bear', 2500), ('r_notice_bear', 6000), ('r_notice_bear', 11480), ('r_notice_bear', 15400), ('r_notice_chain', 640), ('r_notice_winter', 10300), ('r_notice_litter', 4400), ('r_notice_litter', 13200), ('notice_closed', 8980)): board(k, s, 1 if k != 'r_notice_litter' else -1, .55, .12, .1)
    for s in (640, 1560, 2560, 3560, 4600, 5560, 6560, 7360, 8470, 9500, 10500, 11440, 12560, 13180, 14060, 14960, 15500): board('sos', s, 1, .5, .5, .05)
    for i, s in enumerate((1200, 2100, 2900, 3820, 4860, 5700, 6700, 7180, 8560, 9950, 10700, 11620, 12400, 13330, 14320, 14720)): sd = 1 if i % 3 else -1; s = near(s, 1, 60, lambda q: open_(q) and not rail(q, sd) and not taken(xyz(q, beside(q, sd)), .55)); s is not None and put('gritbox', xyz(s, beside(s, sd, .05)), inward(s, sd), .55)
    # marker posts, reflectors on the rail, snow poles
    for sd in (1, -1):
        for s in np.arange(8 if sd > 0 else 20, N-6, 30.):
            if not open_(s): continue
            if rail(s, sd) and rail(s+2, sd): continue
            k = abs(C.curv[int(s)]) > .03; p = xyz(s, sd*(hw(s, sd)+.78)); put('deline', p, back(s, sd, 0.), .12)
            if k and not rail(s+12, sd) and open_(s+12): p = xyz(s+12, sd*(hw(s+12, sd)+.78)); put('deline', p, back(s+12, sd, 0.), .12)
        for s in np.arange(4, N-6, 16.):
            if open_(s) and rail(s, sd) and rail(s+4, sd) and rail(s-4, sd): put('rail_refl', np.r_[C.pos(s, sd*(hw(s, sd)+.975), 0.)[:2], roadz(s)], back(s, sd, 0.))
        for s in np.arange(15 if sd > 0 else 35, N, 40.):
            if not open_(s): continue
            hi = 8800 < s < 10400 or 6500 < s < 7390
            if hi: s % 80 < 40 and put('snowarrow', xyz(s, sd*(hw(s, sd)+1.18)), inward(s, sd), .3)
            elif sd == (1 if int(s//400) % 2 else -1) or rail(s, sd): put('snowpole', xyz(s, sd*(hw(s, sd)+(1.2 if wall(s, sd) <= .3 else 1.0))), rs.uniform(0, 6), .5)
    # gratings in the gutter, on the lower side of the cross fall and before bends
    for sd in (1, -1):
        for s in np.arange(11 if sd > 0 else 27, N, 34.):
            if open_(s): D = sd*(hw(s, sd)+.17); put('drain_g', np.r_[C.pos(s, D, 0.)[:2], roadz(s)-.022], inward(s, sd))
    # rockfall nets on top of the long high walls
    n = 0
    for sd in (1, -1):
        w = _SD[sd][1]; ok = (w > 2.4) & _SD[sd][3]; d = np.flatnonzero(np.diff(np.r_[0, ok, 0])).reshape(-1, 2)
        for a, b in d:
            if b-a < 26: continue
            for (s, y, q) in arc(a+3, min(b-3, a+96), sd*(hw((a+b)/2, sd)+1.42+float(w[a:b].max())*.22+1.0), 6.0):
                if n > 150: break
                D = sd*(hw(s, sd)+1.42+wall(s, sd)*.22+1.0); p = np.r_[C.pos(s, D, 0.)[:2], roadz(s)+wall(s, sd)-.12]
                if np.hypot(*(p[:2]-q)) < .5: p[:2] = q
                put('rocknet', p, y-np.pi/2 if sd > 0 else y+np.pi/2); n += 1
# ---- 3 places with a life of their own
def corner(s, sd, items, clear=None):
    """items (kind, ds, off, how, r): how = yaw against 'looks to the road', radians"""
    for k, ds, off, t, *r in items: p = xyz(s+ds, sd*(hw(s+ds, sd)+off)); put(k, p, inward(s+ds, sd)+t, r[0] if r else .4)
    if clear: rect(s+clear[0], s+clear[1], sd*(hw(s, sd)+clear[2]), sd*(hw(s, sd)+clear[3]))
def places():
    # the shrine in the inner ground of the second bend
    b = B[3]; s = b['apex']; corner(s, 1, [('hokora', 0, 7.2, 0, 1.2), ('torii', 0, 3.3, 0, 1.1), ('jizo_six', -5.2, 5.2, .35, 1.7), ('jizo_a', 3.6, 3.6, -.3, .5), ('bench_wood', 7.5, 4.4, -.4, 1.), ('notice_monkey', -27, 1.6, -1.2, .5)], (-8, 9, 1.9, 9.6))
    for s, sd in ((3636, -1), (11640, -1), (13090, 1), (14830, -1), (5277, -1)): s = near(s, 1, 60, lambda q: open_(q) and wall(q, sd) <= .3 and not taken(xyz(q, sd*(hw(q, sd)+2.2)), .6)); s is not None and corner(s, sd, [('jizo_a', 0, 2.2, .2, .5)], (-1.3, 1.3, 1.7, 3.2))
    # look-out half way
    corner(5277, -1, [('logfence', -4.5, 4.4, 0, 0), ('logfence', -1.5, 4.4, 0, 0), ('logfence', 1.5, 4.4, 0, 0), ('logfence', 4.5, 4.4, 0, 0), ('binocular', 1., 3.4, 0, .4), ('bench_wood', -3.6, 3.0, np.pi, 1.), ('r_view_board', 6.5, 2.4, .5, .8)], (-7, 8, 1.9, 5.6))
    # Akechidaira: in front of the rest house
    corner(7170, 1, [('vending_a', -8, 3.2, 0, .55), ('vending_b', -6.9, 3.2, 0, .55), ('vending_c', -5.8, 3.2, 0, .55), ('bin_pair', -4.4, 3.1, 0, .6), ('bench_wood', -1.5, 3.0, 0, 1.), ('bench_wood', 1.2, 3.0, 0, 1.), ('picnic', 5.5, 4.4, .1, 1.3), ('picnic', 9.6, 4.6, -.1, 1.3), ('bus_stop', 13, 1.9, 0, .4), ('r_toilet', 16.5, 2.6, .5, .4), ('nobori_dango', -11, 2.3, -.2, .4), ('nobori_coffee', -13, 2.4, .1, .4), ('nobori_yuba', -15, 2.3, 0, .4), ('nobori_momiji', 19, 2.3, 0, .4), ('nobori_oden', 21, 2.3, .2, .4), ('post_akechidaira', -18.5, 2.6, 0, .5), ('km_map', 25.5, 3.2, 0, 1.6), ('r_park_board', 31, 2.8, .4, .9)], (-20, 34, 1.8, 6.4))
    # lake town: small groups at the road edge
    for i, (s, sd, L) in enumerate(((9134, 1, ('bus_stop', 'bench_iron', 'bin_pair')), (9180, 1, ('nobori_yuba', 'nobori_soba', 'r_menu_board')), (9306, -1, ('post_chuzenjiko', 'vending_a', 'vending_c', 'bin_pair')), (9340, 1, ('nobori_soba', 'nobori_dango', 'nobori_amazake')), (9398, -1, ('phone_booth', 'bench_iron')), (9436, 1, ('vending_b', 'vending_a', 'bin_pair', 'nobori_coffee')), (9490, -1, ('nobori_momiji', 'nobori_momiji', 'nobori_kaji')), (9560, 1, ('bus_stop', 'bench_iron', 'nobori_oden')), (9612, -1, ('vending_c', 'vending_b', 'bin_pair', 'r_menu_board')), (9668, 1, ('nobori_dango', 'nobori_yuba', 'nobori_soba', 'r_menu_board')), (9716, -1, ('post_kegon', 'bench_wood', 'nobori_coffee')), (9780, -1, ('km_map', 'bench_iron')))):
        x = 0.
        for k in L:
            w = dict(bench_iron=1.9, bench_wood=2.1, km_map=3.3, bin_pair=1.3, phone_booth=1.2).get(k, 1.15); x += w/2
            if open_(s+x): p = xyz(s+x, sd*(hw(s+x, sd)+(1.62 if not k.startswith('nobori') else 1.35))); put(k, p, inward(s+x, sd)+(rs.normal(0, .12) if k.startswith('nobori') else 0), w*.42)
            x += w/2
def station():
    """what the builder of the station wants there; his clearings are taken over into ours"""
    d = WORK+'/structures/'
    if os.path.exists(d+'spots.json'):
        for k, x, y, z, a in json.load(open(d+'spots.json')): put(k, np.array([x, y, z]), a)
    if os.path.exists(d+'clear.json'): CLEAR.extend(json.load(open(d+'clear.json')))
# ---- 4 race
S0 = N-28      # the start line: on the river straight, before the last hairpin (s = 0 is its apex)
def startarea():
    y = yaw(S0)+np.pi; put('startgantry', C.pos(float(S0), 0., 0.), y); put(lean('startline', S0, y, .005), C.pos(float(S0), 0., 0.), y)
    for k in range(1, 17): s = S0-8-8*(k-1); sd = 1 if k % 2 else -1; put('grid_%d' % k, xyz(s, sd*(hw(s, sd)+.86)), back(s, sd, .15), .3); put(lean('gridmark_l' if sd > 0 else 'gridmark_r', s, yaw(s)+np.pi, .005), C.pos(float(s), 0., 0.), yaw(s)+np.pi)
    # garages on the level ground on the left behind the hairpin: timber floor, tent, kit; team stands between them and the road
    F = 5.7; g = 0
    for i, (s, y0, q) in enumerate(arc(21, 100, hw(50, 1)+F, 5.22)):
        if i >= 12: break
        t = 1+i % 6; y = y0-np.pi/2; f = np.array([np.cos(y), np.sin(y), 0]); dy = np.array([-np.sin(y), np.cos(y), 0]); h = [float(ground((q-f[:2]*d+dy[:2]*e)[None])[0]) for d in (0, 3, 5) for e in (-2.4, 2.4)]; z = float(np.clip(max(h)+.04, roadz(s)-.45, roadz(s)+.4)); p = np.r_[q, z]
        put('tent_deck', p+f*1.32, y); put('garage_%d' % t, p, y, 3., 1., 0, True); put('garage_kit', p+[0, 0, .02], y); g += 1
        if i % 2 == 0: ps = q+f[:2]*(F-1.05)+dy[:2]*1.; put('pitstand_%d' % (1+i//2), np.r_[ps, zat(s, hw(s, 1)+1.9)], y, 1.5)
        for k, a, b in ((('tyre_rack', .72, 1.75), ('tool_chest_red', -.4, -1.6), ('jack', .2, .2)), (('trolley', .5, 1.8), ('tool_chest_grey', -.5, -1.7), ('tyre_stack', -1.2, 1.9)), (('tyre_stack', .6, -1.8), ('tyre_rack', -.8, 1.8), ('jack', .1, .1)))[i % 3]: put(k, p+f*a+dy*b+[0, 0, .003 if a > .1 else .021], y+rs.normal(0, .08), 0, 1., i % 3)
    LOG['garages'] = g; h = hw(50, 1); rect(14, 92, h+1.8, h+17.5)
    # behind the tents: stores, power, lorries
    for k, s, o, t in (('generator', 24, 12.8, np.pi/2), ('flightcases', 29, 12.4, .2), ('flightcases', 32, 12.8, -.3), ('pallet_panels', 35.5, 12.6, .5), ('toilet_cabin', 39.5, 13., 0), ('toilet_cabin', 41, 13., 0), ('light_tower', 45, 12.6, 0), ('barrow_rack', 37.5, 12.9, 0)): put(k, xyz(s, hw(s, 1)+o), inward(s, 1)+t, .8, 1., 0, True)
    s = 59.
    for i in range(1): D = h+13.6; p = xyz(s, D); h_ = [float(ground(C.pos(float(s-a), D+e, 0.)[None, :2])[0])-(roadz(s-a)-roadz(s)) for a in (1, 5, 9.5) for e in (-1.2, 1.2)]; p[2] = max(h_)-.03; LOG.setdefault('lorry gap', []).append(round(max(h_)-min(h_), 2)); put(lean('truck_%d' % (i+1), s-5, yaw(s-5), .005), p, yaw(s-5), 1.5, 1., 0, True); s += 11.6
    # beside the grid: lorries on the right, vans on the left
    s = N-114.
    for i in range(3): D = -(hw(s, -1)+3.9); p = xyz(s, D); h_ = [zat(s-a, D+e)-(roadz(s-a)-roadz(s)) for a in (1, 5, 9.5) for e in (-1.2, 1.2)]; p[2] = max(h_)-.03; LOG['lorry gap'].append(round(max(h_)-min(h_), 2)); put(lean('truck_%d' % (i+4), s-5, yaw(s-5), .005), p, yaw(s-5), 1.5, 1., 0, True); s += 11.8
    rect(N-126, N-89, -(hw(N-60, -1)+1.8), -(hw(N-60, -1)+8.5))
    for i, (k, s) in enumerate((('van_grey', N-80), ('van_service', N-73.5), ('van_grey', N-67), ('van_service', N-60.5))): D = hw(s, 1)+3.5; p = xyz(s, D); h_ = [zat(s-a, D+e)-(roadz(s-a)-roadz(s)) for a in (.6, 4) for e in (-.9, .9)]; p[2] = max(h_)-.02; LOG['lorry gap'].append(round(max(h_)-min(h_), 2)); put(lean(k, s-2, yaw(s-2), .01), p, yaw(s-2), 1.2, 1., i % 3, True)
    rect(N-88, N-56, hw(N-60, 1)+1.8, hw(N-60, 1)+6.5)
    # outside of the hairpin: screen, crane, flags; sales stalls on the way to the bridge
    p = xyz(6, hw(6, 1)+6.); put('screen_a', p, look(p, C.pos(float(N-62), 0., 0.)), 3.6, force=True); p = xyz(15, hw(15, 1)+4.6); put('tv_crane', p, yaw(15)+np.pi+.25, 1.2, force=True); rect(N-20, N+13, hw(0, 1)+1.7, hw(0, 1)+11.)
    for i, s in enumerate(np.arange(N-24, N+12, 5.2)): put(('flag_iroha', 'feather_hinode', 'flag_iroha', 'feather_kizami', 'flag_iroha', 'feather_suzuran')[i % 6], xyz(s, hw(s, 1)+1.75), inward(s, 1), .4, force=True)
    for i, s in enumerate((N-112, N-104, N-96, 16.5, 90)): sd = -1 if i < 3 else 1; put('flag_iroha', xyz(s, sd*(hw(s, sd)+1.7)), inward(s, sd), .4, force=True)
    for s, sd in ((N-128, -1), (N-129.4, -1), (N-87.4, -1), (N-86, -1), (15, 1), (16.3, 1), (91.5, 1), (92.8, 1), (N-57, 1), (N-55.6, 1)): put('cone', xyz(s, sd*(hw(s, sd)+1.1)), rs.uniform(0, 6), .15)
    for s, sd in ((N-131, -1), (95, 1)): put('closed_board', xyz(s, sd*(hw(s, sd)+1.9)), back(s, sd), .8, force=True)
def marshals():
    k = 0
    for i in range(39):
        s0 = 330+i*400; best = None
        for ds in range(0, 150, 3):
            for s in (s0+ds, s0-ds):
                if not all(open_(q) for q in (s-4, s, s+4)) or not 170 < s % N < N-175: continue
                for sd in (1, -1):
                    if any(wall(q, sd) > .3 for q in (s-2, s, s+2)): continue
                    D = sd*(hw(s, sd)+2.25); p = xyz(s, D); g = [zat(s+a, sd*(hw(s, sd)+o))-roadz(s) for a in (-1, 1) for o in (1.6, 3.1)]; pp = C.pos(float(s) % N, sd*(hw(s, sd)+3.2), 0.)[:2]; dd = np.hypot(*(C.c-pp).T); far = np.abs((np.arange(N)-s+N/2) % N-N/2) > 25
                    if max(g) > .15 or min(g) < -4. or taken(p, 1.5) or (dd[far] < 7).any() or built() is not None and built().query(p+[0, 0, .8])[0] < 2.6: continue
                    c = ds*.02+(-min(g))*.3-(1.2 if float(C.curv[int(s) % N])*sd < -.02 else 0)
                    if best is None or c < best[0]: best = (c, s, sd, min(g), max(g))
        if best is None: LOG['no marshal'] = LOG.get('no marshal', [])+[s0]; continue
        _, s, sd, lo, hi = best; z = roadz(s)+.0; p = xyz(s, sd*(hw(s, sd)+2.35), z); y = inward(s, sd)+sd*.0
        if lo < -.18: put('marshal_deck', p, y); 
        else: p[2] += hi
        put('marshal_post', p+[0, 0, .001], y, 1.5, 1., i % 3); rect(s-1.8, s+1.8, sd*(hw(s, sd)+1.5), sd*(hw(s, sd)+3.9)); k += 1
        q = xyz(s-2.4, sd*(hw(s-2.4, sd)+1.32)); q[2] = max(q[2], roadz(s)-.12); put('orange_board', q, back(s-2.4, sd, .2), .2); q = xyz(s-3.3, sd*(hw(s-3.3, sd)+1.32)); q[2] = max(q[2], roadz(s)-.12); put('marshal_no_%d' % ((k-1) % 12+1), q, back(s-3.3, sd, .2), .2) if k <= 12 else None
    LOG['marshal posts'] = k
def stands():
    """where the ground on the outside of a hairpin falls gently: small grandstands; television; cloths on straight walls"""
    c = []
    for i, b in enumerate(B):
        sd = 1 if b['side'] == 'R' else -1
        for s in np.arange(b['a']+3, b['b']-2, 2.):
            for w in (1,):
                if wall(s, sd) > .3 or not open_(s): continue
                h = hw(s, sd); q = [(a, o) for a in (-3, 0, 3) for o in (2.2, 4.5, 7.2)]; y = inward(s, sd); p = C.pos(float(s), sd*(h+2.35), 0.); P = np.array([p[:2]+np.array([-np.sin(y), np.cos(y)])*a-np.array([np.cos(y), np.sin(y)])*(o-2.35) for a, o in q]); dz = ground(P)-roadz(s); dd = np.min([np.hypot(*(C.c-v).T) for v in P[[2, 5, 8]]], axis=1)
                if dd.min() < 9.: continue
                c.append((max(dz[[1, 4, 7, 2, 5, 8]].max()-.2, 0)*4+max(-dz.min()-5.8, 0)*4+abs(dz.mean())*.25, i, s, sd, dz.min(), dz.max()))
    c.sort(); used = []; K = ('ministand_red', 'ministand_wood', 'ministand_blue')
    for v, i, s, sd, lo, hi in c:
        if len(used) >= 4: break
        if any(abs(i-u) < 5 for u in used) or v > 2.2: continue
        used.append(i); n = 0
        for (q, y, xy) in arc(s-6.4, s+6.6, sd*(hw(s, sd)+2.5), 6.1): put(K[(len(used)+n) % 3], np.r_[xy, roadz(q)], y-np.pi/2 if sd > 0 else y+np.pi/2, 0); n += 1; [keep(xy+np.array([np.cos(y), np.sin(y)])*e, .5) for e in (-3, -2, -1, 0, 1, 2, 3)]
        rect(s-7, s+7, sd*(hw(s, sd)+1.6), sd*(hw(s, sd)+9.5)); LOG['stand at %d' % s] = (B[i]['no'], round(float(lo), 1), round(float(hi), 1), n)
    m = 0
    for k, r0, r1 in (('cloth_uphill', 700, 7200), ('cloth_lake', 8500, 10300), ('cloth_downhill', 10400, 14800)):
        n = 0; last = -999
        for s in range(r0, r1, 5):
            for sd in (1, -1):
                w = _SD[sd][1][s-6:s+7]
                if n < 3 and s-last > 900 and w.min() > 2.3 and np.abs(C.curv[s-6:s+7]).max() < .012 and np.ptp(C.z[s-5:s+6]-np.linspace(C.z[s-5], C.z[s+5], 11)) < .2:
                    put(lean(k, s, inward(s, sd), .01), np.r_[C.pos(float(s), sd*(hw(s, sd)+1.42), 0.)[:2], roadz(s)], inward(s, sd)); n += 1; last = s
        LOG[k] = n
    for i in (2, 9, 20, 30, 41):      # television at the outside or inside of bends, where it is level
        b = B[i]; done = False
        for s in np.r_[np.arange(b['apex'], b['b']+30, 2.), np.arange(b['a']-30, b['apex'], 2.)]:
            for sd in (1, -1):
                if done or not open_(s) or wall(s, sd) > .3: continue
                D = sd*(hw(s, sd)+3.6); g = [zat(s+a, D+sd*o)-roadz(s) for a in (-1, 1) for o in (-1, 1)]
                if np.ptp(g) < .45 and abs(np.mean(g)) < 1.2: p = xyz(s, D, roadz(s)+max(g)-.05); done = put('tv_tower', p, look(p, TR(b['apex'])), 1.3); done and rect(s-1.6, s+1.6, D-1.6, D+1.6)
        LOG['tv %d' % i] = done
    for i, s in enumerate((9270, 9890)): p = xyz(s, -(hw(s, -1)+4.6)); all(open_(s+a) for a in (-4, 4)) and abs(zat(s, -(hw(s, -1)+6))-roadz(s)) < .8 and put('screen_b', p, back(s, -1, .5), 3.6)
if __name__ == '__main__':
    startarea(); places(); stands(); bends(); marshals(); along(); keep_off(); station(); write_leaning(); json.dump(dict(start=int(S0), grid=[int(S0-8-8*k) for k in range(16)]), open(PROPS+'/course_things.json', 'w'))
    tot = sum(len(v) for v in PL.values()); lib = {n: json.load(open(f'{LIB}/{n}.json')) for n in PL}; json.dump(PL, open(PROPS+'/placed.json', 'w')); json.dump(TINTS, open(PROPS+'/tints.json', 'w')); json.dump(CLEAR, open(PROPS+'/clear.json', 'w'))
    print(tot, 'places', len(PL), 'kinds', sum(len(v)*lib[k]['tris'] for k, v in PL.items()), 'triangles near', len(CLEAR), 'clearings'); print(LOG); FEW = print({k: len(v) for k, v in sorted(PL.items()) if not k.startswith(('kana_', 'grid_', 'km_'))})
