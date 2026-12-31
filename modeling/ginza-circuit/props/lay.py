"""Where there is room: per metre of the lap and side the distance to the first building, pavement, crossings, decks overhead"""
import sys, os, glob, numpy as np, shapely, pickle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
C = Course(); N = C.N; P = pickle.load(open(OUT+'/plan.pkl', 'rb')); U = P['U']; BAND = pickle.load(open(OUT+'/bands.pkl', 'rb'))['band'] if os.path.exists(OUT+'/bands.pkl') else None; DRIVE = unary_union([U['1000'], U['1020'], U['3000']]).buffer(.15).buffer(-.15); ROAD = unary_union([DRIVE]+([BAND] if BAND is not None else [])).buffer(.4).buffer(-.4); WALK = U['2000']; shapely.prepare(ROAD); shapely.prepare(WALK)
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
BL = [p.buffer(0) for b in P['B'] if b[3]-b[2] > 2 and b[1].area > 4 for p in polys(b[1])]; BT = shapely.STRtree(BL)
# undersides of viaducts and other raised decks: polygon + lowest height of the deck
def decks():
    f = WORK+'/props/decks.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    D = []
    for q in sorted(glob.glob(DATA+'/brid_*.pkl')):
        for o in pickle.load(open(q, 'rb'))['objs']:
            for p in o['polys']:
                r = p[3]
                if len(r) < 3 or r[:, 2].mean() < 6.5: continue
                a = Polygon(r[:, :2]).buffer(0)
                if a.area > .3: D.append((a, float(r[:, 2].min())))
    pickle.dump(D, open(f, 'wb')); return D
def piers():
    """footprints of what stands on the ground under the viaducts"""
    f = WORK+'/props/piers.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    D = []
    for q in sorted(glob.glob(DATA+'/brid_*.pkl')):
        for o in pickle.load(open(q, 'rb'))['objs']:
            for p in o['polys']:
                r = p[3]
                if len(r) < 3 or r[:, 2].min() > 5.5 or 'Floor' in str(p[1]): continue
                D.append(LineString(r[:, :2]).buffer(.35))
    g = polys(unary_union(D)); pickle.dump(g, open(f, 'wb')); return g
PR = piers(); PT = shapely.STRtree(PR); DK = decks(); DT = shapely.STRtree([d[0] for d in DK]) if DK else None
def roof(xy):
    """height of the lowest deck above a point, or 999"""
    if DT is None: return 999.
    p = Point(*xy); return min([DK[i][1] for i in DT.query(p) if DK[i][0].contains(p)], default=999.)
def zat(xy):
    """exact height of the finished surface: road, or 0.15 above it off the road"""
    ground([[0, 0]]); from core import _G; xy = np.atleast_2d(xy)[:, :2]; z = ground(xy); k = _G; g = k['road']; u = (xy[:, 0]-k['x0'])/k['step']; v = (xy[:, 1]-k['y0'])/k['step']; i = np.clip(np.floor(u).astype(int), 0, g.shape[1]-2); j = np.clip(np.floor(v).astype(int), 0, g.shape[0]-2); a = u-i; b = v-j; r = (g[j, i]*(1-a)+g[j, i+1]*a)*(1-b)+(g[j+1, i]*(1-a)+g[j+1, i+1]*a)*b; return r+np.where(shapely.contains(ROAD, shapely.points(xy)), 0., .15), r
def free(S, sd, m=45):
    p, n = C.at('c', S), C.at('n', S)*sd; ln = LineString([p+n*3, p+n*m]); d = m
    for i in BT.query(ln):
        x = BL[i].intersection(ln)
        if not x.is_empty: d = min(d, Point(p).distance(x))
    return d
def table():
    f = WORK+'/props/lay.npz'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(OUT+'/course.npz'): return np.load(f)
    fr = {k: np.array([free(s, sd) for s in range(N)]) for k, sd in (('L', 1), ('R', -1))}
    # side streets: road surface 3 m behind the kerb
    q = {}
    for k, sd in (('L', 1), ('R', -1)): d = np.minimum(C.at('kerb'+k, np.arange(N))+3.2, fr[k]*0+99); xy = C.c+sd*C.n*d[:, None]; q['side'+k] = shapely.contains(DRIVE, shapely.points(xy)); q['deck'+k] = np.array([roof(C.c[i]+sd*C.n[i]*(C.__dict__['kerb'+k][i]+1)) for i in range(N)])
    np.savez(f, frL=fr['L'], frR=fr['R'], **q); return np.load(f)
if __name__ == '__main__':
    T = table()
    for k in 'LR':
        print(k, 'side streets', [(int(a[0]), len(a)) for a in np.split(np.arange(N), np.where(np.diff(T['side'+k].astype(int)))[0]+1) if T['side'+k][a[0]]]); print('  decks', [(int(a[0]), int(a[-1]), float(T['deck'+k][a].min().round(1))) for a in np.split(np.arange(N), np.where(np.diff((T['deck'+k] < 99).astype(int)))[0]+1) if T['deck'+k][a[0]] < 99])
    for s in range(0, N, 20): print(s, *['%s bar %.1f kerb %.1f front %.1f%s |' % (k, C.at('bar'+k, s), C.at('kerb'+k, s), T['fr'+k][s], ' SIDE' if T['side'+k][s] else '') for k in 'LR'])
