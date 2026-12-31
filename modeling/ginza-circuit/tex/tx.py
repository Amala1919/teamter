"""Toolkit for seamless surface pictures. Everything wraps round. Lengths in metres, heights in mm, colours linear.
Row 0 of an array is the TOP of the picture (v = 1)."""
import os, json, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('GINZA_WORK', os.path.join(HERE, '..', '..', 'work', 'ginza-circuit')); OUT = WORK+'/tex'
f4 = np.float32
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4)-.055)
def lin(x): x = np.asarray(x, float); return np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4)
def hexl(h): return lin(np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255.)
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t):
    a, b = np.asarray(a, f4), np.asarray(b, f4)
    if t.ndim == 2 and (a.ndim in (1, 3) or b.ndim in (1, 3)): t = t[..., None]
    return a*(1-t)+b*t
class T:
    """one tile: R pixels square, w x h metres"""
    def __init__(s, w, h=None, R=1024, seed=1):
        s.w, s.h, s.R, s.seed = w, h or w, R, seed; s.rng = np.random.default_rng(seed); s.px = w/R; s.py = s.h/R
        c = (np.arange(R)+.5)/R; s.U, s.V = np.meshgrid(c.astype(f4), (1-c).astype(f4)); s.X, s.Y = s.U*s.w, s.V*s.h
        k = np.fft.fftfreq(R)*R; s.kx = np.fft.rfftfreq(R)*R/s.w; s.ky = k/s.h; s._k = None         # cycles per metre
    def noise(s, big, small=0., beta=1., ax=1., ay=1.):
        """noise with features from `big` down to `small` metres, mean 0, std 1. beta: 0 = all sizes alike, 1 = soft clouds, 2 = very soft. ax, ay > 1 stretch it along x / y"""
        big = max(big, small*7)                                     # a wide range of sizes; narrow bands look like leather
        k = np.hypot(s.kx[None]*ax, s.ky[:, None]*ay).astype(f4); a = np.where(k > 0, (np.maximum(k, 1e-6)*big)**(-1-beta), 0)*(1-np.exp(-(k*big)**4))
        if small: a = a*np.exp(-(k*small)**2*1.5)
        ph = s.rng.standard_normal((s.R, s.R//2+1))+1j*s.rng.standard_normal((s.R, s.R//2+1)); n = np.fft.irfft2(ph*a, (s.R, s.R)); return (n/n.std()).astype(f4)
    def band(s, size, width=.75):
        """noise of one feature size (metres)"""
        k = np.hypot(s.kx[None], s.ky[:, None]); k0 = .5/size; a = np.exp(-((np.log(np.maximum(k, 1e-6)/k0))/width)**2/2)/np.maximum(k, 1e-6)
        ph = s.rng.standard_normal((s.R, s.R//2+1))+1j*s.rng.standard_normal((s.R, s.R//2+1)); n = np.fft.irfft2(ph*a, (s.R, s.R)); return (n/n.std()).astype(f4)
    def blur(s, a, m): return nd.gaussian_filter(a, (m/s.py, m/s.px)+(0,)*(a.ndim-2), mode='wrap')
    def cells(s, size, jitter=.5, k=2, warp=None):
        """Voronoi cells about `size` metres wide: distances to the nearest k centres (m), index, number of cells"""
        nx, ny = max(int(round(s.w/size)), 1), max(int(round(s.h/size)), 1); g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2)+.5+s.rng.uniform(-jitter, jitter, (nx*ny, 2)); p = g*[s.w/nx, s.h/ny] % [s.w, s.h]
        x, y = (s.X, s.Y) if warp is None else (s.X+warp[0], s.Y+warp[1]); q = np.stack([x % s.w, y % s.h], -1).reshape(-1, 2); q = np.minimum(q, [s.w*(1-1e-7), s.h*(1-1e-7)])
        d, i = cKDTree(p, boxsize=[s.w, s.h]).query(q, k=k); return d.reshape(s.R, s.R, k).astype(f4), i.reshape(s.R, s.R, k), len(p)
    def warp(s, a, dx, dy):
        """shift a picture by dx, dy metres (arrays)"""
        r, c = np.meshgrid(np.arange(s.R), np.arange(s.R), indexing='ij'); co = [r-dy/s.py, c+dx/s.px]
        return nd.map_coordinates(a, co, order=1, mode='grid-wrap') if a.ndim == 2 else np.stack([nd.map_coordinates(a[..., i], co, order=1, mode='grid-wrap') for i in range(a.shape[2])], -1)
    def rows(s, spec, wob=0.):
        """courses of stones: spec = [(height, [widths], shift)], from the bottom up. Returns id, distance to the edge of the cell (m), local x, y (m from the cell's lower left), cell w, h, count"""
        hs = np.array([a[0] for a in spec]); hs = hs*s.h/hs.sum(); cy = np.concatenate([[0], np.cumsum(hs)]); X, Y = s.X, s.Y
        if wob: X = (X+wob*s.noise(.3, .02)) % s.w; Y = (Y+wob*s.noise(.3, .02)) % s.h
        r = np.clip(np.searchsorted(cy, Y, 'right')-1, 0, len(spec)-1); id_ = np.zeros((s.R, s.R), int); lx = np.zeros_like(X); cw = np.zeros_like(X); base = 0
        for i, (_, ws, sh) in enumerate(spec):
            m = r == i; ws = np.array(ws, float); ws = ws*s.w/ws.sum(); cx = np.concatenate([[0], np.cumsum(ws)]); x = (X[m]-sh) % s.w; c = np.clip(np.searchsorted(cx, x, 'right')-1, 0, len(ws)-1)
            id_[m] = base+c; lx[m] = x-cx[c]; cw[m] = ws[c]; base += len(ws)
        ly = Y-cy[r]; ch = hs[r]; e = np.minimum(np.minimum(lx, cw-lx), np.minimum(ly, ch-ly)); return id_, e.astype(f4), lx.astype(f4), ly.astype(f4), cw.astype(f4), ch.astype(f4), base
    def pick(s, id_, n, lo, hi, dist='u'):
        """one random number per cell"""
        v = s.rng.uniform(lo, hi, n) if dist == 'u' else s.rng.normal(lo, hi, n); return v[id_].astype(f4)
    def draw(s, fn, up=2):
        """vector drawing that wraps: fn(ImageDraw, ox, oy, scale) is called for the 9 neighbours; pixels = metres*scale, y down. Returns 0..1"""
        q = s.R*up; im = Image.new('L', (q, q)); d = ImageDraw.Draw(im)
        for ox in (-q, 0, q):
            for oy in (-q, 0, q): fn(d, ox, oy, q/s.w)
        return np.asarray(im.resize((s.R, s.R), Image.BOX), f4)/255
    def lines(s, n, length, width, wander=.35, step=.02, branch=.0, dir=None, up=2):
        """n wandering cracks: length and width in metres"""
        L = []
        def walk(x, y, a, l, w):
            p = [(x, y)]; a0 = a
            while l > 0:
                a += s.rng.normal(0, wander); a += .15*(a0-a); x += np.cos(a)*step; y += np.sin(a)*step; l -= step; p.append((x, y))
                if branch and s.rng.random() < branch: walk(x, y, a+s.rng.choice([-1, 1])*s.rng.uniform(.6, 1.3), l*.6, w*.7)
            L.append((p, w))
        for _ in range(n): walk(s.rng.uniform(0, s.w), s.rng.uniform(0, s.h), s.rng.uniform(0, 2*np.pi) if dir is None else dir+s.rng.normal(0, .15), length*s.rng.uniform(.5, 1.3), width*s.rng.uniform(.6, 1.2))
        def fn(d, ox, oy, k):
            for p, w in L: d.line([(ox+x*k, oy+y*k) for x, y in p], fill=255, width=max(int(round(w*k)), 1), joint='curve')
        return s.draw(fn, up)
    def spots(s, n, r0, r1, soft=.25, squash=.25, up=2):
        """n round spots with random grey, radii r0..r1 metres"""
        P = [(s.rng.uniform(0, s.w), s.rng.uniform(0, s.h), r0*(r1/r0)**s.rng.random(), s.rng.uniform(1-squash, 1), int(s.rng.uniform(120, 255))) for _ in range(n)]
        def fn(d, ox, oy, k):
            for x, y, r, q, g in P: d.ellipse([ox+(x-r)*k, oy+(y-r*q)*k, ox+(x+r)*k, oy+(y+r*q)*k], fill=g)
        return s.draw(fn, up)
    def granite(s, pale, grey, black, dark=.07, size=.0042, quartz=.34):
        """mosaic of crystals: feldspar, quartz, mica; returns colour and the mica mask"""
        d, i, n = s.cells(size, .5, 1); i = i.reshape(s.R, s.R); d2, i2, n2 = s.cells(size*2.6, .5, 1); i2 = i2.reshape(s.R, s.R); u = s.rng.random(n); v = s.rng.random(n); w = s.rng.random(n2); cl = s.noise(size*14, size, .4)
        big = (w[i2] < .16) & (d2.reshape(s.R, s.R) < size*1.1); U = u[i]; th = dark*(1+.45*np.clip(cl, -2, 2)); m = (U < th) & ~big; q = (U > 1-quartz) & ~big & ~m; tone = (.90+.20*v)[i].astype(f4)
        col = np.broadcast_to(np.asarray(pale, f4), (s.R, s.R, 3)).copy(); col[q] = np.asarray(grey, f4); col = col*tone[..., None]; col[big] = np.asarray(pale, f4)*1.10; col[m] = np.asarray(black, f4)*(.6+.8*v[i][m])[:, None]; return col, m.astype(f4)
    def cavity(s, h, m, k): return np.clip(1-np.maximum(s.blur(h, m)-h, 0)*k, .15, 1)
def normal(t, h, gain=1.):
    """tangent normal of a height picture in mm (OpenGL: up = green)"""
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*t.px*1000)*gain; gy = (np.roll(h, 1, 0)-np.roll(h, -1, 0))/(2*t.py*1000)*gain; l = 1/np.sqrt(gx*gx+gy*gy+1); return np.stack([-gx*l, -gy*l, l], -1)
def down(a, R):
    k = a.shape[0]//R
    return a if k <= 1 else a.reshape(R, k, R, k, *a.shape[2:]).mean((1, 3))
def save(name, t, col, h, rough, ao=None, b=0., q=(88, 88, 80), RA=1024, RM=512, ngain=1.):
    """write the three pictures; col linear (R,R,3), h mm, rough 0..1, ao 0..1, b = metal or window mask"""
    os.makedirs(OUT, exist_ok=True); R = t.R; f = lambda x: np.broadcast_to(np.asarray(x, f4), (R, R))
    col = np.broadcast_to(np.asarray(col, f4), (R, R, 3)); h = f(h); n = normal(t, h, ngain); k = R//RA
    if k > 1: col, n, rough = down(col, RA), down(n, RA), down(f(rough), RA)
    n = n/np.linalg.norm(n, axis=2, keepdims=True); rough = np.broadcast_to(np.asarray(rough, f4), (RA, RA)) if np.ndim(rough) == 0 else rough
    u8 = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8)
    Image.fromarray(u8(srgb(col))).save(f'{OUT}/{name}_a.jpg', quality=q[0], subsampling=2, optimize=True)
    Image.fromarray(u8(np.stack([n[..., 0]*.5+.5, n[..., 1]*.5+.5, np.clip(rough, .03, 1)], -1))).save(f'{OUT}/{name}_n.jpg', quality=q[1], subsampling=0, optimize=True)
    lo, hi = float(h.min()), float(h.max()); ao = f(1. if ao is None else ao); hh = (h-lo)/max(hi-lo, 1e-6)
    Image.fromarray(u8(down(np.stack([ao, hh, f(b)], -1), RM))).save(f'{OUT}/{name}_m.jpg', quality=q[2], subsampling=0, optimize=True)
    return dict(height_mm=round(hi-lo, 2), albedo=[round(float(x), 3) for x in col.reshape(-1, 3).mean(0)], rough=round(float(np.mean(rough)), 2))
