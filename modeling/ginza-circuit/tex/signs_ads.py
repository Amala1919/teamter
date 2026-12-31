"""Sheet `ads`: 16 invented posters, billboards and LED pictures."""
from sheet import *
S = 'ads'; MI, MIB, KG, YB, ANT = 'shippori-mincho-b1-500', 'shippori-mincho-b1-800', 'zen-kaku-gothic-new-700', 'yuji-boku-400', 'zen-antique-400'
def ad(name, w, h, px, **k): return item(S, name, w, h, px/w, k.pop('kind', 'poster'), **k)
def field(c, fn):
    y, x = np.mgrid[0:c.H, 0:c.W].astype(np.float32); c.put(np.clip(fn(x/c.W, y/c.H, c.W/c.H), 0, 1).astype(np.float32))
V = lambda s: np.array(hx(s), np.float32)/255
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lay(a, b, t): return a*(1-t[..., None])+b*t[..., None]
def film(c, amp=.02): n = c.rng.normal(0, 1, (c.H, c.W, 1)).astype(np.float32); c.put(c.arr()+amp*n)
def bokeh(c, n, cols, r0, r1, k=.5, y0=0., y1=1.):
    a = c.arr(); L = np.zeros_like(a); y, x = np.mgrid[0:c.H, 0:c.W].astype(np.float32)/c.k
    for i in range(n):
        r = c.rng.uniform(r0, r1); cx, cy = c.rng.uniform(0, c.w), c.rng.uniform(y0, y1)*c.h; X0, X1, Y0, Y1 = [int(max(v, 0)*c.k) for v in (cx-r*1.1, cx+r*1.1, cy-r*1.1, cy+r*1.1)]; d = np.hypot(x[Y0:Y1, X0:X1]-cx, y[Y0:Y1, X0:X1]-cy)/r; m = (1-sm(.9, 1.02, d))*(.55+.45*d**3); L[Y0:Y1, X0:X1] += m[..., None]*V(cols[i % len(cols)])*c.rng.uniform(.3, 1)*k
    c.put(1-(1-a)*np.exp(-L))
def photo(c, name, dark=1.):
    """rendered product picture (posters.py) behind the lettering"""
    c.im = Image.open(WORK+f'/tex_cache/ads/{name}.png').convert('RGB').resize((c.W, c.H), Image.LANCZOS); c.d = ImageDraw.Draw(c.im)
@ad('perfume', 3., 4., 760)
def _(c): photo(c, 'perfume'); c.text(1.5, .44, 'nuit claire', 'playfair-display-400', .40, '#fff6ea', 'mm', .04); c.text(1.5, 3.80, 'EAU DE PARFUM', 'josefin-sans-400', .12, '#fff6ea', 'mm', .4)
@ad('watch', 4., 3., 1000)
def _(c): photo(c, 'watch'); c.text(.95, 1.15, '時を、', MI, .34, '#f2efe6', 'mm', .1); c.text(1.15, 1.62, '刻む。', MI, .34, '#f2efe6', 'mm', .1); c.text(1.05, 2.55, 'KIZAMI CHRONOGRAPHES', 'cinzel-400', .085, '#d9bb72', 'mm', .2)
@ad('theatre', 3., 4.2, 700)
def _(c):
    field(c, lambda x, y, s: lay(V('#e8d5a8'), V('#c9552c'), sm(.0, .9, y))); c.disc(1.5, 1.75, 1.0, '#f7ecd0')
    for k, (col, b, am, f) in enumerate([('#6a7f86', 2.3, .22, 2.1), ('#3b5560', 2.75, .20, 2.9), ('#1b2c36', 3.2, .16, 3.7)]): xs = np.linspace(0, 3, 90); c.poly([(x, b-am*np.sin(x*f+k*2)-.07*np.sin(x*f*2.7)) for x in xs]+[(3, 4.2), (0, 4.2)], col)
    c.line([(.2, 3.05), (.9, 2.82), (1.5, 2.76), (2.1, 2.82), (2.8, 3.05)], '#8a1f1c', .06); [c.line([(x, 2.80+.09*(x-1.5)**2*1.1), (x, 3.2)], '#8a1f1c', .03) for x in np.linspace(.4, 2.6, 12)]; c.vtext(2.5, .25, '雪待橋', YB, .62, '#1c1210', 1.05); c.vtext(.45, .30, '銀宵座 十一月', MIB, .20, '#1c1210', 1.1); c.text(1.5, 3.85, '全十二景  ひと月限りの公演', MIB, .17, '#f7ecd0', 'mm', .05)
@ad('winter_sale', 3., 2., 900)
def _(c): field(c, lambda x, y, s: lay(V('#c3121c'), V('#7a0a14'), sm(.2, 1.2, np.hypot(x-.3, y-.2)))); [c.text(c.rng.uniform(0, 3), c.rng.uniform(0, 2), '＊', KG, c.rng.uniform(.05, .22), '#e8606a') for _ in range(46)]; c.text(1.5, .66, 'WINTER SALE', 'bodoni-moda-600', .40, '#ffffff', 'mm', .04, 2.5); c.text(1.5, 1.28, '最大50%OFF', 'noto-sans-jp-900', .38, '#ffe36a', 'mm', .02, 2.4); c.text(1.5, 1.72, '銀扇百貨店  11.28 – 12.7', MIB, .15, '#ffffff', 'mm', .06, 2.4)
@ad('travel_coast', 4., 2.4, 1000)
def _(c): photo(c, 'travel_coast'); c.text(1.02, .42, '冬は、南へ。', MIB, .29, '#ffffff', 'mm', .06); c.text(1.02, .76, 'AMATSU AIR', 'montserrat-600', .12, '#ffffff', 'mm', .2)
@ad('piano', 3., 4., 700)
def _(c): photo(c, 'piano'); c.text(1.5, 3.30, '夜に、音を置く。', MI, .21, '#efe3c8', 'mm', .1); c.text(1.5, 3.70, '奏ピアノ店  銀座', MI, .14, '#e8c98a', 'mm', .2)
@ad('led_waves', 9., 5., 1100, kind='led')
def _(c): field(c, lambda x, y, s: lay(lay(V('#050a2a'), V('#1b4bff'), sm(.2, .9, .5+.5*np.sin(5*x+3*np.sin(3*y+2*x)+4*y))), V('#ff4f9a'), sm(.55, 1.0, .5+.5*np.sin(7*x-5*y+2*np.sin(4*x))))*(.75+.35*np.sin(40*(y+.12*np.sin(5*x)))[..., None]**2))
@ad('led_city', 9., 5., 1100, kind='led')
def _(c): c.grad('#1a0b3a', '#f0507a'); bokeh(c, 60, ['#ffd27a', '#ff7ab0', '#7ad8ff'], .10, .55, .7, .35, 1.); c.text(4.5, 2.1, 'GINZA', 'montserrat-800', 1.5, '#ffffff', 'mm', .06); c.text(4.5, 3.35, 'STREET CIRCUIT', 'montserrat-300', .62, '#ffffff', 'mm', .2); c.text(4.5, 4.25, '本日予選  明日決勝', KG, .42, '#fff0a8', 'mm', .1)
@ad('led_vertical', 4., 8., 620, kind='led')
def _(c): field(c, lambda x, y, s: lay(lay(V('#021a1c'), V('#0bd3a8'), sm(.3, 1, .5+.5*np.sin(9*y+2.2*np.sin(3*x+3*y)))), V('#f6ff7a'), sm(.7, 1.1, .5+.5*np.sin(14*y-5*x)))); c.vtext(2, 1.1, '雲の上へ', KG, 1.05, '#ffffff', 1.2); c.text(2, 6.9, 'kumotel', 'zen-maru-gothic-700', .72, '#ffffff')
@ad('fashion', 4., 6., 760)
def _(c): photo(c, 'fashion'); c.text(2, .60, 'ORIEL', 'italiana-400', .85, '#1a1a1a', 'mm', .22); c.text(2, 5.72, 'AUTOMNE — HIVER', 'josefin-sans-300', .19, '#f2eee6', 'mm', .3)
@ad('whisky', 4., 2., 900)
def _(c): photo(c, 'whisky'); c.text(1.25, .80, '樽の底', YB, .50, '#ffe2ae', 'mm', .1); c.text(1.25, 1.25, 'WHISKY & QUIET NIGHTS', 'cormorant-garamond-600', .14, '#ffce8a', 'mm', .15)
@ad('exhibition', 2.4, 3.4, 640)
def _(c): c.rect(0, 0, 2.4, 3.4, '#f1ede2'); c.rect(.25, .3, 1.35, 1.75, '#1d4f8f'); c.disc(1.45, 1.6, .55, '#e2562c'); c.poly([(.5, 2.35), (1.9, 1.2), (2.1, 2.35)], '#f0b21c'); c.line([(.3, 2.0), (2.1, .45)], '#111111', .04); c.text(.25, 2.68, '線と余白', ANT, .27, '#111111', 'lm', .1); c.text(.25, 2.98, 'LINE / SILENCE', 'josefin-sans-600', .14, '#111111', 'lm', .1); c.text(.25, 3.2, 'GALLERY 余白  11.1 – 12.24', KG, .09, '#111111', 'lm')
@ad('jewel', 3., 3., 700)
def _(c): photo(c, 'jewel'); c.text(1.5, 2.45, 'SHIRASHIO', 'cinzel-400', .26, '#f2ece2', 'mm', .22); c.text(1.5, 2.72, '海が、ひと粒。', MI, .14, '#cfd8e6', 'mm', .15)
@ad('race_poster', 2.4, 3.4, 640)
def _(c):
    field(c, lambda x, y, s: lay(V('#0d1430'), V('#f2653a'), sm(.1, .75, y))); [c.rect(x, 1.9-h, x+.17, 1.9, '#0b1024') for x, h in zip(np.arange(0, 2.4, .18), [.5, .8, .6, 1.1, .7, .95, .55, 1.25, .8, .6, 1.0, .7, .9, .5])]; c.poly([(1.05, 1.9), (1.35, 1.9), (2.6, 3.4), (-.2, 3.4)], '#191b22'); [c.poly([(1.2-.012-k*.03, 1.95+k*.32), (1.2+.012+k*.03, 1.95+k*.32), (1.2+.016+k*.04, 2.10+k*.32), (1.2-.016-k*.04, 2.10+k*.32)], '#f4f4f0') for k in range(3)]; c.text(1.2, .45, 'GINZA', 'barlow-condensed-800', .62, '#ffffff', 'mm', .06); c.text(1.2, .86, 'STREET CIRCUIT', 'barlow-condensed-600', .24, '#f2c100', 'mm', .1); c.text(1.2, 3.12, '銀座が、サーキットになる夜。', KG, .15, '#ffffff', 'mm', .02)
@ad('cosmetic', 3., 2., 900)
def _(c): photo(c, 'cosmetic'); c.text(.95, .70, 'rouge mira', 'playfair-display-400', .33, '#7a1a34', 'mm', .02); c.text(.95, 1.05, 'くちびるに、夕焼け。', MI, .14, '#7a1a34', 'mm', .08)
@ad('senbei', 3., 2., 900)
def _(c): photo(c, 'senbei'); c.text(2.15, .72, 'ぱりっ。', 'dela-gothic-one-400', .42, '#7a1c1c'); c.text(2.15, 1.18, '銀座ぱりぱり堂', KG, .19, '#3a1a10', 'mm', .04); c.text(2.15, 1.46, 'since 1931', 'playfair-display-700', .15, '#7a1c1c')