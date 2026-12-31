"""Sheet `iroha`: letter boards of the 48 bends, chevrons, warning signs, places, heights, race boards.  python3 signs_iroha.py [--only item,item]"""
import env, sys, json, numpy as np
import sheet
from sheet import *
S = 'iroha'; sheet.DENS[S] = 1.17; NS, NSB, OV, OVB, MI, MIB, BO, SY, BC, SX = 'noto-sans-jp-700', 'noto-sans-jp-900', 'overpass-700', 'overpass-800', 'shippori-mincho-b1-700', 'shippori-mincho-b1-800', 'yuji-boku-400', 'yuji-syuku-400', 'barlow-condensed-700', 'saira-extra-condensed-900'
WHITE, INK, YEL, RED, WOOD, GREEN, VERM = '#f7f6f0', '#15130f', '#f4b61a', '#c8141e', '#4b2f1e', '#0a6b48', '#c93a1e'
sheet.WEAR.update(letter=.16, place=.12, warn=.12, chevron=.10, height=.12, km=.12, notice=.10, turn=.08, plate=.14, map=.05)
B = json.load(open(os.path.join(WORK, 'out', 'bends.json')))
def planks(c, n, base=WOOD, amp=.13, border=True):
    """stained boards with grain, gaps and a planed edge"""
    a = np.zeros((c.H, c.W, 3), np.float32); hb = c.H/n; g = Image.new('RGB', (c.W, c.H)); c.wood(base, 'x', amp); a = c.arr(); y = np.arange(c.H)
    for i in range(n): a[int(i*hb):int((i+1)*hb)] *= 1+c.rng.normal(0, .07)
    for i in range(1, n): d = np.abs(y-i*hb)/c.k; a *= (1-.72*np.exp(-(d/.0022)**2))[:, None, None]; a *= (1+.18*np.exp(-((y-i*hb)/c.k/.004-1.6)**2))[:, None, None]
    if border: ed = np.minimum(np.minimum(np.arange(c.W), c.W-1-np.arange(c.W))[None], np.minimum(y, c.H-1-y)[:, None])/c.k; a *= (1-.45*np.exp(-(ed/.006)**2))[..., None]
    fade = np.linspace(1.10, .92, c.H)[:, None, None]; c.put(a*fade)
def cut(c, fn, paint=(.90, .885, .83), depth=.004):
    """letters cut into wood and painted white: dark upper edge inside, thin light lower edge, chips in the paint"""
    m = C(c.w, c.h, c.k/SS, '#000000'); fn(m); g = np.asarray(m.im.convert('L'), np.float32)/255; d = max(int(depth*c.k), 1); a = c.arr(); sh = np.clip(g-np.roll(g, (d, d//2), (0, 1)), 0, 1); hi = np.clip(np.roll(g, (d, d//2), (0, 1))-g, 0, 1); n = np.asarray(Image.fromarray(c.rng.normal(0, 1, (int(c.h/.004)+2, int(c.w/.016)+2)).astype(np.float32)).resize((c.W, c.H), Image.BICUBIC)); chip = np.clip((n-1.75)*2.2, 0, 1); g2 = g*(1-chip*.8); p = np.array(paint, np.float32)*(1+.03*n[..., None]); a = a*(1-g2[..., None])+p*g2[..., None]; a = a*(1-.55*sh[..., None])+.22*hi[..., None]*np.array([1, .9, .75], np.float32); c.put(a)
def bolts(c, P, r=.011):
    for x, y in P: c.disc(x+.002, y+.003, r*1.15, '#1c120c'); c.disc(x, y, r, '#9c9a94'); c.disc(x-.002, y-.002, r*.55, '#c6c4be')
def leaf(c, x, y, r, col, rot=0.):
    """seven-lobed maple leaf as a mark"""
    A = np.radians(np.array([-52, -12, 32, 90, 148, 192, 232])); R = np.array([.52, .82, 1., 1.12, 1., .82, .52])*r; P = []; q = np.radians(rot)
    for k in range(7):
        a, l = A[k], R[k]; w = .105*r+.02*l; n = np.array([-np.sin(a), np.cos(a)]); d = np.array([np.cos(a), np.sin(a)]); P += [d*l*.42-n*w*.85, d*l*.70-n*w*.95, d*l, d*l*.70+n*w*.95, d*l*.42+n*w*.85]
    P = np.array(P)@np.array([[np.cos(q), np.sin(q)], [-np.sin(q), np.cos(q)]]); c.poly([(x+a, y-b) for a, b in P], col); t = np.array([[-.022, 0], [.022, 0], [.03, -.85], [-.005, -.85]])*r@np.array([[np.cos(q), np.sin(q)], [-np.sin(q), np.cos(q)]]); c.poly([(x+a, y-b) for a, b in t], col)
# ---- the 48 letters
def _kana(b):
    k = f"kana_{b['no']:02d}"; first = b['no'] > 20
    @item(S, k, .90, 1.20, 300, 'letter', kana=b['kana'], no=b['no'], bend_s=b['apex'], side=b['side'], z=round(b['z']))
    def _(c):
        planks(c, 5)
        def f(m): m.text(.45, .118, '第一いろは坂' if first else '第二いろは坂', MIB, .070, '#ffffff', 'mm', .10); m.line([(.14, .185), (.76, .185)], '#ffffff', .006); m.text(.45, .550, b['kana'], SY if b['kana'] in 'い' else BO, .80, '#ffffff', 'mm', 0, stroke=.010); m.line([(.14, .925), (.76, .925)], '#ffffff', .006); m.text(.13, 1.040, str(b['no']), OVB, .150, '#ffffff', 'lm'); m.text(.77, 1.003, '標高', NS, .052, '#ffffff', 'rm', .1); m.text(.77, 1.075, f"{b['z']:,.0f} m", OV, .080, '#ffffff', 'rm')
        cut(c, f); bolts(c, [(.04, .04), (.86, .04), (.04, 1.16), (.86, 1.16)])
for _b in B: _kana(_b)
# ---- turn numbers for the race, orange on black
def _turn(b):
    @item(S, f"turn_{b['no']:02d}", .60, .45, 190, 'turn', no=b['no'], side=b['side'])
    def _(c): c.rect(0, 0, .6, .45, '#14161a'); c.rect(0, 0, .6, .055, VERM); c.text(.235, .255, str(b['no']), SX, .34, WHITE, 'mm'); c.text(.475, .255, b['kana'], MIB, .17, '#f2b63c', 'mm')
for _b in B: _turn(_b)
# ---- chevrons
def chev(c, n, bg, fg, right, pad=.0):
    c.rect(0, 0, c.w, c.h, bg); s = 1 if right else -1; p = c.w/n; h = c.h; t = p*.40
    for i in range(n): x = (i+.5)*p; d = min(h*.36, p*.42); P = [(-t/2, .10*h), (t/2, .10*h), (t/2+d, .5*h), (t/2, .90*h), (-t/2, .90*h), (-t/2+d, .5*h)]; c.poly([(x+s*(a-d*.5), b) for a, b in P], fg)
    c.rect(0, 0, c.w, c.h, None, '#d8d6cf' if bg != '#111111' else '#2a2a2a', .006)
for _k, _bg, _fg in (('red', WHITE, '#c4161c'), ('yellow', '#111111', '#f6b80c')):
    for _d in 'lr':
        item(S, f'chevron_{_k}_{_d}', .60, .75, 220, 'chevron')(lambda c, a=_bg, b=_fg, r=_d == 'r': chev(c, 1, a, b, r)); item(S, f'chevron_{_k}_wide_{_d}', 2.40, .60, 180, 'chevron')(lambda c, a=_bg, b=_fg, r=_d == 'r': chev(c, 4, a, b, r))
# ---- yellow warning diamonds
DIA = [[.5, 0], [1, .5], [.5, 1], [0, .5]]
def dia(name):
    def deco(fn):
        @item(S, name, .75, .75, 330, 'warn', 'diamond', poly=DIA)
        def _(c): h = .375; c.rect(0, 0, .75, .75, YEL); [c.poly([(h, r), (.75-r, h), (h, .75-r), (r, h)], col) for r, col in ((.022, INK), (.044, YEL))]; fn(c)
        return _
    return deco
def way(c, P, right, w=.050):
    f = (lambda p: p) if right else (lambda p: (.75-p[0], p[1])); Q = [f(p) for p in P]; c.line(Q, INK, w); [c.disc(x, y, w*.49, INK) for x, y in Q[1:-1]]; a, b = np.array(Q[-2]), np.array(Q[-1]); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[1], d[0]]); c.poly([tuple(b+d*w*1.5), tuple(b-d*w*.2+n*w*1.25), tuple(b-d*w*.2-n*w*1.25)], INK)
def arc_(x, y, r, a0, a1, n=20): return [(x+r*np.cos(np.radians(t)), y-r*np.sin(np.radians(t))) for t in np.linspace(a0, a1, n)]
for _d in 'lr':
    _r = _d == 'r'
    dia(f'bend_hairpin_{_d}')(lambda c, r=_r: way(c, [(.285, .545), (.285, .30)]+arc_(.375, .30, .09, 180, 0)+[(.465, .30), (.465, .44)], r)); dia(f'bend_curve_{_d}')(lambda c, r=_r: way(c, [(.31, .56), (.31, .42)]+arc_(.44, .42, .13, 180, 125)+[(.47, .245)], r)); dia(f'bend_s_{_d}')(lambda c, r=_r: way(c, [(.33, .58), (.33, .50)]+arc_(.40, .48, .07, 180, 110)+[(.40, .39)]+arc_(.36, .32, .08, -30, 35)[::1]+[(.35, .22)], r, .044))
@dia('bend_winding')
def _(c): y = np.linspace(.58, .215, 200); [c.disc(.375+.062*np.sin((q-.58)/.365*3*np.pi*2/1.55), q, .0225, INK) for q in y]; c.line([(.375+.062*np.sin((q-.58)/.365*3*np.pi*2/1.55), q) for q in y], INK, .046); c.poly([(.375+.062*np.sin(-3*np.pi*2/1.55)-.058+.01, .225), (.375+.062*np.sin(-3*np.pi*2/1.55)+.058+.01, .225), (.375+.062*np.sin(-3*np.pi*2/1.55)+.02, .140)], INK)
@dia('warn_rocks')
def _(c): c.poly([(.500, .235), (.535, .28), (.535, .475), (.225, .475), (.275, .44), (.345, .415), (.395, .355), (.445, .33), (.465, .27)][::-1], INK); [c.poly([(x+r*np.cos(a)*(1+.15*np.sin(3*a+i)), y+r*np.sin(a)) for a in np.linspace(0, 2*np.pi, 7)[:-1]], INK) for i, (x, y, r) in enumerate(((.390, .270, .030), (.320, .330, .024), (.270, .395, .018), (.335, .225, .016)))]; c.line([(.245, .505), (.505, .505)], INK, .014)
@dia('warn_slope')
def _(c): c.poly([(.19, .47), (.56, .47), (.56, .33)], INK); c.text(.375, .265, '10%', OVB, .15, INK, 'mm')
@dia('warn_monkey')
def _(c):      # a macaque walking on all fours
    P = np.array([(.09, .30), (.15, .21), (.25, .14), (.34, .19), (.48, .25), (.68, .22), (.84, .30), (.93, .24), (.97, .27), (.93, .37), (.90, .50), (.93, .66), (.90, .84), (.78, .85), (.80, .70), (.72, .57), (.55, .55), (.46, .58), (.46, .70), (.42, .85), (.30, .85), (.33, .70), (.31, .52), (.24, .42), (.14, .39)]); n = len(P); Q = []
    for i in range(n):
        a, b, d, e = P[i-1], P[i], P[(i+1) % n], P[(i+2) % n]
        for t in np.linspace(0, 1, 8, endpoint=False): Q.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    f = lambda p: (.375+(p[0]-.53)*.40, .375+(p[1]-.50)*.40); c.poly([f(p) for p in Q], INK); [c.line([f(p) for p in L], INK, .030) for L in (((.60, .5), (.56, .66), (.60, .83)), ((.40, .5), (.24, .66), (.20, .82)))]; x, y = f((.17, .285)); c.disc(x, y, .006, YEL)
@dia('warn_ice')
def _(c): x, y = .375, .37; [c.line([(x-.15*np.cos(a), y-.15*np.sin(a)), (x+.15*np.cos(a), y+.15*np.sin(a))], INK, .018) for a in np.radians((30, 90, 150))]; [c.line([(x+.098*np.cos(a), y+.098*np.sin(a)), (x+.098*np.cos(a)+.05*np.cos(a+s), y+.098*np.sin(a)+.05*np.sin(a+s))], INK, .014) for a in np.radians(np.arange(6)*60+30) for s in (-.85, .85)]
# ---- brown place boards
def place(name, jp, en, sub='', w=2.4, h=.80, arrow=0):
    @item(S, 'place_'+name, w, h, 150, 'place')
    def _(c):
        planks(c, 4, '#432819'); y = h*(.40 if sub else .44)
        def f(m): m.rect(.035, .035, w-.035, h-.035, None, '#ffffff', .007, .02); m.text(w/2, y, jp, MIB, h*.40, '#ffffff', 'mm', .16, fit=w-.30); m.text(w/2, h*(.695 if sub else .78), en, 'cinzel-600', h*.115, '#ffffff', 'mm', .22, fit=w-.3); sub and m.text(w/2, h*.855, sub, NS, h*.092, '#ffffff', 'mm', .08)
        cut(c, f); bolts(c, [(.10, .10), (w-.10, .10), (.10, h-.10), (w-.10, h-.10)], .013)
for _a in (('akechidaira', '明智平', 'AKECHIDAIRA', '標高 1,274 m'), ('kurokamidaira', '黒髪平', 'KUROKAMIDAIRA', '展望台'), ('chuzenjiko', '中禅寺湖', 'LAKE CHUZENJI', '湖面標高 1,269 m'), ('kegon', '華厳滝', 'KEGON FALLS', '落差 97 m'), ('umagaeshi', '馬返', 'UMAGAESHI', ''), ('hannya', '般若滝・方等滝', 'HANNYA AND HODO FALLS', '展望台'), ('daini', '第二いろは坂', 'IROHAZAKA · UPHILL', 'い から ね まで 二十曲り'), ('daiichi', '第一いろは坂', 'IROHAZAKA · DOWNHILL', 'な から ん まで 二十八曲り')): place(*_a)
def _post(name, jp):
    @item(S, name, .30, 1.60, 170, 'place')
    def _(c): c.wood('#4a2e1d', 'y', .13); cut(c, lambda m: m.vtext(.15, .10, jp, MIB, .22, '#ffffff', 1.12, 't', fit=1.42))
_post('post_chuzenjiko', '中禅寺湖'); _post('post_kegon', '華厳滝入口'); _post('post_akechidaira', '明智平')
def _tun(i, name, L):
    @item(S, f'tunnel_{i}', 2.0, .60, 150, 'plate')
    def _(c): c.metal('#4a4a48', '#6c6b66'); c.rect(.02, .02, 1.98, .58, None, '#a9a69a', .008); c.text(1.0, .22, name, MIB, .20, '#e9e4d2', 'mm', .12); c.text(1.0, .45, f'延長 {L} m   幅員 7.1 m', MI, .085, '#d8d2bf', 'mm', .08)
_tun(1, '明智第一トンネル', 55); _tun(2, '明智第二トンネル', 935)
# ---- heights and kilometres
def _height(z):
    @item(S, f'height_{z:04d}', .80, .56, 260, 'height', z=z)
    def _(c): c.rect(0, 0, .8, .56, WHITE, r=.0); c.rect(.012, .012, .788, .548, GREEN); c.poly([(.10, .235), (.235, .075), (.30, .15), (.355, .10), (.47, .235)], WHITE); c.text(.62, .155, '標高', NSB, .105, WHITE); c.text(.40, .395, f'{z:,} m', OVB, .24, WHITE, 'mm', 0, fit=.70)
for _z in (870, 900, 1000, 1100, 1200, 1300): _height(_z)
def _km(k):
    @item(S, f'km_{k:02d}', .30, .45, 230, 'km', s=k*1000)
    def _(c): c.rect(0, 0, .3, .45, WHITE); c.rect(.008, .008, .292, .442, '#0b4ea2'); c.text(.15, .10, 'いろは', NSB, .062, WHITE); c.text(.15, .245, str(k), OVB, .19, WHITE); c.text(.15, .385, 'km', OV, .075, WHITE)
for _k in range(1, 16): _km(_k)
# ---- notices
@item(S, 'notice_monkey', .90, .60, 230, 'notice')
def _(c): c.rect(0, 0, .9, .6, '#f4efdc'); c.rect(0, 0, .9, .13, '#a5281c'); c.text(.45, .066, 'お ね が い', NSB, .080, WHITE); c.text(.45, .24, 'サルに食べ物を', NSB, .105, INK, fit=.82); c.text(.45, .37, '与えないでください', NSB, .105, INK, fit=.82); c.text(.45, .505, 'Do not feed the monkeys', OV, .052, '#5a3020')
@item(S, 'notice_ice', 1.20, .50, 200, 'notice')
def _(c): c.rect(0, 0, 1.2, .5, YEL); c.rect(.02, .02, 1.18, .48, None, INK, .012); c.text(.60, .185, '朝夕 路面凍結注意', NSB, .115, INK, fit=1.08); c.text(.60, .36, 'スリップ危険', NSB, .125, RED, fit=1.0)
@item(S, 'notice_light', .90, .45, 200, 'notice')
def _(c): c.rect(0, 0, .9, .45, '#0b4ea2'); c.rect(.014, .014, .886, .436, None, WHITE, .008); c.text(.45, .16, 'トンネル内', NSB, .11, WHITE); c.text(.45, .315, 'ライト点灯', NSB, .125, '#ffd84a')
@item(S, 'notice_closed', 1.40, .70, 180, 'notice')
def _(c): c.rect(0, 0, 1.4, .7, WHITE); c.rect(0, 0, 1.4, .17, RED); c.text(.70, .087, 'サーキット開催につき', NSB, .095, WHITE); c.text(.70, .335, '全線 通行止', NSB, .21, RED, fit=1.24); c.text(.70, .57, '10月26日 5:00 – 18:00', NS, .085, INK)
@item(S, 'notice_oneway', .90, .90, 190, 'notice')
def _(c): c.rect(0, 0, .9, .9, WHITE); c.rect(.014, .014, .886, .886, '#0b4ea2'); c.poly([(.45, .08), (.64, .30), (.525, .30), (.525, .56), (.375, .56), (.375, .30), (.26, .30)], WHITE); c.text(.45, .70, '一方通行', NSB, .15, WHITE); c.text(.45, .82, 'ONE WAY', OV, .062, WHITE, 'mm', .1)
# ---- race boards
def chq(c, x0, x1, q, a='#ffffff', b='#0c0d10'):
    for i in range(int(round((x1-x0)/q))):
        for j in range(int(round(c.h/q))): c.rect(x0+i*q, j*q, x0+(i+1)*q, (j+1)*q, a if (i+j) % 2 else b)
def ridge(c, y0, amp, col, seed, x0=0., x1=None):
    r = np.random.default_rng(seed); x1 = x1 or c.w; x = np.linspace(x0, x1, 180); y = sum(r.uniform(.3, 1)/k*np.abs(np.sin(x*k*.35+r.uniform(0, 6))) for k in (1, 2, 4, 9, 17)); y = y/y.max(); c.poly([(x0, c.h)]+[(a, y0-amp*b) for a, b in zip(x, y)]+[(x1, c.h)], col)
def _gantry(name, right_jp, right_en, tag):
    @item(S, name, 16., 1.6, 205, 'gantry', bg='#15100e')
    def _(c):
        c.grad('#7c1a12', '#c23a1a', True); ridge(c, 1.45, 1.05, '#8f2414', 4); ridge(c, 1.62, .80, '#5a1410', 9); r = np.random.default_rng(3)
        for _i in range(46): leaf(c, r.uniform(1.8, 14.2), r.uniform(.05, 1.55), r.uniform(.05, .13), ('#e8912a', '#f0b43c', '#d9481f', '#a82014')[r.integers(4)], r.uniform(0, 360))
        chq(c, 0, 1.6, .20); chq(c, 14.4, 16., .20); c.text(8.0, .56, 'IROHA MOUNTAIN CIRCUIT', SX, .86, WHITE, 'mm', .05, fit=11.6); c.text(3.75, 1.26, 'いろは峠サーキット', MIB, .40, '#ffe3a8', 'mm', .06, fit=4.0); c.line([(6.05, 1.10), (6.05, 1.42)], '#ffe3a8', .02); c.text(7.55, 1.265, '15,841 m', OVB, .38, WHITE); c.line([(9.05, 1.10), (9.05, 1.42)], '#ffe3a8', .02); c.text(11.55, 1.265, right_jp, NSB, .30, WHITE, 'mm', .04, fit=4.4); leaf(c, 2.08, .62, .30, '#f2b63c', 12); leaf(c, 13.92, .62, .30, '#f2b63c', -12)
_gantry('gantry_start', '出発 START · 決勝 FINISH', '', ''); _gantry('gantry_back', '四十八曲り · 865 – 1,304 m', '', '')
def _banner(name, jp, en, bg0, bg1, ac):
    @item(S, name, 10., 1.0, 170, 'gantry', bg='#101418')
    def _(c): c.grad(bg0, bg1, True); ridge(c, 1.0, .75, ac, zlib.crc32(name.encode()) % 99); leaf(c, .75, .46, .34, '#f0a42c', 10); leaf(c, 9.25, .46, .34, '#f0a42c', -10); c.text(5., .38, jp, MIB, .50, WHITE, 'mm', .10, fit=7.4); c.text(5., .80, en, BC, .22, '#ffe3a8', 'mm', .20, fit=7.6)
_banner('banner_uphill', '第二いろは坂  登り 二十曲り', 'HILL CLIMB  ·  20 BENDS  ·  + 395 m', '#0e3328', '#1d5a3a', '#123f2e'); _banner('banner_downhill', '第一いろは坂  下り 二十八曲り', 'DOWNHILL  ·  28 BENDS  ·  − 294 m', '#5a1410', '#a8321a', '#7a1e14'); _banner('banner_lake', '湖畔ストレート', 'LAKESIDE STRAIGHT', '#0b2f55', '#1c6a94', '#0f4166')
@item(S, 'pit_fascia', 8., .8, 170, 'gantry', bg='#15100e')
def _(c): c.rect(0, 0, 8, .8, '#1a1c20'); c.rect(0, .70, 8, .8, VERM); leaf(c, .55, .36, .27, '#e2521f', 8); c.text(4.15, .35, 'IROHA MOUNTAIN CIRCUIT  いろは峠', SX, .46, WHITE, 'mm', .06, fit=6.6)
@item(S, 'flag_iroha', 1.0, 3.0, 130, 'flag')
def _(c): c.grad('#c93a1e', '#7a1812'); leaf(c, .5, .52, .34, '#f6b83a', 6); c.vtext(.5, 1.0, 'いろは峠', BO, .46, WHITE, 1.02, 't', fit=1.8)
@item(S, 'board_iroha', 4.0, 1.0, 130, 'barrier')
def _(c): c.rect(0, 0, 4, 1, '#f5f1e6'); leaf(c, .55, .50, .36, VERM, 8); c.text(2.4, .40, 'いろは峠', BO, .56, '#1a1512', 'mm', .06, fit=2.6); c.text(2.4, .82, 'IROHA MOUNTAIN CIRCUIT', BC, .16, VERM, 'mm', .16, fit=2.6)
for _d in (50, 100, 150, 200):
    item(S, f'dist_{_d}', .60, .90, 190, 'distance')(lambda c, d=_d: (c.rect(0, 0, .6, .9, '#f7f6f0'), [c.poly([(0, .9-.14*i), (.6, .9-.14*i-.12), (.6, .9-.14*i-.19), (0, .9-.14*i-.07)], VERM) for i in range(d//50)], c.text(.3, .19, str(d), SX, .30, INK, fit=.52)))
@item(S, 'course_map', 2.4, 1.8, 330, 'map')
def _(c):
    q = np.load(WORK+'/out/course.npz'); P = q['c'].astype(float); z = q['z'].astype(float); N = len(P); s_ = 1.92/(P[:, 0].max()-P[:, 0].min()); s_ = min(s_, 1.13/(P[:, 1].max()-P[:, 1].min())); x = 1.2+(P[:, 0]-(P[:, 0].max()+P[:, 0].min())/2)*s_; y = .885-(P[:, 1]-(P[:, 1].max()+P[:, 1].min())/2)*s_
    c.rect(0, 0, 2.4, 1.8, '#efe8d6'); G = np.load(WORK+'/out/ground.npz'); Z = G['z'].astype(np.float32); x0, y0, st = float(G['x0']), float(G['y0']), float(G['step']); yy, xx = np.mgrid[0:c.H, 0:c.W]/c.k; wx = (xx-1.2)/s_+(P[:, 0].max()+P[:, 0].min())/2; wy = (.885-yy)/s_+(P[:, 1].max()+P[:, 1].min())/2; from scipy import ndimage as nd
    zz = nd.map_coordinates(nd.gaussian_filter(Z, 4), [(wy-y0)/st, (wx-x0)/st], order=1, mode='nearest'); gy, gx = np.gradient(zz); px_ = 1/(c.k*s_); sh = np.clip(.62+.38*(-gx*.7+gy*.7)/px_/1.1, .3, 1.15); t = np.clip((zz-800)/700, 0, 1)[..., None]; col = np.array([.80, .84, .66])*(1-t)+np.array([.90, .80, .60])*t; con = np.abs((zz/50+.5) % 1-.5)*50/np.maximum(np.hypot(gx, gy), 1e-3) < 1.0; col = col*sh[..., None]; col[con] = col[con]*.86; edge = np.minimum(np.minimum(wx-x0, x0+Z.shape[1]*st-wx), np.minimum(wy-y0, y0+Z.shape[0]*st-wy)); f_ = np.clip(edge/160, 0, 1)[..., None]; col = col*f_+np.array([.90, .86, .76])*(1-f_); c.put(col.astype(np.float32))
    pts = list(zip(x, y)); u = ([k for k in range(N) if 700 <= k <= 7200], '#c4281a'), ([k for k in range(N) if 10400 <= k <= 14800], '#1c5fa8'); c.line(pts[::4]+[pts[0]], '#ffffff', .030); c.line(pts[::4]+[pts[0]], '#3a3a3a', .017); [c.line([pts[i] for i in ii[::3]], k, .017) for ii, k in u]
    for b in B: i = int(b['apex']) % N; n = np.array([P[i][0]-P[(i-30) % N][0]+P[i][0]-P[(i+30) % N][0], P[i][1]-P[(i-30) % N][1]+P[i][1]-P[(i+30) % N][1]]); n = n/max(np.linalg.norm(n), 1e-6); a, e = x[i]+n[0]*.040, y[i]-n[1]*.040; c.disc(a, e, .0215, '#4b2f1e'); c.text(a, e, b['kana'], NSB, .029, '#ffffff')
    c.disc(x[0], y[0], .022, '#111111'); c.disc(x[0], y[0], .013, '#ffffff'); c.rect(0, 0, 2.4, .25, '#7a1812'); leaf(c, .17, .125, .085, '#f0a42c', 8); c.text(.33, .125, 'いろは峠サーキット', MIB, .115, WHITE, 'lm', .02); c.text(2.32, .125, '15,841 m  ·  48 BENDS', BC, .085, '#ffe3a8', 'rm', .06)
    zx = .16+np.arange(0, N, 20)/N*2.08; zy = 1.735-(z[::20]-840)/(1310-840)*.17; c.rect(.10, 1.53, 2.30, 1.76, '#fbf8ee'); c.poly([(.16, 1.735)]+list(zip(zx, zy))+[(2.24, 1.735)], '#d9a35c'); c.line(list(zip(zx, zy)), '#6a3a1c', .006); c.text(.125, 1.555, '865 – 1,304 m', NS, .030, '#6a3a1c', 'lm')
if __name__ == '__main__':
    a = sys.argv[1:]; only = a[a.index('--only')+1].split(',') if '--only' in a else None; build(S, 4096, 4096, '#2a2624', only, 88)
