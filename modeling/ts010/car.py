"""The body with everything cut into it. P: {name: (Mesh, material)}, millimetres, front -Y, up +Z, +X = the car's left."""
import numpy as np, shapely
from shapely.geometry import box
from mesh import *
from shapes import *
import body as B
FY, RY = -1375., 1375.; TF, TR = 825., 735.; RF, RR = 305., 345.      # axles, half tracks, tyre radii
LOD = {'lv': 2, 'gaps': True}
P = {}
def add(n, m, mat): P[n] = (join([P[n][0], m]) if n in P else m, mat)
SIDE = lambda c, n: np.abs(n[:, 0]) > .2
OUT = lambda x, k=.2: (lambda c, n: (np.abs(c[:, 0]) > x) & (n[:, 0]*np.sign(c[:, 0]) > k))     # faces of the outer side only
TOP = lambda c, n: n[:, 2] > .15
FRONT = lambda c, n: n[:, 1] < -.12
REAR = lambda c, n: n[:, 1] > .3
def joint(m, l, v, s, closed=False, w=4.):
    if not LOD['gaps']: return m
    m, g = gap(m, l, v, s, w=w, closed=closed); add('joints', g, 'black') if g is not None else None; return m
def ring(r, h=5): return outward(lathe([(-3, r-1), (h, r+1), (h+1, r+6), (0, r+9), (-4, r+8), (-3, r-1)], 24))
# outlines. side: (y, z)  top: (x, y)  front and rear: (x, z)
ARCH_F = shapely.union_all([disc(-1385, 305, 340, 24), box(-1725, -50, -1045, 305)])
ARCH_R = shapely.union_all([disc(1380, 345, 370, 24), box(1010, -50, 1750, 345)])
SCREEN = "0,-1466* 150,-1458 270,-1430 380,-1345 455,-1180 488,-1000 490,-830 468,-680 425,-628 320,-692 165,-780 0,-805*"
DOORGLASS = "-30,582* -38,868* -200,884 -425,872* -485,602* -260,590"
QUARTER = "-540,604* -492,872* -620,880 -720,852 -860,792 -900,722* -720,650*"
LAMP = "505,216* 640,212 780,224 870,244 915,272* 922,340 910,400 872,434 800,450 650,452 560,442 520,415* 508,320"
NACA = "-318,214* -270,296 -170,338 -82,354* -66,262 -80,172* -230,164 -296,186"
DOOR = "-575,600 -566,470 -520,372 -440,330 -325,308 -205,315 -95,365 -10,447 45,515 90,575"
def lamps(g):
    """two round lamps behind each cover, set upright"""
    f = caster(g)
    for k in (1, -1):
        for x, z, r in ((628, 330, 62), (778, 338, 58), (560, 275, 28), (868, 330, 30)):
            h = [f((k*x+(r+4)*np.cos(t), -4000, z+(r+4)*np.sin(t)), (0, 1, 0)) for t in np.linspace(0, 2*np.pi, 13)[:-1]]
            o = np.array([k*x, max(q[0][1] for q in h if q is not None)+36, z])
            add('lamp_units', turn(lathe([(-16, 0), (-12, r*.42), (0, r*.66), (16, r*.9), (24, r), (20, r+5), (-70, r+5)], 26), (0, -1, 0)).shift(o), 'chrome'); add('lamp_bulbs', turn(outward(lathe([(-16, 0), (-12, r*.34), (8, r*.34), (17, r*.2), (19, 0)], 18)), (0, -1, 0)).shift(o), 'light')
def shell():
    """the whole skin, openings and joints"""
    m = B.surface(B.skin(), LOD['lv']); LOD['cast'] = caster(m); LOD['full'] = m
    for arch, nm, x, k in ((ARCH_F, 'arch_f', 840, .2), (ARCH_R, 'arch_r', 800, .42)):
        m, _, w = opening(m, arch, 'side', OUT(x, k), 30); add(nm, w, 'paint')
    # headlamps: glass in the skin, a dark housing behind it
    r_, I = split(m, both(smooth(LAMP)), 'front', lambda c, n: FRONT(c, n) & (c[:, 1] < -1750)); g = r_.take(I)
    d = np.maximum(-1880-r_.V[:, 1], 0)*1.0+55
    add('lamp_rims', wall(r_, rim(r_, I), 7), 'black'); add('lamp_floor', wall(r_, rim(r_, I), d, (0, 1, 0)), 'silver'); add('lamp_glass', g.move(-1.5), 'lens')
    f = Mesh(r_.V+np.c_[0*d, d, 0*d], r_.F, r_.N).take(I); add('lamp_floor', Mesh(f.V, f.F), 'silver'); lamps(g); m = r_.take(~I)
    # intakes on the front face
    for q, nm in ((rnd(box(-432, 58, 432, 140), 14), 'mid'), (both(rnd(box(522, 58, 660, 140), 14)), 'side')):
        m, g, w = opening(m, q, 'front', lambda c, n: (n[:, 1] < -.3) & (c[:, 1] < -2150), 150, (0, 1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, 132, 0)), 'mesh')
    # the small triangular duct on the nose
    m, g, w = recess(m, rnd([(-62, -1878), (62, -1878), (0, -2040)], 6), 'top', TOP, lambda V: 40*np.clip((V[:, 1]+2040)/162, 0, 1)+.4); add('openings', w, 'black'); add('openings', g, 'black')
    # windscreen and side windows. The screen wraps round to the middle pillar, so what is inside its outline from above and what is inside
    # the front side outline become one pane, cut in one go
    top = mid(smooth(SCREEN)); tsel = lambda c, n: (n[:, 2] > .1) & (c[:, 1] < -400) & (c[:, 2] > 520)
    front = as_poly(smooth(QUARTER)); ssel = lambda c, n: (np.abs(n[:, 0]) > .08) & (np.abs(c[:, 0]) < 640) & (np.abs(c[:, 0]) > 250) & (c[:, 2] > 560)
    r_, _ = split(m, top, 'top', tsel); r_, I = split(r_, front, 'side', ssel); c = r_.c()
    I = I | (tsel(c, r_.fn()) & shapely.contains_xy(top, c[:, 0], c[:, 1])); g = r_.take(I); add('glass_seals', wall(r_, rim(r_, I), 6), 'black'); m = r_.take(~I)
    # the white strip along the top of the screen
    u = np.linspace(0, 365, 25); edge = -805+165*(u/400)**2.2; band = mid(np.r_[np.c_[u, edge+60], np.c_[u, edge-92][::-1]]); g, I = split(g, band, 'top', lambda c, n: n[:, 2] > .3); add('band_top', g.take(I).move(-3), 'paint'); add('windshield', g.take(~I).move(-3), 'glass')
    m, g, w = opening(m, as_poly(smooth(DOORGLASS)), 'side', lambda c, n: (np.abs(n[:, 0]) > .25) & (np.abs(c[:, 0]) < 640) & (c[:, 2] > 560), 7); add('glass_seals', w, 'black'); add('door_glass', g.move(-4), 'glass')
    # louvres on top of the front fenders
    for y in (-1610, -1545, -1480, -1415, -1350):
        half = 105 if y > -1600 else 90
        m, g, w = recess(m, both(rnd(box(760-half, y-13, 760+half, y+13), 12)), 'top', lambda c, n: (n[:, 2] > .5) & (c[:, 1] < -1000), lambda V: 0*V[:, 0]+16); add('openings', w, 'black'); add('openings', g, 'black')
    # inlet in the side behind the door, slots ahead of the rear wheel, round vent behind the window
    m, g, w = opening(m, as_poly(smooth(NACA)), 'side', OUT(850), 70); add('openings', w, 'black'); add('grille_mesh', g.move(-62), 'mesh')
    for k, y in enumerate((760, 825, 890, 955)):
        m, g, w = opening(m, rnd([(y, 182), (y+30, 182), (y+44, 338), (y+14, 338)], 10), 'side', OUT(820), 24); add('openings', w, 'black'); add('openings', g.move(-22), 'black')
    m, g, w = opening(m, disc(70, 724, 30), 'side', lambda c, n: (np.abs(n[:, 0]) > .2) & (np.abs(c[:, 0]) < 640), 30); add('openings', w, 'black'); add('openings', g.move(-28), 'black')
    for s in (1, -1):
        h = LOD['cast']((s*2000, 70, 724), (-s, 0, 0))
        if h is not None: add('vent_rings', turn(ring(31, 4), h[1]*np.sign(h[1][0])*s).shift(h[0]), 'metal')
    # tail panel
    m, g, w = opening(m, rnd(box(-690, 322, 690, 432), 16), 'rear', lambda c, n: (n[:, 1] > .5) & (c[:, 1] > 1800), 20, (0, -1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, -18, 0)), 'mesh')
    for s in (1, -1):
        for xl in (772, 862): add('tail_lamps', turn(outward(lathe([(-10, 0), (-10, 34), (4, 34), (9, 26), (10, 0)], 20)), (0, 1, 0)).shift((s*xl, 1917, 385)), 'redlens')
    # joints: doors, the lids of the front and rear bodywork
    for l, v, sel in ((line(DOOR), 'side', OUT(600)), (line("0,-1500 160,-1492 310,-1462 430,-1372 500,-1200 535,-1010 560,-900 700,-820 960,-800"), 'top', TOP), (line("0,-1500 -160,-1492 -310,-1462 -430,-1372 -500,-1200 -535,-1010 -560,-900 -700,-820 -960,-800"), 'top', TOP),
                      (line("-800,330 -550,240 -330,205 0,195 330,205 550,240 800,330"), 'top', TOP), (line("120,640 180,480 180,300 150,140 120,60"), 'side', OUT(600))): m = joint(m, l, v, sel)
    add('shell', m, 'paint')
