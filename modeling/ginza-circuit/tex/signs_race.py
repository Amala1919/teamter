"""Sheet `race`: invented sponsors, boards, numbers, gantry."""
from sheet import *
S = 'race'; BC, BCX, SX, OSW, BB, NSB, KGB = 'barlow-condensed-700', 'barlow-condensed-800', 'saira-extra-condensed-900', 'oswald-600', 'bebas-neue-400', 'noto-sans-jp-900', 'zen-kaku-gothic-new-900'
def skew(c, k):
    im = c.im.transform((c.W, c.H), Image.AFFINE, (1, k, -k*c.H/2, 0, 1, 0), Image.BICUBIC, fillcolor=c.im.getpixel((2, 2))); c.im = im; c.d = ImageDraw.Draw(im)
def sheared(c, x, y, t, font, size, col, k=.22, track=0.):
    """slanted lettering"""
    w = F.width(t, font, size*c.k, track)/c.k+size; h = size*1.6; m = C(w, h, c.k/SS, '#000000'); m.text(w/2, h/2, t, font, size, '#ffffff', 'mm', track); a = m.im.convert('L').transform((m.W, m.H), Image.AFFINE, (1, k, -k*m.H/2, 0, 1, 0), Image.BICUBIC); c.im.paste(Image.new('RGB', a.size, hx(col)), (int((x-w/2)*c.k), int((y-h/2)*c.k)), a); c.d = ImageDraw.Draw(c.im)
# ---- marks and words of the 12 brands: (background, ink, accent, fn(canvas, x, y, height, ink, accent) -> draws around the centre)
def lock(c, x, h, t, font, size, track, mw, gap=.20):
    """centres mark + word as one group: returns (mark centre, word centre), h = height"""
    tw = F.width(t, font, size*c.k, track)/c.k; W = mw*h+gap*h+tw; return x-W/2+mw*h/2, x+W/2-tw/2
def tyre(c, x, y, h, a, b):
    m, t = lock(c, x, h, 'KUROGOMU', BCX, h*.74, .02, .86); r = h*.43; c.disc(m, y, r, a)
    for k in (-1, 0, 1): c.line([(m+k*h*.20-h*.10, y+h*.24), (m+k*h*.20+h*.03, y), (m+k*h*.20-h*.10, y-h*.24)], c.bg0, h*.075)
    c.arc(m, y, r*1.0, 300, 60, b, h*.10); sheared(c, t, y, 'KUROGOMU', BCX, h*.74, a, .20, .02)
def oil(c, x, y, h, a, b): m, t = lock(c, x, h, 'HINODE OIL', OSW, h*.62, .03, .56); c.poly([(m, y-h*.44), (m+h*.225, y+h*.02), (m-h*.225, y+h*.02)], b); c.disc(m, y+h*.14, h*.265, b); c.text(t, y, 'HINODE OIL', OSW, h*.62, a, 'mm', .03)
def watch(c, x, y, h, a, b):
    c.text(x, y-h*.10, 'KIZAMI', 'cinzel-600', h*.60, a, 'mm', .34); c.text(x, y+h*.38, 'CHRONOGRAPHES · TOKYO', 'cinzel-400', h*.14, b, 'mm', .35)
def coffee(c, x, y, h, a, b): m, t = lock(c, x, h, 'Suzuran', 'kaisei-decol-700', h*.62, 0., .80); c.disc(m, y, h*.40, b); c.arc(m-h*.07, y, h*.24, 300, 60, a, h*.07); c.arc(m+h*.07, y, h*.24, 120, 240, a, h*.07); c.text(t, y-h*.08, 'Suzuran', 'kaisei-decol-700', h*.62, a); c.text(t, y+h*.38, 'COFFEE ROASTERS', BC, h*.17, b, 'mm', .3)
def brake(c, x, y, h, a, b): m, t = lock(c, x, h, 'TOMARU', SX, h*.86, .02, .75, .28); c.rect(m-h*.375, y-h*.34, m+h*.375, y+h*.30, b, r=h*.10); c.rect(m-h*.195, y-h*.12, m+h*.195, y+h*.42, c.bg0, r=h*.05); sheared(c, t, y, 'TOMARU', SX, h*.86, a, .24, .02)
def airline(c, x, y, h, a, b): m, t = lock(c, x, h, 'AMATSU AIR', 'montserrat-600', h*.44, .08, .95); m += h*.52; c.poly([(m-h*1.05, y+h*.25), (m-h*.15, y-h*.36), (m-h*.40, y+h*.05), (m, y+h*.02), (m-h*.50, y+h*.28)], b); c.text(t, y, 'AMATSU AIR', 'montserrat-600', h*.44, a, 'mm', .08)
def camera(c, x, y, h, a, b): m, t = lock(c, x, h, 'OPTIKA8', 'montserrat-800', h*.56, .02, .76); iris(c, m, y, h*.38, a, c.bg0, b); c.text(t, y, 'OPTIKA8', 'montserrat-800', h*.56, a, 'mm', .02)
def senbei(c, x, y, h, a, b): m, t = lock(c, x, h, 'ぱりぱり堂', 'dela-gothic-one-400', h*.52, 0., .84); c.disc(m, y, h*.42, b); [c.line([(m-h*.26, y+k*h*.14), (m+h*.26, y+k*h*.14)], c.bg0, h*.045) for k in (-1, 0, 1)]; c.text(t, y, 'ぱりぱり堂', 'dela-gothic-one-400', h*.52, a)
def synth(c, x, y, h, a, b): m, t = lock(c, x, h, 'ONDORI', 'monoton-400', h*.60, 0., .86); m -= h*.43; [c.rect(m+i*h*.13, y+h*.36-h*(.25+.5*abs(np.sin(i*1.1+.4))), m+i*h*.13+h*.08, y+h*.36, b) for i in range(7)]; c.text(t, y, 'ONDORI', 'monoton-400', h*.60, a)
def bank(c, x, y, h, a, b): m, t = lock(c, x, h, '三ツ辻銀行', 'shippori-mincho-b1-800', h*.48, .06, .70); c.poly([(m-h*.35, y+h*.36), (m, y-h*.38), (m+h*.35, y+h*.36)], b); c.poly([(m-h*.16, y+h*.36), (m, y+h*.02), (m+h*.16, y+h*.36)], c.bg0); c.text(t, y-h*.08, '三ツ辻銀行', 'shippori-mincho-b1-800', h*.48, a, 'mm', .06); c.text(t, y+h*.34, 'MITSUTSUJI BANK', 'libre-baskerville-400', h*.14, a, 'mm', .2)
def telecom(c, x, y, h, a, b): m, t = lock(c, x, h, 'kumotel', 'zen-maru-gothic-700', h*.72, 0., 1.05); [c.arc(m, y+h*.30, h*r, 210, 330, b, h*.085) for r in (.20, .40, .60)]; c.text(t, y, 'kumotel', 'zen-maru-gothic-700', h*.72, a)
def sake(c, x, y, h, a, b): c.text(x-h*.15, y, '月白', 'yuji-boku-400', h*.95, a, 'mm', .1); c.disc(x+h*1.55, y-h*.05, h*.32, b); c.text(x+h*1.55, y-h*.05, '清酒', 'yuji-syuku-400', h*.24, c.bg0)
BR = dict(kurogane=('#f2c100', '#111111', '#c8141e', tyre), hinode=('#d8281c', '#ffffff', '#ffcf1a', oil), kizami=('#0e2a20', '#f3e9cf', '#c9a95c', watch), suzuran=('#f3ead8', '#3a1f14', '#b0472a', coffee), tomaru=('#111214', '#ffffff', '#e5261c', brake), amatsu=('#ffffff', '#11377e', '#e0457a', airline), optika8=('#e9eaec', '#17181a', '#d8281c', camera), paripari=('#7a1c1c', '#ffe7b0', '#e0a046', senbei), ondori=('#12062c', '#ff4fb0', '#33d6ff', synth), mitsutsuji=('#0a4d46', '#ffffff', '#e4c063', bank), kumonet=('#1b6fe0', '#ffffff', '#a8e4ff', telecom), tsukishiro=('#f7f6f1', '#161616', '#b3261c', sake))
for _k, (_bg, _a, _b, _fn) in BR.items():
    def _mk(k, bg, a, b, fn):
        @item(S, 'board_'+k, 4., 1., 238, 'barrier', bg=bg, brand=k)
        def _(c): c.bg0 = bg; fn(c, 2.0, .5, .74, a, b); c.rect(0, 0, 4, .035, b); c.rect(0, .965, 4, 1., b)
        @item(S, 'flag_'+k, 1., 3., 150, 'flag', bg=bg, brand=k)
        def _(c):
            t = C(3., 1., c.k/SS, bg); t.bg0 = bg; fn(t, 1.5, .5, .56, a, b); t.rect(0, 0, 3, .03, b); t.rect(0, .97, 3, 1, b); c.im = t.im.transpose(Image.ROTATE_90); c.d = ImageDraw.Draw(c.im)
    _mk(_k, _bg, _a, _b, _fn)
# ---- wide things
@item(S, 'gantry_start', 16., 1.4, 250/1.2, 'gantry', bg='#101216')
def _(c):
    c.grad('#14171c', '#0b0d10')
    for i in range(24): x = i*.2; c.rect(x, (i % 2)*.0, x+.1, 1.4, '#14171c')
    def chq(x0, x1):
        q = .175
        for i in range(int((x1-x0)/q)):
            for j in range(8): c.rect(x0+i*q, j*q, x0+(i+1)*q, (j+1)*q, '#f4f4f2' if (i+j) % 2 else '#101216')
    c.grad('#14171c', '#0b0d10'); chq(0, 1.75); chq(14.25, 16.0); c.text(8.0, .56, 'GINZA STREET CIRCUIT', BCX, .92, '#ffffff', 'mm', .06); c.text(8.0, 1.17, '銀座ストリートサーキット   2,308 m', KGB, .22, '#f2c100', 'mm', .18); c.rect(1.75, 0, 14.25, .05, '#d8281c'); c.rect(1.75, 1.35, 14.25, 1.4, '#d8281c')
@item(S, 'bridge_a', 12., 1.2, 230, 'banner', bg='#f2c100')
def _(c):
    c.bg0 = '#f2c100'; c.poly([(0, 0), (2.4, 0), (1.9, 1.2), (0, 1.2)], '#111111'); c.poly([(12, 1.2), (9.6, 1.2), (10.1, 0), (12, 0)], '#111111'); tyre(c, 6.0, .60, 1.0, '#111111', '#c8141e'); c.text(1.0, .60, '黒護謨タイヤ', NSB, .26, '#f2c100', 'mm', 0, 1.6); c.text(11.0, .60, 'GRIP TOKYO', BC, .30, '#f2c100')
@item(S, 'bridge_b', 12., 1.2, 230, 'banner', bg='#0e2a20')
def _(c): c.bg0 = '#0e2a20'; watch(c, 6., .60, .95, '#f3e9cf', '#c9a95c'); [(c.disc(x, .6, .42, None, '#c9a95c', .025), c.line([(x, .6), (x, .30)], '#f3e9cf', .03), c.line([(x, .6), (x+.2, .72)], '#f3e9cf', .04)) for x in (1.2, 10.8)]
@item(S, 'bridge_c', 12., 1.2, 230, 'banner', bg='#ffffff')
def _(c): c.poly([(0, 0), (3.2, 0), (2.6, 1.2), (0, 1.2)], '#d8281c'); c.poly([(12, 0), (8.8, 0), (9.4, 1.2), (12, 1.2)], '#11377e'); c.text(6.0, .46, 'GINZA STREET CIRCUIT', BCX, .60, '#111214', 'mm', .02, 5.4); c.text(6.0, .95, '銀座四丁目  —  京橋  —  日比谷', KGB, .17, '#555555', 'mm', .1); c.text(1.35, .6, 'SECTOR 1', BCX, .42, '#ffffff'); c.text(10.65, .6, 'SECTOR 2', BCX, .42, '#ffffff')
@item(S, 'chequer', 4., 1., 128, 'line')
def _(c):
    for i in range(16):
        for j in range(4): c.rect(i*.25, j*.25, (i+1)*.25, (j+1)*.25, '#f2f2ef' if (i+j) % 2 else '#141416')
@item(S, 'pit_fascia', 8., .8, 230, 'banner', bg='#17191d')
def _(c): c.grad('#1d2026', '#121418'); c.rect(0, .72, 8, .8, '#d8281c'); c.text(.4, .37, 'PIT LANE', BCX, .46, '#ffffff', 'lm', .04); c.text(4.9, .37, '制限速度 60 km/h', KGB, .30, '#f2c100', 'mm', .06); c.disc(7.4, .36, .29, '#ffffff', '#c8141e', .06); c.text(7.4, .37, '60', BCX, .32, '#111111')
@item(S, 'tower', 1.2, 4.8, 170, 'led', bg='#050608')
def _(c):
    c.rect(.04, .04, 1.16, .62, '#d8281c'); c.text(.6, .24, 'GSC', BCX, .30, '#ffffff'); c.text(.6, .50, 'LAP  0/62', BC, .17, '#ffffff')
    for i, n in enumerate([7, 22, 3, 81, 14, 45, 9, 31, 60, 5, 18, 77, 11, 26]): y = .70+i*.29; c.rect(.04, y, 1.16, y+.25, '#101722' if i % 2 else '#0b1019'); c.text(.20, y+.125, str(i+1), BC, .19, '#9fb0c8'); c.rect(.34, y+.05, .39, y+.20, list(BR.values())[i % 12][2]); c.text(.72, y+.125, str(n), BCX, .23, '#ffffff')
# ---- marks along the track
def _dist(v):
    @item(S, f'dist_{v}', .8, 1.1, 250, 'distance')
    def _(c): c.rect(0, 0, .8, 1.1, '#f6f6f3'); c.rect(.02, .02, .78, 1.08, line='#111214', lw=.02); c.text(.4, .50, str(v), BCX, .52, '#111214', 'mm', -.01, .68); c.rect(.02, .88, .78, 1.08, '#d8281c'); c.text(.4, .98, 'm', BCX, .16, '#ffffff')
for _v in (150, 100, 50): _dist(_v)
for _i, (_j, _e) in enumerate([('京橋', 'KYOBASHI'), ('鍛冶橋', 'KAJIBASHI'), ('硝子ノ館', 'GLASS HALL'), ('仲通り', 'NAKA-DORI'), ('日比谷', 'HIBIYA'), ('銀座四丁目', 'GINZA 4-CHOME')]):
    def _mk(i, j, e):
        @item(S, f'corner_{i+1}', 2.4, .8, 230, 'corner')
        def _(c): c.rect(0, 0, 2.4, .8, '#111214'); c.poly([(0, 0), (.82, 0), (.62, .8), (0, .8)], '#d8281c'); c.text(.34, .42, f'T{i+1}', BCX, .52, '#ffffff'); c.text(1.55, .33, j, NSB, .30, '#ffffff', 'mm', .06, 1.45); c.text(1.55, .62, e, BC, .18, '#f2c100', 'mm', .12, 1.4)
    _mk(_i, _j, _e)
for _n in range(1, 21):
    def _mk(n):
        @item(S, f'num_{n}', .6, .6, 230, 'number')
        def _(c): c.rect(0, 0, .6, .6, '#111214' if n % 2 else '#f6f6f3'); c.text(.3, .31, str(n), BCX, .50, '#ffffff' if n % 2 else '#111214', 'mm', -.02, .5)
    _mk(_n)
for _n in range(1, 13):
    def _mk(n):
        @item(S, f'marshal_{n}', .6, .8, 200, 'marshal')
        def _(c): c.rect(0, 0, .6, .8, '#e2571c'); c.rect(.02, .02, .58, .78, line='#ffffff', lw=.015); c.text(.3, .16, 'POST', BC, .15, '#ffffff', 'mm', .06); c.text(.3, .50, str(n), BCX, .44, '#ffffff', 'mm', 0, .5)
    _mk(_n)
def _panel(name, fn):
    @item(S, 'light_'+name, .9, .9, 240, 'light', bg='#08090a')
    def _(c):
        n = 24; g = np.zeros((n, n, 3), np.float32); fn(g, n); y, x = np.mgrid[0:c.H, 0:c.W]/c.k; p = .9/n; i, j = np.minimum((y/p).astype(int), n-1), np.minimum((x/p).astype(int), n-1); d = np.hypot(x % p-p/2, y % p-p/2); k = np.clip((p*.40-d)/(p*.12), 0, 1); c.put(.028+g[i, j]*(.25+.75*k[..., None]))
def _fill(v):
    def f(g, n): g[1:-1, 1:-1] = np.array(hx(v), np.float32)/255
    return f
_panel('green', _fill('#19f06a')); _panel('yellow', _fill('#ffc414')); _panel('red', _fill('#ff2a1a')); _panel('off', _fill('#141618'))
def _sc(g, n): g[1:-1, 1:-1] = np.array(hx('#ffc414'), np.float32)/255; s = np.array(hx('#ffffff'), np.float32)/255; [g.__setitem__((slice(5+k*0, 19), slice(a, b)), s) for k, (a, b) in enumerate(())]
_panel('blue', _fill('#2a6cff'))
@item(S, 'start_lights', 2.4, .6, 200, 'light', bg='#0a0a0b')
def _(c):
    c.rect(0, 0, 2.4, .6, '#0d0d0f')
    for i in range(5):
        for j in range(2): x, y = .30+i*.45, .17+j*.27; c.disc(x, y, .115, '#1c1c1f'); c.disc(x, y, .10, '#ff2412' if j == 0 else '#2a0c0a'); c.disc(x, y, .05, '#ff8a70' if j == 0 else '#3a1410')
@item(S, 'garage_board', 2.4, .5, 230, 'number')
def _(c): c.rect(0, 0, 2.4, .5, '#1d2026'); c.rect(0, 0, .5, .5, '#d8281c'); c.text(.25, .26, 'P', BCX, .40, '#ffffff'); c.text(1.4, .26, 'SCRUTINEERING 車検', KGB, .16, '#ffffff', 'mm', .02, 1.58)
@item(S, 'safety', 2., 1., 200, 'barrier')
def _(c): c.rect(0, 0, 2, 1, '#f2c100'); c.poly([(0, 0), (.35, 0), (0, .35)], '#111214'); c.poly([(2, 1), (1.65, 1), (2, .65)], '#111214'); c.text(1, .38, '危険 立入禁止', NSB, .22, '#111214'); c.text(1, .70, 'DANGER  LIVE TRACK', BCX, .18, '#111214', 'mm', .03)
