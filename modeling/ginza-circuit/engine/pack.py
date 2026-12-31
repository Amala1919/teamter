"""Everything of the work folder -> web/data (packed blocks, pictures, manifest.json) + the page itself.
python3 pack.py [mesh] [tex] [light] [cars] [course] [page]   (nothing named = all of them)
Parts that do not exist yet are replaced by the stand-ins of standin.py."""
import sys, os, glob, gzip, shutil, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
from PIL import Image
import codec, standin
Image.MAX_IMAGE_PIXELS = None
WEB = WORK+'/web'; D = WEB+'/data'; HERE = os.path.dirname(os.path.abspath(__file__)); TEX = WORK+'/tex'; LIGHT = WORK+'/light'; PROPS = WORK+'/props'; ST = WORK+'/standin'
CH = 60; FARD = 75.; T0 = time.time()
log = lambda *a: print('%5.1f' % (time.time()-T0), *a, flush=True)
def js(f, d=None):
    try: return json.load(open(f))
    except FileNotFoundError: return {} if d is None else d
C = Course(); MAN = js(D+'/manifest.json')
def put(name, raw, z=True):
    """write a data file, return its entry"""
    b = gzip.compress(raw, 9, mtime=0) if z else raw; name = mark(name, b); f = D+'/'+name; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b); return dict(file=name, bytes=len(b), raw=len(raw))
def mark(name, b): import hashlib; a, e = os.path.splitext(name); return f'{a}-{hashlib.md5(b).hexdigest()[:5]}{e}'      # new content = new name: a page that is open keeps working while this runs
def tidy():
    """remove files that the manifest no longer names"""
    import re; t = set(re.findall(r'"file": "([^"]+)"', json.dumps(MAN)))|{'manifest.json', 'cars/cars.json'}; [os.remove(f) for f in glob.glob(D+'/**/*.*', recursive=True) if os.path.relpath(f, D) not in t]
DEFAULT = 'asphalt asphalt_new paving_granite paving_tile paving_sett kerb_granite tactile grate concrete line_white line_yellow stone_light stone_dark stone_warm granite_rough tile_white tile_brown terracotta brick_red plaster concrete_board concrete_panel metal_panel metal_dark metal_perf louver glass_dark steel_paint steel_rust galvanized chrome brass plastic rubber wood fabric corrugated roof kerb_paint tarp bark far_office far_strip far_grid far_glass far_tile far_back'.split()
TILE = dict(asphalt=3, asphalt_new=3, paving_granite=2.4, paving_tile=1.2, paving_sett=1.5, kerb_granite=1.2, tactile=.6, grate=.5, concrete=3, stone_light=2.4, stone_dark=2.4, stone_warm=2.4, granite_rough=1.5, tile_brown=1.2, terracotta=1.2, brick_red=1.2, plaster=3, concrete_board=2.4, concrete_panel=2, metal_panel=2.4, metal_dark=1.2, metal_perf=.6, louver=.6, glass_dark=2, steel_rust=2, galvanized=.8, rubber=.5, wood=1.5, fabric=.6, roof=4)
POROUS = dict(asphalt=.8, asphalt_new=.75, concrete=.8, plaster=.6, brick_red=.7, wood=.6, fabric=.6, bark=.6, concrete_board=.7, concrete_panel=.6, paving_granite=.45, paving_tile=.45, paving_sett=.45, kerb_granite=.45, stone_light=.4, stone_warm=.45, terracotta=.45, granite_rough=.4, tarp=.2)
METAL = 'metal_panel metal_dark metal_perf louver galvanized chrome brass corrugated grate'.split()
ORGANIC = 'asphalt asphalt_new concrete granite_rough plaster roof steel_rust rubber stone_dark tarp galvanized bark concrete_board'.split()      # no pattern: the picture may be shifted to hide its repeats
def materials():
    M = js(TEX+'/materials.json'); L = list(dict.fromkeys(DEFAULT+[k for k in M if isinstance(M[k], dict)])); out = []
    for n in L:
        q = M.get(n, {}); met = q.get('metal', n in METAL); t = float(q.get('tile', TILE.get(n, 12.8 if n.startswith('far') else 1.))); xy = q.get('tile_xy') or ([12.8, 14.4] if n.startswith('far') else [t, t]); out.append(dict(name=n, tile=[float(x) for x in xy], porous=float(q.get('porous', POROUS.get(n, 0.))), metal=float(met), height=float(q.get('height_mm', 2.) or 0), organic=int(n in ORGANIC), far=int(n.startswith('far'))))
    return out
LAY = materials(); LI = {m['name']: i for i, m in enumerate(LAY)}
def sheets():
    """all picture sheets: signs, leaves, extra ones of the props"""
    S = {}
    for f, base, kind in ((TEX+'/signs.json', TEX, 'sign'), (TEX+'/leaves.json', TEX, 'leaf'), (PROPS+'/sheets.json', PROPS, 'sign')):
        J = js(f)
        for k, v in (J.get('sheets', J)).items():
            if isinstance(v, dict) and 'file' in v: S[k] = dict(path=base+'/'+os.path.basename(v['file']), kind='leaf' if k == 'fence' else kind, repeat=bool(v.get('repeat')), cover=v.get('cover'), gain=v.get('gain', 1.), items=v.get('items', {}))
    return S
SH = sheets()
def roomdata():
    J = js(TEX+'/rooms.json')
    if not J: f, J = standin.rooms(); return [f], [dict(name=k, sheet=0, gain=5., **v) for k, v in J.items()], dict(note='stand-in')
    S = J.get('sheets', {}); names = list(S); files = [TEX+'/'+os.path.basename(S[k]['file']) for k in names]; R = []
    if not files: files = [next(f for f in (TEX+'/rooms.jpg', TEX+'/rooms.png', TEX+'/rooms.webp') if os.path.exists(f))]
    for k, v in J.items():
        if isinstance(v, dict) and 'uv' in v: R.append(dict(v, name=k, sheet=names.index(v['sheet']) if v.get('sheet') in names else 0))
    return files, R, {k: v for k, v in J.items() if k not in S and not (isinstance(v, dict) and 'uv' in v) and k != 'sheets'}
ROOMF, ROOMS, ROOMNOTE = roomdata(); RI = {r['name']: i for i, r in enumerate(ROOMS)}; [RI.setdefault(a, RI[b]) for a, b in dict(cafe='coffee', office='office_a', shop='bags', boutique='dresses', hotel='lobby', apartment='home').items() if b in RI]; RI['clear'] = 1023      # clear pane with real things behind it
# ------------------------------------------------------------------ meshes
def files():
    F = []
    for key, pat in (('fronts', 'facade/fronts/*.npz'), ('back', 'facade/back/*.npz'), ('landmark', 'landmark/*.npz'), ('ground', 'ground/*.npz')):
        g = sorted(glob.glob(WORK+'/'+pat)); std = not g; g = g or sorted(glob.glob(ST+'/'+pat)); F += [(key, os.path.splitext(os.path.basename(f))[0], f) for f in g]; log(key, len(g), 'stand-in' if std else '')
    if not os.path.exists(PROPS+'/placed.json'): F.append(('landmark', 'barrier', ST+'/landmark/barrier.npz'))
    return F
def fakelight(p, n):
    """light until the baked one exists"""
    s, d = C.sd(p); g = np.interp(s, np.arange(C.N), C.z); h = np.maximum(p[:, 2]-g, 0); up = n[:, 2]*.5+.5; op = .35+.65*np.clip(h/25, 0, 1); sky = (np.array([.16, .22, .36])[None]*(up*op)[:, None]); lamp = np.array([1., .72, .45])[None]*(np.exp(-h/7)*np.exp(-np.maximum(abs(d)-8, 0)/14)*(.75+.25*np.sin(s*.11))*(1.1-.35*n[:, 2]))[:, None]*.9; return np.c_[sky, lamp]
def layers(b, m, mat, bad):
    """layer number of every vertex"""
    t = np.zeros(len(m.names)+1, int)
    for i in np.unique(mat):
        n = m.names[i]
        if b == 'solid': k = LI.get(n)
        elif b == 'glass': k = RI.get(n.split(':')[-1])
        else: k = SI.get(n)
        if k is None: bad[b+':'+n] = bad.get(b+':'+n, 0)+int((mat == i).sum()); k = LI['plastic'] if b == 'solid' else 0
        t[i] = k
    return t[mat]
SI = {k: i for i, k in enumerate(SH)} or {'shop': 0}
def extra(b, A, light, p, n, use2):
    """the 8 extra bytes: two RGBM lights, or light map uv (two u16) + 4 free, or window size (cm)"""
    x = np.zeros((len(p), 8), np.uint8)
    if b == 'glass':
        x[:, :4] = np.round(np.clip(A['size']*100, 1, 65535)).astype(np.uint16).copy().view(np.uint8).reshape(-1, 4); return x
    if use2: x[:, :4] = np.round(np.clip(light, 0, 1)*65535).astype(np.uint16).copy().view(np.uint8).reshape(-1, 4); return x
    x[:, :4] = codec.rgbm(light[:, :3]); x[:, 4:] = codec.rgbm(light[:, 3:]); return x
class Relight:
    """baked light for shapes that changed after the bake: flat fronts by their place in the atlas, all others from the nearest baked points that look the same way"""
    def __init__(s):
        s.snap = LIGHT+'/snap'; s.q = js(LIGHT+'/atlas.json'); s.tree = None; s.J = js(LIGHT+'/light.json'); s.n = {}
    def plane(s, k, j, p):
        r = s.q.get('rect', {}).get('p|'+k)
        if not r or 'p0' not in j: return None
        a, b = np.array(j['p0'][:2], float), np.array(j['p1'][:2], float); l = np.hypot(*(b-a)); u = np.clip((p[:, :2]-a)@((b-a)/l)/l, 0, 1); v = np.clip((p[:, 2]-j['z0'])/(j['z1']-j['z0']), 0, 1)
        return np.c_[(r[0]+1+u*(r[2]-2))/s.q['w'], (r[1]+1+v*(r[3]-2))/s.q['h']]
    def points(s):
        P, N, V = [], [], []
        for d, k in (('facade/back', 'back'), ('landmark', 'landmark'), ('ground', 'ground')):
            for f in sorted(glob.glob(f'{s.snap}/{d}/*.npz')):
                g = f'{LIGHT}/{k}/{os.path.basename(f)}'
                if not os.path.exists(g): continue
                L = np.load(g)
                for b, A in Mesh.load(f).arrays().items():
                    if b+'.vl' in L.files and len(L[b+'.vl']) == len(A['pos']): P.append(A['pos']); N.append(A['nrm']); V.append(L[b+'.vl'])
        S = {w: np.asarray(Image.open(LIGHT+'/'+s.J['atlas']['file_'+w]).convert('RGB'), float)[::-1]/255 for w in ('sky', 'lamp')}
        for k, r in s.q['rect'].items():      # every second texel of the flat fronts
            if not k.startswith('p|'): continue
            j = js(f'{s.snap}/facade/{k[2:]}.json')
            if 'p0' not in j: continue
            x, y = [c.ravel() for c in np.meshgrid(np.arange(1, r[2]-1, 2), np.arange(1, r[3]-1, 2))]; a, b = np.array(j['p0'][:2], float), np.array(j['p1'][:2], float); t = (b-a)/np.hypot(*(b-a)); w = a+(b-a)*((x-.5)/(r[2]-2))[:, None]
            P.append(np.c_[w, j['z0']+(y-.5)/(r[3]-2)*(j['z1']-j['z0'])]); N.append(np.tile([t[1], -t[0], 0], (len(x), 1))); V.append(np.concatenate([S[c][r[1]+y, r[0]+x]**2*s.J['gain_'+c] for c in ('sky', 'lamp')], 1))
        from scipy.spatial import cKDTree; p, n, v = np.concatenate(P), np.concatenate(N), np.concatenate(V).astype('f4'); i = np.unique(np.c_[(p/.15).round(), (n*4).round()].astype(np.int32), axis=0, return_index=True)[1]; s.v = v[i]; s.tree = cKDTree(np.c_[p[i], n[i]*2.5]); log('light taken over from', len(i), 'baked points')
    def near(s, p, n):
        if s.tree is None: s.points()
        q = np.unique(np.c_[(p/.1).round(), (n*4).round()].astype(np.int32), axis=0, return_index=True, return_inverse=True); i = q[1]; d, k = s.tree.query(np.c_[p[i], n[i]*2.5], k=4, distance_upper_bound=9.); bad = ~np.isfinite(d); w = np.where(bad, 0, 1/(d+.05)**2); v = (s.v[np.where(bad, 0, k)]*w[:, :, None]).sum(1)/np.maximum(w.sum(1), 1e-9)[:, None]; m = bad.all(1)
        if m.any(): v[m] = fakelight(p[i][m], n[i][m])*[.5, .5, .5, .3, .3, .3]
        return v[q[2].reshape(-1)]
EVEN = np.array([all(abs(120/t-round(120/t)) < 1e-6 for t in l['tile']) for l in LAY])
def near_uv(uv, la, tri):
    """A block stores its uv in 65535 steps. Metres along the lap or on the map (thousands) would make steps of 6 to 30 cm, so every triangle is moved by whole 120 m, in which the patterns repeat evenly, to near 0."""
    uv = np.asarray(uv, float); c = uv[tri].mean(1); sh = np.where((np.abs(c) > 130) & EVEN[np.asarray(la)[tri[:, 0]].astype(int) & 1023][:, None], -120*np.round(c/120), 0).astype(np.int64)
    if not sh.any(): return np.arange(len(uv)), uv, tri
    q, inv = np.unique(np.c_[tri.ravel(), np.repeat(sh, 3, axis=0)], axis=0, return_inverse=True); return q[:, 0], uv[q[:, 0]]+q[:, 1:], inv.reshape(-1, 3)
def meshes():
    RL = Relight() if os.path.exists(LIGHT+'/pts_pos.npz') else None; moved = 0
    bad = {}; B = {}; nolight = 0
    def give(key, p, n, uv, ti, gl, la, ex, sd, tri):
        if key[1] in ('ground', 'solid', 'mark'): i, uv, tri = near_uv(uv, la, tri); p, n, ti, gl, la, ex, sd = [np.asarray(v)[i] for v in (p, n, ti, gl, la, ex, sd)]
        q = B.setdefault(key, [[], [], [], [], [], [], [], [], [], 0]); o = q[9]
        for l, v in zip(q, (p, n, uv, ti, gl, la, ex, sd)): l.append(v)
        q[8].append(tri+o); q[9] += len(p)
    for fi, (key, name, f) in enumerate(files()):
        try: m = Mesh.load(f)
        except Exception as e: log('cannot read', f, e); continue
        L = np.load(LIGHT+f'/{key}/{name}.npz') if os.path.exists(LIGHT+f'/{key}/{name}.npz') and ST not in f else None
        for b, A in m.arrays().items():
            p, n, tri = A['pos'].astype(float), A['nrm'], A['tri']
            if not len(tri): continue
            la = layers(b, m, A['mat'][:, 0], bad); use2 = False; li = None
            if b != 'glass':
                if L is not None and b+'.uv2' in L.files and len(L[b+'.uv2']) == len(p): li = L[b+'.uv2']; use2 = True
                elif L is not None and b+'.vl' in L.files and len(L[b+'.vl']) == len(p): li = L[b+'.vl']
                elif RL is not None:
                    moved += len(p); li = RL.plane(f'{key}/{name}', js(f[:-4]+'.json'), p) if key == 'fronts' else None
                    if li is None: li = RL.near(p, A['nrm'].astype(float))
                    else: use2 = True
                else: li = fakelight(p, n); nolight += len(p)
            ex = extra(b, A, li, p, n, use2); lay = la | (0x8000 if use2 else 0); sd = np.full(len(p), (fi*97+31) % 256, np.uint8); c = p[tri].mean(1); s, d = C.sd(c); dist = np.linalg.norm(c[:, :2]-C.c[np.clip(s.round().astype(int) % C.N, 0, C.N-1)], axis=1)
            isfar = (dist > FARD) | (key == 'back') | (key == 'ground' and name.startswith('far')); bk = b
            if key == 'ground': bk = 'mark' if name.startswith('marks') else 'ground'
            cid = np.where(isfar, np.where(dist > 500, 9000+(np.floor((c[:, 0]+8000)/2000)*10+np.floor((c[:, 1]+8000)/2000)).astype(int), 1000+(np.floor((c[:, 0]+1600)/300)*20+np.floor((c[:, 1]+1600)/300)).astype(int)), (s % C.N//CH).astype(int))
            for k in np.unique(cid):
                for pane in ((False, True) if b == 'glass' else (False,)):
                    t = tri[(cid == k) & ((la[tri[:, 0]] == 1023) == pane)] if b == 'glass' else tri[cid == k]
                    if len(t): u, inv = np.unique(t.ravel(), return_inverse=True); give((int(k), 'pane' if pane else bk), p[u], n[u], A['uv'][u], A['tint'][u], A['glow'][u, 0], lay[u], ex[u], sd[u], inv.reshape(-1, 3))
    for b, p, n, uv, ti, gl, la, ex, sd, tri in merged(rare(), bad):
        s = C.sd(p[tri].mean(1))[0]; cid = (s % C.N//CH).astype(int); pane = la[tri[:, 0]] == 1023 if b == 'glass' else np.zeros(len(tri), bool)
        for k in np.unique(cid):
            for w in (False, True):
                t = tri[(cid == k) & (pane == w)]
                if len(t): u, inv = np.unique(t.ravel(), return_inverse=True); give((int(k), 'pane' if w else b), p[u], n[u], uv[u], ti[u], gl[u], la[u], ex[u], sd[u], inv.reshape(-1, 3))
    log('sorted into', len(B), 'blocks'); out = []; tot = 0; tr = 0; ORDER = ['ground', 'solid', 'mark', 'glass', 'sign', 'leaf', 'pane']
    for cid in sorted({k for k, _ in B}):
        raw = b''; bl = []
        for bk in ORDER:
            if (cid, bk) not in B: continue
            q = B[cid, bk]; a = [np.concatenate(x) for x in q[:9]]; e, info = codec.encode(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8])
            if e is None: continue
            info.update(b=bk, off=len(raw)); raw += e; bl.append(info); tr += info['ni']//3
        if not bl: continue
        s0 = cid*CH if cid < 1000 else None; e = put('mesh/%d.bin' % cid, raw); e.update(id=cid, blocks=bl, s=s0); out.append(e); tot += e['bytes']
    log('blocks: %d files, %.1f MB, %d triangles, unknown names: %s, vertices without baked light: %d, with light of an earlier shape: %d' % (len(out), tot/1e6, tr, bad, nolight, moved)); MAN['chunks'] = out; return bad
def tints():
    T = js(PROPS+'/tints.json', [[1, 1, 1]]); T = list(T.values()) if isinstance(T, dict) else T; T = [[1, 1, 1] if not isinstance(t, (list, tuple)) else t[:3] for t in T]; T = np.array(T or [[1, 1, 1]], float); T[0] = 1; return T
def feet(A):
    """boxes round the separate parts of a thing between 0.1 and 1.5 m height"""
    from scipy import ndimage; pts = []
    for x in A.values():
        T = x['pos'].astype(float)[x['tri']]
        for i, j in ((0, 1), (1, 2), (2, 0), (0, 0)): L = np.linalg.norm(T[:, j]-T[:, i], axis=1).max(initial=0); n = int(min(max(L/.2, 1), 60)); pts += [T[:, i]*(1-k/n)+T[:, j]*(k/n) for k in range(n)]
    v = np.concatenate(pts); v = v[(v[:, 2] > .1) & (v[:, 2] < 1.5)]
    if not len(v): return []
    lo = v[:, :2].min(0)-.01; g = np.floor((v[:, :2]-lo)/.25).astype(int); m = np.zeros(g.max(0)+1, bool); m[g[:, 0], g[:, 1]] = 1; lab, n = ndimage.label(m, np.ones((3, 3))); l = lab[g[:, 0], g[:, 1]]
    return [(w[:, :2].min(0), w[:, :2].max(0), float(w[:, 2].max())) for w in (v[l == k] for k in range(1, min(n, 40)+1)) if w[:, 2].max() > .25]
def placed(name, L):
    I = np.array([(list(r)+[0]*7)[:7] for r in L], float); I[:, 4] = np.where(I[:, 4] == 0, 1, I[:, 4]); return I
PROBES = []
def probes(q):
    if not PROBES:
        from scipy.spatial import cKDTree; f = LIGHT+'/snap/props/placed.json'; P = js(f if os.path.exists(f) else PROPS+'/placed.json'); X, V = [], []
        for n in q.files:
            if n in P and len(P[n]) == len(q[n]): X.append(np.array([r[:3] for r in P[n]], float)*[1, 1, .6]); V.append(q[n].astype(float))
        PROBES.extend((cKDTree(np.concatenate(X)), np.concatenate(V)))
    return PROBES
def ambient(q, name, I):
    """light round every thing: n x 6 directions x 6 values"""
    if q is not None:      # single probes are grainy and some sit inside things: share the light with everything within 14 m
        t, v = probes(q); d, i = t.query(I[:, :3]*[1, 1, .6], k=14, distance_upper_bound=14.); bad = ~np.isfinite(d); w = np.where(bad, 0, np.exp(-(d/5.)**2)); m = (v[np.where(bad, 0, i)]*w[:, :, None, None]).sum(1)/np.maximum(w.sum(1), 1e-9)[:, None, None]; own = q[name].astype(float) if name in q.files and len(q[name]) == len(I) else m; none = bad.all(1)
        if not none.any(): return np.clip(own*.5+m*.5, m*.6, m*2.2+.02)
    nn = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); return np.stack([fakelight(I[:, :3]+[0, 0, .8], np.repeat(k[None], len(I), 0)) for k in nn], 1)
def rare():
    """things that stand in few places: cheaper as part of the street blocks than as instances"""
    P = js(PROPS+'/placed.json'); out = []
    for name, L in P.items():
        f = f'{PROPS}/lib/{name}.npz'
        if not L or not os.path.exists(f) or len(L) > 24: continue
        t = sum(len(A['tri']) for A in Mesh.load(f).arrays().values())
        if t <= 4000 and t*len(L) <= 24000: out.append(name)
    return out
def merged(names, bad):
    """(block, pos, nrm, uv, tint, glow, layer, extra, seed, tri) of every rare thing in its place"""
    P = js(PROPS+'/placed.json'); T = tints(); q = np.load(LIGHT+'/props.npz') if os.path.exists(LIGHT+'/props.npz') else None
    for h, name in enumerate(names):
        m = Mesh.load(f'{PROPS}/lib/{name}.npz'); I = placed(name, P[name]); amb = ambient(q, name, I); tn = T[np.clip(I[:, 5].astype(int), 0, len(T)-1)]
        for b, A in m.arrays().items():
            if not len(A['tri']): continue
            la = layers(b, m, A['mat'][:, 0], bad); p0, n0 = A['pos'].astype(float), A['nrm'].astype(float)
            for i, r in enumerate(I):
                k, z = np.cos(r[3]), np.sin(r[3]); R = np.array([[k, -z, 0], [z, k, 0], [0, 0, 1]]); p = p0*r[4]@R.T+r[:3]; n = n0@R.T; w = n**2; w = w/np.maximum(w.sum(1, keepdims=True), 1e-6)
                side = lambda n: sum(w[:, [a]]*np.where(n[:, [a]] > 0, amb[i, 2*a], amb[i, 2*a+1]) for a in range(3))
                li = side(n) if b != 'leaf' else side(n)*.6+side(-n)*.4
                yield b, p, n, A['uv'], A['tint']*tn[i], A['glow'][:, 0], la, extra(b, dict(A, size=A['size']*r[4]) if b == 'glass' else A, li, p, n, False), np.full(len(p), h*37 % 256, np.uint8), A['tri']
def crown(A):
    """8 bytes per leaf vertex: how open the crown is toward +x -x +y -y +z -z, on average, and a chance value for every card"""
    from scipy import ndimage as nd; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    p, t = A['pos'].astype(float), A['tri']; h = .3; lo = p.min(0)-h; g = np.floor((p-lo)/h).astype(int); c = p[t].mean(1); ar = np.linalg.norm(np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]]), axis=1)/2; V = np.zeros(g.max(0)+2); np.add.at(V, tuple(np.floor((c-lo)/h).astype(int).T), ar*.42/h**2); V = nd.gaussian_filter(V, .9); o = []
    for a in range(3): f = np.cumsum(V, a); tot = np.take(f, [-1], a); o += [tot-f, f-V]
    q = (p-lo)/h-.5; T = np.stack([np.exp(-.55*nd.map_coordinates(x, q.T, order=1, mode='nearest')) for x in o], 1); _, lab = connected_components(coo_matrix((np.ones(len(t)*2, bool), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(p), len(p))), False); r = np.random.default_rng(5).random(lab.max()+1)[lab]
    return np.round(np.clip(np.c_[T, T.max(1)*.6+T.mean(1)*.4, r], 0, 1)*255).astype(np.uint8)
def props():
    P = js(PROPS+'/placed.json'); RARE = set(rare()); T = tints(); lib = []; bad = {}; q = np.load(LIGHT+'/props.npz') if os.path.exists(LIGHT+'/props.npz') else None; n3 = 0; tot = 0; COL = []
    for name, L in P.items():
        if not L or not os.path.exists(f'{PROPS}/lib/{name}.npz'): continue
        raw = b''; lods = []; few = name in RARE
        for l in range(1 if few else 4):
            f = f'{PROPS}/lib/{name}'+(f'@{l}' if l else '')+'.npz'
            if not os.path.exists(f): break
            m = Mesh.load(f); bl = []
            for b, A in m.arrays().items():
                if not len(A['tri']): continue
                p = A['pos'].astype(float); la = layers(b, m, A['mat'][:, 0], bad); ex = np.zeros((len(p), 8), np.uint8) if b != 'glass' else extra(b, A, None, p, A['nrm'], False)
                if b == 'leaf': ex = crown(A) if len(p) > 150 and p[:, 2].max() > 1.5 and 'fence' not in name else np.tile(np.array([255]*7+[128], np.uint8), (len(p), 1))
                e, info = codec.encode(p, A['nrm'], A['uv'], A['tint'], A['glow'][:, 0], la, ex, np.full(len(p), len(lib)*37 % 256, np.uint8), A['tri'])
                if e is None: continue
                info.update(b=b, off=len(raw)); raw += e; bl.append(info)
            lods.append(bl)
        if not lods or not lods[0]: continue
        I = placed(name, L); amb = ambient(q, name, I)
        ab = np.concatenate([codec.rgbm(amb[..., :3]), codec.rgbm(amb[..., 3:])], 1).astype(np.uint8)      # n, 12, 4
        tn = T[np.clip(I[:, 5].astype(int), 0, len(T)-1)]; raw += b'\0'*(-len(raw) % 4); off = len(raw); raw += np.c_[I[:, :5], tn].astype('f4').tobytes()+ab.tobytes(); e = put('props/%d.bin' % len(lib), raw) if not few else dict(bytes=0); j = js(f'{PROPS}/lib/{name}.json'); bx = np.array([x['box'] for x in lods[0]]); lo, hi = bx[:, :3].min(0), bx[:, 3:].max(0)
        e.update(name=name, n=len(I), lods=lods, inst=off, lo=[round(float(x), 3) for x in lo], hi=[round(float(x), 3) for x in hi]); lib += [] if few else [e]; tot += e['bytes']; n3 += sum(x['ni'] for x in lods[0])//3*len(I)
        if hi[2]-lo[2] > .3 and lo[2] < 1.2 and not j.get('nocollide'):      # footprint of what stands on the ground, for walking and driving
            for a, b, top in feet(Mesh.load(f'{PROPS}/lib/{name}.npz').arrays()):
                for r in I:
                    k, z = np.cos(r[3]), np.sin(r[3]); m_ = (a+b)/2*r[4]; x, y = r[0]+m_[0]*k-m_[1]*z, r[1]+m_[0]*z+m_[1]*k; COL.append([x, y, r[3], (b[0]-a[0])/2*r[4], (b[1]-a[1])/2*r[4], r[2]+top*r[4]])
    COL += bodies()
    if COL: Q_ = np.array(COL); s, d = C.sd(Q_[:, :2]); i = s.astype(int) % C.N; COL = Q_[(d > C.barL[i]-.7) | (d < -C.barR[i]+.7) | ((s > 1920) & (s < 2150) & (d > 5.5))]      # nothing solid on the track itself
    MAN['props'] = lib; MAN['obst'] = dict(put('obst.bin', np.array(COL, 'f4').reshape(-1, 6).tobytes()), n=len(COL)); log('props: %d kinds, %.1f MB, %d triangles placed, unknown: %s' % (len(lib), tot/1e6, n3, bad))
# ------------------------------------------------------------------ pictures
def save(im, name, q, sub=0): import io; b = io.BytesIO(); im.save(b, **(dict(format='JPEG', quality=q, subsampling=sub, optimize=True, progressive=False) if name.endswith('.jpg') else dict(format='WEBP', quality=q, method=5))); return put(name, b.getvalue(), False)
def roomdepth(z):
    """red = depth without the specks of the jpg, green = least and blue = greatest depth within 9 texels, room by room; leaves, rods and legs lie on what is behind them, because thin things tear"""
    from PIL import ImageFilter; a = np.array(z.filter(ImageFilter.MedianFilter(3))); g = a.copy(); x = a.copy(); H, W = a.shape
    for r in ROOMS:
        u = r['uv']; x0, x1, y0, y1 = int(u[0]*W), int(np.ceil(u[2]*W)), int((1-u[3])*H), int(np.ceil((1-u[1])*H)); c = Image.fromarray(a[y0:y1, x0:x1]).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MedianFilter(5)); a[y0:y1, x0:x1] = np.asarray(c); g[y0:y1, x0:x1] = np.asarray(c.filter(ImageFilter.MinFilter(19))); x[y0:y1, x0:x1] = np.asarray(c.filter(ImageFilter.MaxFilter(19)))
    return Image.fromarray(np.dstack([a, g, x]))
def textures(qa=78, qn=72, qm=60):
    tot = 0; miss = []
    for i, m in enumerate(LAY):
        f = TEX+'/'+m['name']
        if os.path.exists(f+'_a.jpg') and os.path.exists(f+'_n.jpg'): a, n = Image.open(f+'_a.jpg').convert('RGB'), Image.open(f+'_n.jpg').convert('RGB'); h = Image.open(f+'_m.jpg').convert('RGB') if os.path.exists(f+'_m.jpg') else standin.layer(m['name'])[2]
        else: a, n, h = standin.layer(m['name']); miss.append(m['name'])
        c = np.asarray(a.resize((64, 64), Image.BOX), float)/255; m['mean'] = [round(float(x), 4) for x in (c**2.2).mean((0, 1))]
        m['a'] = save(a, f'tex/{m["name"]}_a.webp', qa); m['n'] = save(n, f'tex/{m["name"]}_n.jpg', qn); m['n5'] = save(n.resize((512, 512), Image.LANCZOS), f'tex/{m["name"]}_n5.jpg', 76); tot += m['n5']['bytes']; m['m'] = save(h.resize((512, 512), Image.LANCZOS) if h.size[0] > 512 else h, f'tex/{m["name"]}_m.jpg', qm, 2); tot += m['a']['bytes']+m['n']['bytes']+m['m']['bytes']
    MAN['layers'] = LAY; log('materials: %.1f MB, stand-ins: %s' % (tot/1e6, miss)); MAN['sheets'] = []; tot = 0
    for k, s in (SH or {'shop': None}).items():
        if s is None: im = Image.fromarray(np.full((256, 256, 3), 230, np.uint8)); s = dict(kind='sign', items={})
        else: im = Image.open(s['path'])
        if max(im.size) > 4096: r = 4096/max(im.size); im = im.resize((int(im.size[0]*r), int(im.size[1]*r)), Image.LANCZOS)
        al = im.mode in ('RGBA', 'LA') and s['kind'] == 'leaf'; e = save(im.convert('RGBA' if al else 'RGB'), f'tex/sheet_{k}.webp', 82); e.update(name=k, kind=s['kind'], repeat=bool(s.get('repeat')), cover=s.get('cover'), gain=s.get('gain', 1.), size=im.size); MAN['sheets'].append(e); tot += e['bytes']
    MAN['roomsheets'] = []
    for i, f in enumerate(ROOMF): im = Image.open(f).convert('RGB'); e = save(im, f'tex/rooms{i}.webp', 82); e['size'] = im.size; MAN['roomsheets'].append(e); tot += e['bytes']
    f = TEX+'/rooms_z.jpg'; MAN['roomz'] = None
    if os.path.exists(f) and ROOMF[0].endswith('rooms.jpg'): im = roomdepth(Image.open(f).convert('L')); import io; b = io.BytesIO(); im.save(b, format='WEBP', lossless=True, method=6); MAN['roomz'] = dict(put('tex/roomz.webp', b.getvalue(), False), size=im.size); tot += MAN['roomz']['bytes']
    MAN['rooms'] = ROOMS; MAN['roomnote'] = ROOMNOTE; log('sheets and rooms: %.1f MB' % (tot/1e6)); J = js(TEX+'/sky.json'); f = next((x for x in glob.glob(TEX+'/sky.*') if x.endswith(('.jpg', '.png', '.webp'))), None)
    if f: MAN['sky'] = dict(save(Image.open(f).convert('RGB'), 'tex/sky.jpg', 90), **{k: v for k, v in J.items() if k not in ('file', 'bytes')}); log('sky', f, J)
    else: c = np.load(TEX+'/sky.npy') if os.path.exists(TEX+'/sky.npy') else standin.sky(); g = float(np.percentile(c, 99.95)); MAN['sky'] = dict(save(Image.fromarray((np.sqrt(np.clip(c/g, 0, 1))*255).round().astype(np.uint8)), 'tex/sky.jpg', 92), gain=g, curve='sqrt')
# ------------------------------------------------------------------ light
def light():
    J = js(LIGHT+'/light.json'); os.makedirs(D+'/light', exist_ok=True)
    def cp(f, n): return put('light/'+n, open(f, 'rb').read(), False)
    find = lambda f: next((x for x in (LIGHT+'/'+f, LIGHT+'/'+os.path.basename(f), LIGHT+'/env/'+os.path.basename(f)) if os.path.exists(x)), None) if f else None
    q8 = lambda x, g: Image.fromarray((np.sqrt(np.clip(x/g, 0, 1))*255).round().astype(np.uint8)); A_ = J.get('atlas') or {}; fs, fl = find(A_.get('file_sky')), find(A_.get('file_lamp')); blank = Image.fromarray(np.full((8, 8, 3), 90, np.uint8)); fake = q8(np.full((8, 8, 3), .5)*[1, .74, .48], 4.)
    MAN['atlas'] = dict(sky=cp(fs, 'lm_sky.jpg') if fs else save(blank, 'light/lm_sky.jpg', 90), lamp=cp(fl, 'lm_lamp.jpg') if fl else save(fake, 'light/lm_lamp.jpg', 95), gain_sky=J.get('gain_sky', J.get('gain', 1.)) if fs else 1., gain_lamp=J.get('gain_lamp', J.get('gain', 4.)) if fl else 4.)
    E = []
    if J.get('env') and find(J['env'][0]['file']):
        for i, e in enumerate(J['env']): h = find(e.get('file_lamp')); E.append(dict(sky=cp(find(e['file']), 'e%d_s.jpg' % i), lamp=cp(h, 'e%d_l.jpg' % i) if h else None, pos=e['pos'], s=e['s']))
        gs, gl = J.get('env_gain_sky', J.get('env_gain', 1.)), J.get('env_gain_lamp', J.get('env_gain', 8.))
    else:
        F = fronts(); F = (np.array([f['p0'] for f in F]), np.array([f['p1'] for f in F]), np.array([f['z0'] for f in F]), np.array([f['z1'] for f in F])); SKY = standin.sky(256, 128); gs, gl = 1.5, 8.
        for i, s in enumerate(np.arange(0, C.N-12, 24.)): p = C.pos(s, 0, 2.); a, b = standin.env(p, F, SKY); E.append(dict(sky=save(q8(a, gs), 'light/e%d_s.jpg' % i, 85), lamp=save(q8(b, gl), 'light/e%d_l.jpg' % i, 85), pos=[round(float(x), 2) for x in p], s=float(s)))
    # street canyon beside every panorama: distance of the house fronts to the left and right, for the box correction
    F = fronts(); a = np.array([f['p0'] for f in F]); b = np.array([f['p1'] for f in F])
    def hit(p, d): e = b-a; r = a-p; det = d[0]*e[:, 1]-d[1]*e[:, 0]; det = np.where(abs(det) < 1e-6, 1e-6, det); t = (r[:, 0]*e[:, 1]-r[:, 1]*e[:, 0])/det; u = (r[:, 0]*d[1]-r[:, 1]*d[0])/det; t = t[(t > 1) & (u > -.02) & (u < 1.02)]; return float(t.min()) if len(t) else 60.
    for e in E:
        w = float(C.yaw(e['s'])); n = np.array([-np.sin(w), np.cos(w)]); p = np.array(e['pos'][:2]); k = [-.12, 0, .12]; rot = lambda v, x: np.array([v[0]*np.cos(x)-v[1]*np.sin(x), v[0]*np.sin(x)+v[1]*np.cos(x)]); e.update(yaw=round(w, 4), L=round(float(np.median([hit(p, rot(n, x)) for x in k])), 2), R=round(float(np.median([hit(p, rot(-n, x)) for x in k])), 2))
    MAN['env'] = E; MAN['env_gain_sky'] = gs; MAN['env_gain_lamp'] = gl
    if os.path.exists(LIGHT+'/course.npz'): q = np.load(LIGHT+'/course.npz'); amb, d = q['amb'].astype(float), q['d']
    if os.path.exists(LIGHT+'/course.npz') and 'dm' in q.files:      # places across the street differ: bring them to fixed distances
        x = np.array([-8., -4, 0, 4, 8]); o = np.zeros((len(amb), 5, 6, 6))
        for i in range(len(amb)):
            j = np.argsort(q['dm'][i]); k = np.clip(np.interp(x, q['dm'][i][j], np.arange(len(j))), 0, len(j)-1); f = np.minimum(k.astype(int), len(j)-2); t = (k-f)[:, None, None]; o[i] = amb[i][j[f]]*(1-t)+amb[i][j[f+1]]*t
        amb, d = o, x
    if not os.path.exists(LIGHT+'/course.npz'): d = np.array([-9., -3, 3, 9]); s = np.arange(0, C.N, 4.); nn = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); P = np.stack([C.pos(s, np.full(len(s), x), .8) for x in d], 1); amb = np.stack([fakelight(P.reshape(-1, 3), np.repeat(k[None], P.size//3, 0)).reshape(*P.shape[:2], 6) for k in nn], 2)
    ab = np.concatenate([codec.rgbm(amb[..., :3]), codec.rgbm(amb[..., 3:])], 2); MAN['probes'] = dict(put('light/course.bin', ab.astype(np.uint8).tobytes()), ns=int(amb.shape[0]), nd=int(amb.shape[1]), d=[float(x) for x in d], step=4)
    # lamps: from every json beside the meshes and from the props
    P = js(PROPS+'/placed.json'); A = []
    def lamp(l, M=None):
        p = np.array(l['pos'], float); v = np.array(l['dir'], float) if l.get('dir') else None
        if M is not None: p = M[:3, :3]@p+M[:3, 3]; v = M[:3, :3]@v if v is not None else None
        s, dd = C.sd(p[None]); A.append(dict(p=p, c=np.array(l.get('color', [1, 1, 1]), float), w=float(l.get('power', 10)), r=float(l.get('radius', .1)), v=v, a=float(l.get('angle', 360) or 360), k=l.get('kind', ''), dist=abs(float(dd[0]))))
    for n, L in P.items():
        for l in js(f'{PROPS}/lib/{n}.json').get('lights', []): [lamp(l, place(r[:3], r[3], (r[4] if len(r) > 4 and r[4] else 1))) for r in L]
    for f in glob.glob(WORK+'/facade/**/*.json', recursive=True)+glob.glob(WORK+'/landmark/*.json')+glob.glob(WORK+'/ground/*.json'):
        J2 = js(f); J2 = J2 if isinstance(J2, list) else J2.get('lights', []) if isinstance(J2, dict) else []; [lamp(l) for l in J2 if isinstance(l, dict) and 'pos' in l]
    if not A:
        for i in range(0, C.N, 24): x = i+(12 if (i//24) % 2 else 0); sd = 1 if (i//24) % 2 else -1; p = C.pos(x, sd*8.5, 7.); A.append(dict(p=p, c=np.array([1., .82, .6]), w=400., r=.25, v=np.array([0, 0, -1.]), a=150., k='lamp', dist=8.5))
    A = [l for l in A if l['dist'] < 60 and l['w'] > 0]; A.sort(key=lambda l: -l['w']); A = A[:4000]; KIND = {'lamp': 1, 'flood': 2, 'signal': 3}
    Q = np.array([[*l['p'], l['r'], *l['c'], l['w'], *(l['v']/max(np.linalg.norm(l['v']), 1e-9) if l['v'] is not None else (0, 0, 0)), np.cos(np.radians(min(l['a'], 359.)/2)), KIND.get(l['k'], 0), 0, 0, 0] for l in A], 'f4'); MAN['lamps'] = dict(put('light/lamps.bin', Q.tobytes()), n=len(Q))
    # which lamps matter in which 8 m square of the map
    x0, y0, cs = -480, -310, 8; nx, ny = 112, 104; gx, gy = np.meshgrid(x0+cs*(np.arange(nx)+.5), y0+cs*(np.arange(ny)+.5)); cc = np.stack([gx, gy], -1).reshape(-1, 2); K = 8; v = cc[:, None]-Q[None, :, :2]; r2 = (v**2).sum(-1)+9; score = Q[None, :, 7]/r2; spot = Q[:, 11] > -.99; zz = np.interp(C.sd(cc)[0], np.arange(C.N), C.z)+1; dz = zz[:, None]-Q[None, :, 2]; cosv = (v[..., 0]*Q[None, :, 8]+v[..., 1]*Q[None, :, 9]+dz*Q[None, :, 10])/np.sqrt((v**2).sum(-1)+dz**2+1e-6); score = np.where(spot[None] & (cosv < Q[None, :, 11]-.15), 0, score); score[r2 > 45**2] = 0; near = np.argsort(-score, 1)[:, :K]; near = np.where(np.take_along_axis(score, near, 1) > 1e-3, near, 65535).astype(np.uint16)
    if near.shape[1] < K: near = np.pad(near, ((0, 0), (0, K-near.shape[1])), constant_values=65535)
    MAN['lampgrid'] = dict(put('light/grid.bin', near.tobytes()), x0=x0, y0=y0, cell=cs, nx=nx, ny=ny, k=K); ep = np.array([e['pos'][:2] for e in E]); from scipy.spatial import cKDTree
    gx, gy = np.meshgrid(x0-300+4*np.arange(376)+2, y0-300+4*np.arange(358)+2); i = cKDTree(ep).query(np.stack([gx, gy], -1).reshape(-1, 2))[1]; MAN['envmap'] = dict(put('light/envmap.bin', i.astype(np.uint8).tobytes()), x0=x0-300, y0=y0-300, cell=4, nx=376, ny=358)
    log('light: %d panoramas, %d lamps' % (len(E), len(Q)))
# ------------------------------------------------------------------ course, heights, walls
def houses(F):
    """outlines of all houses near the lap as walls for walkers, without the sides that are fronts already"""
    from shapely.geometry.polygon import orient; import shapely; o = []; T = shapely.STRtree([shapely.LineString([f['p0'][:2], f['p1'][:2]]) for f in F])
    for _, g, z0, z1, _ in pickle.load(open(OUT+'/plan.pkl', 'rb'))['B']:
        if z1-z0 < 3 or g.area < 10 or g.is_empty: continue
        for q in getattr(g, 'geoms', [g]):
            r = np.array(orient(q, 1.).exterior.coords)[:, :2]
            if abs(C.sd(r)[1]).min() > 60: continue
            for a, b in zip(r[:-1], r[1:]):
                l = np.hypot(*(b-a)); m = (a+b)/2
                if l < .05: continue
                k = T.nearest(shapely.Point(m)); f = F[k]; t = np.subtract(f['p1'][:2], f['p0'][:2]); t = t/np.hypot(*t)
                if T.geometries[k].distance(shapely.Point(m)) < .15 and (b-a)@t/l > .99: continue
                o.append([*a, *b, z0, z1])
    log('walls of houses:', len(o)); return o
def bodies():
    """landmarks cut 1 m above the street, as boxes on a 0.4 m grid"""
    st = .4; cells = set(); from collections import defaultdict
    for f in sorted(glob.glob(DATA+'/landmark/*.npz') or glob.glob(WORK+'/landmark/*.npz')):
        for A in Mesh.load(f).arrays().values():
            p = A['pos'].astype(float); t = p[A['tri']]
            if not len(t): continue
            z = ground(t.mean(1)[:, :2])+1.; m = (t[..., 2].min(1) < z) & (t[..., 2].max(1) > z); t = t[m]; z = z[m]
            for q, h in zip(t, z):
                s = []
                for i, j in ((0, 1), (1, 2), (2, 0)):
                    a, b = q[i], q[j]
                    if (a[2]-h)*(b[2]-h) < 0: s.append(a[:2]+(b[:2]-a[:2])*(h-a[2])/(b[2]-a[2]))
                if len(s) == 2: n = int(np.hypot(*(s[1]-s[0]))/.15)+1; cells.update(map(tuple, np.floor((s[0]+(s[1]-s[0])*np.linspace(0, 1, n+1)[:, None])/st).astype(int)))
    rows = defaultdict(list); [rows[y].append(x) for x, y in cells]; run = defaultdict(list)      # runs of cells, equal runs of neighbouring rows joined
    for y, xs in rows.items():
        xs.sort(); a = xs[0]; b = a
        for x in xs[1:]+[None]:
            if x is None or x != b+1: run[(a, b)].append(y); a = x
            b = x
    o = []
    for (a, b), ys in run.items():
        ys.sort(); c = ys[0]; d = c
        for y in ys[1:]+[None]:
            if y is None or y != d+1: X, Y = (a+b+1)/2*st, (c+d+1)/2*st; o.append([X, Y, 0., (b-a+1)/2*st-.05, (d-c+1)/2*st-.05, float(ground([[X, Y]])[0])+3]); c = y
            d = y
    log('landmarks as', len(o), 'boxes'); return o
def course():
    r = lambda k, n=3: np.round(getattr(C, k), n).tolist(); q = np.load(OUT+'/raceline.npz') if os.path.exists(OUT+'/raceline.npz') else dict(d=np.zeros(C.N), v=np.full(C.N, 30.)); J = dict(N=C.N, x=np.round(C.c[:, 0], 3).tolist(), y=np.round(C.c[:, 1], 3).tolist(), z=r('z'), curv=r('curv', 5), hwL=r('hwL', 2), hwR=r('hwR', 2), barL=r('barL', 2), barR=r('barR', 2), kerbL=r('kerbL', 2), kerbR=r('kerbR', 2), pit=r('pit', 0), rd=np.round(q['d'], 2).tolist(), rv=np.round(q['v'], 2).tolist())
    MAN['course'] = put('course.json', json.dumps(J, separators=(',', ':')).encode(), False); F = fronts(); W_ = [[*f['p0'][:2], *f['p1'][:2], f['z0'], f['z1']] for f in F]+houses(F); MAN['walls'] = dict(put('walls.bin', np.array(W_, 'f4').tobytes()), n=len(W_))
    ground([[0, 0]]); from core import _G; z = _G['z']; x0, y0 = _G['x0'], _G['y0']; H, W = z.shape; yy, xx = np.mgrid[:H, :W]; P = np.c_[xx.ravel()+x0, yy.ravel()+y0]; s, d = C.sd(P); d = np.linalg.norm(P-C.c[np.clip(s.round().astype(int) % C.N, 0, C.N-1)], axis=1).reshape(H, W); fill = np.interp(s, np.arange(C.N), C.z).reshape(H, W); zz = np.nan_to_num(np.where(d < 70, z, fill), nan=3.)
    u = np.round(np.clip(zz, 0, 60)*1000).astype(np.uint16); u = np.where(d < 90, u, 3000).astype(np.uint16); dd = np.diff(u, axis=1, prepend=np.zeros((H, 1), np.uint16)).astype(np.uint16); MAN['ground'] = dict(put('ground.bin', (dd & 255).astype(np.uint8).tobytes()+(dd >> 8).astype(np.uint8).tobytes()), x0=float(x0), y0=float(y0), step=float(_G['step']), w=W, h=H); wet()
def wet():
    """map of the wet street, 0.5 m: R = how readily water stands there, G = roof above (1 = dry)"""
    from scipy import ndimage as nd
    ax, ay, st = -500., -330., .5; W, H = 1840, 1720; X, Y = np.meshgrid(ax+st*(np.arange(W)+.5), ay+st*(np.arange(H)+.5)); P = np.c_[X.ravel(), Y.ravel()]; s, d = C.sd(P); d = d.reshape(H, W); g = ground(P).reshape(H, W); k = surface(P).reshape(H, W); road = (k == 1) | (k == 2)
    R = np.random.default_rng(11); fb = lambda big, n: sum(nd.zoom(R.standard_normal((int(H*st/(big/2**i))+4, int(W*st/(big/2**i))+4)), (big/2**i)/st, order=3)[:H, :W]*.55**i for i in range(n)); a = fb(11., 3); b = fb(34., 2); a /= a.std(); b /= b.std(); edge = nd.distance_transform_edt(road)*st; gut = np.exp(-edge/1.1)*road; rut = sum(np.exp(-((d-q)/.55)**2) for q in (-3.1, -1.3, 1.3, 3.1)); pud = .36+.17*a+.11*b+.42*gut+.07*rut*road; pud = np.where(road, pud, pud-.1); cov = np.zeros((H, W)); import shapely, shapely.geometry as sg
    try:
        polys = []
        for f in glob.glob(DATA+'/brid_*.pkl'):
            for o in pickle.load(open(f, 'rb'))['objs']:
                for p in o['polys']:
                    r = np.asarray(p[3])
                    if len(r) > 2 and r[:, 2].mean() > 7: q = sg.Polygon(r[:, :2]).buffer(0); polys += [q] if q.area > .5 else []
        U = shapely.unary_union(polys).buffer(.3); from PIL import ImageDraw
        im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
        for g_ in getattr(U, 'geoms', [U]): dr.polygon([((x-ax)/st, (y-ay)/st) for x, y in g_.exterior.coords], fill=255); [dr.polygon([((x-ax)/st, (y-ay)/st) for x, y in h.coords], fill=0) for h in g_.interiors]
        cov = np.asarray(im, float)/255; log('viaduct cover %.0f m2' % (cov.sum()*st*st))
    except Exception as e: log('no viaducts:', e)
    cs = nd.gaussian_filter(cov, 1.6); im = np.stack([np.clip(pud, 0, 1)*255, cs*255, np.zeros_like(cs)], -1).astype(np.uint8); MAN['wet'] = dict(save(Image.fromarray(im), 'tex_wet.webp', 88), x0=ax, y0=ay, w=W*st, h=H*st)
    e = np.argwhere((cov[1:-1, 1:-1] > .5) & ((cov[:-2, 1:-1] < .5) | (cov[2:, 1:-1] < .5) | (cov[1:-1, :-2] < .5) | (cov[1:-1, 2:] < .5)) & (abs(d[1:-1, 1:-1]) < 9))+1; R.shuffle(e); e = e[:160]; MAN['drips'] = [[round(ax+st*(x+.5), 2), round(ay+st*(y+.5), 2), round(float(g[y, x]), 2)] for y, x in e.tolist()]
def page():
    for f in ('index.html', 'style.css'): shutil.copy(HERE+'/'+f, WEB+'/'+f)
    shutil.rmtree(WEB+'/js', ignore_errors=True); shutil.copytree(HERE+'/js', WEB+'/js')
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); a = sys.argv[1:] or ['mesh', 'tex', 'light', 'cars', 'course', 'page']
    if not os.path.exists(ST+'/ground/road_all.npz'): standin.houses(); standin.street()
    if 'mesh' in a: meshes()
    if 'mesh' in a or 'props' in a: props()
    if 'tex' in a: textures()
    elif [x['name'] for x in MAN.get('layers', [])] != [x['name'] for x in LAY]: log('the list of materials has changed: run "tex" too')
    if 'light' in a: light()
    if 'course' in a: course()
    if 'cars' in a: import subprocess; r = subprocess.run([sys.executable, HERE+'/pack_cars.py'], capture_output=True, text=True); print(r.stdout[-600:], r.stderr[-900:] if r.returncode else ''); MAN['cars'] = js(D+'/cars/cars.json')
    if 'page' in a: page()
    f = D+'/seen.json'; MAN['seen'] = dict(file='seen.json', bytes=os.path.getsize(f)) if os.path.exists(f) else None      # made by pvs.cjs
    MAN['length'] = C.N; json.dump(MAN, open(D+'/manifest.tmp', 'w'), separators=(',', ':')); os.replace(D+'/manifest.tmp', D+'/manifest.json'); tidy(); S = {}
    for r, _, fs in os.walk(WEB):
        for f in fs: k = os.path.relpath(r, WEB); S[k] = S.get(k, 0)+os.path.getsize(r+'/'+f)
    log('web folder %.1f MB' % (sum(S.values())/1e6), {k: round(v/1e6, 2) for k, v in S.items()})
