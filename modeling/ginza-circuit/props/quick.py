"""Fast test pictures without Blender (embree, one ray per sub-pixel, see-through cards, sky light with occlusion, lamps without shadow, wet road).
PYTHONPATH=<folder with embreex> python3 quick.py out.png s:d:turn[:pitch[:height[:fov]]],...  or  xyz:x:y:z:tx:ty:tz[:fov]   [w=640 r=150 aa=2 ao=4 day=0 world=1 cols=2 look=name~s (nearest one of a prop)]"""
import sys, os, glob, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from PIL import Image, ImageDraw
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
A = dict(a.split('=', 1) for a in sys.argv[3:]); g = lambda k, d: type(d)(A.get(k, d)); t0 = time.time(); PD = WORK+'/props'; LIB = PD+'/lib'; TEX = WORK+'/tex'; W = g('w', 640); H = W*9//16; aa = g('aa', 2); R = g('r', 150.); C = Course(); CAM = []; PL = json.load(open(PD+'/placed.json')); DAY = g('day', 0)
SHEET = sys.argv[2].startswith('#')
if SHEET: PL = {}        # '#name:turn:zoom:height share,name...': every prop alone on a grey floor beside a 1.75 m bar
for i_, q in enumerate(sys.argv[2].strip('#').split(',')):
    k = q.split(':')
    if SHEET:
        h = json.load(open(f"{LIB}/{k[0].split('@')[0]}.json")); lo, hi = np.array(h['lo']), np.array(h['hi']); v = [float(x) for x in k[1:]]; v += [35., 1., .5][len(v):]; o = np.array([i_*300., 0, 0]); PL.setdefault(k[0], []).append([*o, 0., 1., 0]); m = o+(lo+hi)/2; r = max(np.hypot(*(hi-lo)[:2])/2+.3, (hi[2]-min(lo[2], 0))/2*16/9*1.1); a = np.radians(v[0]); d = r/np.tan(np.radians(15))/v[1]; e = np.array([m[0]+np.cos(a)*d, m[1]+np.sin(a)*d, 0]); hz = hi[2]*v[2]; e[2] = max(hz+d*g('tilt', .14), .25); CAM.append((e, a+np.pi, float(np.degrees(np.arctan2(hz-e[2], d))), 30., q)); continue
    if k[0] == 'xyz': v = [float(x) for x in k[1:]]; e = np.array(v[:3]); d = np.array(v[3:6])-e; CAM.append((e, float(np.arctan2(d[1], d[0])), float(np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))), v[6] if len(v) > 6 else 60., q))
    elif '~' in k[0]:       # name~s[:distance[:turn[:height[:fov]]]]: in front of the prop nearest to s
        n, s = k[0].split('~'); L = np.array([[*r[:4]] for r in PL[n]]); r = L[np.argmin(np.hypot(*(L[:, :2]-C.pos(float(s), 0)[:2]).T))]; v = [float(x) for x in k[1:]]+[5., 25., 1.6, 55.][len(k)-1:]; a = r[3]+np.radians(v[1]); e = np.array([r[0]+np.cos(a)*v[0], r[1]+np.sin(a)*v[0], r[2]+v[2]]); h = json.load(open(f'{LIB}/{n}.json')); hz = (h['lo'][2]+h['hi'][2])/2; CAM.append((e, a+np.pi, float(np.degrees(np.arctan2(r[2]+hz-e[2], v[0]))), v[3], q))
    else: v = [float(x) for x in k]; v += [0., 0., 0., 0., 1.6, 75.][len(v):]; CAM.append((C.pos(v[0], v[1], v[4]), float(C.yaw(v[0]))+np.radians(v[2]), v[3], v[5], q))
mats = json.load(open(TEX+'/materials.json')); SH = {}
for f, base in ((TEX+'/signs.json', TEX), (TEX+'/leaves.json', TEX), (PD+'/sheets.json', PD)):
    if os.path.exists(f):
        for k, v in json.load(open(f)).items():
            if isinstance(v, dict) and 'file' in v: SH[k] = base+'/'+os.path.basename(v['file'])
PIC = {}
def pic(f, mode='RGB', k=1):
    if f not in PIC:
        if not os.path.exists(f): PIC[f] = np.full((2, 2, 4), .5, np.float32)
        else: im = Image.open(f).convert('RGBA'); im = im.reduce(k) if k > 1 else im; a = np.asarray(im, np.float32)/255.; a = a.copy(); a[..., :3] **= 2.2; PIC[f] = a
    return PIC[f]
V, T, NR, UV, TI, GL, MT, BK, names, LG = [], [], [], [], [], [], [], [], [], []; no = 0; cache = {}
def add(P, N_, tri, uv, ti, gl, mt, b, nm):
    global no
    base = len(names); names.extend(nm); V.append(P); T.append(tri+no); NR.append(N_); UV.append(uv); TI.append(ti); GL.append(gl); MT.append(mt+base); BK.append(np.full(len(P), b, np.int8)); no += len(P)
def load(f):
    if f not in cache:
        q = np.load(f); cache[f] = (json.loads(str(q['names'])), [(k, q[k+'.pos'], q[k+'.nrm'], q[k+'.tri'], q[k+'.uv'], q[k+'.tint'], q[k+'.glow'], q[k+'.mat'][:, 0]) for k in ('solid', 'glass', 'sign', 'leaf') if k+'.pos' in q.files])
    return cache[f]
BI = dict(solid=0, glass=1, sign=2, leaf=3); eyes = np.array([c[0][:2] for c in CAM]); fwd = np.array([[np.cos(c[1]), np.sin(c[1])] for c in CAM]); fv = [c[3] for c in CAM]
def seen(p, rng): v = np.asarray(p)[:2]-eyes; D = np.hypot(*v.T); return bool(((D < rng) & ((v*fwd).sum(1) > -9)).any()), D.min()
ni = 0
for n, L in PL.items():
    lod = os.path.exists(f'{LIB}/{n}@1.npz'); li = json.load(open(f"{LIB}/{n.split('@')[0]}.json")).get('lights', [])
    for r in L:
        ok, D = seen(r, R) if not SHEET else (True, 0.)
        if not ok: continue
        M = place(r[:3], r[3], r[4]); nm, B = load(f'{LIB}/{n}@1.npz' if lod and D > g('lod', 30.) and not SHEET else f'{LIB}/{n}.npz'); ni += 1
        for k, P, N_, tri, uv, ti, gl, mt in B: add(P@M[:3, :3].T+M[:3, 3], N_@M[:3, :3].T, tri, uv, ti, gl, mt, BI[k], nm)
        if D < 60: LG += [(M[:3, :3]@np.array(l['pos'])+M[:3, 3], np.array(l['color'], float), l['power'], (M[:3, :3]@np.array(l['dir'])/r[4], np.cos(np.radians(l['angle']/2))) if 'dir' in l else None) for l in li]
nw = no
if SHEET:
    for i_, c in enumerate(CAM): h = json.load(open(f"{LIB}/{c[4].split(':')[0].split('@')[0]}.json")); o = np.array([i_*300., 0, 0]); a = c[1]-np.pi; sd_ = np.array([-np.sin(a), np.cos(a), 0]); m = o+(np.array(h['lo'])+h['hi'])/2*[1, 1, 0]; C4 = np.array([(x, y) for x in (h['lo'][0], h['hi'][0]) for y in (h['lo'][1], h['hi'][1])]); w_ = ((C4-(m-o)[:2])@sd_[:2]).max()+.2; p = m+sd_*w_; add(np.array([p, p+sd_*.24, p+sd_*.24+[0, 0, 1.75], p+[0, 0, 1.75]]), np.tile([np.cos(a), np.sin(a), 0], (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]), np.zeros((4, 2)), np.tile([2., .3, .1], (4, 1)), np.zeros((4, 1)), np.zeros(4, int), 0, ['steel_paint']); add(o+np.array([(-140, -140, 0), (140, -140, 0), (140, 140, 0), (-140, 140, 0)]), np.tile([0, 0, 1.], (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]), np.array([(0, 0), (90, 0), (90, 90), (0, 90)])*3., np.full((4, 3), .8), np.zeros((4, 1)), np.zeros(4, int), 0, ['concrete'])
elif g('world', 1):
    for f in glob.glob(WORK+'/ground/*.npz')+glob.glob(WORK+'/facade/fronts/*.npz')+glob.glob(WORK+'/landmark/*.npz'):
        if 'far' in f: continue
        try:
            q = np.load(f); ks = [k for k in q.files if k.endswith('.pos')]
            if not ks: continue
            lo = np.min([q[k].min(0) for k in ks], 0)[:2]; hi = np.max([q[k].max(0) for k in ks], 0)[:2]
            if min(np.hypot(*np.maximum(0, np.maximum(lo-c, c-hi))) for c in eyes) > R*(.7 if 'ground' in f else 1): continue
            load(f)
        except Exception: print('unreadable now', os.path.basename(f)); continue
        nm, B = load(f); [add(P, N_, tri, uv, ti, gl, mt, BI[k], nm) for k, P, N_, tri, uv, ti, gl, mt in B]
if not SHEET and (g('plain', 0) or nw == no):
    import pickle; from lay import BL, zat, roof
    for b in BL:
        if min(b.distance(__import__('shapely').Point(e)) for e in eyes) > R: continue
        r = np.array(b.exterior.coords)[:-1]; k = len(r); add(np.r_[np.c_[r, np.full(k, -2.)], np.c_[r, np.full(k, 30.)]], np.repeat([[0, 0, 1.]], 2*k, 0), np.concatenate([[(j, (j+1) % k, (j+1) % k+k), (j, (j+1) % k+k, j+k)] for j in range(k)]), np.zeros((2*k, 2)), np.full((2*k, 3), .7), np.zeros((2*k, 1)), np.zeros(2*k, int), 0, ['concrete'])
V, T, NR, UV, TI, GL, MT, BK = [np.concatenate(x) for x in (V, T, NR, UV, TI, GL, MT, BK)]; sc = rtcs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32), T.astype(np.int32)); print(ni, 'props,', len(T), 'triangles, load', round(time.time()-t0, 1), flush=True); rng = np.random.default_rng(1); FEN = np.array([n == 'fence' for n in names]); ROADY = np.array([n.startswith(('asphalt', 'road', 'paint_road')) for n in names])
def sky(d): z = np.clip(d[:, 2:3], -.1, 1); a = np.array((.62, .5, .48)); b = np.array((.25, .33, .5)); c = np.array((.08, .13, .25)); t = np.clip(z/.25, 0, 1); u = np.clip((z-.25)/.75, 0, 1); s = (a*(1-t)+b*t)*(1-u)+c*u; return s if not DAY else s*0+.9
def tex(u_, im, rep): y, x = im.shape[:2]; v = 1-u_[:, 1]; a = (v % 1*y).astype(int) % y if rep else np.clip((v*y).astype(int), 0, y-1); b = (u_[:, 0] % 1*x).astype(int) % x if rep else np.clip((u_[:, 0]*x).astype(int), 0, x-1); return im[a, b]
def trace(O, D, deep=0):
    n = len(O); col = np.zeros((n, 3)); live = np.arange(n); O = O.copy(); w8 = np.ones(n)
    for step in range(12):
        r = sc.run(O[live].astype(np.float32), D[live].astype(np.float32), output=1); hit = r['primID'] >= 0; m = live[~hit]; col[m] += sky(D[m])*w8[m, None]; live = live[hit]
        if not len(live): break
        pr = r['primID'][hit]; u, v = r['u'][hit][:, None], r['v'][hit][:, None]; tf = r['tfar'][hit]; t = T[pr]; w = 1-u-v; ip = lambda X: X[t[:, 0]]*w+X[t[:, 1]]*u+X[t[:, 2]]*v; Di = D[live]; P = O[live]+Di*tf[:, None]; N = ip(NR); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; Ng = np.cross(V[t[:, 1]]-V[t[:, 0]], V[t[:, 2]]-V[t[:, 0]]); Ng /= np.maximum(np.linalg.norm(Ng, axis=1), 1e-12)[:, None]; back = (Ng*Di).sum(1) > .02; uv, ti, gl = ip(UV), ip(TI), ip(GL); mt = MT[t[:, 0]]; bk = BK[t[:, 0]]; al = np.full((len(live), 3), .5); op = np.ones(len(live)); far = np.linalg.norm(P-CAM0, axis=1)
        for k in np.unique(mt):
            s = np.where(mt == k)[0]; nm = names[k]; b = bk[s[0]]
            if b == 0:
                f = mats.get(nm, {}); im = pic(f'{TEX}/{nm}_a.jpg', k=2); tl = np.array(f.get('tile_xy') or [f.get('tile', 1.)]*2); al[s] = tex(uv[s]/tl, im, True)[:, :3]*ti[s]
            elif b == 1: al[s] = (.9, .7, .45); gl[s] = .8
            else:
                q = tex(uv[s], pic(SH.get(nm, '?')), nm in ('fence', 'led')); al[s] = q[:, :3]*ti[s]
                if b == 3: op[s] = q[:, 3] > .4 if nm != 'fence' else np.where(far[s] > 9, .178, q[:, 3])
        fb = FEN[mt] & back; op[fb] = 0; vis = np.zeros(len(live)); nn = np.where((back & (bk != 3))[:, None], -N, N); k_ = g('ao', 4) if not deep else 1; sh = np.where(op > .02)[0]
        if len(sh):
            for _ in range(k_): x = rng.normal(size=(len(sh), 3)); x /= np.linalg.norm(x, axis=1)[:, None]; e = nn[sh]+x*.98; e /= np.linalg.norm(e, axis=1)[:, None]; q = sc.run((P[sh]+nn[sh]*.02).astype(np.float32), e.astype(np.float32), output=1); vis[sh] += np.where(q['primID'] < 0, 1., np.clip(q['tfar']/6., 0, 1)*.6)/k_
        c = vis[:, None]*np.array((.42, .5, .68))*(.35+.65*np.clip(nn[:, 2:3]*.5+.5, 0, 1))*(.62 if not DAY else 1.5)
        for lp, lc, pw, sp in LG:
            q = lp-P; d2 = (q*q).sum(1); w_ = d2 < 900
            if not w_.any(): continue
            q = q[w_]/np.sqrt(d2[w_])[:, None]; e = pw/(4*np.pi**2)/np.maximum(d2[w_], .05)*np.clip((nn[w_]*q).sum(1), 0, 1)
            if sp: e = e*np.clip(((-q*sp[0]).sum(1)-sp[1])/(1-sp[1])*2.5, 0, 1)
            c[w_] += e[:, None]*lc
        c = al*c+al*gl
        c[back & (bk != 3)] = (1.5, 0, 1.5) if not deep else 0
        wet = ROADY[mt] & (N[:, 2] > .8)
        if wet.any() and not deep: s = np.where(wet)[0]; nr = np.array([0, 0, 1.])+rng.normal(size=(len(s), 3))*np.array((.035, .035, 0)); nr /= np.linalg.norm(nr, axis=1)[:, None]; cs = -(Di[s]*nr).sum(1); rf = Di[s]+2*cs[:, None]*nr; fr = .03+.97*(1-np.clip(cs, 0, 1))**5; c[s] = c[s]*(1-fr[:, None])+trace(P[s]+[0, 0, .01], rf, 1)*fr[:, None]
        f_ = np.exp(-tf/1400.)[:, None]; c = c*f_+np.array((.4, .4, .46))*(1-f_); col[live] += c*(op*w8[live])[:, None]; w8[live] *= 1-op; O[live] = P+Di*.0006; live = live[w8[live] > .03]
        if not len(live): break
    return col
I = []
for p, yaw, pitch, fov, lab in CAM:
    CAM0 = p; w, h = W*aa, H*aa; fx = np.tan(np.radians(fov)/2); X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*fx, (1-(np.arange(h)+.5)/h*2)*fx*h/w); cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch)); F = np.array((np.cos(yaw)*cp, np.sin(yaw)*cp, sp)); Rg = np.array((np.sin(yaw), -np.cos(yaw), 0)); Up = np.cross(Rg, F); D = F+X.reshape(-1, 1)*Rg+Y.reshape(-1, 1)*Up; D /= np.linalg.norm(D, axis=1)[:, None]; c = np.concatenate([trace(np.repeat(p[None], len(d), 0), d) for d in np.array_split(D, max(1, len(D)//200000))])*2**g('ev', .6); c = np.minimum(c, 12).reshape(H, aa, W, aa, 3).mean((1, 3)); x = c*.62; c = np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14), 0, 1)**(1/2.2); im = Image.fromarray((c*255).astype(np.uint8)); ImageDraw.Draw(im).text((4, 4), lab, fill='yellow'); I.append(im)
k = min(len(I), g('cols', 2)); O = Image.new('RGB', (W*k, H*((len(I)+k-1)//k))); [O.paste(x, (i % k*W, i//k*H)) for i, x in enumerate(I)]; O.save(sys.argv[1]); print(len(I), 'pictures', round(time.time()-t0, 1), 's')
