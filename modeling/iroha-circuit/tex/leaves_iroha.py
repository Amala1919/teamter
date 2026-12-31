"""Cut-out sheets of the mountain course: `autumn` (branches) and `undergrowth` (things that stand or lie on the ground).  python3 leaves_iroha.py [autumn] [undergrowth]"""
import env, sys, os, json
from leaves import *
from leaves import _poly, _strokes
from tx import OUT, srgb
import foliage as fo
N = 508; CELL = 512; PX = 2048
soft = lambda c, k=.86, m=.14: (c*(1-m)+c.mean(1, keepdims=True)*m*np.array([1.2, 1., .75]))*k
P = {k: soft(v) for k, v in fo.PAL.items()}
def ink(sh, S, up=3):
    """many thin strokes at once: S = [(points, w0, w1, colour)], painted in order"""
    im = Image.new('RGBA', (sh.w*up, sh.h*up), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u8 = lambda c: tuple(int(x) for x in np.clip(srgb(np.asarray(c, f4))*255+.5, 0, 255))
    for p, w0, w1, c in S:
        c = u8(c)+(255,); m = len(p)-1
        for i in range(m): w = (w0+(w1-w0)*i/m)*up; d.line([p[i][0]*up, p[i][1]*up, p[i+1][0]*up, p[i+1][1]*up], fill=c, width=max(int(round(w)), 1))
    a = np.asarray(im, f4)/255; al = a[..., 3:]; r = lambda x: x.reshape(sh.h, up, sh.w, up, -1).mean((1, 3)); A_ = r(al); C = r(lin(a[..., :3])*al)/np.maximum(A_, 1e-4); sh.over(sh.w/2, sh.h/2, C, A_[..., 0])
def dome(n, lib, pal, seed, size, count, stems=9, bark=(.07, .05, .035), low=.30, spot=.2):
    """bush seen from the side: stems from the bottom centre, leaves in clumps, darker inside and below"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); T = [curve(n*.5+r.normal(0, n*.03), n*.985, r.uniform(-.95, .95), n*r.uniform(.55, .85), r.uniform(-.4, .4), r, 12)[0] for _ in range(stems)]; E = []
    for q in T:
        for j in range(3, 12): s = r.choice([-1, 1]); E.append(curve(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+s*r.uniform(.4, 1.1), n*r.uniform(.10, .24), 0, r, 5)[0])
    E = [q for q in E if 4 < q[-1][0] < n-4 and q[-1][1] > 4]; ink(sh, [(q, n*.008, n*.003, bark) for q in T]+[(q, n*.004, n*.002, bark) for q in E]); C = np.array([q[-1] for q in E]+[q[3] for q in E]); m = size*.6
    for i in range(count):
        t = i/count; c = C[r.integers(len(C))]+r.normal(0, n*.035, 2)
        if m < c[0] < n-m and m < c[1] < n-m*.7: stamp(sh, lib, pal, c[0], c[1], size*r.uniform(.65, 1.1), r.uniform(-2., 2.), r, r.uniform(.45, 1), (low+(1-low)*t)*(1-.35*c[1]/n+.1), spot)
    return sh
def needles(n, seed, pal, tuft, l, subs, bark, green=False):
    """larch: golden tufts on thin twigs; cedar: thick green sprays that hang a little"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); m, _ = curve(n*.5, n*.985, r.uniform(-.1, .1), n*.86, r.uniform(-.35, .35), r); T = [(m, n*.011, n*.004)]
    for k in range(subs): i = 1+int((k+.5)/subs*11.5); s = 1 if k % 2 else -1; q, _ = curve(*m[i], s*r.uniform(.8, 1.15), n*r.uniform(.34, .48)*(1.15-.6*i/13), s*r.uniform(-.2, .6), r, 10); T.append((q, n*.006, n*.0025)); T += [(curve(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+z*r.uniform(.5, .9), n*r.uniform(.10, .19), 0, r, 6)[0], n*.004, n*.0018) for j in range(2, 10, 2) for z in (-1, 1)]
    for layer in range(3):
        S_ = []
        for q, w0, w1 in T:
            cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
            for g in np.arange(n*.02, cum[-1], tuft):
                x, y = np.interp(g, cum, q[:, 0]), np.interp(g, cum, q[:, 1]); i = min(np.searchsorted(cum, g), len(q)-1); d = q[i]-q[i-1]; a0 = np.arctan2(d[0], -d[1]); c = pal[r.integers(len(pal))]*r.uniform(.7, 1.15)*(.45, .75, 1.05)[layer]
                for _ in range(6 if green else 5): a = a0+(r.uniform(-1.25, 1.25) if green else r.uniform(-2.6, 2.6)); L = l*r.uniform(.6, 1.1); b = r.uniform(-.25, .25); S_.append(([(x, y), (x+np.sin(a)*L*.55, y-np.cos(a)*L*.55), (x+np.sin(a+b)*L, y-np.cos(a+b)*L)], n*.0042 if green else n*.0034, n*.002, c*r.uniform(.8, 1.2)))
        r.shuffle(S_); S_ = [s for s in S_ if all(3 < v < n-3 for p in s[0] for v in p)]; ink(sh, S_)
        if layer == 0: ink(sh, [(q, w0, w1, bark) for q, w0, w1 in T])
    return sh
def bare(n, seed, bark, left=None):
    r = np.random.default_rng(seed); sh = Sheet(n, n); S_ = []; tips = []
    def go(x, y, a, L, w, lev):
        q, e = curve(x, y, a, L, r.uniform(-.45, .45), r, 9); S_.append((q, w, w*.45, np.array(bark)*r.uniform(.8, 1.25)))
        if lev == 0: tips.append(q[-1]); return
        k = (0, 5, 7, 9)[lev]
        for i in range(k): j = 1+int((i+r.random())/k*8); s = 1 if i % 2 else -1; go(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+s*r.uniform(.45, .95), L*r.uniform(.36, .54)*(1.2-.05*j), max(w*(.62-.03*j), n*.0021), lev-1)
    go(n*.5, n*.985, r.uniform(-.08, .08), n*.72, n*.014, 3); S_[:] = [s for s in S_ if all(2 < v < n-2 for p in s[0] for v in p)]; ink(sh, S_)
    if left: 
        lib, pal, size, c = left
        for _ in range(c): q = tips[r.integers(len(tips))]; stamp(sh, lib, pal, q[0], q[1], size*r.uniform(.6, 1), r.uniform(1.8, 4.4), r, r.uniform(.3, .8)) if size < q[0] < n-size and size < q[1] < n-size else None
    return sh
def fern(n, seed, pal, count, spread=1.15):
    """dried bracken / fern: fronds from the bottom centre"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); F = []
    for k in range(count): F.append((r.uniform(-spread, spread), n*r.uniform(.55, .95), r.uniform(.4, 1.3)))
    F.sort(key=lambda f: -abs(f[0]))
    for k, (a, L, b) in enumerate(F):
        q, _ = curve(n*.5+r.normal(0, n*.02), n*.985, a*.45, L, np.sign(a)*b*min(abs(a), 1), r, 22); c = pal[r.integers(len(pal))]*(.55+.55*k/count); S_ = [(q, n*.0055, n*.002, c*.7)]
        for i in range(5, 23):
            j = min(i, 22); t = (i-5)/17; d = q[j]-q[j-1]; a0 = np.arctan2(d[0], -d[1]); l = n*.17*np.sin(np.pi*min(t*.82+.20, 1))**.8*r.uniform(.8, 1.1)
            for s in (-1, 1):
                e = curve(*q[j], a0+s*r.uniform(.95, 1.25), l, -s*.35+r.normal(0, .15), r, 8)[0]; S_.append((e, n*.0035, n*.0015, c*.85))
                for u in np.linspace(.6, 7.9, 15): k0 = int(u); f_ = u-k0; o_ = e[k0]*(1-f_)+e[k0+1]*f_; de = e[k0+1]-e[k0]; ae = np.arctan2(de[0], -de[1]); m = (l*.155*(1.06-u/8)**.8+n*.004)*r.uniform(.8, 1.15); S_ += [([o_, (o_[0]+np.sin(ae+z)*m*.55, o_[1]-np.cos(ae+z)*m*.55), (o_[0]+np.sin(ae+z*.72)*m, o_[1]-np.cos(ae+z*.72)*m)], n*.0052, n*.0014, c*r.uniform(.72, 1.3)) for z in (-1.15, 1.15)]
        ink(sh, [s for s in S_ if all(2 < v < n-2 for p in s[0] for v in p)])
    return sh
def lance(q, r, edge=True):
    """bamboo-grass blade: returns alpha, veins, pale dry edge"""
    t = np.linspace(0, 1, 60); w = r.uniform(.105, .125); prof = np.sin(np.pi*np.clip(t, 0, 1)**.62)**.75; y = .05+.92*t; sk = r.uniform(-.05, .05)*np.sin(np.pi*t); a = [(.5+k+w*p, yy) for k, p, yy in zip(sk, prof, y)]+[(.5+k-w*p, yy) for k, p, yy in zip(sk[::-1], prof[::-1], y[::-1])]; b = _poly(a, q); v = _strokes([([(.5+k, yy) for k, yy in zip(sk, y)], .012, 1)]+[([(.5+k+w*p*s, yy) for k, p, yy in zip(sk, prof, y)], .003, .5) for s in (-.6, -.3, .3, .6)], q); d = nd.distance_transform_edt(b > .5)/q; e = 1-np.clip((d-.012-.012*nd.gaussian_filter(r.standard_normal((q, q)), 6)*12)/.010, 0, 1); return b, v, e*b
def blade(sh, L_, x, y, l, a, r, green, tilt, dark):
    al, v, e = L_[r.integers(len(L_))]; q = al.shape[0]; n = int(l*1.5)+4; s = q/l; yy, xx = (np.mgrid[0:n, 0:n]-(n-1)/2)*s; c, d = np.cos(a), np.sin(a); X = (xx*c+yy*d)/tilt+q/2; Y = -xx*d+yy*c+q/2; f = lambda m: nd.map_coordinates(nd.gaussian_filter(m, max(s/2.4, .01)), [Y, X], order=1, cval=0.); A_, V, E = f(al), f(v), f(e); u = (X-q/2)/q; base = green*(1+r.normal(0, .12)); col = base*(1+2.6*np.sign(u)*np.minimum(np.abs(u)*6, .12)*r.choice([-1, 1]))[..., None]; col = col*(1-.35*V[..., None])+np.array([.30, .29, .14])*.35*V[..., None]; E = np.clip(E*r.uniform(.7, 1.2), 0, 1)[..., None]; col = col*(1-E)+np.array([.46, .40, .27])*r.uniform(.8, 1.1)*E; sh.over(x+np.sin(a)*l*.45, y-np.cos(a)*l*.45, (col*dark).astype(f4), A_)
def sasa(n, seed, count):
    r = np.random.default_rng(seed); sh = Sheet(n, n); L_ = [lance(200, r) for _ in range(6)]; G = np.array([[.050, .085, .030], [.066, .100, .034], [.040, .070, .028], [.085, .105, .040]]); st = []; tip = []
    for k in range(count): q, a = curve(n*.5+r.normal(0, n*.13), n*.985, r.uniform(-.35, .35), n*r.uniform(.28, .78), r.uniform(-.5, .5), r, 10); st.append((q, n*.006, n*.004, np.array([.10, .105, .045])*r.uniform(.6, 1.))); tip.append((q[-1], a, k))
    ink(sh, st); tip.sort(key=lambda t: t[0][1]*1.0+r.normal(0, n*.05))
    for i, (p, a, k) in enumerate(tip):
        for j in range(r.integers(4, 7)):
            l = n*r.uniform(.21, .32); b = a+(j-2.2)*r.uniform(.45, .62)+r.normal(0, .15); e = p+np.array([np.sin(b), -np.cos(b)])*l*1.02
            if all(6 < v < n-6 for v in e) and l*.13 < p[0] < n-l*.13: blade(sh, L_, p[0], p[1], l, b, r, G[r.integers(4)], r.uniform(.55, 1), .45+.6*i/len(tip))
    return sh
def grass(n, seed, count, pal, h=(.35, .9), arch=1.2, w=.006, base=.10, plumes=0):
    """tuft of blades from the bottom centre; plumes = seed heads of pampas grass"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); S_ = []; 
    for k in range(count): a = r.normal(0, .30); q, _ = curve(n*.5+r.normal(0, n*base*.5), n*.99, a, n*r.uniform(*h), np.sign(a+r.normal(0, .1))*r.uniform(.1, arch), r, 14); S_.append((q, n*w*r.uniform(.7, 1.2), n*w*.25, pal[r.integers(len(pal))]*r.uniform(.55, 1.15)*(.55+.55*k/count)))
    ink(sh, [s for s in S_ if all(2 < p[0] < n-2 and p[1] > 2 for p in s[0])])
    for k in range(plumes):
        a = r.normal(0, .22); q, e = curve(n*.5+r.normal(0, n*.04), n*.985, a, n*r.uniform(.60, .74), a*.6, r, 12); ink(sh, [(q, n*.0045, n*.003, np.array([.30, .23, .12])*r.uniform(.8, 1.1))]); c = np.array([.60, .53, .42])*r.uniform(.8, 1.1); side = np.sign(a) or 1; H = []; hang = r.uniform(.5, 1.3)*side
        for f in range(13):
            f0 = f/13; b = e+side*(.10+.30*f0)+r.normal(0, .20)+(r.random() < .35)*-side*.35; x, y = q[-1]-(q[-1]-q[-3])*(1-f0)*.9; g, _ = curve(x, y, b, n*r.uniform(.15, .24)*(1-.25*f0), hang*r.uniform(.6, 1.1), r, 10); H.append((g, n*.0022, n*.0012, c*.75))
            for u in range(1, 11):
                for z in range(7): d = g[u]-g[u-1]; ag = np.arctan2(d[0], -d[1])+r.normal(0, .55); m = n*r.uniform(.010, .021); o = g[u]-d*r.random(); H.append(([o, (o[0]+np.sin(ag)*m, o[1]-np.cos(ag)*m)], n*.0020, n*.0012, c*r.uniform(.75, 1.35)))
        ink(sh, [s for s in H if all(2 < v < n-2 for p in s[0] for v in p)])
    return sh
def lay(n, L, seed, size, count, clump):
    r = np.random.default_rng(seed); sh = Sheet(n, n); C = r.uniform(.18, .82, (7, 2)); G = [('beech', P['beech_gold']*.85, 1., 3), ('beech', P['dead']*1.1, 1., 3), ('oak', P['oak_rust']*.95, 1.45, 1.5), ('oak', P['dead'], 1.4, 1), ('maple', P['maple_red']*.9, .95, 1.6), ('maple', P['maple_orange']*.85, .95, 1.2), ('birch', P['birch_yellow']*.8, .75, .8)]; w = np.array([g[3] for g in G]); w /= w.sum()
    for i in range(count):
        p = C[r.integers(7)]+r.normal(0, .16, 2) if r.random() < clump else r.uniform(.07, .93, 2)
        if (np.abs(p-.5) < .43).all(): k, pal, q, _ = G[r.choice(7, p=w)]; stamp(sh, L[k], pal, p[0]*n, p[1]*n, size*q*r.uniform(.7, 1.1), r.uniform(0, 6.3), r, r.uniform(.45, 1), .70+.30*i/count, .4)
    return sh
def autumn():
    L = fo.lib(150, 7); n = N; b = (.085, .070, .058); dk = (.060, .046, .036); J = []; sz = .080
    def tree(k, lib, pal, s, seed, bark, a=(2, 11), bb=(3, 13), spread=1.): J.append((k, branch(n, L[lib], P[pal], seed, n*s, a[0], a[1], 'alt', bark, 0, spread), 1.1, 1.1, 'spray')); J.append((k+'_b', branch(n, L[lib], P[pal], seed+50, n*s, bb[0], bb[1], 'alt', bark, 0, spread*1.1), 1.3, 1.3, 'spray'))
    tree('maple_red', 'maple', 'maple_red', .078, 1, dk); tree('maple_orange', 'maple', 'maple_orange', .078, 2, dk); tree('beech_gold', 'beech', 'beech_gold', .076, 3, (.15, .14, .13)); tree('oak_rust', 'oak', 'oak_rust', .110, 4, b, (2, 9), (3, 11)); tree('birch_yellow', 'birch', 'birch_yellow', .060, 5, dk, (2, 12), (3, 14))
    for k, s, q in (('larch_gold', 6, 12), ('larch_gold_b', 56, 16)): J.append((k, needles(n, s, P['larch_gold'], n*.024, n*.030, q, dk), 1.1, 1.1, 'spray'))
    G = np.array([[.030, .052, .022], [.040, .066, .026], [.024, .042, .020], [.056, .074, .028]])
    for k, s, q in (('cedar_green', 7, 13), ('cedar_green_b', 57, 17)): J.append((k, needles(n, s, G, n*.0105, n*.036, q, (.085, .050, .032), True), 1.1, 1.1, 'spray'))
    J.append(('bare_twigs', bare(n, 8, (.150, .138, .126)), 1.3, 1.3, 'spray')); J.append(('bare_twigs_b', bare(n, 58, (.110, .090, .075), (L['beech'], P['dead'], n*.07, 34)), 1.3, 1.3, 'spray')); return J
def undergrowth():
    L = fo.lib(150, 8); n = N;  fb = np.array([[.21, .115, .050], [.27, .155, .066], [.17, .085, .038], [.24, .17, .075]]); gr = np.array([[.30, .235, .125], [.24, .175, .085], [.36, .29, .165], [.17, .155, .060], [.12, .135, .045]]); su = np.array([[.27, .215, .105], [.20, .185, .070], [.33, .26, .14], [.135, .145, .050]])
    return [('bush_red', dome(n, L['small'], P['bush_red'], 1, n*.070, 1150), 1.1, 1.1, 'bush'), ('bush_red_b', dome(n, L['maple'], np.concatenate([P['bush_red'], P['maple_orange']]), 2, n*.075, 900), 1.1, 1.1, 'bush'), ('bush_yellow', dome(n, L['birch'], P['bush_yellow'], 3, n*.066, 1100), 1.1, 1.1, 'bush'), ('bush_yellow_b', dome(n, L['small'], np.concatenate([P['bush_yellow'], P['larch_gold']]), 4, n*.075, 640, 12), 1.1, 1.1, 'bush'),
        ('fern_brown', fern(n, 5, fb, 9), .8, .8, 'plant'), ('fern_brown_b', fern(n, 6, np.concatenate([fb, [[.16, .17, .05]]]), 12, 1.4), .8, .8, 'plant'), ('kumazasa', sasa(n, 7, 15), .9, .9, 'plant'), ('kumazasa_b', sasa(n, 8, 26), .9, .9, 'plant'), ('susuki', grass(n, 9, 110, su, (.45, .85), 1.7, .0060, .10, 6), 1.8, 1.8, 'plant'), ('susuki_b', grass(n, 10, 80, su, (.4, .8), 1.9, .0060, .08, 3), 1.7, 1.7, 'plant'),
        ('grass_tuft', grass(n, 11, 260, gr, (.3, .88), 1.6, .0062, .20), .5, .5, 'plant'), ('grass_tuft_b', grass(n, 12, 170, gr, (.3, .7), 2.4, .0068, .28), .5, .5, 'plant'), ('litter_cards', lay(n, L, 13, n*.090, 210, .45), .85, .85, 'litter'), ('litter_cards_b', lay(n, L, 14, n*.090, 70, .25), .85, .85, 'litter'), ('litter_maple', carpet(n, n, L['maple'], np.concatenate([P['maple_red'], P['maple_orange']]), 15, n*.088, 120, .4), .8, .8, 'litter'), ('stems', bare(n, 16, (.10, .080, .060)), .9, .9, 'plant')]
def write(name, IT):
    at = Sheet(PX, PX); J = {}
    for i, (k, sh, w, h, kind) in enumerate(IT): x, y = (i % 4)*CELL+2, i//4*CELL+2; at.c[y:y+N, x:x+N] = sh.c; at.a[y:y+N, x:x+N] = sh.a; J[k] = dict(uv=[round(x/PX, 6), round(1-(y+N)/PX, 6), round((x+N)/PX, 6), round(1-y/PX, 6)], w=w, h=h, kind=kind, grows='any' if kind == 'litter' else 'up from the bottom centre', cover=round(float((sh.a > .5).mean()), 2), color=[round(float(v), 3) for v in (sh.c*sh.a[..., None]).sum((0, 1))/max(sh.a.sum(), 1)])
    for i, (k, *_) in enumerate(IT):          # thin twigs: a faint rim below the cut keeps them from vanishing in the smaller mip levels
        if k.startswith(('bare_twigs', 'stems')): x, y = (i % 4)*CELL+2, i//4*CELL+2; q = at.a[y:y+N, x:x+N]; at.a[y:y+N, x:x+N] = np.maximum(q, .25*(nd.distance_transform_edt(q <= .45) <= 3))
    solid = at.a > .35; i = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); col = at.c[i[0], i[1]]; w = np.clip(nd.distance_transform_edt(~solid)/10, 0, 1)[..., None]; mean = nd.uniform_filter(col, (48, 48, 0)); col = col*(1-w)+mean*w; rgb = np.clip(srgb(col)*255+.5, 0, 255).astype(int); far = w[..., 0] >= 1; rgb[far] = rgb[far]//12*12; rgb = np.clip((rgb+2)//4*4, 0, 255).astype(np.uint8); al = np.clip(at.a*255+.5, 0, 255).astype(np.uint8); al[al < 6] = 0; al[al > 250] = 255
    Image.fromarray(np.dstack([rgb, al])).save(f'{OUT}/{name}.png', optimize=True); f = OUT+'/leaves.json'; D = json.load(open(f)); D[name] = dict(file=name+'.png', px=[PX, PX], alpha_cut=.45, items=J); json.dump(D, open(f+'.tmp', 'w'), indent=1); os.replace(f+'.tmp', f); print(name, os.path.getsize(f'{OUT}/{name}.png')//1024, 'KB', {k: v['cover'] for k, v in J.items()}, flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['autumn', 'undergrowth']: write(n, globals()[n]())
