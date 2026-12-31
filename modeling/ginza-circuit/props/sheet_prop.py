"""props/prop.jpg: machine fronts, timing screens, team walls, truck sides; entry `prop` in sheets.json. Items are drawn in metres with the canvas of tex/sheet.py."""
import sys, os, json, zlib, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')); import importlib.util
sp = importlib.util.spec_from_file_location('texsheet', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex', 'sheet.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
from geo import PROPS
from PIL import Image
BC, BCX, SX, OV, NS, NM, ZK, MN, MA, BB = 'barlow-condensed-700', 'barlow-condensed-800', 'saira-extra-condensed-900', 'overpass-700', 'noto-sans-jp-700', 'noto-sans-jp-400', 'zen-kaku-gothic-new-900', 'shippori-mincho-b1-700', 'montserrat-600', 'bebas-neue-400'
it = lambda n, w, h, d, kind, bg='#ffffff': S.item('prop', n, w, h, d, kind, bg=bg)
def can(c, x, y, w, h, base, band, word, rng, bottle=False, cap='#dddddd'):
    """a drink: can or bottle with highlights"""
    if bottle: c.rect(x+w*.33, y, x+w*.67, y+h*.10, cap, r=.004); c.poly([(x+w*.35, y+h*.10), (x+w*.65, y+h*.10), (x+w*.98, y+h*.34), (x+w*.98, y+h), (x+w*.02, y+h), (x+w*.02, y+h*.34)], base); y0 = y+h*.40; y1 = y+h*.86
    else: c.rect(x, y+h*.02, x+w, y+h, base, r=.006); c.rect(x+w*.06, y, x+w*.94, y+h*.04, '#c9ccd0', r=.003); y0 = y+h*.22; y1 = y+h*.80
    c.rect(x+w*.02, y0, x+w*.98, y1, band); c.vtext(x+w*.5, y0+(y1-y0)*.12, word, ZK, w*.34, base if band != base else '#ffffff', pitch=1.0, fit=(y1-y0)*.8)
    import PIL.ImageDraw as D
    q = Image.new('L', c.im.size, 0); d = D.Draw(q); k = c.k; d.rectangle([(x+w*.14)*k, y*k, (x+w*.24)*k, (y+h)*k], fill=110); d.rectangle([(x+w*.80)*k, y*k, (x+w)*k, (y+h)*k], fill=0); c.im.paste(Image.new('RGB', c.im.size, (255, 255, 255)), (0, 0), q); q = Image.new('L', c.im.size, 0); d = D.Draw(q); d.rectangle([(x+w*.82)*k, y*k, (x+w)*k, (y+h)*k], fill=80); c.im.paste(Image.new('RGB', c.im.size, (0, 0, 0)), (0, 0), q); c.d = S.ImageDraw.Draw(c.im)
WORDS = [('若葉茶', '#2f6f35', '#e9efd2'), ('焙煎香', '#4a2a16', '#d9b98a'), ('珈琲黒', '#17110e', '#b5402a'), ('微糖', '#8a6a2c', '#f2e6c4'), ('天然水', '#cfe6f5', '#2f7fc0'), ('柚子', '#f1c21b', '#fff6cf'), ('林檎', '#b8242a', '#ffe9df'), ('炭酸', '#e8f2f8', '#1d9ac9'), ('お汁粉', '#5c1f2b', '#f0d8c8'), ('麦茶', '#a8651f', '#fbe7bd'), ('葡萄', '#4b2a77', '#e7dcf4'), ('牛乳', '#f6f3ea', '#2d5fa8'), ('生姜', '#d98a1c', '#fff0d0'), ('梅', '#c2486a', '#fdeaf0')]
for vi, (nm, bg, ink, brand) in enumerate((('vend_a', '#e9e9e7', '#1b3f7a', 'つむぎ茶房'), ('vend_b', '#b3171d', '#ffffff', 'カッコー飲料'), ('vend_c', '#143a7c', '#ffffff', 'みずたま'))):
    def lit(c, vi=vi):
        c.grad('#fbfdff', '#e4eaf0'); r = np.random.default_rng(vi+4)
        for row in range(3):
            y = .03+row*.268; n = 10 if row < 2 else 9; w = .066 if row < 2 else .072; h = .185 if row < 2 else .165
            for i in range(n):
                q = WORDS[r.integers(len(WORDS))]; x = .028+i*(.86/n)+.004; bt = row < 2 and (i//2+row) % 3 != 0; can(c, x, y+(.0 if bt else .05), w, h-(.0 if bt else .05), q[1], q[2], q[0], r, bt, ['#e8e8e8', '#2f6f35', '#d8b21a'][i % 3])
                hot = row == 2 and i > 3; c.rect(x-.004, y+h+.012, x+w+.004, y+h+.040, '#c0392b' if hot else '#2471b8', r=.003); c.text(x+w/2, y+h+.026, 'あったか～い' if hot else 'つめた～い', NS, .0125, '#ffffff', fit=w); c.rect(x+.012, y+h+.045, x+w-.012, y+h+.064, '#1b1b1b', r=.004); c.text(x+w/2, y+h+.0545, ['140', '160', '150', '130'][r.integers(4)], BC, .017, '#ffb347')
            c.rect(0, y+h+.068, .9, y+h+.072, '#9aa3ab')
    def front(c, bg=bg, ink=ink, brand=brand, vi=vi):
        c.rect(0, 0, c.w, c.h, bg); c.rect(.0, .84, c.w, .86, '#22262b'); c.text(.38, .99, brand, ZK, .085, ink, fit=.55); c.text(.38, 1.06, 'TSUMUGI SABO|CUCKOO DRINKS|MIZUTAMA'.split('|')[vi], MA, .024, ink)
        c.rect(.66, .93, .87, 1.22, '#c9cdd1', '#8d9296', .003, r=.008); c.rect(.69, .955, .84, .995, '#0d1a12', r=.004); c.text(.765, .976, '0', 'dotgothic16-400', .03, '#ff7a30'); c.rect(.70, 1.02, .74, 1.032, '#22262b'); c.rect(.78, 1.01, .84, 1.05, '#2a2e33', r=.004); c.text(.765, 1.075, '千円札 硬貨', NM, .016, '#333333'); c.rect(.69, 1.10, .84, 1.17, '#1d6fb0', r=.006); c.text(.765, 1.135, 'IC', BC, .04, '#ffffff'); c.rect(.0, 1.52, c.w, 1.70, '#3c4146'); [c.rect(.05+i*.07, 1.60, .10+i*.07, 1.615, '#1e2225') for i in range(12)]; c.rect(.62, 1.30, .88, 1.42, '#f4f1e6', r=.004); c.text(.75, 1.335, '中央区銀座', NM, .022, '#333333'); c.text(.75, 1.375, 'この自販機の住所', NM, .017, '#555555'); c.wear(.10)
    it(nm+'_lit', .90, .84, 620, 'led')(lit); it(nm, .94, 1.70, 330, 'plate')(front)
@it('phone', .8, .14, 420, 'led', '#e8f0ea')
def _(c): c.rect(0, 0, c.w, c.h, '#1f7a4a'); c.text(.4, .07, '公衆電話  TELEPHONE', NS, .06, '#ffffff', fit=.72)
@it('post', .34, .36, 420, 'plate', '#f3efe4')
def _(c): c.text(.17, .05, '集める時刻', NS, .036, '#b01a1a'); c.line([(.03, .085), (.31, .085)], '#b01a1a', .002); [c.text(.10 if i % 2 == 0 else .24, .115+(i//2)*.045, t, OV, .03, '#222222') for i, t in enumerate(('7:40', '9:50', '11:30', '13:20', '15:10', '17:00', '18:40', '20:05'))]; c.text(.17, .325, '手紙・はがき', NS, .03, '#b01a1a'); c.wear(.12)
@it('dist', .26, .20, 420, 'plate', '#f0c419')
def _(c): c.poly([(.13, .02), (.20, .13), (.06, .13)], '#1a1a1a'); c.poly([(.13, .04), (.18, .12), (.08, .12)], '#f0c419'); c.poly([(.135, .05), (.118, .088), (.132, .088), (.122, .115), (.146, .078), (.131, .078)], '#1a1a1a'); c.text(.13, .165, '高電圧 さわるな', NS, .028, '#1a1a1a', fit=.23)
@it('bin_0', .24, .16, 420, 'plate', '#1d5fa8')
def _(c): c.text(.12, .065, 'びん・かん', NS, .036, '#ffffff'); c.text(.12, .12, 'Bottles & Cans', BC, .026, '#ffffff')
@it('bin_1', .24, .16, 420, 'plate', '#4a4f54')
def _(c): c.text(.12, .065, 'もえるごみ', NS, .036, '#ffffff'); c.text(.12, .12, 'Burnable', BC, .026, '#ffffff')
@it('tag', .10, .15, 420, 'plate', '#e9e7da')
def _(c): c.text(.05, .035, '中央', NS, .025, '#224a7a'); c.text(.05, .085, '4-0617', BC, .032, '#222222'); c.line([(.01, .11), (.09, .11)], '#224a7a', .002); c.text(.05, .13, '道路管理', NM, .017, '#444444')
TEAMS = [('KAGERO RACING', '陽炎', '#d8421f', '#111318', '#f5f1e8', 7), ('SHIOKAZE', '潮風', '#0f6fae', '#f2f6f8', '#0b2540', 22), ('TSUBAME WORKS', '燕', '#16181d', '#e9b417', '#ffffff', 3), ('KOGARASHI', '木枯', '#0c6b52', '#e8e4d6', '#0a2a20', 81), ('MIKAZUKI GP', '三日月', '#3a2470', '#f0c64a', '#ffffff', 14), ('AKATONBO', '赤蜻蛉', '#a9142b', '#ffffff', '#1a1a1a', 45)]
for i, (en, jp, a, b, d, no) in enumerate(TEAMS):
    def side(c, en=en, jp=jp, a=a, b=b, d=d, no=no, i=i):
        c.rect(0, 0, c.w, c.h, b); W, H = c.w, c.h
        if i % 3 == 0: c.poly([(0, H), (0, H*.35), (W*.62, H*.35), (W*.80, 0), (W, 0), (W, H)], a); c.poly([(W*.60, H), (W*.775, 0), (W*.80, 0), (W*.625, H)], d)
        elif i % 3 == 1: c.poly([(0, 0), (W*.42, 0), (W*.30, H), (0, H)], a); c.poly([(W*.44, 0), (W*.465, 0), (W*.345, H), (W*.32, H)], a); c.rect(W*.345, H*.90, W, H, a)
        else: c.rect(0, 0, W, H*.62, a); c.poly([(W*.55, H*.62), (W*.66, H*.62), (W*.52, H), (W*.41, H)], a); c.rect(0, H*.62, W, H*.655, d)
        dk = i % 3 == 1; x = W*.70 if dk else W*.36; c.text(x, H*.50 if i % 3 == 0 else H*.38, en, SX, H*.30, d if dk else (b if i % 3 else '#ffffff'), fit=W*.5); c.text(W*.90 if not dk else W*.15, H*.33, str(no), SX, H*.50, b if not dk else b); c.text(W*.90 if not dk else W*.15, H*.74, jp, ZK, H*.17, b if i % 3 != 2 else a); c.text(x if i % 3 != 2 else W*.2, H*.80, 'GINZA STREET CIRCUIT', BC, H*.075, d if i % 3 else '#ffffff'); c.wear(.05)
    it('truck_%d' % (i+1), 8.0, 2.5, 118, 'banner')(side)
    def wall(c, en=en, jp=jp, a=a, b=b, d=d, no=no, i=i):
        c.grad(a, a); W, H = c.w, c.h; c.poly([(W*.0, H*.70), (W, H*.52), (W, H*.60), (0, H*.80)], b); c.poly([(0, H*.83), (W, H*.63), (W, H*.65), (0, H*.86)], d); c.text(W*.5, H*.27, en, SX, H*.22, '#ffffff' if a != '#e9b417' else '#111111', fit=W*.86); c.text(W*.5, H*.46, jp, ZK, H*.12, b); c.text(W*.5, H*.92, 'KUROGANE  /  HINODE OIL  /  KIZAMI', BC, H*.045, '#ffffff'); c.wear(.03)
    it('team_%d' % (i+1), 4.6, 2.3, 105, 'banner')(wall)
    it('head_%d' % (i+1), 4.6, .5, 150, 'banner', a)(lambda c, en=en, no=no, b=b, d=d: (c.rect(0, 0, .75, .5, b), c.text(.375, .265, str(no), SX, .40, d if d != b else '#111111', fit=.6), c.text(2.6, .265, en, SX, .34, '#ffffff', fit=3.4), c.rect(0, .47, 4.6, .5, b)))
@it('screen_times', .62, .36, 830, 'led', '#0a0d12')
def _(c):
    c.rect(0, 0, .62, .03, '#c4161c'); c.text(.01, .016, 'P2 FINAL  GINZA STREET CIRCUIT', BC, .02, '#ffffff', a='lm'); r = np.random.default_rng(1); T = 61.204
    for i in range(14): y = .045+i*.022; c.rect(.0, y-.010, .62, y+.011, '#121820' if i % 2 else '#0c1016'); T += abs(r.normal(0, .12)); c.text(.02, y, str(i+1), BC, .018, '#9fb3c8'); c.rect(.038, y-.008, .044, y+.008, TEAMS[i % 6][2]); c.text(.07, y, str([7, 22, 3, 81, 14, 45, 9, 31, 60, 5, 18, 77, 11, 26][i]), BC, .018, '#ffffff'); c.text(.10, y, ['KGR', 'SKZ', 'TBM', 'KGS', 'MKZ', 'AKT'][i % 6], BC, .018, '#cfd8e0', a='lm'); c.text(.27, y, '1:%06.3f' % (T-60), BC, .018, '#d66bff' if i == 0 else '#e8e8e8'); [c.text(.38+k*.08, y, '%.3f' % (T/3+r.normal(0, .2)), BC, .017, ['#4be36b', '#ffd23c', '#d66bff'][r.integers(3)]) for k in range(3)]
@it('screen_trace', .62, .36, 830, 'led', '#070a0e')
def _(c):
    r = np.random.default_rng(2); [c.line([(0, y), (.62, y)], '#1a2430', .001) for y in np.linspace(.03, .33, 11)]; [c.line([(x, 0), (x, .36)], '#1a2430', .001) for x in np.linspace(.03, .6, 14)]
    for k, (col, y0, a) in enumerate((('#35d0ff', .09, .05), ('#ffcc33', .20, .035), ('#ff4d6d', .30, .03))): v = np.cumsum(r.normal(0, 1, 160)); v = np.convolve(v-np.linspace(v[0], v[-1], 160), np.ones(9)/9, 'same'); v /= np.abs(v).max(); c.line(list(zip(np.linspace(0, .62, 160), y0+a*v)), col, .0022)
    c.text(.01, .015, 'SPEED km/h   THROTTLE   BRAKE', BC, .016, '#cfd8e0', a='lm')
@it('screen_map', .62, .36, 830, 'led', '#0b1016')
def _(c):
    q = np.load(S.WORK+'/out/course.npz')['c']; q = q[::6]; m = q.min(0); e = np.ptp(q, axis=0); k = min(.52/e[0], .30/e[1]); P = [(.05+(p[0]-m[0])*k, .33-(p[1]-m[1])*k) for p in q]; c.line(P+P[:1], '#ffffff', .007); c.line(P+P[:1], '#20272f', .003); [c.line(P[i0:i1], col, .003) for i0, i1, col in ((0, 130, '#e23b3b'), (130, 260, '#35a0ff'), (260, 385, '#ffd23c'))]; [c.disc(*P[i], .006, TEAMS[j][2], '#ffffff', .001) for j, i in enumerate((20, 90, 150, 210, 300, 350))]; c.text(.40, .20, 'LAP 0/62', BC, .034, '#ffffff'); c.text(.40, .235, 'TRACK WET  9°C', BC, .022, '#6fc3ff')
@it('screen_cam', .62, .36, 830, 'led', '#1a2436')
def _(c):
    c.grad('#33466a', '#141a24'); r = np.random.default_rng(5)
    for s in (-1, 1): 
        for i in range(9): x0 = .31+s*(.30/(1+i*.9)+.02); x1 = .31+s*(.30/(1+(i+.8)*.9)+.02); h = .30/(1+i*.6); c.rect(min(x0, x1), .20-h*.55, max(x0, x1), .24, ['#3a3d46', '#4c4a48', '#2b3140'][i % 3]); [c.rect(a, b, a+.005, b+.006, '#ffd98a') for a, b in zip(min(x0, x1)+.003+max(abs(x1-x0)-.01, 0)*r.random(6), .20-h*.5*r.random(6))]
    c.poly([(.27, .22), (.35, .22), (.62, .36), (0, .36)], '#2a2d33'); [c.poly([(.308-t*.02, .24+t*.10), (.312+t*.02, .24+t*.10), (.312+t*.03, .26+t*.10), (.308-t*.03, .26+t*.10)], '#d9dde2') for t in (.1, .45, .9)]; c.text(.02, .02, 'CAM 07  T4', BC, .02, '#ffffff', a='lm'); c.disc(.59, .02, .006, '#ff3030')
for i in (1, 2, 3): it('step_%d' % i, 1.2, .5, 190, 'number', '#14161a')(lambda c, i=i: (c.rect(0, 0, 1.2, .04, ['#d8b04a', '#c9ced4', '#b0733a'][i-1]), c.text(.6, .28, str(i), SX, .42, ['#d8b04a', '#c9ced4', '#b0733a'][i-1])))
@it('podium_wall', 7.0, 3.0, 130, 'banner', '#14161a')
def _(c):
    J = json.load(open(S.OUT+'/signs.json'))['race']; A = Image.open(S.OUT+'/'+J['file']); b = [k for k in J['items'] if k.startswith('board_')]
    for y in range(5):
        for x in range(5):
            u = J['items'][b[(x+y*3) % len(b)]]['uv']; q = A.crop((int(u[0]*A.width), int((1-u[3])*A.height), int(u[2]*A.width), int((1-u[1])*A.height))); c.paste(q, .12+x*1.38, .10+y*.58, 1.24, .31*1.35)
@it('van_side', 4.6, 1.4, 120, 'banner', '#eceae4')
def _(c): c.poly([(0, 1.4), (0, 1.0), (4.6, .72), (4.6, 1.4)], '#c4161c'); c.poly([(0, .94), (4.6, .64), (4.6, .68), (0, .98)], '#1a1a1c'); c.text(2.1, .42, 'GINZA STREET CIRCUIT', SX, .36, '#1a1a1c', fit=3.4); c.text(2.3, 1.16, '競技運営  RACE CONTROL', NS, .16, '#ffffff'); c.wear(.10)
@it('chair', .4, .3, 200, 'plate', '#1b1d22')
def _(c): c.text(.2, .15, 'STAFF', BC, .12, '#ffffff')
@it('ext', .14, .30, 420, 'plate', '#c4161c')
def _(c): c.text(.07, .05, '消火器', NS, .038, '#ffffff'); c.rect(.015, .09, .125, .28, '#f4f1e6'); [c.rect(.025+.034*i, .12, .05+.034*i, .16, '#444444') for i in range(3)]; [c.line([(.025, .19+i*.02), (.115, .19+i*.02)], '#666666', .002) for i in range(4)]
if __name__ == '__main__':
    S.OUT_ = S.OUT; px, py = 4096, 2048; pos = S.pack('prop', px, py); at = Image.new('RGB', (px, py), '#202020'); J = {}; P = S.PAD
    for n, q in S.ITEMS['prop'].items():
        x, y, w, h = pos[n]; c = S.C(q['w'], q['h'], q['dens'], q['bg'], zlib.crc32(n.encode())); q['fn'](c); a = np.pad(np.asarray(c.im.resize((w, h), Image.BOX)), ((P, P), (P, P), (0, 0)), 'edge'); at.paste(Image.fromarray(a), (x-P, y-P)); J[n] = dict(uv=[round(x/px, 6), round(1-(y+h)/py, 6), round((x+w)/px, 6), round(1-y/py, 6)], w=q['w'], h=q['h'], kind=q['kind'])
    at.save(PROPS+'/prop.jpg', quality=89, subsampling=0, optimize=True); f = PROPS+'/sheets.json'; q = json.load(open(f)) if os.path.exists(f) else {}; q['prop'] = dict(file='prop.jpg', px=[px, py], items=J); json.dump(q, open(f, 'w'), indent=1); print(len(J), 'items', f'filled {sum(a[2]*a[3] for a in pos.values())/px/py:.2f}')
