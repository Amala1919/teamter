"""Livery: one texture for all painted skin. Flat charts (sides, top, front, rear) in millimetres, so a logo can be added in any paint program."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
import body as B
from views import side, front, rear, top, smooth, pts
S = 4096; MM = 5400.; K = S/MM     # texture size and the length it covers
#        axes (u, v), sign, origin mm (u0, v0) at the chart's lower left corner, chart place on the sheet (mm from the lower left), size (mm)
CH = {'left': (1, 2, 1, (-2240, 60), (40, 40), (4300, 830)), 'right': (1, 2, -1, (-2060, 60), (40, 910), (4300, 830)), 'top': (1, 0, 1, (-2240, -1000), (40, 1780), (4300, 2000)), 'front': (0, 2, 1, (-1000, 60), (40, 3820), (2000, 800)), 'rear': (0, 2, -1, (-1000, 200), (2080, 3820), (2000, 800)),
      'cab_left': (1, 2, 1, (-800, 620), (40, 4660), (2630, 520)), 'cab_right': (1, 2, -1, (-1830, 620), (2710, 4660), (2630, 520))}
SW = {'orange': (4460, 140), 'black': (4460, 340), 'white': (4460, 540), 'yellow': (4460, 740)}; PLATE = ((4400, 1800), (484, 278))
COL = {'orange': (238, 62, 18), 'black': (24, 25, 27), 'silver': (188, 190, 194), 'yellow': (246, 198, 24), 'white': (238, 238, 236), 'red': (206, 24, 34), 'ink': (12, 12, 12)}
def uv_of(c, V): a, b, s, o, p, _ = CH[c]; return np.stack([(s*V[:, a]-o[0]+p[0])/MM, (V[:, b]-o[1]+p[1])/MM], -1)
def chart(n, c, part):
    r = np.full(len(n), 'top', dtype='<U6'); sd = np.abs(n[:, 0]) > .52; r[sd & (c[:, 0] > 0)] = 'left'; r[sd & (c[:, 0] < 0)] = 'right'; e = np.abs(n[:, 1]) > np.maximum(np.abs(n[:, 0]), np.abs(n[:, 2])); r[e & (n[:, 1] < 0) & (c[:, 1] < -1500)] = 'front'; r[e & (n[:, 1] > 0) & (c[:, 1] > 1500)] = 'rear'
    r[e & (n[:, 1] > 0) & (c[:, 1] < 0) & (part == 'body')] = 'sw'; u = part == 'cabin'; r = r.astype('<U9'); r[u & (r == 'left')] = 'cab_left'; r[u & (r == 'right')] = 'cab_right'; return r
SKIN = ('body', 'cabin'); FLAT = {'band_white': 'white', 'band_yellow': 'yellow', 'recess': 'black'}
def unwrap(parts):
    """parts: [(name, Mesh)] -> [(name, Mesh with its vertices split at chart borders, uv)]"""
    from mesh import Mesh
    out = []
    for nm, m in parts:
        if nm == 'plate':
            f = m.fn()[:, 1] > .9; uv = np.tile(np.array(SW['yellow'])/MM, (len(m.V), 1)); g = np.stack([(PLATE[0][0]+(121-m.V[:, 0])*2)/MM, (PLATE[0][1]+(m.V[:, 2]-436)*2)/MM], -1); uv = np.where(m.N[:, 1:2] > .9, g, uv); out.append((nm, m, uv)); continue
        if nm == 'arch_lips': dark = (m.V[:, 1] > 1500) & (m.V[:, 2] < 640); out.append((nm, m, np.where(dark[:, None], SW['black'], SW['orange'])/np.array(MM))); continue
        if nm not in SKIN: out.append((nm, m, np.tile(np.array(SW[FLAT.get(nm, 'orange')])/MM, (len(m.V), 1)))); continue
        n = m.N[m.F].mean(1); c = chart(n/np.linalg.norm(n, axis=1)[:, None], m.c(), np.full(len(m.F), nm)); M = []; U = []
        for k in np.unique(c): q = m.take(c == k); M.append(q); U.append(uv_of(k, q.V) if k != 'sw' else np.tile(np.array(SW['orange'])/MM, (len(q.V), 1)))
        from mesh import join
        out.append((nm, join(M), np.concatenate(U)))
    return out
class Mask:
    """filled outline in one view at 1 px/mm, sampled smoothly"""
    def __init__(s, ax, lo, hi, polys, holes=()):
        s.ax, s.lo = ax, np.array(lo, float); w, h = int(hi[0]-lo[0]), int(hi[1]-lo[1]); im = Image.new('L', (w*2, h*2)); d = ImageDraw.Draw(im)
        for p in polys: d.polygon([tuple(q) for q in (np.asarray(p)-s.lo)*2], fill=255)
        s.a = nd.gaussian_filter(np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32)/255, .9)      # edges about two texels wide
    def __call__(s, P): q = P[:, list(s.ax)]-s.lo-.5; return nd.map_coordinates(s.a, [q[:, 1], q[:, 0]], order=1, mode='nearest')
def SV(*ps): return Mask((1, 2), (-2300, 0), (2300, 1300), [side(smooth(p)) for p in ps])
def TV(*ps): return Mask((0, 1), (0, -2300), (1000, 2300), [top(smooth(p)) for p in ps])
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'   # any bold italic font will do
def digits(w, h, t='55', k=1.3, sp=.0):
    f = ImageFont.truetype(FONT, int(h*k*2)); im = Image.new('L', (int(w*2), int(h*2))); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), t, font=f); g = Image.new('L', (b[2]-b[0]+8, b[3]-b[1]+8)); ImageDraw.Draw(g).text((4-b[0], 4-b[1]), t, font=f, fill=255); g = g.resize((int(w*2*.86), int(h*2*.8)), Image.LANCZOS); im.paste(g, (int(w*.14), int(h*.2))); return nd.gaussian_filter(np.asarray(im)[::-1].astype(np.float32)/255, 1.4)     # row 0 is the bottom
def stamp(img, u, v, w, h): return nd.map_coordinates(img, [(v/h+.5)*img.shape[0]-.5, (u/w+.5)*img.shape[1]-.5], order=1, mode='constant')
def rect(u, v, w, h, s=1.): return np.clip((w/2-np.abs(u))/s+.5, 0, 1)*np.clip((h/2-np.abs(v))/s+.5, 0, 1)
def colour(P, N, cabin):
    """P (n,3) mm, N normals, cabin: which points are on the cabin -> rgb"""
    A = P*np.array([1, 1, 1]); A[:, 0] = np.abs(A[:, 0]); x, y, z = A.T; C = np.tile(np.array(COL['orange'], np.float32), (len(P), 1))
    def put(m, c): m = np.clip(m, 0, 1)[:, None]; C[:] = C*(1-m)+np.array(COL[c], np.float32)*m
    # cabin: black, orange roof with a white edge, orange rear quarter
    put(cabin*1., 'black'); put(cabin*TV("960,563* 966,520 977,500* 1115,505.5* 1115,563*")(A), 'white'); put(cabin*TV("950,563* 960,520 975,506* 1115,512* 1115,563*")(A), 'orange')
    put(cabin*(y > 700)*(N[:, 1] < .62)*np.clip((x-470)/2, 0, 1)*SV("470,560* 470,535* 490,531.5 511,523 531,511.5* 560,500* 600,500* 600,560*")(A), 'orange')
    # body: dark stripe beside the hood, cowl, window line, door diagonal, silver flash, dark tail
    b = ~cabin; up = N[:, 2] > .35
    put(b*TV("757,508* 769,490.5* 812,477.5 862,470 912,465* 912,482* 880,486* 868,490 838,493.5 800,500.5")(A)*(y < -690), 'black'); put(b*up*TV("839,563* 841,540 847,517 856,502 868,493* 905,470* 930,470* 930,563*")(A), 'black')
    put(b*(y > -748)*SV("240,554.5* 258,553.5* 437,537.5* 477,533.5* 477,500* 240,500*")(A), 'black')
    put(b*(y > -748)*(y < 700)*np.clip((z-np.interp(y, B.YB, B.ZB)+13)/2, 0, 1), 'black')      # seal along the window line
    put(b*(y > -748)*SV("394,540.5* 294,632* 294,660* 401,660* 401,629.5* 414,612 430,590 439,571 443,552 442,530*")(A), 'black')
    put(b*(y > -748)*SV("437,530* 438,552 434,571 425,590 409,612 396,629.5* 396,660* 424,660* 428,629.5* 437,621 448,613.5 460,608.5 468,598 478,580 483.5,561 482.5,548 474,533* 474,520*")(A), 'silver')
    put(b*np.maximum(SV("585.5,553* 598,600* 598,670* 660,670* 660,553*")(A), np.clip((y-1655)/2, 0, 1)*np.maximum(np.clip((776-x)/2, 0, 1), np.clip((rear((0, 224))[1]-z)/2, 0, 1))), 'black')
    # number panels: doors, and one on the right-hand front fender
    c = side((282.5, 591)); s = np.where(P[:, 0] > 0, 1., -1.); u, v = (y-c[0])*s, z-c[1]; on = b*(np.abs(N[:, 0]) > .6)*(y > -740)
    put(on*rect(u, v+72, 304, 92), 'white'); put(on*rect(u, v-22+22, 304, 150), 'yellow'); put(on*rect(u, v-112, 304, 66), 'red'); put(on*stamp(D1, u, v, 270, 140), 'ink')
    o = top((843, 471))*[-1, 1]; w = P[:, :2]-o; e = np.array([.87, .5]); f = np.array([-.5, .87]); u, v = w@e, w@f; on = b*(P[:, 0] < 0)*up
    put(on*rect(u, v+105, 290, 70), 'white'); put(on*rect(u, v+5, 290, 150), 'yellow'); put(on*rect(u, v-112, 290, 60), 'red'); put(on*stamp(D1, u, v+5, 262, 140), 'ink')
    return C
D1 = digits(270, 140); D2 = digits(210, 112)
def occlusion(parts, solids, rays=48, reach=900.):
    """how open each vertex is to the sky, 0..1. solids: everything that can shade it"""
    from mathutils.bvhtree import BVHTree
    V = np.concatenate([m.V for m in solids]+[np.array([(-9e3, -9e3, 0), (9e3, -9e3, 0), (9e3, 9e3, 0), (-9e3, 9e3, 0.)])]); o = np.cumsum([0]+[len(m.V) for m in solids]); F = np.concatenate([m.F+a for m, a in zip(solids, o)]+[np.array([(0, 1, 2), (0, 2, 3)])+o[-1]]); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = np.random.default_rng(1); i = np.arange(rays)+.5; r = np.sqrt(i/rays); a = i*2.399963; D = np.c_[r*np.cos(a), r*np.sin(a), np.sqrt(1-r*r)]; out = []
    for _, m, _ in parts:
        u, k = np.unique(np.round(np.c_[m.V, m.N*50], 1), axis=0, return_inverse=True); p, n = u[:, :3], u[:, 3:]; n = n/np.linalg.norm(n, axis=1)[:, None]; t = np.cross(n, np.where(np.abs(n[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(n, t); q = p+n*3; w = np.zeros(len(u))
        for j in range(len(u)):
            s = tuple(q[j]); c = 0.
            for d in D@np.stack([t[j], b[j], n[j]]): h = T.ray_cast(s, tuple(d), reach)[3]; c += 1. if h is None else min(1., h/reach)
            w[j] = c/rays
        out.append(w[k.ravel()])
    return out
def bake(parts, path, ao=None, more=()):
    """parts from unwrap(): works out the 3D point under every texel, then its colour"""
    img = np.zeros((S, S, 3), np.float32); shade = np.ones((S, S), np.float32); ao = ao or [np.ones(len(m.V)) for _, m, _ in parts]
    for k, (a, b, s, o, p, wh) in CH.items():
        w, h = int(wh[0]*K), int(wh[1]*K); x0, y0 = int(round(p[0]*K)), int(round(p[1]*K)); D = np.full((h, w, 8), np.nan, np.float32); Z = np.full((h, w), -1e9, np.float32); dax, dsg = {'left': (0, 1), 'right': (0, -1), 'cab_left': (0, 1), 'cab_right': (0, -1), 'top': (2, 1), 'front': (1, -1), 'rear': (1, 1)}[k]; lo = np.array([x0, y0])
        for (nm, m, uv), oc, lay in [(*q, 0) for q in zip(parts, ao)]+[(q, np.full(len(q[1].V), np.nan), i+1) for i, l in enumerate(more) for q in l]:      # the lighter versions only fill what the first one leaves open
            if nm not in SKIN: continue
            q = uv*S-lo; T = q[m.F]; ctr = T.mean(1); f = np.where((ctr[:, 0] > 0) & (ctr[:, 1] > 0) & (ctr[:, 0] < w) & (ctr[:, 1] < h))[0]
            for i in f:
                t = T[i]; l = np.maximum(np.floor(t.min(0)-1).astype(int), 0); u = np.minimum(np.ceil(t.max(0)+1).astype(int), [w, h]); gx, gy = np.meshgrid(np.arange(l[0], u[0])+.5, np.arange(l[1], u[1])+.5); d = (t[1, 0]-t[0, 0])*(t[2, 1]-t[0, 1])-(t[1, 1]-t[0, 1])*(t[2, 0]-t[0, 0])
                if abs(d) < 1e-9: continue
                B = ((gx-t[0, 0])*(t[2, 1]-t[0, 1])-(gy-t[0, 1])*(t[2, 0]-t[0, 0]))/d; G = ((t[1, 0]-t[0, 0])*(gy-t[0, 1])-(t[1, 1]-t[0, 1])*(gx-t[0, 0]))/d; A = 1-B-G; e = .02+.6/np.sqrt(abs(d)); g = (A > -e) & (B > -e) & (G > -e)
                if not g.any(): continue
                W = np.stack([A[g], B[g], G[g]], -1); v = m.F[i]; p3 = W@m.V[v]; de = dsg*p3[:, dax]-1e5*lay; zz = Z[l[1]:u[1], l[0]:u[0]]; ok = de > zz[g]; q3 = np.c_[p3, W@m.N[v], np.full(len(W), nm == 'cabin'), W@oc[v]]     # where two skins share a texel the outer one wins
                dd = D[l[1]:u[1], l[0]:u[0]]; t0 = dd[g]; t0[ok] = q3[ok]; dd[g] = t0; t1 = zz[g]; t1[ok] = de[ok]; zz[g] = t1
        ix = nd.distance_transform_edt(np.isnan(D[..., 0]), return_distances=False, return_indices=True); ia = nd.distance_transform_edt(np.isnan(D[..., 7]), return_distances=False, return_indices=True); oc = D[ia[0], ia[1], 7]; D = D[ix[0], ix[1]].reshape(-1, 8); D[:, 7] = oc.ravel()
        # the two coordinates in the chart's own plane are exact everywhere, also past the edge
        gx, gy = np.meshgrid((np.arange(w)+.5+x0)/K-p[0]+o[0], (np.arange(h)+.5+y0)/K-p[1]+o[1]); D[:, a] = s*gx.ravel(); D[:, b] = gy.ravel(); C = colour(D[:, :3].astype(float), D[:, 3:6], D[:, 6] > .5); img[y0:y0+h, x0:x0+w] = C.reshape(h, w, 3); shade[y0:y0+h, x0:x0+w] = D[:, 7].reshape(h, w)
    for n, (u, v) in SW.items(): img[int((v-80)*K):int((v+80)*K), int((u-80)*K):int((u+80)*K)] = COL[n]
    (u, v), (w, h) = PLATE; gx, gy = np.meshgrid((np.arange(int(w*K)+8)-4+.5)/K-w/2, (np.arange(int(h*K)+8)-4+.5)/K-h/2); d = stamp(D2, gx/2, gy/2, 210, 112)[..., None]; y0, x0 = int(v*K)-4, int(u*K)-4; img[y0:y0+gx.shape[0], x0:x0+gx.shape[1]] = np.array(COL['yellow'])*(1-d)+np.array(COL['ink'])*d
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
