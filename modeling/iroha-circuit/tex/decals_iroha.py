"""Cut-out sheet `decals`: things that lie flat on the road or hang on walls. Alpha-tested, so soft things are broken up into grains.  python3 decals_iroha.py"""
import env, sys, os, json
from leaves import *
from leaves_iroha import N, CELL, PX, P, ink, Sheet
from tx import OUT, srgb, T, smooth
import foliage as fo
def field(w, h, seed): return T(1., h/w, 1024, seed)
def plate(w, h): return Sheet(w, h)
def put(sh, col, a): a = np.clip(a, 0, 1).astype(f4); col = np.broadcast_to(np.asarray(col, f4), (*a.shape, 3)); sh.c = col.copy(); sh.a = a
def noise(shape, size, seed, beta=.5): t = T(1., 1., 1024, seed); n = t.noise(size, .003, beta); return n[:shape[0], :shape[1]]
def seal(w, h, seed, n=1, cross=.0):
    """bitumen poured into cracks: shiny black bands with ragged edges, along x"""
    r = np.random.default_rng(seed); m = np.zeros((h, w), f4); yy = np.arange(h)[:, None]; x = np.arange(w); im = Image.new('L', (w*2, h*2)); d = ImageDraw.Draw(im); L = []
    for i in range(n):
        y = h*(i+.5)/n+r.normal(0, h*.04); p = [(0, y)]; a = 0
        for q in range(1, 90): a = a*.8+r.normal(0, .16); y = np.clip(y+a*w/90, h*.06, h*.94); p.append((q*w/89, y))
        L.append(p)
        for _ in range(int(cross*8)): j = r.integers(8, 80); s = r.choice([-1, 1]); c = [p[j]]; b = r.normal(0, .3); [c.append((c[-1][0]+r.normal(.3, .8)*w/90, c[-1][1]+s*w/110)) for _ in range(r.integers(8, 30))]; L.append(c)
    for p in L: d.line([(a*2, b*2) for a, b in p], fill=255, width=int(w*.021), joint='curve')
    a = np.asarray(im.resize((w, h), Image.BOX), f4)/255; a = nd.gaussian_filter(a, 1.6)+.10*noise((h, w), .02, seed); a = smooth(.36, .50, a); t = noise((h, w), .05, seed+1); sh = plate(w, h); put(sh, np.array([.016, .015, .015])*(1+.25*t[..., None]), a); return sh
def patch(w, h, seed):
    """newer rectangular repair with a sealed edge"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w]; n = noise((h, w), .10, seed); n2 = noise((h, w), .012, seed+3, .1); e = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y))+1.5*n; a = smooth(5, 7, e); col = np.array([.052, .050, .049])*(1+.10*n+.22*n2)[..., None]; col = np.where((e < 16)[..., None], np.array([.017, .016, .016])*(1+.2*n2[..., None]), col); sh = plate(w, h); put(sh, col, a); return sh
def grains(w, h, dens, col, seed, soft=.6):
    """soft mask -> grains, so that the alpha test shows it as thin rubber or dust"""
    n = np.random.default_rng(seed).random((h, w)).astype(f4); n = nd.gaussian_filter(n, .7); n = (n-n.min())/(n.max()-n.min()); n = np.argsort(np.argsort(n.ravel())).reshape(h, w)/n.size if False else n; q = np.quantile(n, np.linspace(0, 1, 257)); u = np.interp(n, q, np.linspace(0, 1, 257)); a = smooth(-.10, .10, dens-u); sh = plate(w, h); t = noise((h, w), .04, seed+1); put(sh, np.asarray(col)*(1+.15*t[..., None]), a*(dens > .02)); return sh
def skid(w, h, seed, k=2):
    y, x = np.mgrid[0:h, 0:w]/np.array([h, w])[:, None, None]; n = noise((h, w), .3, seed); lanes = [.25, .75] if k == 2 else [.5]; d = np.zeros((h, w)); [d.__iadd__(np.exp(-(np.abs(y-c-.02*np.sin(x*3+seed))/(.13 if k == 2 else .30))**6)*(1-.35*np.exp(-((y-c)/.05)**2))) for c in lanes]; fade = smooth(0, .25, x)*smooth(1.0, .55, x); return grains(w, h, d*fade*(.62+.10*n), (.014, .013, .013), seed)
def rail_paint(w, h, seed): pass
def words(text, w, h, seed, font='noto-sans-jp-900'):
    """worn white road paint, letters stretched along the road as painted in Japan"""
    import fonts as F; q = int(h*.98); im = Image.new('L', (w*2, w*2)); d = ImageDraw.Draw(im); n = len(text); s = w*2/1.05
    out = Image.new('L', (w*2, h*2)); hh = h*2/n
    for i, ch in enumerate(text): a = Image.new('L', (int(s*1.1), int(s*1.1))); F.text(ImageDraw.Draw(a), (s*.55, s*.55), ch, font, s*.95, 255, 'mm'); b = a.getbbox(); a = a.crop(b).resize((int(w*2*.94), int(hh*.86)), Image.LANCZOS); out.paste(a, (int(w*.06), int(hh*(i+.07))))
    a = np.asarray(out.resize((w, h), Image.BOX), f4)/255; m = noise((h, w), .012, seed, .1)+.9*noise((h, w), .15, seed+1); a = a*smooth(1.75, 1.45, m); sh = plate(w, h); put(sh, np.array([.56, .55, .52])*(1+.07*noise((h, w), .08, seed+2)[..., None]), a); return sh
def drift(w, h, seed, L):
    """leaves swept against the kerb: thick along the lower edge, thin above"""
    r = np.random.default_rng(seed); sh = plate(w, h); G = [('beech', P['beech_gold']*.8, 1., 3), ('beech', P['dead']*1.05, 1., 4), ('oak', P['oak_rust']*.9, 1.45, 2), ('oak', P['dead'], 1.4, 1.5), ('maple', P['maple_red']*.85, .95, 1.4), ('maple', P['maple_orange']*.8, .95, 1.), ('birch', P['birch_yellow']*.75, .75, .7)]; p = np.array([g[3] for g in G]); p /= p.sum(); s0 = w*.040; C = 620; X = r.uniform(.03, .97, C); Y = 1-np.abs(r.normal(0, .30, C))*(.55+.45*np.sin(X*9+seed)); o = np.argsort(Y)
    for i, j in enumerate(o):
        x, y = X[j]*w, min(Y[j], .96)*h-s0*.4
        if y < s0*.8 or not s0*.8 < x < w-s0*.8: continue
        k, pal, q, _ = G[r.choice(7, p=p)]; stamp(sh, L[k], pal, x, y, s0*q*r.uniform(.7, 1.15), r.uniform(0, 6.3), r, r.uniform(.4, 1), .55+.45*i/C, .4)
    return sh
def damp(w, h, seed):
    """seep on a wall or a wet run on the road (dark, broken edge)"""
    y, x = np.mgrid[0:h, 0:w]/np.array([h, w])[:, None, None]; n = noise((h, w), .25, seed, .8); d = np.exp(-(np.abs(x-.5-.05*n)/(.10+.24*y+.05*n))**4)*smooth(0, .08, y)*smooth(1.0, .75, y+.06*n); return grains(w, h, d*.95, (.030, .029, .027), seed)
def moss(w, h, seed):
    y, x = np.mgrid[0:h, 0:w]/np.array([h, w])[:, None, None]; n = noise((h, w), .16, seed, .5); f = noise((h, w), .02, seed+1, .2); q = np.hypot((x-.5)/.30, (y-.5)/.30); d = 1.35-q+.42*n-1.5*np.clip(q-1.25, 0, 1); a = smooth(.42, .58, d+.12*f); sh = plate(w, h); put(sh, (np.array([.045, .060, .016])*(1-smooth(-1, 1.5, f))[..., None]+np.array([.105, .120, .032])*smooth(-1, 1.5, f)[..., None])*(.85+.15*np.clip(d, 0, 1.2))[..., None], a); return sh
def main():
    L = fo.lib(150, 9); IT = []; W2 = 1020
    # (name, picture, metres w, h, kind); the long side runs along u
    rows = [[('seal_a', seal(W2, 124, 1, 1, .3), 4., .49), ('seal_b', seal(W2, 124, 2, 1, .0), 4., .49)], [('skid_double', skid(W2, 252, 3, 2), 7., 1.75), ('skid_single', skid(W2, 124, 4, 1), 5., .32)], [('drift_a', drift(W2, 252, 5, L), 2.2, .54), ('drift_b', drift(W2, 252, 6, L), 2.2, .54)], [('seal_net', seal(N, N, 7, 3, 1.2), 2., 2.), ('patch', patch(N, 340, 8), 1.6, 1.07), ('damp_run', damp(N, N, 9), 1.2, 1.2), ('moss_a', moss(N, N, 10), .8, .8)], [('paint_gensoku', words('減速', 340, 820, 11), 1.5, 3.6), ('paint_kyu', words('急', 340, 410, 12), 1.5, 1.8), ('moss_b', moss(N, N, 13), .8, .8), ('patch_b', patch(N, N, 14), 2.0, 2.0)]]
    at = Sheet(PX, PX); J = {}; y = 2
    for row in rows:
        x = 2; hm = 0
        for n, sh, w, h in row:
            assert x+sh.w <= PX and y+sh.h <= PX, (n, x, y); at.c[y:y+sh.h, x:x+sh.w] = sh.c; at.a[y:y+sh.h, x:x+sh.w] = sh.a; J[n] = dict(uv=[round(x/PX, 6), round(1-(y+sh.h)/PX, 6), round((x+sh.w)/PX, 6), round(1-y/PX, 6)], w=w, h=h, kind='decal', cover=round(float((sh.a > .45).mean()), 2), color=[round(float(v), 3) for v in (sh.c*sh.a[..., None]).sum((0, 1))/max(sh.a.sum(), 1)]); x += sh.w+4; hm = max(hm, sh.h)
        y += hm+4
    solid = at.a > .35; i = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); rgb = np.clip(srgb(at.c[i[0], i[1]])*255+.5, 0, 255).astype(int); far = nd.distance_transform_edt(~solid) > 12; rgb[far] = rgb[far]//16*16; rgb = np.clip((rgb+1)//3*3, 0, 255).astype(np.uint8); al = np.clip(at.a*255+.5, 0, 255).astype(np.uint8); al[al < 6] = 0; al[al > 250] = 255
    Image.fromarray(np.dstack([rgb, al])).save(OUT+'/decals.png', optimize=True); f = OUT+'/leaves.json'; D = json.load(open(f)); D['decals'] = dict(file='decals.png', px=[PX, PX], alpha_cut=.45, items=J); json.dump(D, open(f+'.tmp', 'w'), indent=1); os.replace(f+'.tmp', f); print('decals', os.path.getsize(OUT+'/decals.png')//1024, 'KB', y, {k: v['cover'] for k, v in J.items()})
if __name__ == '__main__': main()
