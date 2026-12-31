"""Atlas sheets of signs. Items are drawn in metres (origin top left, y down), 2 x oversampled, packed in a fixed order.
The packing depends only on (name, w, h, density): do not change those once meshes use the sheet."""
import os, json, zlib, fcntl, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import fonts as F
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('GINZA_WORK', os.path.join(HERE, '..', '..', 'work', 'ginza-circuit')); OUT = WORK+'/tex'
SS = 2; PAD = 4
def hx(c):
    if isinstance(c, str): c = c.lstrip('#'); c = ''.join(2*q for q in c) if len(c) == 3 else c; return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
    return tuple(int(x) for x in c)
class C:
    """canvas of one item"""
    def __init__(s, w, h, dens, bg='#ffffff', seed=0):
        s.w, s.h = w, h; s.k = dens*SS; s.W, s.H = int(round(w*dens))*SS, int(round(h*dens))*SS; s.im = Image.new('RGB', (s.W, s.H), hx(bg)); s.d = ImageDraw.Draw(s.im); s.rng = np.random.default_rng(seed)
    def p(s, v): return v*s.k
    def text(s, x, y, t, font, size, col, a='mm', track=0., fit=None, stroke=0, sc=None): return F.text(s.d, (x*s.k, y*s.k), t, font, size*s.k, hx(col), a, track, fit and fit*s.k, int(round(stroke*s.k)), sc and hx(sc))/s.k
    def vtext(s, x, y, t, font, size, col, pitch=1.08, a='t', fit=None, stroke=0): return F.vtext(s.d, (x*s.k, y*s.k), t, font, size*s.k, hx(col), pitch, a, fit and fit*s.k, int(round(stroke*s.k)))/s.k
    def rect(s, x0, y0, x1, y1, fill=None, line=None, lw=0., r=0.):
        b = [x0*s.k, y0*s.k, x1*s.k-1, y1*s.k-1]
        s.d.rounded_rectangle(b, r*s.k, fill=fill and hx(fill), outline=line and hx(line), width=max(int(round(lw*s.k)), 1) if line else 0)
    def line(s, pts, col, lw): s.d.line([(x*s.k, y*s.k) for x, y in pts], fill=hx(col), width=max(int(round(lw*s.k)), 1), joint='curve')
    def poly(s, pts, col): s.d.polygon([(x*s.k, y*s.k) for x, y in pts], fill=hx(col))
    def disc(s, x, y, r, fill=None, line=None, lw=0.): s.d.ellipse([(x-r)*s.k, (y-r)*s.k, (x+r)*s.k, (y+r)*s.k], fill=fill and hx(fill), outline=line and hx(line), width=max(int(round(lw*s.k)), 1) if line else 0)
    def arc(s, x, y, r, a0, a1, col, lw): s.d.arc([(x-r)*s.k, (y-r)*s.k, (x+r)*s.k, (y+r)*s.k], a0, a1, fill=hx(col), width=max(int(round(lw*s.k)), 1))
    def arr(s): return np.asarray(s.im, np.float32)/255
    def put(s, a): s.im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def grad(s, top, bot, horizontal=False):
        t = np.linspace(0, 1, s.W if horizontal else s.H, dtype=np.float32); t = t[None, :, None] if horizontal else t[:, None, None]; s.put(np.broadcast_to(np.array(hx(top), np.float32)/255*(1-t)+np.array(hx(bot), np.float32)/255*t, (s.H, s.W, 3)))
    def noise(s, sx, sy, amp):
        """soft mottling, multiplies the picture; sx, sy = feature size in metres"""
        nx, ny = max(int(s.w/sx), 1)+2, max(int(s.h/sy), 1)+2; n = Image.fromarray(s.rng.normal(0, 1, (ny, nx)).astype(np.float32)).resize((s.W, s.H), Image.BICUBIC); s.put(s.arr()*(1+amp*np.asarray(n)[..., None]))
    def grain(s, amp=.02, along='x'):
        """wood or brushed grain"""
        a = s.arr(); m = np.zeros((s.H, s.W), np.float32)
        for q, (sa, sb) in enumerate([(.5, .004), (.25, .012), (.8, .05)]):
            sx, sy = (sa, sb) if along == 'x' else (sb, sa); n = Image.fromarray(s.rng.normal(0, 1, (max(int(s.h/sy), 1)+2, max(int(s.w/sx), 1)+2)).astype(np.float32)).resize((s.W, s.H), Image.BICUBIC); m += np.asarray(n)*(.7, .8, .6)[q]
        s.put(a*(1+amp*m[..., None]))
    def wood(s, base='#6b4a2d', along='x', amp=.10): s.put(np.broadcast_to(np.array(hx(base), np.float32)/255, (s.H, s.W, 3))); s.grain(amp, along)
    def metal(s, a='#8c7a55', b='#c9b582', along='x'): s.grad(b, a); s.grain(.018, along)
    def halo(s, fn, col, r=.03, k=.9):
        """light spilling behind letters: fn(canvas) draws them in white on black"""
        t = C(s.w, s.h, s.k/SS, '#000000'); fn(t); g = np.asarray(t.im.filter(ImageFilter.GaussianBlur(r*s.k)), np.float32)/255; g2 = np.asarray(t.im.filter(ImageFilter.GaussianBlur(r*s.k*3)), np.float32)/255; a = s.arr(); s.put(1-(1-a)*(1-np.clip(g*k+g2*k*.7, 0, 1)*np.array(hx(col), np.float32)/255))
    def tubes(s, n=2, amp=.10, vertical=False):
        """uneven light of a light box with n tubes"""
        y = (np.arange(s.W if vertical else s.H)+.5)/(s.W if vertical else s.H); v = np.zeros_like(y)
        for i in range(n): v += np.exp(-((y-(i+.5)/n)/(.42/n))**2)
        v = 1-amp+amp*v/v.max(); q = (np.arange(s.H if vertical else s.W)+.5)/(s.H if vertical else s.W); e = 1-amp*1.2*np.exp(-np.minimum(q, 1-q)/.03); m = v[None, :, None]*e[:, None, None] if vertical else v[:, None, None]*e[None, :, None]; s.put(s.arr()*m.astype(np.float32))
    def paste(s, im, x, y, w, h, mask=None): im = im.resize((max(int(w*s.k), 1), max(int(h*s.k), 1)), Image.LANCZOS); s.im.paste(im, (int(x*s.k), int(y*s.k)), mask and mask.resize(im.size, Image.LANCZOS))
    def wear(s, dirt=.10, scratch=0.):
        """rain marks and dust, a little fading; keeps lit faces believable"""
        nx = max(int(s.w/.02), 4); v = s.rng.normal(0, 1, (3, nx)).astype(np.float32); st = np.asarray(Image.fromarray(v).resize((s.W, s.H), Image.BICUBIC)); y = np.linspace(0, 1, s.H, dtype=np.float32)[:, None]; m = np.clip(st*.5+.2, 0, 1)*(.35+.65*y); e = np.exp(-np.minimum(np.linspace(0, s.h, s.H)[:, None], (s.h-np.linspace(0, s.h, s.H))[:, None])/.02)*.6; k = np.clip(m+e, 0, 1)[..., None]*dirt; s.put(s.arr()*(1-k)+np.array([.30, .27, .22], np.float32)*k)
def iris(c, x, y, r, a, b, m=None):
    """lens diaphragm: six blades round a hexagonal opening"""
    c.disc(x, y, r, a); H = [(x+.40*r*np.cos(t), y+.40*r*np.sin(t)) for t in np.radians(np.arange(6)*60)]; c.poly(H, m or b)
    for i in range(6): p, q = H[i], H[(i+1) % 6]; e = (q[0]+(q[0]-p[0])*1.36, q[1]+(q[1]-p[1])*1.36); c.line([p, e], b, r*.075)
WEAR = dict(barrier=.10, direction=.07, traffic=.09, streetname=.10, plate=.12, distance=.10, corner=.08, number=.08)      # dirt by kind
ITEMS = {}; DENS = dict(shop=1.27, road=1.2, race=1.2, ads=1.2)       # extra resolution of a whole sheet
def item(sheet, name, w, h, dens, kind, shape='rect', bg='#ffffff', **k):
    def deco(fn):
        assert name not in ITEMS.setdefault(sheet, {}), name
        ITEMS[sheet][name] = dict(w=w, h=h, dens=dens*DENS.get(sheet, 1.), kind=kind, shape=shape, bg=bg, fn=fn, extra=k); return fn
    return deco

def pack(sheet, px, py):
    """MaxRects, best short side; several fixed orders are tried. Returns {name: (x, y, w, h)}"""
    it = ITEMS[sheet]; S = {n: (int(round(it[n]['w']*it[n]['dens'])), int(round(it[n]['h']*it[n]['dens']))) for n in it}; worst = 0
    for key in (lambda n: (-max(S[n]), -min(S[n]), n), lambda n: (-S[n][1], -S[n][0], n), lambda n: (-S[n][0]*S[n][1], n), lambda n: (-S[n][0], -S[n][1], n), lambda n: (-S[n][0]-S[n][1], n)):
        for rule in (0, 1, 2):
            free = [(0, 0, px, py)]; out = {}
            for n in sorted(it, key=key):
                W, H = S[n][0]+2*PAD, S[n][1]+2*PAD; c = [((min(w-W, h-H), max(w-W, h-H)) if rule == 0 else (y+H, x) if rule == 1 else (w*h-W*H, min(w-W, h-H)), x, y) for x, y, w, h in free if W <= w and H <= h]
                if not c: break
                _, x, y = min(c); out[n] = (x+PAD, y+PAD, *S[n]); new = []
                for fx, fy, fw, fh in free:
                    if x >= fx+fw or x+W <= fx or y >= fy+fh or y+H <= fy: new.append((fx, fy, fw, fh)); continue
                    if x > fx: new.append((fx, fy, x-fx, fh))
                    if x+W < fx+fw: new.append((x+W, fy, fx+fw-x-W, fh))
                    if y > fy: new.append((fx, fy, fw, y-fy))
                    if y+H < fy+fh: new.append((fx, y+H, fw, fy+fh-y-H))
                new = list(dict.fromkeys(new)); free = [a for i, a in enumerate(new) if not any(j != i and b[0] <= a[0] and b[1] <= a[1] and b[0]+b[2] >= a[0]+a[2] and b[1]+b[3] >= a[1]+a[3] for j, b in enumerate(new))]
            if len(out) == len(it): return out
            worst = max(worst, sum(a[2]*a[3] for a in out.values())/px/py)
    raise SystemExit(f'{sheet}: {len(it)} items, {sum(a*b for a, b in S.values())/px/py:.2f} of the sheet, do not fit (best {worst:.2f})')
def build(sheet, px, py, bg='#202020', only=None, q=88):
    os.makedirs(OUT, exist_ok=True); pos = pack(sheet, px, py); f = f'{OUT}/sign_{sheet}.png' if False else f'{OUT}/sign_{sheet}.jpg'; cache = WORK+f'/tex_cache/sheet_{sheet}'; os.makedirs(cache, exist_ok=True); at = Image.new('RGB', (px, py), hx(bg)); J = {}
    for n, it in ITEMS[sheet].items():
        x, y, w, h = pos[n]; cf = f'{cache}/{n}.png'
        if only is None or n in only or not os.path.exists(cf):
            c = C(it['w'], it['h'], it['dens'], it['bg'], zlib.crc32(n.encode())); it['fn'](c); c.wear(WEAR[it['kind']]) if it['kind'] in WEAR else None; im = c.im.resize((w, h), Image.BOX if SS == 2 else Image.LANCZOS); im.save(cf)
        else: im = Image.open(cf).convert('RGB')
        a = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); at.paste(Image.fromarray(a), (x-PAD, y-PAD)); J[n] = dict(uv=[round(x/px, 6), round(1-(y+h)/py, 6), round((x+w)/px, 6), round(1-y/py, 6)], w=it['w'], h=it['h'], kind=it['kind'], shape=it['shape'], **it['extra'])
    at.save(f, quality=q, subsampling=0, optimize=True)
    with open(OUT+'/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); g = OUT+'/signs.json'; S = json.load(open(g)) if os.path.exists(g) else {}; S[sheet] = dict(file=os.path.basename(f), px=[px, py], items=J); json.dump(S, open(g+'.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(g+'.tmp', g)
    print(sheet, len(J), 'items', f'filled {sum(a[2]*a[3] for a in pos.values())/px/py:.2f}', os.path.getsize(f)//1024, 'KB', flush=True)
