"""quick look without Blender: one camera ray per sub-pixel (embree), textures, rooms with parallax, sky light with ambient occlusion. Back faces that the player would see through are painted magenta.
PYTHONPATH=<folder with embreex> python3 ray.py out.png list=s:d:yaw:pitch[:fov[:eye]],... [w=640 aa=2 r=140 files=glob front=<id> ]"""
import sys, os, glob, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from PIL import Image, ImageDraw
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
A = dict(a.split('=', 1) for a in sys.argv[2:]); g = lambda k, d: type(d)(A.get(k, d)); FD = os.environ.get('FACADE', WORK+'/facade'); TEX = WORK+'/tex'; W, H_ = g('w', 640), g('h', g('w', 640)*9//16); aa = g('aa', 2); C = Course(); t0 = time.time()
CAM = []                                   # (position, yaw, pitch, fov, label)
if 'list' in A:
    for q in A['list'].split(','): x = [float(v) for v in q.split(':')]; x += [4., 75., 1.6][len(x)-3:]; CAM.append((C.pos(x[0], x[1], x[5]), float(C.yaw(x[0]))+np.radians(x[2]), x[3], x[4], q))
if 'solo' in A:                             # each front alone, whole height, a little from the side: solo=id,id-id,...
    AL = {f['id']: f for f in fronts()+(json.load(open(FD+'/extra.json')) if os.path.exists(FD+'/extra.json') else [])}; ids = [j for q in A['solo'].split(',') for j in (range(int(q.split('-')[0]), int(q.split('-')[-1])+1)) if os.path.exists(FD+f'/fronts/{j}.npz')]
    for j in ids: f = AL[j]; J = json.load(open(FD+f'/fronts/{j}.json')); n = np.array(f['n']); t = np.array([-n[1], n[0]]); m = (np.array(f['p0'])+f['p1'])/2; h = J['z1']-J['z0']; lo_, hi_ = g('lo', 0.), g('hi', 999.); hh = min(h, hi_)-lo_; d = max(hh*1.05, f['len']*1.15*H_/W, 4)*g('dist', 1.); p = m+n*d-t*d*g('side', .25); q = np.r_[m, J['z0']+lo_+hh/2]-np.r_[p, J['z0']+lo_+hh*g('ey', .45)]; CAM.append((np.r_[p, J['z0']+lo_+hh*g('ey', .45)], float(np.arctan2(q[1], q[0])), float(np.degrees(np.arctan2(q[2], np.hypot(*q[:2])))), 2*np.degrees(np.arctan(.56*W/H_)), f'{j} {J["style"]}'.replace(' ', ': ')))
if 'front' in A:                            # straight in front of fronts: id[:distance[:shift[:eye[:pitch]]]]
    AL = {f['id']: f for f in fronts()+(json.load(open(FD+'/extra.json')) if os.path.exists(FD+'/extra.json') else [])}
    for q in A['front'].split(','): x = [float(v) for v in q.split(':')]; x += [9., 0., 1.6, 4., 0., 75.][len(x)-1:]; f = AL[int(x[0])]; n = np.array(f['n']); m = (np.array(f['p0'])+f['p1'])/2; t = np.array([-n[1], n[0]]); p = m+n*x[1]+t*x[2]; CAM.append((np.r_[p, f['z0']+x[3]], float(np.arctan2(-n[1], -n[0]))+np.radians(x[5]), x[4], x[6], q))
PC = np.array([c[0][:2] for c in CAM]) if CAM else C.c[::20]; R = g('r', 140.); signs = json.load(open(TEX+'/signs.json')); rooms = json.load(open(TEX+'/rooms.json')); mats = json.load(open(TEX+'/materials.json')); PIC = {}
def pic(f, k=4):
    if f not in PIC: PIC[f] = (np.asarray(Image.open(f).convert('RGB').reduce(k), np.float32)/255.)**2.2 if os.path.exists(f) else np.full((2, 2, 3), .5, np.float32)
    return PIC[f]
SRC = []; BAD = []
def clear():
    global V, T, NR, UV, TI, GL, SZ, MT, BK, names, no
    V, T, NR, UV, TI, GL, SZ, MT, BK, names, no = [], [], [], [], [], [], [], [], [], [], 0
clear()
def load(f, lim):
    global no
    q = np.load(f); ks = [k[:-4] for k in q.files if k.endswith('.pos')]
    if not ks: return
    lo = np.min([q[k+'.pos'].min(0) for k in ks], 0)[:2]; hi = np.max([q[k+'.pos'].max(0) for k in ks], 0)[:2]
    if min(np.hypot(*np.maximum(0, np.maximum(lo-c, c-hi))) for c in PC) > lim: return
    nm = json.loads(str(q['names'])); base = len(names); 
    for k in ks:
        P = q[k+'.pos']; V.append(P); T.append(q[k+'.tri']+no); NR.append(q[k+'.nrm']); UV.append(q[k+'.uv']); TI.append(q[k+'.tint']); GL.append(q[k+'.glow']); SZ.append(q[k+'.size']); MT.append(q[k+'.mat'][:, 0]+base); BK.append(np.full(len(P), 'solid glass sign leaf'.split().index(k), np.int8)); no += len(P)
    names.extend(nm); SRC.append((no, os.path.relpath(f, WORK)))
if 'solo' in A: pass
elif 'files' in A: [load(f, 1e9) for p in A['files'].split(';') for f in glob.glob(p)]
else:
    for f in glob.glob(FD+'/fronts/*.npz'): load(f, R)
    if g('back', 1): [load(f, R*(4 if 'far' in f else 2)) for f in glob.glob(FD+'/back/*.npz')]
    if g('gnd', 1): [load(f, min(R, 100)) for f in glob.glob(WORK+'/ground/*.npz')]
    if g('land', 1): [load(f, R*2) for f in glob.glob(os.environ.get('LANDMARK', WORK+'/landmark')+'/*.npz')]
    if g('props', 0): [load(f, R) for f in glob.glob(WORK+'/props/*.npz')]
def close():
    global V, T, NR, UV, TI, GL, SZ, MT, BK, sc
    V, T, NR, UV, TI, GL, SZ, MT, BK = [np.concatenate(x) for x in (V, T, NR, UV, TI, GL, SZ, MT, BK)]; sc = rtcs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32), T.astype(np.int32))
if 'solo' not in A: close()
rng = np.random.default_rng(1); print(len(T), 'triangles, load', round(time.time()-t0, 1), flush=True); rng = np.random.default_rng(1)
def sky(d): z = np.clip(d[:, 2:3], -.1, 1); a = np.array((.62, .5, .48)); b = np.array((.25, .33, .5)); c = np.array((.08, .13, .25)); t = np.clip(z/.25, 0, 1); u = np.clip((z-.25)/.75, 0, 1); return (a*(1-t)+b*t)*(1-u)+c*u
def shade(O, D):
    r = sc.run(O.astype(np.float32), D.astype(np.float32), output=1); hit = r['primID'] >= 0; col = sky(D); i = np.where(hit)[0]
    if not len(i): return col
    pr = r['primID'][i]; u, v = r['u'][i][:, None], r['v'][i][:, None]; t = T[pr]; w = 1-u-v; ip = lambda X: X[t[:, 0]]*w+X[t[:, 1]]*u+X[t[:, 2]]*v; P = O[i]+D[i]*r['tfar'][i][:, None]; N = ip(NR); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; Ng = np.cross(V[t[:, 1]]-V[t[:, 0]], V[t[:, 2]]-V[t[:, 0]]); Ng /= np.maximum(np.linalg.norm(Ng, axis=1), 1e-12)[:, None]; uv, ti, gl, m, bk = ip(UV), ip(TI), ip(GL), MT[t[:, 0]], BK[t[:, 0]]; c = np.zeros((len(i), 3));  back = (Ng*D[i]).sum(1) > .02
    n_ao = g('ao', 5); LF = g('amb', 1.); vis = np.zeros(len(i)); nn = np.where(back[:, None], -N, N)
    for _ in range(n_ao): x = rng.normal(size=N.shape); x /= np.linalg.norm(x, axis=1)[:, None]; e = nn+x*.98; e /= np.linalg.norm(e, axis=1)[:, None]; q = sc.run((P+nn*.01).astype(np.float32), e.astype(np.float32), output=1); vis += np.where(q['primID'] < 0, 1., np.clip(q['tfar']/6., 0, 1)*.6)/n_ao
    h = P[:, 2]-3.5; amb = vis[:, None]*(np.array((.42, .5, .68))*(.35+.65*np.clip(N[:, 2:3]*.5+.5, 0, 1))*.5+np.array((1., .8, .58))*.55*np.exp(-np.maximum(h, 0)/3.5)[:, None])
    amb = amb*LF
    for k in np.unique(m):
        s_ = np.where(m == k)[0]; nm = names[k]; b = bk[s_[0]]
        if b == 0:
            f = mats.get(nm, {}); im = pic(f'{TEX}/{nm}_a.jpg', 1 if f.get('group') != 'far' else 2); tl = np.array(f.get('tile_xy') or [f.get('tile', 1.)]*2); q = uv[s_]/tl; y, x = im.shape[:2]; a = im[((1-q[:, 1]) % 1*y).astype(int) % y, (q[:, 0] % 1*x).astype(int) % x]*ti[s_]
            if f.get('group') == 'far':     # windows by chance
                mk = np.asarray(Image.open(f'{TEX}/{nm}_m.jpg').convert('RGB'))[..., 2] if nm+'M' not in PIC else PIC[nm+'M']; PIC[nm+'M'] = mk; z = mk[((1-q[:, 1]) % 1*mk.shape[0]).astype(int) % mk.shape[0], (q[:, 0] % 1*mk.shape[1]).astype(int) % mk.shape[1]] > 128; cell = np.floor(q*4).astype(np.int64); hs = np.abs(np.sin(cell[:, 0]*12.9898+cell[:, 1]*78.233+np.round(ti[s_][:, 0]*9)*3.7)*43758.5453) % 1; a = a+(z & (hs < .45))[:, None]*np.array((1., .85, .62))*4*(.5+hs[:, None])
                a = np.where((z & (hs < .45))[:, None], a, a)
            c[s_] = a*amb[s_]+a*gl[s_]
        elif b == 1:
            f = rooms.get(nm[5:]); 
            if f is None: c[s_] = .5; continue
            im = pic(TEX+'/'+f['file'], 2); sz = ip(SZ)[s_]; dp = f['depth']; w_, h_ = f['w'], f['h']; X = (uv[s_]-.5)*[w_, h_]; tt = np.cross((0, 0, 1.), N[s_]); tt /= np.maximum(np.linalg.norm(tt, axis=1), 1e-6)[:, None]; dl = np.c_[(D[i][s_]*tt).sum(1)*w_/np.maximum(sz[:, 0], .1), D[i][s_][:, 2]*h_/np.maximum(sz[:, 1], .1), -(D[i][s_]*N[s_]).sum(1)]; dz = np.maximum(dl[:, 2], 1e-4)
            tb = dp/dz; tx = (np.sign(dl[:, 0])*w_/2-X[:, 0])/np.where(np.abs(dl[:, 0]) < 1e-6, 1e-6, dl[:, 0]); ty = (np.sign(dl[:, 1])*h_/2-X[:, 1])/np.where(np.abs(dl[:, 1]) < 1e-6, 1e-6, dl[:, 1]); tm = np.minimum(np.minimum(tb, tx), ty); q = X+dl[:, :2]*tm[:, None]; z = dz*tm; k_ = dp/(dp+z); U = np.clip(.5+q/[w_, h_]*k_[:, None], .003, .997); a_ = f['uv']; y, x = im.shape[:2]; c[s_] = im[np.clip(((1-(a_[1]+U[:, 1]*(a_[3]-a_[1])))*y).astype(int), 0, y-1), np.clip(((a_[0]+U[:, 0]*(a_[2]-a_[0]))*x).astype(int), 0, x-1)]*f['gain']*ti[s_]
            fr = .04+.96*(1-np.clip(dz, 0, 1))**5; rf = D[i][s_]-2*(D[i][s_]*N[s_]).sum(1)[:, None]*N[s_]; c[s_] = c[s_]*(1-fr[:, None])+sky(rf)*fr[:, None]
        else:
            f = signs.get(nm) or {}; p_ = TEX+'/'+f.get('file', 'leaves.png' if b == 3 else '?'); im = pic(p_, 1); y, x = im.shape[:2]; q = uv[s_]; a = im[np.clip(((1-q[:, 1])*y).astype(int), 0, y-1), np.clip((q[:, 0]*x).astype(int), 0, x-1)]*ti[s_]; c[s_] = a*amb[s_]+a*gl[s_]
    gd = np.array([names[k] == 'glass_dark' or names[k].startswith('metal_dark') for k in range(len(names))])[m]
    if gd.any(): d = D[i][gd]; N_ = N[gd]; rf = d-2*(d*N_).sum(1)[:, None]*N_; fr = .05+.95*(1-np.clip(-(d*N_).sum(1), 0, 1))**5; c[gd] = c[gd]+sky(rf)*(fr*vis[gd])[:, None]
    bb = back & (bk != 3); c[bb] = (1.5, 0, 1.5); BAD.append((t[bb, 0], P[bb], Ng[bb], m[bb], r['tfar'][i][bb])); f_ = np.exp(-r['tfar'][i]/1400.)[:, None]; col[i] = c*f_+np.array((.4, .4, .46))*(1-f_); return col
def rays(p, yaw, pitch, fov, w, h):
    fx = np.tan(np.radians(fov)/2); X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*fx, (1-(np.arange(h)+.5)/h*2)*fx*h/w); cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch)); F = np.array((np.cos(yaw)*cp, np.sin(yaw)*cp, sp)); Rg = np.array((np.sin(yaw), -np.cos(yaw), 0)); D = F+X.reshape(-1, 1)*Rg+Y.reshape(-1, 1)*np.cross(Rg, F); return D/np.linalg.norm(D, axis=1)[:, None]
if 'scan' in A:                             # whole lap, rays only: which triangles does the player see from behind -> double.json
    st = g('scan', 30.); E_ = V[T]; NN = np.cross(E_[:, 1]-E_[:, 0], E_[:, 2]-E_[:, 0]); CE = E_.mean(1); cnt = np.zeros(len(T), int); e = np.array([x[0] for x in SRC]); leaf = BK[T[:, 0]] == 3; hits = 0; VW = {}
    for s in np.arange(g('s0', 0.), g('s1', float(C.N)), st):
        for d, ys in ((0., (0, 90, 180, 270)), (11.5, (-60, -120, 60)), (-11.5, (60, 120, -60))):
            p = C.pos(s, d, 1.6 if d else 1.15)
            if d and surface(p[None, :2]+[[0, 0], [.4, .4], [-.4, -.4], [.4, -.4], [-.4, .4]]).min() <= 0: continue     # not on the street
            for y in ys:
                D = rays(p, float(C.yaw(s))+np.radians(y), 17., 92., 330, 230); i = sc.run(np.repeat(p[None], len(D), 0).astype(np.float32), D.astype(np.float32), output=1)['primID']; k = i >= 0; i = i[k]; b = ((NN[i]*D[k]).sum(1) > 0)&~leaf[i]; 
                if b.mean() > .3 if len(b) else True: continue        # camera inside something
                np.add.at(cnt, i[b], 1); hits += k.sum()
                for f_, m_ in zip(*np.unique(np.searchsorted(e, T[i[b], 0], 'right'), return_counts=True)): VW[f_] = max(VW.get(f_, (0,)), (int(m_), f'{s:.0f}:{d}:{y}:17:92:{1.6 if d else 1.15}'))
    j = np.where(cnt >= g('min', 2))[0]; fi = np.searchsorted(e, T[j, 0], 'right'); O = {}; Kd = {}
    for t, f in zip(j, fi): n_ = SRC[f][1]; O.setdefault(n_, []).append(CE[t].round(3).tolist()); q = Kd.setdefault((n_.split('/')[0]+'/'+n_.split('/')[1] if 'facade' in n_ else n_, names[MT[T[t, 0]]]), [0, 0, None]); q[0] += cnt[t]; q[1] += 1; q[2] = (n_.split('/')[-1], CE[t].round(1).tolist()) if q[2] is None or cnt[t] > q[3] else q[2]; q[3:] = [max(cnt[t], q[3] if len(q) > 3 else 0)]
    json.dump(O, open(A['out'] if 'out' in A else FD+'/double.json', 'w')); print('pixels', hits, 'from behind', cnt.sum(), 'triangles', len(j), round(time.time()-t0), 's'); [print(*k, *v) for k, v in sorted(Kd.items(), key=lambda z: -z[1][0])[:g('top', 12)]]; [print(SRC[f][1], *v) for f, v in sorted(VW.items(), key=lambda z: -z[1][0])[:g('views', 26)]]; sys.exit()
if 'cover' in A:                            # which simple walls behind the fronts fill most of the driver's picture -> cover.json
    e = np.array([x[0] for x in SRC]); isb = np.array(['facade/back/' in x[1] for x in SRC]); far_ = np.array([n.startswith('far_') for n in names]); cnt = np.zeros(len(T)); dm = np.full(len(T), 1e9)
    for s in np.arange(0., C.N, g('cover', 15.)):
        p = C.pos(s, 0., 1.15)
        for y in (0, 42, -42): D = rays(p, float(C.yaw(s))+np.radians(y), 12., 60., 260, 170); r = sc.run(np.repeat(p[None], len(D), 0).astype(np.float32), D.astype(np.float32), output=1); i = r['primID']; k = i >= 0; i = i[k]; np.add.at(cnt, i, 1); np.minimum.at(dm, i, r['tfar'][k])
    k = (cnt > 0)&isb[np.minimum(np.searchsorted(e, T[:, 0], 'right'), len(e)-1)]&far_[MT[T[:, 0]]]; E_ = V[T[k]]; n = np.cross(E_[:, 1]-E_[:, 0], E_[:, 2]-E_[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; json.dump([[*c.round(2).tolist(), *m.round(3).tolist(), int(q), round(float(d), 1)] for c, m, q, d in zip(E_.mean(1), n, cnt[k], dm[k])], open(FD+'/cover.json', 'w')); print(k.sum(), 'triangles', cnt[k].sum(), 'of', cnt.sum()); sys.exit()
if 'probe' in A:
    for (p, yaw, pitch, fov, lab), q in zip(CAM, A['probe'].split(',')):
        x, y = [float(v) for v in q.split(':')]; D = rays(p, yaw, pitch, fov, W, H_)[int(y*H_)*W+int(x*W)][None]; r = sc.run(p[None].astype(np.float32), D.astype(np.float32), output=1); i = r['primID'][0]; print(lab, q, SRC[np.searchsorted([z[0] for z in SRC], T[i, 0], 'right')][1], names[MT[T[i, 0]]], (p+D[0]*r['tfar'][0]).round(1), 'dist', r['tfar'][0].round(1))
    sys.exit()
I = []
for p, yaw, pitch, fov, lab in CAM:
    if 'solo' in A: clear(); load(FD+f'/fronts/{lab.split(":")[0]}.npz', 1e9); close(); lab += f' {len(T)}'
    w, h = W*aa, H_*aa; fx = np.tan(np.radians(fov)/2); X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*fx, (1-(np.arange(h)+.5)/h*2)*fx*h/w); cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch)); F = np.array((np.cos(yaw)*cp, np.sin(yaw)*cp, sp)); Rg = np.array((np.sin(yaw), -np.cos(yaw), 0)); Up = np.cross(Rg, F); D = F+X.reshape(-1, 1)*Rg+Y.reshape(-1, 1)*Up; D /= np.linalg.norm(D, axis=1)[:, None]; c = np.concatenate([shade(np.repeat(p[None], len(d), 0), d) for d in np.array_split(D, max(1, len(D)//600000))]); c = c*2**g('ev', 0.); c = np.minimum(c, 12).reshape(h, w, 3).reshape(H_, aa, W, aa, 3).mean((1, 3)); x = c*.62; c = np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14), 0, 1)**(1/2.2); im = Image.fromarray((c*255).astype(np.uint8)); ImageDraw.Draw(im).text((4, 4), lab, fill='yellow'); I.append(im)
if g('report', 0) and BAD:                 # which back faces are seen: file, layer, normal, count, place
    v, P_, N_, m_, t_ = [np.concatenate(x) for x in zip(*BAD)]; e = np.array([x[0] for x in SRC]); f_ = np.searchsorted(e, v, 'right'); K = {}
    for a, p, n, q, d in zip(f_, P_, N_, m_, t_): K.setdefault((SRC[a][1], names[q], *np.round(n, 1).tolist(), *np.round(p[:2]/4).astype(int).tolist()), []).append((*p, d))
    for k_, x in sorted(K.items(), key=lambda z: -len(z[1]))[:g('report', 0)]: x = np.array(x); s_, d_ = C.sd(x[:, :2].mean(0)[None]); print(len(x), k_[:2], 'n', k_[2:5], 'at', x.min(0)[:3].round(2), x.max(0)[:3].round(2), 's %.0f d %.1f' % (s_[0], d_[0]), 'dist %.0f' % x[:, 3].mean())
k = min(len(I), g('cols', 2 if W > 560 else 3 if W > 340 else 5)); O = Image.new('RGB', (W*k, H_*((len(I)+k-1)//k))); [O.paste(x, (i % k*W, i//k*H_)) for i, x in enumerate(I)]; O.save(sys.argv[1]); print(len(I), 'pictures', round(time.time()-t0, 1), 's')
