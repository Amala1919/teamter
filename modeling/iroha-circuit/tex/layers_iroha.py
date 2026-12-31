"""New surfaces of the mountain course: python3 layers_iroha.py [names]   (R = working resolution)"""
import env, sys, os
from layers import *
import layers as _L
OWN = []
def new(name, *a, **k): OWN.append(name); return layer(name, *a, **k)
# ---------------------------------------------------------------- leaves lying flat, wrapped
def strew(t, h, col, sets, count, cover=None, thick=.9, curl=5., seed=1):
    """sets = [(leaf pictures, palette, length m, share)]. Every leaf lies on what is below it. Returns h, col, mask of leaves, vein lines"""
    r = np.random.default_rng(seed); h = h.copy(); col = col.copy(); M = np.zeros(h.shape, f4); share = np.array([s[3] for s in sets], float); share /= share.sum(); R_ = t.R; stock = {}
    for k in range(count):
        g = int(r.choice(len(sets), p=share)); lib, pal, size, _ = sets[g]; key = (g, int(r.integers(len(lib))), int(r.integers(26)), int(r.integers(3)))
        if key not in stock:
            al, v, st = lib[key[1]]; q = al.shape[0]; n = int(size/t.px*1.25)+3; s = q/(size/t.px); yy, xx = (np.mgrid[0:n, 0:n]-(n-1)/2)*s; a = key[2]*2*np.pi/26+.1*key[3]; c, d = np.cos(a), np.sin(a); X, Y = (xx*c+yy*d)/(1., .86, .70)[key[3]]+q/2, -xx*d+yy*c+q/2; f = lambda m: nd.map_coordinates(nd.gaussian_filter(m, max(s/2.4, 0)), [Y, X], order=1, cval=0.).astype(f4); u, w = (X-q/2)/q*2, (Y-q/2)/q*2; stock[key] = (f(al), f(v), u.astype(f4), w.astype(f4), n)
        al, v, u, w, n = stock[key]; x, y = r.uniform(0, t.w), r.uniform(0, t.h)
        if cover is not None and r.random() > cover[int((1-y/t.h)*R_) % R_, int(x/t.px) % R_]: continue
        ix = (int(x/t.px)-n//2+np.arange(n)) % R_; iy = (int((1-y/t.h)*R_)-n//2+np.arange(n)) % R_; I = np.ix_(iy, ix); m = al > .5
        if not m.any(): continue
        hh = h[I]; base = np.quantile(hh[m], .6); bend = r.uniform(-.6, 1.)*curl; tx, ty = r.uniform(-.35, .35, 2)*curl; z = base*.82+hh*.18+thick+bend*(u*u*r.uniform(.3, 1)+w*w*r.uniform(.2, .7))+tx*u+ty*w-.45*v; up = m & (z > hh-1.2); h[I] = np.where(up, np.maximum(z, hh+.15), hh)
        c0 = pal[r.integers(len(pal))]*(1+r.normal(0, .12)); wet = r.random(); shade = (1+.22*r.normal()*u+.10*w+.25*v*(1 if wet > .4 else -1)); c1 = c0[None, None]*np.clip(shade, .4, 1.6)[..., None]; blot = np.clip(np.hypot(u, w)-.55-.3*r.random(), 0, .6)*r.uniform(0, 1.6); c1 = c1*(1-blot[..., None])+np.array([.055, .032, .018])*blot[..., None]; a_ = (al*up)[..., None]; col[I] = col[I]*(1-a_)+c1*a_; M[I] = np.where(up, 1, M[I])
    return h, col.astype(f4), M
def soil(t): f, g, b = t.noise(.02, .002, .2), t.noise(.006, .002, .1), t.noise(.6, .04, .8); col = rgb(A(.040, .029, .020), 1+.18*f+.14*g+.12*b); return dict(h=1.8*b*2+1.2*f+.5*g, col=col)
def twigs(t, n, l, w): return t.lines(n, l, w, .10, .02, .04)
@new('leaf_litter', 3., 'ground', porous=.6)
def leaf_litter(t):
    import foliage as fo; s = soil(t); lib = fo.lib(120, 5); old = fo.PAL['dead']; dull = lambda c, k, m=.42: (c*(1-m)+(c.mean(1, keepdims=True)*np.array([1.25, .95, .72]))*m)*k; p = {k: dull(v, .8, .12) if 'maple' in k else dull(v, 1.) for k, v in fo.PAL.items()}; h, col, m = strew(t, s['h'], s['col'], [(lib['beech'], old*.62, .075, 3), (lib['oak'], old*.55, .12, 2)], 5200, None, .7, 4., 2)
    tw = twigs(t, 46, .30, .004); h = h+np.minimum(tw, 1)*4.5; col = mix(col, rgb(A(.105, .078, .056), 1+.2*t.noise(.02, .003)), np.clip(tw*1.2, 0, 1)); pat = smooth(-1.6, 1.4, t.noise(1.1, .1, .8))
    h, col, m2 = strew(t, h, col, [(lib['beech'], p['beech_gold']*.66, .075, 4), (lib['beech'], old*.95, .078, 4), (lib['oak'], p['oak_rust']*.80, .125, 2.2), (lib['oak'], old*.9, .12, 1.5), (lib['maple'], p['maple_red']*.78, .068, 1.7), (lib['maple'], p['maple_orange']*.70, .068, 1.1), (lib['birch'], p['birch_yellow']*.62, .05, .7)], 4400, .35+.65*pat, .8, 6., 3); m = np.maximum(m, m2)
    h2 = h-t.blur(h, .05); return dict(col=rgb(col, .86+.14*np.clip(h2/6+.6, 0, 1.4)), h=h, rough=.86-.20*m+.03*t.noise(.03, .003), ao=t.cavity(h, .018, .085), q=(86, 84, 80))
# ---------------------------------------------------------------- rock
def facets(t, sx, sy, tilt, step, warp, seedj=.5):
    """broken planes: every cell has its own offset and slope; returns height mm, distance to the crack (m), id, n"""
    nx, ny = max(int(round(t.w/sx)), 1), max(int(round(t.h/sy)), 1); g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2).astype(float); g[:, 1] += .5*(g[:, 0] % 2); p = (g+.5+t.rng.uniform(-seedj, seedj, g.shape))*[t.w/nx, t.h/ny]; k = np.array([1., sx/sy]); P_ = (p % [t.w, t.h])*k; x, y = (t.X+warp[0]) % t.w, (t.Y+warp[1]) % t.h; q = np.stack([x.ravel(), y.ravel()], -1)*k; bx = np.array([t.w, t.h])*k; d, i = cKDTree(P_ % bx, boxsize=bx).query(np.minimum(q, bx*(1-1e-7)), k=2); i0 = i[:, 0]; dl = q-(P_ % bx)[i0]; dl = (dl+bx/2) % bx-bx/2; dl = dl/k
    n = len(p); gx, gy, of = t.rng.normal(0, tilt, n), t.rng.normal(0, tilt*.6, n), t.rng.uniform(-1, 1, n)*step; h = of[i0]+gx[i0]*dl[:, 0]*1000+gy[i0]*dl[:, 1]*1000; sh = (t.R, t.R); return h.reshape(sh).astype(f4), ((d[:, 1]-d[:, 0])/2).reshape(sh).astype(f4), i0.reshape(sh), n
@new('rock', 5., 'ground', porous=.55, note='cliff face, v = up')
def rock(t):
    w1, w2 = .055*t.noise(1.3, .15, 1.3), .055*t.noise(1.3, .15, 1.3); a, ea, ia, na = facets(t, .56, 1.65, .085, 70, (w1+.006*t.noise(.12, .01), w2)); b, eb, ib, nb = facets(t, .22, .40, .15, 24, (.8*w1+.007*t.noise(.1, .01), .8*w2)); c, ec, ic, nc = facets(t, .085, .12, .19, 6.5, (.5*w1+.004*t.noise(.04, .005), .5*w2+.004*t.noise(.04, .005)))
    f, g = t.noise(.10, .004, .25), t.noise(.012, .0025, .1); crack = np.exp(-ea/.011)*smooth(-1.5, .6, t.noise(.6, .06, .6)); cr2 = np.exp(-eb/.005); cr3 = np.exp(-ec/.0022); big = t.noise(2.2, .3, .9); h = a+b+c*.9+14*big+3.2*f+.8*g-60*crack-14*cr2-2.4*cr3
    h = t.blur(h, .0028)*.6+h*.4; tone = .5*t.pick(ia, na, -1, 1)+.6*t.pick(ib, nb, -1, 1)+.35*t.pick(ic, nc, -1, 1); base = mix(A(.098, .091, .084), A(.180, .168, .154), smooth(-1.4, 1.4, tone+.35*f)); base = rgb(base, 1+.09*f+.07*g+.06*big); warm = smooth(.1, 1.8, t.noise(.7, .02, .6)+.35*tone); base = mix(base, A(.190, .128, .076), warm*.42)
    ax = t.noise(.5, .02, .6, 1., 5.); stain = smooth(.4, 2.1, ax+.8*crack); base = mix(base, A(.038, .034, .031), stain*.68); up = np.clip((t.blur(h, .02)-np.roll(t.blur(h, .02), -int(.05/t.py), 0))/40, -1, 1)          # faces that look upwards hold moss and soil
    li = t.noise(.09, .004, .35); lich = smooth(1.25, 1.55, li+.45*t.noise(.8, .1)); base = mix(base, A(.270, .280, .235), lich*.50); li2 = smooth(1.9, 2.05, t.noise(.05, .004, .4)); base = mix(base, A(.42, .30, .085), li2*.5)
    moss = smooth(.35, 1.5, up*1.2+.45*t.noise(.35, .01, .5)+.6*np.exp(-ea/.05)-.15); base = mix(base, rgb(A(.055, .070, .022), 1+.25*g), moss*.72); h = h+moss*3.0*(1+.4*g); dirt = np.clip(crack+.7*cr2+.25*cr3, 0, 1); base = rgb(base, 1-.52*dirt); return dict(col=base, h=h, rough=np.clip(.82+.05*g+.08*moss-.08*stain, 0, 1), ao=np.clip(t.cavity(h, .05, .012)*t.cavity(h, .010, .035), .06, 1), q=(88, 86, 82))
@new('moss_rock', 2., 'ground', porous=.7)
def moss_rock(t):
    w1, w2 = .05*t.noise(.5, .03, .7), .05*t.noise(.5, .03, .7); a, ea, ia, na = facets(t, .55, .48, .10, 38, (w1, w2)); b, eb, ib, nb = facets(t, .15, .17, .14, 9, (w1*.5, w2*.5)); a = t.blur(a, .022); f, g = t.noise(.07, .003, .25), t.noise(.010, .002, .1); crack = np.exp(-ea/.014); h = a+.8*b+2.4*f+.6*g-42*crack-4*np.exp(-eb/.003); h = t.blur(h, .003); base = rgb(mix(A(.095, .092, .085), A(.175, .17, .158), smooth(-1.2, 1.2, t.pick(ib, nb, -1, 1)+.6*f)), 1+.08*g)
    lich = smooth(1.3, 1.6, t.noise(.06, .003, .35)); base = mix(base, A(.33, .34, .29), lich*.55); m = smooth(-.55, .65, t.noise(.5, .012, .55)+.5*np.exp(-ea/.05)); tuft = np.maximum(.75*t.noise(.030, .002, .35)+.35*t.noise(.006, .0016, 0.), -1.1); base = mix(base, rgb(mix(A(.050, .066, .016), A(.115, .125, .030), smooth(-1, 1.6, tuft+.4*t.noise(.2, .02))), 1+.12*g), m*.95); h = h+m*(7+2.0*tuft); return dict(col=base, h=h, rough=.80+.14*m, ao=np.clip(t.cavity(h, .03, .02)*t.cavity(h, .006, .06), .1, 1))
# ---------------------------------------------------------------- walls
@new('stone_wall', 3., 'wall', porous=.7, note='v = up, blocks 30 cm laid as diamonds')
def stone_wall(t):
    N = 7; s = 3/2**.5/N; wob = .0035; x, y = t.X+wob*t.noise(.12, .01, .4), t.Y+wob*t.noise(.12, .01, .4); u, v = (x+y)/2**.5/s, (y-x)/2**.5/s; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u-iu, v-iv; e = np.minimum(np.minimum(fu, 1-fu), np.minimum(fv, 1-fv))*s
    cx = np.round(((iu+.5)-(iv+.5))*s/2**.5/(3/(2*N))).astype(int) % (2*N); cy = np.round(((iu+.5)+(iv+.5))*s/2**.5/(3/(2*N))).astype(int) % (2*N); i = cx*2*N+cy; n = 4*N*N; f, g, b = t.noise(.05, .003, .3), t.noise(.008, .002, .15), t.noise(.7, .05, .8)
    j = .0085+.0016*t.noise(.05, .006); face = smooth(0, .010, e-j); lx, ly = (fu-.5)*2, (fv-.5)*2; bulge = (1-lx**4)*(1-ly**4); pit = smooth(1.3, 2.2, t.noise(.014, .003, .2)); h = face*(9+t.pick(i, n, -2.4, 2.4)+t.pick(i, n, -2.2, 2.2)*lx+t.pick(i, n, -2.2, 2.2)*ly+4.5*bulge+1.1*f+.28*g-1.2*pit)+(1-face)*(-3.5+.8*f)
    col = rgb(mix(A(.150, .146, .136), A(.270, .264, .248), t.pick(i, n, 0, 1)*.75+.12), 1+.09*f+.06*g+.05*b); col = mix(col, A(.10, .096, .088), pit*.35); mort = rgb(A(.095, .089, .078), 1+.14*g+.10*f); col = mix(mort, col, face); wet = rain(t, .05, .9); dark = smooth(.0, 2.0, .75*wet+.55*t.noise(.8, .03, .6)); col = mix(col, A(.042, .039, .033), dark*.74)
    ms = smooth(.35, 1.35, 1.15*np.exp(-np.maximum(e-j, 0)/.009)+.60*t.noise(.45, .02, .6)+.45*dark-.36); col = mix(col, rgb(mix(A(.040, .055, .014), A(.095, .108, .030), smooth(-1, 1, f)), 1+.2*g), ms*.82); h = h+ms*(2.6+1.2*g); lich = smooth(1.55, 1.8, t.noise(.06, .003, .35)+.25*b)*face; col = mix(col, A(.44, .44, .39), lich*.5)
    rough = .83+.04*g+.08*ms; q = 3/(2*N)
    for k, (ax, ay) in enumerate(((3, 4), (10, 11))):                  # weep holes: grey plastic pipe in a joint, with its stain
        px_, py_ = (ax+.0)*q, (ay)*q; dx = (t.X-px_+1.5) % 3-1.5; dy = (t.Y-py_+1.5) % 3-1.5; d = np.hypot(dx, dy); hole = smooth(.0275, .0255, d); ri = smooth(.034, .032, d)*(1-hole); col = mix(col, A(.30, .30, .29), ri*.9); col = mix(col, A(.004, .004, .004), hole); h = h*(1-ri)+ri*13; h = h*(1-hole)-30*hole; tail = np.exp(-(dx/(.020+.05*np.clip(-dy, 0, 1)))**2)*(dy < -.02)*np.exp(np.minimum(dy, 0)/.55); st = np.clip(tail*(1+.35*t.noise(.03, .005, .4, 1., 6.)), 0, 1); col = mix(col, A(.035, .034, .026) if k == 0 else A(.30, .285, .25), st*.72); rough = rough-.12*st
    return dict(col=col, h=h, rough=rough, ao=np.clip(t.cavity(h, .012, .09), .1, 1), q=(88, 86, 80))
@new('gravel', 1.5, 'ground', porous=.5)
def gravel(t):
    """crushed stone in three sizes, sand between"""
    f = t.noise(.006, .002, .1); h = 1.2*f+1.5*t.noise(.4, .03, .6); col = rgb(A(.125, .108, .085), 1+.16*f+.1*t.noise(.1, .01)); tones = np.array([(.23, .22, .205), (.17, .165, .16), (.30, .285, .26), (.21, .175, .135), (.12, .12, .122), (.26, .22, .17)], f4)
    for sz, rise, share in ((.011, 3.2, .85), (.020, 6.5, .60), (.036, 11., .34)):
        w = sz*.045; d, i, n = t.cells(sz, .5, 2, (w*t.noise(sz*.9, sz*.1, .6), w*t.noise(sz*.9, sz*.1, .6))); i = i[..., 0]; e = (d[..., 1]-d[..., 0])/2; have = t.rng.random(n)[i] < share*(1+.25*np.clip(t.noise(.5, .05), -2, 2)); r_ = t.pick(i, n, .75, 1.); dome = np.clip(e/(sz*.26), 0, 1)**.6*r_; z = dome*rise+t.pick(i, n, -.8, .8)+.05*rise*t.noise(sz*.5, sz*.1, .4); up = have & (e > sz*(.05+t.pick(i, n, 0, .10))) & (z > h); c = tones[t.rng.choice(6, n, p=[.3, .22, .14, .14, .12, .08])]*(1+t.rng.normal(0, .12, (n, 1))).astype(f4); h = np.where(up, z+.25*f, h); col = np.where(up[..., None], c[i]*(1+.10*f)[..., None], col)
    dirt = smooth(-.6, 1.6, t.noise(.5, .02, .6)-.10*h); col = mix(col, A(.105, .088, .066), dirt*.45); return dict(col=col, h=h, rough=.84+.03*f, ao=t.cavity(h, .009, .10), q=(86, 84, 80))
@new('crib', 6., 'wall', porous=.7, note='v = up, sprayed concrete frames 1.5 m, grass and stones between')
def crib(t):
    f, g, b = t.noise(.09, .005, .3), t.noise(.02, .003, .2), t.noise(1.4, .08, .8); wx, wy = .018*t.noise(.6, .05, .8), .018*t.noise(.6, .05, .8); x, y = (t.X+wx+.75) % 1.5-.75, (t.Y+wy+.75) % 1.5-.75; e = np.minimum(np.abs(x), np.abs(y)); hw = .15+.005*t.noise(.2, .03, .6); beam = smooth(hw+.012, hw-.020, e); cell = (np.floor((t.X+wx)/1.5).astype(int) % 4)*4+np.floor((t.Y+wy)/1.5).astype(int) % 4
    conc = rgb(mix(A(.215, .208, .192), A(.300, .292, .272), smooth(-1.5, 1.5, b+.4*f)), 1+.07*g); st = smooth(.1, 2.1, rain(t, .06, 1.1)*.8+.5*b+.35*(t.noise(.3, .02))); conc = mix(conc, A(.062, .058, .050), st*.62); mo = smooth(.6, 1.8, t.noise(.35, .02, .6)+.7*smooth(0, .15, y)*(np.abs(y) < .16)); conc = mix(conc, rgb(A(.070, .082, .028), 1+.2*g), mo*.55); hc = 95+9*(1-(e/.15)**2)+2.6*t.noise(.25, .03, .8)+.7*f+.35*g
    so = soil(t); d, i, n = t.cells(.11, .5, 2, (.006*t.noise(.1, .02), .006*t.noise(.1, .02))); i = i[..., 0]; es = (d[..., 1]-d[..., 0])/2; have = t.rng.random(n)[i] < .55; dome = np.clip(es/.035, 0, 1)**.6; hs = np.where(have, dome*t.pick(i, n, 14, 36), 0); hin = so['h']*2+np.maximum(hs, 0)+2*f; cs = mix(A(.16, .152, .14), A(.25, .24, .222), t.pick(i, n, 0, 1)); cin = mix(so['col'], rgb(cs, 1+.10*g), smooth(3, 9, hs))
    nb = 5200; r = t.rng; cov = np.clip(.62+.30*t.noise(.7, .1, .7)[::8, ::8], .05, 1); K = 3; H = hin.copy(); C_ = cin.copy(); blades = [[], [], []]; tone = [A(.215, .165, .085), A(.150, .128, .058), A(.088, .098, .036)]
    for _ in range(nb):
        px, py = r.uniform(0, 6, 2)
        if r.random() > cov[int((1-py/6)*t.R/8) % cov.shape[0], int(px/6*t.R/8) % cov.shape[1]]: continue
        k = int(r.choice(3, p=[.45, .33, .22]))
        for _ in range(4): a = -np.pi/2+r.normal(0, .55)+(r.random() < .2)*r.normal(0, 1.); l = r.uniform(.07, .22); blades[k].append((px+r.normal(0, .02), py, a, l, r.normal(0, .5)))
    for k in range(3):
        def fn(d_, ox, oy, q, B=blades[k]):
            for px, py, a, l, cu in B:
                X, Y = px, 6-py; pt = [(ox+X*q, oy+Y*q)]
                for s_ in range(4): X += np.cos(a+cu*s_/3)*l/4; Y += np.sin(a+cu*s_/3)*l/4; pt.append((ox+X*q, oy+Y*q))
                d_.line(pt, fill=255, width=max(int(.0045*q), 1))
        m = t.draw(fn, 1); C_ = mix(C_, rgb(tone[k], 1+.25*g), m); H = H+m*(8+5*k)
    lib = __import__('foliage'); hl, cl, ml = strew(t, H, C_, [(lib.lib(60, 5)['beech'], lib.PAL['beech_gold']*.6, .075, 2), (lib.lib(60, 5)['maple'], lib.PAL['maple_red']*.7, .07, 1), (lib.lib(60, 5)['oak'], lib.PAL['dead'], .11, 2)], 1500, None, 1., 5., 4); h = np.where(beam > .5, np.maximum(hl*(1-beam)+hc*beam, 0), hl*(1-beam)+hc*beam); col = mix(cl, conc, beam); edge = np.exp(-np.maximum(e-hw, 0)/.06)*(1-beam); col = rgb(col, 1-.35*edge); joint = np.exp(-(np.minimum(np.abs((t.X+wx) % 1.5-.75), np.abs((t.Y+wy) % 1.5-.75))/.004)**2)*beam; col = rgb(col, 1-.5*joint)
    return dict(col=col, h=h, rough=.86+.03*g, ao=np.clip(t.cavity(h, .05, .010)*t.cavity(h, .012, .03), .08, 1), q=(86, 84, 80))
@new('guardrail', 1., 'thing', porous=.1, note='white painted steel, u = along the beam, v = up; little rust runs')
def guardrail(t):
    m, f = t.noise(.25, .01, .6), t.noise(.006, .002, .2); chalk = smooth(-1, 2, t.noise(.3, .01, .5, 3., 1.)); col = rgb(mix(A(.70, .695, .67), A(.60, .595, .565), chalk), 1+.012*m); st = smooth(.5, 2.3, rain(t, .008, .35)); col = mix(col, A(.26, .245, .205), st*.40+.12*smooth(0, 2, m)); green = smooth(1.0, 2.6, t.noise(.2, .01, .5, 2., 1.)); col = mix(col, A(.22, .25, .14), green*.35); sc = np.maximum(t.blur(t.lines(9, .16, .0014, .05, .01, 0, 0.), .0004), 0); c = smooth(2.75, 2.95, t.noise(.016, .002, .4)+.55*m+1.1*sc); halo = np.clip(t.blur(c, .004)*2.2, 0, 1); run_ = np.clip(sum(np.roll(t.blur(c, .0015), int(k/t.py), 0)*np.exp(-k/.03) for k in np.arange(.002, .09, .004))*1.0, 0, 1); col = mix(col, A(.34, .165, .070), np.clip(halo*.5+run_*.55, 0, 1)); col = mix(col, rgb(A(.115, .048, .022), 1+.3*f), c); return dict(col=col, h=.05*f+.05*m-.22*c-.10*sc, rough=np.clip(.44+.10*chalk+.36*c+.10*st+.02*f, 0, 1), ao=1., q=(88, 86, 80))
@new('grass_dry', 2., 'ground', porous=.5)
def grass_dry(t):
    s = soil(t); g, b = t.noise(.01, .002, .1), t.noise(.5, .05, .7); h, col = s['h']*1.5, s['col']; r = t.rng; T_ = [(A(.120, .094, .050), 1500, 3), (A(.205, .160, .086), 1900, 6), (A(.105, .108, .040), 1000, 8), (A(.255, .205, .115), 800, 10)]
    flow = t.noise(.6, .1, 1.)
    for c, n, z in T_:
        L_ = []
        for _ in range(n):
            px, py = r.uniform(0, 2, 2); a0 = 1.2*flow[int((1-py/2)*t.R) % t.R, int(px/2*t.R) % t.R]+r.normal(0, .8)
            for _ in range(5): L_.append((px+r.normal(0, .012), py+r.normal(0, .012), a0+r.normal(0, .5), r.uniform(.05, .17), r.normal(0, .7)))
        def fn(d_, ox, oy, q, L_=L_):
            for px, py, a, l, cu in L_:
                X, Y = px, 2-py; pt = [(ox+X*q, oy+Y*q)]
                for s_ in range(5): X += np.cos(a+cu*s_/4)*l/5; Y += np.sin(a+cu*s_/4)*l/5; pt.append((ox+X*q, oy+Y*q))
                d_.line(pt, fill=255, width=max(int(.0030*q), 1))
        m = t.draw(fn, 1); sh = np.roll(m, (int(.003/t.py), int(.002/t.px)), (0, 1)); col = rgb(col, 1-.45*sh*(1-m)); col = mix(col, rgb(c, 1+.22*g+.12*b), m); h = np.maximum(h, m*(h*.4+z+3*(m > .5)*(1+.3*g))) if False else h+m*(2.2+.25*z)
    return dict(col=col, h=h, rough=.88, ao=t.cavity(h, .012, .07), q=(86, 84, 80))
# ---------------------------------------------------------------- old mountain road
from layers import _asphalt
@new('asphalt_old', 3., 'ground', porous=.55, note='worn, pale, open mountain road; hairline cracks')
def asphalt_old(t):
    h, col, hole = _asphalt(t, (.165, .158, .147), (.050, .049, .049), .95, 1.25, 1); cl, fine = t.noise(1.4, .15, .6), t.noise(.3, .02, .5); dust = smooth(-.8, 2.0, t.noise(.8, .03, .7))*(1-smooth(.4, 1.3, h)); col = mix(rgb(col, 1+.05*cl+.06*fine), A(.092, .084, .071), dust*.30); m_ = col.mean((0, 1)); col = m_+(col-m_)*.72; cr = np.clip(t.lines(5, 1.3, .0022, .30, .02, .05)*1.1, 0, 1)*smooth(-1.4, .2, t.noise(.3, .03, .4)); e = np.clip(t.blur(cr, .006)*2.5, 0, 1); col = rgb(mix(col, A(.018, .016, .013), cr*.92), 1-.18*e); moss = smooth(.6, 1.6, t.noise(.5, .02, .6))*e; col = mix(col, A(.050, .058, .022), moss*.6); return dict(col=col, h=h-3.2*cr, rough=np.clip(.80+.05*fine, 0, 1), ao=np.clip(t.cavity(h, .004, .3)*(1-.6*cr), .1, 1), q=(86, 86, 80))
@new('asphalt_red', 3., 'ground', porous=.45, note='red-brown anti-slip paving for the hairpins, worn')
def asphalt_red(t):
    h, col, hole = _asphalt(t, (.190, .084, .056), (.090, .036, .025), .9, 1.1, 2); cl, fine = t.noise(1.2, .12, .6), t.noise(.25, .02, .5); worn = smooth(.4, 2.6, .8*t.noise(.7, .012, .35)+.75*h); g = col.mean(-1, keepdims=True)*np.array([.95, .92, .88]); col = mix(rgb(col, 1+.07*cl+.07*fine), g, worn*.75); dust = smooth(-.8, 2.0, t.noise(.8, .03, .7))*(1-smooth(.4, 1.3, h)); col = mix(col, A(.075, .062, .050), dust*.35); m_ = col.mean((0, 1)); col = m_+(col-m_)*.80; return dict(col=col, h=h, rough=np.clip(.82+.05*fine, 0, 1), ao=t.cavity(h, .004, .3), q=(86, 86, 80))
# ---------------------------------------------------------------- the forest from the air: real trees rendered from above by trees.py top
def crowns(t, name, soft, fine, ng):
    """colour, height, open sky -> layer; soft = blur of the height (m), fine = share of leaf-sized relief"""
    q = np.load(f'{WORK}/tex_cache/trees/{name}.npz'); col, z, w = q['col'].astype(f4), q['pos'][..., 2].astype(f4)*1000, q['white'].astype(f4).mean(-1); k = q['col'].shape[0]//t.R; col, z, w = (down(a, t.R) for a in (col, z, w)) if k > 1 else (col, z, w)
    gap = z < np.quantile(z, .001)+60; rep = int(round(t.w/3.)); lit = np.asarray(Image.open(OUT+'/leaf_litter_a.jpg').resize((max(8, t.R//rep),)*2, Image.LANCZOS), f4)/255; lit = np.where(lit <= .04045, lit/12.92, ((lit+.055)/1.055)**2.4)          # the ground between the crowns: litter with ferns and brush
    ii = (np.arange(t.R)*rep*lit.shape[0]/t.R).astype(int) % lit.shape[0]; lit = lit[ii][:, ii]; br = t.noise(.9*t.w/12, .02*t.w/12, .5); bush = smooth(.2, .9, br); lit = lit*(1-bush[..., None])+np.array([.070, .068, .026], f4)*(1+.35*t.noise(.10*t.w/12, .02*t.w/12, .3))[..., None]*bush[..., None]; col = np.where(gap[..., None], lit*.85, col); z = z+gap*(bush*900+140*t.noise(.12*t.w/12, .02*t.w/12, .3))
    h = t.blur(z, soft)*(1-fine)+t.blur(z, soft*.3)*fine; ao = np.clip(w/np.quantile(w, .97), 0, 1); l = col.mean(-1, keepdims=True); col = (col*.88+l*np.array([1.15, 1., .8], f4)*.12)*(.45+.55*ao)[..., None]; return dict(col=np.clip(col, 0, .8), h=h, rough=.90, ao=ao, ng=ng, q=(86, 86, 82))
@new('forest_far', 80., 'ground', porous=.2, note='canopy seen from the air, for hills more than 200 m away')
def forest_far(t): return crowns(t, 'forest_far', .45, .30, .55)
@new('canopy', 12., 'ground', porous=.3, note='canopy from above, close')
def canopy(t): return crowns(t, 'canopy', .10, .35, .55)
if __name__ == '__main__': run(sys.argv[1:] or OWN, int(os.environ.get('R', 2048)))
