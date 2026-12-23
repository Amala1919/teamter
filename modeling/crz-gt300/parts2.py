"""Add-on parts: aero, mirrors, wheels, cockpit."""
import numpy as np
from car import *
def loft(secs, **k): return outward(capped(np.array(secs, float), **k))
def capped(S, ang=40):
    g = grid(S, closed_v=True, ang=ang); c = [grid(np.stack([np.repeat(s.mean(0)[None], len(s), 0), s]), closed_v=True, ang=ang) for s in (S[0], S[-1])]; return join([g, c[0], c[1].flip()])
def rrect(w, h, r, n=4):
    a = []
    for cx, cy, s in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 1), (-w/2+r, -h/2+r, 2), (w/2-r, -h/2+r, 3)): t = np.radians(90*s+np.linspace(0, 90, n)); a.append(np.c_[cx+r*np.cos(t), cy+r*np.sin(t)])
    return np.concatenate(a)
def aero():
    # splitter
    q = np.array([(0,-2210),(395,-2207),(560,-2150),(680,-2080),(800,-2005),(900,-1935),(950,-1845),(968,-1740),(966,-1668),(0,-1668)]); add('splitter', plate(sym(q), 'top', 60, 28, 7), 'carbon')
    add('splitter', join([plate([(-1985,84),(-1668,84),(-1668,108),(-1800,102)], 'side', k*962-3, 6) for k in (1, -1)]), 'carbon')
    # canards: two curved blades each side
    for z0, z1, y0 in ((292, 352, -1835), (222, 292, -1845)):
        a = np.linspace(0, 1, 12); sx = np.interp(a, [0, .45, 1], [700, 900, 966]); sy = np.interp(a, [0, .45, 1], [y0-115, y0+20, y0+165]); s = (3*a**2-2*a**3); z = z0-60+(z1-z0+60)*s; w = 62*np.sin(np.pi*np.clip(.16+a*.62, 0, 1)); n = np.c_[np.interp(a, [0, 1], [.35, 1]), np.interp(a, [0, 1], [-1, -.1])]; n /= np.linalg.norm(n, axis=1)[:, None]
        S = [[(sx[i]-n[i, 0]*30, sy[i]-n[i, 1]*30, z[i]), (sx[i]+n[i, 0]*w[i], sy[i]+n[i, 1]*w[i], z[i]-10), (sx[i]+n[i, 0]*w[i], sy[i]+n[i, 1]*w[i], z[i]-5), (sx[i]-n[i, 0]*30, sy[i]-n[i, 1]*30, z[i]+5)] for i in range(len(a))]; S = np.array(S); S[..., 0] = np.minimum(S[..., 0], 967); add('canards', loft(S).both(), 'carbon')
    # sills with the side exhaust
    y = [-895, -760, -300, 300, 780, 893]; S = [[(790, v, 200), (868, v, 200), (948, v, 168), (956, v, 150), (952, v, 72), (940, v, 62), (790, v, 62)] for v in y]; sill = loft(S, ang=25); ex = side((353, 637.5))
    add('sills', sill.both(), 'carbon'); pl = [(-232, 74), (86, 74), (86, 166), (-232, 166)]; hole = translate(scale(Point(0, 0).buffer(1, quad_segs=10), 66, 32), ex[0], 118)
    p = plate(as_poly(pl).difference(hole), 'side', 950, 10, 1.5); add('exhaust_plates', p.both(), 'metal'); e = np.array(hole.exterior.coords)[:-1]; t = grid(np.stack([np.c_[0*e[:, 0]+960, e], np.c_[0*e[:, 0]+890, e]]), closed_v=True); t = t if t.N[0]@(np.r_[960, ex[0], 118]-t.V[0]) > 0 else t.flip(); add('exhaust_plates', t.both(), 'metal'); add('openings', plate(hole, 'side', 888, 3).both(), 'black')
    # floor and wheel houses
    f = sym([(0, -1680), (800, -1680), (800, -1660), (560, -1660), (560, -900), (900, -900), (900, 900), (560, 900), (560, 1660), (700, 1700), (0, 1700)]); add('floor', plate(f, 'top', 58, 10), 'black')
    for y0 in (FY, RY):
        t = np.radians(np.linspace(-38, 218, 26)); c = np.c_[y0+(AR+6)*np.cos(t), np.maximum(AZ+(AR+6)*np.sin(t), 60)]; L = P['arch_lips'][0].V; L = L[L[:, 0] > 0]; o = []
        for a, b in c: k = np.argsort(np.hypot(L[:, 1]-a, L[:, 2]-b))[:8]; o.append(L[k[L[k, 0].argmin()]]+[4, 0, 0])      # starts on the inner edge of the arch lip
        g = grid(np.stack([o, np.c_[0*t+545, c]])); g = g if g.N[13][2] < 0 else g.flip(); add('wheel_houses', g.both(), 'black')
        w = plate(c, 'side', 540, 4); add('wheel_houses', w.both(), 'black')
    # diffuser, its fins and the outer planes
    r = [(1690, 62), (1850, 100), (2010, 165), (2150, 222), (2150, 232), (2010, 176), (1850, 111), (1690, 74)]; add('diffuser', plate(r, 'side', -622, 1244), 'carbon')
    fin = [(1720, 60), (2120, 60), (2172, 95), (2172, 234), (2150, 234), (2010, 170), (1850, 106), (1720, 68)]
    for x in (0, 250, 432, 622): add('diffuser', join([plate(fin, 'side', k*x-3, 6) for k in ((1, -1) if x else (1,))]), 'carbon')
    for k in (1, -1): add('diffuser', plate([(k*628, 1690), (k*950, 1690), (k*952, 1900), (k*905, 2030), (k*628, 2110)], 'top', 150, 9, 2), 'carbon'); add('diffuser', plate([(1660, 70), (1850, 70), (1985, 150), (1985, 172), (1880, 190), (1660, 190)], 'side', k*950-3, 6), 'carbon')
    hoop = rear(smooth("1110,303* 1106,292 1097,283.5 1080,279.5 997,279", closed=False)); h = np.r_[hoop, (hoop*[-1, 1])[::-1][1:]]; add('hoop', tube(np.c_[h[:, 0], 1915-.00009*h[:, 0]**2, h[:, 1]], 9, 8), 'carbon')
    # tunnel interior, twin tail pipes, tow straps
    add('openings', plate(box(-775, 62, 775, 400), 'rear', 1700, 4), 'black')
    for k in (1, -1): add('tail_pipes', outward(lathe([(-200, 0), (-200, 46), (0, 46), (0, 40), (-90, 38), (-90, 0)], 28, 1)).shift((k*51, 1902, 282)), 'metal')
    add('tow_straps', loft([[(-x-44, y, z), (-x, y, z), (-x, y+5, z), (-x-44, y+5, z)] for x, y, z in ((434, 1880, 300), (440, 1926, 300), (446, 1930, 255), (452, 1928, 218))]), 'red')
    b = P['body'][0].V; b = b[b[:, 1] < -1600]; ys = b[np.argmin(np.hypot(b[:, 0]-478, b[:, 2]-326)), 1]
    add('tow_straps_front', loft([[(x+38, y, z), (x, y, z), (x, y-4, z), (x+38, y-4, z)] for x, y, z in ((458, ys+6, 330), (461, ys-14, 316), (468, ys-20, 270), (478, ys-14, 212))]), 'yellow')
def foil(c, th, cam, n=18):
    t = .5*(1-np.cos(np.linspace(0, np.pi, n))); y = 5*th*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1015*t**4)+.004; m = -cam*4*t*(1-t); up = np.c_[t, m+y][::-1]; lo = np.c_[t, m-y][1:]; return np.r_[up, lo]*c
def wing():
    X = [0, 300, 520, 700, 922]; Y0 = [1905, 1903, 1893, 1872, 1846]; C = [318, 318, 312, 290, 262]; S = []
    for x, y, c in zip(X, Y0, C): f = foil(c, .115, .06); a = np.radians(7); S.append(np.c_[0*f[:, 0]+x, y+f[:, 0]*np.cos(a)-f[:, 1]*np.sin(a), 1096+f[:, 0]*np.sin(a)+f[:, 1]*np.cos(a)])
    S = S[:0:-1]; S = [s*[-1, 1, 1] for s in S]+[np.c_[0*S[0][:, 0], np.array(_c0(X, Y0, C))]]+[s*[-1, 1, 1] for s in [t*[-1, 1, 1] for t in S][::-1]]; w = loft(S, ang=30); add('wing', w, 'carbon')
    fl = [(x, np.interp(abs(x), X, np.add(Y0, np.array(C)*np.cos(np.radians(7))))+1, 1094+np.interp(abs(x), X, C)*np.sin(np.radians(7))) for x in (-900, -700, -520, -300, 0, 300, 520, 700, 900)]; add('wing', loft([[(x, y-4, z), (x, y, z), (x, y, z+20), (x, y-4, z+20)] for x, y, z in fl]), 'carbon')
    e = as_poly(side(smooth("596,480* 640,479 643.6,482 643,500 641,505.5 625,505 600,503 594,499 593.5,484"))); add('wing_ends', join([plate(e, 'side', k*926-3.5, 7, 1.5) for k in (1, -1)]), 'carbon')
    s = as_poly(np.r_[[(1915, 1088), (2088, 1099)], side(pts("628,503 617,537 611,556 606,561 598,556 590,541"))]); add('wing_stays', join([plate(s, 'side', k*258-4, 8, 1.5) for k in (1, -1)]), 'carbon')
def _c0(X, Y0, C): f = foil(C[0], .115, .06); a = np.radians(7); return np.c_[Y0[0]+f[:, 0]*np.cos(a)-f[:, 1]*np.sin(a), 1096+f[:, 0]*np.sin(a)+f[:, 1]*np.cos(a)]
def small():
    # roof scoop: arch sections shrinking to the rear
    y = [520, 560, 640, 740, 850, 960, 1050]; h = [66, 68, 66, 58, 42, 20, 1]; w = [150, 153, 158, 160, 158, 150, 140]; roof = lambda v: np.interp(v, B.YC, B.ZC)
    def arch(v, hh, ww, k=0): t = np.linspace(0, np.pi, 19); e = .42; x = (ww-k)*np.sign(np.cos(t))*np.abs(np.cos(t))**e; z = (hh-k)*np.abs(np.sin(t))**e; return np.c_[x, 0*x+v, roof(v)-.00012*x**2+z-5*(np.abs(np.sin(t)) < .01)]
    o = grid(np.stack([arch(a, b, c) for a, b, c in zip(y, h, w)]), ang=50); o = o if o.N[np.argmax(o.V[:, 2])][2] > 0 else o.flip(); i = grid(np.stack([arch(520, 66, 150, 7), arch(700, 60, 150, 7)])); i = i if i.N[len(i.N)//2][2] < 0 else i.flip()
    l = grid(np.stack([arch(520, 66, 150), arch(520, 66, 150, 7)])); l = l if l.N[0][1] < 0 else l.flip(); add('scoop', join([o, l]), 'paint'); b = arch(700, 60, 150, 7); add('openings', join([i, plate(np.c_[b[:, 0], b[:, 2]], 'front', 698, 3)]), 'black')
    z = roof(440); add('antenna', join([outward(lathe([(0, 0), (0, 16), (22, 7), (60, 5), (60, 0)], 12, 2)).shift((0, 440, z-4)), tube([(0, 440, z+50), (0, 452, z+250), (0, 462, z+430)], [1.8, 1.5, 1.2], 5)]), 'black')
    # wiper
    g = lambda v: (0, v, np.interp(v, B.YC, B.ZC)+20); add('wiper', join([tube([(0, -1100, 838), g(-1040), g(-800), g(-640)], [9, 7, 5, 4], 6), loft([[(-3, v, z_-14), (3, v, z_-14), (3, v, z_+1), (-3, v, z_+1)] for _, v, z_ in map(g, (-960, -800, -640, -480))])]), 'black')
    # mirrors
    sh = [(-478, .02), (-560, .02), (-556, .5), (-530, .84), (-495, 1), (-450, .98), (-440, .93)]; s = [np.c_[c[:, 0]*max(k, .02)+838, 0*c[:, 0]+v, c[:, 1]*max(k, .02)+850] for (v, k) in sh[1:] for c in [rrect(176, 92, 38, 5)]]; m = loft(s, ang=45); add('mirrors', m.both(), 'carbon')
    c = rrect(158, 74, 32, 5); add('mirror_glass', plate(np.c_[c[:, 0]+838, c[:, 1]+850], 'rear', -440, 1.5).both(), 'chrome')
    add('mirrors', tube([(832, -500, 812), (830, -502, 785), (816, -506, 765), (770, -510, 752)], [10, 10, 11, 13], 8).both(), 'carbon')
    # door handles, hood pins
    h = side((434, 558)); a = np.linspace(0, 2*np.pi, 20, endpoint=False); s = [np.c_[0*a+x, h[0]+k*74*np.cos(a), h[1]+k*20*np.sin(a)+6*np.cos(a)*k] for x, k in ((845, 1), (873, 1), (879, .9), (881, .6))]; add('door_handles', loft(s).both(), 'carbon')
    for u, v in ((765, 512), (858, 497)): x, y = top((u, v)); zz = HZ(x, y); add('hood_pins', outward(lathe([(0, 0), (0, 15), (5, 13), (7, 5), (9, 0)], 14, 2)).shift((x, y, zz-1)).both(), 'metal')
def HZ(x, y): v = P['body'][0].V; return v[np.argmin(np.hypot(v[:, 0]-x, v[:, 1]-y)+1e3*(v[:, 2] < 560)), 2]
def wheel():
    """one left (+x) wheel at the origin, outside is +x"""
    W = {}
    W['tyre'] = (outward(lathe([(-134, 236), (-150, 246), (-163, 282), (-164, 312), (-158, 338), (-146, 350), (-120, 354.5), (0, 355.5), (120, 354.5), (146, 350), (158, 338), (164, 312), (163, 282), (150, 246), (134, 236)], 64, 0, 40)), 'rubber')
    prof = [(-134, 238), (-146, 242), (-150, 238), (-146, 230), (-110, 214), (20, 208), (100, 212), (138, 226), (148, 233), (151, 240), (146, 243), (134, 238)]; W['rim'] = (outward(lathe(prof, 64, 0, 40)), 'rimpaint')
    sp = []
    for i in range(10):
        r = np.array([50, 80, 130, 180, 214]); x = np.array([62, 72, 94, 114, 124]); w = np.array([30, 22, 17, 16, 22]); d = np.array([40, 36, 28, 26, 34]); a = 2*np.pi*(i+.5)/10; u = np.array([0, np.cos(a), np.sin(a)]); v = np.array([0, -np.sin(a), np.cos(a)]); e = np.array([1., 0, 0])
        S = [[u*r[k]+e*(x[k]-d[k])+v*w[k]*.8, u*r[k]+e*(x[k]-4)+v*w[k], u*r[k]+e*x[k]+v*(w[k]-5), u*r[k]+e*x[k]-v*(w[k]-5), u*r[k]+e*(x[k]-4)-v*w[k], u*r[k]+e*(x[k]-d[k])-v*w[k]*.8] for k in range(5)]; sp.append(outward(grid(np.array(S), closed_v=True, ang=40)) if False else loft(S, ang=40))
    W['spokes'] = (join(sp+[outward(lathe([(10, 0), (10, 66), (58, 66), (70, 58), (74, 46), (60, 44), (60, 0)], 30, 0))]), 'rimpaint')
    W['nut'] = (outward(lathe([(58, 0), (58, 36), (92, 33), (96, 29), (96, 18), (84, 16), (84, 0)], 12, 0, 25)), 'red'); W['valve'] = (tube([(140, 0, 218), (128, 0, 212)], 4, 6), 'metal')
    return W
def brake():
    d = outward(lathe([(-20, 95), (-20, 190), (12, 190), (12, 95)], 48, 0)); h = outward(lathe([(-22, 0), (-22, 97), (16, 97), (30, 70), (30, 0)], 28, 0)); a = np.radians(np.linspace(-32, 32, 9)); c = [[(x, r*np.cos(t), r*np.sin(t)) for x, r in ((-46, 128), (38, 128), (44, 140), (44, 196), (34, 206), (-42, 206), (-50, 196), (-50, 140))] for t in a]; return {'disc': (d, 'metal'), 'bell': (h, 'black'), 'caliper': (loft(c), 'gold')}
def cockpit():
    add('tub', plate(sym([(0, -1000), (640, -760), (700, -600), (700, 700), (0, 700)]), 'top', 110, 8), 'interior')
    yb = np.linspace(-740, 1500, 24); zb = np.interp(yb, B.YB, B.ZB); xb = np.interp(yb, B.YB, B.XB); f = yb <= 700; yd, zd = yb[f], zb[f]
    add('tub', join([plate(np.r_[[(-900, 118)], [(700, 118)], np.c_[yd, zd-6][::-1], [(-900, 640)]], 'side', k*708-4, 8) for k in (1, -1)]), 'interior')     # door cards up to the window line
    ledge = grid(np.stack([np.c_[0*yb+700, yb, zb-6], np.c_[xb-4, yb, zb-1]])); ledge = ledge if ledge.N[0][2] > 0 else ledge.flip(); add('tub', ledge.both(), 'interior')
    bk = sym([(0, 118), (720, 118), (700, 780), (520, 1010), (0, 1060)]); add('tub', plate(bk, 'front', 690, 8), 'interior')
    add('tub', plate(sym([(0, 112), (704, 112), (704, 742), (0, 752)]), 'front', -885, 6), 'interior')      # firewall
    if 'windshield' in P:      # from the foot of the windscreen down to the dash
        g = P['windshield'][0].V; x = np.linspace(-690, 690, 25); e = np.array([g[k[g[k, 1].argmin()]] for k in (np.where(np.abs(g[:, 0]-v) < 40)[0] for v in np.clip(x, -600, 600))]); e = np.c_[x, e[:, 1:]-[10, 8]]
        c = grid(np.stack([e, np.c_[x, e[:, 1]+110, np.minimum(e[:, 2]-12, 772)]])); add('dash', c if c.N[12][2] > 0 else c.flip(), 'interior')
    dash = [[(-700, y, z-60), (700, y, z-60), (690, y, z-14), (640, y, z), (-640, y, z), (-690, y, z-14)] for y, z in ((-960, 780), (-700, 780), (-560, 760), (-520, 700))]; add('dash', loft(dash, ang=30), 'interior')
    add('cluster', loft([[(200+x*k, y, 742+z*k) for x, z in rrect(270, 110, 20)] for y, k in ((-560, 1), (-500, 1), (-490, .9))]), 'black'); add('cluster_screen', plate([(90, 706), (310, 706), (310, 778), (90, 778)], 'rear', -488, 1.5), 'screen')
    # driver on the left, as drawn with left-hand cockpit parts
    t = np.linspace(0, 2*np.pi, 33); c, u, v = np.array([200, -390, 700]), np.array([1., 0, 0]), np.array([0, .35, .94]); add('steering', join([tube([c+150*np.cos(a)*u+(118 if np.sin(a) < 0 else 105)*np.sin(a)*v for a in t], 14, 8), loft([[c+(x*u+z*v)*k+np.array([0, d, 0]) for x, z in rrect(170, 96, 22)] for d, k in ((-22, 1), (4, 1), (10, .9))]), tube([c+[0, -10, 0], (200, -560, 640)], 18, 8)]), 'black')
    # seat
    sec = lambda w, y, z, ny, nz, dep: [(200+x, y+ny*q, z+nz*q) for x, q in ((-w, dep), (-w+30, dep), (-w+46, 26), (w-46, 26), (w-30, dep), (w, dep), (w, -14), (-w, -14))]
    S = [sec(235, -230, 268, -.3, .95, 90), sec(240, -60, 230, 0, 1, 130), sec(240, 110, 215, 0, 1, 150), sec(235, 230, 250, -.7, .7, 150), sec(240, 300, 420, -1, .2, 150), sec(250, 340, 600, -1, .2, 150), sec(200, 370, 760, -1, .2, 90), sec(150, 395, 930, -1, .2, 120)]; add('seat', loft(S, ang=35), 'black')
    for x in (150, 250): add('belts', loft([[(x-24, y, z), (x+24, y, z), (x+24, y-4, z+3), (x-24, y-4, z+3)] for y, z in ((372, 772), (318, 740), (290, 600), (255, 440), (190, 300), (60, 262))]), 'red')
    add('belts', loft([[(x, y-24, z), (x, y+24, z), (x, y+24, z+4), (x, y-24, z+4)] for x, y, z in ((10, 40, 340), (120, 40, 268), (280, 40, 268), (390, 40, 340))]), 'red')
    # roll cage
    r = 21; hoop = [(640, 560, 118), (650, 560, 700), (560, 560, 930), (470, 560, 1030), (0, 560, 1048), (-470, 560, 1030), (-560, 560, 930), (-650, 560, 700), (-640, 560, 118)]; T = [hoop]
    for k in (1, -1): T += [[(k*470, 560, 1030), (k*478, 100, 1040), (k*490, -160, 1010), (k*600, -540, 850), (k*650, -700, 740), (k*660, -720, 118)], [(k*650, 560, 560), (k*670, -700, 330)], [(k*650, 560, 330), (k*670, -700, 560)], [(k*600, 560, 200), (-k*470, 560, 1020)]]
    T += [[(-490, -165, 1010), (0, -190, 1030), (490, -165, 1010)], [(-470, 540, 1030), (475, -120, 1020)], [(470, 540, 1030), (-475, -120, 1020)]]
    add('roll_cage', join([tube(smoothp(t), r, 8) for t in T]), 'cage')
    # engine bay seen through the rear glass
    add('engine', plate(sym([(0, 710), (690, 710), (690, 1640), (0, 1640)]), 'top', 640, 8), 'black'); add('engine', loft([[(x*k, y, 700+z*k) for x, z in rrect(560, 170, 40)] for y, k in ((860, .8), (900, 1), (1400, 1), (1440, .8))]), 'interior')
    for k in (1, -1): add('engine', tube(smoothp([(k*240, 960, 800), (k*180, 1020, 850), (k*180, 1300, 850), (k*240, 1400, 780)]), 38, 10), 'metal')
def smoothp(p, n=3):
    p = np.array(p, float)
    for _ in range(2 if len(p) > 2 else 0): p = np.r_[p[:1], np.stack([p[:-1]*.8+p[1:]*.2, p[:-1]*.2+p[1:]*.8], 1).reshape(-1, 3)[1:-1], p[-1:]] if len(p) > 2 else p
    return p
COCKPIT = ('tub', 'dash', 'cluster', 'cluster_screen', 'steering', 'seat', 'belts', 'roll_cage', 'engine', 'lining')
DROP = {0: (), 1: ('joints', 'glass_seals', 'hood_pins', 'cluster', 'cluster_screen', 'belts', 'floor'), 2: ('glass_seals', 'hood_pins', 'lamp_rims', 'lamp_units', 'lamp_bulbs', 'lamp_floor', 'grille_bar', 'duct_vanes', 'filler_rings', 'filler_caps', 'antenna', 'wiper', 'mirror_glass', 'door_handles', 'hoop', 'tow_straps', 'tow_straps_front', 'exhaust_plates')+COCKPIT}
def build(lod=0):
    """-> body parts, wheel parts, brake parts. 0 close up, 1 middle distance, 2 far away"""
    SEG[0] = (1., .5, .3)[lod]; P.clear()
    if lod < 2: LOD.update(lv=1, gaps=False); cabin(); c = P['cabin'][0]; c = c.take(c.c()[:, 1] < 1650); P.clear(); add('lining', c.move(-14).flip(), 'interior')      # inside of the roof and pillars
    LOD.update(lv=1 if lod else 2, gaps=not lod); lower(); cabin(); aero(); wing(); small(); cockpit(); w, k = wheel(), brake(); SEG[0] = 1.
    if lod: w.pop('valve')
    return {n: v for n, v in P.items() if n not in DROP[lod]}, w, k
