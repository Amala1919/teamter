"""What is bolted to the body: aero, wheels, brakes, cockpit. build(lod) returns the whole car."""
import numpy as np
from car import *
import car as C
def aero():
    # splitter under the nose, flat floor with the wheel wells cut out, the strip along the foot of each side
    q = [(0, -2306), (480, -2296), (690, -2264), (830, -2196), (900, -2116), (946, -2000), (964, -1900), (968, -1760), (0, -1760)]
    add('splitter', plate(mid(np.array(q, float)), 'top', 34, 14, 4), 'carbon')
    f = [(0, -1800), (660, -1800), (660, -1040), (985, -1040), (985, 1000), (560, 1000), (560, 1780), (900, 1780), (900, 1860), (0, 1860)]
    add('floor', plate(mid(np.array(f, float)), 'top', 38, 8), 'black')
    y = [-1040, -600, 0, 500, 1000]; S = [[(960, v, 45), (999, v, 45), (999, v, 74), (986, v, 82), (960, v, 82)] for v in y]; add('sills', loft(S, ang=30).both(), 'paint')
    CO = C.LOD['cast']
    # wheel houses: from the edge of each arch inward to the tub
    for y0, z0, r, n, x_in in ((-1385, 305, 344, 'arch_f', 655), (1380, 345, 374, 'arch_r', 545)):
        t = np.radians(np.linspace(-20, 200, 30)); c = np.c_[y0+r*np.cos(t), np.maximum(z0+r*np.sin(t), 50)]
        L = P[n][0].V; L = L[L[:, 0] > 0]; o = []
        for a, b in c: k = np.argsort(np.hypot(L[:, 1]-a, L[:, 2]-b))[:8]; o.append(L[k[L[k, 0].argmin()]]+[3, 0, 0])
        i = np.c_[0*c[:, :1]+x_in, c]
        for q in i:
            h = CO((x_in, q[1], 3000), (0, 0, -1)); q[2] = min(q[2], h[0][2]-16) if h is not None else q[2]       # stay under the skin
        g = grid(np.stack([o, i])); m = len(c); g = g if (g.N[m//2]@np.r_[0, y0-i[m//2, 1], z0-i[m//2, 2]]) > 0 else g.flip(); add('wheel_houses', g.both(), 'black')
        add('wheel_houses', plate(i[:, 1:], 'side', x_in-4, 4).both(), 'black')
    # tail: the floor climbs into the diffuser, with fins, gearbox and pipes above it
    r = [(1400, 38), (1760, 70), (2050, 130), (2300, 262), (2320, 272), (2300, 276), (2040, 148), (1760, 90), (1400, 58)]; add('diffuser', plate(r, 'side', -545, 1090), 'carbon')
    fin = [(1500, 40), (1900, 80), (2180, 170), (2300, 262), (2190, 240), (1990, 150), (1760, 92), (1500, 62)]; add('diffuser', join([plate(fin, 'side', k*x-4, 8) for x in (180, 420) for k in (1, -1)]), 'carbon')
    s = [(1760, 40), (2040, 110), (2180, 180), (2180, 420), (1900, 440), (1760, 440)]; add('diffuser', join([plate(s, 'side', k*548-4, 8) for k in (1, -1)]), 'carbon')
    add('openings', plate(box(-545, 40, 545, 470), 'rear', 1765, 4), 'black')
    add('gearbox', loft([[(x*k, v, 235+z*k) for x, z in rrect(330, 230, 50)] for v, k in ((1768, 1), (1950, .92), (2060, .62), (2090, .5))]), 'interior'); add('gearbox', turn(outward(lathe([(0, 0), (0, 52), (26, 46), (34, 0)], 20)), (0, 1, 0)).shift((0, 2088, 235)), 'metal')
    for k in (1, -1): add('tail_pipes', turn(lathe([(-260, 52), (0, 52), (2, 49), (0, 46), (-160, 44), (-160, 0)], 26), (0, 1, 0)).shift((k*275, 2105, 318)), 'metal')
    # tow loops at the nose lip
    for x_, z in ((275, 172), (-186, 166)): add('tow_strap', turn(lathe([(-4, 14), (-4, 26), (4, 26), (4, 14), (-4, 14)], 20), (1, 0, 0)).shift((x_, -2280, 120)), 'metal')
def wing():
    # main plane between the end plates, a lower plane at the height of the tail
    for y0, z0, chord, ang, nm in ((2150, 968, 330, 9, 'wing'), (2150, 492, 270, 5, 'wing_low')):
        X = np.array([-918, -600, -300, 0, 300, 600, 918]); a = np.radians(ang); f = foil(chord, .11, .07); S = [np.c_[0*f[:, 0]+x, y0+f[:, 0]*np.cos(a)-f[:, 1]*np.sin(a), z0+f[:, 0]*np.sin(a)+f[:, 1]*np.cos(a)] for x in X]; add(nm, loft(S, ang=30), 'white')
    add('wing_gurney', plate([(-918, 1024), (918, 1024), (918, 1040), (-918, 1040)], 'rear', 2468, 5), 'black')
    add('wing_low_gurney', plate([(-918, 512), (918, 512), (918, 530), (-918, 530)], 'rear', 2416, 5), 'black')
    e = rnd([(2185, 1030), (2492, 1033), (2496, 505), (2450, 468), (2060, 474), (1896, 560), (1906, 600)], 20); add('wing_ends', join([plate(e, 'side', k*924-6, 12, 2.5) for k in (1, -1)]), 'red')
    for k in (1, -1):
        for v, z in ((2230, 995), (2320, 997), (2420, 999), (2150, 520), (2350, 530)): add('wing_bolts', turn(outward(lathe([(0, 0), (0, 9), (4, 8), (5, 0)], 10)), (k, 0, 0)).shift((k*930, v, z)), 'black')
        add('openings', plate(rnd(box(2400, 600, 2440, 700), 16), 'side', k*930-.75, 1.5), 'black')
    s = smooth("1870,505* 2050,505 2150,640 2225,850 2280,975* 2165,975* 2080,860 1975,700 1830,560"); add('wing_stays', join([plate(s, 'side', k*155-6, 12, 2) for k in (1, -1)]), 'white')
def small():
    cast = C.LOD['cast']; skin = lambda v, x=0: cast((x, v, 3000), (0, 0, -1))[0][2]
    # air scoop on the roof: arches that flatten out into the engine cover
    ys = [-172, -100, 0, 130, 300, 400, 500, 600, 700]; top = [1026, 1030, 1029, 1018, 985, 944, 886, 815, 752]; hw = [128, 136, 148, 162, 178, 186, 190, 188, 180]
    def arch(v, t_, w, k=0): t = np.linspace(0, np.pi, 19); e = .55; x = (w-k)*np.sign(np.cos(t))*np.abs(np.cos(t))**e; base = np.array([skin(v, q) for q in x]); hh = max(t_-skin(v)-k, 3); z = base+hh*np.abs(np.sin(t))**e-4*(np.abs(np.sin(t)) < .01); return np.c_[x, 0*x+v, z]
    o = grid(np.stack([arch(a, b, c) for a, b, c in zip(ys, top, hw)]), ang=50); o = o if o.N[np.argmax(o.V[:, 2])][2] > 0 else o.flip(); i = grid(np.stack([arch(-172, 1026, 128, 8), arch(40, 1026, 150, 10)])); i = i if i.N[len(i.N)//4][2] < 0 else i.flip()
    l = grid(np.stack([arch(-172, 1026, 128), arch(-172, 1026, 128, 8)])); l = l if l.N[9][1] < 0 else l.flip(); add('scoop', join([o, l]), 'paint'); b = arch(40, 1026, 150, 10); add('openings', i, 'black'); add('openings', plate(np.c_[b[:, 0], b[:, 2]], 'front', 38, 3), 'black')
    z = skin(-300, 0); add('antenna', join([outward(lathe([(-6, 0), (-6, 15), (16, 8), (40, 5), (40, 0)], 12, 2)).shift((0, -300, z)), tube([(0, -300, z+34), (2, -285, z+120), (5, -262, z+225)], [1.8, 1.4, 1.1], 5)]), 'black')
    # one long wiper on the screen
    def on(x, v, d): p, n = cast((x, v, 3000), (0, 0, -1)); return p+n*d
    A = [on(10, -1462, 16), on(-90, -1350, 26), on(-190, -1220, 28), on(-235, -1140, 14)]; add('wipers', tube(A, [11, 8, 7, 5], 6), 'black')
    add('wipers', tube([on(x, v, 8) for x, v in ((-95, -1275), (-190, -1170), (-290, -1055), (-380, -950))], 6, 5), 'black'); q = on(10, -1462, 0); add('wipers', outward(lathe([(0, 0), (0, 19), (20, 15), (25, 0)], 14, 2)).shift(q), 'black')
    # mirrors on the front fenders: a red head on a short leg
    sh = [(-1040, .34), (-1030, .66), (-1008, .9), (-980, 1), (-952, .97), (-944, .9)]; s = [np.c_[c[:, 0]*k+737, 0*c[:, 0]+v, c[:, 1]*k+737] for v, k in sh for c in [rrect(172, 82, 34, 5)]]; add('mirrors', loft(s, ang=45).both(), 'red'); c = rrect(150, 62, 24, 5); add('mirror_glass', plate(np.c_[c[:, 0]+737, c[:, 1]+737], 'rear', -944, 1.5).both(), 'chrome')
    p = cast((712, -975, 3000), (0, 0, -1))[0]; add('mirrors', tube(smoothp([p-[0, 0, 8], (716, -978, p[2]+38), (730, -985, 710)]), 13, 8).both(), 'red')
    # filler caps and pins
    for x, v, r in ((-395, -1595, 30), (428, -1040, 14), (-428, -1040, 14), (560, -1960, 10), (-560, -1960, 10)):
        h = cast((x, v, 3000), (0, 0, -1))
        if h is not None: add('hood_pins', turn(outward(lathe([(-1, 0), (-1, r), (3, r-2), (5, r*.45), (9, r*.4), (10, 0)], 18)), h[1]).shift(h[0]), 'red' if r > 20 else 'metal')
def wheel(front=True):
    """one left (+x) wheel at the origin, outside is +x. BBS-like: gold spokes in pairs, polished lip"""
    W = {}; r = RF if front else RR; w = 150 if front else 170; rim = 232 if front else 247
    W['tyre'] = (outward(lathe([(-w+24, rim), (-w+6, rim+10), (-w-3, rim+40), (-w-3, r-34), (-w+4, r-14), (-w+16, r-4.5), (-w+40, r-.6), (0, r), (w-40, r-.6), (w-16, r-4.5), (w-4, r-14), (w+3, r-34), (w+3, rim+40), (w-6, rim+10), (w-24, rim)], 64, 0, 40)), 'rubber')
    # barrel, then the polished lip that stands at the outer face
    prof = [(-w+18, rim+2), (-w+4, rim+7), (-w, rim+3), (-w+4, rim-5), (-90, rim-20), (w-92, rim-26), (w-70, rim-16), (w-42, rim-8), (w-30, rim-8), (w-30, rim+2), (w-44, rim)]; W['rim'] = (outward(lathe(prof, 64, 0, 40)), 'black')
    W['lip'] = (outward(lathe([(w-42, rim-7), (w-10, rim-6), (w-4, rim-2), (w-2, rim+6), (w-6, rim+9), (w-16, rim+4), (w-30, rim+3), (w-42, rim-1), (w-42, rim-7)], 64, 0, 40)), 'silver')
    face = w-58; sp = []
    for i in range(8):
        a0 = 2*np.pi*i/8
        for d in (-1, 1):
            q = np.array([64, 100, 140, 185, rim-5]); ang = a0+d*np.array([.07, .12, .20, .29, .36]); x = face+np.array([14, 8, 3, 2, 8]); b = np.array([15, 11, 10, 10, 13]); dp = np.array([30, 24, 22, 22, 24]); e = np.array([1., 0, 0])
            u = np.stack([0*ang, np.cos(ang), np.sin(ang)], 1); v = np.stack([0*ang, -np.sin(ang), np.cos(ang)], 1)
            S = [[u[k]*q[k]+e*(x[k]-dp[k])+v[k]*b[k]*.8, u[k]*q[k]+e*(x[k]-4)+v[k]*b[k], u[k]*q[k]+e*x[k]+v[k]*(b[k]-4), u[k]*q[k]+e*x[k]-v[k]*(b[k]-4), u[k]*q[k]+e*(x[k]-4)-v[k]*b[k], u[k]*q[k]+e*(x[k]-dp[k])-v[k]*b[k]*.8] for k in range(5)]; sp.append(loft(S, ang=40))
    W['spokes'] = (join(sp+[outward(lathe([(face-12, rim-16), (face+8, rim-16), (face+8, rim-3), (face-12, rim-3), (face-12, rim-16)], 64, 0, 40)), outward(lathe([(face-40, 0), (face-40, 84), (face+18, 80), (face+22, 66), (face+12, 46), (face+12, 0)], 32, 0))]), 'gold')
    W['nut'] = (outward(lathe([(face+10, 0), (face+10, 36), (face+46, 33), (face+50, 28), (face+50, 18), (face+38, 16), (face+38, 0)], 12, 0, 25)), 'red'); W['valve'] = (tube([(w-28, 30, rim-22), (w-36, 29, rim-30)], 4, 6), 'metal'); return W
def brake():
    d = outward(lathe([(-20, 92), (-20, 185), (20, 185), (20, 92)], 48, 0)); h = outward(lathe([(-26, 0), (-26, 96), (22, 96), (40, 70), (40, 0)], 28, 0)); a = np.radians(np.linspace(-32, 32, 9)+180); c = [[(x, r*np.cos(t), r*np.sin(t)) for x, r in ((-48, 122), (42, 122), (48, 134), (48, 190), (38, 198), (-44, 198), (-52, 192), (-52, 134))] for t in a]; return {'disc': (d, 'metal'), 'bell': (h, 'black'), 'caliper': (loft(c), 'gold')}
def cockpit():
    cast = C.LOD['cast']; D = -200.       # the driver sits on the right
    add('tub', plate(mid([(0, -1300), (380, -1180), (450, -900), (450, 80), (0, 80)]), 'top', 100, 8), 'interior')
    y = np.linspace(-900, 60, 20); w = []
    for v in y: h = cast((2000, v, 575), (-1, 0, 0)); w.append((v, min(h[0][0], 520)))
    w = np.array(w); g = grid(np.stack([np.c_[w[:, 1]-14, w[:, 0], 0*y+575], np.c_[0*y+440, y, 0*y+560], np.c_[0*y+440, y, 0*y+108]]), ang=20); add('tub', (g if g.N[len(g.N)//2][0] < 0 else g.flip()).both(), 'interior')       # sills up to the window line
    bk = mid(np.array([(0, 100), (450, 100), (430, 700), (330, 860), (0, 900)], float)); add('tub', plate(bk, 'front', 82, 8), 'interior'); add('tub', plate(mid(np.array([(0, 100), (460, 100), (440, 480), (0, 480)], float)), 'front', -1180, 6), 'interior')       # bulkheads
    x = np.linspace(-430, 430, 25); e = []
    for u in x: v = np.interp(abs(u), [0, 200, 330, 430], [-1375, -1330, -1230, -1030]); h = next(q for q in (cast((u, v+8*i, 3000), (0, 0, -1)) for i in range(30)) if q is not None)[0]; e.append((u, h[1]+4, h[2]-12))
    e = np.array(e); q = grid(np.stack([e, np.c_[x, np.maximum(e[:, 1]+140, -860), 0*x+585], np.c_[x, 0*x-720, 0*x+590], np.c_[x, 0*x-690, 0*x+568], np.c_[x, 0*x-685, 0*x+470]]), ang=50); add('dash', q if q.N[len(x)*2+12][2] > 0 else q.flip(), 'interior')
    add('cluster', loft([[(D+u*k, v, 620+z*k) for u, z in rrect(240, 80, 18)] for v, k in ((-740, 1), (-688, 1), (-678, .9))]), 'black'); add('cluster_screen', plate([(D-96, 594), (D+96, 594), (D+96, 648), (D-96, 648)], 'rear', -676, 1.5), 'screen'); add('switches', loft([[(-10+u, v, 545+z) for u, z in rrect(150, 110, 14)] for v in (-700, -662)]), 'black')
    for i in range(6): add('switch_caps', turn(outward(lathe([(0, 0), (0, 8), (12, 6), (13, 0)], 10)), (0, 1, 0)).shift((-55+45*(i % 3), -662, 520+45*(i//3))), ('red', 'yellow', 'metal')[i % 3])
    t = np.linspace(0, 2*np.pi, 33); c, u, v = np.array([D, -590, 555]), np.array([1., 0, 0]), np.array([0, .34, .94]); add('steering', join([tube([c+132*np.cos(a)*u+(100 if np.sin(a) < 0 else 90)*np.sin(a)*v for a in t], 13, 8), loft([[c+(q*u+z*v)*k+np.array([0, d, 0]) for q, z in rrect(150, 84, 20)] for d, k in ((-22, 1), (4, 1), (10, .9))]), tube([c+[0, -10, 0], (D, -720, 520)], 17, 8)]), 'black')
    sec = lambda w, y, z, ny, nz, dep: [(D+x, y+ny*q, z+nz*q) for x, q in ((-w, dep), (-w+28, dep), (-w+42, 24), (w-42, 24), (w-28, dep), (w, dep), (w, -12), (-w, -12))]
    S = [sec(200, -560, 190, -.3, .95, 70), sec(208, -420, 135, 0, 1, 100), sec(210, -260, 120, 0, 1, 120), sec(208, -170, 150, -.7, .7, 120), sec(212, -100, 290, -1, .2, 120), sec(220, -50, 470, -1, .2, 120), sec(176, -15, 610, -1, .2, 80), sec(140, 5, 750, -1, .2, 96)]; add('seat', loft(S, ang=35), 'black')
    for x_ in (-48, 48): add('belts', loft([[(D+x_-22, y, z), (D+x_+22, y, z), (D+x_+22, y-4, z+3), (D+x_-22, y-4, z+3)] for y, z in ((-25, 620), (-76, 590), (-106, 440), (-136, 290), (-200, 170), (-300, 150))]), 'red')
    add('belts', loft([[(D+x, y-22, z), (D+x, y+22, z), (D+x, y+22, z+4), (D+x, y-22, z+4)] for x, y, z in ((-165, -330, 215), (-70, -330, 160), (70, -330, 160), (165, -330, 215))]), 'red')
    # roll cage, just inside the roof and the screen pillars
    r = 18; top = lambda x, v: (x, v, cast((x, v, 3000), (0, 0, -1))[0][2]-44); H = [(430, 40, 110), (432, 40, 560), top(350, 30), top(230, 20), top(0, 20), top(-230, 20), top(-350, 30), (-432, 40, 560), (-430, 40, 110)]; T = [H]
    for k in (1, -1): T += [[top(k*230, 20), top(k*262, -400), top(k*285, -700), top(k*350, -900), top(k*420, -1070), (k*445, -1150, 110)], [(k*430, 40, 460), (k*450, -1140, 300)], [(k*430, 40, 270), (k*450, -1140, 480)]]
    T += [[top(-262, -700), top(0, -715), top(262, -700)], [top(-230, 10), top(0, -340), top(262, -690)]]; add('roll_cage', join([tube(smoothp(t_), r, 8) for t_ in T]), 'cage')
COCKPIT = ('tub', 'dash', 'cluster', 'cluster_screen', 'switches', 'switch_caps', 'steering', 'seat', 'belts', 'roll_cage', 'lining')
DROP = {0: (), 1: ('joints', 'glass_seals', 'hood_pins', 'cluster', 'cluster_screen', 'switches', 'switch_caps', 'belts', 'wing_bolts', 'gearbox'),
        2: ('glass_seals', 'hood_pins', 'lamp_rims', 'lamp_units', 'lamp_bulbs', 'lamp_floor', 'vent_rings', 'antenna', 'wipers', 'mirror_glass', 'wing_bolts', 'gearbox', 'tail_pipes', 'tow_strap')+COCKPIT}
def build(lod=0):
    """-> body parts, wheels {F, R}, brake parts. 0 close up, 1 middle distance, 2 far away"""
    SEG[0] = (1., .5, .3)[lod]; P.clear(); LOD.update(lv=1 if lod else 2, gaps=not lod); shell()
    if lod < 2: S = P['shell'][0]; c = S.c(); add('lining', S.take((c[:, 1] > -1150) & (c[:, 1] < 120) & (c[:, 2] > 560) & (np.abs(c[:, 0]) < 640)).move(-14).flip(), 'interior')       # inside of the roof and pillars
    aero(); wing(); small(); cockpit() if lod < 2 else None; W, k = {'F': wheel(), 'R': wheel(False)}, brake(); SEG[0] = 1.
    if lod: [w.pop('valve') for w in W.values()]
    return {n: v for n, v in P.items() if n not in DROP[lod]}, W, k
