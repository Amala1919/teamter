"""Where everything stands: props/placed.json {name: [[x, y, z, yaw, scale, tint index], ...]}"""
import collections
from lay import *
PR_ = WORK+'/props'; LIB = PR_+'/lib'; T = table(); rs = np.random.default_rng(2)
TINTS = [[1, 1, 1], [.90, .90, .90], [1.08, 1.08, 1.06], [1.0, .95, .88], [.92, .97, 1.0], [1.05, .98, .80], [.95, .86, .72], [.80, .80, .80]]; json.dump(TINTS, open(PR_+'/tints.json', 'w'))
unit2 = lambda v: v/max(np.hypot(*v), 1e-9)
R = collections.OrderedDict(); INFO = {}; OCC = []; GRID = {}; LOG = collections.Counter()
sm = lambda v, k: np.convolve(np.r_[v[-k:], v, v[:k]], (lambda w: w/w.sum())(np.hanning(2*k+3)[1:-1]), 'valid')
def info(n):
    if n not in INFO: INFO[n] = json.load(open(f'{LIB}/{n}.json'))
    return INFO[n]
FOOT = dict(lamp_road=(-.2, -.2, .2, .2), lamp_ginza=(-.25, -.25, .25, .25), lamp_maru=(-.17, -.17, .17, .17))      # what stands on the ground when the top is wider
def foot(n):
    if n in FOOT: return FOOT[n]
    if n.startswith(('ginkgo', 'katsura', 'zelkova')): return (-.35, -.35, .35, .35)
    if n.startswith(('signal', 'sign_dir')): return (-.2, -.2, .2, .2)
    q = info(n); return (q['lo'][0], q['lo'][1], q['hi'][0], q['hi'][1])
def rect(n, x, y, yaw, sc=1., m=0.):
    a, b, c, d = np.array(foot(n))*sc; q = np.array([(a-m, b-m), (c+m, b-m), (c+m, d+m), (a-m, d+m)]); co, si = np.cos(yaw), np.sin(yaw); return Polygon(np.c_[q[:, 0]*co-q[:, 1]*si+x, q[:, 0]*si+q[:, 1]*co+y])
def cells(p, g=6.): x0, y0, x1, y1 = p.bounds; return [(i, j) for i in range(int(x0//g), int(x1//g)+1) for j in range(int(y0//g), int(y1//g)+1)]
def occupy(p): i = len(OCC); OCC.append(p); [GRID.setdefault(c, []).append(i) for c in cells(p)]
def clash(p): return any(OCC[i].intersects(p) for i in {i for c in cells(p) for i in GRID.get(c, ())})
S_ = np.arange(N); BLINE = {1: C.c+C.n*C.barL[:, None], -1: C.c-C.n*C.barR[:, None]}
TD = {1: np.maximum(C.kerbL, C.barL+.5)+2.35, -1: np.maximum(C.kerbR, C.barR+.5)+2.35}; TACT = [Polygon(np.r_[C.c[[i, (i+1) % N]]+sd*C.n[[i, (i+1) % N]]*(TD[sd][[i, (i+1) % N]]-.17)[:, None], (C.c[[i, (i+1) % N]]+sd*C.n[[i, (i+1) % N]]*(TD[sd][[i, (i+1) % N]]+.17)[:, None])[::-1]]) for sd in (1, -1) for i in range(N) if min(T['frL' if sd > 0 else 'frR'][i], T['frL' if sd > 0 else 'frR'][(i+1) % N]) > TD[sd][i]+.3]; TT = shapely.STRtree(TACT)       # blocks for the blind on the pavement stay free
TRACK = Polygon(BLINE[-1]).buffer(0).difference(Polygon(BLINE[1]).buffer(0)); shapely.prepare(TRACK)
kr = {1: C.kerbL, -1: C.kerbR}; br = {1: C.barL, -1: C.barR}; fr = {1: T['frL'], -1: T['frR']}; sdw = {1: T['sideL'], -1: T['sideR']}; key = {1: 'L', -1: 'R'}
at = lambda v, s: float(np.interp(s % N, np.arange(N+1), np.r_[v, v[:1]]))
# ---- barrier set back where tyres or foam blocks stand in front of it (outside of the corners)
BUMP = [(-1, 533, 574, 2.02, 'tyrewall', 3.0), (-1, 974, 1004, .97, 'eblock', 1.52), (1, 1238, 1262, .97, 'eblock', 1.52), (-1, 1430, 1455, .97, 'eblock', 1.52), (-1, 1660, 1689, .97, 'eblock', 1.52), (-1, 2147, 2187, 2.02, 'tyrewall', 3.0)]
back = {1: np.zeros(N), -1: np.zeros(N)}
for sd, a, b, h, _, _ in BUMP: r = 7. if h > 1.5 else 4.5; w = np.clip(np.minimum(S_-(a-r), (b+r)-S_)/r, 0, 1); back[sd] = np.maximum(back[sd], h*w*w*(3-2*w))
PIT0, PIT1 = 1908, 2148; kp = sm(np.where((S_ > 1890) & (S_ < 2160), C.kerbL, C.kerbL), 6)+.12
OUTL = np.where((S_ >= PIT0) & (S_ <= PIT1), 0., 0.); w = np.clip(np.minimum(S_-PIT0, PIT1-S_)/30., 0, 1); w = w*w*(3-2*w); pitd = C.barL*(1-w)+np.maximum(kp, C.barL)*w       # outer edge of the pit lane
line = {1: C.barL+back[1], -1: C.barR+back[-1]}
PITP = Polygon(np.r_[C.c[PIT0:PIT1+1]+C.n[PIT0:PIT1+1]*C.barL[PIT0:PIT1+1, None], (C.c[PIT0:PIT1+1]+C.n[PIT0:PIT1+1]*(pitd[PIT0:PIT1+1, None]-.05))[::-1]]).buffer(0); shapely.prepare(PITP)
RUN = {sd: Polygon(np.r_[BLINE[sd], (C.c+sd*C.n*(line[sd]+.62)[:, None])[::-1]]).buffer(0) for sd in (1, -1)} if 0 else None
def put(n, x, y, yaw, z=None, sc=1., tint=0, m=.06, track=False, solid=True, test=True, bld=.12):
    """stand a prop if there is room; True when done"""
    p = rect(n, x, y, yaw, sc, m)
    if test:
        if not track and (TRACK.intersects(p) or PITP.intersects(p)): LOG['track'] += 1; return False
        if any(BL[i].distance(p) < bld for i in BT.query(p.buffer(bld+.1))): LOG['building'] += 1; return False
        if any(PR[i].intersects(p) for i in PT.query(p)): LOG['pier'] += 1; return False
        if not n.startswith(ONROAD+TEMP) and DRIVE.intersects(rect(n, x, y, yaw, sc*.9, 0.)): LOG['on the road'] += 1; return False
        if not n.startswith(ONROAD) and any(TACT[i].intersects(p) for i in TT.query(p)): LOG['blind blocks'] += 1; return False
        if solid and clash(p): LOG['other prop'] += 1; return False
        q = info(n); h = q['hi'][2]*sc
        if front_hit(p, min(h, 2.9) if n not in FOOT else 2.9): LOG['shop front'] += 1; return False
        if not q_big(n) and np.ptp(zat(np.array(p.exterior.coords)[:4])[0]) > .13: LOG['step'] += 1; return False
        if h > 3.5:
            g = np.array([(x, y)]+[(x+np.cos(yaw)*a*sc-np.sin(yaw)*b*sc, y+np.sin(yaw)*a*sc+np.cos(yaw)*b*sc) for a in (q['lo'][0], q['hi'][0]) for b in (q['lo'][1], q['hi'][1])])
            if min(roof(c) for c in g) < h+4.3: LOG['deck'] += 1; return False
    if z is None: c = np.r_[[(x, y)], np.array(p.exterior.coords)[:4]] if q_big(n) else np.array([(x, y)]); z = zat(c)[0]; z = float(z.min()+(min(.2, np.ptp(z)*.55) if n.startswith('stand') else 0))
    R.setdefault(n, []).append([round(float(x), 3), round(float(y), 3), round(float(z), 3), round(float((yaw+np.pi) % (2*np.pi)-np.pi), 4), round(float(sc), 3), int(tint)])
    if solid: occupy(p)
    return True
ONROAD = ('truck', 'van', 'container', 'generator', 'flight', 'light_tower', 'cable', 'stand', 'flood', 'tv_', 'water', 'cone', 'fold', 'screen', 'marshal', 'hosp', 'podium', 'timing', 'garage', 'barrow', 'litter', 'tyre', 'eblock', 'pit')
TEMP = ('sandbags', 'pallet', 'toilet', 'stall', 'sweep', 'feather', 'cables')
shapely.prepare(DRIVE)
q_big = lambda n: (lambda a: max(a[2]-a[0], a[3]-a[1]) > 1.6)(foot(n))
from scipy.spatial import cKDTree
def facade_points():
    """corner points of the shop fronts below 3 m, and those of door handles"""
    c = PR_+'/front_pts.npz'; F = sorted(glob.glob(WORK+'/facade/fronts/*.npz')+glob.glob(WORK+'/landmark/*.npz'))
    if os.path.exists(c) and '-new' not in sys.argv: q = np.load(c); return q['p'], q['h']
    P, H = [], []
    for f in F:
        try: q = np.load(f); nm = json.loads(str(q['names']))
        except Exception: continue
        h = np.array([n in ('chrome', 'brass') for n in nm])
        for k in ('solid', 'glass', 'sign'):
            if k+'.pos' not in q.files: continue
            p = q[k+'.pos']; t = q[k+'.tri']; m = q[k+'.mat'][:, 0]; e = np.concatenate([p, (p[t[:, 0]]+p[t[:, 1]])/2, (p[t[:, 1]]+p[t[:, 2]])/2, (p[t[:, 0]]+p[t[:, 2]])/2]); hm = np.r_[h[m], np.zeros(3*len(t), bool)]; z = e[:, 2]; ok = z < 14; e, hm = e[ok], hm[ok]
            if not len(e): continue
            g = zat(e)[0]; ok = (e[:, 2] < g+3.0) & (e[:, 2] > g+.06); P.append(np.c_[e[ok], g[ok]].astype(np.float32)); H.append(hm[ok])
    P = np.concatenate(P); H = np.concatenate(H); np.savez(c, p=P, h=H); return P, H
FP, FH = facade_points(); FT = cKDTree(FP[:, :2]); print(len(FP), 'points of fronts')
def front_hit(p, h, z0=.06):
    """does something of a shop front stand inside this footprint?"""
    c = p.centroid; r = np.hypot(*(np.array(p.exterior.coords)[:4]-[c.x, c.y]).T).max(); i = np.array(FT.query_ball_point([c.x, c.y], r)); 
    if not len(i): return False
    q = FP[i]; q = q[(q[:, 2]-q[:, 3] < h) & (q[:, 2]-q[:, 3] > z0)]; return len(q) and shapely.contains_xy(p.buffer(-.02), q[:, 0], q[:, 1]).any()
def door_near(x, y, r=.95): i = np.array(FT.query_ball_point([x, y], r), int); return len(i) > 0 and bool((FH[i] & (FP[i, 2]-FP[i, 3] > .7) & (FP[i, 2]-FP[i, 3] < 1.5)).any())
def pt(s, d): return C.pos(s % N, d)[:2]
def yw(s, sd, mode='track'):
    """track: front to the track; out: front to the buildings; with: front along the driving direction; face: front to the arriving cars"""
    h = float(C.yaw(s % N)); return h+dict(track=-sd*np.pi/2, out=sd*np.pi/2, **{'with': 0., 'face': np.pi})[mode]
def near(n, s, sd, d0, d1, mode='track', ds=14, **k):
    """try around (s, d) until the prop fits; returns (s, d) or None"""
    turn = k.pop('turn', 0.)
    for o in sorted(np.arange(-ds, ds+.1, 1.5), key=abs):
        for d in np.arange(d0, d1+.01, .5):
            if put(n, *pt(s+o, sd*d), yw(s+o, sd, mode)+turn, **k): return s+o, d
    LOG['no room for '+n] += 1; return None
# ---- chains of barrier units
def dense(sd, s0, s1, d): s = np.arange(s0, s1+.01, .25); return np.array([C.at('c', q % N)+sd*C.at('n', q % N)*at(d, q) for q in s]), s
rz_ = {}
def base(sd, d):
    """height of the barrier foot along the lap: road level, on the pavement where the whole foot stands on it; never above the ground in front"""
    f = np.array([zat(C.c+sd*C.n*(d+o)[:, None]) for o in (-.12, .05, .45)]); lo = f[:, 0].min(0); lift = lo-f[1, 1]; from scipy.ndimage import minimum_filter1d; return f[1, 1]+sm(minimum_filter1d(lift, 17, mode='wrap'), 8)
def chain(sd, s0, s1, d, kind, gates=(), boards=True, sink=0.):
    P, s = dense(sd, s0, s1, d); zb = base(sd, d); i = 0; n = 0; out = []; g_left = [g for g in gates if s0+4 < g < s1-4]
    ang = np.unwrap(np.arctan2(*(np.gradient(P, axis=0).T[::-1]))); 
    while i < len(P)-3:
        j4 = min(i+18, len(P)-1); turn = np.abs(ang[i:j4+1]-ang[i]).max(); L = 1. if turn > .30 else 2. if turn > .13 else 4.; gate = [g for g in g_left if s[i]+.2 >= g-2.6]
        if gate: g_left.remove(gate[0]); L = 4.14; nm = 'gate'
        else: nm = None
        e = np.hypot(*(P[i+1:]-P[i]).T); k = np.nonzero(e >= L)[0]
        if len(k): j = i+1+k[0]; p1 = P[j-1]+(P[j]-P[j-1])*((L-np.hypot(*(P[j-1]-P[i])))/max(np.hypot(*(P[j]-P[j-1])), 1e-6) if j-1 > i else 1.); p0 = P[i]
        else:       # last unit reaches back over its neighbour
            j = len(P)-1; r = np.hypot(*(P[j]-P[i])); L = 1. if r < 1 else 2. if r < 2 else 4.; p1 = P[j]; u = unit2(P[j]-P[i]); p0 = p1-u*L; nm = None
            if r < .15: break
        u = unit2(p1-p0); sm_ = (s[i]+s[min(j, len(s)-1)])/2; yaw = np.arctan2(u[1], u[0])-sd*np.pi/2; m = (p0+p1)/2; ty = kind(sm_ % N) if callable(kind) else kind; z = at(zb, sm_)-sink+(.004 if n % 2 else 0.); nm = nm or f'{ty}_{int(L)}'
        put(nm, *m, yaw, z=z if nm != 'gate' else float(zat([m])[0][0]), test=False, solid=False, tint=[0, 0, 1, 0, 2, 0, 1, 3, 0, 1][rs.integers(10)] if nm != 'gate' else 0); q = p0+u*L; w = np.array([u[1], -u[0]])*(-sd); occupy(Polygon([p0+w*.02, q+w*.02, q+w*.68, p0+w*.68])); out.append((sm_ % N, L, m, yaw, z, nm)); n += 1
        # go on exactly at the end of this unit
        if len(k): P[j-1] = p1; s[j-1] = s[j]-.0; i = j-1
        else: break
    return out
unit2 = lambda v: v/max(np.hypot(*v), 1e-9)
runs = lambda a: [(int(q[0]), int(q[-1])) for q in np.split(S_, np.nonzero(np.diff(a.astype(int)))[0]+1) if a[q[0]]]
SIDE = {sd: runs(sdw[sd]) for sd in (1, -1)}
def fence(sd):
    def f(s):
        if 1003 < s < 1238: return 'barrier_low' if sd < 0 else 'barrier_half'
        return 'barrier_fence'
    return f
gL = [(a+b)/2 for a, b in SIDE[1] if b-a >= 4 and not 1905 < a < 2150 and not 995 < a < 1262]; gR = [(a+b)/2 for a, b in SIDE[-1] if b-a >= 4 and not any(sd < 0 and u-9 < (a+b)/2 < v+9 for sd, u, v, *_ in BUMP)]
UL = chain(1, PIT1-N, PIT0, line[1], fence(1), gL+[g-N for g in gL]); UR = chain(-1, 20, N+20, line[-1], fence(-1), gR+[g+N for g in gR])
# outer edge of the pit lane: barrier to the first garage, in the gaps, and back to the track
GAR = [(1983.6+i*5.10, i % 6+1) for i in range(6)]+[(2034.7+i*5.10, i % 6+1) for i in range(6)]        # middle of each garage, team
GD = [max(at(pitd, s) for s in np.arange(1983.6, 2010, 1.))+.12]*6+[max(at(pitd, s) for s in np.arange(2033, 2061, 1.))-.36]*6        # one straight front per block; the second a little forward, clear of the canopies
def gblock(b): p0, p1 = pt(GAR[b][0], GD[b]), pt(GAR[b+5][0], GD[b]); u = unit2(p1-p0); return p0, u, float(np.ravel(C.sd((p0+u*28.3)[None])[0])[0])        # start, direction, true s of the far end
GE = [gblock(0)[2], gblock(6)[2]]
GT = [np.ravel(C.sd((gblock(i//6*6)[0]+gblock(i//6*6)[1]*5.10*(i % 6))[None])) for i in range(12)]        # true s and d of each garage front
pk = np.where(S_ > 0, pitd, 0.); UP = chain(1, PIT0, GAR[0][0]-2.75, pk, 'barrier_fence', [1948.])+chain(1, GE[0], GAR[6][0]-2.75, pk, 'barrier_low', [2027.])+chain(1, GE[1], PIT1, pk, lambda s: 'barrier_low' if s < 2118 else 'barrier_fence', [2074.])
# pit wall and the command posts behind it
PW0, PW1 = 1938., 2126.; P_, s_ = dense(1, PW0, PW1, C.barL); i = 0; zb = base(1, C.barL)
for q in np.arange(PW0, PW1-3.9, 4.): p0, p1 = pt(q, at(C.barL, q)), pt(q+4, at(C.barL, q+4)); u = unit2(p1-p0); m = (p0+p1)/2; put('pitwall', *m, np.arctan2(u[1], u[0])-np.pi/2, z=at(zb, q+2), test=False)
for s, k in [(float(g[0]), k) for g, (_, k) in zip(GT, GAR)]: put(f'pitstand_{k}', *pt(s, at(C.barL, s)+.40), yw(s, 1), test=False, z=float(zat([pt(s, at(C.barL, s)+1.4)])[1][0]))
for s, yaw in ((PW0-.6, yw(PW0, 1, 'face')), (PW1+.6, yw(PW1, 1, 'with'))): put('eblock', *pt(s-(.5 if s < 2000 else -.5), at(C.barL, s)+.35), yaw, test=False)
put('light_green', *pt(PW1-.4, at(C.barL, PW1)+.22), yw(PW1, 1, 'out'), z=at(zb, PW1)+2.75, test=False, solid=False)
for i, (s, k) in enumerate(GAR):
    gd = GD[i]; yg = np.arctan2(*(pt(GAR[0 if i < 6 else 6][0], gd)-pt(GAR[5 if i < 6 else 11][0], gd))[::-1])+np.pi/2; p_ = pt(GAR[0 if i < 6 else 6][0], gd); u_ = unit2(pt(GAR[5 if i < 6 else 11][0], gd)-p_); p_ = p_+u_*5.10*(i % 6); G_ = lambda ds, dd: p_+u_*ds+np.array([-u_[1], u_[0]])*dd
    ok = put(f'garage_{k}', *p_, yg, z=float(zat([G_(0, 2.5)])[0][0])+.004, track=True, bld=-1, m=-.04)
    if not ok: print('garage', i, 'does not fit', s); continue
    zg = R[f'garage_{k}'][-1][2]+.018; put('garage_kit', *p_, yg, z=zg, test=False, solid=False)
    for n, (ds, dd, a) in dict(tyre_rack=(1.3 if i % 2 else 1.55, 2.9, 1.57), tool_chest_red=(-.2, 4.3, 0), jack=(-.9, 1.1, .4), trolley=(1.9, .75, 0)).items() if i % 2 else dict(tyre_stack=(1.7, 1.3, .3), tool_chest_grey=(.6, 4.4, 0), jack=(-1.2, 1.4, -.5), tyre_rack=(1.75, 3.5, 3.14)).items(): put(n, *G_(ds, dd), yg+a, z=zg, test=False, solid=False)
# advertising on the four metre units: runs of one sponsor, some raw concrete between
AD = ['kurogane', 'hinode', 'kizami', 'amatsu', 'suzuran', 'kumonet', 'optika8', 'tsukishiro', 'mitsutsuji', 'tomaru', 'paripari', 'ondori']
for U_, a0 in ((UL, 0), (UR, 5)):
    k = a0; left = 0; on = True
    for s, L, m, yaw, z, nm in U_:
        if left <= 0: on = not on; left = int(rs.integers(6, 12)) if on else int(rs.integers(2, 6)); k += on
        if L != 4. or nm == 'gate' or (1003 < s < 1240 and a0): left -= L == 4.; continue
        if on: put('board_'+AD[k % 12], *m, yaw, z=z, test=False, solid=False)
        left -= 1
# foam blocks and tyres
for sd, a, b, h, nm, L in BUMP:
    P, s = dense(sd, a, b, br[sd]); i = 0; zb = base(sd, br[sd])
    while True:
        e = np.hypot(*(P[i+1:]-P[i]).T); k = np.nonzero(e >= L)[0]
        if not len(k): break
        j = i+1+k[0]; u = unit2(P[j]-P[i]); m = (P[i]+P[j])/2; put(nm, *m, np.arctan2(u[1], u[0])-sd*np.pi/2, z=float(zat([m])[1][0]), test=False, tint=0); i = j
# ---- start line, bridges, boards for the drivers
zr = lambda s: float(zat([pt(s, 0)])[1][0])
put('startgantry', *pt(0, 0), yw(0, 1, 'face'), z=float(min(zat([pt(0, 9.1), pt(0, -9.1)])[0])), test=False, solid=False); [occupy(Polygon(circle(*pt(0, d), 1.1))) for d in (9.1, -9.1)] if 0 else [occupy(Point(*pt(0, d)).buffer(1.1)) for d in (9.1, -9.1)]
for s in (640, 1712):
    if all(roof(pt(s+o, d)) > 20 for d in (-9, 0, 9) for o in (-1, 1)): put('timing_bridge', *pt(s, 0), yw(s, 1, 'face'), z=float(min(zat([pt(s, 9.4), pt(s, -9.4)])[0])), test=False, solid=False); [occupy(Point(*pt(s, d)).buffer(1.1)) for d in (9.4, -9.4)]
    else: print('bridge under a deck', s)
APEX = [548, 991, 1250, 1442, 1674, 2165]; LEFT = [1, 1, -1, 1, 1, 1]
def on_wall(n, s, sd, up, x=0., turn=0.): zb = ZB[sd]; p = pt(s, sd*(at(line[sd], s)-x)); return put(n, *p, yw(s, sd)+turn, z=at(zb, s)+up, test=False, solid=False)
ZB = {sd: base(sd, line[sd]) for sd in (1, -1)}
for k, (a, l) in enumerate(zip(APEX, LEFT)):
    if k not in (2,): on_wall(f'corner_{k+1}', a-58 if k else a-60, -l, 3.52, x=.02, turn=-l*-.35)
    for d in (150, 100, 50):
        if k in (2,) or (k in (3,) and d == 150): continue
        on_wall(f'dist_{d}', a-28-d, -l, 1.03, x=-.12, turn=l*.5)
for i, (s, sd, c) in enumerate([(300, 1, 'green'), (500, -1, 'yellow'), (700, 1, 'green'), (930, -1, 'green'), (1290, 1, 'off'), (1405, -1, 'green'), (1600, -1, 'green'), (1770, -1, 'yellow'), (1905, -1, 'green'), (2095, -1, 'green'), (2240, 1, 'off'), (120, -1, 'green')]): on_wall('light_'+c, s, sd, 2.45, x=0., turn=-sd*.6)
for g in range(16): sd = 1 if g % 2 == 0 else -1; on_wall(f'grid_{g+1}', N-10.-8*g, sd, 1.03, x=-.13, turn=-sd*.95)       # numbers of the starting places
json.dump(dict(gates=dict(L=gL, R=gR), pit=dict(entry=[PIT0, PW0], exit=[PW1, PIT1], wall=[PW0, PW1], lane_outer=[round(float(v), 2) for v in pitd[PIT0:PIT1+1]], lane_outer_from=PIT0, garages=[[round(float(g[0]), 2), k, round(float(g[1]), 2)] for (s, k), g in zip(GAR, GT)])), open(PR_+'/pitlane.json', 'w'))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'place2.py')).read())
json.dump(R, open(PR_+'/.placed.json', 'w')); os.replace(PR_+'/.placed.json', PR_+'/placed.json'); print(sum(map(len, R.values())), 'placed,', len(R), 'kinds; refused', dict(LOG))
