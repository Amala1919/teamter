"""Paint for a car's skin: flat charts, shading, and one baked texture.

A livery module L gives
  S, MM       texture size in px and the length it covers in mm
  CH          chart name -> (axis u, axis v, sign of u, origin mm, place on the sheet mm, size mm, side it is seen from (axis, sign))
  SKIN        names of the parts painted through the charts; every other painted part takes one flat colour
  chart(name, normals, centres) -> chart of every face, or 'sw:<colour>' for a flat colour
  SW, FLAT    places of the flat colours, and which part takes which
  COL         colour name -> rgb
  colour(P, N, part) -> rgb of points on the skin
  SPECIAL     part name -> f(mesh) -> uv, for parts with a picture of their own
  extra(img, K)  draws those pictures
"""
import multiprocessing as mp, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from mesh import Mesh, join
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'   # any bold italic font will do
def uv_of(L, c, V): a, b, s, o, p = L.CH[c][:5]; return np.stack([(s*V[:, a]-o[0]+p[0])/L.MM, (V[:, b]-o[1]+p[1])/L.MM], -1)
def flat(L, col, n): return np.tile(np.array(L.SW[col], float)/L.MM, (n, 1))
def unwrap(L, parts):
    """parts: [(name, Mesh)] -> [(name, Mesh with its vertices split at chart borders, uv)]"""
    out = []
    for nm, m in parts:
        if nm in L.SPECIAL: out.append((nm, m, L.SPECIAL[nm](m))); continue
        if nm not in L.SKIN: out.append((nm, m, flat(L, L.FLAT.get(nm, 'white'), len(m.V)))); continue
        # half the shading normal, half the face's own: at a sharp edge neither alone tells which way it faces
        u = lambda q: q/(np.linalg.norm(q, axis=1)[:, None]+1e-12); T = m.V[m.F]; n = u(m.N[m.F].mean(1))+u(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])); c = L.chart(nm, u(n), m.c()); M = []; U = []
        for k in np.unique(c): q = m.take(c == k); M.append(q); U.append(flat(L, k[3:], len(q.V)) if k.startswith('sw:') else uv_of(L, k, q.V))
        out.append((nm, join(M), np.concatenate(U)))
    return out
class Mask:
    """filled outlines in one view at 1 px/mm, sampled smoothly. ax: the two axes of the view, lo and hi: the window in mm"""
    def __init__(s, ax, lo, hi, polys):
        s.ax, s.lo = ax, np.array(lo, float); w, h = int(hi[0]-lo[0]), int(hi[1]-lo[1]); im = Image.new('L', (w*2, h*2)); d = ImageDraw.Draw(im)
        for p in polys: d.polygon([tuple(q) for q in (np.asarray(p)-s.lo)*2], fill=255)
        s.a = nd.gaussian_filter(np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32)/255, .9)
    def __call__(s, P): q = P[:, list(s.ax)]-s.lo-.5; return nd.map_coordinates(s.a, [q[:, 1], q[:, 0]], order=1, mode='nearest')
def digits(w, h, t, k=1.3):
    """a number as a small picture, row 0 at the bottom"""
    f = ImageFont.truetype(FONT, int(h*k*2)); im = Image.new('L', (int(w*2), int(h*2))); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=f); g = Image.new('L', (b[2]-b[0]+8, b[3]-b[1]+8)); ImageDraw.Draw(g).text((4-b[0], 4-b[1]), t, font=f, fill=255); g = g.resize((int(w*2*.86), int(h*2*.8)), Image.LANCZOS); im.paste(g, (int(w*.14), int(h*.2))); return nd.gaussian_filter(np.asarray(im)[::-1].astype(np.float32)/255, 1.4)
def stamp(img, u, v, w, h): return nd.map_coordinates(img, [(v/h+.5)*img.shape[0]-.5, (u/w+.5)*img.shape[1]-.5], order=1, mode='constant')
def rect(u, v, w, h, s=1.): return np.clip((w/2-np.abs(u))/s+.5, 0, 1)*np.clip((h/2-np.abs(v))/s+.5, 0, 1)
def panel(put, on, u, v, w, img):
    """number panel: red on top, the number on yellow, white below. u to the right, v up, w wide"""
    k = w/300; put(on*rect(u, v+104*k, w, 92*k), 'white'); put(on*rect(u, v-16*k, w, 150*k), 'yellow'); put(on*rect(u, v-121*k, w, 62*k), 'red'); put(on*stamp(img, u, v-16*k, 266*k, 138*k), 'ink')
def occlusion(parts, solids, rays=48, reach=900.):
    """how open each vertex is to the sky, 0..1. solids: everything that can shade it"""
    global _JOB
    P = [Mesh(m.V, m.F, m.N) for _, m, _ in parts]; V = np.concatenate([m.V for m in P]); N = np.concatenate([m.N for m in P]); i = np.array_split(np.random.default_rng(0).permutation(len(V)), 16); _JOB = V, N, i, solids, rays, reach
    with mp.get_context('fork').Pool(4) as pool: r = pool.map(_open, range(16), chunksize=1)
    out = np.empty(len(V)); out[np.concatenate(i)] = np.concatenate(r); return np.split(out, np.cumsum([len(m.V) for m in P])[:-1])
def _open(job):
    V0, N0, sets, solids, rays, reach = _JOB; parts = [('', Mesh(V0[sets[job]], np.zeros((0, 3), int), N0[sets[job]]), None)]
    from mathutils.bvhtree import BVHTree
    V = np.concatenate([m.V for m in solids]+[np.array([(-9e3, -9e3, 0), (9e3, -9e3, 0), (9e3, 9e3, 0), (-9e3, 9e3, 0.)])]); o = np.cumsum([0]+[len(m.V) for m in solids]); F = np.concatenate([m.F+a for m, a in zip(solids, o)]+[np.array([(0, 1, 2), (0, 2, 3)])+o[-1]]); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = np.random.default_rng(1); i = np.arange(rays)+.5; r = np.sqrt(i/rays); a = i*2.399963; D = np.c_[r*np.cos(a), r*np.sin(a), np.sqrt(1-r*r)]; out = []
    for _, m, _ in parts:
        u, k = np.unique(np.round(np.c_[m.V, m.N*50], 1), axis=0, return_inverse=True); p, n = u[:, :3], u[:, 3:]; n = n/np.linalg.norm(n, axis=1)[:, None]; t = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(n, t); q = p+n*3; w = np.zeros(len(u))
        for j in range(len(u)):
            s = tuple(q[j]); c = 0.
            for d in D@np.stack([t[j], b[j], n[j]]): h = T.ray_cast(s, tuple(d), reach)[3]; c += 1. if h is None else min(1., h/reach)
            w[j] = c/rays
        out.append(w[k.ravel()])
    return out[0]
def _chart(k):
    """colour and shading of one chart (runs in a process of its own)"""
    L, parts, ao, more = _JOB; S = L.S; K = S/L.MM; a, b, s, o, p, wh, (dax, dsg) = L.CH[k]
    w, h = int(wh[0]*K), int(wh[1]*K); x0, y0 = int(round(p[0]*K)), int(round(p[1]*K)); D = np.full((h, w, 8), np.nan, np.float32); Z = np.full((h, w), -1e9, np.float32); lo = np.array([x0, y0])
    for (nm, m, uv), oc, lay in [(*q, 0) for q in zip(parts, ao)]+[(q, np.full(len(q[1].V), np.nan), i+1) for i, m_ in enumerate(more) for q in m_]:      # the lighter versions only fill what the first one leaves open
        if nm not in L.SKIN: continue
        q = uv*S-lo; T = q[m.F]; ctr = T.mean(1); f = np.where((ctr[:, 0] > 0) & (ctr[:, 1] > 0) & (ctr[:, 0] < w) & (ctr[:, 1] < h))[0]
        for i in f:
            t = T[i]; l = np.maximum(np.floor(t.min(0)-1).astype(int), 0); u = np.minimum(np.ceil(t.max(0)+1).astype(int), [w, h]); gx, gy = np.meshgrid(np.arange(l[0], u[0])+.5, np.arange(l[1], u[1])+.5); d = (t[1, 0]-t[0, 0])*(t[2, 1]-t[0, 1])-(t[1, 1]-t[0, 1])*(t[2, 0]-t[0, 0])
            if abs(d) < 1e-9: continue
            B = ((gx-t[0, 0])*(t[2, 1]-t[0, 1])-(gy-t[0, 1])*(t[2, 0]-t[0, 0]))/d; G = ((t[1, 0]-t[0, 0])*(gy-t[0, 1])-(t[1, 1]-t[0, 1])*(gx-t[0, 0]))/d; A = 1-B-G; e = .02+.6/np.sqrt(abs(d)); g = (A > -e) & (B > -e) & (G > -e)
            if not g.any(): continue
            W = np.stack([A[g], B[g], G[g]], -1); v = m.F[i]; p3 = W@m.V[v]; de = dsg*p3[:, dax]-1e5*lay; zz = Z[l[1]:u[1], l[0]:u[0]]; ok = de > zz[g]; q3 = np.c_[p3, W@m.N[v], np.full(len(W), L.SKIN.index(nm)), W@oc[v]]     # where two skins share a texel the outer one wins
            dd = D[l[1]:u[1], l[0]:u[0]]; t0 = dd[g]; t0[ok] = q3[ok]; dd[g] = t0; t1 = zz[g]; t1[ok] = de[ok]; zz[g] = t1
    ix = nd.distance_transform_edt(np.isnan(D[..., 0]), return_distances=False, return_indices=True); ia = nd.distance_transform_edt(np.isnan(D[..., 7]), return_distances=False, return_indices=True); oc = D[ia[0], ia[1], 7]; D = D[ix[0], ix[1]].reshape(-1, 8); D[:, 7] = oc.ravel()
    # the two coordinates in the chart's own plane are exact everywhere, also past the edge
    gx, gy = np.meshgrid((np.arange(w)+.5+x0)/K-p[0]+o[0], (np.arange(h)+.5+y0)/K-p[1]+o[1]); D[:, a] = s*gx.ravel(); D[:, b] = gy.ravel(); C = L.colour(D[:, :3].astype(float), D[:, 3:6], D[:, 6].round().astype(int)); return x0, y0, C.reshape(h, w, 3), D[:, 7].reshape(h, w)
def bake(L, parts, path, ao=None, more=()):
    """parts from unwrap(): works out the 3D point under every texel, then its colour. more: the lighter versions, unwrapped"""
    global _JOB
    S = L.S; K = S/L.MM; img = np.zeros((S, S, 3), np.float32); shade = np.ones((S, S), np.float32); _JOB = L, parts, ao or [np.ones(len(m.V)) for _, m, _ in parts], more
    with mp.get_context('fork').Pool(4) as pool:
        for x0, y0, c, d in pool.map(_chart, sorted(L.CH, key=lambda k: -L.CH[k][5][0]*L.CH[k][5][1]), chunksize=1): h, w = d.shape; img[y0:y0+h, x0:x0+w] = c; shade[y0:y0+h, x0:x0+w] = d
    for n, (u, v) in L.SW.items(): img[int((v-75)*K):int((v+75)*K), int((u-75)*K):int((u+75)*K)] = L.COL[n]
    L.extra(img, K)
    Image.fromarray(img[::-1].clip(0, 255).astype(np.uint8)).save(path)
    a = (nd.gaussian_filter(shade, 2)[::-1]*255).clip(0, 255).astype(np.uint8); a = np.asarray(Image.fromarray(a).resize((S//2, S//2), Image.BOX)); m = np.zeros((S//2, S//2, 4), np.uint8); m[..., 1] = a; m[..., 3] = 230; Image.fromarray(m).save(path.replace('.png', '_Mask.png'))

def carbon(path, n=256, k=8):
    """2x2 twill, one tile = 60 mm"""
    y, x = np.mgrid[0:n, 0:n]*k/n; i, j = x.astype(int), y.astype(int); warp = ((i-j) % 4) < 2; u = np.where(warp, x % 1, y % 1); g = .55+.45*np.sin(np.pi*u); g = g*np.where(warp, 1., .62); a = np.stack([20+22*g, 21+22*g, 23+23*g], -1); Image.fromarray(a.astype(np.uint8)).save(path)
def grille(path, n=256, k=4):
    """hexagon mesh, one tile = 48 x 48 mm"""
    y, x = np.mgrid[0:n, 0:n]*k/n; best = np.full((n, n), 9.); second = best.copy()
    for j in range(-1, 2*k+2):
        for i in range(-1, k+2): d = np.hypot(x-(i+.5*(j % 2)), (y-j*.5)*1.732*.577*2*.866); s_ = d < best; second = np.where(s_, best, np.minimum(second, d)); best = np.where(s_, d, best)
    e = np.clip((second-best-.09)/.05, 0, 1); a = 58*(1-e)+7*e; Image.fromarray(np.stack([a, a, a*1.04], -1).astype(np.uint8)).save(path)
