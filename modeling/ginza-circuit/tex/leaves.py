"""Cut-out foliage sheet: leaves.png (RGBA, colour bled outwards) and leaves.json. Late November colours."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
from tx import OUT, hexl, srgb, lin
f4 = np.float32; PX = 2048; rng = np.random.default_rng(11)
# ---- single leaves: alpha, vein map (0..1), shade; q px square, stalk at the bottom centre
def _poly(P, q, up=4): im = Image.new('L', (q*up, q*up)); ImageDraw.Draw(im).polygon([(x*q*up, (1-y)*q*up) for x, y in P], fill=255); return np.asarray(im.resize((q, q), Image.LANCZOS), f4)/255
def _strokes(L, q, up=4):
    im = Image.new('L', (q*up, q*up)); d = ImageDraw.Draw(im)
    for p, w, g in L: d.line([(x*q*up, (1-y)*q*up) for x, y in p], fill=int(255*g), width=max(int(w*q*up), 1), joint='curve')
    return np.asarray(im.resize((q, q), Image.LANCZOS), f4)/255
def ginkgo(q, r):
    a0, a1 = np.radians(r.uniform(18, 32)), np.radians(r.uniform(148, 162)); c = (.5, .24); n = 60; th = np.linspace(a0, a1, n); notch = r.uniform(.03, .20); rad = .66+.025*np.sin(th*17+r.uniform(0, 6))+.018*np.sin(th*31+r.uniform(0, 6))-notch*np.exp(-((th-np.pi/2-r.uniform(-.1, .1))/.045)**2); rad = rad*(1-.16*np.abs((th-np.pi/2)/1.2)**3)
    P = [(c[0]-.015, c[1]-.01)]+[(c[0]+.06*np.cos(a1)+(k*.6)*np.cos(a1)*.72, c[1]+(k*.6)*np.sin(a1)*.72-.05*np.sin(k*np.pi)) for k in np.linspace(.1, 1, 6)]
    P = [(c[0]+.012, c[1]-.01)]+[(c[0]+k*rad[0]*np.cos(a0), c[1]+k*rad[0]*np.sin(a0)+.035*np.sin(k*np.pi)) for k in np.linspace(.08, 1, 8)]+[(c[0]+rr*np.cos(t), c[1]+rr*np.sin(t)) for t, rr in zip(th, rad)]+[(c[0]+k*rad[-1]*np.cos(a1), c[1]+k*rad[-1]*np.sin(a1)+.035*np.sin(k*np.pi)) for k in np.linspace(1, .08, 8)]+[(c[0]-.012, c[1]-.01)]
    blade = _poly(P, q); bend = r.uniform(-.12, .12); stem = _strokes([([(c[0]+bend*(1-t)**2, t*(c[1]+.01)) for t in np.linspace(0, 1, 9)], .020, 1)], q); v = _strokes([([(c[0], c[1]), (c[0]+.68*np.cos(t), c[1]+.68*np.sin(t))], .004, r.uniform(.4, 1)) for t in np.linspace(a0+.05, a1-.05, 42)], q); return np.maximum(blade, stem), v, stem*(1-blade)
def oval(q, r, w=.30, tip=.16, teeth=16, nv=8, heart=0., skew=.02):
    t = np.linspace(0, 1, 70); y0, y1 = .16, .97; prof = np.sin(np.pi*t**(.72))**.9*(1-tip*t**5); prof = prof+heart*np.exp(-((t-.08)/.09)**2); saw = 1+.05*((t*teeth) % 1)*(t > .08); y = y0+(y1-y0)*t-heart*.25*np.exp(-(t/.07)**2); xs = .5+skew*np.sin(np.pi*t); P = [(x+w*p*s, yy) for x, p, s, yy in zip(xs, prof, saw, y)]+[(x-w*p*s, yy) for x, p, s, yy in zip(xs[::-1], prof[::-1], saw[::-1], y[::-1])]
    b = _poly(P, q); stem = _strokes([([(.5, 0), (.5, y0+.03)], .020, 1)], q); L = [([(x, yy) for x, yy in zip(xs, y)], .013, 1)]
    for k in range(nv): u = .08+.80*k/nv; yy = y0+(y1-y0)*u; L += [([(.5+skew*np.sin(np.pi*u), yy), (.5+s*w*.55, yy+.07), (.5+s*w*.98, yy+.16)], .006, .8) for s in (-1, 1)]
    return np.maximum(b, stem), _strokes(L, q), stem*(1-b)
def ivy(q, r):
    A = np.radians([-62, -38, -8, 12, 30, 52, 72, 90]); R = np.array([.26, .30, .47, .30, .30, .44, .34, .62]); th = np.concatenate([A, np.pi-A[::-1][1:]]); rr = np.concatenate([R, R[::-1][1:]]); t2 = np.linspace(th[0], th[-1], 120); rr = np.interp(t2, th, rr); rr = nd.gaussian_filter1d(rr, 1.6)*(1+.02*np.sin(t2*9+r.uniform(0, 6))); c = (.5, .36); P = [(c[0]+a*np.cos(t), c[1]+a*np.sin(t)) for a, t in zip(rr, t2)]+[(c[0], c[1]-.10)]; b = _poly(P, q); stem = _strokes([([(.5, 0), (.5, .3)], .018, 1)], q); return np.maximum(b, stem), _strokes([([(.5, .28), (c[0]+.9*a*np.cos(t), c[1]+.9*a*np.sin(t))], .010, 1) for a, t in ((.62, np.pi/2), (.44, .95), (.44, np.pi-.95), (.45, -.1), (.45, np.pi+.1))], q), stem*(1-b)
class Sheet:
    def __init__(s, w, h): s.w, s.h = w, h; s.c = np.zeros((h, w, 3), f4); s.a = np.zeros((h, w), f4)
    def shadow(s, x, y, al, k=.42, p=4):
        """a leaf darkens what lies close behind it"""
        a = nd.gaussian_filter(np.pad(al, p), 1.6)*k; H, W = a.shape; X, Y = int(round(x-W/2))+1, int(round(y-H/2))+3; X0, Y0, X1, Y1 = max(X, 0), max(Y, 0), min(X+W, s.w), min(Y+H, s.h)
        if X1 > X0 and Y1 > Y0: s.c[Y0:Y1, X0:X1] *= 1-a[Y0-Y:Y1-Y, X0-X:X1-X, None]
    def over(s, x, y, col, al):
        if max(al.shape) < 150: s.shadow(x, y, al)
        H, W = al.shape; x, y = int(round(x-W/2)), int(round(y-H/2)); X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x+W, s.w), min(y+H, s.h)
        if X1 <= X0 or Y1 <= Y0: return
        q = np.s_[Y0-y:Y1-y, X0-x:X1-x]; a = al[q][..., None]; o = np.s_[Y0:Y1, X0:X1]; s.c[o] = s.c[o]*(1-a)+col[q]*a; s.a[o] = 1-(1-s.a[o])*(1-a[..., 0])
def stamp(sh, lib, pal, x, y, size, rot, r, tilt=1., dark=1., spot=.25):
    """one leaf: size = length in px, rot = direction it points to (radians, 0 = up), tilt = foreshortening across"""
    al, v, st = lib[r.integers(len(lib))]; q = al.shape[0]; n = max(int(size*1.5)+2, 6); s = q/size; yy, xx = (np.mgrid[0:n, 0:n]-(n-1)/2)*s; c, d = np.cos(rot), np.sin(rot); X = (xx*c+yy*d)/max(tilt, .2)+q/2; Y = -xx*d+yy*c+q/2; ls = max(s/2.2, 0)
    al, v, st = [nd.gaussian_filter(m, ls) if ls > .5 else m for m in (al, v, st)]; f = lambda m: nd.map_coordinates(m, [Y, X], order=1, cval=0.); A, VV, S = f(al), f(v), f(st); base = pal[r.integers(len(pal))]*(1+r.normal(0, .09)); g = r.uniform(-.5, .5); u, w = (X-q/2)/q, (Y-q/2)/q; shade = 1+g*u*.7+.10*w; col = base[None, None]*shade[..., None]; k = r.random(); edge = np.clip(np.hypot(u, w)*2.2-.55, 0, 1)*spot*k*2; col = col*(1-edge[..., None])+np.array([.16, .075, .02])*edge[..., None]; col = col*(1+.28*VV[..., None]*(.6 if base.mean() > .08 else 1.4)); col = col*(1-S[..., None])+base*.55*S[..., None]; sh.over(x, y, (col*dark).astype(f4), A)
def twig(sh, P, w0, w1, col, up=3):
    x0, y0 = np.floor(np.min(P, 0)).astype(int)-6; x1, y1 = np.ceil(np.max(P, 0)).astype(int)+6; im = Image.new('L', ((x1-x0)*up, (y1-y0)*up)); d = ImageDraw.Draw(im)
    for i in range(len(P)-1): w = w0+(w1-w0)*i/(len(P)-1); d.line([((P[i][0]-x0)*up, (P[i][1]-y0)*up), ((P[i+1][0]-x0)*up, (P[i+1][1]-y0)*up)], fill=255, width=max(int(w*up), 1)); d.ellipse([(P[i+1][0]-x0-w/2)*up, (P[i+1][1]-y0-w/2)*up, (P[i+1][0]-x0+w/2)*up, (P[i+1][1]-y0+w/2)*up], fill=255)
    a = np.asarray(im.resize((x1-x0, y1-y0), Image.LANCZOS), f4)/255; sh.over((x0+x1)/2, (y0+y1)/2, np.broadcast_to(np.array(col, f4), (*a.shape, 3)), a)
def curve(x, y, ang, L, bend, r, n=14):
    P = [(x, y)]
    for i in range(n): ang += bend/n+r.normal(0, .05); x += np.sin(ang)*L/n; y -= np.cos(ang)*L/n; P.append((x, y))
    return np.array(P), ang
def branch(n, lib, pal, seed, size, leafn, subs, mode, bark=(.075, .055, .04), up=.0, spread=1.0, spot=.25):
    """spray growing from the bottom centre; mode: 'spur' = tufts along the twig (ginkgo), 'alt' = leaves left and right"""
    r = np.random.default_rng(seed); sh = Sheet(n, n); m, _ = curve(n*.5, n*.985, r.uniform(-.1, .1), n*.80, r.uniform(-.5, .5), r); T = [(m, n*.012, n*.004)]
    for k in range(subs): i = 2+int((k+.5)/subs*10); s = 1 if k % 2 else -1; q, _ = curve(*m[i], s*r.uniform(.55, 1.05)*spread, n*r.uniform(.36, .50)*(1.2-.55*i/13), -s*r.uniform(.1, .7), r, 9); T.append((q, n*.007, n*.003)); T += [(curve(*q[j], np.arctan2(*(q[j]-q[j-1])*[1, -1])+z*r.uniform(.5, .95), n*r.uniform(.13, .22), 0, r, 6)[0], n*.0045, n*.002) for j, z in ((3, s), (5, -s), (7, s))]
    L = []
    for q, w0, w1 in T:
        cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); st = size*(.62 if mode == 'spur' else .36)
        for j, l in enumerate(np.arange(cum[-1]*.10, cum[-1]*1.0, st)):
            x, y = np.interp(l, cum, q[:, 0]), np.interp(l, cum, q[:, 1]); i = min(np.searchsorted(cum, l), len(q)-1); d = q[i]-q[i-1]; a = np.arctan2(d[0], -d[1])
            if mode == 'spur': L += [(x, y, a+r.uniform(-1.9, 1.9), size*r.uniform(.7, 1.1), .52) for _ in range(leafn)]
            else: L += [(x, y, a+(1 if (j+z) % 2 else -1)*r.uniform(.6, 1.35), size*r.uniform(.65, 1.1), .5) for z in range(leafn)]
    mg = size*.55; L = [q for q in L if all(mg*.3 < v < n-mg*.3 for v in (q[0]+np.sin(q[2])*q[3]*1.02, q[1]-np.cos(q[2])*q[3]*1.02)) and mg < q[0] < n-mg and q[1] > mg]; r.shuffle(L); half = len(L)//2
    for x, y, a, s, o in L[:half]: stamp(sh, lib, pal, x+np.sin(a)*s*o, y-np.cos(a)*s*o, s, a, r, r.uniform(.45, 1), .62, spot)
    for q, w0, w1 in T: twig(sh, q, w0, w1, bark)
    for x, y, a, s, o in L[half:]: stamp(sh, lib, pal, x+np.sin(a)*s*o, y-np.cos(a)*s*o, s, a, r, r.uniform(.5, 1), 1., spot)
    return sh
def carpet(n, h, lib, pal, seed, size, count, clump=.5, spot=.3):
    """fallen leaves lying flat"""
    r = np.random.default_rng(seed); sh = Sheet(n, h); C = r.uniform(.18, .82, (7, 2))
    for i in range(count):
        p = C[r.integers(7)]+r.normal(0, .16, 2) if r.random() < clump else r.uniform(.05, .95, 2)
        if not (.045 < p[0] < .955 and .045 < p[1] < .955): continue
        stamp(sh, lib, pal, p[0]*n, p[1]*h, size*r.uniform(.7, 1.1), r.uniform(0, 6.3), r, r.uniform(.55, 1), .72+.28*i/count, spot)
    return sh
def main():
    Q = 160; r = rng; lib = dict(ginkgo=[ginkgo(Q, r) for _ in range(10)], zelkova=[oval(Q, r, r.uniform(.19, .24), .3, 13, 9, 0, r.uniform(-.04, .04)) for _ in range(6)], katsura=[oval(Q, r, r.uniform(.40, .45), .05, 18, 5, .22) for _ in range(6)], hedge=[oval(Q, r, r.uniform(.20, .25), .05, 0, 6) for _ in range(6)], ivy=[ivy(Q, r) for _ in range(6)])
    P = lambda *h: np.array([hexl(x) for x in h]); pal = dict(ginkgo=P('#e8b81e', '#efc62c', '#dda915', '#f2d24a', '#c9a320', '#b9a838'), zelkova=P('#8a4a22', '#a2562a', '#74391c', '#b8692c', '#96622a', '#6e4a22'), katsura=P('#d9a63a', '#c98a35', '#e0b858', '#b97a3a', '#cfa04a'), hedge=P('#2f4a22', '#3a5a28', '#284020', '#4a6630', '#35502c'), ivy=P('#2c4a28', '#365830', '#243e24', '#5a3a28', '#456638'))
    n = 680; h = 512; IT = []
    IT += [('ginkgo_a', branch(n, lib['ginkgo'], pal['ginkgo'], 1, n*.086, 4, 9, 'spur'), 1.0, 1.0), ('ginkgo_b', branch(n, lib['ginkgo'], pal['ginkgo'], 2, n*.086, 3, 7, 'spur'), 1.0, 1.0), ('zelkova_a', branch(n, lib['zelkova'], pal['zelkova'], 3, n*.078, 2, 10, 'alt'), 1.0, 1.0)]
    IT += [('zelkova_b', branch(n, lib['zelkova'], pal['zelkova'], 4, n*.078, 1, 9, 'alt'), 1.0, 1.0), ('katsura_a', branch(n, lib['katsura'], pal['katsura'], 5, n*.078, 1, 10, 'alt', (.09, .06, .045)), 1.0, 1.0), ('hedge_a', dense(n, lib['hedge'], pal['hedge'], 6, n*.085, 620), .5, .5)]
    IT += [('ivy_a', dense(h, lib['ivy'], pal['ivy'], 7, h*.12, 230), .8, .8), ('litter_ginkgo_a', carpet(h, h, lib['ginkgo'], pal['ginkgo'], 8, h*.105, 150), .7, .7), ('litter_ginkgo_b', carpet(h, h, lib['ginkgo'], pal['ginkgo'], 9, h*.105, 46, .3), .7, .7), ('litter_mixed', carpet(h, h, lib['zelkova']+lib['katsura'], np.concatenate([pal['zelkova'], pal['katsura']]), 10, h*.10, 110, .4), .7, .7)]
    at = Sheet(PX, PX); J = {}; x = y = 0; row = 0
    for name, sh, w, hh in IT:
        if x+sh.w > PX: x = 0; y += row; row = 0
        at.c[y:y+sh.h, x:x+sh.w] = sh.c; at.a[y:y+sh.h, x:x+sh.w] = sh.a; J[name] = dict(uv=[round((x+1)/PX, 6), round(1-(y+sh.h-1)/PX, 6), round((x+sh.w-1)/PX, 6), round(1-(y+1)/PX, 6)], w=w, h=hh, kind='litter' if 'litter' in name else 'spray' if name[:3] not in ('hed', 'ivy') else 'cover', grows='up from the bottom centre' if name[:3] in ('gin', 'zel', 'kat') else 'any'); x += sh.w; row = max(row, sh.h)
    for i, (k, L, m) in enumerate([('ginkgo', .075, 1), ('zelkova', .07, 1), ('katsura', .07, 1)]):          # single leaves in the free strip
        q = 168; s = Sheet(q, q); stamp(s, lib[k], pal[k], q/2, q/2, q*.92, 0, rng); X, Y = 4+i*(q+8), y+row+2
        if Y+q <= PX: at.c[Y:Y+q, X:X+q] = s.c; at.a[Y:Y+q, X:X+q] = s.a; J['leaf_'+k] = dict(uv=[round(X/PX, 6), round(1-(Y+q)/PX, 6), round((X+q)/PX, 6), round(1-Y/PX, 6)], w=L, h=L, kind='single', grows='up')
    solid = at.a > .35; i = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); near = at.c/np.maximum(at.a, 1e-3)[..., None]*0+at.c; col = near[i[0], i[1]]; w = np.clip(nd.distance_transform_edt(~solid)/10, 0, 1)[..., None]; mean = nd.uniform_filter(col, (48, 48, 0)); col = col*(1-w)+mean*w; rgb = np.clip(srgb(col)*255+.5, 0, 255).astype(np.uint8); far = w[..., 0] >= 1; rgb[far] = rgb[far]//12*12; rgb = (rgb.astype(int)+2)//4*4; rgb = np.clip(rgb, 0, 255).astype(np.uint8); al = np.clip(at.a*255+.5, 0, 255).astype(np.uint8); al[al < 6] = 0
    Image.fromarray(np.dstack([rgb, al])).save(OUT+'/leaves.png', optimize=True); json.dump(dict(leaves=dict(file='leaves.png', px=[PX, PX], alpha_cut=.45, items=J)), open(OUT+'/leaves.json', 'w'), indent=1); print(len(J), 'items', os.path.getsize(OUT+'/leaves.png')//1024, 'KB', {n: round(float((s.a > .5).mean()), 2) for n, s, *_ in IT})
def dense(n, lib, pal, seed, size, count):
    r = np.random.default_rng(seed); sh = Sheet(n, n)
    for i in range(count):
        t = i/count; a = r.uniform(0, 2*np.pi); R = np.sqrt(r.random())*(.425 if t < .8 else .36)*n; wob = 1-.12*np.sin(a*5+seed)-.07*np.sin(a*11); stamp(sh, lib, pal, n/2+R*np.cos(a)*wob, n/2+R*np.sin(a)*wob, size*r.uniform(.7, 1.1), r.uniform(0, 6.3), r, r.uniform(.5, 1), .30+.70*t, .12)
    return sh
if __name__ == '__main__': main()
