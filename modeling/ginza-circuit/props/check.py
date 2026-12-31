"""Checks of placed.json with the real vertices: floating or sunk feet, things that reach into the track, into buildings or into a deck"""
import collections, sys
from lay import *
LIB = WORK+'/props/lib'; Q = json.load(open(WORK+'/props/placed.json')); S = np.arange(N); T1 = Polygon(np.r_[C.c-C.n*C.barR[:, None]]).buffer(0).difference(Polygon(C.c+C.n*C.barL[:, None]).buffer(0)); shapely.prepare(T1); lst = collections.defaultdict(list); K = {}
NB = json.load(open(WORK+'/props/pitlane.json'))
for n, L in Q.items():
    f = f'{LIB}/{n}@1.npz' if os.path.exists(f'{LIB}/{n}@1.npz') else f'{LIB}/{n}.npz'; q = np.load(f); P = np.concatenate([q[k] for k in q.files if k.endswith('.pos')]); low = P[P[:, 2] < P[:, 2].min()+.12]
    for r in L:
        M = place(r[:3], r[3], r[4]); V = P@M[:3, :3].T+M[:3, 3]; s, d = C.sd(np.array([r[:2]])); s, d = float(np.ravel(s)[0]), float(np.ravel(d)[0]); w = low@M[:3, :3].T+M[:3, 3]
        if not n.startswith(('board', 'banner', 'corner', 'light_', 'dist_1', 'dist_5', 'marshal_no', 'startg', 'timing_b')):
            g = zat(w[:, :2])[1 if n.startswith(('barrier', 'pitwall')) else 0]; gap = w[:, 2]-g
            if gap.max() > .10+.12*(not n.startswith(('barrier', 'pitwall'))) and not n.startswith(('litter', 'tree')): lst['floats', n].append((round(s), round(d, 1), round(float(gap.max()), 2)))
            if gap.min() < -.30 and not n.startswith(('hospital', 'gink', 'kats', 'zelk')): lst['sunk', n].append((round(s), round(d, 1), round(float(gap.min()), 2)))
        if not n.startswith(('board', 'barrier', 'manhole', 'drain', 'tyrewall', 'eblock', 'startg', 'timing_b', 'gate', 'litter', 'pitwall', 'corner', 'light_', 'dist_1', 'dist_5')):
            i = shapely.contains_xy(T1, V[:, 0], V[:, 1]) & (V[:, 2] < r[2]+4.4)
            if i.sum() > 2: lst['in track', n].append((round(s), round(d, 1), int(i.sum()), round(float(V[i, 2].min()-r[2]), 2)))
        b = Point(r[:2]).buffer(9); bad = 0
        for j in BT.query(b):
            if not BL[j].intersects(b): continue
            i = shapely.contains_xy(BL[j].buffer(-.15), V[:, 0], V[:, 1]); bad += i.sum()
        if bad > .02*len(V)+2: lst['in building', n].append((round(s), round(d, 1), round(float(bad/len(V)), 2)))
        h = V[:, 2].max()
        if h > r[2]+3.5: 
            t = V[np.argmax(V[:, 2])]; rf = min(roof(t[:2]), roof(r[:2]))
            if h > rf: lst['in deck', n].append((round(s), round(d, 1), round(h-rf, 1)))
for (k, n), v in sorted(lst.items()): print(k, n, len(v), v[:7 if len(sys.argv) < 2 else 99])
