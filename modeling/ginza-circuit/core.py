"""Shared ground rules of the Ginza circuit: where things are and how meshes are handed over. See SPEC.md.
World: metres, x east, y north, z up (z = real height above sea level, streets lie at 2 to 4.5 m)."""
import os, json, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('GINZA_WORK', os.path.join(HERE, '..', 'work', 'ginza-circuit')); DATA = WORK+'/data'; OUT = WORK+'/out'
os.makedirs(OUT, exist_ok=True)
class Course:
    """The lap: s = metres along the centre line from the start line in driving direction, d = metres to the LEFT of it."""
    def __init__(s, f=OUT+'/course.npz'):
        q = np.load(f); s.__dict__.update({k: q[k] for k in q.files}); s.N = len(s.c); s.length = float(s.N)
        from scipy.spatial import cKDTree
        s._t = cKDTree(s.c)
    def at(s, name, S):
        """any per-metre row (c, t, n, z, hwL, hwR, barL, barR, kerbL, kerbR, frontL, frontR, curv ...) at distance S (scalar or array)"""
        v = getattr(s, name); S = np.asarray(S, float) % s.N; i = np.floor(S).astype(int); f = S-i; f = f[..., None] if v.ndim > 1 else f; return v[i % s.N]*(1-f)+v[(i+1) % s.N]*f
    def pos(s, S, D=0., up=0.):
        """world point at distance S, D to the left, up above the road"""
        p = s.at('c', S)+s.at('n', S)*np.asarray(D, float)[..., None]; return np.concatenate([p, (s.at('z', S)+up)[..., None]], -1)
    def yaw(s, S): t = s.at('t', S); return np.arctan2(t[..., 1], t[..., 0])      # heading of travel, radians from +x
    def sd(s, xy):
        """nearest (S, D) of world points"""
        xy = np.atleast_2d(xy)[:, :2]; _, i = s._t.query(xy); r = xy-s.c[i]; return i+(r*s.t[i]).sum(1), (r*s.n[i]).sum(1)
_G = {}
def ground(xy):
    """height of the finished street surface (road, or pavement 0.15 above it) at world points; bilinear from out/ground.npz"""
    if not _G: q = np.load(OUT+'/ground.npz'); _G.update({k: q[k] for k in q.files})
    xy = np.atleast_2d(np.asarray(xy, float)); g = _G['z']; u = (xy[:, 0]-_G['x0'])/_G['step']; v = (xy[:, 1]-_G['y0'])/_G['step']; i = np.clip(np.floor(u).astype(int), 0, g.shape[1]-2); j = np.clip(np.floor(v).astype(int), 0, g.shape[0]-2); a = np.clip(u-i, 0, 1); b = np.clip(v-j, 0, 1)
    return (g[j, i]*(1-a)+g[j, i+1]*a)*(1-b)+(g[j+1, i]*(1-a)+g[j+1, i+1]*a)*b
def surface(xy):
    """what lies there: 0 nothing/plot, 1 road, 2 crossing, 3 pavement (nearest cell)"""
    ground([[0, 0]]); xy = np.atleast_2d(xy); k = _G['kind']; i = np.clip(((xy[:, 0]-_G['x0'])/_G['step']).round().astype(int), 0, k.shape[1]-1); j = np.clip(((xy[:, 1]-_G['y0'])/_G['step']).round().astype(int), 0, k.shape[0]-1); return k[j, i]
def fronts(): return json.load(open(OUT+'/fronts.json'))
class Mesh:
    """Collects triangles. Buckets (which shader draws them):
      solid   opaque PBR surface. uv in METRES along the surface (u to the right, v up); mat = a layer name of tex/materials.json; tint multiplies the base colour (1,1,1 = as painted)
      glass   window pane with a room behind it. uv 0..1 over ONE room opening (u right, v up, seen from outside); mat = 'room:<name>' of tex/rooms.json; tint = colour and strength of the room's light; size = (width m, height m) of the opening
      sign    printed or lit face. uv = place in a sheet of tex/signs.json; mat = sheet name; tint = brightness/colour; glow = 0 paper .. 8 bright light box
      leaf    alpha-tested cards. uv in a sheet of tex/leaves.json; mat = sheet name
    glow (all buckets): light given off, times the surface colour. Faces are ONE-SIDED, counter-clockwise from the visible side."""
    COLS = dict(pos=(3, 'f4'), nrm=(3, 'f4'), uv=(2, 'f4'), tint=(3, 'f4'), glow=(1, 'f4'), size=(2, 'f4'), mat=(1, 'i4'))
    def __init__(s): s.b = {}; s.names = []
    def _m(s, name):
        if name not in s.names: s.names.append(name)
        return s.names.index(name)
    def add(s, bucket, pos, tri, uv, mat, nrm=None, tint=(1, 1, 1), glow=0., size=(1, 1)):
        """pos (n,3), tri (m,3) indices, uv (n,2); tint, glow, size, nrm: one value or one per vertex. Without nrm the faces are flat-shaded."""
        pos = np.asarray(pos, float).reshape(-1, 3); tri = np.asarray(tri, int).reshape(-1, 3); uv = np.asarray(uv, float).reshape(-1, 2)
        def per(v, k): v = np.asarray(v, float); return np.broadcast_to(v.reshape(-1, k) if v.size > k else v.reshape(1, k), (len(pos), k))
        T, G, Z = per(tint, 3), per(glow, 1), per(size, 2)
        if nrm is None:
            i = tri.ravel(); n = np.cross(pos[tri[:, 1]]-pos[tri[:, 0]], pos[tri[:, 2]]-pos[tri[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            pos, uv, T, G, Z, nrm, tri = pos[i], uv[i], T[i], G[i], Z[i], np.repeat(n, 3, 0), np.arange(len(i)).reshape(-1, 3)
        else: nrm = np.array(per(nrm, 3))
        B = s.b.setdefault(bucket, {k: [] for k in [*s.COLS, 'tri', 'n']}); o = sum(B['n']); B['n'].append(len(pos))
        for k, v in dict(pos=pos, nrm=nrm, uv=uv, tint=T, glow=G, size=Z, mat=np.full((len(pos), 1), s._m(mat))).items(): B[k].append(np.array(v, s.COLS[k][1]))
        B['tri'].append(tri+o)
    def quad(s, bucket, p, mat, uv=None, **k):
        """four corners counter-clockwise from the visible side, first = lower left. uv default: metres (solid) or 0..1"""
        p = np.asarray(p, float)
        if uv is None: w, h = (np.linalg.norm(p[1]-p[0]), np.linalg.norm(p[3]-p[0])) if bucket == 'solid' else (1, 1); uv = [(0, 0), (w, 0), (w, h), (0, h)]
        s.add(bucket, p, [(0, 1, 2), (0, 2, 3)], uv, mat, **k)
    def box(s, lo, hi, mat, M=None, bucket='solid', skip='', **k):
        """axis-aligned box from lo to hi, then moved by M (4x4 or None). skip: letters of faces left out: x X y Y z Z (small = low side)"""
        x0, y0, z0 = lo; x1, y1, z1 = hi
        for f, q in dict(x=[(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], X=[(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], y=[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], Y=[(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], z=[(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], Z=[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]).items():
            if f in skip: continue
            q = np.array(q, float); s.quad(bucket, q if M is None else q@M[:3, :3].T+M[:3, 3], mat, uv=None, **k)
    def join(s, o, M=None):
        """add another Mesh, moved by M"""
        for b, B in o.arrays().items():
            p, n = B['pos'], B['nrm']
            if M is not None: p = p@M[:3, :3].T+M[:3, 3]; n = n@np.linalg.inv(M[:3, :3]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
            tri = B['tri'] if M is None or np.linalg.det(M[:3, :3]) > 0 else B['tri'][:, ::-1]; mt = np.array([s._m(x) for x in o.names]+[0])[B['mat']]
            C = s.b.setdefault(b, {k: [] for k in [*s.COLS, 'tri', 'n']}); off = sum(C['n']); C['n'].append(len(p))
            for k, v in dict(B, pos=p, nrm=n, mat=mt).items():
                if k != 'tri': C[k].append(np.asarray(v, s.COLS[k][1]))
            C['tri'].append(tri+off)
    def arrays(s): return {b: {k: np.concatenate(v) for k, v in B.items() if k != 'n'} for b, B in s.b.items() if B['n']}
    def count(s): return {b: sum(len(t) for t in B['tri']) for b, B in s.b.items()}
    def save(s, path):
        q = {'names': np.array(json.dumps(s.names))}
        for b, B in s.arrays().items(): q.update({b+'.'+k: v for k, v in B.items()})
        os.makedirs(os.path.dirname(path), exist_ok=True); np.savez_compressed(path, **q)
    @staticmethod
    def load(path):
        q = np.load(path); m = Mesh(); m.names = json.loads(str(q['names']))
        for k in q.files:
            if '.' in k: b, c = k.split('.'); B = m.b.setdefault(b, {'n': []}); B[c] = [q[k]]; B['n'] = [len(q[k])] if c == 'pos' else B['n']
        return m
def place(xyz, yaw=0., scale=1.):
    """4x4: turn about z by yaw (radians), then move"""
    c, s = np.cos(yaw), np.sin(yaw); return np.array([[c*scale, -s*scale, 0, xyz[0]], [s*scale, c*scale, 0, xyz[1]], [0, 0, scale, xyz[2]], [0, 0, 0, 1]], float)
