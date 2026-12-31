"""All surface layers of the SPEC: python3 layers.py [names...]   (env R = working resolution, default 2048)"""
import sys, json, time, zlib, fcntl
from tx import *
L = {}
def layer(name, tile, group, metal=0., porous=.5, **k):
    def deco(fn): L[name] = dict(fn=fn, tile=tile, group=group, metal=metal, porous=porous, **k); return fn
    return deco
A = lambda *v: np.array(v, f4)
G = lambda v, r=1., b=1.: np.array([v*r, v, v*b], f4)      # near-grey with a red and blue factor
def rgb(col, k): return col*k[..., None] if np.ndim(k) else col*k
# ---------------------------------------------------------------- ground
def _asphalt(t, stone, bind, worn, void, seed_tone):
    d, i, n = t.cells(.0085, .5); d2, i2, n2 = t.cells(.0042, .5)
    big = np.clip(1-(d[..., 0]/.0052)**2, 0, 1); sml = np.clip(1-(d2[..., 0]/.0026)**2, 0, 1); up = t.pick(i[..., 0], n, 0, 1); up2 = t.pick(i2[..., 0], n2, 0, 1)
    have = smooth(.25, .5, up); h = np.maximum(big*have*(1.1+.9*up), sml*(.35+.7*up2)); h = np.minimum(h, 1.35+.25*t.noise(.02, .004, .3))     # rolled flat on top
    tone = np.where((big*have) > sml*.6, t.pick(i[..., 0], n, 0, 1), up2); c = mix(A(*stone)*.55, A(*stone)*1.75, tone**1.6); warm = t.pick(i[..., 0], n, 0, 1); c = c*mix(A(1, 1, 1), A(1.25, 1.02, .8), smooth(.8, .95, warm))
    show = smooth(.55, 1.25, h)*worn; col = mix(np.asarray(bind, f4), c, show); w = t.noise(.02, .006, .2); hole = smooth(void, void+.5, w)*(1-smooth(.8, 1.4, h)); h = h-hole*1.6; col = rgb(col, 1-.55*hole)
    return h, col, hole
@layer('asphalt', 3, 'ground', porous=.55)
def asphalt(t):
    h, col, hole = _asphalt(t, (.115, .112, .106), (.040, .040, .042), .75, .9, 0)
    cl = t.noise(1.4, .15, .6); fine = t.noise(.3, .02, .5); k = 1+.05*cl+.06*fine; dust = smooth(-.5, 2.2, t.noise(.8, .03, .7))*(1-smooth(.4, 1.2, h)); col = mix(rgb(col, k), A(.105, .098, .088), dust*.35)
    cr = t.lines(7, .55, .0035, .5, .012, .05); cr2 = t.lines(10, .22, .002, .6, .01, .04); cw = np.maximum(cr, cr2*.8)*smooth(-1.2, .3, t.noise(.5, .1)); h = h-cw*3.0; col = rgb(col, 1-.55*cw); edge = t.blur(cw, .006); col = rgb(col, 1+.18*np.clip(edge-cw, 0, 1))
    oil = t.spots(16, .006, .028, squash=.4); oil = t.warp(t.blur(oil, .004), .006*t.noise(.03, .005), .006*t.noise(.03, .005)); col = rgb(col, 1-.38*oil); gum = t.spots(12, .006, .012, squash=.2); col = mix(col, A(.10, .097, .092), gum*.5); h = np.where(gum > .5, np.maximum(h, 1.25), h)
    r = .86-.12*smooth(.8, 1.4, h)+.06*hole-.25*oil+.03*fine; return dict(col=col, h=h, rough=r, ao=np.clip(t.cavity(h, .006, .35)-.3*cw, 0, 1), q=(86, 84, 80))
@layer('asphalt_new', 3, 'ground', porous=.4)
def asphalt_new(t):
    h, col, hole = _asphalt(t, (.100, .099, .096), (.043, .043, .045), .6, .35, 1)
    col = rgb(col, 1+.05*t.noise(1.2, .2)+.05*t.noise(.2, .02)); return dict(col=col, h=h*1.25, rough=.84-.08*smooth(.8, 1.4, h)+.06*hole, ao=t.cavity(h, .007, .4), q=(84, 82, 80))
def _slab_tone(t, i, n, tones, wts, spread=.05):
    c = np.array(tones, f4)[t.rng.choice(len(tones), n, p=np.array(wts)/np.sum(wts))]; c = c*(1+np.clip(t.rng.normal(0, spread, (n, 1)), -2*spread, 2*spread))*(1+t.rng.normal(0, .005, (n, 3))); return c.astype(f4)[i]
def _grime(t, e, w=.012): return np.exp(-np.maximum(e, 0)/w)
@layer('paving_granite', 2.4, 'ground', porous=.65)
def paving_granite(t):
    spec = [(.3, [.6]*4, .3*(k % 2)) for k in range(8)]; i, e, lx, ly, cw, ch, n = t.rows(spec); j = .0025; slab = smooth(j, j+.0022, e)
    g, mica = t.granite((1.10, 1.07, 1.03), (.86, .85, .84), (.30, .29, .29), .10, .0034); tone = _slab_tone(t, i, n, [(.47, .455, .43), (.41, .40, .385), (.335, .333, .33), (.27, .272, .275)], [9, 9, 4, 2], .045); col = g*tone
    lift = t.pick(i, n, -.35, .35); tilt = t.pick(i, n, -.5, .5)*(lx/cw-.5)+t.pick(i, n, -.5, .5)*(ly/ch-.5); micro = .16*t.noise(.006, .0025, .2)+.10*t.band(.012)-.12*mica; h = slab*(3+lift+tilt+micro)-(1-slab)*(2.0-.3*t.noise(.01, .003))
    chip = smooth(1.3, 1.8, t.noise(.03, .006, .5))*np.exp(-np.maximum(e-j, 0)/.004); h = h-chip*1.6; joint = mix(A(.16, .152, .14), A(.085, .08, .073), smooth(-1, 1, t.noise(.15, .01))); col = mix(joint, col, slab)
    dirt = smooth(-.4, 2.0, t.noise(1.0, .03, .7)); col = mix(col, A(.17, .16, .145), (.16*dirt+.30*_grime(t, e-j, .010)*slab*(.5+.5*smooth(-1, 1, t.noise(.2, .02))))[..., None][..., 0])
    gum = t.spots(34, .007, .016, squash=.25); gd = t.rng.random(); gum = np.clip(t.warp(gum, .002*t.noise(.012, .004), .002*t.noise(.012, .004)), 0, 1); col = mix(col, A(.105, .100, .095), gum*.62); h = h+.35*smooth(.2, .5, gum)
    drop = t.spots(20, .015, .05, squash=.4); drop = t.blur(t.warp(drop, .012*t.noise(.05, .01), .012*t.noise(.05, .01)), .006); col = rgb(col, 1-.13*drop)
    r = .66+.05*t.noise(.3, .02)-.14*mica+.16*(1-slab)-.10*gum-.05*dirt; return dict(col=col, h=h, rough=r, ao=np.clip(t.cavity(h, .005, .16), 0, 1), q=(88, 86, 80))
@layer('paving_tile', 1.2, 'ground', porous=.75)
def paving_tile(t):
    # herringbone of 100 x 200 mm blocks
    a = .1; u, v = np.floor(t.X/a).astype(int), np.floor(t.Y/a).astype(int); fx, fy = t.X-u*a, t.Y-v*a; k = (u-v) % 4; hor = k < 2; x0 = np.where(hor, u-(k == 1), u); y0 = np.where(hor, v, v-(k == 2)); lx = t.X-x0*a; ly = t.Y-y0*a
    w = np.where(hor, 2*a, a); hh = np.where(hor, a, 2*a); e = np.minimum(np.minimum(lx, w-lx), np.minimum(ly, hh-ly)); i = (x0 % 12)*12+(y0 % 12)
    j = .0018; s = smooth(j, j+.004, e); tone = _slab_tone(t, i, 144, [(.31, .285, .25), (.26, .245, .225), (.36, .325, .28), (.21, .20, .19)], [6, 6, 3, 3], .07); d, c, n = t.cells(.004); sp = t.pick(c[..., 0], n, .72, 1.28); col = rgb(tone, sp*(1+.06*t.noise(.1, .01)))
    h = s*(2.6+t.pick(i, 144, -.4, .4)+.35*t.noise(.006, .002, .1))-(1-s)*1.5; g = _grime(t, e, .007)*.4+.18*smooth(0, 2, t.noise(.6, .02)); col = mix(col, A(.12, .112, .10), g); col = mix(A(.13, .12, .105), col, s); gum = t.spots(10, .006, .013); col = mix(col, A(.09, .086, .082), gum*.6)
    return dict(col=col, h=h, rough=.8+.05*t.noise(.1, .01)-.1*gum, ao=t.cavity(h, .005, .16))
@layer('paving_sett', 1.5, 'ground', porous=.5)
def paving_sett(t):
    rw = t.rng.uniform(.088, .108, 15); spec = []
    for k in range(15): ws = t.rng.uniform(.08, .17, 12); spec.append((rw[k], ws, t.rng.uniform(0, .1)))
    i, e, lx, ly, cw, ch, n = t.rows(spec, .0022); j = .0045+.0012*t.noise(.05, .01); s = smooth(0, .009, e-j); tone = _slab_tone(t, i, n, [(.215, .175, .160), (.185, .165, .160), (.255, .205, .175), (.165, .150, .150), (.235, .165, .130)], [6, 6, 4, 4, 2], .09)
    band = t.warp(t.noise(.02, .003, .5, 4.), t.pick(i, n, -.3, .3), t.pick(i, n, -.3, .3)); ph = smooth(1.35, 1.7, t.band(.003)); col = rgb(tone, 1+.12*band+.07*t.noise(.012, .003)); col = mix(col, A(.42, .36, .32), ph*.45)
    dome = np.clip(1-((lx/cw-.5)**2*2.2+(ly/ch-.5)**2*2.2), 0, 1); f = t.warp(t.noise(.05, .006, .9), t.pick(i, n, -.4, .4), t.pick(i, n, -.4, .4)); h = s*(4.5+2.2*dome+.55*f+t.pick(i, n, -.8, .8)+.15*t.noise(.006, .002))
    joint = rgb(A(.13, .118, .10), 1+.25*t.noise(.006, .002, .1)); col = mix(joint, col, s); col = mix(col, A(.12, .108, .092), _grime(t, e-j, .01)*.35*s); r = .62-.12*smooth(5.5, 7, h)+.22*(1-s)+.04*f
    return dict(col=col, h=h, rough=r, ao=t.cavity(h, .008, .09), q=(88, 86, 80))
@layer('kerb_granite', 1.2, 'ground', porous=.6)
def kerb_granite(t):
    g, mica = t.granite((1.12, 1.09, 1.05), (.82, .81, .80), (.22, .22, .22), .11, .0036); e = np.minimum(t.X, t.w-t.X); s = smooth(.0025, .006, e); peck = t.noise(.009, .003, .1); col = rgb(g*A(.40, .388, .37), 1+.05*t.noise(.25, .01)+.04*peck)
    dirt = smooth(-.3, 1.8, t.noise(.5, .012, .6)); col = mix(col, A(.16, .148, .13), .34*dirt); col = mix(A(.11, .10, .09), col, s); sc = t.lines(9, .16, .004, .08, .02, 0, 0.); sc = t.blur(sc, .0015)*smooth(-.2, .8, t.noise(.03, .004, .3)); col = mix(col, A(.055, .053, .052), sc*.7); chip = smooth(1.75, 2.2, t.noise(.04, .006, .6)); col = rgb(col, 1+.16*chip)
    h = s*3+(.32*peck+.2*t.noise(.04, .01)-.12*mica-1.1*chip)*s; return dict(col=col, h=h, rough=.74+.05*peck-.1*mica-.1*sc, ao=t.cavity(h, .004, .2))
def _tactile(t, bars):
    b = .3; fx, fy = t.X % b, t.Y % b; e = np.minimum(np.minimum(fx, b-fx), np.minimum(fy, b-fy)); s = smooth(.0012, .004, e)
    if bars: p = b/4; q = np.abs((fx % p)-p/2); endd = np.maximum(np.abs(fy-b/2)-.125, 0); r = np.hypot(np.maximum(q-.006, 0), endd); up = 1-smooth(.003, .0095, r)
    else: p = b/5; r = np.hypot((fx % p)-p/2, (fy % p)-p/2); up = 1-smooth(.006, .0115, r)
    i = (np.floor(t.X/b)+2*np.floor(t.Y/b)).astype(int) % 4; base = A(.60, .36, .035)*(1+t.pick(i, 4, -.08, .06))[..., None]; w = t.noise(.03, .004, .4); grit = t.noise(.004, .0015, .1); col = rgb(base, 1+.05*grit+.05*w); wear = up*smooth(-.3, 1.3, w); col = mix(col, A(.50, .36, .12), wear*.55)
    dirt = (1-up)*smooth(-1.2, 1.6, t.noise(.2, .01, .5)); col = mix(col, A(.19, .135, .055), dirt*.5); ring = np.exp(-np.abs(r-.0125)/.003)*(1-up); col = rgb(col, 1-.25*ring); col = mix(A(.10, .085, .06), col, s); gum = t.spots(3, .006, .012); col = mix(col, A(.09, .08, .07), gum*.6)
    h = s*(1.5+5*up*(1-.12*smooth(0, 1.5, w))+.12*grit); return dict(col=col, h=h, rough=.72+.05*w-.12*wear+.08*dirt, ao=np.clip(t.cavity(h, .006, .13), 0, 1))
@layer('tactile', .6, 'ground', porous=.35, note='warning dots, 2 x 2 blocks of 300 mm')
def tactile(t): return _tactile(t, False)
@layer('tactile_bar', .6, 'ground', porous=.35, note='guiding bars, run along v; 2 x 2 blocks of 300 mm')
def tactile_bar(t): return _tactile(t, True)
@layer('grate', .5, 'ground', metal=1., porous=0.)
def grate(t):
    p = .5/20; q = np.abs((t.X % p)-p/2); bar = 1-smooth(.0032, .0042, q); c = .125; qy = np.abs((t.Y % c)-c/2); cross = 1-smooth(.003, .0042, qy); e = np.minimum(t.Y, t.h-t.Y); frame = 1-smooth(.0045, .0055, e); m = np.maximum(np.maximum(bar, cross), frame); h = np.where(frame > .5, 20., np.maximum(bar*20, cross*17.5)); h = np.maximum(h, 0)
    w = t.noise(.05, .003, .4); rust = smooth(.7, 1.9, w+.3*t.noise(.01, .002)); zinc = rgb(A(.40, .41, .42), 1+.13*t.noise(.012, .002, .3)); col = mix(zinc, A(.16, .075, .035), rust*.7); hole = rgb(A(.018, .017, .015), 1+.4*t.noise(.03, .004)); col = mix(hole, col, m); nub = (np.abs((t.Y % .0125)-.00625) < .002)*bar
    return dict(col=col, h=h*.35+nub*.5, rough=.42+.12*w*m+.35*(1-m)+.25*rust, ao=np.clip(m+.12, 0, 1), b=m*(1-.8*rust))
def _hair(t, n, l, w): return t.lines(n, l, w, .35, .012, .03)
@layer('concrete', 3, 'ground', porous=.85)
def concrete(t):
    cl, md, fi = t.noise(1.6, .1, .8), t.noise(.3, .02, .6), t.noise(.02, .005, .2); base = rgb(A(.315, .305, .285), 1+.08*cl+.05*md+.05*fi); st = smooth(.6, 2, t.noise(.7, .03, .7)); base = mix(base, A(.19, .18, .162), st*.45); d, c, n = t.cells(.012); ag = smooth(.75, .9, t.pick(c[..., 0], n, 0, 1))*(1-smooth(.003, .0045, d[..., 0]))*smooth(.2, 1.2, md); base = mix(base, rgb(A(.24, .225, .2), 1+.4*t.pick(c[..., 0], n, -1, 1)), ag*.8)
    cr = _hair(t, 5, 1.1, .0018); base = rgb(base, 1-.6*cr); pin = t.spots(260, .0012, .004); h = .35*fi+.25*md-1.1*pin-1.6*cr+.15*ag; base = rgb(base, 1-.45*pin); dr = t.spots(26, .006, .03, squash=.4); dr = t.warp(dr, .008*md, .008*cl); base = rgb(base, 1-.25*t.blur(dr, .003)); return dict(col=base, h=h, rough=.80+.05*md-.08*st, ao=np.clip(1-.5*pin-.6*cr, 0, 1))
def _line(t, c, dirtc):
    h0, a, hole = _asphalt(t, (.115, .112, .106), (.042, .042, .043), .75, .9, 0); lum = h0/1.4; w = t.noise(.10, .006, .35); f = t.noise(.02, .003, .3); gone = smooth(1.5, 2.1, w*.80+f*.45+.85*smooth(.7, 1.35, h0)+.05); d, i, n = t.cells(.055, .5, 2, (.008*t.noise(.03, .004), .008*t.noise(.03, .004))); net = 1-smooth(.0004, .0016, np.abs(d[..., 1]-d[..., 0])); net = net*smooth(.1, 1.1, t.noise(.2, .03)); gone = np.maximum(gone, net*.85); paint = 1-gone
    p = rgb(A(*c), 1+.035*t.noise(.1, .01)+.03*t.noise(.006, .002, .1)); p = mix(p, A(*dirtc), .16+.24*smooth(-.4, 1.8, t.noise(.3, .01, .5))); tyre = smooth(.4, 1.9, t.noise(.12, .01, .6, 5., 1.)); p = mix(p, A(.10, .097, .093), tyre*.30); col = mix(a, p, paint); h = h0*(1-.55*paint)+paint*1.3+.10*t.noise(.004, .002, .1)*paint; return dict(col=col, h=h, rough=.62*paint+.85*gone+.05*f, ao=np.clip(1-.35*gone*(1-lum), 0, 1), q=(88, 86, 80))
@layer('line_white', 1., 'ground', porous=.25)
def line_white(t): return _line(t, (.72, .715, .69), (.33, .315, .285))
@layer('line_yellow', 1., 'ground', porous=.25)
def line_yellow(t): return _line(t, (.68, .40, .035), (.30, .20, .07))
# ---------------------------------------------------------------- walls
def _streak(t, x=.03, y=.9): a = t.noise(y, .004, .5, y/x*.2+1, 1.)if False else None
def rain(t, fine=.012, long=1.2):
    """run-down marks: fine across, long downwards"""
    k = np.exp(-(t.ky[:, None]*long)**2*.8); s = np.exp(-(t.kx[None]*fine)**2*1.2)/np.maximum(t.kx[None], .4)**.6*(t.kx[None] > 0); ph = t.rng.standard_normal((t.R, t.R//2+1))+1j*t.rng.standard_normal((t.R, t.R//2+1)); n = np.fft.irfft2(ph*k*s, (t.R, t.R)); return (n/n.std()).astype(f4)
def below(t, ly, ch, reach): return np.exp(-np.maximum(ch-ly, 0)/reach)          # near the top edge of a stone: dirt washed out of the joint above
def _clad(t, spec, j, depth, wob=0.):
    i, e, lx, ly, cw, ch, n = t.rows(spec, wob); s = smooth(j, j+.0016, e); return i, e, lx, ly, cw, ch, n, s
@layer('stone_light', 2.4, 'wall', porous=.55)
def stone_light(t):
    i, e, lx, ly, cw, ch, n, s = _clad(t, [(.6, [1.2, 1.2], .6*(k % 2)) for k in range(4)], .004, 8); g, m = t.granite((1.10, 1.075, 1.03), (.90, .885, .86), (.42, .40, .38), .06, .0032); tone = _slab_tone(t, i, n, [(.50, .475, .435), (.47, .45, .42), (.53, .50, .455)], [3, 3, 2], .02); cl = t.warp(t.noise(.5, .04, .9, .5), t.pick(i, n, -1, 1), t.pick(i, n, -1, 1)); col = rgb(g*tone, 1+.035*cl)
    rn = rain(t, .010, 1.0); d = smooth(.2, 2.2, rn)*(.35+.65*below(t, ly, ch, .22)); col = mix(col, A(.24, .225, .20), d*.26); col = mix(col, A(.22, .205, .18), _grime(t, e-.004, .012)*.20); joint = A(.050, .048, .046); col = mix(joint, col, s); h = s*8+(t.pick(i, n, -.35, .35)+.05*t.noise(.005, .002, .1)+.10*t.noise(.4, .1)-.04*m)*s; return dict(col=col, h=h*.7, rough=.52+.05*cl+.10*d-.08*m+.3*(1-s), ao=np.clip(.35+.65*s, 0, 1)*np.clip(1-.25*_grime(t, e-.004, .004), 0, 1))
@layer('stone_dark', 2.4, 'wall', porous=.15)
def stone_dark(t):
    i, e, lx, ly, cw, ch, n, s = _clad(t, [(.8, [1.2, 1.2], 0) for k in range(3)], .003, 6); g, m = t.granite((1.5, 1.45, 1.45), (.75, .75, .78), (.25, .25, .27), .30, .0034); bl = smooth(1.5, 2.1, t.band(.004)); tone = _slab_tone(t, i, n, [(.052, .052, .054), (.046, .047, .050), (.060, .058, .058)], [3, 3, 2], .03); col = rgb(g*tone, 1.); col = mix(col, A(.17, .175, .19), bl*.35); d = smooth(.4, 2.2, rain(t, .008, 1.3)); col = mix(col, A(.13, .125, .115), d*.09+.10*_grime(t, e-.003, .008)); col = mix(A(.022, .022, .022), col, s)
    w = t.noise(.6, .08, .9); h = s*6+(t.pick(i, n, -.25, .25)+.05*w)*s; return dict(col=col, h=h*.7, rough=.13+.03*w+.10*d+.5*(1-s)+.12*_grime(t, e-.003, .01), ao=np.clip(.4+.6*s, 0, 1))
@layer('stone_warm', 2.4, 'wall', porous=.7)
def stone_warm(t):
    i, e, lx, ly, cw, ch, n, s = _clad(t, [(.6, [1.2, 1.2], .6*(k % 2)) for k in range(4)], .0035, 8); ox, oy = t.pick(i, n, -1.2, 1.2), t.pick(i, n, -1.2, 1.2); wv = t.warp(t.noise(.5, .05, 1.), ox, oy); lam = t.warp(t.noise(.05, .003, .5, 12., 1.), ox, oy+.018*wv); pit = smooth(1.75, 2.2, t.warp(t.noise(.012, .002, .3, 2.6, 1.), ox, oy)+.40*lam); tone = _slab_tone(t, i, n, [(.50, .405, .29), (.47, .385, .285), (.53, .44, .33)], [3, 3, 2], .025); col = rgb(tone, 1+.085*lam+.03*wv+.02*t.noise(.01, .003)); col = mix(col, A(.55, .47, .37), smooth(.8, 2, lam)*.3); col = rgb(col, 1-.42*pit)
    d = smooth(.2, 2.2, rain(t, .010, 1.0))*(.35+.65*below(t, ly, ch, .2)); col = mix(col, A(.22, .185, .14), d*.24+.18*_grime(t, e-.0035, .012)); col = mix(A(.055, .048, .040), col, s); h = (s*8+(t.pick(i, n, -.3, .3)+.05*lam-1.0*pit+.03*t.noise(.004, .002))*s)*.7; return dict(col=col, h=h, rough=.50+.04*lam+.25*pit+.1*d+.3*(1-s), ao=np.clip((.35+.65*s)*(1-.45*pit), 0, 1))
@layer('granite_rough', 1.5, 'wall', porous=.6)
def granite_rough(t):
    i, e, lx, ly, cw, ch, n = t.rows([(.375, [.75, .75], .375*(k % 2)) for k in range(4)]); s = smooth(.004, .010, e); ox, oy = t.pick(i, n, -1, 1), t.pick(i, n, -1, 1); f = t.warp(t.noise(.35, .012, .9), ox, oy); fac = -np.abs(t.warp(t.noise(.12, .006, .5), ox, oy))+.8; bev = smooth(.004, .055, e); g, m = t.granite((1.12, 1.08, 1.03), (.84, .83, .82), (.25, .25, .25), .10, .0036)
    h = s*4+bev*(9+3.2*f+2.2*fac)+.35*t.noise(.008, .002, .2)*s; tone = _slab_tone(t, i, n, [(.40, .385, .36), (.36, .35, .335), (.43, .405, .37)], [3, 3, 2], .04); col = rgb(g*tone, 1+.04*f); dirt = np.clip((t.blur(h, .02)-h)/3, 0, 1); col = mix(col, A(.14, .13, .11), dirt*.45+.18*smooth(.3, 2, rain(t, .012, .8))); col = mix(A(.15, .14, .125), col, s); return dict(col=col, h=h, rough=.80-.08*m+.04*t.noise(.05, .01), ao=t.cavity(h, .015, .07))
def _tiles(t, nx, ny, off, j, tones, wts, spread, bow, gl, joint, edge=.0016, grit=.02):
    i, e, lx, ly, cw, ch, n = t.rows([(1., [1.]*nx, (t.w/nx)*off*(k % 2)) for k in range(ny)]); s = smooth(j, j+edge, e); tone = _slab_tone(t, i, n, tones, wts, spread); fl = t.noise(.03, .003, .4); col = rgb(tone, 1+grit*fl+.05*(ly/ch-.5)*t.pick(i, n, -1, 1)); tl = t.pick(i, n, -1, 1)*(lx/cw-.5)*bow+t.pick(i, n, -1, 1)*(ly/ch-.5)*bow+t.pick(i, n, -.5, .5)*bow; r = gl+t.pick(i, n, -.04, .06)+.03*fl; jn = rgb(A(*joint), 1+.10*t.noise(.01, .002, .2)+.12*t.noise(.4, .05)); return i, e, lx, ly, cw, ch, n, s, col, tl, r, jn
@layer('tile_white', 1., 'wall', porous=.2)
def tile_white(t):
    i, e, lx, ly, cw, ch, n, s, col, tl, r, jn = _tiles(t, 10, 20, 0, .0025, [(.62, .605, .57), (.59, .58, .55), (.65, .635, .60)], [3, 3, 2], .022, .45, .17, (.36, .345, .32)); d = smooth(.1, 2.1, rain(t, .010, .7)); col = mix(col, A(.27, .245, .205), d*.22+.22*_grime(t, e-.0025, .004)); jn = rgb(jn, 1-.45*d); cz = t.lines(3, .1, .0008, .3, .01); col = rgb(col, 1-.35*cz); col = mix(jn, col, s); h = s*(1.8+tl)+.12*t.noise(.004, .002, .1)*(1-s); return dict(col=col, h=h, rough=mix(A(.88)[0]*np.ones_like(s), r+.18*d, s), ao=np.clip(.62+.38*s, 0, 1))
@layer('tile_brown', 1.2, 'wall', porous=.35)
def tile_brown(t):
    i, e, lx, ly, cw, ch, n, s, col, tl, r, jn = _tiles(t, 5, 18, .5, .0035, [(.175, .098, .062), (.145, .082, .055), (.21, .125, .078), (.115, .068, .050)], [5, 5, 3, 2], .08, .7, .34, (.20, .185, .165), .002, .07); sp = smooth(1.1, 1.9, t.band(.003)); col = mix(col, A(.05, .035, .03), sp*.35); d = smooth(.2, 2.2, rain(t, .012, .8)); col = mix(col, A(.24, .215, .185), d*.12); lime = smooth(1.6, 2.6, rain(t, .010, .35))*below(t, ly, ch, .03); col = mix(col, A(.42, .40, .36), lime*.25); col = mix(rgb(jn, 1-.3*d), col, s); h = s*(3+tl+.18*t.noise(.008, .002, .3))+.2*t.noise(.004, .002, .1)*(1-s); return dict(col=col, h=h, rough=mix(np.full_like(s, .9), r+.10*d, s), ao=np.clip(.5+.5*s, 0, 1))
@layer('terracotta', 1.2, 'wall', porous=.6)
def terracotta(t):
    i, e, lx, ly, cw, ch, n = t.rows([(.3, [.6, .6], 0) for k in range(4)]); s = smooth(.003, .0055, e); gr = .5+.5*np.cos(2*np.pi*t.Y/.02); gr = smooth(.10, .55, gr); tone = _slab_tone(t, i, n, [(.42, .205, .115), (.38, .185, .105), (.46, .235, .135)], [3, 3, 2], .035); f = t.noise(.06, .003, .4, 3., 1.); col = rgb(tone, (1+.05*f+.04*t.noise(.006, .002, .1))*(.82+.18*gr)); d = smooth(.2, 2.2, rain(t, .012, .8)); col = mix(col, A(.15, .10, .072), d*.24+.12*(1-gr)); col = mix(A(.035, .028, .024), col, s); h = s*(6+1.6*gr+t.pick(i, n, -.3, .3)+.08*t.noise(.004, .002, .1)); return dict(col=col, h=h*.8, rough=.68+.05*f+.06*d, ao=np.clip((.35+.65*s)*(.75+.25*gr), 0, 1))
@layer('brick_red', 1.2, 'wall', porous=.8)
def brick_red(t):
    spec = [(1., [1.]*5, .0) if k % 2 == 0 else (1., [1.]*10, .06) for k in range(18)]; i, e, lx, ly, cw, ch, n = t.rows(spec, .0011); j = .0045+.0012*t.noise(.03, .006); s = smooth(0, .0035, e-j); tone = _slab_tone(t, i, n, [(.245, .088, .052), (.205, .076, .048), (.285, .112, .066), (.150, .062, .046), (.095, .050, .044)], [6, 6, 4, 3, 1.4], .10); f, g = t.noise(.05, .003, .5), t.noise(.007, .002, .2); col = rgb(tone, 1+.12*f+.07*g); fire = smooth(.7, 1.6, t.warp(t.noise(.12, .01, .8), t.pick(i, n, -.5, .5), t.pick(i, n, -.5, .5))); col = mix(col, A(.085, .05, .045), fire*.38)
    chip = smooth(1.5, 1.9, t.noise(.03, .004, .5)+.6*np.exp(-np.maximum(e-j, 0)/.005)); col = mix(col, A(.32, .135, .08), chip*.6); mort = rgb(A(.185, .168, .145), 1+.10*g+.12*t.noise(.3, .02)); col = mix(mort, col, s); soot = smooth(-1.4, 2.2, t.noise(.35, .02, .7)*.8+rain(t, .02, .8)*.5); col = mix(col, A(.045, .038, .034), soot*.36); lime = smooth(1.15, 2.4, rain(t, .012, .5)+.4*t.noise(.1, .006)); lime = lime*(.55+.45*(1-s)); col = mix(col, A(.42, .395, .35), lime*.17)
    h = s*(4.2+t.pick(i, n, -.8, .8)+.35*f+.35*g-2.2*chip)+(1-s)*(.9+.4*t.noise(.008, .002, .2))+.25*lime; return dict(col=col, h=h, rough=np.clip(.86+.04*g-.05*soot, 0, 1), ao=t.cavity(h, .006, .16), q=(88, 86, 80))
@layer('plaster', 3, 'wall', porous=.7)
def plaster(t):
    a, b, f = t.noise(1.4, .15, .8), t.noise(.12, .015, .6), t.noise(.009, .003, .1); col = rgb(A(.52, .495, .45), 1+.03*a+.025*b+.02*f); d = smooth(0, 2.2, rain(t, .014, 1.6)); col = mix(col, A(.25, .235, .205), d*.28+.12*smooth(.3, 2, a)); cr = _hair(t, 5, .8, .0014); col = rgb(col, 1-.4*cr); return dict(col=col, h=.55*f+.4*b-.8*cr, rough=.86+.03*b, ao=np.clip(1-.4*cr-.04*np.maximum(-f, 0), 0, 1), q=(84, 82, 80))
@layer('concrete_board', 2.4, 'wall', porous=.8)
def concrete_board(t):
    i, e, lx, ly, cw, ch, n = t.rows([(.12, [2.4], 0)]*20); ox = t.pick(i, n, 0, 2.4); gr = t.warp(t.noise(.03, .0022, .4, 22., 1.), ox, t.pick(i, n, -.5, .5)); step = t.pick(i, n, -.8, .8); col = rgb(A(.30, .292, .275), 1+t.pick(i, n, -.07, .07)+.055*gr+.05*t.noise(.8, .05, .8)); fin = np.exp(-ly/.0022); hx, hy = (t.X % .6)-.3, (t.Y % .6)-.3; r = np.hypot(hx, hy); hole = 1-smooth(.0125, .0145, r); ring = np.exp(-np.abs(r-.0165)/.002); pin = t.spots(210, .0015, .006); d = smooth(.1, 2.2, rain(t, .012, 1.4)); run = np.exp(-np.abs(hx+.003*t.noise(.1, .02))/.007)*np.where(hy < 0, np.exp(hy/.12), 0); col = mix(col, A(.12, .115, .105), d*.34+.28*run); col = rgb(col, 1-.55*pin-.5*hole-.12*ring); h = 6+step+.42*gr+.7*fin-9*hole-1.8*pin; return dict(col=col, h=h, rough=.82+.04*gr, ao=np.clip(1-.5*hole-.45*pin, 0, 1))
@layer('concrete_panel', 2., 'wall', porous=.75, note='cast barrier: smooth steel form, seam at u = 0, tyre marks run along u')
def concrete_panel(t):
    cl, md, f = t.noise(1.2, .08, .9), t.noise(.2, .015, .7), t.noise(.012, .003, .2); col = rgb(A(.385, .378, .36), 1+.055*cl+.035*md+.02*f); pour = smooth(.3, 1.6, t.noise(.4, .02, .8, 4., 1.)); col = rgb(col, 1-.07*pour); pin = np.maximum(t.spots(900, .0009, .0035, squash=.35), t.spots(70, .003, .0075, squash=.45)); e = np.minimum(t.X, t.w-t.X); seam = np.exp(-e/.0018); d = smooth(.15, 2.3, rain(t, .010, .8)); col = mix(col, A(.17, .162, .148), d*.25); rust = smooth(2.1, 2.9, rain(t, .007, .25)); col = mix(col, A(.30, .17, .085), rust*.35)
    rub = np.zeros_like(cl)
    for w, k, n in ((.022, .9, 7), (.007, .8, 12), (.045, .45, 4)): q = t.blur(t.lines(n, .75, w, .02, .03, 0, 0., 1), w*.16); rub = np.maximum(rub, k*q)
    rub = rub*smooth(-.9, .7, t.noise(.05, .004, .4, 6., 1.)); col = mix(col, A(.045, .044, .044), rub*.62); col = rgb(col, 1-.62*pin-.35*seam); chip = smooth(2.2, 2.6, t.noise(.05, .005, .6)); col = mix(col, A(.43, .41, .375), chip*.6); h = 3+.10*f+.22*md-1.5*pin+.7*seam-1.6*chip; return dict(col=col, h=h, rough=np.clip(.72+.05*md+.05*d-.20*rub, 0, 1), ao=np.clip(1-.5*pin, 0, 1))
@layer('metal_panel', 2.4, 'wall', metal=1., porous=0.)
def metal_panel(t):
    i, e, lx, ly, cw, ch, n = t.rows([(.8, [1.2, 1.2], 0)]*3); s = smooth(.005, .0065, e); f = t.noise(.02, .003, .3); col = rgb(A(.62, .625, .63), 1+t.pick(i, n, -.035, .035)+.012*f); d = smooth(.1, 2.2, rain(t, .008, 1.2))*(.4+.6*below(t, ly, ch, .3)); col = mix(col, A(.26, .25, .235), d*.22+.18*_grime(t, e-.006, .01)); col = mix(A(.030, .030, .031), col, s); oil = t.noise(.5, .12, 1.); h = s*4+(.10*oil+t.pick(i, n, -.4, .4)*(lx/cw-.5)+t.pick(i, n, -.3, .3)*(ly/ch-.5))*s; return dict(col=col, h=h, rough=.36+.015*f+.14*d+.4*(1-s), ao=np.clip(.45+.55*s, 0, 1), b=s*(1-.35*d))
@layer('metal_dark', 1.2, 'wall', metal=1., porous=0.)
def metal_dark(t):
    e = np.minimum(np.minimum(t.X, t.w-t.X), np.minimum(t.Y, t.h-t.Y)); s = smooth(.003, .0042, e); br = t.noise(.01, .0015, .1, 1., 40.); col = rgb(A(.105, .096, .088), 1+.07*br+.05*t.noise(.4, .05)); d = smooth(.3, 2.3, rain(t, .008, .9)); col = mix(col, A(.17, .16, .145), d*.22); scr = t.lines(9, .10, .0007, .05, .01); col = mix(col, A(.32, .31, .30), scr*.35); col = mix(A(.012, .012, .012), col, s); return dict(col=col, h=s*2+.015*br-.04*scr+.05*t.noise(.4, .1), rough=.38+.03*br+.13*d-.05*scr+.4*(1-s), ao=np.clip(.5+.5*s, 0, 1), b=s*(1-.4*d))
@layer('metal_perf', .6, 'wall', metal=1., porous=0.)
def metal_perf(t):
    p = .6/40; q = .6/46; r = np.floor(t.Y/q); x = ((t.X+(r % 2)*p/2) % p)-p/2; y = (t.Y % q)-q/2; d = np.hypot(x, y); hole = 1-smooth(.0046, .0052, d); f = t.noise(.05, .003, .5); w = smooth(.4, 2.2, rain(t, .006, .5)); col = rgb(A(.56, .56, .56), 1+.03*f); col = mix(col, A(.25, .235, .21), w*.2+.12*np.exp(-np.maximum(d-.005, 0)/.0012)); col = mix(col, A(.014, .014, .015), hole); return dict(col=col, h=-hole*1.6+.05*f, rough=.36+.03*f+.12*w+.45*hole, ao=1-.8*hole, b=1-hole)
@layer('louver', .6, 'wall', metal=1., porous=0.)
def louver(t):
    p = .05; v = (t.Y % p)/p; blade = v; gap = smooth(.80, .86, v)*(1-smooth(.985, 1., v)); f = t.noise(.1, .003, .5, 5., 1.); dust = smooth(-.5, 2., t.noise(.08, .004, .5))*smooth(.5, .1, v); col = rgb(A(.42, .42, .415), 1+.03*f); col = mix(col, A(.20, .188, .165), dust*.45+.12); col = mix(col, A(.012, .012, .012), gap); h = np.where(gap > .5, -14, -(1-blade)*0+(.8-v)*22)*.55; return dict(col=col, h=t.blur(h, .0006), rough=.42+.04*f+.2*dust+.3*gap, ao=np.clip(1-.85*gap-.45*smooth(.55, .85, v), .08, 1), b=(1-gap)*(1-.5*dust))
@layer('glass_dark', 2., 'wall', porous=0.)
def glass_dark(t):
    w = t.noise(.7, .15, 1.2); d = smooth(.4, 2.3, rain(t, .006, 1.2)); f = t.noise(.004, .002, .1); col = mix(A(.012, .015, .018), A(.10, .10, .095), d*.035); return dict(col=col, h=.10*w+.002*f, rough=.04+.045*d+.008*np.maximum(w, 0), ao=1., q=(84, 84, 80))
# ---------------------------------------------------------------- things
@layer('steel_paint', 1., 'thing', porous=0., note='white, for tint')
def steel_paint(t):
    f, m = t.noise(.004, .0015, .1), t.noise(.3, .02, .7); col = rgb(A(.80, .80, .79), 1+.02*m); d = smooth(.3, 2.3, rain(t, .008, .6)); col = mix(col, A(.36, .33, .29), d*.22); chip = smooth(2.9, 3.1, t.noise(.015, .002, .5)+.45*m); rim = t.blur(chip, .002); col = mix(col, A(.38, .20, .10), np.clip(rim*1.5-chip, 0, 1)*.6); col = mix(col, A(.14, .065, .035), chip); scr = t.lines(8, .08, .0007, .06, .01); col = rgb(col, 1-.25*scr); return dict(col=col, h=.012*f+.03*m-.16*chip-.03*scr, rough=.34+.03*m+.14*d+.35*chip+.1*scr, ao=1.)
@layer('steel_rust', 2., 'thing', porous=.5)
def steel_rust(t):
    a, b, f = t.noise(.6, .02, .7), t.noise(.08, .004, .5), t.noise(.008, .002, .2); rn = rain(t, .010, .8); k = smooth(-1.2, 1.6, .7*a+.5*b+.5*rn); col = mix(A(.095, .048, .030), A(.235, .098, .042), k); col = mix(col, A(.33, .155, .058), smooth(.8, 2.2, b+.5*f)*.6); paint = smooth(.75, 1.05, .9*a-.35*rn+.35*b); pc = rgb(A(.135, .150, .145), 1+.05*b); col = mix(col, pc, paint*.92); edge = np.clip(t.blur(paint, .004)-paint, 0, 1); col = mix(col, A(.05, .03, .022), edge*.9); col = rgb(col, 1+.08*f); h = .35*b*(1-paint)+.25*f*(1-paint)+.45*paint; return dict(col=col, h=h, rough=np.clip(.86-.36*paint+.05*f, 0, 1), ao=np.clip(1-.35*edge, 0, 1), b=paint*0.)
@layer('galvanized', .8, 'thing', metal=1., porous=0.)
def galvanized(t):
    d, i, n = t.cells(.014, .5, 2, (.003*t.noise(.01, .003), .003*t.noise(.01, .003))); tone = t.pick(i[..., 0], n, .82, 1.16); f = t.noise(.004, .0015, .1); w = smooth(.2, 2.2, rain(t, .008, .5)+.4*t.noise(.1, .01)); col = rgb(A(.50, .51, .52), tone*(1+.03*f)); col = mix(col, A(.62, .62, .60), smooth(1.3, 2.4, t.noise(.08, .005, .5))*.4); col = mix(col, A(.24, .225, .20), w*.22); return dict(col=col, h=.012*f+.02*t.noise(.1, .02), rough=.44+.14*(tone-1)+.12*w+.02*f, ao=1., b=1-.4*w)
@layer('chrome', 1., 'thing', metal=1., porous=0.)
def chrome(t): f = t.noise(.2, .01, .6); s = t.lines(20, .12, .0006, .06, .01); return dict(col=rgb(A(.66, .665, .67), 1+.01*f-.12*s), h=.006*t.noise(.2, .05)-.01*s, rough=.09+.03*np.maximum(f, 0)+.12*s, ao=1., b=1., q=(80, 82, 80))
@layer('brass', 1., 'thing', metal=1., porous=0.)
def brass(t): f = t.noise(.25, .01, .6); br = t.noise(.01, .0015, .1, 40., 1.); tar = smooth(-1.6, 2.8, f); return dict(col=mix(rgb(A(.76, .55, .25), 1+.03*br), A(.36, .22, .095), tar*.42), h=.012*br, rough=.24+.04*br+.16*tar, ao=1., b=1-.2*tar)
@layer('plastic', 1., 'thing', porous=0., note='white, for tint')
def plastic(t): f = t.noise(.0035, .0015, .1); m = t.noise(.25, .01, .6); s = t.lines(26, .09, .0008, .1, .01); return dict(col=mix(rgb(A(.80, .80, .795), 1+.012*m-.05*s), A(.42, .40, .36), smooth(.6, 2.4, m)*.12), h=.03*f-.03*s, rough=.42+.03*m+.02*f+.12*s, ao=1., q=(82, 82, 80))
@layer('rubber', .5, 'thing', porous=.05)
def rubber(t): f = t.noise(.003, .001, .1); m = t.noise(.12, .005, .6); s = t.lines(24, .07, .001, .12, .006); return dict(col=mix(rgb(A(.030, .029, .029), 1+.08*f), A(.115, .107, .096), smooth(-1.8, 3., m)*.26+.25*s), h=.05*f+.08*m-.10*s, rough=.76+.05*m+.03*f, ao=1.)
@layer('wood', 1.5, 'thing', porous=.6)
def wood(t):
    i, e, lx, ly, cw, ch, n = t.rows([(.15, [1.5], t.rng.uniform(0, 1.5)) for k in range(10)]); s = smooth(.0012, .003, np.minimum(ly, ch-ly)); ox, oy = t.pick(i, n, 0, 1.5), t.pick(i, n, 0, 1.5); wv = t.warp(t.noise(.15, .02, 1.1, 6., 1.), ox, oy); ring = .5+.5*np.sin(2*np.pi*(ly/.011+1.6*wv)); fib = t.warp(t.noise(.01, .0014, .3, 40., 1.), ox, oy); tone = _slab_tone(t, i, n, [(.33, .185, .092), (.29, .162, .082), (.37, .215, .11)], [3, 3, 2], .06); col = rgb(tone, .80+.26*ring+.09*fib); col = mix(col, A(.20, .175, .145), smooth(0, 2.4, t.noise(.6, .02, .6))*.22); col = mix(A(.03, .021, .014), col, s); return dict(col=col, h=s*2.2+(.14*ring+.10*fib+t.pick(i, n, -.2, .2))*s, rough=.58+.06*fib+.06*ring, ao=np.clip(.45+.55*s, 0, 1))
@layer('fabric', .6, 'thing', porous=.7, note='white, for tint')
def fabric(t):
    p = .6/200; a = np.sin(np.pi*t.X/p); b = np.sin(np.pi*t.Y/p); ck = ((np.floor(t.X/p)+np.floor(t.Y/p)) % 2); up = np.where(ck > 0, np.abs(a), np.abs(b)); f, m = t.noise(.02, .0015, .2, 1., .2)+t.noise(.02, .0015, .2, .2, 1.), t.noise(.2, .02, .8); return dict(col=rgb(A(.76, .75, .73), (.80+.2*up)*(1+.03*f+.02*m)), h=.22*up+.05*f+.25*m, rough=.90, ao=.7+.3*up)
@layer('corrugated', 1., 'thing', metal=1., porous=0.)
def corrugated(t):
    p = 1/13; c = .5+.5*np.cos(2*np.pi*t.X/p); rn, b = rain(t, .008, .6), t.noise(.1, .004, .5); rust = smooth(1., 2.2, rn*.8+b*.7); col = rgb(A(.42, .43, .435), 1+.06*b); col = mix(col, A(.22, .205, .18), smooth(.2, 2, rn)*.3); col = mix(col, A(.22, .10, .045), rust*.75); scx, scy = (t.X % (2*p))-p, (t.Y % .5)-.25; sc = np.hypot(scx, scy); scr = 1-smooth(.0045, .0055, sc); col = mix(col, A(.17, .085, .045), np.exp(-np.abs(scx)/.004)*np.where(scy < 0, np.exp(scy/.05), 0)*.55); col = mix(col, A(.30, .30, .30), scr*.8); return dict(col=col, h=18*c+1.6*scr+.05*b, rough=.42+.1*smooth(0, 2, rn)+.3*rust, ao=.62+.38*c, b=1-.85*rust)
@layer('roof', 4., 'thing', porous=.6)
def roof(t):
    f, m, a = t.noise(.01, .004, .1), t.noise(.3, .02, .6), t.noise(1.5, .1, .8); e = np.minimum(t.Y % 1., 1-(t.Y % 1.)); seam = np.exp(-e/.012); col = rgb(A(.235, .245, .24), 1+.05*m+.05*f); pud = smooth(-.6, 1.6, a); ring = np.exp(-((a-.9)/.10)**2)*smooth(-.5, 1, m); col = mix(col, A(.115, .11, .098), pud*.45+.14*ring); moss = smooth(1.0, 3.2, m+.6*a); col = mix(col, A(.07, .085, .035), moss*.4); return dict(col=rgb(col, 1-.18*seam), h=.5*f+1.6*seam+.7*m, rough=.84-.14*pud, ao=1-.15*seam)
@layer('kerb_paint', 1., 'thing', porous=.2, note='white, for tint: painted race kerb')
def kerb_paint(t):
    f, m = t.noise(.006, .002, .1), t.noise(.2, .008, .6); gone = smooth(2.1, 2.5, m+.55*f+.25*t.noise(.05, .004, .4)); col = rgb(A(.74, .735, .715), 1+.025*m); rub = np.maximum(t.blur(t.lines(13, .4, .013, .03, .03, 0, 0., 1), .004), .8*t.blur(t.lines(6, .5, .05, .03, .03, 0, .2, 1), .01))*smooth(-.8, .8, t.noise(.04, .004, .4, 5., 1.)); col = mix(col, A(.075, .073, .072), rub*.5); col = mix(col, A(.30, .28, .25), smooth(.2, 2.3, t.noise(.4, .01, .5))*.25); col = mix(col, A(.24, .235, .22), gone); return dict(col=col, h=.11*f+.3*m*.5-.4*gone, rough=.55+.05*f+.25*gone-.05*rub, ao=1.)
@layer('tarp', 1., 'thing', porous=.1, note='white, for tint')
def tarp(t):
    p = 1/320; w = .5+.5*np.sin(2*np.pi*t.X/p)*np.sin(2*np.pi*t.Y/p); q = t.noise(.22, .012, 1.0, 3.2, 1.); q2 = t.noise(.16, .012, 1.0, 1., 2.6); fold = np.maximum(1-np.abs(q)*2.2, 0)**2+.7*np.maximum(1-np.abs(q2+.2)*2.4, 0)**2; b = t.noise(.35, .03, 1.1); return dict(col=mix(rgb(A(.75, .75, .74), 1+.03*(w-.5)+.02*b), A(.36, .34, .30), smooth(.4, 2.4, t.noise(.3, .01, .6))*.18), h=1.5*fold+2.4*b+.05*w, rough=.46+.04*b, ao=.94+.06*w)
@layer('bark', 1., 'thing', porous=.85)
def bark(t):
    a, b = np.abs(t.noise(.055, .003, .45, 1., 5.)), np.abs(t.noise(.09, .004, .5, 1.3, 3.)); r = smooth(.0, 1.15, a)*(.35+.65*smooth(0, .7, b)); f = t.noise(.012, .0025, .4, 1., 6.); g = t.noise(.02, .002, .2); m = t.noise(.3, .02, .7); col = mix(A(.052, .043, .035), A(.170, .148, .124), smooth(.0, .9, r)); col = rgb(col, 1+.14*f+.09*g+.10*m); col = mix(col, A(.125, .15, .085), smooth(.4, 3., m)*.22); return dict(col=col, h=8*r+.6*f+.4*g, rough=.90, ao=np.clip(.3+.7*smooth(0, .7, r), 0, 1))
# ---------------------------------------------------------------- distant window walls, 12.8 x 14.4 m = 4 x 4 windows
from far import FAR
for _n, _f in FAR.items(): L[_n] = dict(fn=_f, tile=12.8, tile_v=14.4, group='far', metal=0., porous=.3, note='4 x 4 windows, 12.8 x 14.4 m; mask channel B = window pane')
def run(names, R):
    os.makedirs(OUT, exist_ok=True); f = OUT+'/materials.json'
    for n in names:
        q = L[n]; t0 = time.time(); w, h = q['tile'], q.get('tile_v', q['tile']); t = T(w, h, R, zlib.crc32(n.encode()) % 100000); d = q['fn'](t); r = save(n, t, d['col'], d['h'], d['rough'], d.get('ao'), d.get('b', q['metal']), d.get('q', (88, 86, 80)), ngain=d.get('ng', 1.))
        e = dict(tile=w, tile_xy=[w, h], metal=q['metal'], height_mm=r['height_mm'], porous=q['porous'], group=q['group'], a=n+'_a.jpg', n=n+'_n.jpg', m=n+'_m.jpg', albedo=r['albedo'], rough=r['rough'])
        if 'note' in q: e['note'] = q['note']
        with open(OUT+'/.lock', 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); J = json.load(open(f)) if os.path.exists(f) else {}; J[n] = e; J = {k: J[k] for k in [*L, *[k for k in J if k not in L]] if k in J}; json.dump(J, open(f+'.tmp', 'w'), indent=1); os.replace(f+'.tmp', f)
        print(f"{n:16s} {time.time()-t0:5.1f}s h {r['height_mm']:6.2f} mm  albedo {r['albedo']} rough {r['rough']}  {sum(os.path.getsize(f'{OUT}/{n}_{c}.jpg') for c in 'anm')/1024:.0f} KB", flush=True)
if __name__ == '__main__': run(sys.argv[1:] or list(L), int(os.environ.get('R', 2048)))
