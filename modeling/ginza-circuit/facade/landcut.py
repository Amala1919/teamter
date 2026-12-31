"""which walls and roofs of the landmark buildings are already built in work/landmark: sampled points of those meshes, metre by metre"""
import sys, os, glob, json, numpy as np, shapely
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
from scipy.spatial import cKDTree
def cloud(step=.8):
    """points on all landmark buildings (not roads, rails, trains)"""
    r = np.random.default_rng(1); O, N = [], []
    for f in glob.glob(os.environ.get('LANDMARK', WORK+'/landmark')+'/*.npz'):
        if os.path.basename(f).split('_')[0] in ('rail', 'road', 'trains.npz'): continue
        z = np.load(f); own = json.loads(str(z['twoside'])) if 'twoside' in z.files else {}      # without the second sides
        for b, A in Mesh.load(f).arrays().items():
            t = A['pos'][A['tri'][:own.get(b)]].astype(float); a = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1)/2; k = np.repeat(np.arange(len(t)), np.minimum(np.ceil(a/step**2*2).astype(int), 4000)); x = r.random((len(k), 2)); s = x.sum(1) > 1; x[s] = 1-x[s]; fn = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-9)[:, None]; N.append(fn[k]); O.append(t[k, 0]+x[:, :1]*(t[k, 1]-t[k, 0])+x[:, 1:]*(t[k, 2]-t[k, 0]))
    return cKDTree(np.concatenate(O)), np.concatenate(N)
def covered(cl, r, n, step=1.2, lim=1.3):
    """share of the flat polygon r (normal n) that has landmark surface close by, facing the same way"""
    tree, nr = cl
    e = np.array((-n[1], n[0], 0)) if abs(n[2]) < .9 else np.array((1., 0, 0)); e = e/np.linalg.norm(e); w = np.cross(n, e); q = np.c_[(r-r[0])@e, (r-r[0])@w]; g = shapely.Polygon(q).buffer(0); a, b, c, d = g.bounds; X, Y = np.meshgrid(np.arange(a+min(step, c-a)/2, c, step), np.arange(b+min(step, d-b)/2, d, step)); x = np.c_[X.ravel(), Y.ravel()]; x = x[shapely.contains_xy(g, x[:, 0], x[:, 1])]
    if not len(x): x = np.array([g.representative_point().coords[0]])
    d, j = tree.query(r[0]+x[:, :1]*e+x[:, 1:]*w, k=10, distance_upper_bound=lim); return float(((d < lim)&((nr[np.minimum(j, len(nr)-1)]@n) > .5)).any(1).mean())
if __name__ == '__main__':
    import pickle; T = cloud(); L = ('16c8ae02', '00f674c6', 'f4d2e6dd', '40e1deda', '7a896f82', 'ba25142e'); seen = set()
    for p in glob.glob(DATA+'/bldg_*.pkl'):
        for o in pickle.load(open(p, 'rb'))['objs']:
            if not o['id'].endswith(L) or o['id'] in seen: continue
            seen.add(o['id']); H = np.zeros((11, 2)); R = []
            for q in o['polys']:
                r = q[3].astype(float); a = np.cross(r[1:-1]-r[0], r[2:]-r[0]).sum(0)/2; l = np.linalg.norm(a)
                if l < 1 or q[1] == 'GroundSurface': continue
                c = covered(T, r, a/l); H[int(c*10)] += (1, l); R.append((round(l), q[1][:6], round(c, 2), (a/l).round(1).tolist(), r.mean(0).round().tolist(), [round(float(r[:, 2].min()), 1), round(float(r[:, 2].max()), 1)]))
            print(o['id'][-8:], 'm2 by share covered 0..1:', H[:, 1].round().astype(int).tolist()); [print('   ', x) for x in sorted(R, reverse=True)[:14] if x[2] < .9]
