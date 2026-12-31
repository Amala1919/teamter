# second half of place.py: masts, stands, vehicles, then lamps, trees and street furniture where room is left
behind = lambda s, sd: at(line[sd], s)+.62
zone = lambda s: 'chuo' if s < 560 or s >= 2150 else 'kaji' if s < 1000 else 'lane' if s < 1245 else 'maru' if s < 1446 else 'naka' if s < 1662 else 'harumi' if s < 1920 else 'pit'
# ---- grandstands (runs of 6 m modules)
STANDS = [(-1, 530, 582, 'stand_red'), (-1, 2146, 2190, 'stand_blue'), (1, 804, 838, 'stand_grey'), (-1, 803, 824, 'stand_grey'), (-1, 1843, 1888, 'stand_blue'), (1, 1801, 1826, 'stand_red'), (1, 1868, 1890, 'stand_blue'), (-1, 1741, 1757, 'stand_red'), (-1, 974, 994, 'stand_grey')]
for sd, a, b, nm in STANDS:
    P, s = dense(sd, a, b, line[sd]+1.75); i = 0; done = []
    while True:
        e = np.hypot(*(P[i+1:]-P[i]).T); k = np.nonzero(e >= 6.02)[0]
        if not len(k): break
        j = i+1+k[0]; u = unit2(P[j]-P[i]); m = (P[i]+P[j])/2; yaw = np.arctan2(u[1], u[0])-sd*np.pi/2
        if put(nm, *m, yaw, m=-.06): done.append((m, yaw, R[nm][-1][2])); i = j
        else: i += 4; done.append(None)
    done = [q for q in done if q] if all(done) else done; g = [None]+done+[None]
    for a_, b_ in zip(g[:-1], g[1:]):
        for q, o, t in ((a_, 1, b_), (b_, -1, a_)):
            if q and not t: m, yaw, z = q; o2 = o if sd > 0 else -o; side = np.array([-np.sin(yaw), np.cos(yaw)])*3.0*o2; put('stand_end_l' if o2 > 0 else 'stand_end_r', *(m+side), yaw, z=z, m=-.1, test=False)
    print('stand', nm, sd, a, sum(q is not None for q in done), 'modules')
for nm in ('stand_red', 'stand_blue', 'stand_grey'):       # keep the walkway in front of the stands free
    for x, y, z, yaw, *_ in R.get(nm, []): u = np.array([np.cos(yaw), np.sin(yaw)]); v = np.array([-u[1], u[0]]); occupy(Polygon([np.array([x, y])+u*a+v*b for a, b in ((0, -3), (1.05, -3), (1.05, 3), (0, 3))]))
# ---- pit surroundings
near('podium', 1969, 1, at(pitd, 1969)+2.4, 27, ds=8); near('timing_tower', 1959, 1, at(pitd, 1959)+1.6, 24, ds=8); near('hospitality', 1946, 1, at(pitd, 1946)+8, 42, ds=10); near('hospitality', 541, -1, 31, 44, ds=8); near('hospitality', 2164, -1, 27, 48, ds=12)
# ---- big screens, masts, cameras
near('screen_a', 1667, -1, behind(1667, -1)+1.4, 30, 'face', ds=8, turn=-.45); near('screen_b', 103, 1, behind(103, 1)+2, 24, 'track', ds=5, turn=.5); near('screen_b', 2278, -1, behind(2278, -1)+2, 24, 'track', ds=5, turn=-.5); near('screen_a', 560, -1, 14, 30, ds=10); near('screen_a', 2142, -1, 10, 26, ds=8); near('screen_b', 1000, -1, 14, 34, ds=10); near('screenwall_bridge_b', 1441, -1, behind(1441, -1)+4, 30, ds=5); near('screenwall_board_suzuran', 1450, -1, behind(1450, -1)+4, 30, ds=5)
for s, sd in [(520, 1), (566, 1), (585, -1), (985, 1), (1003, -1), (1262, -1), (1455, 1), (1690, 1), (1650, -1), (1828, -1), (1930, 1), (2032, 1), (2076, 1), (2140, 1), (2196, -1), (2180, 1), (2300, -1), (440, 1), (240, 1), (700, -1), (850, 1)]: near('flood_mast', s, sd, behind(s, sd)+1.3, behind(s, sd)+9, ds=16)
for s, sd, n in [(527, -1, 'tv_tower'), (1009, 1, 'tv_tower'), (1457, -1, 'tv_tower'), (1693, -1, 'tv_crane'), (2193, -1, 'tv_tower'), (572, 1, 'tv_crane'), (2140, 1, 'tv_crane'), (30, -1, 'tv_tower'), (1785, 1, 'tv_tower'), (845, -1, 'tv_crane'), (357, 1, 'tv_tower'), (1966, 1, 'tv_crane')]: near(n, s, sd, behind(s, sd)+1.2, behind(s, sd)+9, ds=14)
MP = [(130, 1), (372, -1), (512, 1), (590, 1), (760, 1), (925, -1), (1018, 1), (1268, -1), (1425, 1), (1540, -1), (1705, 1), (1900, -1), (2130, -1), (2262, 1)]
for i, (s, sd) in enumerate(MP):
    q = near('marshal_post', s, sd, behind(s, sd)+.85, behind(s, sd)+1.3, ds=34)
    if q and i < 12: on_wall(f'marshal_no_{i+1}', q[0], sd, 1.03, x=-.30)
# ---- vehicles and equipment on the closed lanes
for s, sd, k in [(700, -1, 1), (714, -1, 2), (742, -1, 3), (756, -1, 4), (694, 1, 5), (726, 1, 6), (880, -1, 2), (892, -1, 5), (886, 1, 4), (900, 1, 1), (868, 1, 6), (1835, 1, 3), (1850, 1, 6), (1788, -1, 1), (1802, -1, 4), (1700, -1, 2), (1740, 1, 5)]: near(f'truck_{k}', s, sd, behind(s, sd)+1.7, behind(s, sd)+3.6, 'with', ds=7)
for s, sd, n in [(655, 1, 'van_race'), (628, -1, 'van_service'), (612, 1, 'van_grey'), (775, 1, 'van_race'), (860, -1, 'van_service'), (930, 1, 'van_race'), (968, 1, 'van_grey'), (1716, 1, 'van_race'), (1815, -1, 'van_service'), (1838, -1, 'van_grey'), (1898, 1, 'van_service'), (1905, -1, 'van_race'), (404, -1, 'van_service')]: near(n, s, sd, behind(s, sd)+1.3, behind(s, sd)+4.4, 'with', ds=8)
for s, sd, g in [(668, -1, 0), (780, -1, 1), (735, 1, 2), (915, 1, 0), (945, -1, 1), (1748, 1, 2), (1822, -1, 0), (1858, 1, 1), (1955, 1, 2), (590, -1, 1), (600, 1, 0)]:
    d = behind(s, sd)+.7; near('container_'+['blue', 'white', 'rust'][g], s, sd, d, d+3, ds=8); near('generator', s+5, sd, d, d+3.5, ds=7); near('flightcases', s-4, sd, d, d+3, ds=6, turn=.1); near('light_tower', s+9, sd, d+.5, d+4, ds=6)
for s in (612, 726, 905, 1746, 1870, 2024): 
    for sd in (1, -1): [put('cable_ramp', *pt(s, sd*(behind(s, sd)+.6+i*.9)), yw(s, sd)+np.pi/2) for i in range(3)]
# ---- side streets: water barriers, scaffold cloth, fences and vans behind the gates
k = 0
for sd in (1, -1):
    for a, b in SIDE[sd]:
        s, w = (a+b)/2, b-a+1
        if 1905 < s < 2150 and sd > 0 and not 1935 < s < 1960 and s < 0: continue
        if w < 4 or 995 < s < 1240: continue
        k += 1; d0 = max(at(kr[sd], s), behind(s, sd), at(pitd, s)+.5 if 1905 < s < 2150 and sd > 0 else 0)+(4.5 if w < 30 else 7)
        if w > 20:
            for i in range(int(w/1.55)): put('water_barrier', *pt(a+.8+i*1.55, sd*(d0+9)), yw(s, sd), tint=0 if i % 2 else 2)
            continue
        if k % 3 == 0: near(['screenwall_bridge_a', 'screenwall_board_ondori', 'screenwall_bridge_b', 'screenwall_board_suzuran'][k//3 % 4], s, sd, d0+3, d0+12, ds=2)
        else:
            for i in range(max(int(w/1.55)-1, 2)): put('water_barrier', *pt(s+(i-(max(int(w/1.55)-1, 2)-1)/2)*1.55, sd*(d0+4)), yw(s, sd), tint=0)
        near('fold_sign', s+w/2-1, sd, d0+2.4, d0+4, ds=3); near('cone_bar', s-w/4, sd, d0+1.2, d0+2.4, ds=2); [put('cone', *pt(s+w/4+i*.9, sd*(d0+1.5+.3*i)), 0.) for i in range(3)]
        if k % 4 == 1: near(['van_grey', 'van_service'][k % 2], s, sd, d0+8, d0+16, 'out', ds=3)
# ---- street signs and signals at the crossings
NAME = [(100, 'ginza4', 400), (300, 'ginza1', 2308), (460, 'kyobashi', 700)]
def crossname(s): return 'signal_'+('ginza4' if s > 2140 else 'ginza1' if 200 < s < 400 else 'chuo' if s < 200 else 'kyobashi' if s < 760 else 'kajibashi' if s < 1010 else 'hibiya' if 1640 < s < 1760 else 'nakadori' if s < 1640 else 'yurakucho' if s < 1850 else 'sukiyabashi' if s < 2010 else 'harumi')
for sd in (1, -1):
    for a, b in SIDE[sd]:
        if b-a < 5: continue
        for s, m in ((a-3.5, 'with'), (b+3.5, 'face')):
            if 1003 < s < 1238: continue
            d = max(at(kr[sd], s)+.75, behind(s, sd)+.45, at(pitd, s)+.8 if 1905 < s < 2150 and sd > 0 else 0)
            # the arm reaches towards the road: local +y must point to the track
            face = 'with' if sd < 0 else 'face'
            if (face == m) or (b-a > 9): near(crossname(s % N), s, sd, d, d+1.5, face, ds=3)
            near('signal_ped', s+(1.6 if m == 'face' else -1.6), sd, d, d+1.5, 'with' if m == 'face' else 'face', ds=2.5)
for s, sd, n in [(470, 1, 'sign_dir_chuo'), (598, -1, 'sign_dir_kajibashi'), (770, 1, 'sign_dir_wide'), (880, -1, 'sign_dir_expressway'), (1712, -1, 'sign_dir_hibiya'), (1912, -1, 'sign_dir_harumi'), (395, 1, 'sign_dir_expressway'), (2000, -1, 'sign_dir_chuo'), (2240, 1, 'sign_dir_chuo')]: f_ = 'with' if sd < 0 else 'face'; near(n, s, sd, max(at(kr[sd], s)+.7, behind(s, sd)+.5), max(at(kr[sd], s), behind(s, sd))+2, f_, ds=12)
# ---- street lamps
def strip(s, sd): return max(at(kr[sd], s)+.55, behind(s, sd)+.42)
FL = ['kurogane', 'hinode', 'kizami', 'suzuran', 'amatsu', 'kumonet', 'tsukishiro', 'mitsutsuji']; nb = 0
SP = dict(chuo=('lamp_ginza', 26), kaji=('lamp_road', 33), lane=('lamp_maru', 24), maru=('lamp_maru', 25), naka=('lamp_maru', 25), harumi=('lamp_road', 33), pit=('lamp_ginza', 26)); LAMPS = []
for sd in (1, -1):
    s = 13. if sd > 0 else 26.
    while s < N:
        nm, st = SP[zone(s)]
        if zone(s) == 'pit' and sd > 0: s += 10; continue
        q = None
        if not (zone(s) == 'lane' and sd < 0):
            d = strip(s, sd); q = near(nm, s, sd, d, d+1.2, 'track', ds=5)
            if q:
                x, y, z, yaw, *_ = R[nm][-1]; LAMPS.append((q[0], sd))
                if nm == 'lamp_ginza' and len(LAMPS) % 2 == 0: R.setdefault('banner_'+FL[nb % 8], []).append([x, y, z, yaw+(0 if sd > 0 else 0), 1., 0]); nb += 1
        s += st
# ---- trees
TR = dict(chuo=('katsura', 9.), kaji=('ginkgo', 8.5), lane=None, maru=('zelkova', 9.), naka=('zelkova_lit', 8.2), harumi=('ginkgo', 8.5), pit=('ginkgo', 9.)); nt = 0; TREES = []
for sd in (1, -1):
    s = 3.
    while s < N:
        z_ = zone(s); q = TR[z_]
        if not q or (z_ == 'pit' and sd > 0 and s < 2150): s += 8; continue
        d = max(at(kr[sd], s)+.95, behind(s, sd)+(1.3 if z_ != 'naka' else 1.05)); room = min(at(fr[sd], s+o) for o in (-2, 0, 2))-d; 
        if room > (2.0 if z_ == 'naka' else 2.6) and not any(abs((s-l+N/2) % N-N/2) < 2.6 and sd == q_ for l, q_ in LAMPS) and not (z_ == 'chuo' and (s > 2170 or s < 60) and int(s/9) % 2):
            sc = float(np.clip(room/2.7, .74, 1.0))*rs.uniform(.92, 1.04); nm = f'{q[0]}_{nt % 3+1}'
            if put(nm, *pt(s, sd*d), rs.uniform(-3.1, 3.1), sc=sc, tint=int(rs.integers(5)) if q[0] != 'zelkova_lit' else 0):
                x, y, z, *_ = R[nm][-1]; TREES.append((s, sd, d, q[0])); nt += 1; put('treegrate', x, y, float(C.yaw(s)), z=z+.002, test=False, solid=False)
                if q[0] == 'ginkgo' and nt % 4 == 0: put('treesupport', x, y, yw(s, sd), z=z, test=False, solid=False)
        s += q[1]
# leaves on the ground at the kerb, thicker near ginkgos
for s, sd, d, kind in TREES:
    kb = at(kr[sd], s); inside = kb < at(br[sd], s)+.75
    dd = kb-.10 if not inside else behind(s, sd)+.15
    for i in range(2 if kind == 'ginkgo' else 1):
        if kind == 'katsura' and rs.random() < .35: continue
        q = s+rs.uniform(-3.4, 3.4); n = ('litter_ginkgo' if i == 0 else 'litter_ginkgo2') if kind == 'ginkgo' else 'litter_brown'; p = pt(q, sd*dd); mode = 'track' if not inside else 'out'
        put(n, *p, yw(q, sd, mode), z=float(zat([pt(q, sd*(dd-(.25 if not inside else -.25)))])[0][0]), test=False, solid=False, tint=int(rs.integers(3)))
RING = np.c_[np.cos(np.arange(8)*np.pi/4), np.sin(np.arange(8)*np.pi/4)]*1.1
for k, (s, sd, d, kind) in enumerate(TREES):      # thinly around the trees, thicker towards the walls' side
    for j in range(2 if kind == 'ginkgo' or k % 3 else 1):
        q = s+rs.uniform(-1.6, 1.6)+(j*3.4*rs.choice([-1, 1])); e = min(d+rs.uniform(.5, 2.4), at(fr[sd], q)-1.9); p = pt(q, sd*e); r_ = Point(p).buffer(1.75)
        if any(BL[i].intersects(r_) for i in BT.query(r_)) or DRIVE.intersects(r_) or TRACK.intersects(r_): continue
        put('leaves_ginkgo' if kind == 'ginkgo' else ('leaves_brown_a' if rs.random() < .6 else 'leaves_brown_b'), *p, rs.uniform(-3.1, 3.1), z=float(zat([p])[0][0]+np.clip((zat(p+RING)[0]-zat([p])[0][0]).max()*.6, 0, .02)), test=False, solid=False, tint=int(rs.integers(3)))
# ---- furniture of the pavement strip
def fill(names, step, off, zones, modes='track', extra=0., ds=2.5, seed=0, span=1.0):
    n = 0; r = np.random.default_rng(seed)
    for sd in (1, -1):
        s = off+(step/2 if sd < 0 else 0)
        while s < N:
            z_ = zone(s); nm = names[n % len(names)]
            if z_ in zones and not (z_ == 'pit' and sd > 0) and not sdw[sd][int(s) % N] and at(fr[sd], s)-strip(s, sd) > 2.2:
                w = foot(nm); d = max(at(kr[sd], s)+.25, behind(s, sd)+.12)+extra+(w[2] if modes == 'track' else -w[0]); n += near(nm, s, sd, d, d+span, modes, ds=ds) is not None
            s += step*r.uniform(.8, 1.2)
W = ('chuo', 'kaji', 'maru', 'naka', 'harumi', 'pit')
fill(['dist_box'], 58, 20, W, 'out', seed=1); fill(['hedge', 'planter'], 19, 7.5, ('chuo',), 'track', seed=2); fill(['hedge'], 12, 5, ('kaji', 'harumi'), 'track', seed=3); fill(['planter', 'bench_granite', 'planter'], 17, 6, ('maru', 'naka'), 'track', seed=4)
fill(['bench_iron', 'bench_granite'], 44, 32, ('chuo', 'pit', 'harumi'), 'out', seed=5); fill(['bin_pair', 'bikes_a', 'post_box', 'bikes_b', 'phone_booth'], 86, 44, W, 'track', extra=.1, seed=6, ds=6); fill(['hydrant'], 120, 66, W, 'track', seed=7)
fill(['sign_a', 'sign_b', 'sign_g', 'sign_c', 'sign_e', 'sign_h', 'sign_d', 'sign_i'], 47, 15, W, 'track', seed=8); fill(['crates', 'umbrella_stand'], 210, 120, ('chuo', 'pit', 'kaji'), 'track', extra=.2, seed=9)
for s, sd in [(620, -1), (745, 1), (1815, 1), (1886, -1)]: near('bus_shelter', s, sd, at(kr[sd], s)+.95, at(kr[sd], s)+1.6, 'track', ds=14)
for s, sd in [(2205, 1), (2212, -1), (585, 1), (1700, 1), (2050, -1), (1905, 1), (150, 1), (290, -1)]: near('subway', s, sd, at(TD[sd], s)+1.45, at(TD[sd], s)+4, 'out', ds=30); 
for s, sd in [(420, 1), (820, -1), (1840, -1), (865, 1)]: near('vent', s, sd, at(kr[sd], s)+1.0, at(kr[sd], s)+4, 'track', ds=14)
# rails along the wide roads, chain bollards in Marunouchi
for sd in (1, -1):
    for a, b, st, nm in [(575, 975, 3.0, 'rail_pipe'), (1690, 1922, 3.0, 'rail_pipe'), (2150, 2170, 3., 'rail_pipe')]:
        s = float(a)
        while s < b:
            if at(kr[sd], s)-behind(s, sd) > .4 and not sdw[sd][int(s) % N] and not sdw[sd][int(s+3) % N] and int(s/27) % 4: p0, p1 = pt(s, sd*(at(kr[sd], s)+.28)), pt(s+st, sd*(at(kr[sd], s+st)+.28)); u = unit2(p1-p0); put(nm, *((p0+p1)/2), np.arctan2(u[1], u[0])-sd*np.pi/2, m=-.03)
            s += st
for sd in (1, -1):
    for s in np.arange(1262, 1430, 5.2): put('rail_chain', *pt(s, sd*(behind(s, sd)+.35)), yw(s, sd))
# drink machines with their backs to a wall, near the end of a front
nv = 0; last = {1: -99, -1: -99}
for f in sorted(fronts(), key=lambda f: f['s']):
    sd = 1 if f['side'] == 'L' else -1; s = f['s']
    if f['len'] < 6 or f['dist'] > 24 or s-last[sd] < 105 or zone(s) in ('lane',) or (zone(s) == 'pit' and sd > 0): continue
    p0, p1, n = np.array(f['p0']), np.array(f['p1']), np.array(f['n']); u = unit2(p1-p0)
    VN = ['vending_a', 'vending_b', 'vending_c']; done = False
    for t in sorted(np.arange(.7, f['len']-1.8, .4), key=lambda t: min(t, f['len']-t)):      # near an end of the front, not before a door
        for o in (.56, .66, .78):
            if door_near(*(p0+u*(t+.5)+n*.1), 1.25): break
            if put(VN[nv % 3], *(p0+u*t+n*o), np.arctan2(n[1], n[0]), bld=.05): put(VN[(nv+1) % 3], *(p0+u*(t+1.08)+n*o), np.arctan2(n[1], n[0]), bld=.05); nv += 1; last[sd] = s; done = True; break
        if done: break
# covers and gullies on the road
for i in range(170):
    s = rs.uniform(0, N); sd = 1 if i % 2 else -1; kb = at(kr[sd], s); hw = at(C.hwL, s)
    if i % 3: d = rs.uniform(.6, max(hw-.8, 1.)); nm = 'manhole_'+'abc'[i % 7 % 3]
    else: d = kb-.42; nm = 'drain'
    if any(abs(s-g) < 4 for g in (0, N)) or (nm == 'drain' and hw-1.2 < d < hw+1.6): continue
    p = pt(s, sd*d); put(nm, *p, float(C.yaw(s)), z=float(zat([p])[1][0])+.004, test=False, solid=False)

# ---- small things of the working crew
def soft(n, s, sd, d, mode='track', turn=0., m=.0):      # lies flat: only where nothing stands, blocks nothing
    p = rect(n, *pt(s, sd*d), yw(s, sd, mode)+turn, 1., m)
    if clash(p) or PITP.intersects(p) or TRACK.intersects(p) or any(BL[i].intersects(p) for i in BT.query(p)) or any(PR[i].intersects(p) for i in PT.query(p)): return False
    q = zat([pt(s-1.9, sd*d), pt(s, sd*d), pt(s+1.9, sd*d)])[0]
    if np.ptp(q) > .06: return False
    return put(n, *pt(s, sd*d), yw(s, sd, mode)+turn, z=float(q.max()), test=False, solid=False)
for sd in (1, -1):
    s = 4.
    while s < N:
        if (int(s/90)+(sd > 0)) % 3 and not (zone(s) == 'lane' and sd < 0) and np.abs(np.diff([at(line[sd], s+o) for o in (-3, 0, 3)])).max() < .12: soft('cables_a' if int(s/4) % 5 else 'cables_b', s, sd, behind(s, sd)+.28, turn=0.)
        s += 4.
CREW = [('sweep_kit', [(s+3.2, sd) for s, sd in MP[::2]], 'out'), ('pallet_panels', [(672, -1), (738, 1), (918, 1), (1752, 1), (1826, -1), (1862, 1), (2134, 1), (566, 1), (1258, -1)], 'track'), ('sandbags', [(522, 1), (640, -1), (706, 1), (786, -1), (846, 1), (1020, 1), (1452, 1), (1700, 1), (1836, 1), (1933, 1), (2180, 1), (2290, -1), (110, 1), (450, -1)], 'track')]
for n, L, mode in CREW:
    for s, sd in L: near(n, s, sd, behind(s, sd)+.75, behind(s, sd)+3.5, mode, ds=9, turn=rs.uniform(-.15, .15))
FE = ['kurogane', 'hinode', 'kizami', 'suzuran', 'amatsu', 'tomaru']; k = 0
for sd in (1, -1):
    for a, b in SIDE[sd]:
        s, w = (a+b)/2, b-a+1
        if w < 6 or 995 < s < 1240 or (sd > 0 and 1905 < s < 2150): continue
        k += 1; d0 = max(at(kr[sd], s), behind(s, sd)); wk = min(w, 14)
        for o in (-wk/2+1.2, wk/2-1.2): near('feather_'+FE[(k+(o > 0)*(k % 2)) % 6], s+o, sd, d0+1.4, d0+3.4, 'face' if o < 0 else 'with', ds=1.5)
        if k % 3 == 0: near('stall', s-w/4, sd, d0+3.4, d0+9, 'out', ds=3)
        if k % 4 == 2: q = near('toilet_cabin', s+w/3, sd, d0+4.5, d0+13, 'out', ds=2); q and near('toilet_cabin', q[0]-1.25, sd, q[1], q[1]+.5, 'out', ds=1.)
for s, sd in [(586, -1), (2196, -1), (843, 1), (1893, -1), (1796, 1), (1700, 1), (1012, -1)]: near('stall', s, sd, at(kr[sd], s)+.4, at(kr[sd], s)+7, 'out', ds=16)
for s, sd in [(528, -1), (588, -1), (842, 1), (798, -1), (1838, -1), (1892, -1), (1892, 1), (2142, -1), (2194, -1)]: near('feather_'+FE[(k := k+1) % 6], s, sd, behind(s, sd)+.7, behind(s, sd)+3, 'with', ds=6)
# bags of the shops, close to a wall
nb = 0; last = {1: -99, -1: -40}
for f in sorted(fronts(), key=lambda f: f['s']):
    sd = 1 if f['side'] == 'L' else -1; s = f['s']
    if f['len'] < 7 or f['dist'] > 24 or s-last[sd] < 230 or zone(s) == 'lane' or (zone(s) == 'pit' and sd > 0): continue
    p0, p1, n = np.array(f['p0']), np.array(f['p1']), np.array(f['n']); u = unit2(p1-p0)
    for t in sorted(np.arange(1., f['len']-1., .4), key=lambda t: min(t, f['len']-t)):
        if not door_near(*(p0+u*t+n*.1), 1.7) and put('bag_pile', *(p0+u*t+n*.62), np.arctan2(n[1], n[0])): last[sd] = s; break
