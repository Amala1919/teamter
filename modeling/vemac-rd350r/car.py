"""The body with everything cut into it. P: {name: (Mesh, material)}, millimetres, front -Y, up +Z, +X = the car's left."""
import numpy as np, shapely
from shapely.geometry import box
from mesh import *
from shapes import *
import body as B
FY, RY = -1364., 1364.; TF, TR = 812.5, 850.; RF, RR = 340., 355.      # axles, half tracks, tyre radii
LOD = {'lv': 2, 'gaps': True}
P = {}
def add(n, m, mat): P[n] = (join([P[n][0], m]) if n in P else m, mat)
SIDE = lambda c, n: np.abs(n[:, 0]) > .2
TOP = lambda c, n: n[:, 2] > .15
FRONT = lambda c, n: n[:, 1] < -.1
REAR = lambda c, n: n[:, 1] > .1
def joint(m, l, v, s, closed=False, w=3.4):
    if not LOD['gaps']: return m
    m, g = gap(m, l, v, s, w=w, closed=closed); add('joints', g, 'black') if g is not None else None; return m
# outlines, +x half. side: (y, z)  top: (x, y)  front and rear: (x, z)
ARCH_F = shapely.union_all([scale(disc(-1345, 318, 368, 20), 1, 1), box(-1713, -50, -977, 318), rnd([(-1345,-60),(-1345,528),(-1040,528),(-960,540),(-800,552),(-800,-60)], 12)])
ARCH_R = shapely.union_all([scale(disc(1385, 342, 368, 20), 1.02, 1), box(1385-375, -50, 1385+375, 342)])
LAMP = "808,567 774,606 736,621 700,622 665,606 632,576 602,529 578,481 568,438 573,413 592,398 622,386 660,380 692,384 722,399 752,426 777,458 797,492 808,527"
GRILLE = "0,292* 200,293 350,297 459,301* 461,146* 330,150 174,158 0,161*"
SLOT = "-1712,286* -1772,271 -1806,252 -1833,212 -1862,166 -1888,140* -1908,122 -1898,112 -1868,116 -1836,146 -1812,196 -1784,236 -1740,266"
RAMP = "104,-1696* 240,-1718 398,-1768* 372,-1600 348,-1452* 215,-1420 96,-1410* 92,-1540"
WINDOW = "-748,685* -690,717 -595,806 -490,894 -405,962 -330,982 -200,985 -60,982 70,960 146,926* 128,878 98,838 45,794 -25,752 -110,726 -280,706 -450,694 -650,687"
SCREEN = [(0,-455),(150,-452),(300,-442),(375,-452),(408,-478),(455,-540),(507,-616),(552,-717),(590,-793),(612,-850),(650,-1000),(560,-1300),(0,-1400)]
STEP = "-1000,226* -860,224 -672,216 -344,243 -47,274 202,308 330,333* 392,330 404,290 384,244 318,190 209,141 89,109 -14,90* -43,30* -1000,30*"
def cowl():
    """nose, hood, front fenders"""
    m = B.surface(B.front(), LOD['lv']); m, _, w = opening(m, ARCH_F, 'side', lambda c, n: np.abs(c[:, 0]) > 600, 26); add('arch_f', w, 'paint')
    E = edges(m); E = E[(m.V[E].mean(1)[:, 1] > -1300) & (np.abs(m.V[E].mean(1)[:, 0]) > 600) & (m.V[E].mean(1)[:, 2] > 560)]; add('arch_f', wall(m, E[:, ::-1], 24), 'paint')      # rolled rear edge of the fender
    add('liner', m.take((np.abs(m.c()[:, 0]) > 560) & (m.c()[:, 1] > -1800)).move(-9).flip(), 'black')
    # headlamps: glass in the skin, and behind it a housing with a floor that stands nearly upright
    r_, I = split(m, both(smooth(LAMP)), 'front', FRONT); g = r_.take(I); y0 = g.V[:, 1].max(); d = y0+62+.1*(r_.V[:, 1]-y0)-r_.V[:, 1]; add('lamp_rims', wall(r_, rim(r_, I), 5), 'black'); add('lamp_floor', wall(r_, rim(r_, I), d, (0, 1, 0)), 'lampbase'); add('lamp_glass', g.move(-1.5), 'lens')
    f = Mesh(r_.V+np.c_[0*d, d, 0*d], r_.F, r_.N).take(I); add('lamp_floor', Mesh(f.V, f.F), 'lampbase'); lamps(g); m = r_.take(~I)
    m, g, w = opening(m, mid(smooth(GRILLE)), 'front', lambda c, n: FRONT(c, n) & (c[:, 2] < 326), 120, (0, 1, 0)); add('openings', w, 'black'); r, I = split(g, both([(335,100),(398,100),(398,340),(335,340)]), 'front'); add('grille_mesh', r.take(~I).shift((0, 62, 0)), 'mesh')
    for k in (1, -1): a = np.radians(np.linspace(-75, 75, 9)); f = lambda v: np.c_[k*(366+38*np.sin(a)), -2150-34*np.cos(a), 0*a+v]; g = grid(np.stack([f(140), f(304)])); add('grille_columns', g if g.N[len(a)//2][1] < 0 else g.flip(), 'white')      # ducts at both ends stand behind a rounded column
    for x, z, r, d, floor in ((617, 277, 42, 64, 'black'), (541, 390, 23, 46, 'black')):
        m, g, w = opening(m, both(disc(x, z, r)), 'front', FRONT, d, (0, 1, 0)); add('fog_walls' if r > 30 else 'openings', w, 'paint' if r > 30 else 'black'); add('openings', g.shift((0, d-4, 0)), floor)
        for k in (1, -1):
            o = g.V[g.V[:, 0]*k > 0].mean(0)
            if r > 30: add('fog_lamps', turn(lathe([(-40, 0), (-38, r*.55), (-30, r*.72), (-34, r*.8), (-64, r*.8)], 20), (0, -1, 0)).shift(o), 'chrome')
            else: add('cone', turn(ring(r), g.N[g.V[:, 0]*k > 0].mean(0)).shift(o), 'black'); add('cone', turn(outward(lathe([(-40, 0), (-40, 9), (-16, 7), (-13, 0)], 12)), (0, -1, 0)).shift(o), 'metal')
    m, g, w = opening(m, as_poly(smooth(SLOT)), 'side', lambda c, n: (np.abs(c[:, 0]) > 700) & (n[:, 2] < .4), 60); add('openings', w, 'black'); add('openings', g.move(-56), 'black')
    # hood outlets: the floor climbs from the lip at the front to the hood behind
    m, g, w = recess(m, both(smooth(RAMP)), 'top', TOP, lambda V: 46*np.clip((-1425-V[:, 1])/290, 0, 1)**1.1+.4); add('ramps', g, 'paint'); add('ramp_walls', w, 'paint')
    m, g, w = opening(m, rnd([(-74,-1684),(74,-1684),(0,-1866)], 5), 'top', TOP, 60, (0, 0, -1)); add('openings', w, 'black'); add('openings', g.shift((0, 0, -56)), 'black')
    add('body', m, 'paint')
def ring(r, h=5): return outward(lathe([(-3, r-1), (h, r+1), (h+1, r+6), (0, r+9), (-4, r+8), (-3, r-1)], 28))
def edges(m):
    """open edges of the mesh, directed as in their faces"""
    k = weld_ids(m.V, .02); F = m.F; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a, b = k[E[:, 0]], k[E[:, 1]]; n = k.max()+1; q = np.minimum(a, b)*n+np.maximum(a, b); u, i, c = np.unique(q, return_inverse=True, return_counts=True); return E[(c[i] == 1) & (a != b)]
def lamps(g):
    f = caster(g)
    for k in (1, -1):
        for x, z, r in ((682, 520, 60), (640, 432, 34)):
            a = np.linspace(0, 2*np.pi, 13)[:-1]; h = [f((k*x+(r+4)*np.cos(t), -4000, z+(r+4)*np.sin(t)), (0, 1, 0)) for t in a]; y = max(q[0][1] for q in h if q is not None); o = np.array([k*x, y+8+22, z])
            add('lamp_units', turn(lathe([(-14, 0), (-10, r*.4), (0, r*.62), (14, r*.86), (22, r), (18, r+4), (-60, r+4)], 26), (0, -1, 0)).shift(o), 'chrome'); add('lamp_bulbs', turn(outward(lathe([(-14, 0), (-10, r*.34), (6, r*.34), (15, r*.2), (17, 0)], 18)), (0, -1, 0)).shift(o), 'light')
def shell():
    """cabin, doors, rear fenders, deck, tail"""
    m = B.surface(B.main(), LOD['lv']); full = m; cast = caster(m); LOD['cast'] = cast
    # step under the door, side pod with its inlet
    m, _, w = opening(m, as_poly(smooth(STEP)), 'side', lambda c, n: np.abs(c[:, 0]) > 780, 34); add('pod_lips', w, 'paint')
    y = np.unique(np.r_[np.linspace(-876, 470, 26), 330]); zb = np.interp(y, [-876, -672, -344, -47, 202, 330, 470], [224, 216, 243, 274, 308, 333, 345]); S = []
    for v, z in zip(y, zb): x = cast((2000, max(v, -868), z), (-1, 0, 0))[0][0]; t = np.clip(v/380, 0, 1); t = t*t*(3-2*t); S.append([(x-6, v, z+3), (x-34, v, z-6), (x-92-26*t, v, z-36), (x-124-56*t, v, z-80), (x-132-70*t, v, 92)])
    g = grid(np.array(S), ang=50); add('step', g if g.N[len(g.N)//2][0] > 0 else g.flip(), 'paint'); P['step'] = (P['step'][0].both(), 'paint')
    add('openings', plate([(735, 52), (925, 52), (925, 372), (735, 372)], 'front', 455, 3).both(), 'black')
    m, _, w = opening(m, ARCH_R, 'side', lambda c, n: np.abs(c[:, 0]) > 640, 26); add('arch_r', w, 'paint')
    # glass
    x = np.array(SCREEN, float); m, g, w = opening(m, mid(x), 'top', lambda c, n: (n[:, 2] > .1) & (c[:, 1] < -300), 6); add('glass_seals', w, 'black')
    for nm, y0, k in (('band_blue', -586, 38), ('band_yellow', -674, 44)): u = np.linspace(-640, 640, 41); c = np.c_[u, y0+k*(u/480)**2]; g, I = split(g, np.r_[c, [(640, 0), (-640, 0)]], 'top'); add(nm, g.take(I).move(-3), 'paint'); g = g.take(~I)
    add('windshield', g.move(-3), 'glass')
    m, g, w = opening(m, as_poly(smooth(WINDOW)), 'side', SIDE, 7); add('glass_seals', w, 'black'); add('door_glass', g.move(-4), 'glass')
    for v, z, r in ((18, 915, 34), (-70, 802, 34)):       # round vents and slats in the door window
        for k in (1, -1):
            h = cast((k*2000, v, z), (-k, 0, 0))
            if h is not None: add('window_vents', turn(ring(r, 3), h[1]*np.sign(h[1][0])*k).shift(h[0]-h[1]*4), 'black')
    for v in (-122, -178):
        for k in (1, -1):
            q = [cast((k*2000, v-26+52*t, 806+126*t), (-k, 0, 0)) for t in np.linspace(0, 1, 6)]; c = [h[0]+h[1]*np.sign(h[1][0])*k*1 for h in q]; add('window_vents', tube(c, [4, 9, 9, 9, 9, 4], 8), 'black')
    # behind the door
    V8 = shapely.LineString([(293, 866), (330, 789)]).buffer(47, quad_segs=8); m, g, w = opening(m, V8, 'side', lambda c, n: SIDE(c, n) & (c[:, 1] > 150) & (np.abs(c[:, 0]) < 740), 5); add('vent_plates', w, 'black'); hole = [disc(293, 866, 31), disc(330, 789, 31)]
    for q in hole:
        g, I = split(g, q, 'side'); e = g.take(I); add('openings', wall(g, rim(g, I), 50), 'black'); add('openings', e.move(-46), 'black'); g = g.take(~I)
        for k in (1, -1): s = e.take(e.c()[:, 0]*k > 0); add('vent_rings', turn(ring(31, 4), s.N.mean(0)).shift(s.V.mean(0)), 'white')
    add('vent_plates', g.move(-4), 'black')
    for q, d, s in ((rnd([(446, 975), (474, 962), (645, 822), (612, 818), (560, 852)], 5), 34, lambda c, n: (np.abs(n[:, 0]) > .1) & (np.abs(c[:, 0]) < 700)), (disc(300, 505, 24), 30, SIDE), (rnd([(196, 748), (218, 748), (218, 778), (196, 778)], 4), 16, lambda c, n: SIDE(c, n) & (np.abs(c[:, 0]) < 760))):
        m, g, w = opening(m, q, 'side', s, d); add('openings', w, 'black'); add('openings', g.move(-d+2), 'black')
    for q in (rnd([(350, 312), (384, 456), (308, 450)], 5),): m, g, w = recess(m, both(q), 'top', TOP, lambda V: 42*np.clip((V[:, 1]-312)/150, 0, 1)+.4); add('openings', w, 'black'); add('openings', g, 'black')
    # intake in the valley between cabin and rear fender
    m, g, w = opening(m, both(rnd([(772, 292), (690, 392), (668, 470), (690, 556), (806, 574), (826, 470)], 16)), 'top', TOP, 96); add('intake_walls', w, 'black'); add('grille_mesh', g.move(-52), 'mesh'); add('openings', g.move(-92), 'black')
    # door handle: an oval dish with a flap
    m, g, w = opening(m, scale(disc(18, 515, 30, 8), 1.75, 1), 'side', SIDE, 14); add('openings', w, 'black'); r, I = split(g, box(-60, 512, 100, 560), 'side'); add('door_handles', r.take(I).move(-3), 'paint'); add('openings', r.take(~I).move(-13), 'black')
    # tail: slot, lamps, tunnel
    m, g, w = opening(m, rnd(box(-476, 575, 476, 688), 18), 'rear', REAR, 60, (0, -1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, -52, 0)), 'mesh')
    for x_, z in ((615, 634), (757, 632)):
        m, g, w = opening(m, both(disc(x_, z, 50)), 'rear', REAR, 10, (0, -1, 0)); add('lamp_rims', w, 'black'); r, I = split(g, both(disc(x_, z, 45)), 'rear'); add('lamp_rims', r.take(~I).shift((0, -8, 0)), 'black'); add('tail_lamps', r.take(I).shift((0, -4, 0)), 'redlens')
    m, g, w = opening(m, rnd(mid(np.array([(0, 100), (628, 100), (628, 415), (600, 436), (0, 436)], float)), 20), 'rear', lambda c, n: REAR(c, n) & (c[:, 2] < 460), 34, (0, -1, 0)); add('openings', w, 'black')
    # joints
    for l, v, s in ((line("178,956 196,880 212,770 220,680 219,590 180,476 112,395 -8,320 -100,280"), 'side', lambda c, n: SIDE(c, n) & (np.abs(c[:, 0]) > 520)), (line("1072,452 876,518 690,592 646,650"), 'side', lambda c, n: SIDE(c, n) & (np.abs(c[:, 0]) > 780)), (line("0,344 150,338 330,306 434,292 498,288"), 'top', TOP), (line("0,344 -150,338 -330,306 -434,292 -498,288"), 'top', TOP), (line("640,2148 612,1700 604,1300 618,1000 650,800 690,640"), 'top', TOP), (line("-640,2148 -612,1700 -604,1300 -618,1000 -650,800 -690,640"), 'top', TOP)): m = joint(m, l, v, s)
    # front faces of the doors, behind the front wheels
    E = edges(full); a = full.V[E]; f = E[(a[:, :, 1].max(1) < -820) & (np.abs(a[:, :, 0]).min(1) > 640)]; o = full.V[f]; ax = np.abs(o[..., 0]); s = np.sign(o[..., 0].mean(1)); tgt = np.stack([s[:, None]*np.minimum(ax, 545), o[..., 1]-1, o[..., 2]], -1); V = np.concatenate([o[:, 0], o[:, 1], tgt[:, 1], tgt[:, 0]]); n = len(f); i = np.arange(n); g = Mesh(V, np.r_[np.c_[i, i+n, i+2*n], np.c_[i, i+2*n, i+3*n]]); g = g if g.fn()[:, 1].mean() < 0 else Mesh(g.V, g.F[:, ::-1]); g = sharp(g, 30); add('door_fronts', g, 'paint')
    add('shell', m, 'paint'); LOD['full'] = full
