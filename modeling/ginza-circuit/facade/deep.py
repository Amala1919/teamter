"""walls behind the fronts which a driver sees: set-back windows with rooms, joints, pipes and lit sign frames on blind walls"""
import numpy as np, shops
from kit import Kit
WALL = dict(light=('white', 'twhite', 'panel', 'plaster'), mid=('grey', 'conc', 'tgrey', 'rough'), dark=('concd', 'tdark', 'dark', 'roughd'), warm=('pale', 'cream', 'warm'), brown=('tbrown', 'terra', 'tbrown'), one=('tbrown', 'terra'), cool=('panelb', 'tgrey'))
def kit(O, t, n, a, b, zt, seed):
    p0, p1 = O+a*t, O+b*t; return Kit(dict(p0=p0.tolist(), p1=p1.tolist(), n=[float(n[0]), float(n[1])], len=float(b-a), b='deep', id=int(seed), z0=0., z1=float(zt)), float(zt), 1)
def windows(k, z0, z1, mt, ti, dist, free=9., pal=None):
    """floors of set-back glass between piers; cheap: 4 triangles a window, one box a pier"""
    r = k.r; L = k.L; v0, v1 = z0-k.z, z1-k.z; P = str(r.choice(WALL[ti])) if mt != 'far_glass' else str(r.choice(['panelb', 'dark', 'fgrey'])); fh = float(r.uniform(3.5, 4.)); n = max(1, int(round((v1-.9-v0)/fh))); F = np.linspace(v0, v1-.9, n+1); fh = F[1]-F[0]
    kind = 'glass' if mt == 'far_glass' else 'strip' if mt == 'far_strip' else 'grid'; bay = dict(glass=1.7, strip=5.4, grid=float(r.choice([2.6, 3.0, 3.4])))[kind]; pw = dict(glass=.09, strip=.45, grid=bay*float(r.choice([.34, .42, .5])))[kind]; po = dict(glass=.14, strip=-.12, grid=float(r.choice([.0, .1, .22])))[kind]+.0; d = dict(glass=.1, strip=.32, grid=.3)[kind]; ws = dict(glass=.74, strip=.52, grid=float(r.choice([.48, .56, .66])))[kind]
    if po == 0: po = .012
    d = max(.015, min(d, free-.03)); P = pal if pal and mt != 'far_glass' else P
    m = max(1, int(round(L/bay))); X = np.linspace(0, L, m+1); S = 'gdark' if kind == 'glass' else P if r.random() < .7 else 'fgrey'; k.plit = float(r.uniform(.42, .62)); k.use = 'office'; y = v0
    for f in range(n):
        c = F[f]+fh*(1-ws)*.62; e = c+fh*ws; k.face(0, y, L, c, 0, S); k.q((0, e, -d), (L, e, -d), (L, e, 0), (0, e, 0), S); y = e
        if c < 8: k.q((0, c, 0), (L, c, 0), (L, c, -d), (0, c, -d), S)
        for i, (a, b) in enumerate(zip(X, X[1:])):
            U = np.linspace(a+pw/2, b-pw/2, 4) if kind == 'strip' else [a+pw/2, b-pw/2]; k.panes(U, c, e, -d, *k.lit(f, a))
            if dist < 70 and kind != 'glass':
                for u in (U[1:-1] if kind == 'strip' else [(a+b)/2]): k.face(u-.03, c, u+.03, e, -d+min(.03, d*.6), 'fblack')
    k.face(0, y, L, v1, 0, P)
    for u in X: a, b = max(0, u-pw/2), min(L, u+pw/2); Q = P if kind != 'glass' else 'fgrey'; e = 'u' if u == 0 else 'U' if u == L else ''; (a < b) and k.box(a, v0, -d, b, v1, po, Q, 'wvV'+e); (e and po > 0) and k.box(a, v0, 0, b, v1, po, Q, 'wWvV'+('U' if e == 'u' else 'u'))      # the outer side lies in the plane of the next wall: only the part that stands out
def blind(k, z0, z1, dist, sign):
    """plain party wall: joints, down pipe, stair windows, a lit sign frame high up"""
    r = k.r; L = k.L; v0, v1 = z0-k.z, z1-k.z; H = v1-v0; fh = float(r.uniform(3.3, 3.8))
    for y in np.arange(v0+fh, v1-1, fh): k.face(0, y-.02, L, y+.02, .005, 'fgrey')
    if L < 2.5: return
    n = max(1, int(round(L/float(r.uniform(2.6, 4.2))))); [k.face(u-.012, v0, u+.012, v1, .005, 'fgrey') for u in np.linspace(0, L, n+1)[1:-1]]
    if L < 5: a, b = .3, L-.3
    e = 1 if r.random() < .5 else -1; s = .35 if e > 0 else L-.35; L > 5 and shops.pipe(k, s, v0, v1-.3, .1); X = L/2
    if L > 5 and r.random() < .7:
        u = 1.5 if e > 0 else L-1.5; k.plit = .5
        for f, y in enumerate(np.arange(v0+1.1, v1-2, fh)): k.box(u-.42, y, 0, u+.42, y+1.05, .05, 'fgrey', 'wW'); k.frame(u-.42, u+.42, y, y+1.05, .0, 'fgrey', .06, .06); k.panes([u-.37, u+.37], y+.05, y+1., .03, *k.lit(f, u))
        a, b = (2.4, L-.5) if e > 0 else (.5, L-2.4)
    elif L > 5: a, b = (.8, L-.5) if e > 0 else (.5, L-.8)
    w = min(b-a, 11.)
    if sign and w > 1.3 and H > 7:
        wide = w > 6 and r.random() < .6; h = min(w*.52 if wide else w*1.5, H*.5, 13.); w = h/.52 if wide else h/1.5; c = v1-1.2-h; m = (a+b)/2; shops.poster(k, m-w/2, m+w/2, c, c+h, 0., float(r.choice([1.7, 2.4, 3.])), 'fgrey', .2, kinds=('billboard', 'wide') if wide else ('vertical', 'poster', 'ad'))
        for u in np.arange(m-w/2+.8, m+w/2-.3, 2.2): k.box(u-.03, c+h+.05, .2, u+.03, c+h+.1, 1., 'fgrey', 'w'); k.face_down(u-.12, u+.12, c+h+.04, .85, 1.05, 'lamp', 14.)
