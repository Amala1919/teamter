"""props/spray.png: sparse twigs with single leaves in their real size (0.5 to 0.6 m a card) and fern fronds; entry `spray` in sheets.json (cut-out, with alpha). python3 sheet_spray.py [picture.png]"""
from kit import *; T_ = os.path.join(HERE, '..', 'tex'); sys.path.insert(0, T_); import leaves_iroha as I
from leaves_iroha import P, fo, ink, curve, stamp, twig, Sheet, nd, srgb, Image, f4
n = 508; CELL = 512; PX = 2048
def spray(lib, pal, seed, size, bark, pairs=7, side=6, opp=True, hang=.0, keep=1., bend=.4):
    """one flat twig from the bottom centre: side twigs left and right, leaves on them with air between; few leaves lie on each other"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); m, _ = curve(n*.5, n*.99, r.uniform(-.06, .06), n*.80, r.uniform(-bend, bend), r, 16); T = [(m, n*.0105, n*.0035)]; L = []
    for k in range(side):
        i = 1+int((k+.4)/side*13); s = 1 if k % 2 else -1; q, _ = curve(*m[i], np.arctan2(*(m[i]-m[i-1])*[1, -1])+s*r.uniform(.72, 1.18), n*r.uniform(.42, .56)*(1.12-.55*i/16), -s*r.uniform(.0, .5), r, 9); T.append((q, n*.006, n*.0025))
        for j, z in ((int(r.integers(2, 4)), s), (int(r.integers(4, 7)), -s)): T.append((curve(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+z*r.uniform(.6, .9), n*r.uniform(.15, .24), 0, r, 6)[0], n*.004, n*.002))
    for q, w0, w1 in T:
        cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); st = size*(.82 if opp else .50)
        for j, l in enumerate(np.arange(cum[-1]*(.30 if w0 > n*.01 else .22), cum[-1]*.985, st)):
            x, y = np.interp(l, cum, q[:, 0]), np.interp(l, cum, q[:, 1]); i = min(np.searchsorted(cum, l), len(q)-1); d = q[i]-q[i-1]; a = np.arctan2(d[0], -d[1])
            for z in ((-1, 1) if opp else ((-1, 1)[j % 2],)):
                if r.random() < keep: L.append((x, y, a+z*r.uniform(.65, 1.25), size*r.uniform(.72, 1.08)))
        d = q[-1]-q[-2]; L.append((*q[-1], np.arctan2(d[0], -d[1])+r.normal(0, .2), size*r.uniform(.8, 1.1)))
    fit = lambda q: all(4 < v < n-4 for v in (q[0]+np.sin(q[2])*q[3], q[1]-np.cos(q[2])*q[3])) and size*.5 < q[0]+np.sin(q[2])*q[3]*.5 < n-size*.5 and q[1]-np.cos(q[2])*q[3]*.5 > size*.5
    L = [q for q in L if fit(q)]; r.shuffle(L); h = len(L)//3
    for x, y, a, s in L[:h]: stamp(sh, lib, pal, x+np.sin(a)*s*.52, y-np.cos(a)*s*.52, s, a, r, r.uniform(.5, 1), .72, .3)
    for q, w0, w1 in T: twig(sh, q, w0, w1, bark)
    for x, y, a, s in L[h:]: stamp(sh, lib, pal, x+np.sin(a)*s*.52, y-np.cos(a)*s*.52, s, a, r, r.uniform(.55, 1), r.uniform(.9, 1.05), .3)
    return sh
def bough(lib, pal, seed, size, bark, count, opp=True):
    """a forked branch end of 1.1 m with small twigs in groups, leaves in their real size, air between the groups"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); m, _ = curve(n*.5, n*.99, r.uniform(-.06, .06), n*.74, r.uniform(-.3, .3), r, 16); T = [(m, n*.011, n*.004)]; E = [m[10:]]
    for k in range(8):
        i = 1+int((k+.4)/8*14); s = 1 if k % 2 else -1; q, _ = curve(*m[i], np.arctan2(*(m[i]-m[i-1])*[1, -1])+s*r.uniform(.70, 1.2), n*r.uniform(.40, .54)*(1.1-.5*i/16), -s*r.uniform(.0, .5), r, 9); T.append((q, n*.006, n*.0025)); E.append(q[5:])
        for j in (2, 4, 6): z = (1 if j % 4 else -1)*s; e = curve(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+z*r.uniform(.6, 1.), n*r.uniform(.12, .20), 0, r, 6)[0]; T.append((e, n*.0035, n*.0015)); E.append(e[2:])
    L = []
    for i in range(count): e = E[r.integers(len(E))]; j = r.integers(1, len(e)); d = e[j]-e[j-1]; a = np.arctan2(d[0], -d[1])+r.normal(0, .95); x, y = e[j-1]+d*r.random(); L.append((x+r.normal(0, size*.25), y+r.normal(0, size*.25), a, size*r.uniform(.7, 1.1)))
    L = [q for q in L if all(size*.6 < v < n-size*.6 for v in (q[0]+np.sin(q[2])*q[3]*.5, q[1]-np.cos(q[2])*q[3]*.5))]; h = len(L)//2
    for x, y, a, s in L[:h]: stamp(sh, lib, pal, x+np.sin(a)*s*.5, y-np.cos(a)*s*.5, s, a, r, r.uniform(.4, 1), .62, .3)
    for q, w0, w1 in T: twig(sh, q, w0, w1, bark)
    for x, y, a, s in L[h:]: stamp(sh, lib, pal, x+np.sin(a)*s*.5, y-np.cos(a)*s*.5, s, a, r, r.uniform(.5, 1), r.uniform(.85, 1.05), .3)
    return sh
def frond(seed, pal, sh=None, x0=0, w=254):
    """one fern leaf, stalk at the bottom, tip at the top; w px wide"""
    r = np.random.default_rng(seed); sh = sh or Sheet(n, n); cx = x0+w/2; q, _ = curve(cx, n*.995, r.uniform(-.03, .03), n*.965, r.uniform(-.10, .10), r, 30); q[:, 0] = cx+(q[:, 0]-cx)*.7; S_ = [(q, n*.012, n*.003, pal[0]*.55)]; M = 24
    for i in range(M):
        t = (i+.5)/M; k = .16+.83*t; j = min(int(k*30), 29); o = q[j]*(1-(k*30-j))+q[j+1]*(k*30-j); d = q[j+1]-q[j]; a0 = np.arctan2(d[0], -d[1]); l = w*.50*np.clip(np.sin(np.pi*(t**.8*.80+.20)), 0, 1)**1.05*r.uniform(.90, 1.02)+3; c = pal[r.integers(len(pal))]*r.uniform(.8, 1.15)
        for s in (-1, 1):
            e = curve(*o, a0+s*r.uniform(1.12, 1.30), l, -s*r.uniform(.15, .45), r, 8)[0]; S_.append((e, n*.0045, n*.002, c*.7))
            for u in np.linspace(.5, 7.95, 13): k0 = int(u); f = u-k0; o_ = e[k0]*(1-f)+e[k0+1]*f; de = e[k0+1]-e[k0]; ae = np.arctan2(de[0], -de[1]); m = (l*.17*(1.05-u/8)**.7+n*.005)*r.uniform(.85, 1.1); S_ += [([o_, (o_[0]+np.sin(ae+z)*m*.55, o_[1]-np.cos(ae+z)*m*.55), (o_[0]+np.sin(ae+z*.75)*m, o_[1]-np.cos(ae+z*.75)*m)], n*.0085, n*.003, c*r.uniform(.75, 1.25)) for z in (-1.1, 1.1)]
    ink(sh, [s for s in S_ if all(x0+2 < p[0] < x0+w-2 and 2 < p[1] < n+9 for p in s[0])]); return sh
def items():
    L = fo.lib(190, 7); dk = (.060, .046, .036); G = 1.3*np.array([[.030, .052, .022], [.040, .066, .026], [.024, .042, .020], [.056, .074, .028]]); fb = np.array([[.21, .115, .050], [.27, .155, .066], [.17, .085, .038], [.24, .17, .075]]); fg = np.array([[.13, .135, .045], [.18, .165, .055], [.10, .115, .040], [.21, .16, .065]]); J = []
    for k, lib, pal, s, bark, w, q in (('maple_red', 'maple', 'maple_red', .150, dk, .52, dict(side=8)), ('maple_orange', 'maple', 'maple_orange', .150, dk, .52, dict(side=8)), ('beech_gold', 'beech', 'beech_gold', .150, (.15, .14, .13), .52, dict(side=9, opp=False)), ('oak_rust', 'oak', 'oak_rust', .185, (.085, .070, .058), .60, dict(side=8, opp=False)), ('birch_yellow', 'birch', 'birch_yellow', .115, dk, .50, dict(side=10, opp=False))):
        J.append((k, spray(L[lib], P[pal], 11+len(J), n*s, bark, **q), w, w, 'spray')); J.append((k+'_x', bough(L[lib], P[pal], 60+len(J), n*s*w/1.1*1.06, bark, int(720*(.15/s)**1.4)), 1.1, 1.1, 'bough'))
    J.append(('larch_gold', I.needles(n, 6, P['larch_gold'], n*.050, n*.052, 9, dk), .60, .60, 'spray')); J.append(('larch_gold_x', I.needles(n, 58, P['larch_gold'], n*.034, n*.030, 13, dk), 1.1, 1.1, 'bough'))
    J.append(('cedar_green', I.needles(n, 71, G, n*.019, n*.050, 7, (.085, .050, .032), True), .60, .60, 'spray')); J.append(('cedar_green_x', I.needles(n, 59, G, n*.0135, n*.030, 11, (.085, .050, .032), True), 1.1, 1.1, 'bough'))
    for v, pal, s in (('brown', fb, 21), ('green', np.concatenate([fg, fb[:1]]), 23)): sh = frond(s, pal); J.append(('frond_'+v, frond(s+1, pal, sh, 254), .62, .62, 'frond'))
    return J
if __name__ == '__main__':
    IT = items(); at = Sheet(PX, PX); J = {}
    for i, (k, sh, w, h, kind) in enumerate(IT):
        x, y = (i % 4)*CELL+2, i//4*CELL+2; at.c[y:y+n, x:x+n] = sh.c; at.a[y:y+n, x:x+n] = sh.a; rec = lambda a, b, ww: dict(uv=[round((x+a)/PX, 6), round(1-(y+n)/PX, 6), round((x+b)/PX, 6), round(1-y/PX, 6)], w=ww, h=h, kind=kind, grows='up from the bottom centre', cover=round(float((sh.a[:, a:b] > .45).mean()), 2), color=[round(float(v), 3) for v in (sh.c[:, a:b]*sh.a[:, a:b, None]).sum((0, 1))/max(sh.a[:, a:b].sum(), 1)])
        if kind == 'frond': J[k] = rec(0, 254, w/2); J[k+'_b'] = rec(254, 508, w/2)
        else: J[k] = rec(0, n, w)
    solid = at.a > .35; i = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); col = at.c[i[0], i[1]]; w = np.clip(nd.distance_transform_edt(~solid)/10, 0, 1)[..., None]; col = col*(1-w)+nd.uniform_filter(col, (48, 48, 0))*w; rgb = np.clip(srgb(col)*255+.5, 0, 255).astype(int); rgb = np.clip((rgb+2)//4*4, 0, 255).astype(np.uint8); al = np.clip(at.a*255+.5, 0, 255).astype(np.uint8); al[al < 6] = 0; al[al > 250] = 255
    Image.fromarray(np.dstack([rgb, al])).save(PROPS+'/spray.png', optimize=True); f = PROPS+'/sheets.json'; D = json.load(open(f)) if os.path.exists(f) else {}; D['spray'] = dict(file='spray.png', px=[PX, PX], alpha_cut=.45, leaf=True, items=J); json.dump(D, open(f, 'w'), indent=1); print(os.path.getsize(PROPS+'/spray.png')//1024, 'KB', {k: (v['cover'], v['color']) for k, v in J.items()})
    if len(sys.argv) > 1: q = np.dstack([rgb]).astype(float); a = al[..., None]/255.; Image.fromarray((q*a+np.array([150, 170, 195])*(1-a)).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS).save(sys.argv[1])
