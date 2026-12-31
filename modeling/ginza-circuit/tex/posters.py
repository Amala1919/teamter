"""Product pictures for the ads sheet, rendered in Cycles: python3 posters.py [names] [--spp 64] [--scale 1] [--threads 1]. 1 unit = 10 cm. The lettering is set by signs_ads.py."""
import sys, os, time, math, numpy as np, bpy, mathutils
from PIL import Image, ImageDraw
from kit3d import *; from furn import *
import fonts as F
CACHE = WORK+'/tex_cache/ads'; os.makedirs(CACHE, exist_ok=True); SHOT = {}
def shot(w, h):
    def deco(fn): SHOT[fn.__name__] = (w, h, fn); return fn
    return deco
def smooth_(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def ring(cx, cy, z, a, b, p=4., n=64): A = np.arange(n)*2*np.pi/n; c, s = np.cos(A), np.sin(A); k = (np.abs(c)**p+np.abs(s)**p)**(-1/p); return np.c_[cx+a*k*c, cy+b*k*s, np.full(n, z)]
def rbox(R, cx, cy, z0, z1, a, b, r, mat, p=5.):
    """box with soft edges (superellipse rings)"""
    q = [(z0, r), (z0+r*.3, r*.3), (z0+r, 0), (z1-r, 0), (z1-r*.3, r*.3), (z1, r)]; R.loft([ring(cx, cy, z, a-d, b-d, p) for z, d in q], mat)
def cyc(R, col, rough=.6, w=30, y=9, h=22, r=5., z=0.):
    """studio sweep: floor and back wall in one curve"""
    P = [(-14, z)]+[(y-r+r*math.sin(t), z+r-r*math.cos(t)) for t in np.linspace(0, math.pi/2, 24)]+[(y, h)]; R.add(R.c(col, rough), [(x, a, b) for a, b in P for x in (-w, w)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(P)-1)], True)
def soft(R, loc, to, power, col, sx, sy, see=True): o = R.light('AREA', loc, power, col, sx, sy, to=to); o.visible_transmission = see; return o
def card(R, name, w, h, fn, k=1): im = Image.new('RGB', (w*k, h*k)); fn(ImageDraw.Draw(im), k); f = f'{PIC}/ad_{name}.png'; im.save(f); return f
@shot(912, 1216)
def perfume(R):
    cyc(R, (.62, .30, .24), .55); R.box(-3.2, -1.4, 0, 3.2, 2.6, .55, R.mat('plinth', (.55, .20, .17), .12, coat=1.)); g = R.mat('g', (1, 1, 1), glass=True); z = .56; am = R.mat('juice', (1., .52, .22), 0., glass=True); bk = R.c('#17090c', .10, coat=1.); go = R.c((.95, .66, .32), .16, 1.)
    rbox(R, 0, 0, z, z+3.6, 1.55, .72, .16, g); rbox(R, 0, 0, z+.42, z+2.95, 1.30, .50, .12, am); R.cyl(0, 0, z+3.6, z+3.95, .52, go, 48); rbox(R, 0, 0, z+3.98, z+5.35, .80, .55, .10, bk); lab = card(R, 'nc', 700, 420, lambda d, k: (d.rectangle([0, 0, 700, 420], fill=(247, 236, 220)), d.rectangle([22, 22, 678, 398], outline=(176, 128, 70), width=4), F.text(d, (350, 170), 'NC', 'bodoni-moda-400', 190, (70, 22, 32), 'mm', .12), F.text(d, (350, 325), 'nuit claire', 'playfair-display-400', 54, (110, 60, 50), 'mm', .08))); R.quad([(-.75, -.735, z+1.15), (.75, -.735, z+1.15), (.75, -.735, z+2.05), (-.75, -.735, z+2.05)], R.mat('lab', (1, 1, 1), .6, img=lab, uv=True))
    r = R.rng; pet = R.mat('petal', (.80, .34, .32), .55, trans=.15)
    for i in range(16):
        x, y, a, s = r.uniform(-3., 3.), r.uniform(-1.3, .6), r.uniform(0, 6.3), r.uniform(.22, .42)
        if abs(x) < 1.75 and y > -.9: continue
        P = []; u = np.linspace(-1, 1, 9)
        for v in np.linspace(0, 1, 9): w = s*.75*math.sin(math.pi*min(v*.93+.05, 1))**.7; P.append(np.c_[u*w, np.full(9, v*s*2), .06+s*(.30*u**2+.45*(v-.4)**2)])
        P = np.array(P).reshape(-1, 3)@rot(a).T+[x, y, .56]; R.add(pet, P, [(i*9+j, i*9+j+1, i*9+j+10, i*9+j+9) for i in range(8) for j in range(8)], True)
    soft(R, (-6.5, -3, 6), (0, 0, 3), 1100, (1., .90, .80), 2.2, 8); soft(R, (6, 2.5, 5), (0, 0, 3), 800, (1., .62, .50), 1.2, 8); soft(R, (0, 7.5, 3.4), (0, 9, 3), 500, (1., .72, .55), 5, 5, False); soft(R, (0, 4, 9), (0, 0, 2), 500, (1., .80, .66), 6, 1.5, False); soft(R, (0, -5, 11), (0, 0, 1), 420, (1., .92, .85), 5, 5); return dict(loc=(.6, -17, 4.5), to=(0, 0, 3.72), lens=49, world=(.10, .06, .05), f=0)
@shot(1200, 900)
def watch(R):
    st = R.c((.62, .63, .65), .16, 1.); br = R.c((.50, .51, .53), .32, 1.); wh = R.c((.82, .84, .86), .28, coat=.5); rd = R.c('#d8481c', .4); q = 1400
    def dial(d, k):
        d.rectangle([0, 0, q, q], fill=(10, 30, 50)); c = q/2
        for i in range(60): a = i*math.pi/30; n = i % 5 == 0; d.line([(c+c*.965*math.cos(a), c+c*.965*math.sin(a)), (c+c*(.90 if n else .935)*math.cos(a), c+c*(.90 if n else .935)*math.sin(a))], fill=(228, 234, 238), width=9 if n else 4)
        F.text(d, (c, c*.62), 'KIZAMI', 'cinzel-600', 84, (236, 240, 242), 'mm', .2); F.text(d, (c, c*.735), 'TOKYO', 'cinzel-400', 34, (190, 200, 208), 'mm', .4); d.ellipse([c-190, c*1.42-190, c+190, c*1.42+190], fill=(7, 22, 38), outline=(150, 170, 184), width=5); [d.line([(c+186*math.cos(a), c*1.42+186*math.sin(a)), (c+160*math.cos(a), c*1.42+160*math.sin(a))], fill=(200, 210, 218), width=4) for a in np.arange(12)*math.pi/6]
    f = card(R, 'dial', q, q, dial); r0 = 1.84; M = lambda P: P; Z = 0.
    A = np.arange(96)*2*np.pi/96; R.add(R.mat('dial', (1, 1, 1), .28, img=f, uv=True, coat=.4), np.c_[r0*np.cos(A), r0*np.sin(A), np.full(96, .30)], [tuple(range(96))], uv=np.c_[.5+.5*np.cos(A), .5+.5*np.sin(A)])
    R.lathe(0, 0, 0, [(.01, -.30), (1.9, -.30), (2.12, -.18), (2.16, .10), (2.10, .28)], br, 128); R.lathe(0, 0, 0, [(2.10, .28), (2.08, .40), (1.98, .50), (1.90, .50), (1.84, .42), (1.84, .29)], st, 128); [R.lathe(0, 0, 0, [(1.84, .42), (1.72, .33), (1.72, .30)], R.c((.12, .13, .15), .4), 128)]
    for i in range(12):
        a = math.pi/2-i*math.pi/6; L = (1.22, 1.60) if i not in (6,) else (1.50, 1.60); w = .055 if i % 3 else .075; c, s = math.cos(a), math.sin(a); [R.add(wh, [(l*c-o*s, l*s+o*c, z) for z in (.30, .37) for l, o in ((L[0], -w), (L[1], -w), (L[1], w), (L[0], w))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])]
    def hand(a, L, w, z, m, back=.25): c, s = math.cos(a), math.sin(a); P = [(-back, -w*.6), (0, -w), (L*.82, -w*.8), (L, 0), (L*.82, w*.8), (0, w), (-back, w*.6)]; R.prism([(x*c-y*s, x*s+y*c) for x, y in P], z, z+.025, m)
    hand(math.radians(90-306), .98, .085, .42, wh); hand(math.radians(90-54), 1.48, .06, .47, wh); hand(math.radians(90-205), 1.62, .012, .51, rd, .45); R.cyl(0, 0, .30, .56, .09, wh, 32); R.add(wh, [(-.012, -.773, .32), (.012, -.773, .32), (.115, -.58, .32), (.09, -.565, .32)], [(0, 1, 2, 3)])
    R.lathe(2.16, 0, .02, [(.001, 0)], st, 8) if False else None; P = [(np.array([2.10+x, 0, .02])) for x in (0, .12, .14, .40, .44)]; B = np.arange(40)*2*np.pi/40; R.loft([np.c_[np.full(40, p[0]), (rr+.02*np.sign(np.cos(B*20)))*np.cos(B), .02+(rr+.02*np.sign(np.cos(B*20)))*np.sin(B)] for p, rr in zip(P, (.16, .16, .27, .27, .20))], st, False)
    le = R.mat('leather', (.075, .030, .016), .42, noise=.25, nscale=9., bump=.25); th = R.c('#c9a97a', .7)
    for s in (-1, 1):
        for x in (-1.02, 1.02): R.loft([np.array([(x+a_, s*yy, zz+b_) for a_, b_ in ((-.13, -.12), (.13, -.12), (.13, .12), (-.13, .12))][::s]) for yy, zz in ((1.70, .08), (2.05, .06), (2.35, -.08), (2.55, -.26))], br, False)
        S = np.linspace(0, 1, 26); y = 2.12+5.2*S; z = -.10-2.6*S**1.8; [R.loft([np.c_[w*np.clip(np.cos(B)*1.6, -1, 1), np.full(40, s*yy), zz+.13*np.clip(np.sin(B)*1.5, -1, 1)*(1-.0*t)][::s] for t, yy, zz in zip(S, y, z) for w in (.90-.16*t,)], le)]
        for x in (-1, 1): [R.tube([(x*(.80-.16*t), s*yy, zz+.135), (x*(.80-.16*(t+.012)), s*(yy+.075), zz+.133)], .016, th, 6) for t, yy, zz in zip(np.linspace(.02, .95, 38), 2.12+5.2*np.linspace(.02, .95, 38), -.10-2.6*np.linspace(.02, .95, 38)**1.8)]
    R.quad([(-40, -40, -3.2), (40, -40, -3.2), (40, 40, -3.2), (-40, 40, -3.2)], R.mat('nav', (.020, .045, .075), .85)); soft(R, (-6, 5, 7), (0, 0, 0), 900, (.9, .96, 1.), 3, 7); soft(R, (7, -1, 4), (0, 0, 0), 260, (1., .85, .7), 1, 6); soft(R, (0, -9, 6), (0, 0, 0), 160, (.8, .9, 1.), 8, 2); soft(R, (-9, -7, 3), (-4, 0, -3), 160, (.6, .8, 1.), 3, 3); return dict(loc=(-1.75, -3.6, 15.5), to=(-1.75, .05, 0), lens=58, world=(.02, .03, .045), f=0, up='Y')
@shot(1080, 540)
def whisky(R):
    wd = R.mat('bar', (.50, .32, .20), .16, img='wood', tile=6., coat=.6); R.box(-30, -8, -.5, 30, 5, 0, wd); g = R.mat('g', (1, 1, 1), glass=True); am = R.mat('am', (1., .47, .10), 0., glass=True); ice = R.mat('ice', (.97, .99, 1.), 0., glass=True); X = 2.7
    R.lathe(X, 0, 0, [(.001, .01), (1.05, .01), (1.18, .06), (1.24, .20), (1.36, 2.9), (1.345, 2.95), (1.29, 2.93), (1.20, .62), (1.10, .52), (.001, .50)], g, 96); R.lathe(X, 0, 0, [(.001, .505), (1.095, .525), (1.194, .625), (1.250, 1.72), (1.235, 1.735), (.001, 1.72)], am, 96)
    for x, y, z, a, s in ((X-.28, -.10, 1.62, .5, .50), (X+.52, .22, 1.52, 1.1, .42)): P = [ring(0, 0, q, s-d, s-d, 5., 40) for q, d in ((-s, .10), (-s+.04, .03), (-s+.12, 0), (s-.12, 0), (s-.04, .03), (s, .10))]; T = mathutils.Euler((.35, .25*(1 if a < 1 else -1), a)).to_matrix(); R.loft([(p@np.array(T).T)+[x, y, z] for p in P], ice)
    r = R.rng
    for i in range(46): k = r.integers(4); R.ball(r.uniform(-17, 17), r.uniform(16, 30), r.uniform(-1, 11), r.uniform(.16, .30), R.mat(f'bk{k}', [(1., .55, .20), (1., .72, .38), (1., .36, .12), (.95, .80, .60)][k], glow=[16, 13, 12, 10][k]), 10)
    [bottle(R, x, 9+.4*math.sin(x), 0, h, R.mat(f'bo{i % 3}', [(.25, .09, .02), (.05, .12, .06), (.30, .16, .05)][i % 3], .08), r=.75) for i, (x, h) in enumerate(((-9, 6.5), (-6.6, 7.2), (-4.4, 6.2), (6.8, 7), (9, 6.4)))]
    R.quad([(-40, 34, -5), (40, 34, -5), (40, 34, 25), (-40, 34, 25)], R.c((.035, .014, .007), .9)); o = R.light('AREA', (X-.2, 5.5, 2.1), 190, (1., .62, .30), 4.6, to=(X, 0, 1.4)); o.visible_glossy = False; soft(R, (X+4, -2, 5), (X, 0, 1), 170, (1., .85, .65), .8, 4); soft(R, (-3, -5, 6), (0, 0, 0), 120, (1., .7, .45), 4, 2); return dict(loc=(0, -12.5, 2.5), to=(0, 0, 1.75), lens=50, world=(.012, .007, .004), f=.10, focus=(X, -.9, 1.6))
@shot(840, 840)
def jewel(R):
    n = 150; X, Y = np.meshgrid(np.linspace(-9, 9, n), np.linspace(-9, 9, n)); q = lambda f, a, p: np.sin(f*(X*math.cos(a)+Y*math.sin(a))+p+.9*np.sin(.5*f*(Y*math.cos(a)-X*math.sin(a))+p*2)); w = np.clip(np.hypot(X, Y-.4)/4.5-.55, 0, 1.6); Z = w*(.42*np.abs(q(.9, .5, 1))+.30*np.abs(q(1.4, 1.3, 2.4))+.15*q(2.2, .9, .3)); R.add(R.mat('velvet', (.016, .034, .080), .50, noise=.12, nscale=60.), np.c_[X.ravel(), Y.ravel(), Z.ravel()], [(i*n+j, i*n+j+1, i*n+n+j+1, i*n+n+j) for i in range(n-1) for j in range(n-1)], True)
    pe = [R.mat(f'pearl{k}', c, .16, coat=1.) for k, c in enumerate(((.86, .80, .74), (.88, .78, .74), (.82, .80, .78)))]; go = R.c((.95, .70, .38), .18, 1.)
    for k, (rx, ry, y0, r0, m) in enumerate(((3.1, 3.3, 1.35, .30, 56), (2.35, 2.5, 1.65, .24, 54))):
        T = np.linspace(-.02, 1.02, 2000)*2*np.pi-np.pi/2; P = np.c_[rx*np.cos(T)*(1+.05*np.sin(3*T+k)), y0+ry*np.sin(T)*(1+.04*np.sin(2*T))]; S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = 0.
        while s < S[-1]*.962: x, y = np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1]); d = min(s, S[-1]*.962-s)/S[-1]; r = r0*(1.25-.5*(1-math.cos(min(d*2, 1)*math.pi))/2); R.ball(x, y, r+w[np.argmin(np.abs(Y[:, 0]-y)), np.argmin(np.abs(X[0]-x))]*.2, r, pe[int(R.rng.integers(3))], 28); s += 2*r*.985
    di = R.mat('dia', (1, 1, 1), glass=True); R.lathe(0, -2.75, .35, [(.001, -.02), (.42, .42), (.44, .47), (.25, .62), (.001, .62)], di, 8, smooth=False); R.lathe(0, -2.75, .30, [(.46, .40), (.50, .45), (.50, .52), (.45, .54)], go, 40); R.tube([(0, -2.2, .55), (0, -2.05, .5)], .07, go); soft(R, (-5, 4, 8), (0, 0, 0), 1150, (1., .95, .9), 3, 3); soft(R, (6, 1, 5), (0, 0, 0), 420, (.65, .80, 1.), 1, 6); soft(R, (0, -8, 5), (0, -2, 0), 120, (1., .85, .7), 5, 1); return dict(loc=(0, -8.2, 13.5), to=(0, -.55, 0), lens=52, world=(.04, .055, .09), f=.10, focus=(0, -2, .3))
@shot(840, 1120)
def piano(R):
    iv = R.mat('ivory', (.80, .77, .70), .14, coat=.8); eb = R.mat('ebony', (.012, .011, .010), .20, coat=.7); la = R.mat('lacq', (.008, .007, .007), .04, coat=1.); fe = R.c('#7a1218', .95); go = R.c((.85, .62, .30), .2, 1.); w = .235
    for i in range(-22, 23):
        x = i*w; dn = -.045 if i in (1, 3, 5) else 0.; R.box(x+.004, 0, -.2+dn, x+w-.004, 1.5, dn, iv)
        if i % 7 not in (2, 6): xx = x+w+(.02 if i % 7 in (1, 5) else -.02 if i % 7 in (0, 3) else 0); R.loft([np.array([(xx-a, y0, z), (xx+a, y0, z), (xx+a, 1.5, z), (xx-a, 1.5, z)]) for a, y0, z in ((.062, .50, -.05), (.060, .505, .09), (.045, .54, .122))], eb, False)
    R.box(-9, 1.5, -.2, 9, 1.56, .16, fe); R.box(-9, 1.56, -.3, 9, 1.75, 3.2, la); R.box(-9, -.30, -.5, 9, -.03, -.06, la); [F.width('KANADE', 'cinzel-600', 10)]; f = card(R, 'kanade', 900, 160, lambda d, k: (d.rectangle([0, 0, 900, 160], fill=(4, 4, 4)), F.text(d, (450, 82), 'KANADE', 'cinzel-600', 100, (232, 190, 112), 'mm', .3))); R.quad([(-.2, 1.555, .55), (1.6, 1.555, .55), (1.6, 1.555, .87), (-.2, 1.555, .87)], R.mat('kn', (1, 1, 1), .1, img=f, uv=True, coat=1.))
    soft(R, (-4, -1, 5), (.3, .8, 0), 420, (1., .80, .55), 1.2, 3); soft(R, (5, 1.2, 2.6), (0, .8, 0), 150, (1., .62, .34), .4, 2.5); soft(R, (0, -4, 3), (0, 1.6, .5), 40, (.7, .82, 1.), 3, 1); return dict(loc=(-2.1, -2.7, 2.35), to=(.30, .62, .02), lens=46, world=(.006, .005, .005), f=.10, focus=(.2, .42, 0), bevel={'ivory': .012, 'ebony': .010, 'lacq': .02})
@shot(1080, 720)
def cosmetic(R):
    cyc(R, (.80, .42, .47), .5); go = R.c((.93, .64, .36), .14, 1.); bk = R.c('#1c0d12', .12, coat=1.); p2 = R.mat('pl', (.82, .50, .54), .35); R.cyl(2.3, .3, 0, .5, 2.5, p2, 96); R.cyl(3.4, 1.2, .5, 1.15, 1.25, p2, 80)
    for x, y, z, col, h, a in ((1.05, -.1, .5, '#a8101f', 1.25, .4), (2.35, .05, .5, '#c93a56', 1.0, -.5), (3.45, 1.1, 1.15, '#6e1228', 1.15, .2)):
        rbox(R, x, y, z, z+1.55, .47, .47, .05, bk, 7.); R.cyl(x, y, z+1.55, z+1.75, .43, go, 48); R.cyl(x, y, z+1.75, z+2.35, .36, go, 48); li = R.mat('lip'+col, col, .30, coat=.35); B = np.arange(48)*2*np.pi/48; ca, sa = math.cos(a), math.sin(a); r = .30; top = z+2.35+h; k = lambda rr, q: np.c_[x+rr*np.cos(B), y+rr*np.sin(B), q]; sl = .62*(np.cos(B)*ca+np.sin(B)*sa); R.loft([k(r, np.full(48, z+2.3)), k(r, top-.42+sl*r/.3*.30), k(r*.96, top-.38+sl*.29), k(r*.86, top-.35+sl*.26), k(.01, np.full(48, top-.35))], li)
    x, y = -1.75, -1.0; R.tube([(x-1.0, y, .47), (x+.95, y+.35, .47)], .47, bk, 40); R.tube([(x+.95, y+.35, .47), (x+1.10, y+.377, .47)], .43, go, 40)
    n = 60; U = np.linspace(-1, 1, n); r = R.rng; V = [(-3.6+2.6*u+.5*v, -2.7+.5*math.sin(2*u+1)+v*(.34+.12*math.sin(5*u)), .015+.10*max(0, 1-(v/.95)**2)*(1+.25*math.sin(9*v+2*u))*max(0, 1-u**8)) for u in U for v in np.linspace(-1, 1, 24)]; R.add(R.mat('smear', (.45, .02, .045), .22, coat=.8), V, [(i*24+j, i*24+24+j, i*24+25+j, i*24+j+1) for i in range(n-1) for j in range(23)], True)
    soft(R, (-6, -4, 8), (1, 0, 1), 1100, (1., .93, .88), 2, 2); soft(R, (7, -1, 5), (2, 0, 2), 380, (1., .75, .72), 1, 6); soft(R, (0, -3, 12), (0, 2, 0), 700, (1., .95, .95), 8, 8); return dict(loc=(-.6, -16, 4.6), to=(-.6, 0, 2.05), lens=60, world=(.16, .11, .12), f=0)
@shot(1080, 720)
def senbei(R):
    from scipy import ndimage as nd
    cyc(R, (.80, .52, .07), .7, y=14); r = R.rng; no = R.mat('nori', (.010, .018, .010), .55, noise=.35, nscale=14., bump=.5); mats = [R.mat(f'sen{k}', c, .55, noise=.42, nscale=5.+k, bump=.5, coat=.06) for k, c in enumerate(((.42, .16, .035), (.50, .21, .055), (.36, .12, .025)))]
    def cracker(x, y, z, a, tilt, R0, k, band):
        nr, na = 34, 110; t = np.linspace(0, 1, nr); A = np.arange(na)*2*np.pi/na; N = nd.zoom(r.normal(0, 1, (7, 14)), (nr/7, na/14), order=3, grid_mode=True, mode='grid-wrap')[:nr, :na]; N2 = nd.gaussian_filter(r.normal(0, 1, (nr, na)), 1.3, mode='wrap')*2.5; cc = smooth_(t/.30)[:, None]; N = N*cc; N2 = N2*cc; hh = .13*(1-t**8)[:, None]+.055*N*(1-t[:, None]**4)+.020*N2*(1-t[:, None]**6)+.10*(t[:, None]-.5)**2; rr = R0*t[:, None]*(1+.018*np.sin(5*A+k)+.012*np.sin(11*A+2*k)); T = np.array(mathutils.Euler((tilt, 0, a)).to_matrix()); q = lambda P: P@T.T+[x, y, z]
        up = np.stack([rr*np.cos(A), rr*np.sin(A), hh], -1); dn = up*np.array([1, 1, 0])-np.array([0, 0, .10])+np.stack([0*rr, 0*rr, .05*N*(1-t[:, None]**2)], -1); f = lambda s: [(i*na+j, i*na+(j+1) % na, (i+1)*na+(j+1) % na, (i+1)*na+j)[::s] for i in range(nr-1) for j in range(na)]; R.add(mats[k % 3], q(up.reshape(-1, 3)), f(-1), True); R.add(mats[k % 3], q(dn.reshape(-1, 3)), f(1), True); R.add(mats[k % 3], q(np.vstack([up[-1], dn[-1]])), [(j, na+j, na+(j+1) % na, (j+1) % na) for j in range(na)], True)
        if band:
            U, V = np.meshgrid(np.linspace(-.42, .42, 24), np.linspace(-1.03, 1.03, 60)); X_, Y_ = U*R0, V*R0; rad = np.clip(np.hypot(X_, Y_)/R0, 0, 1); I = rad*(nr-1); J = (np.arctan2(Y_, X_) % (2*np.pi))/(2*np.pi)*na; H = nd.map_coordinates(hh, [I, J], order=1, mode='grid-wrap')+.022-.35*np.clip(np.hypot(X_, Y_)/R0-1, 0, 1); R.add(no, q(np.stack([X_, Y_, H], -1).reshape(-1, 3)), [(i*24+j, i*24+j+1, i*24+25+j, i*24+24+j) for i in range(59) for j in range(23)], True)
    cracker(-4.6, .9, 1.75, .3, 1.12, 1.95, 0, True); cracker(-2.2, 1.6, 1.62, -.4, 1.18, 1.80, 1, False); cracker(-3.6, -1.9, .22, .8, .10, 1.85, 2, True); cracker(-.9, -1.2, .20, 2.2, .06, 1.70, 0, True); cracker(-6.6, -.8, .20, 1.4, .05, 1.6, 1, False); cracker(-1.9, -2.6, .55, .5, .20, 1.5, 1, False)
    for i in range(60): x, y, s = r.uniform(-8, 1.5), r.uniform(-4.6, -.5), r.uniform(.03, .11); R.ball(x, y, s*.5, s, mats[i % 3], 6)
    soft(R, (-9, -2, 9), (-3, 0, 1), 1300, (1., .90, .76), 2, 2); soft(R, (5, -5, 6), (-2, 0, 1), 260, (1., .9, .8), 4, 4); soft(R, (-2, 7, 9), (-3, 0, 1), 420, (1., .88, .7), 5, 2); return dict(loc=(0, -15.5, 6.2), to=(0, 0, 1.85), lens=52, world=(.20, .17, .12), f=0)
@shot(912, 1368)
def fashion(R):
    cyc(R, (.50, .47, .42), .75, w=60, y=30, h=60, r=14); m = R.mat('silk', (.018, .019, .024), .58, noise=.15, nscale=3.); fo = R.c('#d8d0c4', .5); S0 = dict(R.B); R.B = {}; body(R, 0, 0, .56, fo, .96, .3); dress(R, 0, 0, 0, m, .3, L=1.42, flare=.50, folds=11, seed=5, waist=.125)
    for b in R.B.values(): b['v'] = [v*[10., 10., 10.] for v in b['v']]
    R.B.update(S0); soft(R, (-14, -10, 24), (0, 0, 9), 9000, (1., .94, .86), 3, 3); soft(R, (13, 6, 14), (0, 0, 9), 3200, (.80, .90, 1.), 1.5, 14); soft(R, (0, -20, 5), (0, 0, 8), 900, (1., .95, .9), 14, 6); return dict(loc=(0, -52, 9.7), to=(0, 0, 9.75), lens=69, world=(.10, .10, .10), f=0)
@shot(1200, 720)
def travel_coast(R):
    """calm sea after sunset, headlands and a small sail; here 1 unit = 1 m"""
    me = bpy.data.meshes.new('sea'); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('sea', me); R.sc.collection.objects.link(o); m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = 7; m.repeat_y = 11; m.resolution = m.viewport_resolution = 13; m.spatial_size = 60; m.size = 1.; m.wave_scale = .55; m.wind_velocity = 5.5; m.choppiness = .9; m.wave_alignment = .25; m.random_seed = 4; o.location = (-210, -10, 0)
    w = R.mat('water', (.004, .030, .040), .05, coat=0.); R.mats['water'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.33; me.materials.append(R.mats['water']); R.quad([(-6000, 600, -.3), (6000, 600, -.3), (6000, 9000, -.3), (-6000, 9000, -.3)], R.c((.01, .05, .065), .22))
    r = np.random.default_rng(3); hz = [((.17, .16, .22), 3400, -2600, 700, 330, 1), ((.085, .085, .125), 2300, -2100, 120, 250, 2), ((.030, .036, .052), 1300, -1200, -260, 120, 3)]
    for col, y, x0, x1, H, sd in hz:
        x = np.linspace(x0, x1, 220); t = (x-x0)/(x1-x0); q = np.random.default_rng(sd); h = H*np.sin(np.pi*np.clip(t, 0, 1))**.75*(1+.22*np.sin(7*t+sd)+.10*np.sin(17*t+2*sd)+.03*np.sin(53*t))+q.normal(0, H*.012, 220); h = np.maximum(h*np.clip((1-t)*4, 0, 1), -1); V = np.r_[np.c_[x, np.full(220, y), np.full(220, -2)], np.c_[x, np.full(220, y), h]]; R.add(R.mat(f'hill{sd}', col, glow=1.), V, [(i, i+1, 221+i, 220+i) for i in range(219)])
    X, Y = 21., 75.; hu = R.c((.75, .73, .70), .3); sa = R.mat('sail', (.80, .77, .72), .8, trans=.35); L = np.linspace(-3.6, 3.9, 16); R.loft([np.array([(X+l, Y-b, .95+.05*(l/4)**2), (X+l, Y-b*.75, .25), (X+l, Y, -.1), (X+l, Y+b*.75, .25), (X+l, Y+b, .95+.05*(l/4)**2)]) for l in L for b in (1.05*math.sqrt(max(1-((l+.9)/4.85)**2, .001)),)], hu); R.tube([(X+.4, Y, .8), (X+.4, Y, 11.2)], .06, hu); R.tube([(X+.4, Y, 1.9), (X-3.3, Y-.6, 1.9)], .05, hu)
    def sail(P0, P1, P2, bulge): R.add(sa, [tuple(np.array(P0)*(1-u)*(1-v)+np.array(P1)*u*(1-v)+np.array(P2)*v+np.array([0, -bulge*math.sin(math.pi*u)*(1-v)*math.sin(math.pi*min(v+.25, 1)), 0])) for v in np.linspace(0, 1, 14) for u in np.linspace(0, 1, 14)], [(i*14+j, i*14+j+1, i*14+j+15, i*14+j+14) for i in range(13) for j in range(13)], True)
    sail((X-3.2, Y-.6, 2.0), (X+.35, Y, 2.0), (X+.38, Y, 11.0), .5); sail((X+.6, Y, 1.5), (X+3.7, Y, 1.2), (X+.5, Y, 9.6), .45); soft(R, (-60, 220, 60), (X, Y, 3), 420000, (1., .62, .40), 40, 40).visible_glossy = False
    return dict(loc=(0, 0, 3.4), to=(0, 100, 5.5), lens=34, world=(0, 0, 0), f=0, sky=True)
def dusk(sc):
    """afterglow with thin cloud bands, as a world picture"""
    H, W = 512, 1024; el = (np.pi/2-(np.arange(H)+.5)/H*np.pi)[:, None]; az = ((np.arange(W)+.5)/W*2*np.pi)[None]; e = np.degrees(np.maximum(el, 0)); g = np.exp(-(((np.degrees(az)-90+180) % 360-180+14)/55)**2); mixc = lambda a, b, t: np.array(a)*(1-t[..., None])+np.array(b)*t[..., None]; z = np.zeros((H, W)); t1 = np.clip(1-np.exp(-e/7.), 0, 1)+z; c = mixc((1.15, .50, .20), (.34, .33, .46), t1)*(.45+.75*g[..., None]); c = mixc(c, (.055, .12, .28), np.clip(1-np.exp(-(e/27.)**1.2), 0, 1)+z) if False else c*(1-(1-np.exp(-(e/24.)**1.2)+z)[..., None])+np.array((.06, .13, .30))*(1-np.exp(-(e/24.)**1.2)+z)[..., None]
    from scipy import ndimage as nd; r = np.random.default_rng(8); n = sum(a*nd.zoom(r.normal(0, 1, (sy, sx)), (H/sy, W/sx), order=3, grid_mode=True, mode='grid-wrap') for a, sy, sx in ((1., 44, 10), (.6, 90, 26), (.35, 170, 70))); k = np.clip(n*.55-.15, 0, 1)*np.exp(-((e-13)/10)**2); c = c*(1-k[..., None]*.75)+np.array((1.15, .42, .30))*(k*(.35+.65*g))[..., None]*.75; c[H//2:] = (.02, .05, .07)
    im = bpy.data.images.new('dusk', W, H, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.dstack([c[::-1, ::-1], np.ones((H, W))]).astype(np.float32).ravel()); im.update(); return im
def render(n, spp, scale, th):
    w, h, fn = SHOT[n]; t = time.time(); R = Room(1, 1, 1, 7); k = fn(R); R.build(); sc = R.sc; cam = bpy.data.cameras.new('c'); cam.lens = k['lens']; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL' if w >= h else 'VERTICAL'; o = bpy.data.objects.new('c', cam); o.location = k['loc']; o.rotation_euler = (mathutils.Vector(k['to'])-mathutils.Vector(k['loc'])).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; cam.clip_end = 500
    if k['f']: cam.dof.use_dof = True; cam.dof.focus_distance = (mathutils.Vector(k['focus'])-mathutils.Vector(k['loc'])).dot((mathutils.Vector(k['to'])-mathutils.Vector(k['loc'])).normalized()); cam.dof.aperture_fstop = cam.lens/1000/(2*k['f'])
    for q in sc.objects:
        if q.type == 'MESH' and (b := k.get('bevel', {}).get(q.data.materials[0].name)): m = q.modifiers.new('b', 'BEVEL'); m.width = b; m.segments = 3
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (*k['world'], 1); sc.world = wd
    if k.get('sky'): N, L = wd.node_tree.nodes, wd.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = dusk(sc); L.new(e.outputs[0], N['Background'].inputs[0]); cam.clip_end = 20000
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = int(w*scale), int(h*scale); r.threads_mode = 'FIXED'; r.threads = th; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True; cy.max_bounces = 14; cy.transmission_bounces = 12; cy.glossy_bounces = 6; cy.sample_clamp_indirect = 10; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .015
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'; r.filepath = f'{CACHE}/{n}.png'; bpy.ops.render.render(write_still=True); print(f'{n:10s} {time.time()-t:6.1f}s', flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k)+1]) if k in a else d; [render(n, opt('--spp', 64), opt('--scale', 1.), opt('--threads', 1)) for i, n in enumerate(a or list(SHOT)) if n in SHOT]
