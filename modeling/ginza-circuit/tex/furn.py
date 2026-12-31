"""Furniture and goods for the rooms (functions of kit3d.Room). Everything invented and faceless."""
import math, os, numpy as np
from kit3d import *
from PIL import Image, ImageDraw
P2 = 2*math.pi
def pal(r, *c): return c[r.integers(len(c))]
# ---- pictures for walls and cloth
def picture(name, w, h, fn):
    f = f'{PIC}/{name}.png'
    if not os.path.exists(f): im = Image.new('RGB', (w, h), (240, 238, 232)); fn(ImageDraw.Draw(im), im, np.random.default_rng(zlib.crc32(name.encode()))); im.save(f)
    return f
def abstract(name, cols, kind=0):
    def fn(d, im, r):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=cols[0])
        if kind == 0:
            for i in range(9): x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(.12, .42)*W; d.rectangle([x-a/2, y-a*r.uniform(.2, .7), x+a/2, y+a*r.uniform(.2, .7)], fill=cols[1+i % (len(cols)-1)])
        elif kind == 1:
            for i in range(60): y = H*i/60; pts = [(x, y+18*math.sin(x/60+i*.33)+10*math.sin(x/23+i)) for x in range(0, W+10, 10)]; d.line(pts, fill=cols[1+i % (len(cols)-1)], width=int(3+7*(math.sin(i*.4)+1)))
        elif kind == 2:
            for i in range(7): x, y, a = r.uniform(.2, .8)*W, r.uniform(.2, .8)*H, r.uniform(.10, .34)*W; d.ellipse([x-a, y-a, x+a, y+a], fill=cols[1+i % (len(cols)-1)])
        else:
            for k in range(5): b = H*(.35+.14*k); d.polygon([(0, H)]+[(x, b-40*math.sin(x/90+k*2)-22*math.sin(x/37+k)) for x in range(0, W+12, 12)]+[(W, H)], fill=cols[1+k % (len(cols)-1)])
    return picture(name, 512, 640, fn)
def kimono_cloth(name, base, motifs):
    def fn(d, im, r):
        W, H = im.size; d.rectangle([0, 0, W, H], fill=base)
        for i in range(H//2, H, 9): d.line([(x, i+14*math.sin(x/55+i/60)) for x in range(0, W+8, 8)], fill=motifs[0], width=2)
        for i in range(70):
            x = r.uniform(0, W); y = H*(1-abs(r.normal(0, .33))); a = r.uniform(9, 26)
            if y < 0: continue
            q = motifs[1+i % (len(motifs)-1)]
            for k in range(5): t = k*P2/5+i; d.ellipse([x+a*.62*math.cos(t)-a*.5, y+a*.62*math.sin(t)-a*.5, x+a*.62*math.cos(t)+a*.5, y+a*.62*math.sin(t)+a*.5], fill=q)
            d.ellipse([x-a*.22, y-a*.22, x+a*.22, y+a*.22], fill=(235, 200, 90))
    return picture(name, 768, 768, fn)
def textpic(name, w, h, bg, items):
    """items: (x, y, text, font, size, colour)"""
    import fonts
    def fn(d, im, r):
        d.rectangle([0, 0, w, h], fill=bg)
        for x, y, t, f, sz, c in items: fonts.text(d, (x, y), t, f, sz, c)
    return picture(name, w, h, fn)
def framed(R, x, y, z, w, h, img, frame='#1a1512', side=None, mat=True, t=.03):
    """picture on the back wall (side None) or on the left / right wall ('l', 'r': x is the wall, y the middle)"""
    m = R.mat('pic'+os.path.basename(img), (1, 1, 1), .5, img=img, uv=True); fr = R.c(frame, .4); b = .05 if mat else .0; pa = R.c('#f1eee6', .8); f = .022
    def Q(a0, z0, a1, z1, k, mm, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        if side is None: P = [(a0, y-k, z0), (a1, y-k, z0), (a1, y-k, z1), (a0, y-k, z1)]
        elif side == 'l': P = [(x+k, a0, z0), (x+k, a1, z0), (x+k, a1, z1), (x+k, a0, z1)]
        else: P = [(x-k, a1, z0), (x-k, a0, z0), (x-k, a0, z1), (x-k, a1, z1)]
        R.quad(P, mm, uv)
    c = x if side is None else y; W, H = w/2+b+f, h/2+b+f
    if side is None: R.box(c-W, y-t, z-H, c+W, y-.001, z+H, fr)
    elif side == 'l': R.box(x+.001, c-W, z-H, x+t, c+W, z+H, fr)
    else: R.box(x-t, c-W, z-H, x-.001, c+W, z+H, fr)
    if mat: Q(c-w/2-b, z-h/2-b, c+w/2+b, z+h/2+b, t+.001, pa)
    Q(c-w/2, z-h/2, c+w/2, z+h/2, t+.002, m)
# ---- basic furniture
def table(R, x, y, w, d, h, top, leg, ry=0., t=.03, legr=.02, inset=.06):
    R.box(-w/2, -d/2, h-t, w/2, d/2, h, top, at=(x, y, 0), ry=ry); M = rot(ry)
    for sx in (-1, 1):
        for sy in (-1, 1): p = M@[sx*(w/2-inset), sy*(d/2-inset), 0]; R.cyl(x+p[0], y+p[1], 0, h-t, legr, leg, 10)
def chair(R, x, y, ry, seat, leg, h=.45, w=.44, back=.42, arms=False):
    M = rot(ry); at = (x, y, 0); R.box(-w/2, -w/2, h-.05, w/2, w/2, h, seat, at=at, ry=ry); n = 9; A = np.linspace(-1, 1, n); inner = np.array([(a*w*.48, -w/2+.03+.05*(1-a*a)*-1+.0) for a in A])
    for s_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)): p = M@[s_[0]*(w/2-.03), s_[1]*(w/2-.03), 0]; R.tube([(x+p[0]*1.06, y+p[1]*1.06, 0), (x+p[0], y+p[1], h-.04)], .014, leg, 8)
    r0 = [(a*w*.47, -w/2+.0-.05*(1-a*a), h+.14) for a in A]+[(a*w*.47, -w/2+.03-.05*(1-a*a), h+.14) for a in A[::-1]]; r1 = [(a*w*.49, -w/2-.07-.05*(1-a*a), h+back) for a in A]+[(a*w*.49, -w/2-.045-.05*(1-a*a), h+back) for a in A[::-1]]; q = lambda P: np.array(P)@M.T+[x, y, 0]; R.loft([q(r0), q(r1)], seat)
    for a in (-.42, .42): R.tube(q([(a*w, -w/2+.02, h-.03), (a*w, -w/2-.03, h+.18), (a*w, -w/2-.05, h+back*.8)]), .012, leg, 8)
def stool(R, x, y, h, seat, leg): R.lathe(x, y, h-.05, [(.001, 0), (.17, 0), (.185, .02), (.17, .05), (.001, .055)], seat, 22); R.cyl(x, y, .02, h-.05, .022, leg, 12); R.lathe(x, y, 0, [(.20, 0), (.20, .012), (.03, .03)], leg, 24); R.tube([(x+.15*math.cos(t), y+.15*math.sin(t), h*.36) for t in np.linspace(0, P2, 20)], .008, leg, 6)
def office_chair(R, x, y, ry, col):
    dk = R.c('#151617', .5); q = lambda P: np.array(P, float)@rot(ry).T+[x, y, 0]
    for k in range(5): a = k*P2/5+ry; R.tube([(x, y, .10), (x+.28*math.cos(a), y+.28*math.sin(a), .07)], .018, dk, 8); R.ball(x+.28*math.cos(a), y+.28*math.sin(a), .03, .03, dk, 10)
    R.cyl(x, y, .08, .42, .025, dk, 12); R.box(-.24, -.24, .42, .24, .24, .50, col, at=(x, y, 0), ry=ry); A = np.linspace(-1, 1, 9); f = lambda z, w, o: [(a*w, -.24-o-.05*(1-a*a), z) for a in A]+[(a*w, -.20-o-.05*(1-a*a), z) for a in A[::-1]]; R.loft([q(f(.56, .20, 0)), q(f(.75, .23, .03)), q(f(1.0, .20, .08))], col); R.tube(q([(0, -.16, .45), (0, -.27, .50), (0, -.30, .75)]), .02, dk, 8)
    for s in (-1, 1): R.tube(q([(s*.25, .0, .46), (s*.27, -.02, .64), (s*.27, .14, .66)]), .016, dk, 8)
def sofa(R, x, y, ry, w, mat, leg):
    at = (x, y, 0); B = lambda *a: R.box(*a, mat, at=at, ry=ry); B(-w/2, -.42, .12, w/2, .40, .34); n = max(int(w/.7), 1)
    for i in range(n): a = -w/2+.12+(w-.24)*i/n; b = a+(w-.24)/n-.012; B(a, -.28, .34, b, .42, .46); B(a, -.40, .46, b, -.22, .80)
    B(-w/2, -.42, .30, -w/2+.12, .40, .60); B(w/2-.12, -.42, .30, w/2, .40, .60); B(-w/2, -.44, .30, w/2, -.36, .78)
    for sx in (-1, 1):
        for sy in (-1, 1): p = rot(ry)@[sx*(w/2-.08), sy*.34, 0]; R.cyl(x+p[0], y+p[1], 0, .12, .018, leg, 8)
def plant(R, x, y, h=1.5, pot='#d8d4cc', seed=0, leaves=70, col=('#2c4a26', '#3a5e30', '#22391e')):
    r = np.random.default_rng(seed); R.lathe(x, y, 0, [(.001, 0), (.13, 0), (.17, .30), (.155, .30), (.14, .24), (.001, .24)], R.c(pot, .5), 24); ms = [R.c(c, .45) for c in col]; tr = R.c('#4a3a28', .8)
    for k in range(5): a, b = r.uniform(0, P2), r.uniform(.03, .2); R.tube([(x, y, .22), (x+b*.4*math.cos(a), y+b*.4*math.sin(a), h*.5), (x+b*math.cos(a), y+b*math.sin(a), h*.85)], .008, tr, 6)
    for k in range(leaves):
        a, z = r.uniform(0, P2), h*r.uniform(.38, 1.); q = (.08+.26*math.sin((z/h-.3)*2.2))*r.uniform(.3, 1); c = np.array([x+q*math.cos(a), y+q*math.sin(a), z]); L, W = r.uniform(.13, .24), r.uniform(.03, .055); d = np.array([math.cos(a), math.sin(a), r.uniform(-.5, .7)]); d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); n = np.cross(u, d); S = [(0, .15), (.3, 1), (.65, .8), (1, .02)]; V = [];
        for t, ww in S: m = c+d*L*t-np.array([0, 0, 1])*L*.35*t*t; V += [m-u*W*ww+n*W*.25, m, m+u*W*ww+n*W*.25]
        R.add(ms[k % 3], V, [(3*i+j, 3*i+j+1, 3*i+j+4, 3*i+j+3) for i in range(3) for j in range(2)], True)
def pendant(R, x, y, z, r, shade, col=WARM, power=35, glow=14., cord='#181818', form='dome'):
    R.cyl(x, y, z+r*.8, R.h, .004, R.c(cord), 6)
    if form == 'dome': R.lathe(x, y, z, [(r, 0), (r*.97, r*.25), (r*.75, r*.6), (r*.28, r*.85), (.02, r*.95)], shade, 32); R.lathe(x, y, z+.004, [(r*.94, 0), (r*.70, r*.52), (.02, r*.85)], R.c('#e8dcc4', .6), 32)
    else: R.ball(x, y, z+r*.2, r*.8, R.mat(f'glow{col}{glow}', col, glow=glow), 24)
    if form == 'dome': R.ball(x, y, z+r*.35, r*.22, R.mat(f'bulb{col}', col, glow=30), 14)
    R.light('POINT', (x, y, z+(r*.1 if form == 'dome' else -r*.75)), power, col, r*.25)
def shelf(R, x0, x1, y, depth, z0, z1, n, mat, col=SOFT, lit=9., back=None, t=.022, sides=True, vis=16.):
    """wall unit standing against the plane y (goods go towards the window); returns the shelf heights"""
    zs = np.linspace(z0, z1, n+1)
    if back: R.quad([(x0, y-.004, z0), (x1, y-.004, z0), (x1, y-.004, z1), (x0, y-.004, z1)], back)
    for z in zs: R.box(x0, y-depth, z-t/2, x1, y-.005, z+t/2, mat)
    if sides: R.box(x0-t, y-depth, z0-t/2, x0, y-.005, z1+t/2, mat); R.box(x1, y-depth, z0-t/2, x1+t, y-.005, z1+t/2, mat)
    if lit:
        for z in zs[1:]: R.strip(x0+.03, y-depth+.03, z-t/2-.008, x1-.03, y-depth+.03, z-t/2-.008, lit*(x1-x0)/2, col, .009, vis=vis)
    return zs[:-1]+t/2
def side_shelf(R, side, y0, y1, depth, z0, z1, n, mat, col=SOFT, lit=9., back=None, t=.022):
    """the same on the left (-1) or right (+1) wall"""
    X = side*R.w/2; a, b = sorted((X-side*depth, X-side*.005)); zs = np.linspace(z0, z1, n+1)
    if back: R.quad([(X-side*.004, (y0, y1)[side > 0], z0), (X-side*.004, (y1, y0)[side > 0], z0), (X-side*.004, (y1, y0)[side > 0], z1), (X-side*.004, (y0, y1)[side > 0], z1)], back)
    for z in zs: R.box(a, y0, z-t/2, b, y1, z+t/2, mat)
    R.box(a, y0-t, z0-t/2, b, y0, z1+t/2, mat); R.box(a, y1, z0-t/2, b, y1+t, z1+t/2, mat)
    if lit:
        for z in zs[1:]: q = X-side*(depth-.03); R.strip(q, y0+.03, z-t/2-.008, q, y1-.03, z-t/2-.008, lit*(y1-y0)/2, col, .009)
    return zs[:-1]+t/2
def showcase(R, x0, x1, y0, y1, h, base, top='glass', glass_h=.28, col=NEUT, power=10):
    """counter with a lit glass box on top"""
    R.box(x0, y0, .08, x1, y1, h-glass_h, base); R.box(x0+.04, y0+.04, 0, x1-.04, y1-.04, .08, R.c('#141210', .6)); g = R.mat('case_glass', (1, 1, 1), 0, glass=True); al = R.c((.55, .55, .56), .25, 1.); tray = R.c('#efe9dd', .8); R.box(x0+.01, y0+.01, h-glass_h, x1-.01, y1-.01, h-glass_h+.006, tray)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))): R.tube([(*a, h), (*b, h)], .006, al, 4)
    for a in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): R.tube([(*a, h-glass_h), (*a, h)], .006, al, 4)
    R.box(x0+.004, y0+.002, h-.008, x1-.004, y1-.002, h-.002, g); R.quad([(x0, y0+.003, h-glass_h), (x1, y0+.003, h-glass_h), (x1, y0+.003, h), (x0, y0+.003, h)], R.mat('thin_glass', (1, 1, 1), .02, trans=1.)) if False else None
    R.strip(x0+.05, y0+.03, h-.02, x1-.05, y0+.03, h-.02, power*(x1-x0), col, .008); return h-glass_h+.008
def books(R, x0, x1, y, z, hmax, depth=.17, seed=0, fill=.96, cols=None):
    r = np.random.default_rng(seed); x = x0; cols = cols or ('#7a2a22', '#23405e', '#d8cdb4', '#2f4a34', '#1c1c1e', '#b88a3a', '#e6e2d6', '#5a3a28', '#8a8f96', '#c4502e', '#384a78', '#a8a090', '#efe9d8')
    while x < x0+(x1-x0)*fill:
        w = r.uniform(.012, .042); hh = min(hmax*r.uniform(.68, .97), hmax-.01); dd = depth*r.uniform(.75, 1); c = R.c(cols[r.integers(len(cols))], r.uniform(.4, .7)); R.box(x, y-dd, z, x+w-.0015, y, z+hh, c)
        if r.random() < .5: R.box(x+.001, y-dd-.0006, z+hh*.62, x+w-.0025, y-dd, z+hh*.80, R.c(pal(r, '#e8d9a8', '#f2efe6', '#1a1a1a'), .5))
        x += w
        if r.random() < .05: x += r.uniform(.02, .12)
def boxes(R, x0, x1, y, z, hmax, depth, seed, cols, gap=.03):
    r = np.random.default_rng(seed); x = x0
    while x < x1-.08: w = r.uniform(.09, .26); hh = hmax*r.uniform(.35, .9); R.box(x, y-depth*r.uniform(.6, 1), z, min(x+w, x1), y-.01, z+hh, R.c(cols[r.integers(len(cols))], .5)); x += w+gap*r.uniform(.3, 2)
# ---- goods
def bag(R, x, y, z, s, mat, ry=0., style=0, metal=None):
    """hand bag about s metres wide"""
    metal = metal or R.c((.80, .62, .32), .25, 1.); w, d, h = s, s*.42, s*(.72 if style != 1 else .55); q = lambda P: np.array(P)@rot(ry).T+[x, y, z]; rings = []
    for t in np.linspace(0, 1, 9): k = 1-(.24 if style == 0 else .06)*t; b = .86+.14*math.sin(math.pi*min(t*1.4+.1, 1)); n = 24; A = np.arange(n)*P2/n; e = .38; f = lambda v: np.sign(v)*np.abs(v)**e; rings.append(np.c_[f(np.cos(A))*w/2*k*b, f(np.sin(A))*d/2*(1-.55*t)*b, np.full(n, h*t)])
    R.loft([q(r) for r in rings], mat); R.tube(q([(math.cos(a)*w*.27, -d*.14, h*.93+math.sin(a)*s*.36) for a in np.linspace(0, math.pi, 16)]), s*.017, mat, 8); R.tube(q([(math.cos(a)*w*.27, d*.14, h*.93+math.sin(a)*s*.34) for a in np.linspace(0, math.pi, 16)]), s*.017, mat, 8)
    R.box(-s*.05, -d*.42, h*.62, s*.05, -d*.32, h*.72, metal, at=(x, y, z), ry=ry)
    if style: R.loft([q([(a*w*.46, -d*.5*(1-.5*t)-.004*s, h*(1-.45*t)) for a in np.linspace(-1, 1, 12)]+[(a*w*.46, -d*.5*(1-.5*t)+.02*s, h*(1-.45*t)) for a in np.linspace(1, -1, 12)]) for t in (0, .5, 1)], mat)
def shoe(R, x, y, z, ry, mat, kind=0, L=.26, sole=None):
    """one shoe, toe towards -y (window); kind 0 pump, 1 oxford, 2 boot"""
    sole = sole or R.c('#1a1410', .5); q = lambda P: np.array(P)@rot(ry).T+[x, y, z]; heel = (.075, .025, .035)[kind]; n = 18; A = np.arange(n)*P2/n; rings = []
    T = np.linspace(0, 1, 15)
    for t in T:                                               # t = 0 heel .. 1 toe
        w = np.interp(t, [0, .12, .45, .72, .92, 1], [.012, .030, .028, .040, .026, .004]); lift = heel*np.interp(t, [0, .15, .62, .75, 1], [1, 1, .15, 0, .12]); top = np.interp(t, [0, .1, .45, .65, .85, 1], ([.055, .058, .030, .042, .026, .010], [.060, .066, .068, .060, .038, .012], [.24, .24, .075, .062, .040, .012])[kind]); yy = L*(.5-t); rings.append(np.c_[np.cos(A)*w, np.full(n, yy)+(0 if kind != 2 else 0), lift+top*.5+np.sin(A)*top*.5])
    R.loft([q(r) for r in rings], mat)
    if kind == 2: R.loft([q(np.c_[np.cos(A)*(.036+.010*t), L*.36+np.sin(A)*(.045+.012*t), np.full(n, .06+.26*t)]) for t in np.linspace(0, 1, 5)], mat)
    if kind == 0: R.loft([q(np.c_[np.cos(A)*(.018-.011*t), L*.44+np.sin(A)*(.018-.011*t), np.full(n, heel*(1-t))]) for t in (0, .5, 1)], sole)
    else: R.loft([q(np.c_[np.cos(A)*np.interp(t, [0, .12, .45, .72, .92, 1], [.02, .034, .032, .044, .030, .010])*1., np.full(n, L*(.5-t)), heel*np.interp(t, [0, .3, .4, 1], [.5, .5, .25, .2])+np.sin(A)*heel*.5]) for t in np.linspace(0, 1, 9)], sole)
def body(R, x, y, z0, mat, H=1.0, ry=0., legs=False, neck=True):
    """tailor's form: hips to neck, no head. H = height of the form (about .95 m)"""
    n = 32; A = np.arange(n)*P2/n; q = lambda P: np.array(P)@rot(ry).T+[x, y, z0]; prof = [(0, .150, .110), (.12, .175, .125), (.24, .165, .115), (.42, .122, .092), (.52, .128, .100), (.64, .160, .125), (.74, .172, .118), (.84, .180, .095), (.89, .150, .080), (.925, .080, .062), (.95, .055, .055), (1., .050, .052)]
    R.loft([q(np.c_[np.cos(A)*a*H, np.sin(A)*b*H-(.018*H if .55 < t < .78 else 0)*(np.sin(A) < 0), np.full(n, t*H)]) for t, a, b in prof], mat)
def dress(R, x, y, z0, mat, ry=0., L=1.05, flare=.34, folds=9, sleeves=True, seed=0, waist=.128):
    """dress on a form whose neck is at z0 + 1.48"""
    n = 96; A = np.arange(n)*P2/n; r = np.random.default_rng(seed); ph = r.uniform(0, 6); q = lambda P: np.array(P)@rot(ry).T+[x, y, z0]; top, wz = 1.42, 1.03; rings = []
    for t in np.linspace(0, 1, 14): z = wz-(L-(top-wz))*t; w = waist+(flare-waist)*t**.8; f = 1+.10*t*np.cos(folds*A+ph)+.04*t*np.cos(folds*2.3*A+1.); rings.append(np.c_[np.cos(A)*w*f, np.sin(A)*w*.78*f, np.full(n, z)])
    rings = rings[::-1]
    for z, a, b in ((wz+.05, .140, .114), (1.18, .168, .140), (1.25, .182, .150), (1.31, .190, .142), (1.37, .194, .118), (1.41, .165, .098), (1.425, .108, .080)): rings.append(np.c_[np.cos(A)*a, np.sin(A)*b, np.full(n, z)])
    R.loft([q(k) for k in rings], mat, cap=False)
    if sleeves:
        for s in (-1, 1): m = 16; B = np.arange(m)*P2/m; pts = [(s*.165, 0, 1.36, .058), (s*.215, 0, 1.28, .056), (s*.245, .005, 1.10, .048), (s*.255, -.01, .92, .040), (s*.250, -.04, .78, .036)]; R.loft([q(np.c_[px+np.cos(B)*rr*.9, py+np.sin(B)*rr, np.full(m, pz)+s*np.cos(B)*rr*.25]) for px, py, pz, rr in pts], mat)
def mannequin(R, x, y, cloth, ry=0., form='#e9e4da', stand='#b9a36a', seed=0, **k):
    st = R.c(stand, .3, 1.); R.lathe(x, y, 0, [(.001, .0), (.17, 0), (.17, .012), (.02, .022)], st, 28); R.cyl(x, y, .02, .62, .012, st, 10); f = R.c(form, .45); body(R, x, y, .56, f, .96, ry); R.lathe(x, y, 1.515, [(.052, 0), (.05, .02), (.022, .035), (.018, .06), (.001, .075)], st, 20); dress(R, x, y, 0, cloth, ry, seed=seed, **k)
def suit(R, x, y, cloth, shirt='#f3f1ec', tie='#5a1c22', ry=0., stand='#4a2e1a'):
    st = R.c(stand, .4); R.lathe(x, y, 0, [(.001, 0), (.18, 0), (.17, .02), (.03, .05)], st, 24); R.cyl(x, y, .03, .80, .018, st, 12); q = lambda P: np.array(P)@rot(ry).T+[x, y, 0]; n = 40; A = np.arange(n)*P2/n
    R.loft([q(np.c_[np.cos(A)*a, np.sin(A)*b, np.full(n, z)]) for z, a, b in ((.74, .205, .125), (.88, .205, .125), (1.06, .178, .112), (1.22, .200, .130), (1.34, .222, .125), (1.42, .215, .100), (1.47, .150, .078), (1.50, .075, .066))], cloth); sh = R.c(shirt, .7); ti = R.c(tie, .5); R.prism([(-.075, 1.49), (0, 1.13), (.075, 1.49)][::-1], 0, .004, sh) if False else None
    f = lambda px, z, k=0.: (px, -.133-k+.05*max(z-1.3, 0)*1.6, z)
    R.add(sh, q([f(-.07, 1.49), f(0, 1.12), f(.07, 1.49)]), [(0, 1, 2)]); R.add(ti, q([f(-.022, 1.47, .004), f(-.032, 1.20, .004), f(0, 1.14, .004), f(.032, 1.20, .004), f(.022, 1.47, .004)]), [(0, 1, 2, 3, 4)])
    for s in (-1, 1): R.add(cloth, q([f(s*.085, 1.50, .010), f(s*.125, 1.36, .012), f(s*.075, 1.33, .012), f(s*.004, 1.10, .012), f(s*.07, 1.47, .012)]), [(0, 1, 2, 3, 4) if s < 0 else (4, 3, 2, 1, 0)]); R.loft([q(np.c_[s*px+np.cos(A[::2])*rr*.85, py+np.sin(A[::2])*rr, np.full(n//2, z)]) for px, py, z, rr in ((.205, 0, 1.43, .055), (.250, 0, 1.33, .064), (.265, .005, 1.10, .056), (.262, -.015, .90, .048), (.255, -.03, .78, .044))], cloth)
    for z in (1.02, .92): R.ball(*q([(0, -.128, z)])[0], .008, R.c('#1a1512', .3), 8)
    R.lathe(x, y, 1.50, [(.066, 0), (.060, .05), (.050, .07), (.001, .08)], R.c('#e6dccb', .5), 20)
def kimono(R, x, y, z, cloth, rack, w=1.32, h=1.42, ry=0.):
    """spread on a stand (iko)"""
    q = lambda P: np.array(P)@rot(ry).T+[x, y, z]; n = 40; xs = np.linspace(-w/2, w/2, n); sag = lambda a, k: .012*np.cos(a*26)*k
    def sheet(x0, x1, z0, z1, off=0., mm=cloth, k=1., m=26):
        a = np.linspace(x0, x1, m); V = []; U = []
        for i, zz in enumerate(np.linspace(z1, z0, 7)):
            for v in a: V.append((v, off+sag(v, k*i/6)-.012*i/6, zz)); U.append(((v+w/2)/w, zz/h))
        R.add(mm, q(V), [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(6) for j in range(m-1)], True, U)
    sheet(-.31, .31, .0, h); sheet(-w/2, -.31, h-.52, h, -.004); sheet(.31, w/2, h-.52, h, -.004); sheet(-.012, .012, .72, h-.02, -.02, R.c('#f3efe6', .8), 0, 3); co = R.c('#f3efe6', .8)
    for s in (-1, 1): R.add(co, q([(s*.10, -.022, h), (s*.055, -.022, h), (0-s*.008, -.026, h-.56), (s*.030, -.026, h-.60)]), [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)])
    R.tube(q([(-w/2-.08, .02, h+.012), (w/2+.08, .02, h+.012)]), .014, rack, 10)
    for s in (-1, 1): R.tube(q([(s*(w/2-.02), .03, -z), (s*(w/2-.02), .03, h+.05)]), .014, rack, 10); R.box(-.02, -.18, -z, .02, .22, -z+.035, rack, at=tuple(q([(s*(w/2-.02), .03, 0)])[0]), ry=ry)
def flowers(R, x, y, z, n, cols, r=.18, h=.45, seed=0, size=.045, green='#3a5a2c'):
    g = np.random.default_rng(seed); st = R.c(green, .6); lf = [R.c(c, .5) for c in ('#3f6330', '#2e4a26', '#55783a')]
    for i in range(n):
        a, q = g.uniform(0, P2), r*math.sqrt(g.random()); p = np.array([x+q*math.cos(a), y+q*math.sin(a), z+h*g.uniform(.80, 1.05)-.25*q]); R.tube([(x+q*.3*math.cos(a), y+q*.3*math.sin(a), z), (x+q*.7*math.cos(a), y+q*.7*math.sin(a), z+h*.5), p], .0035, st, 5); s = size*g.uniform(.75, 1.2); m = R.c(cols[g.integers(len(cols))], .55); nn = np.array([math.cos(a)*.5, math.sin(a)*.5-.5, .8]); nn /= np.linalg.norm(nn); u = np.cross(nn, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(nn, u)
        for ring, (k, rr, up) in enumerate(((7, 1., .15), (6, .72, .45), (4, .40, .75))):
            for j in range(k): t = j*P2/k+ring*.5+g.uniform(-.1, .1); d = math.cos(t)*u+math.sin(t)*v; e = -math.sin(t)*u+math.cos(t)*v; b = p+nn*s*up*.3; ti = b+d*s*rr+nn*s*up*.55; w = s*rr*.55; R.add(m, [b, b+d*s*rr*.6-e*w+nn*s*up*.2, ti, b+d*s*rr*.6+e*w+nn*s*up*.2], [(0, 1, 2, 3)], True)
        if i % 2 == 0:
            for _ in range(2): c = p*[1, 1, 0]+[g.normal(0, .03), g.normal(0, .03), z+h*g.uniform(.45, .85)]; t = g.uniform(0, P2); d = np.array([math.cos(t), math.sin(t), .4]); e = np.array([-math.sin(t), math.cos(t), 0]); L = g.uniform(.07, .13); R.add(lf[g.integers(3)], [c, c+d*L*.5-e*L*.2, c+d*L, c+d*L*.5+e*L*.2], [(0, 1, 2, 3)], True)
def bucket(R, x, y, z, r, h, mat): R.lathe(x, y, z, [(.001, .0), (r*.78, 0), (r, h), (r*.94, h), (r*.80, h*.75), (.001, h*.75)], mat, 24)
def bottle(R, x, y, z, h, mat, label=None, r=.037): R.lathe(x, y, z, [(.001, 0), (r, 0), (r, h*.58), (r*.80, h*.68), (r*.36, h*.78), (r*.34, h*.97), (r*.42, h*.97), (r*.42, h), (.001, h)], mat, 14); label and R.lathe(x, y, z, [(r*1.02, h*.18), (r*1.02, h*.46)], label, 14)
def cup(R, x, y, z, mat, r=.04): R.lathe(x, y, z, [(.001, .004), (r*.6, 0), (r, r*1.35), (r*.9, r*1.35), (r*.55, .012), (.001, .012)], mat, 16); R.lathe(x, y, z-.004, [(.001, 0), (r*1.8, .006), (r*1.75, .010)], mat, 20)
def cake(R, x, y, z, r, h, body_, top, deco, seed=0):
    g = np.random.default_rng(seed); R.lathe(x, y, z, [(r, 0), (r, h)], body_, 32); R.lathe(x, y, z, [(r, h), (r*.97, h+.004), (.001, h+.004)], top, 32); R.lathe(x, y, z-.006, [(.001, 0), (r*1.18, 0), (r*1.2, .006), (.001, .006)], R.c('#f2efe8', .4), 32)
    for i in range(9): a = i*P2/9; R.ball(x+r*.74*math.cos(a), y+r*.74*math.sin(a), z+h+.014, .014, deco, 10, 1.2)
def monitor(R, x, y, z, ry, w=.55, img=None, glow=2.2, col=(.75, .88, 1.)):
    dk = R.c('#121314', .4); at = (x, y, z); hh = w*.57; R.box(-w/2, -.012, .12, w/2, .012, .12+hh, dk, at=at, ry=ry); q = lambda P: np.array(P)@rot(ry).T+at; m = R.mat(f'scr{img}{glow}', col, glow=glow, img=img, uv=True) if img else R.mat(f'scr{glow}{col}', col, glow=glow); e = .012; R.quad(q([(-w/2+e, -.0135, .12+e), (w/2-e, -.0135, .12+e), (w/2-e, -.0135, .12+hh-e), (-w/2+e, -.0135, .12+hh-e)]), m); R.tube(q([(0, .02, .02), (0, .03, .2)]), .014, dk, 8); R.box(-.11, -.06, 0, .11, .10, .012, dk, at=at, ry=ry)
def screens():
    """a few pictures for monitors: tables, drawings, text"""
    out = []
    def a(d, im, r): d.rectangle([0, 0, 640, 360], fill=(246, 248, 250)); d.rectangle([0, 0, 640, 26], fill=(32, 110, 72)); [d.rectangle([20+c*88, 40+k*18, 20+c*88+int(r.uniform(20, 76)), 48+k*18], fill=(120, 128, 136)) for k in range(17) for c in range(7)]
    def b(d, im, r): d.rectangle([0, 0, 640, 360], fill=(28, 32, 40)); [d.rectangle([24+int(r.integers(0, 6))*18, 20+k*14, 24+110+int(r.uniform(20, 330)), 26+k*14], fill=[(120, 180, 220), (210, 160, 110), (150, 200, 140), (180, 180, 190)][r.integers(4)]) for k in range(23)]
    def c(d, im, r): d.rectangle([0, 0, 640, 360], fill=(236, 238, 240)); d.rectangle([0, 0, 90, 360], fill=(60, 66, 76)); d.polygon([(200, 280), (420, 300), (520, 160), (300, 120)], outline=(40, 60, 90), width=3); d.line([(200, 280), (300, 120), (420, 300)], fill=(200, 80, 50), width=2); [d.line([(110+i*40, 30), (110+i*40, 340)], fill=(215, 220, 225)) for i in range(14)]
    for n, f in (('scr_table', a), ('scr_code', b), ('scr_cad', c)): out.append(picture(n, 640, 360, f))
    return out
def desk_set(R, x, y, ry, top, leg, seed=0, on=True, w=1.4):
    r = np.random.default_rng(seed); S = screens(); q = lambda *p: np.array(p, float)@rot(ry).T+[x, y, 0]; table(R, x, y, w, .7, .72, top, leg, ry, .025)
    for k in range(1+(r.random() < .6)): p = q(-.28+.60*k, .14, .72); monitor(R, *p, ry+r.uniform(-.15, .15)*(1 if k else 1), .54, S[r.integers(3)] if on else None, 2.6 if on else .02)
    R.box(-.21, -.16, .722, .21, -.03, .737, R.c('#d9dadb' if r.random() < .5 else '#1c1d1f', .5), at=(x, y, 0), ry=ry); pa = R.c('#f1f0ec', .8)
    for k in range(3): p = q(r.uniform(-.62, .62), r.uniform(-.25, .2), .722); R.box(-.105, -.148, 0, .105, .148, r.uniform(.004, .05), pa if k else R.c(pal(r, '#2a5a8a', '#b04a2c', '#3a6a4a'), .6), at=tuple(p), ry=ry+r.uniform(-.3, .3))
    p = q(r.uniform(.42, .6), -.1, .724); cup(R, *p, R.c(pal(r, '#e8e4da', '#b5432c', '#2c4a6a'), .3), .036); office_chair(R, *q(r.uniform(-.1, .1), -.62, 0)[:2], ry+r.uniform(-.5, .5), R.c(pal(r, '#23262a', '#2c3a4a', '#4a2c28'), .85))
def curtain(R, x0, x1, y, z0, z1, mat, folds=14, amp=.03):
    n = folds*8; a = np.linspace(0, 1, n); V = []
    for i, z in enumerate(np.linspace(z1, z0, 6)): V += [(x0+(x1-x0)*t, y+amp*(.6+.4*i/5)*math.sin(t*folds*P2+.3*math.sin(i+t*9)), z) for t in a]
    R.add(mat, V, [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(5) for j in range(n-1)], True, [(v[0], v[2]) for v in V])
def grand_piano(R, x, y, ry, mat, open_=True):
    q = lambda P: np.array(P, float)@rot(ry).T+[x, y, 0]; T = np.linspace(0, 1, 24); O = [(-.74, 0), (.74, 0), (.74, .55)]+[(.74-1.0*t**1.0*(.55+.45*math.sin((t-.5)*math.pi)*1), .55+1.35*(t**.75)) for t in T[1:]]+[(-.40, 2.02), (-.62, 2.05), (-.74, 1.92)]; O = np.array(O); at = (x, y, 0); R.prism(O, .62, .98, mat, at, ry); br = R.c((.80, .58, .25), .25, 1.); I = O*[.93, .95]+[0, .08]; R.prism(I, .981, .984, br, at, ry); R.box(-.74, -.28, .62, .74, .02, .70, mat, at=at, ry=ry); R.box(-.74, -.28, .70, -.64, .0, .86, mat, at=at, ry=ry); R.box(.64, -.28, .70, .74, .0, .86, mat, at=at, ry=ry); wk, bk = R.c('#f4f1ea', .2), R.c('#0b0b0c', .25)
    for i in range(52): a = -.63+i*1.26/52; R.box(a, -.25, .70, a+.0232, -.08, .725, wk, at=at, ry=ry)
    for i in range(51):
        if i % 7 not in (1, 4): a = -.63+(i+1)*1.26/52-.006; R.box(a, -.18, .724, a+.012, -.08, .737, bk, at=at, ry=ry)
    R.box(-.60, .02, .98, .60, .04, 1.24, mat, at=at, ry=ry)
    for px, py in ((-.62, .12), (.62, .12), (-.40, 1.75)): p = q([(px, py, 0)])[0]; R.cyl(p[0], p[1], .06, .62, .045, mat, 14); R.ball(p[0], p[1], .035, .035, br, 12)
    if open_:                                                  # lid hinged on the left side
        a = math.radians(38); L = np.array([(px+.74, py) for px, py in O if py >= .5]); L = np.vstack([[(0, .5)], [(1.48, .5)], L[1:]]); V = [(-.74+u*math.cos(a), v, .99+u*math.sin(a)) for u, v in L]; V2 = [(p[0]-.022*math.sin(a), p[1], p[2]+.022*math.cos(a)) for p in V]; n = len(V); R.add(mat, q(V+V2), [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]); R.tube(q([(.66, .9, .98), (.40, .9, 1.88)]), .009, mat, 8)
    table(R, *q([(0, -.72, 0)])[0][:2], .74, .34, .50, R.c('#141012', .45), mat, ry, .07, .022, .05)
def upright(R, x, y, ry, mat):
    at = (x, y, 0); B = lambda *a, m=mat: R.box(*a, m, at=at, ry=ry); B(-.75, 0, .0, .75, .34, 1.22); B(-.77, -.02, 1.22, .77, .36, 1.25); B(-.75, -.30, .60, .75, 0, .70); B(-.75, -.30, .70, -.66, 0, .80); B(.66, -.30, .70, .75, 0, .80); wk, bk = R.c('#f4f1ea', .2), R.c('#0b0b0c', .25)
    for i in range(26): a = -.65+i*1.30/26; B(a, -.27, .70, a+.047, -.03, .722, m=wk)
    for i in range(25):
        if i % 7 not in (1, 4): a = -.65+(i+1)*1.30/26-.012; B(a, -.18, .72, a+.024, -.03, .735, m=bk)
    for s in (-1, 1): B(s*.72-.025, -.28, 0, s*.72+.025, -.23, .60)
def car_free(): pass
