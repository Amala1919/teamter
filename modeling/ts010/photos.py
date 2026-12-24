"""Where the cameras of the reference photographs stood, and how to read places off them.

python3 photos.py   solves every camera together with the place of the body's landmarks -> work/ts010/cams.pkl
                    known beforehand: wheelbase (published). Track, tyre and rim sizes are solved too. Prints how far each landmark misses, in px.
Then, from Python: lift() meets a sight line with a plane, hit() with the skin that body.py makes.
mm, front -Y, up +Z, x > 0 the car's left. Landmarks are kept for the left side; side -1 means the photograph shows the mirrored one.
The photographs are of 1993 Le Mans cars (36, 37) and, for the upper body, a 1992 car at Monza seen from the side."""
import paths, numpy as np, pickle
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
WB = 2750.; FY, RY = -WB/2, WB/2
# file and size of each photograph
PIC = {'J': ('Le_Mans-1993-06-20-036', (800, 420)), 'M': ('Le_Mans-1993-05-16-036', (790, 430)), 'F': ('Le_Mans-1993-05-16-037', (750, 403)),
       'T': ('Le_Mans-1993-06-20-037_T', (770, 435)), 'S': ('Monza-1992-04-26-007', (800, 420))}
SIZE = {k: v[1] for k, v in PIC.items()}
OBS = {   # photo -> (landmark, side, u, v)
'J': [('Fc',1,318.5,269.5),('Ft',1,317,231.7),('Fb',1,320,308.8),('Fl',1,289.8,272.9),('Fr',1,347.5,264.6),('Fg',1,320,316.5),
      ('Rc',1,645,231.5),('Rt',1,644,192.4),('Rb',1,645,271),('Rl',1,616.6,230),('Rr',1,674,228),('Rg',1,645,285),
      ('mir',1,338.5,194),('mir',-1,190.8,200),('sc',-1,358.8,145),('sc',1,381.8,145),('sct',1,369.5,138.4),('tri',1,150,263.3),
      ('hlF',1,171.3,295.8),('hlF',-1,55,297.2),('int',-1,70,308),('int',1,159,306.3),('int2',-1,62.5,307.5),('int2',1,169.2,305.4),
      ('winBR',1,425,211.2),('winTR',1,406.7,164.5),('pilT',1,368.3,172),('pilB',1,372,208),('dot',1,431.8,189),
      ('epTF',1,730.8,117),('epTR',1,763.7,114.5),('epBR',1,769,200),('epBF',1,702,196),('eph',1,755,181.7),
      ('ductF',1,460.6,256.3),('ductR',1,481.8,245.3),('door',1,430.4,251),('n36a',1,374.2,234.4),('n36b',1,409.2,284.4),('nda',1,419,228),('ndb',1,419,245),('fit',1,366.3,258.3),('sq',1,594.2,222.5)],
'M': [('Fc',1,87.8,215.5),('Fg',1,88,274),('Rc',1,426.5,228.2),('Rt',1,422.5,174.4),('Rb',1,432,282),('Rl',1,395,222),('Rr',1,458,237),('Rg',1,434,296),
      ('mir',1,168.2,119.6),('winBR',1,336,152.3),('winTR',1,352.5,86),('pilT',1,296,84.2),('pilB',1,279,151),('dot',1,357.2,125.3),
      ('epTF',1,520,79.6),('epTR',1,562,80),('epBR',1,571,206),('epBF',1,491,180),('eph',1,550,176.7),
      ('ductF',1,198,230),('ductR',1,246.7,216),('door',1,231,213),('n36a',1,137.8,181.8),('n36b',1,177.8,250),('nda',1,181,183.3),('ndb',1,181,202),('fit',1,129,213),('sq',1,366,207)],
'F': [('mir',-1,203.3,172.9),('mir',1,443.3,176),('sc',-1,351.6,124.3),('sc',1,389.3,124.3),('sct',1,370.5,117.8),('tri',1,273.2,241),
      ('hlF',1,346.7,276.7),('hlF',-1,175,270.8),('hlTi',1,363,232.5),('hlTi',-1,188,232.5),('hlTo',1,410,234),('hlTo',-1,131.7,226.7),
      ('int',-1,181.7,284.2),('int',1,332.5,286.7),('int2',-1,170.8,282),('int2',1,343.3,285.8),('wst',1,346.7,143),('wp',1,297.8,203.3)],
'T': [('Fc',-1,251,313),('Ft',-1,247,260),('Fb',-1,254,367),('Fl',-1,265,320),('Fr',-1,235,306),('Fg',-1,256,381),
      ('mir',-1,278.4,202.5),('mir',1,589.4,169.4),('tri',1,511,276),('hlF',-1,412.8,334.4),('hlF',1,661,306),('hlTi',-1,395.6,279.7),('hlTi',1,626.9,248.4),('hlTo',-1,300.3,290.6),('hlTo',1,711,246.9),
      ('int',-1,437.8,351.6),('int',1,641,328),('int2',-1,417.5,356),('int2',1,664.4,323.4),('wst',1,417.5,151.6),('wp',1,475,226.5)],
'S': [('Fc',-1,609.2,261.2),('Ft',-1,609,227.5),('Fb',-1,609,295),('Fl',-1,643.2,261.2),('Fr',-1,575.2,261.2),('Fg',-1,609,304),
      ('mir',-1,555,196),('winBR',-1,414,212.5),('winTR',-1,413.5,169),('pilT',-1,473.5,169),('pilB',-1,484,208),('sct',1,418,140)],
}
# first guesses for the landmarks, and which of them lie on the centre line
P0 = {'mir': (760, -800, 800), 'sc': (130, -250, 990), 'sct': (0, -250, 1040), 'tri': (0, -1950, 470), 'hlF': (480, -2200, 320), 'hlTi': (460, -1850, 530), 'hlTo': (820, -1850, 500), 'int': (330, -2380, 250), 'int2': (430, -2380, 240),
      'winBR': (640, 200, 720), 'winTR': (470, 150, 950), 'pilT': (480, -350, 950), 'pilB': (640, -420, 720), 'dot': (640, 330, 780), 'epTF': (900, 1850, 1000), 'epTR': (900, 2250, 1010), 'epBR': (900, 2300, 480), 'epBF': (900, 1700, 500), 'eph': (900, 2150, 600),
      'ductF': (950, -150, 330), 'ductR': (950, 50, 420), 'door': (950, -200, 350), 'n36a': (940, -750, 520), 'n36b': (940, -550, 280), 'nda': (940, -350, 560), 'ndb': (940, -350, 470), 'fit': (970, -850, 420), 'sq': (920, 900, 520), 'wst': (0, -700, 960), 'wp': (200, -1200, 700)}
CENTRE = ('sct', 'tri', 'wst')
# cameras: azimuth from the car's front towards its left, elevation, distance, focal length in px (rough)
C0 = {'J': (52, 5, 25000, 3900), 'M': (122, 6, 22000, 3500), 'F': (3, 8, 30000, 5000), 'T': (-38, 16, 7000, 1100), 'S': (-90, 7, 40000, 5600)}
# wheel parameters: x of the rim lip (front, rear), tyre radius, rim lip radius
W0 = np.array([945., 930., 315., 345., 236., 249.]); WS = np.array([22., 22., 4., 4., 5., 5.])
names = list(P0); ph = list(C0)
def known(n, w):
    xf, xr, rf, rr, lf, lr = w
    x, y, r, l = (xf, FY, rf, lf) if n[0] == 'F' else (xr, RY, rr, lr)
    return {'c': (x, y, r), 't': (x, y, r+l), 'b': (x, y, r-l), 'l': (x, y-l, r), 'r': (x, y+l, r), 'g': (x-15, y, 0)}[n[1]]
def is_wheel(n): return len(n) == 2 and n[0] in 'FR' and n[1] in 'ctblrg'
def cam0(k):
    az, el, d, f = C0[k]; a, e = np.radians([az, el]); c = np.array([np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)])*d+[0, 0, 450]; z = np.array([0, 0, 450.])-c; z /= np.linalg.norm(z); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(z, x); r = np.stack([x, y, z]); return np.r_[R.from_matrix(r).as_rotvec(), r@-c/1000, np.log(f/1000)]
def proj(c, X, k):
    q = R.from_rotvec(c[:3]).apply(X)/1000+c[3:6]; f = np.exp(c[6])*1000; w, h = SIZE[k]; return np.c_[f*q[:, 0]/q[:, 2]+w/2, f*q[:, 1]/q[:, 2]+h/2]
def unpack(v):
    n = 7*len(ph); m = len(names)*3; return {k: v[7*i:7*i+7] for i, k in enumerate(ph)}, dict(zip(names, v[n:n+m].reshape(-1, 3)*1000)), v[n+m:]*WS+W0
def points(L, w, k): return np.array([np.array(known(n, w) if is_wheel(n) else L[n])*[s, 1, 1] for n, s, _, _ in OBS[k]], float)
def res(v):
    C, L, w = unpack(v); out = []
    for k in ph:
        o = np.array([(a, b) for *_, a, b in OBS[k]]); e = (proj(C[k], points(L, w, k), k)-o)/2.5; out.append(e.ravel())
    pri = [(L[n]-np.array(P0[n]))/350 for n in names]; ex = [(w-W0)/WS]
    for k in ph: az, el, d, f = C0[k]; ex.append([np.log(np.linalg.norm(C[k][3:6])*1000/d)/.6])
    mid = [L[n][0]/8 for n in CENTRE]+[max(0., abs(L[n][0])-990)/10 for n in names]      # nothing is wider than the published 2000
    return np.concatenate(out+[np.concatenate(pri)*.35]+ex+[mid])
_CAMS = None
def cams():
    global _CAMS
    if _CAMS is None: _CAMS = pickle.load(open(paths.W+'cams.pkl', 'rb'))
    return _CAMS[0]
def ray(k, u, v):
    c = cams()[k]; r = R.from_rotvec(c[:3]).inv(); w, h = SIZE[k]; f = np.exp(c[6])*1000; return r.apply(-c[3:6])*1000, r.apply([(u-w/2)/f, (v-h/2)/f, 1.])
def lift(k, u, v, **p):
    """lift('J',u,v,x=0): where the sight line through a pixel meets a plane"""
    o, d = ray(k, u, v); (a, val), = p.items(); i = 'xyz'.index(a); t = (val-o[i])/d[i]; return (o+d*t).round(0)
_SKIN = None
def hit(k, uv):
    """pixels -> (|x|, y, z) on the uncut skin"""
    global _SKIN
    if _SKIN is None:
        import body as B; from mathutils.bvhtree import BVHTree; J = B.surface(B.skin(), 3); J = J.both(); _SKIN = BVHTree.FromPolygons(J.V.tolist(), J.F.tolist())
    out = []
    for u, v in uv: o, d = ray(k, u, v); h = _SKIN.ray_cast(tuple(o), tuple(d))[0]; out.append([np.nan]*3 if h is None else [abs(h[0]), h[1], h[2]])
    return np.array(out)
def px(k, X):
    c = cams()[k]; q = R.from_rotvec(c[:3]).apply(np.atleast_2d(X))/1000+c[3:6]; f = np.exp(c[6])*1000; w, h = SIZE[k]; return np.c_[f*q[:, 0]/q[:, 2]+w/2, f*q[:, 1]/q[:, 2]+h/2]
if __name__ == '__main__':
    v = np.concatenate([cam0(k) for k in ph]+[np.array(P0[n], float)/1000 for n in names]+[np.zeros(6)]); n = 7*len(ph)
    f1 = lambda c: res(np.r_[c, v[n:]]); r = least_squares(f1, v[:n], loss='soft_l1', x_scale='jac', max_nfev=400); v[:n] = r.x
    r = least_squares(res, v, loss='soft_l1', x_scale='jac', max_nfev=900); C, L, w = unpack(r.x)
    for k in ph:
        o = np.array([(a, b) for *_, a, b in OBS[k]]); e = proj(C[k], points(L, w, k), k)-o; q = R.from_rotvec(C[k][:3]).inv().apply(-C[k][3:6])
        print(k, 'rms %.1f px' % np.sqrt((e**2).sum(1).mean()), 'camera m', q.round(1), 'f', round(float(np.exp(C[k][6])*1000)), 'worst', [(OBS[k][i][0], OBS[k][i][1], *[float(t) for t in e[i].round(1)]) for i in np.argsort(-np.hypot(*e.T))[:5]])
    print('wheels: x of lip F R, tyre radius F R, lip radius F R', w.round(0))
    for a in names: print('%-6s' % a, L[a].round(0))
    pickle.dump((C, L, SIZE, w), open(paths.W+'cams.pkl', 'wb'))
