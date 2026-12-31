"""walls in the side streets which are seen from the course: they get detailed fronts too (ids from 1000) -> work/facade/extra.json"""
import sys, os, glob, pickle, json, numpy as np, shapely
from rect import *
from shapely.geometry import LineString, Point
FD = WORK+'/facade'; C = Course(); c = C.c; F = fronts(); P = pickle.load(open(OUT+'/plan.pkl', 'rb')); G = [(b[0], b[1], b[2], b[3]) for b in P['B'] if b[1].area > 4]; tr = shapely.STRtree([g[1] for g in G]); line = LineString(np.r_[c, c[:1]]); X = []
have = [(f['b'], np.array(f['p0']), np.array(f['p1']), np.array(f['n'])) for f in F]; LAND = ('16c8ae02', '00f674c6', 'f4d2e6dd', '40e1deda', '7a896f82', 'ba25142e')
objs = {}; tex = {}; [(objs.update({o['id']: o for o in d['objs']}), tex.update(d['tex'])) for d in (pickle.load(open(p, 'rb')) for p in glob.glob(DATA+'/bldg_*.pkl'))]
def wall_top(o, p0, p1, n, l):
    t = (p1-p0)/l; U = (np.arange(24)+.5)/24*l; T = np.full(24, np.nan)
    for q in o['polys']:
        r = q[3]; a = area(r); m = np.linalg.norm(a)
        if m < 1 or abs(a[2]) > .5*m or a[:2]@n < .8*m or (q[1] == 'BuildingInstallation'): continue
        d = (r[:, :2]-p0)@n; u = (r[:, :2]-p0)@t
        if d.max() > 1.2 or d.min() < -1.2: continue
        g = shapely.Polygon(np.c_[u, r[:, 2]]).buffer(0)
        for i, x in enumerate(U):
            k = g.intersection(LineString([(x, -5), (x, 300)]))
            if not k.is_empty: T[i] = np.nanmax([T[i], k.bounds[3]])
    ok = np.isfinite(T); return (float(np.percentile(T[ok], 25)), float(np.nanmax(T))) if ok.sum() > 8 else (None, None)
for bid, poly, lo, hi in G:
    if hi-lo < (3.8 if poly.distance(line) < 22 and poly.area > 25 else 6) or poly.distance(line) > 46 or bid.endswith(LAND) or bid not in objs: continue
    for pg in (poly.geoms if poly.geom_type == 'MultiPolygon' else [poly]):
        pg = shapely.geometry.polygon.orient(pg.simplify(.45), 1.); e = np.array(pg.exterior.coords)
        for p0, p1 in zip(e, e[1:]):
            l = np.hypot(*(p1-p0))
            if l < 2.6: continue
            n = np.array([p1[1]-p0[1], p0[0]-p1[0]])/l; m = (p0+p1)/2; q = np.array([p0+(p1-p0)*a for a in (.08, .3, .5, .7, .92)])
            if any(b == bid and np.hypot(*((a0+a1)/2-m)) < 1.5 and nn@n > .95 for b, a0, a1, nn in have): continue
            if line.distance(LineString([p0, p1])) > 42: continue
            st = max((surface(q+n*w) > 0).mean() for w in (2., 3.5, 5.))
            if st < .5 and (l < 6 or any(G[k][3]-G[k][2] > 4 and G[k][1].intersection(LineString([m+n*.6-(p1-p0)*.3, m+n*.6+(p1-p0)*.3]).buffer(.1).union(LineString([m+n*.6, m+n*7]))).area+G[k][1].intersection(LineString([m+n*.6, m+n*7])).length > .5 for k in tr.query(LineString([m, m+n*7])))): continue      # no road: at least 7 m of open ground
            see = 0
            for a in q:                      # any course point that looks at it
                for s in np.where(np.hypot(*(c-a).T) < 70)[0][::6]:
                    v = c[s]-a; d = np.hypot(*v)
                    if v@n/d < .1: continue
                    ln = LineString([a+n*.5, c[s]])
                    if not any(G[k][3]-G[k][2] > 4 and G[k][1].intersection(ln).length > .6 for k in tr.query(ln)): see += 1; break
            if see < 2: continue
            top, hi_ = wall_top(objs[bid], p0, p1, n, l)
            if top is None or top-lo < 3.4: continue
            s_, d_ = C.sd(m[None]); X.append(dict(b=bid, p0=p0.round(3).tolist(), p1=p1.round(3).tolist(), n=n.round(4).tolist(), len=round(float(l), 2), z0=round(float(ground(m[None]+n*.5)[0]), 2), z1=round(float(hi), 2), top=round(top, 2), hi=round(hi_, 2), s=int(s_[0]) % C.N, side='L' if d_[0] > 0 else 'R', dist=round(float(abs(d_[0])), 1)))
X.sort(key=lambda f: (f['side'], f['s'])); old = {(f['b'], *f['p0']): f['id'] for f in json.load(open(FD+'/extra.json')) if f['id'] < 2000} if os.path.exists(FD+'/extra.json') else {}; nx = max([999, *old.values()])+1      # numbers once given stay
for f in X: f['id'] = old.get((f['b'], *f['p0'])); f['id'] is None and (f.__setitem__('id', nx), globals().__setitem__('nx', nx+1))
own = {}; [own.setdefault(f['b'], f['id']) for f in F]
for f in X:
    f['as'] = own.get(f['b'])
    if f['as'] is None:                      # no front of this building in the table: colour of the wall picture decides
        a = flat(objs[f['b']], tex, dict(f, z1=f['top'])); k = a.reshape(-1, 3); k = k[k.sum(1) > 0]; m = (np.median(k, 0)/255.)**2.2 if len(k) > 50 else np.array((.2, .2, .2)); f['col'] = [round(float(x), 3) for x in m]
X = [f for f in X if f['as'] is not None or f['len'] < 60 or f['top']-f['z0'] > 12]      # not the long low rail buildings
X += json.load(open(os.path.dirname(os.path.abspath(__file__))+'/behind.json'))      # hand list of big walls farther back (ids 2000+; up = height where the visible part starts)
json.dump(X, open(FD+'/extra.json', 'w')); print(len(X), 'side walls,', round(sum(f['len'] for f in X)), 'm;', sum(f['as'] is not None for f in X), 'on buildings with a front'); [print(f['id'], f['b'][5:13], 's', f['s'], f['side'], 'L', f['len'], 'top', f['top'], 'd', f['dist'], 'as', f.get('as'), f.get('col')) for f in X]
