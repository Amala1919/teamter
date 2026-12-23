"""What is bolted to the body: aero, wheels, brakes, cockpit. build(lod) returns the whole car."""
import numpy as np
from car import *
import car as C
def aero():
    # splitter under the lip, floor, sill boxes
    q = [(0,-2440),(300,-2432),(560,-2394),(740,-2322),(880,-2212),(958,-2080),(984,-1930),(988,-1735),(0,-1735)]; add('splitter', plate(mid(np.array(q, float)), 'top', 40, 14, 4), 'carbon')
    f = [(0,-1740),(800,-1740),(800,-1725),(545,-1725),(545,-980),(935,-880),(960,-300),(985,300),(985,985),(545,1000),(545,1745),(640,1760),(0,1760)]; add('floor', plate(mid(np.array(f, float)), 'top', 42, 8), 'black')
    y = [-868, -500, -100, 60, 470]; x = [936, 948, 958, 962, 975]; S = [[(790, v, 48), (w, v, 48), (w+2, v, 92), (w-16, v, 101), (790, v, 106)] for v, w in zip(y, x)]; add('sills', loft(S, ang=30).both(), 'paint')
    g = [[(w, v, 60), (w+6, v, 60), (w+4, v, h), (w-2, v, h)] for v, w, h in ((-862, 938, 214), (-760, 962, 218), (-640, 964, 226), (-560, 950, 232), (-460, 952, 214))]; add('side_plates', loft(g, ang=20).both(), 'metal')
    CO = caster(P['body'][0])
    # wheel houses: from the edge of each arch inward
    for y0, z0, r, n, ar in ((FY+19, 318, 376, 'arch_f', ARCH_F), (RY+21, 342, 378, 'arch_r', ARCH_R)):
        t = np.radians(np.linspace(-46, 222, 30)); c = np.c_[y0+r*np.cos(t), np.maximum(z0+r*np.sin(t), 50)]
        if n == 'arch_f': c = c[np.degrees(t) > 62]; c = np.r_[[(-866, 640), (-1000, 662)], c]       # behind the front wheel the fender is open, so the lining runs on to the door
        L = P[n][0].V; L = L[(L[:, 0] > 0)]; o = []
        for a, b in c: k = np.argsort(np.hypot(L[:, 1]-a, L[:, 2]-b))[:10]; o.append(L[k[L[k, 0].argmin()]]+[3, 0, 0])
        i = np.c_[0*c[:, :1]+545, c]; low = CO if n == 'arch_f' else C.LOD['cast']
        for q in i:
            h = low((545, q[1], 3000), (0, 0, -1)); q[2] = min(q[2], h[0][2]-14) if h is not None else q[2]       # stay under the skin
        c = i[:, 1:]; g = grid(np.stack([o, i])); m = len(c)//2; g = g if (g.N[m]@np.r_[0, y0-c[m, 0], z0-c[m, 1]]) > 0 else g.flip(); add('wheel_houses', g.both(), 'black'); w = np.r_[c, [(-866, 50)]] if n == 'arch_f' else c; add('wheel_houses', plate(w, 'side', 541, 4).both(), 'black')
    # tunnel at the back: gearbox, floor that climbs, side plates, fins
    add('openings', plate(box(-640, 50, 640, 560), 'rear', 1750, 4), 'black'); add('openings', plate([(1740, 440), (2050, 440), (2050, 444), (1740, 444)], 'side', -640, 1280), 'black')
    add('gearbox', loft([[(x*k, v, 262+z*k) for x, z in rrect(300, 230, 40)] for v, k in ((1748, 1), (1900, .92), (1960, .6), (1975, .5))]), 'interior'); add('gearbox', turn(outward(lathe([(0, 0), (0, 46), (24, 42), (30, 0)], 20)), (0, 1, 0)).shift((0, 1972, 262)), 'metal')
    for k in (1, -1): add('tail_pipes', turn(lathe([(-200, 50), (0, 50), (2, 47), (0, 44), (-120, 42), (-120, 0)], 26), (0, 1, 0)).shift((k*250, 2080, 372)), 'metal')
    r = [(1745, 42), (1880, 62), (2010, 118), (2120, 186), (2165, 224), (2165, 234), (2110, 196), (2000, 130), (1880, 74), (1745, 54)]; add('diffuser', plate(r, 'side', -640, 1280), 'carbon')
    s = [(1745, 42), (1900, 46), (2080, 92), (2150, 150), (2165, 236), (2146, 296), (2084, 330), (2044, 352), (2044, 436), (1745, 436)]; add('diffuser', join([plate(s, 'side', k*622-3, 6) for k in (1, -1)]), 'carbon')
    fin = [(1790, 44), (1960, 52), (2100, 110), (2165, 224), (2110, 186), (2000, 122), (1880, 66)]; add('diffuser', join([plate(fin, 'side', k*x-3, 6) for x in (150, 400) for k in (1, -1)]), 'carbon')
    # rear plate, rain light, tow strap at the front lip
    add('plate', plate([(-525, 336), (-325, 336), (-325, 516), (-525, 516)], 'rear', 2090, 4), 'paint'); add('rain_light', plate([(-46, 442), (46, 442), (46, 470), (-46, 470)], 'rear', 2070, 18, 3), 'redlens')
    add('tow_strap', loft([[(x, v-14, z), (x, v+14, z), (x, v+14, z+5), (x, v-14, z+5)] for x, v, z in ((318, -2256, 118), (330, -2286, 124), (400, -2272, 122), (412, -2240, 118))]), 'red')
def wing():
    X = np.array([-874, -600, -300, 0, 300, 600, 874]); a = np.radians(8.5); f = foil(372, .115, .07); S = [np.c_[0*f[:, 0]+x, 1794+f[:, 0]*np.cos(a)-f[:, 1]*np.sin(a), 966+f[:, 0]*np.sin(a)+f[:, 1]*np.cos(a)] for x in X]; add('wing', loft(S, ang=30), 'silver')
    add('wing', plate([(-874, 1018), (874, 1018), (874, 1036), (-874, 1036)], 'rear', 2156, 4), 'silver')
    e = rnd([(1782, 1030), (2174, 1030), (2162, 836), (2062, 830), (1928, 880), (1786, 956)], 14); add('wing_ends', join([plate(e, 'side', k*878-4, 8, 1.5) for k in (1, -1)]), 'white')
    for k in (1, -1):
        for v, z in ((1850, 1000), (1900, 1000), (2110, 1012)): add('wing_bolts', turn(outward(lathe([(0, 0), (0, 9), (4, 8), (5, 0)], 10)), (k, 0, 0)).shift((k*882, v, z)), 'black')
    s = smooth("1880,952* 2120,984* 2106,930 2068,850 2056,740* 1752,740* 1764,800 1830,870"); add('wing_stays', join([plate(s, 'side', k*318-5, 10, 2) for k in (1, -1)]), 'silver')
    cast = C.LOD['cast']
    for k in (1, -1): h = cast((k*318, 1900, 3000), (0, 0, -1))[0]; add('wing_stays', plate(rrect(46, 330, 18)+[k*318, 1905], 'top', h[2]-14, 20, 3), 'silver')
def small():
    cast = C.LOD['cast']; roof = lambda v, x=0: cast((x, v, 3000), (0, 0, -1))[0][2]
    # roof scoop: arches that flatten out to the rear
    y = [-196, -172, -100, 0, 110, 210, 300, 380]; h = [58, 62, 55, 42, 28, 15, 5, 0]; w = [146, 149, 154, 158, 158, 152, 142, 128]
    def arch(v, hh, ww, k=0, up=0): t = np.linspace(0, np.pi, 19); e = .5; x = (ww-k)*np.sign(np.cos(t))*np.abs(np.cos(t))**e; z = (hh-k)*np.abs(np.sin(t))**e; return np.c_[x, 0*x+v, [roof(v, q) for q in x]+z*1.-4*(np.abs(np.sin(t)) < .01)+up]
    o = grid(np.stack([arch(a, b, c) for a, b, c in zip(y, h, w)]), ang=50); o = o if o.N[np.argmax(o.V[:, 2])][2] > 0 else o.flip(); i = grid(np.stack([arch(-196, 58, 146, 7), arch(20, 46, 156, 9)])); i = i if i.N[len(i.N)//4][2] < 0 else i.flip()
    l = grid(np.stack([arch(-196, 58, 146), arch(-196, 58, 146, 7)])); l = l if l.N[9][1] < 0 else l.flip(); add('scoop', join([o, l]), 'paint'); b = arch(20, 46, 156, 9); add('openings', i, 'black'); add('openings', plate(np.c_[b[:, 0], b[:, 2]], 'front', 18, 3), 'black')
    z = roof(225, 300); add('antenna', join([outward(lathe([(-6, 0), (-6, 17), (18, 8), (46, 5), (46, 0)], 12, 2)).shift((300, 225, z)), tube([(300, 225, z+38), (303, 232, z+200), (308, 244, z+385)], [1.9, 1.5, 1.2], 5)]), 'black')
    # two wipers parked across the foot of the windscreen
    def on(x, v, d): p, n = cast((x, v, 3000), (0, 0, -1)); return p+n*d
    A = [on(20, -1140, 14), on(-140, -1105, 22), on(-330, -1035, 18), on(-455, -960, 12)]; add('wipers', tube(A, [10, 7, 5, 4], 6), 'black'); B_ = [on(190, -1130, 14), on(60, -1085, 24), on(-140, -1030, 22), on(-230, -1010, 14)]; add('wipers', tube(B_, [10, 7, 5, 4], 6), 'black')
    for p in ([(-20, -1062), (-190, -1040), (-360, -968), (-520, -862)], [(230, -1040), (30, -1010), (-160, -985), (-330, -920)]): add('wipers', tube([on(x, v, 6) for x, v in p], 5, 5), 'black')
    for x, v in ((20, -1140), (190, -1130)): q = on(x, v, 0); add('wipers', outward(lathe([(0, 0), (0, 17), (18, 14), (22, 0)], 14, 2)).shift(q), 'black')
    # mirrors
    sh = [(-662, .3), (-650, .62), (-625, .88), (-590, 1), (-560, .98), (-552, .93)]; s = [np.c_[c[:, 0]*k+812, 0*c[:, 0]+v, c[:, 1]*k+790] for v, k in sh for c in [rrect(184, 78, 30, 5)]]; add('mirrors', loft(s, ang=45).both(), 'carbon'); c = rrect(164, 62, 24, 5); add('mirror_glass', plate(np.c_[c[:, 0]+812, c[:, 1]+790], 'rear', -552, 1.5).both(), 'chrome')
    p = cast((792, -640, 3000), (0, 0, -1))[0]; add('mirrors', tube(smoothp([(805, -600, 770), (806, -604, 716), (800, -622, 660), p-[0, 0, 6]]), 7, 8).both(), 'black')
    # hood pins
    b = P['body'][0]; f = caster(b)
    for x, v in ((640, -930), (470, -2090), (700, -2040)):
        h = f((x, v, 2000), (0, 0, -1)); add('hood_pins', turn(outward(lathe([(-1, 0), (-1, 14), (3, 12), (5, 6), (12, 5), (13, 0)], 12)), h[1]).shift(h[0]).both(), 'metal') if h is not None else None
def wheel(front=True):
    """one left (+x) wheel at the origin, outside is +x"""
    W = {}; r = RF if front else RR; w = 140
    W['tyre'] = (outward(lathe([(-w+22, 236), (-w+6, 246), (-w-3, 280), (-w-3, r-44), (-w+4, r-16), (-w+16, r-5), (-w+40, r-.6), (0, r), (w-40, r-.6), (w-16, r-5), (w-4, r-16), (w+3, r-44), (w+3, 280), (w-6, 246), (w-22, 236)], 64, 0, 40)), 'rubber')
    prof = [(-w+18, 238), (-w+4, 243), (-w, 239), (-w+4, 231), (-90, 214), (20, 206), (98, 209), (118, 220), (w-14, 232), (w-4, 236), (w-2, 243), (w-8, 246), (w-20, 238)]; W['rim'] = (outward(lathe(prof, 64, 0, 40)), 'rimpaint'); sp = []
    for i in range(6):
        q = np.array([44, 78, 120, 165, 205, 222]); x = np.array([78, 82, 94, 107, 118, 121]); b = np.array([40, 32, 25, 23, 27, 36]); d = np.array([46, 44, 38, 34, 34, 34]); a = 2*np.pi*i/6+np.pi/2; u = np.array([0, np.cos(a), np.sin(a)]); v = np.array([0, -np.sin(a), np.cos(a)]); e = np.array([1., 0, 0])
        S = [[u*q[k]+e*(x[k]-d[k])+v*b[k]*.78, u*q[k]+e*(x[k]-5)+v*b[k], u*q[k]+e*x[k]+v*(b[k]-6), u*q[k]+e*(x[k]-3), u*q[k]+e*x[k]-v*(b[k]-6), u*q[k]+e*(x[k]-5)-v*b[k], u*q[k]+e*(x[k]-d[k])-v*b[k]*.78] for k in range(6)]; sp.append(loft(S, ang=40))
    W['spokes'] = (join(sp+[outward(lathe([(20, 0), (20, 70), (74, 70), (82, 62), (82, 46), (66, 42), (66, 0)], 30, 0))]), 'rimpaint')
    W['nut'] = (outward(lathe([(64, 0), (64, 36), (98, 33), (102, 29), (102, 18), (88, 16), (88, 0)], 12, 0, 25)), 'red'); W['valve'] = (tube([(112, 34, 214), (100, 33, 208)], 4, 6), 'metal'); return W
def brake():
    d = outward(lathe([(-18, 96), (-18, 195), (18, 195), (18, 96)], 48, 0)); h = outward(lathe([(-24, 0), (-24, 98), (20, 98), (36, 70), (36, 0)], 28, 0)); a = np.radians(np.linspace(-32, 32, 9)+180); c = [[(x, r*np.cos(t), r*np.sin(t)) for x, r in ((-46, 128), (40, 128), (46, 140), (46, 198), (36, 206), (-42, 206), (-50, 196), (-50, 140))] for t in a]; return {'disc': (d, 'metal'), 'bell': (h, 'black'), 'caliper': (loft(c), 'gold')}
def cockpit():
    cast = C.LOD['cast']; D = -330.       # the driver sits on the right
    add('tub', plate(mid([(0, -1130), (520, -1000), (620, -840), (650, 260), (0, 260)]), 'top', 96, 8), 'interior')
    y = np.linspace(-800, 255, 20); w = []
    for v in y: h = cast((2000, v, 672), (-1, 0, 0)); w.append((v, h[0][0]))
    w = np.array(w); g = grid(np.stack([np.c_[w[:, 1]-10, w[:, 0], 0*y+672], np.c_[0*y+640, y, 0*y+655], np.c_[0*y+640, y, 0*y+100]]), ang=20); add('tub', (g if g.N[len(g.N)//2][0] < 0 else g.flip()).both(), 'interior')       # door cards up to the window line
    bk = mid(np.array([(0, 100), (660, 100), (640, 760), (470, 960), (330, 1020), (0, 1060)], float)); add('tub', plate(bk, 'front', 252, 8), 'interior'); add('tub', plate(mid(np.array([(0, 100), (655, 100), (655, 640), (0, 640)], float)), 'front', -1010, 6), 'interior')       # bulkheads
    x = np.linspace(-585, 585, 25); e = []
    for u in x: v = np.interp(abs(u), [0, 290, 500, 610], [-1150, -1106, -994, -838]); h = next(q for q in (cast((u, v+8*i, 3000), (0, 0, -1)) for i in range(30)) if q is not None)[0]; e.append((u, h[1]+3, h[2]-9))
    e = np.array(e); q = grid(np.stack([e, np.c_[x, np.maximum(e[:, 1]+120, -790), 0*x+668], np.c_[x, 0*x-640, 0*x+676], np.c_[x, 0*x-600, 0*x+655], np.c_[x, 0*x-590, 0*x+560]]), ang=50); add('dash', q if q.N[len(x)*2+12][2] > 0 else q.flip(), 'interior')
    add('cluster', loft([[(D+u*k, v, 706+z*k) for u, z in rrect(250, 96, 20)] for v, k in ((-640, 1), (-584, 1), (-575, .9))]), 'black'); add('cluster_screen', plate([(D-100, 676), (D+100, 676), (D+100, 740), (D-100, 740)], 'rear', -573, 1.5), 'screen'); add('switches', loft([[(-20+u, v, 640+z) for u, z in rrect(170, 130, 16)] for v in (-600, -560)]), 'black')
    for i in range(6): add('switch_caps', turn(outward(lathe([(0, 0), (0, 8), (12, 6), (13, 0)], 10)), (0, 1, 0)).shift((-70+50*(i % 3), -560, 612+50*(i//3))), ('red', 'yellow', 'metal')[i % 3])
    t = np.linspace(0, 2*np.pi, 33); c, u, v = np.array([D, -470, 640]), np.array([1., 0, 0]), np.array([0, .32, .95]); add('steering', join([tube([c+145*np.cos(a)*u+(112 if np.sin(a) < 0 else 100)*np.sin(a)*v for a in t], 14, 8), loft([[c+(q*u+z*v)*k+np.array([0, d, 0]) for q, z in rrect(165, 92, 22)] for d, k in ((-22, 1), (4, 1), (10, .9))]), tube([c+[0, -10, 0], (D, -640, 590)], 18, 8)]), 'black')
    sec = lambda w, y, z, ny, nz, dep: [(D+x, y+ny*q, z+nz*q) for x, q in ((-w, dep), (-w+30, dep), (-w+46, 26), (w-46, 26), (w-30, dep), (w, dep), (w, -14), (-w, -14))]
    S = [sec(220, -330, 196, -.3, .95, 80), sec(228, -180, 158, 0, 1, 120), sec(230, -20, 142, 0, 1, 140), sec(228, 70, 176, -.7, .7, 140), sec(232, 128, 330, -1, .2, 140), sec(240, 168, 520, -1, .2, 140), sec(196, 200, 690, -1, .2, 90), sec(150, 222, 850, -1, .2, 110)]; add('seat', loft(S, ang=35), 'black')
    for x_ in (-50, 50): add('belts', loft([[(D+x_-24, y, z), (D+x_+24, y, z), (D+x_+24, y-4, z+3), (D+x_-24, y-4, z+3)] for y, z in ((198, 700), (146, 670), (116, 520), (84, 360), (20, 224), (-90, 186))]), 'red')
    add('belts', loft([[(D+x, y-24, z), (D+x, y+24, z), (D+x, y+24, z+4), (D+x, y-24, z+4)] for x, y, z in ((-180, -110, 260), (-76, -110, 194), (76, -110, 194), (180, -110, 260))]), 'red')
    # roll cage, just inside the roof
    r = 20; top = lambda x, v: (x, v, cast((x, v, 3000), (0, 0, -1))[0][2]-46); H = [(585, 215, 100), (590, 215, 660), top(470, 215), top(340, 215), top(0, 215), top(-340, 215), top(-470, 215), (-590, 215, 660), (-585, 215, 100)]; T = [H]
    for k in (1, -1): T += [[top(k*345, 215), top(k*372, -120), top(k*375, -420), top(k*470, -610), top(k*560, -790), (k*600, -850, 100)], [(k*590, 215, 520), (k*600, -840, 300)], [(k*590, 215, 280), (k*600, -840, 520)]]
    T += [[top(-372, -424), top(0, -432), top(372, -424)], [top(-340, 205), top(0, -100), top(368, -400)]]; add('roll_cage', join([tube(smoothp(t_), r, 8) for t_ in T]), 'cage')
COCKPIT = ('tub', 'dash', 'cluster', 'cluster_screen', 'switches', 'switch_caps', 'steering', 'seat', 'belts', 'roll_cage', 'lining')
DROP = {0: (), 1: ('joints', 'glass_seals', 'hood_pins', 'cluster', 'cluster_screen', 'switches', 'switch_caps', 'belts', 'wing_bolts', 'gearbox', 'window_vents'),
        2: ('glass_seals', 'hood_pins', 'lamp_rims', 'lamp_units', 'lamp_bulbs', 'lamp_floor', 'grille_columns', 'vent_rings', 'window_vents', 'antenna', 'wipers', 'mirror_glass', 'cone', 'fog_lamps', 'wing_bolts', 'gearbox', 'tail_pipes', 'tow_strap', 'rain_light', 'side_plates')+COCKPIT}
def build(lod=0):
    """-> body parts, wheels {F, R}, brake parts. 0 close up, 1 middle distance, 2 far away"""
    SEG[0] = (1., .5, .3)[lod]; P.clear(); LOD.update(lv=1 if lod else 2, gaps=not lod); cowl(); shell()
    if lod < 2: S = P['shell'][0]; c = S.c(); add('lining', S.take((c[:, 1] < 300) & (c[:, 2] > 585) & (np.abs(c[:, 0]) < 840)).move(-14).flip(), 'interior')       # inside of the roof and pillars
    aero(); wing(); small(); cockpit() if lod < 2 else None; W, k = {'F': wheel(), 'R': wheel(False)}, brake(); SEG[0] = 1.
    if lod: [w.pop('valve') for w in W.values()]
    return {n: v for n, v in P.items() if n not in DROP[lod]}, W, k
