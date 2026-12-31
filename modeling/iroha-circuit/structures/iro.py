"""Kit for the structures of the mountain course. Most pieces are built straight in course coordinates (s along, d to the left, u above the centre line) and laid on the road with lay().
Local frames for fronts: x to the right, y away from the viewer, z up (as in the Ginza landmark kit, which is used here)."""
import os, sys, glob; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '..')); import paths
os.environ.setdefault('LMDIR', os.path.join(paths.H, '..', 'work', 'iroha-circuit', 'structures')); sys.path.insert(0, os.path.join(paths.H, '..', 'ginza-circuit', 'landmark'))
from lib import *
C = course; R = np.random.default_rng(48)
def hw(s, side): return float(C.at('hwL' if side > 0 else 'hwR', s))
def gz(s, d): return ground(C.pos(np.atleast_1d(np.asarray(s, float)), d, 0)[:, :2])-C.at('z', np.atleast_1d(s))      # ground above the centre line at s
def lay(src, dst):
    """(s, d, u) mesh -> world"""
    for b, B in src.arrays().items():
        p, n = B['pos'].astype(float), B['nrm'].astype(float); s = p[:, 0]; t, nn = C.at('t', s), C.at('n', s); P = C.pos(s, p[:, 1], 0)+np.c_[0*s, 0*s, p[:, 2]]; N = np.c_[t*n[:, :1]+nn*n[:, 1:2], n[:, 2]]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        q = Mesh(); q.names = list(src.names); q.b[b] = dict({k: [v] for k, v in dict(B, pos=P.astype('f4'), nrm=N.astype('f4')).items()}, n=[len(P)]); dst.join(q)
def W(s, d, u): return (C.pos(float(s), float(d), 0)+[0, 0, u]).tolist()
def ribbon(m, S, prof, mat, crease=40., tint=(1, 1, 1), flip=False, vs=1., **k):
    """band along the course: prof = [(d, u)...], seen from the left of its direction (d drawn to the right, u up); each entry may hold arrays over S"""
    S = np.asarray(S, float); n = len(S); p = [(np.broadcast_to(np.asarray(a, float), (n,)), np.broadcast_to(np.asarray(b, float), (n,))) for a, b in prof]; c = np.array([(a[n//2], b[n//2]) for a, b in p]); A_, B_ = smooth_line(c, crease); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]*vs; j = np.arange(n-1); T = np.concatenate([np.c_[j, j+1, j+1+n], np.c_[j, j+1+n, j+n]])
    for i in range(len(p)-1):
        if np.allclose(c[i], c[i+1]): continue
        P = np.concatenate([np.c_[S, p[q][0], p[q][1]] for q in (i, i+1)]); N = np.concatenate([np.tile((0, w[0], w[1]), (n, 1)) for w in (A_[i], B_[i])]); sg = -1 if flip else 1
        m.add('solid', P, T[:, ::sg], np.c_[np.tile(S, 2), np.repeat([L[i], L[i+1]], n)], mat, nrm=N*sg, tint=tint, **k)
def frame_at(s, sg=1):
    """front seen by somebody who drives along (sg 1) or against (-1) the course: matrix from x right, y ahead, z up to (s, d, u)"""
    return A([0, sg, 0, s], [-sg, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1])
def leaf(name):
    for sh, v in tex('leaves.json').items():
        if isinstance(v, dict) and name in v.get('items', {}): return sh, v['items'][name]
def card(m, p, name, tint=(1, 1, 1), nrm=None, both=False):
    """picture with cut-out edge on four corners, lower left first"""
    sh, q = leaf(name); u0, v0, u1, v1 = q['uv']; m.quad('leaf', p, sh, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint=tint, **({} if nrm is None else dict(nrm=nrm)))
def tuft(m, at, name, h, n=2, yaw=None, lean=0.):
    """plant of n crossed cards"""
    q = leaf(name)[1]; w = h*q['w']/q['h']; a0 = R.uniform(0, np.pi) if yaw is None else yaw
    for i in range(n): a = a0+i*np.pi/n; e = A(np.cos(a), np.sin(a), 0)*w/2; c = A(*at); o = A(-e[1], e[0], 0)*lean; card(m, [c-e, c+e, c+e+o+A(0, 0, h), c-e+o+A(0, 0, h)], name, nrm=(0, 0, 1))
def sign(name, sheet='iroha'): q = tex('signs.json')[sheet]['items'][name]; return q['uv'], q['w'], q['h']
def bankrow(s, side):
    """the strip that ground/slope.py lays beside the road: distances and heights at s"""
    from core import _G
    ground([[0, 0]]); h = hw(s, side); w = _G['wallL' if side > 0 else 'wallR']; wa = float(np.interp(s, np.arange(C.N+1), np.r_[w, w[:1]])); on = wa > .3; k = float(C.at('curv', s))*side; lim = 1/max(k, 1e-6)-.6 if k > 1/60. else 99.; hh = max(wa, .6); a = h+1.42+hh*.22+.3 if on else h+2.15; ua = hh-.05 if on else -.3; o = min(h+8.2, lim); a = min(a, max(o-.3, h+.3)); go = float(gz(s, side*o)[0])-.12
    return [(a+(o-a)*t, ua+(go-ua)*(t**.85)) for t in (0, .12, .3, .55, .8, 1.)]
def ribs(m, rows, mat, **k):
    """sheet through rows of (s, d, u) points, looking up"""
    P = np.array(rows, float); a, n = P.shape[:2]; V = P.reshape(-1, 3); I = np.array([(b*n+i, b*n+i+1, (b+1)*n+i+1, (b+1)*n+i) for b in range(a-1) for i in range(n-1)]); T = np.r_[I[:, [0, 1, 2]], I[:, [0, 2, 3]]]; f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    if f[:, 2].sum() < 0: T = T[:, ::-1]; f = -f
    N = np.zeros_like(V); [np.add.at(N, T[:, j], f) for j in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; m.add('solid', V, T, V[:, :2], mat, nrm=N, **k)
def wall_h(s, side):
    from core import _G; w = _G['wallL' if side > 0 else 'wallR']; return float(np.interp(s, np.arange(C.N+1), np.r_[w, w[:1]]))
def wall_kind(s, side):
    """stone of the retaining wall that ground/road.py built nearest to s"""
    best = (9e9, 'concrete_board'); P = np.asarray(C.pos(float(s), side*(hw(s, side)+1.6), 1.)).ravel()
    for k in {int(s+x)//120 for x in (-60, 0, 60)}:
        for f in glob.glob(WORK+'/ground/wall_%03d.npz' % k):
            m = Mesh.load(f); B = m.arrays()['solid']; d = np.linalg.norm(B['pos']-P, axis=1); i = d.argmin(); best = min(best, (float(d[i]), m.names[int(B['mat'][i, 0])]))
    return best[1]
SOD = (1, .56, .2)
