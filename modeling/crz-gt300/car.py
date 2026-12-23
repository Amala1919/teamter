"""Every part of the car. parts() -> {name: (Mesh, material)}, millimetres, front -Y, up +Z."""
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.affinity import scale, translate
from mesh import *
from views import side, front, rear, top, smooth, pts, FY, RY
import body as B
AZ, AR = 355., 378.
LOD = {'lv': 2, 'gaps': True}
P = {}
def add(n, m, mat): P[n] = (join([P[n][0], m]) if n in P else m, mat)
def sym(q): q = as_poly(q); return shapely.union_all([q, scale(q, -1, 1, origin=(0, 0))]).buffer(.05)
def half(view, s): q = view(smooth(s, closed=False)); return sym(np.r_[q, [[-.02, q[-1][1]], [-.02, q[0][1]]]])
def poly(view, s): return as_poly(view(smooth(s)))
def both(q): q = as_poly(q); return shapely.MultiPolygon([q, scale(q, -1, 1, origin=(0, 0))])
SIDE = lambda c, n: np.abs(n[:, 0]) > .25
TOP = lambda c, n: n[:, 2] > .2
FRONT = lambda c, n: n[:, 1] < -.12
REAR = lambda c, n: n[:, 1] > .1
def net(m, d): return m.move(-d)
# =============================================================== lower body
def lower():
    m = B.surface(B.body(), LOD['lv'])
    foot = np.array([(x-22, y) for x, y in zip(B.XB, B.YB)]); front_ = np.array([(x*f, B.YC[0]+(B.YB[0]-B.YC[0])*f**2.4+30) for x, f in ((720, t) for t in np.linspace(0, .97, 14))]); hole = sym(np.r_[front_, foot, [(500, 1800), (0, 1830)]])
    r, I = split(m, hole, 'top', lambda c, n: (n[:, 2] > .2) & (c[:, 2] > 600)); m = r.take(~I)
    # wheel arches: circle above the axle, straight below it
    for y in (FY, RY):
        a = Point(y, AZ).buffer(AR, quad_segs=24).union(box(y-AR, -50, y+AR, AZ)); m, _, w = opening(m, a, 'side', lambda c, n: np.abs(c[:, 0]) > 640, 30); add('arch_lips', w, 'paint')
    # panel joints
    hood = top(smooth("839,563 841,540 847,517 856,502 868,493* 852,490 835,493 800,500 757,507* 752,516 750,535 750,563", closed=False)); hood = np.r_[hood, (hood*[-1, 1])[::-1][1:-1]]
    for line, v, s in ((hood, 'top', TOP), (np.array([(800, 512), (1000, 512)]), 'front', lambda c, n: (n[:, 1] < -.3) & (c[:, 0] > 0)), (np.array([(-800, 512), (-1000, 512)]), 'front', lambda c, n: (n[:, 1] < -.3) & (c[:, 0] < 0)),
                       (side(smooth("256,556 253.5,575 253,595 256,614 261,632", closed=False)), 'side', SIDE),
                       (side(smooth("443,530 444.5,548 444,562 440,578 430,600 418,618 405,630", closed=False)), 'side', lambda c, n: np.abs(n[:, 0]) > .06),
                       (side(smooth("553,549 551,558", closed=False)), 'side', SIDE)):
        if not LOD['gaps']: break
        m, g = gap(m, line, v, s, closed=v == 'top'); add('joints', g, 'black') if g is not None else None
    # headlamps
    L = both(front(smooth("200,232* 225,235.5 250,239.5* 256,251 262,266* 241,262 220,257 207,252 201,246")))
    m, g, w = opening(m, L, 'front', FRONT, 66); add('lamp_glass', g.move(-1.5), 'lens'); add('lamp_rims', w, 'black'); add('lamp_floor', g.move(-60), 'lampbase'); lamps(g)
    # main grille with its rim, side ducts
    G = half(front, "352,260.5* 318,261 284,262.5 280,265 284,281 291,298 301,310.5 315,316 334,317 352,317*"); m, g, w = opening(m, G, 'front', FRONT, 70, (0, 1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, 66, 0)), 'mesh')
    bar = half(front, "352,268* 283,268* 289,289.5* 352,289.5*"); r, I = split(g, bar, 'front'); q = r.take(I); add('grille_bar', join([q.shift((0, 16, 0)), wall(r, rim(r, ~I), 40, (0, 1, 0)).shift((0, 16, 0)).flip()]), 'carbon')
    D = both(front(smooth("232.5,293.5* 281,301.5* 300,318* 298,327* 232.5,332.5*"))); m, g, w = opening(m, D, 'front', FRONT, 90, (0, 1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, 86, 0)), 'mesh')
    for x in (505, 610): s = [plate([(k*x-3, 70), (k*x+3, 70), (k*x+3, 270), (k*x-3, 270)], 'front', -2040, 90) for k in (1, -1)]; add('duct_vanes', join(s), 'carbon')
    # hood louvres: the skin between the slots drops at its front edge
    V = both(top(pts("777,505 829,495 823,524 771,537"))); m, g, w = opening(m, V, 'top', TOP, 55, (0, 0, -1)); add('openings', w, 'paint'); add('openings', g.shift((0, 0, -55)), 'black')
    for a in ("788,502 798,500.5 791,530.5 781,533.5", "805,499 815,497.5 808,526.5 798,529.5", "822,496.5 829,495 823,524 815,526"):
        for q in shapely.get_parts(both(top(pts(a)))):
            r, I = split(g, q, 'top'); s = r.take(I); xs = np.sort(np.array(q.exterior.coords)[:4, 1]); t = np.clip((s.V[:, 1]-(q.centroid.y-40))/80, 0, 1); n = s.N-np.c_[0*t, .375*s.N[:, 2], 0*t]; s = Mesh(s.V-np.c_[0*t, 0*t, 30*(1-t)], s.F, n/np.linalg.norm(n, axis=1)[:, None]); add('louvres', s, 'paint')
    # slot ahead of the rear wheel
    S = poly(side, "456,557* 464,559 463.5,568 459,582 450,600 440,615 431,626* 436,612 445,595 453,578 457.5,566"); m, g, w = opening(m, S, 'side', SIDE, 70); add('openings', w, 'paint'); add('openings', g.move(-66), 'black')
    # rear: plate recess, wheel-house vents, tunnel
    R = half(rear, "997,234.5* 1046,234.5 1055,238 1054,250 1048,265 1036,270 997,270.5*"); m, g, w = opening(m, R, 'rear', REAR, 20, (0, -1, 0)); add('recess', w, 'paint'); add('recess', g.shift((0, -20, 0)), 'paint')
    for s in ("1139,226* 1162,225* 1160.5,272* 1141,273*", "1142,279* 1159,279* 1156,309* 1140,306*"):
        m, g, w = opening(m, both(rear(pts(s))), 'rear', REAR, 60, (0, -1, 0)); add('openings', w, 'black'); add('grille_mesh', g.shift((0, -56, 0)), 'mesh')
    T = half(rear, "997,279* 1080,279.5 1097,283 1106,293 1110,308* 1112,330* 997,330*"); m, _, w = opening(m, T, 'rear', REAR, 40, (0, -1, 0)); add('openings', w, 'black')
    add('plate', plate([(-121, 436), (121, 436), (121, 575), (-121, 575)], 'rear', 1921, 3).take(slice(None)), 'paint')
    add('body', m, 'paint')
def lamps(g):
    for k in (1, -1):
        for x, z, r in ((640, 505, 52), (752, 523, 46), (560, 478, 34)):
            t = g.V[np.argmin(np.hypot(g.V[:, 0]-k*x, g.V[:, 2]-z))]; c = lathe([(-6, 0), (0, r*.45), (2, r*.5), (20, r*.86), (24, r), (0, r+3), (-20, r+3)], 24, 1); n = Mesh(c.V*[1, -1, 1], c.F[:, ::-1], c.N*[1, -1, 1]); add('lamp_units', n.shift((k*x, t[1]+62, z)), 'chrome')
            add('lamp_bulbs', outward(lathe([(-16, 0), (-13, r*.3), (0, r*.46), (4, 0)], 20, 1)).shift((k*x, t[1]+58, z)), 'light')
# =============================================================== cabin
def cabin():
    m = B.surface(B.cabin(), LOD['lv']); rail = np.c_[B.XR, B.YR, B.ZR]
    i = slice(0, 6); a = np.c_[rail[i, 0]-26, rail[i, 1]+6]; t = np.linspace(0, 1, 12)[::-1]; base = np.c_[a[0, 0]*t, -1094+46+(a[0, 1]+1094-46)*t**2.4]; roof = np.c_[a[-1, 0]*t[::-1], -262+(a[-1, 1]+262)*t[::-1]**2.2]
    WS = sym(np.r_[roof, a[::-1][1:-1], base]).buffer(-14).buffer(14)
    DG = poly(side, "314,541* 325,524 336,511 345,507.5 362,505 395,503.5 420,503.5 428,505 428.5,514 424,534.5*"); QL = poly(side, "267,543* 292,530.5 321,515* 309,541.5*")
    BG = half(top, "1117,563* 1117,512 1119,506 1125,505 1165,507 1203,511 1209,515 1212,540 1213,563*"); RW = half(rear, "997,167* 1040,168.5 1066,172 1079,179 1078,192 1070,198 1040,197.5 997,197*")
    LT = both(rear(smooth("1096,181* 1110,191 1125,202.5 1137,213* 1135,218 1128,219.5* 1105,220 1081,220.5* 1089,206 1094,193")))
    for n, q, v, s, mt in (('windshield', WS, 'top', TOP, 'glass'), ('door_glass', DG, 'side', SIDE, 'glass'), ('door_glass', QL, 'side', SIDE, 'glass'), ('rear_glass', BG, 'top', TOP, 'glass'), ('rear_window', RW, 'rear', REAR, 'darkglass')):
        m, g, w = opening(m, q, v, s, 7); add('glass_seals', w, 'black')
        if n == 'windshield':      # sun strip: yellow below, white above
            for nm, c0, c1 in (('band_white', 951, 990), ('band_yellow', 939, 951)): c = lambda u, d: [(x, top((u, 0))[1]+90*(x/560)**2+d) for x in np.linspace(-700, 700, 15)]; g, I = split(g, np.r_[c(c0, 0), c(c1, 0)[::-1]], 'top'); add(nm, g.take(I).move(-4), 'paint'); g = g.take(~I)
        add(n, g.move(-4), mt)
    m, g, w = opening(m, LT, 'rear', lambda c, n: (n[:, 1] > .04) & (c[:, 1] > 1300), 16); add('lamp_rims', w, 'black'); r, I = split(g, box(-900, rear((0, 213))[1], 900, rear((0, 202.5))[1]), 'rear'); add('tail_lamps', r.take(~I).move(-2), 'redlens'); add('tail_lamps_clear', r.take(I).move(-4), 'clearlens')
    for line, v, s in ((side(smooth("437,498 440.5,518 443,534 444,545", closed=False)), 'side', SIDE), (np.array([(-540, 905), (540, 905)]), 'top', TOP), (side(smooth("258,549 285,531 315,511 338,500 365,496.5 400,496 437,498.5", closed=False)), 'side', SIDE)):
        if not LOD['gaps']: break
        m, g = gap(m, line, v, s, w=3.2); add('joints', g, 'black') if g is not None else None
    # round fillers: quarter window and rear fender
    for u, w_, ro in ((462, 522.5, 60), (532.5, 535.5, 56)):
        c = side((u, w_)); q = Point(*c).buffer(ro, quad_segs=8); m, g, w = opening(m, q, 'side', SIDE, 46); add('openings', w, 'black')
        for k in (1, -1):
            e = g.take(g.c()[:, 0]*k > 0); o = e.V.mean(0); n = e.N.mean(0); n /= np.linalg.norm(n); ring = lathe([(-34, ro*.45), (-8, ro*.52), (5, ro*.62), (7, ro*.74), (3, ro*.86), (-14, ro*.88)], 24, 0); u_ = np.cross([0, 0, 1.], n); u_ /= np.linalg.norm(u_); R = np.stack([n, u_, np.cross(n, u_)]); f = lambda M: Mesh(M.V@R+o, M.F, M.N@R)
            add('filler_rings', f(ring), 'metal'); add('openings', e.move(-44), 'black'); add('openings', e.move(-52).flip(), 'black'); add('openings', w.take(w.c()[:, 0]*k > 0).flip(), 'black'); add('filler_caps', f(outward(lathe([(-26, 0), (-26, ro*.5), (-33, ro*.5), (-33, 0)], 20, 0))), 'mesh')
    xb = np.interp(m.c()[:, 1], B.YB, B.ZB); f = m.fn(); hid = (m.c()[:, 2] < xb-60) & (np.abs(m.c()[:, 0]) > 560) & (m.c()[:, 1] < 1500); add('cabin', m.take(~hid), 'paint')
