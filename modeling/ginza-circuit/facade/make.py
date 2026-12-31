"""build the fronts: python3 make.py [ids ...] -> work/facade/fronts/<id>.npz and .json"""
import sys, os, json, time, copy, numpy as np
from kit import *
from shops import *
from styles import STYLES, grid, prewar, floors, proj
HERE_ = os.path.dirname(os.path.abspath(__file__)); FD = os.environ.get('FACADE', WORK+'/facade'); TAB = json.load(open(HERE_+'/styles.json')); TOPS = json.load(open(FD+'/tops.json')); ALL = {f['id']: f for f in fronts()}; EXTRA = {f['id']: f for f in json.load(open(FD+'/extra.json'))} if os.path.exists(FD+'/extra.json') else {}; ALL.update(EXTRA)
DROP = ('led', 'led_n', 'tall', 'bill', 'name', 'medal', 'gf', 'nx', 'pat', 'blades', 'top', 'v0', 'u0', 'side', 'mr', 'mezz', 'brand', 'store', 'gable', 'ads', 'one')
def side_spec(f):
    """a side wall follows its own building's front, with a plainer ground floor"""
    if f.get('spec'): return dict({'gf': 'lobby', 'side_wall': 1}, **f['spec'])
    r = np.random.default_rng(f['id']); a = 37 if f['as'] == 34 else f['as']; L = f['len']
    if a is not None and str(a) in TAB:
        b = spec(a); o = {k: v for k, v in b.items() if k not in DROP}; la = ALL[a]['len']
        if b.get('nx'): o['cw'] = max(2.2, (la-.7)/b['nx'])
        if b.get('pat'): o['cw'] = 2.8; o['ww'] = .5
        if o['s'] in ('pencil', 'baywin', 'prewar', 'raw', 'shed', 'none', 'vault') and L > 9: o.update(s='grid', cw=3.2, ww=.5, wh=.45, fh=min(o.get('fh', 3.6), 3.8))
        if o['s'] in ('bronze', 'scales', 'chevron', 'arcs', 'checker', 'punched') and L > 12: o.update(s='panel', pw=2.2, ph=1.6, shaft=[.3, .75]) if o['s'] != 'arcs' else o.update(s='bands')
        lob = b.get('gf') == 'lobby'
    else:
        c = np.array(f['col']); l = c.mean(); w = c[0]/max(c[2], .01); s_ = r.choice(['bands', 'grid', 'grid', 'curtain', 'pencil'] if L < 9 else ['bands', 'grid', 'grid', 'curtain']); o = dict(s=str(s_), wall=str('tbrown' if w > 1.15 else r.choice(['white', 'twhite', 'conc', 'cream']) if l > .2 else r.choice(['grey', 'tgrey', 'conc', 'rough']) if l > .1 else r.choice(['tdark', 'concd', 'dark', 'tbrown'])), fh=float(r.choice([3.4, 3.6, 3.8])), use=str(r.choice(['office', 'mixed', 'food']))); lob = L > 40
        if L < 12: o['blades'] = str(r.choice(['one', 'stack', '']))
    if lob and L > 12: o['gf'] = 'lobby'
    else: n = max(1, int(L/6.2)); o['gf'] = [str(x) for x in (['street', 'cafe', 'ent', 'blank', 'lux', 'blank', 'street', 'shutter', 'blank', 'cafe', 'blank', 'ent', 'blank', 'street'][int(r.integers(4)):]+['blank', 'street', 'blank', 'cafe']*4)[:n]]
    if o['gf'] == ['ent'] or o['gf'] == ['blank'] and L < 7: o['gf'] = ['cafe']
    o['side_wall'] = 1; return o
def spec(i):
    if i >= 1000: return {**side_spec(EXTRA[i]), **TAB.get('_side', {}).get(str(i), {})}
    o = dict(TAB[str(i)])
    if 'as' in o: o = {**TAB[str(o['as'])], **{k: v for k, v in o.items() if k != 'as'}}
    return o
def ends(f):
    """neighbour fronts at both ends: (front, u, w in our frame, angle cos)"""
    p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; t = (p1-p0)/f['len']; L = R = None
    for g in ALL.values():
        if g['id'] == f['id']: continue
        c = float(np.dot(n, g['n'])); a, b = np.array(g['p0']), np.array(g['p1'])
        if np.hypot(*(a-p1)) < 1.8 and c > -.3 and (R is None or np.hypot(*(a-p1)) < R[4]): R = (g, float((a-p0)@t), float((a-p0)@n), c, float(np.hypot(*(a-p1))))
        if np.hypot(*(b-p0)) < 1.8 and c > -.3 and (L is None or np.hypot(*(b-p0)) < L[4]): L = (g, float((b-p0)@t), float((b-p0)@n), c, float(np.hypot(*(b-p0))))
    return L, R
def led(k, a, b, c, e, n, w=.0, glow=4.5, kinds=('led', 'billboard', 'wide', 'poster', 'ad')):
    """big advertising faces in a steel frame with service lamps"""
    Y = np.linspace(c, e, n+1)
    for y0, y1 in zip(Y, Y[1:]): poster(k, a, b, y0+.03, y1-.03, 0., glow if k.r.random() < .75 else 1.6, 'fblack', w+.28, kinds)
    k.box(a, e, w, b, e+.08, w+.32, 'fgrey', 'w'); [k.box(u-.03, c-.35, w, u+.03, c, w+.3, 'galv', 'w') for u in np.linspace(a+.2, b-.2, max(2, int((b-a)/2)))]; k.light((a+b)/2, (c+e)/2, w+1.2, (.8, .9, 1), 8*(b-a)*(e-c)*.5, 1.5, 'sign')
def roofsign(k, a, b, v, h, glow=4.):
    """billboard standing on the roof edge on a steel frame"""
    y = v+.9; [k.box(u-.05, v-.1, -.5, u+.05, y+h, -.4, 'galv', '') for u in np.linspace(a+.2, b-.2, max(2, int((b-a)/1.8)))]; [k.rod((u, y+h*.8, -.45), (u, v, -2.), .04, 'galv', 5) for u in np.linspace(a+.2, b-.2, max(2, int((b-a)/1.8)))]; poster(k, a, b, y, y+h, -.4, glow, 'fgrey', .3); k.q((b, y, -.4), (a, y, -.4), (a, y+h, -.4), (b, y+h, -.4), 'galv')
def medal(k, u, v, r=.85):
    a = np.linspace(0, 2*np.pi, 25); c, s = np.cos(a), np.sin(a); k.smooth([(u, v, .12)]+[(u+r*x, v+r*y, .12) for x, y in zip(c, s)], [(0, i+1, i+2) for i in range(24)], [(0, 0)]+[(r*x, r*y) for x, y in zip(c, s)], [(0, 0, 1)]*26, 'milk', .5)
    [k.rod((u+(r+.05)*c[i], v+(r+.05)*s[i], .1), (u+(r+.05)*c[i+1], v+(r+.05)*s[i+1], .1), .07, 'brass', 6) for i in range(24)]; [k.box(u-.02, v, .125, u+.02, v+r*.75, .14, 'fblack', 'w'), k.box(u, v-.02, .125, u+r*.5, v+.02, .14, 'fblack', 'w')]
def build(i):
    """one front; where the real wall changes its height by more than 4 m, one piece per height"""
    f = ALL[i]; G = []
    for a, b, z in TOPS[str(i)]['parts']:
        if G and (abs(min(G[-1][2], z)-max(G[-1][3], z)) < 4 or spec(i).get('one')): G[-1][1] = b; G[-1][2] = min(G[-1][2], z); G[-1][3] = max(G[-1][3], z)
        else: G.append([a, b, z, z])
    big = max(range(len(G)), key=lambda j: (G[j][1]-G[j][0])*(G[j][2]-f['z0'])); p0, p1 = np.array(f['p0']), np.array(f['p1']); t = (p1-p0)/f['len']; Lf, Rt = ends(f); M = Mesh(); LI = []
    for j, (a, b, z, _) in enumerate(G):
        g = f if len(G) == 1 else dict(f, p0=(p0+t*a).tolist(), p1=(p0+t*b).tolist(), len=b-a); m, li, base = piece(i, g, spec(i) if j == big else dict(s='none', wall=spec(i)['wall'], gf=['blank']) if b-a < 2.4 else {k: v for k, v in spec(i).items() if k not in DROP or (k == 'gf' and v == 'lobby' and b-a > 6)}, z, Lf if j == 0 else None, (Rt and (Rt[0], Rt[1]-a)+Rt[2:]) if j == len(G)-1 else None, j); M.join(m); LI += li
    M.save(FD+f'/fronts/{i}.npz'); json.dump(dict(p0=f['p0'], p1=f['p1'], n=f['n'], z0=round(base, 3), z1=round(max(g[2] for g in G), 3), out=0., style=spec(i)['s'], wall={'stone': 'warm'}.get(spec(i)['wall'], spec(i)['wall']), tops=[[g[0], g[1], g[2]] for g in G], lights=sorted(LI, key=lambda l: -l['power'])[:6]), open(FD+f'/fronts/{i}.json', 'w')); return M
DEEP = ('louvre', 'screen', 'fins', 'tower', 'bronze', 'pencil', 'raw', 'pleat')
def piece(i, f, o, T, Lf, Rt, part=0):
    SUB = []
    k = Kit(f, T, part); r = k.r; H = k.H; L = k.L; st = o['s']; wall = o['wall'] = {'stone': 'warm'}.get(o['wall'], o['wall']); k.use = o.get('use', 'office'); k.plit = o.get('plit', .62)
    o.setdefault('canopy', None); b_ = next((ALL[j] for j in (f.get('as'),) if j is not None and j in ALL and str(j) in TAB), None); h1 = min(o.get('h1', 4.7), H-.7) if H > 4 else H-.3; par = o.get('par', .9 if H > 9 else .5)
    up = f.get('up')
    if up: k.lo = up-k.z; o.update(siamese=0)
    if st == 'vault': STYLES[st](k, 0, H, o)
    else:
        if st == 'shed' and not o.get('gf'): h1 = 3.4 if H > 6.5 else H-par; blank(k, 0, L, h1, o)
        elif up: h1 = k.lo
        else: ground_floor(k, h1, dict(o, marg=tuple((1.5 if i >= 1000 else .6) if e and e[0]['b'] == f['b'] and e[3] < .9 and L > 6.5 else 0 for e in (Lf, Rt)), bay=o.get('lbay', o.get('bay', 6.4))))
        v0 = max(h1, o.get('v0', 0)); v1 = H-par
        if v1-v0 > 2.2:
            if v0 > h1: k.face(0, h1, L, v0, 0, wall if st != 'grid' or 'top' in o else wall)
            m = o.get('mezz')
            if m and st == 'pleat': grid(k, m[0], m[1], dict(o, fh=4.6, nx=None, cw=3.4, ww=.74, wh=.62, d=.35, ribs=.5, course=1)); v0 = m[1]; k.mould(0, L, [(0, v0-.2), (.35, v0-.1), (.35, v0+.15), (0, v0+.25)], wall); v0 += .25
            elif m: grid(k, m[0], m[1], dict(o, wall='warm', cw=6.0, ww=.4, wh=.6, sur=1, trim='pale', fh=4.6)); v0 = m[1]; k.mould(0, L, [(0, v0-.4), (.5, v0-.2), (.5, v0+.1), (0, v0+.2)], 'pale'); v0 += .2
            tp = o.get('top')
            if tp: k.face(0, tp[0], L, v1, 0, tp[1]); v1, vt = tp[0], v1
            if 's_' in o: o['s'] = o['s_']
            else: o.pop('s', None)
            if o.get('u0') and o.get('side'): k.wall(0, o['u0'], v0, v1, 0, [], o['side']); k.q((o['u0'], v0, 0), (o['u0'], v0, -.06), (o['u0'], v1, -.06), (o['u0'], v1, 0), o['side'])
            if st == 'none': k.face(0, v0, L, v1, 0, o.get('base', wall))
            else:
                m_ = [.45 if e and e[0]['b'] == f['b'] and e[3] < .9 and st in DEEP and not o.get('u0') and L > 4 else 0 for e in (Lf, Rt)]      # solid corner, so that the deep parts of both walls do not meet
                if sum(m_):
                    k2 = copy.copy(k); k2.Q, k2.N, k2.G, k2.S = {}, [], [], []; k2.p0 = k.p0+k.t*m_[0]; k2.L = L-sum(m_); k2.uo = k.uo+m_[0]; SUB.append(k2); STYLES[st](k2, v0, v1, o); k.face(0, v0, m_[0], v1, 0, wall); k.face(L-m_[1], v0, L, v1, 0, wall)
                else: STYLES[st](k, v0, v1, o)
            if tp: fascia(k, L*.12, L*.88, tp[0]+2., vt-1.5, 0, .12, 2.4, tp[1])
        else: k.face(0, h1, L, H-par, 0, o.get('base', wall))
        k.face(0, H-par, L, H+.06, 0, wall)
    # top edge and the way back to the roof
    if st != 'prewar': k.box(0, H+.06, -.42, L, H+.13, .06, 'galv' if H > 12 else 'fgrey', 'uU')
    else: k.box(0, H, -.42, L, H+.13, .0, wall, 'uU')
    k.q((L, H-.25, -.4), (0, H-.25, -.4), (0, H+.06, -.4), (L, H+.06, -.4), 'plasterg')
    for side, e in (('l', Lf), ('r', Rt)):
        same = e and e[0]['b'] == f['b']
        if same and e[3] < .995:             # corner post of one building
            a_, b_ = f['n'], e[0]['n']; s_ = a_[0]*b_[1]-a_[1]*b_[0]; convex = (s_ < 0) if side == 'l' else (s_ > 0); dp = max(.06, o.get('po', 0), o.get('slab', 0), o.get('bd', 0)*.6 if st in ('louvre', 'pleat') else 0, o.get('pd', 0), o.get('fd', 0) if st == 'fins' else 0)+.02
            if convex: u = 0 if side == 'l' else L; k.box(u-.16 if side == 'r' else u-dp, k.lo, -.1, u+dp if side == 'r' else u+.16, H+.1, dp, wall, '')
        elif not same:                        # return wall 0.7 m deep, 8 mm outside the plain side wall
            u, x = (-.008, 1) if side == 'l' else (L+.008, -1); q = [(u, k.lo, -.7), (u, k.lo, 0), (u, H+.06, 0), (u, H+.06, -.7)]; k.q(*(q if x > 0 else [q[1], q[0], q[3], q[2]]), wall); k.face(min(u, 0 if x > 0 else L), k.lo, max(u, 0 if x > 0 else L), H+.06, 0, wall)
            if side == 'r' and e and .03 < e[4]:   # narrow gap to the next house: metal cover
                h2 = (TOPS[str(e[0]['id'])]['top'] or e[0]['z1'])-k.z; hh = min(H, h2)-.4; k.q((L, k.lo, -.28), (e[1], k.lo, e[2]-.28), (e[1], hh, e[2]-.28), (L, hh, -.28), 'fgrey'); (e[1]-L > .35) and pipe(k, (L+e[1])/2, 0, hh, -.15)
    # advertising, signs over the pavement, fittings
    if 'led' in o: a, b, c, e = o['led']; e = min(e, H-.2) if c < H-3 else e; (e-c > 2) and led(k, a*L, b*L, c, e, o.get('led_n', 1), proj(st, o)-.0)
    if 'tall' in o: a, b, c, e = o['tall']; poster(k, a*L, b*L, c, min(e, H-1), 0., 3., 'fgrey', .15+proj(st, o), ('vertical', 'poster', 'ad'))
    if 'bill' in o: roofsign(k, .1, L-.1, H, o['bill'])
    if o.get('medal') and H > 20: medal(k, L/2, h1+1.6 if i == 20 else H-4.2)
    if o.get('name') and H > 20: w = L*.62; fascia(k, L/2-w/2, L/2+w/2, H-par-w*.2, H-par, .0, .06 if st not in ('louvre', 'fins', 'grid') else .4, 2.6, wall)
    bl = o.get('blades')
    if bl:
        u = .16 if (r.random() < .5 and not (Lf and TOPS[str(Lf[0]['id'])].get('bl'))) else L-.16
        if bl == 'one': y = max(h1+.3, 3.9); hh = min(r.choice([3.2, 4.4, 6.]), H-y-2); (hh > 1.5) and blade(k, u, y, y+hh, float(r.choice([.7, .85, 1.0])))
        else:
            y = max(h1+.2, 3.8)
            while y < min(H-5., 30): wd = float(r.choice([.8, .9, 1.0])); y1 = blade(k, u, y, y+wd*4.3, wd, glow=float(r.choice([1.2, 2.4, 3.2, 4.2])), kinds=('blade', 'tenant')); y = max(y1, y+1)+float(r.choice([.08, .3, 1.2]))
                
    if H > 8 and st not in ('curtain', 'fins', 'milk', 'pleat', 'louvre', 'screen', 'bronze', 'vault') and r.random() < .6 and L < 30: pipe(k, .1 if r.random() < .5 else L-.1, h1+.1, H-.3, .085 if st not in ('bands',) else .3)
    if L > 7 and r.random() < .7 and st != 'vault' and not up: siamese(k, .28 if r.random() < .5 else L-.28)
    if i == 108: w_, h_ = 30., 5.2; u = 63.2; fascia(k, u-w_/2, u+w_/2, H+2.6, H+2.6+h_, .02, .25, 3.4, 'panelw', it=k.pick('shop', ('fascia_gisen',)))
    m = k.mesh(); [m.join(x.mesh()) for x in SUB]
    return m, k.lights, k.z+k.lo
if __name__ == '__main__':
    t0 = time.time(); ids = [int(x) for x in sys.argv[1:]] or sorted([int(k) for k in TAB if k[0] != '_'], key=lambda i: ALL[i]['s'])+sorted(EXTRA); n = {}; tot = 0
    for i in ids:
        try: c = build(i).count(); n[i] = sum(c.values()); tot += n[i]
        except Exception as e:
            import traceback; print('FAILED', i, spec(i)['s']); traceback.print_exc()
    print(len(n), 'fronts', tot, 'triangles', round(time.time()-t0, 1), 's; largest', sorted(((v, k, spec(k)['s'], round(ALL[k]['len'])) for k, v in n.items()), reverse=True)[:14]); json.dump(n, open(FD+'/count.json', 'w')) if len(sys.argv) < 2 else None
