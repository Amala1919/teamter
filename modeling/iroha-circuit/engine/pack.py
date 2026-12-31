"""Everything of the Iroha work folder -> web/data (packed blocks, plants, pictures, manifest.json) + the page itself.
python3 pack.py [mesh] [plants] [tex] [land] [cars] [course] [page]   (nothing named = all of them)
Takes what is there: structures/*.npz and props/placed.json may come later, run it again then."""
import sys, os, glob, gzip, shutil, time, hashlib, io, re, subprocess; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, HERE); import paths
from core import *
from PIL import Image, ImageFile; ImageFile.MAXBLOCK = 2**24
import codec
Image.MAX_IMAGE_PIXELS = None; HERE = os.path.dirname(os.path.abspath(__file__))
WEB = WORK+'/web'; D = WEB+'/data'; TEX = WORK+'/tex'; PROPS = WORK+'/props'; ST = WORK+'/structures'; CH = 120; T0 = time.time(); log = lambda *a: print('%5.1f' % (time.time()-T0), *a, flush=True)
def js(f, d=None):
    try: return json.load(open(f))
    except FileNotFoundError: return {} if d is None else d
C = Course(); MAN = js(D+'/manifest.json'); RL = np.load(OUT+'/raceline.npz')
def mark(name, b): a, e = os.path.splitext(name); return f'{a}-{hashlib.md5(b).hexdigest()[:5]}{e}'      # new content = new name
def put(name, raw, z=True): b = gzip.compress(raw, 9, mtime=0) if z else raw; name = mark(name, b); f = D+'/'+name; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b); return dict(file=name, bytes=len(b), raw=len(raw))
def tidy(): t = set(re.findall(r'"file": "([^"]+)"', json.dumps(MAN)))|{'manifest.json', 'cars/cars.json', 'land/land.json'}; [os.remove(f) for f in glob.glob(D+'/**/*.*', recursive=True) if os.path.relpath(f, D) not in t]
# ---- names: surface layers that the page needs, picture sheets
TERRAIN = ['glass_dark', 'leaf_litter', 'rock', 'grass_dry', 'gravel', 'moss_rock', 'forest_far', 'canopy', 'asphalt', 'asphalt_old', 'bark', 'stone_light', 'plastic', 'concrete']
def meshfiles():
    F = [('ground', f) for k in ('road', 'edge', 'wall', 'rail', 'bank') for f in sorted(glob.glob(WORK+'/ground/%s_*.npz' % k))]; F += [('structure', f) for f in sorted(glob.glob(ST+'/*.npz'))]; return F
def used():
    u = list(TERRAIN); S = set()
    for f in [f for _, f in meshfiles()]+[f'{PROPS}/lib/{n}.npz' for n in js(PROPS+'/placed.json')]:
        if not os.path.exists(f): continue
        m = Mesh.load(f); A = m.arrays()
        for b, a in A.items():
            for i in np.unique(a['mat']): (u.append(m.names[i]) if b == 'solid' else S.add(m.names[i]) if b in ('sign', 'leaf') else None)
    return list(dict.fromkeys(u)), S
def materials():
    M = js(TEX+'/materials.json'); out = []
    for n in LAYN: q = M.get(n, {}); t = float(q.get('tile', 1.)); xy = q.get('tile_xy') or [t, t]; out.append(dict(name=n, tile=[float(x) for x in xy], porous=float(q.get('porous', 0.)), metal=float(q.get('metal', 0)), height=float(q.get('height_mm', 2.) or 0), organic=int(n in ('asphalt', 'asphalt_old', 'leaf_litter', 'grass_dry', 'gravel', 'rock', 'moss_rock', 'concrete')), far=0))
    return out
LAYN, SHN = used(); LAY = materials(); LI = {m['name']: i for i, m in enumerate(LAY)}; SOILS = [LI[n] for n in ('leaf_litter', 'rock') if n in LI]
def sheets():
    S = {}
    for f, base, kind in ((TEX+'/signs.json', TEX, 'sign'), (TEX+'/leaves.json', TEX, 'leaf'), (PROPS+'/sheets.json', PROPS, 'sign'), (ST+'/sheets.json', ST, 'sign')):
        J = js(f)
        for k, v in (J.get('sheets', J)).items():
            if isinstance(v, dict) and 'file' in v and (k in SHN or k in ('autumn', 'undergrowth', 'tree_far', 'decals', 'spray')): S[k] = dict(path=base+'/'+os.path.basename(v['file']), kind='leaf' if k == 'fence' or v.get('leaf') else kind, cover=v.get('cover'), items=v.get('items', {}))
    return S
SH = sheets(); SI = {k: i for i, k in enumerate(SH)}
# ---- light of the tunnels: how deep inside, lamps
def runs(m): a = np.nonzero(np.diff(np.r_[0, (m > .5).astype(int), 0]))[0].reshape(-1, 2); return [(int(p), int(q)) for p, q in a]
TUN = runs(C.tunnel)
def lamps():
    A = []
    for f in glob.glob(ST+'/*.json'):
        J = js(f); L = J if isinstance(J, list) else J.get('lights', [])
        A += [(*l['pos'], l.get('radius', .2), *(.72*np.array(l.get('color', (1, 1, 1)), float)+.28), l.get('power', 100.)*1.25, *(l['dir'] if l.get('dir') else (0, 0, 0)), np.cos(np.radians(min(l.get('angle') or 360, 359.)/2)), {'lamp': 1, 'flood': 2, 'signal': 3}.get(l.get('kind'), 0)) for l in L if isinstance(l, dict) and 'pos' in l]
    return np.array(A, 'f4').reshape(-1, 13)
LAMPS = lamps()
def inside(p, s, d):
    """metres from the nearest mouth for points in a tunnel tube, else -1"""
    o = np.full(len(p), -1.); z = p[:, 2]-C.at('z', s)
    for a, b in TUN: m = (s > a-.5) & (s < b+.5) & (abs(d) < 7.) & (z < 7.2) & (z > -2); o[m] = np.maximum(np.minimum(s[m]-a, b-s[m]), 0)
    return o
def lamplight(p, n):
    E = np.zeros((len(p), 3))
    for a in range(0, len(p), 20000):
        q = p[a:a+20000]; m = (np.abs(LAMPS[:, None, :2]-q[None, :, :2]).max(-1) < 40).any(1); L = LAMPS[m]
        if not len(L): continue
        v = L[:, None, :3]-q[None]; r2 = (v**2).sum(-1)+.05; r = np.sqrt(r2); c = np.einsum('ijk,jk->ij', v, n[a:a+20000])/r; e = L[:, None, 7]/(4*np.pi*r2)*np.clip(c*.8+.2, 0, 1)*np.clip(2-r/20, 0, 1); spot = L[:, 11] > -.99; e[spot] *= np.clip((-(v[spot]*L[spot][:, None, 8:11]).sum(-1)/r[spot]-L[spot][:, None, 11])/.15, 0, 1); E[a:a+20000] = np.einsum('ij,ik->jk', e, L[:, 4:7])
    bounce = E.mean(0) if len(E) else 0; return E
def extra(p, n):
    """lamp light (RGBM, 1/16 range) + share of the sky, of the sun, distance from the racing line, braking"""
    x = np.zeros((len(p), 8), np.uint8); s, d = C.sd(p); s = s % C.N; t = inside(p, s, d); m = t >= 0; sky = np.where(m, .75*np.exp(-t/7.)+.06*np.exp(-t/40.), 1.); sun = np.where(m, np.clip(1-(t-14.)/12., 0, 1), 1.); lit = m & (t > -1)
    if lit.any(): e = lamplight(p[lit], n[lit]); k = np.maximum(t[lit], 0); x[np.nonzero(lit)[0], :4] = codec.rgbm(e*2.+.12*np.array([1, .62, .3]))
    i = np.round(s).astype(int) % C.N; x[:, 4] = np.round(sky*255); x[:, 5] = np.round(sun*255); x[:, 6] = np.clip((d-RL['d'][i]+6.4)/12.8*255, 0, 255); x[:, 7] = BRAKE[i]*255; return x, s, d
v_ = RL['v']; BRAKE = np.clip((np.roll(v_, 6)**2-np.roll(v_, -6)**2)/24/7, 0, 1); BRAKE = np.convolve(np.r_[BRAKE[-8:], BRAKE, BRAKE[:8]], np.ones(17)/13, 'valid').clip(0, 1)
# ---- meshes
def layers(b, m, mat, bad):
    t = np.zeros(len(m.names)+1, int)
    for i in np.unique(mat):
        n = m.names[i]; k = LI.get(n) if b == 'solid' else SI.get(n)
        if k is None: bad[b+':'+n] = bad.get(b+':'+n, 0)+int((mat == i).sum()); k = LI['plastic'] if b == 'solid' else 0
        t[i] = k
    return t[mat]
def placed():
    """things of props/placed.json, put in their places: (bucket, arrays, layer) ; far more than a street has room for would need instances"""
    P = js(PROPS+'/placed.json'); T = js(PROPS+'/tints.json', [[1, 1, 1]]); T = list(T.values()) if isinstance(T, dict) else T; T = np.array([t[:3] if isinstance(t, (list, tuple)) else (1, 1, 1) for t in T] or [[1, 1, 1]], float); T[0] = 1; tot = 0
    for name, L in P.items():
        f = f'{PROPS}/lib/{name}.npz'
        if not L or not os.path.exists(f): continue
        m = Mesh.load(f); n = sum(len(a['tri']) for a in m.arrays().values()); g = f'{PROPS}/lib/{name}@1.npz'
        if n*len(L) > 120000 and os.path.exists(g): m = Mesh.load(g); n = sum(len(a['tri']) for a in m.arrays().values())
        I = np.array([(list(r)+[0]*7)[:7] for r in L], float); I[:, 4] = np.where(I[:, 4] == 0, 1, I[:, 4]); tot += n*len(I); log('  thing', name, len(I), 'x', n)
        for b, A in m.arrays().items():
            if not len(A['tri']): continue
            c, z = np.cos(I[:, 3]), np.sin(I[:, 3]); R = np.stack([np.stack([c, -z, 0*c], -1), np.stack([z, c, 0*c], -1), np.stack([0*c, 0*c, 0*c+1], -1)], 1); p = np.einsum('kij,nj->kni', R, A['pos'])*I[:, 4][:, None, None]+I[:, None, :3]; q = np.einsum('kij,nj->kni', R, A['nrm']); k = len(I); nv = len(A['pos']); tn = T[np.clip(I[:, 5].astype(int), 0, len(T)-1)]
            yield b, m, dict(pos=p.reshape(-1, 3), nrm=q.reshape(-1, 3), uv=np.tile(A['uv'], (k, 1)), tint=(A['tint'][None]*tn[:, None]).reshape(-1, 3), glow=np.tile(A['glow'], (k, 1)), mat=np.tile(A['mat'], (k, 1)), tri=(A['tri'][None]+np.arange(k)[:, None, None]*nv).reshape(-1, 3))
    log('things placed:', tot, 'triangles')
def crownstrip(A, s, d, name):      # the road carries (s, d) instead of its own uv
    return np.c_[s, d]
def apron():
    """a hidden second ground under the edge of the road, .9 m below the terrain, from the kerb to 10 m beyond it: whatever slit stays open between road strips, banks, ends of walls and the terrain (which is cut out beside the road, js/glsl.js) shows earth and not the sky"""
    G = np.load(OUT+'/ground.npz'); gz, x0, y0, st = G['z'].astype(float), float(G['x0']), float(G['y0']), float(G['step']); c = np.arange(0, C.N-1, 4); n = len(c); hw = {1: np.array([float(C.at('hwL', s)) for s in c]), -1: np.array([float(C.at('hwR', s)) for s in c])}; HW = {k: np.interp(np.arange(C.N), c, v) for k, v in hw.items()}; rz = np.array([float(C.at('z', s)) for s in range(C.N)])
    def ter(p):      # the lowest of the four corners, so that it stays under the terrain
        x = np.clip((p[:, 0]-x0)/st, 0, gz.shape[1]-1.01); y = np.clip((p[:, 1]-y0)/st, 0, gz.shape[0]-1.01); i, j = x.astype(int), y.astype(int); return np.minimum(np.minimum(gz[j, i], gz[j, i+1]), np.minimum(gz[j+1, i], gz[j+1, i+1]))
    skip = np.array([any(C.tunnel[(x+j) % C.N] > .5 or C.bridge[(x+j) % C.N] > .5 for j in range(-3, 4)) for x in c]); V, T, K = [], [], []
    for sd in (1, -1):
        rows = []
        for m, drop in ((.4, .55), (3.2, .8), (6.4, .9), (10.4, .9)):
            D = hw[sd]+m; p = np.array([C.pos(float(x), float(y)*sd, 0.) for x, y in zip(c, D)], float)
            for _ in range(8):      # inside of a hairpin: not past the middle
                s2, d2 = C.sd(p); far = np.abs(d2) < D-.4
                if not far.any(): break
                D = np.where(far, np.maximum(D-1.2, hw[sd]+.3), D); p = np.array([C.pos(float(x), float(y)*sd, 0.) for x, y in zip(c, D)], float)
            s2, d2 = C.sd(p); r = np.round(s2).astype(int) % C.N; z = ter(p); near = np.abs(d2) < np.where(d2 > 0, HW[1][r], HW[-1][r])+3.4; p[:, 2] = np.where(near, np.minimum(z, rz[r]), z)-drop; rows.append(p)
        for i in range(n):
            j = (i+1) % n
            if skip[i] or skip[j]: continue
            for a in range(3):
                w = np.array([rows[a][i], rows[a][j], rows[a+1][j], rows[a+1][i]]); m = np.cross(w[1]-w[0], w[2]-w[0])+np.cross(w[2]-w[0], w[3]-w[0])
                if m[2] < 0: w = w[::-1]; m = -m
                o = len(V)*4; V.append(w); K.append(m/(np.linalg.norm(m)+1e-9)); T += [[o, o+1, o+2], [o, o+2, o+3]]
    p = np.concatenate(V); nr = np.repeat(np.array(K), 4, 0); log('second ground beside the road:', len(T), 'triangles')
    return type('M', (), dict(names=['leaf_litter'])), dict(pos=p, nrm=nr, uv=p[:, :2].copy(), tint=np.ones((len(p), 3)), glow=np.zeros((len(p), 1)), mat=np.zeros((len(p), 1), int), tri=np.array(T))
PRESSED = []; FILE = ['']
def falling(A, tri):      # every run of falling water gets uv = (metres from its left edge, its width) and tint.x = 0 where it begins or ends in the air, so that the shader can let it fade out
    p, n = A['pos'].astype(float), A['nrm'].astype(float); uv, tint, glow = A['uv'].astype(float).copy(), np.ones_like(A['tint'], float), np.full_like(A['glow'], 1., float); _, w = np.unique(np.round(p*200).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); par = np.arange(w.max()+1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in w[tri]: par[find(a)] = find(b); par[find(b)] = find(c)
    r = np.array([find(a) for a in w[tri[:, 0]]])
    for g in np.unique(r):
        v = np.unique(tri[r == g]); o = n[v].mean(0)[:2]; o = o/(np.hypot(*o)+1e-9); a = p[v][:, 0]*-o[1]+p[v][:, 1]*o[0]; z = p[v][:, 2]; one = len(v) <= 4; row = (z > z.mean()).astype(int) if one else np.unique(np.round(z*20), return_inverse=True)[1].ravel(); R = sorted(set(row.tolist())); wide = 0
        for j in R:
            k = row == j; lo, hi = a[k].min(), a[k].max(); wide = max(wide, hi-lo); uv[v[k]] = np.c_[a[k]-lo, np.full(k.sum(), max(hi-lo, 1e-3))]
        if one and wide < 1.2: tint[v[row == 1], 0] = 0.      # a tongue of spray
        elif wide < .5: tint[v[(row == R[0]) | (row == R[-1])], 0] = 0.      # a thread
    return dict(A, tri=tri, uv=uv, tint=tint, glow=glow)
def meshes():
    bad = {}; B = {}; tr = 0
    def give(key, *v):
        q = B.setdefault(key, [[], [], [], [], [], [], [], [], [], 0]); o = q[9]
        for l, x in zip(q, v[:8]): l.append(x)
        q[8].append(v[8]+o); q[9] += len(v[0])
    def add(kind, b, m, A, sd):
        p, n, tri = A['pos'].astype(float), A['nrm'].astype(float), A['tri']
        if not len(tri): return
        if kind == 'structure' and b == 'solid' and 'leaf_litter' in m.names:      # earth that belongs to a building takes the shader of the ground, so that no colour step shows
            k = A['mat'][tri[:, 0], 0] == m.names.index('leaf_litter')
            if k.any(): add('earth', b, m, dict(A, tri=tri[k]), sd); tri = tri[~k]; A = dict(A, tri=tri)
            if not len(tri): return
        if kind == 'structure' and b == 'solid' and FILE[0].startswith('falls') and 'water' in m.names:      # falling water, drawn see-through as well
            k = (A['mat'][tri[:, 0], 0] == m.names.index('water')) & (n[tri][:, :, 2].max(1) <= .75)
            if k.any(): add('mist', b, m, falling(A, tri[k]), sd); tri = tri[~k]; A = dict(A, tri=tri)
            if not len(tri): return
        if kind == 'structure' and b == 'solid' and 'mist' in m.names:      # spray, drawn see-through
            k = A['mat'][tri[:, 0], 0] == m.names.index('mist')
            if k.any(): add('mist', b, type('M', (), dict(names=['plastic']*len(m.names))), dict(A, tri=tri[k]), sd); tri = tri[~k]; A = dict(A, tri=tri)
            if not len(tri): return
        if kind == 'thing' and b == 'solid' and 'kerb_paint' in m.names and 'rubber' in m.names: k = A['mat'][:, 0] == m.names.index('kerb_paint'); p[k] += n[k]*.02      # the painted front of the tyre wall lies in the plane of its belt
        if b == 'glass': b = 'solid'; A = dict(A, tint=np.full_like(A['tint'], 1.), uv=pane_uv(p, A['nrm'])); m = type('M', (), dict(names=['glass_dark']*len(m.names)))
        if FILE[0].startswith('falls') and 'plaster' in m.names: m.names = ['water' if x == 'plaster' else x for x in m.names]
        if kind == 'bank':      # strips of a neighbouring arm of the road that reach into this one: press them under the road
            s_, d_ = C.sd(p); s_ = s_ % C.N; k = (np.abs(d_) < np.where(d_ > 0, C.at('hwL', s_), C.at('hwR', s_))+1.7) & (p[:, 2] > C.at('z', s_)-.35) & (p[:, 2] < C.at('z', s_)+12) & (C.tunnel[np.round(s_).astype(int) % C.N] < .5); p[k, 2] = C.at('z', s_)[k]-.4
            if k.any(): PRESSED.extend(np.unique(s_[k]//10*10).astype(int).tolist())
        if kind == 'structure' and b == 'solid' and 'rubber' in m.names: k = A['mat'][:, 0] == m.names.index('rubber'); p[k] += n[k]*.04      # joints of the tunnel lining lie in the same plane as the concrete
        la = layers(b, m, A['mat'][:, 0], bad); ex, s, d = extra(p, n); uv = A['uv']; ex[:, 6] = 235 if b == 'leaf' else ex[:, 6]; bk = b; c = p[tri].mean(1); cs, cd = C.sd(c); cs = cs % C.N
        if kind in ('road', 'edge', 'wall', 'bank', 'rail', 'earth'): bk = 'rail' if kind == 'rail' else 'ground'
        if kind == 'mist': bk = 'mist'
        names = np.array([m.names[i] for i in A['mat'][:, 0]]) if kind == 'road' else None
        isfar = np.linalg.norm(c[:, :2]-C.c[np.clip(cs.round().astype(int) % C.N, 0, C.N-1)], axis=1) > 90.; cid = np.where(isfar, 1000+(np.floor((c[:, 0]+2400)/300)*20+np.floor((c[:, 1]+2400)/300)).astype(int), (cs//CH).astype(int))
        if kind == 'road': mk = names[tri[:, 0]] != 'asphalt'
        for k in np.unique(cid):
            for sub in ((False, True) if kind == 'road' else (None,)):
                t = tri[(cid == k)] if sub is None else tri[(cid == k) & (mk == sub)]
                if not len(t): continue
                key = bk; u, w, inv = near_uv(t, uv, la, k, bk if sub is not False and b == 'solid' else '')
                if sub is False: key = 'road'; w = np.c_[np.unwrap(s[u], period=C.N), d[u]]; w[:, 0] += C.N*np.round((k*CH-w[:, 0])/C.N) if len(w) else 0
                if sub is True: key = 'mark'
                sv = np.full(len(u), sd % 256, np.uint8) if key != 'road' else np.clip(np.round((np.where(d[u] > 0, C.at('hwL', s[u]), C.at('hwR', s[u]))-3)/2.5*127), 0, 127).astype(np.uint8); give((int(k), key), p[u], n[u], w, A['tint'][u], A['glow'][u, 0], la[u], ex[u], sv, inv.reshape(-1, 3))      # the road carries its half width as seed
    for i, (key, f) in enumerate(meshfiles()):
        FILE[0] = os.path.basename(f)
        m = Mesh.load(f); kind = os.path.basename(f).split('_')[0] if key == 'ground' else key
        for b, A in m.arrays().items(): add(kind, b, m, A, i*97+31)
    FILE[0] = 'apron'; add('earth', 'solid', *apron(), 5)
    for i, (b, m, A) in enumerate(placed()): add('thing', b, m, A, i*37)
    out = []; tot = 0; tk = {}; ORDER = ['road', 'ground', 'rail', 'solid', 'mark', 'sign', 'leaf', 'mist']; ids = sorted({k for k, _ in B}); near = [i for i in ids if i < 1000]; far = [i for i in ids if i >= 1000]      # four squares of the course share one file (a page may have 240 files)
    for grp in [near[i:i+4] for i in range(0, len(near), 4)]+[far[i:i+12] for i in range(0, len(far), 12)]:
      raw = b''; parts = []
      for cid in grp:
        bl = []
        for bk in ORDER:
            if (cid, bk) not in B: continue
            q = B[cid, bk]; a = [np.concatenate(x) for x in q[:9]]; e, info = codec.encode(*a, sort=bk in ('solid', 'sign', 'leaf'))
            if e is None: continue
            info.update(b=bk, off=len(raw)); raw += e; bl.append(info); tk[bk] = tk.get(bk, 0)+info['ni']//3
        if bl: parts.append(dict(id=cid, blocks=bl, s=cid*CH if cid < 1000 else None))
      if parts: e = put('mesh/%d.bin' % grp[0], raw); e['parts'] = parts; out.append(e); tot += e['bytes']
    log('bank strips pressed under the road at s =', sorted(set(PRESSED))); log('blocks: %d files, %.1f MB, triangles %s, unknown names: %s' % (len(out), tot/1e6, tk, bad)); MAN['chunks'] = out; MAN['lamps'] = [[round(float(x), 3) for x in l] for l in LAMPS]; obstacles()
def pane_uv(p, n):
    """metres along the pane and up it (x and y alone would squash the pattern of an upright pane into lines)"""
    t = np.c_[-n[:, 1], n[:, 0]]; l = np.linalg.norm(t, axis=1); up = l > .3; return np.where(up[:, None], np.c_[(p[:, :2]*t).sum(1)/np.maximum(l, 1e-6), p[:, 2]], p[:, :2])*.5
def near_uv(t, uv, la, k, bk):
    """One block stores its uv in 65535 steps. Metres along the lap (up to 15800) next to small parts that count from 0 would make steps of 24 cm, so every triangle is moved by whole 120 m - all patterns repeat evenly in that - to the place of its block."""
    if bk not in ('ground', 'rail', 'mark', 'solid') and bk: bk = ''
    if not bk: u, inv = np.unique(t.ravel(), return_inverse=True); return u, uv[u], inv.reshape(-1)
    if bk == 'ground': e = np.isin(la, SOILS); uv = np.where(e[:, None], [k*CH+CH/2, 0.] if k < 1000 else [0., 0.], uv)      # the forest floor is drawn by place, not by uv
    off = np.array([k*CH+CH/2, 0.] if k < 1000 else [0., 0.])-uv[t].mean(1); sh = np.where(np.abs(off) > 130, 120*np.round(off/120), 0).astype(np.int64)
    q, inv = np.unique(np.c_[t.ravel(), np.repeat(sh, 3, axis=0)], axis=0, return_inverse=True); return q[:, 0], uv[q[:, 0]]+q[:, 1:], inv.reshape(-1)
def feet(A):
    from scipy import ndimage; pts = []
    for x in A.values():
        T = x['pos'].astype(float)[x['tri']]
        for i, j in ((0, 1), (1, 2), (2, 0), (0, 0)): L = np.linalg.norm(T[:, j]-T[:, i], axis=1).max(initial=0); n = int(min(max(L/.2, 1), 60)); pts += [T[:, i]*(1-k/n)+T[:, j]*(k/n) for k in range(n)]
    v = np.concatenate(pts); v = v[(v[:, 2] > .1) & (v[:, 2] < 1.5)]
    if not len(v): return []
    lo = v[:, :2].min(0)-.01; g = np.floor((v[:, :2]-lo)/.25).astype(int); m = np.zeros(g.max(0)+1, bool); m[g[:, 0], g[:, 1]] = 1; lab, n = ndimage.label(m, np.ones((3, 3))); l = lab[g[:, 0], g[:, 1]]
    return [(w[:, :2].min(0), w[:, :2].max(0), float(w[:, 2].max())) for w in (v[l == k] for k in range(1, min(n, 40)+1)) if w[:, 2].max() > .25]
def obstacles():
    COL = []
    for name, L in js(PROPS+'/placed.json').items():
        f = f'{PROPS}/lib/{name}.npz'
        if not L or not os.path.exists(f) or js(f[:-4]+'.json').get('nocollide'): continue
        for a, b, top in feet(Mesh.load(f).arrays()):
            for r in L: r = (list(r)+[0]*7)[:7]; g = r[4] or 1; k, z = np.cos(r[3]), np.sin(r[3]); m_ = (a+b)/2*g; COL.append([r[0]+m_[0]*k-m_[1]*z, r[1]+m_[0]*z+m_[1]*k, r[3], (b[0]-a[0])/2*g, (b[1]-a[1])/2*g, r[2]+top*g])
    if COL: Q = np.array(COL); s, d = C.sd(Q[:, :2]); i = s.astype(int) % C.N; COL = Q[(d > C.barL[i]-.7) | (d < -C.barR[i]+.7)]
    MAN['obst'] = dict(put('obst.bin', np.array(COL, 'f4').reshape(-1, 6).tobytes()), n=len(COL)); log('obstacles', len(COL))
# ---- plants: every model as a list of triangle corners, read by number in the vertex shader
def crown(p, tri):
    """how open the crown is round every corner (0 deep inside .. 1 outside)"""
    from scipy import ndimage as nd
    h = .35; lo = p.min(0)-h; c = p[tri].mean(1); ar = np.linalg.norm(np.cross(p[tri[:, 1]]-p[tri[:, 0]], p[tri[:, 2]]-p[tri[:, 0]]), axis=1)/2; g = np.floor((p-lo)/h).astype(int); V = np.zeros(g.max(0)+2); np.add.at(V, tuple(np.floor((c-lo)/h).astype(int).T), ar*.42/h**2); V = nd.gaussian_filter(V, 1.); o = []
    for a in range(3): f = np.cumsum(V, a); tot = np.take(f, [-1], a); o += [tot-f, f-V]
    q = (p-lo)/h-.5; T = np.stack([np.exp(-.5*nd.map_coordinates(x, q.T, order=1, mode='nearest')) for x in o], 1); return np.clip(T.max(1)*.55+T.mean(1)*.45, 0, 1)
def plants():
    K = js(PROPS+'/kinds.json'); F = [n for k in sorted(K['forest'], key=int) for n in (K['forest'][k]*3)[:3]]; U = [K['undergrowth'][k][0] for k in sorted(K['undergrowth'], key=int)] if K.get('undergrowth') else []; names = F+U; nf = len(F); bad = {}
    lib = lambda n, l: f'{PROPS}/lib/{n}'+(f'@{l}' if l else '')+'.npz'
    has = lambda n, l: os.path.exists(lib(n, l)); isb = lambda n: n.startswith('bush'); tree = [n for n in F if not isb(n)]; bush = [n for n in F if isb(n)]
    P = {'near': [(n, 0) for n in tree], 'mid': [(n, 1) for n in tree]+[(n, 0) for n in bush], 'far': [(n, 2) for n in F], 'low': [(n, 0) for n in U]+[(n, 1) for n in bush], 'rock': [(n, 0) for n in U if n.startswith('rock_l')]}; out = {}; raw = b''; rep = {}
    for pool, L in P.items():
        for bk in ('leaf', 'solid'):
            rows = []; tab = {}; pos = 0
            for n, l in L:
                if pool == 'low' and n.startswith('rock_l') and has(n, 1): l = 1      # the finer stones are drawn close by only, by the pool rock
                if not has(n, l): l = max(k for k in range(3) if has(n, k))
                m = Mesh.load(lib(n, l)); A = m.arrays()
                if bk not in A or not len(A[bk]['tri']): continue
                a = A[bk]; p = a['pos'].astype(float); op = crown(p, a['tri']) if bk == 'leaf' and len(p) > 60 else np.ones(len(p)); r = np.random.default_rng(5).random(len(p)//4+1)[np.arange(len(p))//4]; f = a['tri'].ravel(); la = layers(bk, m, a['mat'][:, 0], bad); tab[names.index(n)] = [pos, len(f)]; pos += len(f); rows.append(dict(p=p[f], n=a['nrm'][f], uv=a['uv'][f], t=a['tint'][f], la=la[f], op=op[f], r=r[f]))
            if not rows: continue
            R = {k: np.concatenate([x[k] for x in rows]) for k in rows[0]}; lo, hi = R['p'].min(0), R['p'].max(0); ul, uh = R['uv'].min(0), R['uv'].max(0); q = lambda v, a, b: np.round((v-a)/np.maximum(b-a, 1e-9)*65535).astype('<u2'); cols = b''.join([q(R['p'], lo, hi).T.tobytes(), q(R['uv'], ul, uh).T.tobytes(), np.round(R['n']*127).astype('i1').T.tobytes(), np.round(np.clip(R['t'], 0, 2)*127.5).astype('u1').T.tobytes(), R['la'].astype('u1').tobytes(), np.round(R['op']*255).astype('u1').tobytes(), np.round(R['r']*255).astype('u1').tobytes()])
            cols += b'\0'*(len(cols) % 2); out[pool+'_'+bk] = dict(off=len(raw), n=pos, max=max(v[1] for v in tab.values()), tab=tab, lo=lo.tolist(), hi=hi.tolist(), ul=ul.tolist(), uh=uh.tolist()); raw += cols; rep[pool+'_'+bk] = (len(tab), pos//3, out[pool+'_'+bk]['max']//3)
    # radius, height and trunk of every kind: for culling, collision and the light field
    size = [];
    for n in names: A = Mesh.load(lib(n, 0)).arrays(); p = np.concatenate([a['pos'] for a in A.values()]); so = js(f'{PROPS}/lib/{n}.json').get('solid', []); size.append([round(float(np.hypot(p[:, 0], p[:, 1]).max()), 2), round(float(p[:, 2].max()), 2), round(float(max([x.get('r', 0) for x in so if isinstance(x, dict)], default=0)), 3)])
    MAN['plants'] = dict(put('plants.bin', raw), pools=out, names=names, nf=nf, size=size); log('plants %.2f MB (kinds, triangles together, most per plant):' % (MAN['plants']['bytes']/1e6), rep, 'unknown', bad)
# ---- pictures
def save(im, name, q, sub=0): b = io.BytesIO(); im.save(b, **(dict(format='JPEG', quality=q, subsampling=sub, optimize=True) if name.endswith('.jpg') else dict(format='WEBP', quality=q, method=5))); return put(name, b.getvalue(), False)
def textures(qa=80, qn=78, qm=60):
    tot = 0; miss = []
    for m in LAY:
        f = TEX+'/'+m['name']
        if not os.path.exists(f+'_a.jpg'): miss.append(m['name']); f = TEX+'/plastic'
        a, n, h = [Image.open(f+x).convert('RGB') for x in ('_a.jpg', '_n.jpg', '_m.jpg')]; c = np.asarray(a.resize((64, 64), Image.BOX), float)/255; m['mean'] = [round(float(x), 4) for x in (c**2.2).mean((0, 1))]; main = m['name'] in TERRAIN+['stone_wall', 'crib', 'concrete_board', 'guardrail']
        z = 768 if main else 512      # the page never uses more: 512 at low and medium, 768 at high (Q.tex in js/world.js)
        if a.size[0] > z: a, n = a.resize((z, z), Image.LANCZOS), n.resize((z, z), Image.LANCZOS)
        m['a'] = save(a, f'tex/{m["name"]}_a.webp', qa); m['n'] = save(n, f'tex/{m["name"]}_n.jpg', qn); m['m'] = save(h.resize((512, 512), Image.LANCZOS) if h.size[0] > 512 else h, f'tex/{m["name"]}_m.jpg', qm, 2); tot += m['a']['bytes']+m['n']['bytes']+m['m']['bytes']
    MAN['layers'] = LAY; log('materials %d: %.1f MB, missing: %s' % (len(LAY), tot/1e6, miss)); MAN['sheets'] = []; tot = 0
    for k, s in SH.items(): im = Image.open(s['path']); al = im.mode in ('RGBA', 'LA') and s['kind'] == 'leaf'; e = save(im.convert('RGBA' if al else 'RGB'), f'tex/sheet_{k}.webp', 84 if al else 80); e.update(name=k, kind=s['kind'], size=im.size, items={n: [round(float(x), 5) for x in i['uv']] for n, i in s['items'].items() if k in ('undergrowth', 'decals')}); MAN['sheets'].append(e); tot += e['bytes']
    log('sheets %.1f MB' % (tot/1e6), list(SH)); sky()
def sky():
    """panorama + the light of the sky from all sides as nine numbers per colour (order 2), ground half filled with the lit forest"""
    J = js(TEX+'/sky.json'); s = np.load(TEX+'/sky.npy').astype(float)[..., :3]; H, W = s.shape[:2]; E = np.array(J['sun']['irradiance']); up = np.array(J['sun']['sky_irradiance_up']); g = np.array([.115, .066, .032])*(E*J['sun']['dir'][2]*.45+up*.5)/np.pi*1.25
    th = (np.arange(H)+.5)/H*np.pi; ph = (np.arange(W)+.5)/W*2*np.pi; ct, st = np.cos(th), np.sin(th); d = np.stack([st[:, None]*np.cos(ph), st[:, None]*np.sin(ph), np.repeat(ct[:, None], W, 1)], -1); L = np.where((d[..., 2] > .0)[..., None], np.minimum(s, 260.), g); dw = (st*np.pi/H*2*np.pi/W)[:, None, None]; x, y, z = d[..., 0], d[..., 1], d[..., 2]
    Y = [.282095+0*x, .488603*y, .488603*z, .488603*x, 1.092548*x*y, 1.092548*y*z, .315392*(3*z*z-1), 1.092548*x*z, .546274*(x*x-y*y)]; A = [np.pi, *[2*np.pi/3]*3, *[np.pi/4]*5]; sh = [[round(float(v), 4) for v in (L*b[..., None]*dw).sum((0, 1))*a] for b, a in zip(Y, A)]      # irradiance = sum of these times the basis at the normal
    im = Image.open(TEX+'/sky.jpg').convert('RGB'); MAN['sky'] = dict(save(im, 'tex/sky.jpg', 90), gain=J['gain'], sun=J['sun'], sh=sh, ground=[round(float(v), 3) for v in g]); log('sky: irradiance from above', (np.array(sh).T@np.array([.282095, 0, .488603, 0, 0, 0, .315392*2, 0, 0])).round(1), 'given', up, 'ground', g.round(2))
def course():
    r = lambda k, n=3: np.round(np.asarray(getattr(C, k), float), n).tolist(); g = np.load(OUT+'/ground.npz'); sd = np.load(OUT+'/sides.npz'); two = lambda a: [int(x) for x in a[:C.N//2+1]]
    J = dict(N=C.N, x=np.round(C.c[:, 0], 2).tolist(), y=np.round(C.c[:, 1], 2).tolist(), z=r('z'), curv=r('curv', 4), hwL=r('hwL', 2), hwR=r('hwR', 2), barL=r('barL', 2), barR=r('barR', 2), tunnel=[int(x) for x in C.tunnel], bridge=[int(x) for x in C.bridge], wallL=np.round(g['wallL'], 1).tolist(), wallR=np.round(g['wallR'], 1).tolist(), railL=two(sd['railL']), railR=two(sd['railR']), rd=np.round(RL['d'], 2).tolist(), rv=np.round(RL['v'], 1).tolist(), bends=js(OUT+'/bends.json'), tunnels=TUN)
    MAN['course'] = put('course.json', json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode()); log('course', MAN['course']['bytes'])
def land(run=True):
    if run: r = subprocess.run([sys.executable, HERE+'/pack_land.py'], capture_output=True, text=True); print(r.stdout[-700:], r.stderr[-900:] if r.returncode else '')
    MAN['land'] = js(D+'/land/land.json')
def page():
    for f in ('index.html', 'style.css'): shutil.copy(HERE+'/'+f, WEB+'/'+f)
    shutil.rmtree(WEB+'/js', ignore_errors=True); shutil.copytree(HERE+'/js', WEB+'/js')
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); a = sys.argv[1:] or ['mesh', 'plants', 'tex', 'land', 'cars', 'course', 'page']; old = [x['name'] for x in MAN.get('layers', [])]; olds = [x['name'] for x in MAN.get('sheets', [])]
    if 'mesh' in a: meshes()
    if 'plants' in a: plants()
    if 'tex' in a or old != LAYN or olds != list(SH): textures()
    elif 'sky' in a: sky()
    if (old != LAYN or olds != list(SH)) and old and not {'mesh', 'plants'} <= set(a): log('NOTE: the list of materials or sheets has changed: run mesh and plants too')
    if 'land' in a: land()
    if 'course' in a: course()
    if 'cars' in a: r = subprocess.run([sys.executable, HERE+'/pack_cars.py'], capture_output=True, text=True); print(r.stdout[-600:], r.stderr[-900:] if r.returncode else ''); MAN['cars'] = js(D+'/cars/cars.json')
    if 'page' in a: page()
    MAN['length'] = C.N; json.dump(MAN, open(D+'/manifest.tmp', 'w'), separators=(',', ':'), ensure_ascii=False); os.replace(D+'/manifest.tmp', D+'/manifest.json'); tidy(); S = {}; nf = 0
    for r, _, fs in os.walk(WEB):
        for f in fs: k = os.path.relpath(r, WEB); S[k] = S.get(k, 0)+os.path.getsize(r+'/'+f); nf += 1
    log('web folder %.1f MB, %d files' % (sum(S.values())/1e6, nf), {k: round(v/1e6, 2) for k, v in S.items()})
