"""Sheet `goods`: what the souvenir shops sell - wrapped boxes, bags, labels, picture cards, towels, price cards, posters. All drawn here, makers invented, names say only what is inside.  python3 signs_goods.py"""
from signs_iroha import *
S = 'goods'; sheet.DENS[S] = 1.42
sheet.WEAR.update(front=.10, poster=.03)
KD, ZM, PO, HM, CZ = 'kaisei-decol-700', 'zen-maru-gothic-700', 'potta-one-400', 'hina-mincho-400', 'cinzel-600'
def mix(a, b, t): return tuple(int(x+(y-x)*t) for x, y in zip(sheet.hx(a), sheet.hx(b)))
# ---- cloth and paper patterns ----------------------------------------------------------------------
def asanoha(c, col, q=.03, lw=.0011):
    h = q*np.sqrt(3)
    for j in range(int(c.h/h)+2):
        for i in range(int(c.w/q)+2):
            x, y = (i+.5*(j % 2))*q, j*h*.5*2
            for a in range(6): t = np.radians(60*a+30); u = np.radians(60*a); c.line([(x, y), (x+h/1.5*np.cos(t)*.866, y+h/1.5*np.sin(t)*.866)], col, lw); c.line([(x+q*np.cos(u)*.5, y+q*np.sin(u)*.5), (x+h/1.5*np.cos(t)*.5, y+h/1.5*np.sin(t)*.5)], col, lw)
def seigaiha(c, a, b, r=.03):
    for j in range(-1, int(c.h/(r*.5))+3):
        for i in range(-1, int(c.w/(2*r))+2): x, y = (2*i+(j % 2))*r, j*r*.5+r; [c.disc(x, y, r*k, b if n % 2 else a) for n, k in enumerate((1., .84, .66, .5, .32, .16))]
def shima(c, cols, w=.02, across=False):
    n = int((c.h if across else c.w)/w)+1; [c.rect(0, i*w, c.w, (i+1)*w, cols[i % len(cols)]) if across else c.rect(i*w, 0, (i+1)*w, c.h, cols[i % len(cols)]) for i in range(n)]
def yagasuri(c, a, b, w=.04, h=.12):
    c.rect(0, 0, c.w, c.h, a)
    for i in range(int(c.w/w)+1):
        for j in range(-1, int(c.h/h)+2): x, y = i*w, (j+.5*(i % 2))*h; c.poly([(x, y), (x+w/2, y+w/2), (x+w, y), (x+w, y+h/2), (x+w/2, y+h/2+w/2), (x, y+h/2)], b)
def ichimatsu(c, a, b, w=.03): c.rect(0, 0, c.w, c.h, a); [c.rect(i*w, j*w, (i+1)*w, (j+1)*w, b) for i in range(int(c.w/w)+1) for j in range(int(c.h/w)+1) if (i+j) % 2]
def strew(c, cols, n, r0, r1, seed=1): q = np.random.default_rng(seed); [leaf(c, q.uniform(0, c.w), q.uniform(0, c.h), q.uniform(r0, r1), cols[int(q.integers(len(cols)))], float(q.uniform(0, 360))) for _ in range(n)]
def paper(c, amp=.03): c.noise(.01, .004, amp)
# ---- little landscapes for cards and posters ---------------------------------------------------------
def scene(c, x0, y0, x1, y1, kind, seed=0):
    """flat colours in the manner of a print"""
    w, h = x1-x0, y1-y0; t = C_(w, h, c); q = np.random.default_rng(seed); sky = [('#f3b27a', '#f7e2bd'), ('#6fa3c4', '#e9e3cf'), ('#2f4a6b', '#e8a36a'), ('#a9c4cf', '#f2ead6')][seed % 4]; t.grad(*sky)
    def ridge(b, a, col, n=5, s=0): r = np.random.default_rng(seed*7+s); X = np.linspace(0, w, 60); f = r.uniform(1, 6, n); p = r.uniform(0, 6, n); Y = b-a*sum(np.sin(X/w*u*2+v)/(i+1.4) for i, (u, v) in enumerate(zip(f, p)))*.55; t.poly([(0, h), *zip(X, Y), (w, h)], col); return X, Y
    def wood(base, r, n, cols): [(t.disc(x, y, k, col), t.disc(x-k*.3, y-k*.3, k*.55, mix(col, '#fff0c0', .28))) for x, y, k, col in sorted(((q.uniform(0, w), q.uniform(base, h*1.02), r*q.uniform(.6, 1.2), cols[int(q.integers(len(cols)))]) for _ in range(n)), key=lambda v: v[1])]
    AUT = ['#c8321e', '#e0762a', '#e9a93a', '#8a2a20', '#5c6b32', '#d8902f']
    t.disc(w*q.uniform(.6, .8), h*.2, w*.075, '#fdf3d4') if kind != 'fall' else None; ridge(h*.42, h*.06, mix(sky[1], '#5b6f8c', .5), s=1); ridge(h*.52, h*.07, mix('#5b6f8c', '#7a4a3a', .45), s=2)
    if kind == 'lake':
        t.poly([(w*.18, h*.56), (w*.46, h*.2), (w*.53, h*.215), (w*.86, h*.56)], '#54506a'); t.poly([(w*.40, h*.28), (w*.46, h*.2), (w*.53, h*.215), (w*.585, h*.28), (w*.53, h*.265), (w*.49, h*.30), (w*.45, h*.262)], '#f2ede0'); t.rect(0, h*.56, w, h, '#4d7f98'); [t.line([(q.uniform(0, w*.8), y), (q.uniform(w*.3, w), y)], '#cfe0dd', h*.004) for y in np.linspace(h*.6, h*.95, 9)]; t.poly([(w*.56, h*.8), (w*.86, h*.8), (w*.80, h*.85), (w*.62, h*.85)], '#8a2a20'); [t.disc(x, h*.56, w*.035, AUT[i % 6]) for i, x in enumerate(np.linspace(0, w, 24))]
    elif kind == 'road':
        wood(h*.5, w*.075, 70, AUT); n = 40; u = np.linspace(0, 1, n); X = w*(.5+.34*np.sin(u*9.5)*(.25+.75*u)); Y = h*(.5+.5*u); K = w*(.012+.085*u)
        for a in ((1.5, '#efe6d2'), (1.0, '#4a4b52')): t.poly([*zip(X-K*a[0], Y), *zip((X+K*a[0])[::-1], Y[::-1])], a[1])
        [t.poly([(X[i]-K[i]*.07, Y[i]), (X[i]+K[i]*.07, Y[i]), (X[i+1]+K[i+1]*.07, Y[i+1]), (X[i+1]-K[i+1]*.07, Y[i+1])], '#f5efe0') for i in range(0, n-1, 3)]
    elif kind == 'fall':
        t.rect(0, h*.16, w, h, '#5a5550'); [t.line([(x, h*q.uniform(.16, .3)), (x+w*q.uniform(-.02, .02), h*q.uniform(.6, 1))], mix('#3a3633', '#8a8176', q.uniform(0, .8)), w*.018) for x in np.linspace(0, w, 34)]; t.poly([(w*.42, h*.17), (w*.58, h*.17), (w*.60, h*.82), (w*.38, h*.82)], '#e6eef0'); [t.line([(w*x, h*.17), (w*(x+.01), h*.82)], '#b9ccd3', w*.008) for x in (.45, .49, .54)]; [t.disc(w*x, h*.83, w*.07, '#dfe8ea') for x in (.36, .45, .54, .63)]; [t.disc(x, y, w*q.uniform(.05, .1), AUT[int(q.integers(6))]) for x, y in [(q.choice((q.uniform(0, w*.3), q.uniform(w*.7, w))), q.uniform(h*.06, h)) for _ in range(46)]]
    elif kind == 'gate':
        wood(h*.55, w*.06, 60, AUT); t.rect(0, h*.86, w, h, '#4a4b52'); r = '#c8321e'; [t.poly([(w*a, h*.90), (w*(a+.055), h*.90), (w*(a+.05+e), h*.34), (w*(a+.005+e), h*.34)], r) for a, e in ((.22, .02), (.725, -.02))]; t.rect(w*.2, h*.45, w*.8, h*.49, r); t.poly([(w*.1, h*.29), (w*.5, h*.325), (w*.9, h*.29), (w*.88, h*.35), (w*.5, h*.375), (w*.12, h*.35)], r); t.poly([(w*.08, h*.265), (w*.5, h*.305), (w*.92, h*.265), (w*.9, h*.295), (w*.5, h*.33), (w*.1, h*.295)], '#2a1a16'); t.rect(w*.465, h*.36, w*.535, h*.455, '#2a1a16')
    elif kind == 'monkey':
        wood(h*.45, w*.09, 50, AUT); m = '#8a6a4c'; t.disc(w*.5, h*.78, w*.2, m); t.disc(w*.5, h*.52, w*.15, m); t.disc(w*.5, h*.535, w*.105, '#d98a72'); [t.disc(w*x, h*.52, w*.028, m) for x in (.345, .655)]; [t.disc(w*x, h*.515, w*.016, INK) for x in (.46, .54)]; t.arc(w*.5, h*.555, w*.035, 20, 160, INK, w*.009); t.disc(w*.5, h*.75, w*.05, '#d8902f')
    else: wood(h*.5, w*.07, 90, AUT)
    a = t.arr(); t.put(a*(1+.035*np.random.default_rng(seed).normal(0, 1, (t.H, t.W, 1)))); c.im.paste(t.im, (int(x0*c.k), int(y0*c.k)))
def C_(w, h, c): return sheet.C(w, h, c.k/sheet.SS, '#ffffff')
# ---- boxes: a lid and the edge that belongs to it ----------------------------------------------------
BOX = dict(
    momiji=('紅葉せんべい', '#c8321e', '#fff3d6', BO, '二十四枚入'), kuri=('栗ようかん', '#3a2238', '#f0c46a', MIB, '五本入'), kurumi=('くるみゆべし', '#e9dcc0', '#4a2a16', BO, '十二個入'), yuba=('揚げ湯波', '#f2ead6', '#7a1f16', MIB, '名産'),
    manju=('温泉まんじゅう', '#5a3420', '#f6e6c4', KD, '十六個入'), kogen=('高原クッキー', '#d9e4e0', '#2d5a4a', ZM, '20 COOKIES'), ringo=('りんごパイ', '#f3e2b8', '#b0281c', KD, '10 PIES'), choco=('峠のショコラ', '#241610', '#d9b26a', CZ, 'TŌGE CHOCOLAT'),
    soba=('生そば', '#24364f', '#f0e8d4', BO, '四人前'), mizu=('水ようかん', '#7fa9b8', '#fbf6e6', MIB, '六個入'), karinto=('かりんとう', '#c89038', '#2a1a10', BO, '黒糖'), arare=('山椒あられ', '#4f6b3a', '#f7efcf', MIB, '香り高い'),
    dango=('草だんご', '#dfe6c8', '#3a5a2a', KD, '十八粒'), miso=('みそ漬', '#8a4a22', '#fbeccb', BO, '樽仕込み'))
def dress(c, k):
    jp, bg, ink, f, sub = BOX[k]; c.rect(0, 0, c.w+.01, c.h+.01, bg); i = list(BOX).index(k); soft = mix(bg, ink, .16)
    [lambda: strew(c, [mix(bg, '#ffb060', .35), mix(bg, '#7a1010', .3)], int(c.w*c.h*420), .013, .026, i), lambda: asanoha(c, soft, .04), lambda: seigaiha(c, bg, soft, .02), lambda: shima(c, [bg, bg, soft], .012)][i % 4](); return jp, bg, ink, f, sub
for k_ in BOX:
    @item(S, 'lid_'+k_, .26, .20, 620, 'print')
    def _(c, k=k_):
        jp, bg, ink, f, sub = dress(c, k); i = list(BOX).index(k)
        if i % 3 == 0: c.rect(.095, .012, .165, .188, mix(bg, '#ffffff', .82) if sum(sheet.hx(bg)) < 380 else ink); c.vtext(.13, .024, jp, f if f != CZ else KD, .030, bg if sum(sheet.hx(bg)) < 380 else bg, 1.04, 't', fit=.150)
        elif i % 3 == 1: c.rect(0, .062, .26, .138, mix(bg, ink, .88)); c.text(.13, .100, jp, f if f != CZ else KD, .044, bg, fit=.235)
        else: c.disc(.13, .085, .066, mix(bg, ink, .90)); c.text(.13, .085, dict(kurumi='胡桃', kogen='高原', soba='蕎麦', arare='山椒').get(k, jp[0]), f if f != CZ else KD, .050, bg, fit=.10); c.text(.13, .172, jp, f if f != CZ else KD, .026, ink, fit=.23)
        c.text(.235 if i % 3 == 0 else .13, .185 if i % 3 != 2 else .012, sub, ZM if k != 'choco' else CZ, .0115, ink, 'mm', .05, fit=.045 if i % 3 == 0 else .2); c.rect(0, 0, .26, .2, None, mix(bg, '#000000', .25), .0012); paper(c)
    @item(S, 'edge_'+k_, .26, .05, 620, 'print')
    def _(c, k=k_): jp, bg, ink, f, sub = dress(c, k); c.rect(0, .024, .27, .0252, mix(bg, '#000000', .35)); c.rect(.06, .008, .20, .042, mix(bg, ink, .88)); c.text(.13, .0255, jp, f if f != CZ else KD, .023, bg, fit=.13); c.rect(0, .046, .27, .06, mix(bg, '#000000', .5)); paper(c)
# ---- clear bags with a paper top ----------------------------------------------------------------------
def bits(c, kind, cols, seed):
    q = np.random.default_rng(seed)
    for _ in range(150):
        x, y = q.uniform(.012, c.w-.012), q.uniform(.075, c.h-.01); a = q.uniform(0, np.pi); k = mix(cols[0], cols[1], q.uniform())
        if kind == 'round': c.disc(x, y, .017, mix(k, '#000000', .25)); c.disc(x-.001, y-.0015, .0155, k); c.disc(x-.004, y-.005, .006, mix(k, '#ffffff', .25))
        elif kind == 'stick': d = (np.cos(a)*.016, np.sin(a)*.016); c.line([(x-d[0], y-d[1]), (x+d[0], y+d[1])], mix(k, '#000000', .3), .010); c.line([(x-d[0], y-d[1]-.001), (x+d[0], y+d[1]-.001)], k, .007)
        else: c.poly([(x+.012*np.cos(a+t)*q.uniform(.6, 1.2), y+.012*np.sin(a+t)*q.uniform(.6, 1.2)) for t in np.linspace(0, 5.5, 6)], k)
for i_, (k_, jp_, kind_, cols_, top_, ink_) in enumerate((('senbei', 'ぬれせんべい', 'round', ('#8a4a1c', '#c98a42'), '#7a1f16', '#fff1d0'), ('karinto', '黒かりんとう', 'stick', ('#2a1610', '#5a3420'), '#e6c06a', '#2a1610'), ('konpeito', '金平糖', 'round', ('#f0b8c8', '#f7f0c8'), '#c85a7a', '#ffffff'), ('shiitake', '干し椎茸', 'bit', ('#4a3222', '#a8845a'), '#2d4a2a', '#f3ecd2'), ('mame', '落花生', 'stick', ('#c8a068', '#e6c890'), '#c8321e', '#fff3d6'), ('ume', '梅こぶ', 'bit', ('#5a1a22', '#a83a42'), '#f0e6d0', '#8a1a2a'), ('ame', '生姜飴', 'round', ('#d89a2a', '#f3cf6a'), '#8a5a1a', '#fff6da'), ('okaki', '山椒おかき', 'bit', ('#b87a32', '#e8c27a'), '#3f5a2c', '#f6eed0'))):
    @item(S, 'bag_'+k_, .17, .24, 620, 'print', bg='#6a4a2a')
    def _(c, k=k_, jp=jp_, kind=kind_, cols=cols_, top=top_, ink=ink_, i=i_):
        c.rect(0, 0, c.w+.01, c.h+.01, mix(cols[0], '#000000', .45)); bits(c, kind, cols, i); a = c.arr(); x = np.linspace(0, 1, c.W)[None, :, None]; y = np.linspace(0, 1, c.H)[:, None, None]; g = np.exp(-((x-.2-.1*np.sin(y*9+i))/.035)**2)*.30+np.exp(-((x-.82+.06*np.sin(y*7))/.02)**2)*.22; c.put(a*(1-g)+g*np.array((1., .98, .94)))
        c.rect(0, 0, c.w+.01, .066, top); [c.rect(.012+.012*j, .003, .018+.012*j, .006, mix(top, '#000000', .4)) for j in range(13)]; c.text(c.w/2, .036, jp, BO if i % 2 else KD, .030, ink, fit=.150); c.rect(.038, .150, .132, .205, '#f8f3e4'); c.text(c.w/2, .168, '峠みやげ', ZM, .014, INK, fit=.08); c.text(c.w/2, .190, ('480円', '540円', '380円', '980円', '520円', '430円', '360円', '580円')[i], NSB, .019, RED)
# ---- jars and bottles: the label goes round ----------------------------------------------------------
for k_, jp_, bg_, ink_, f_ in (('hachimitsu', '山のはちみつ', '#f6e3a8', '#6a3a10', KD), ('kokemomo', 'こけももジャム', '#f7efe6', '#a01c30', ZM), ('nameko', 'なめこ茸', '#efe6d0', '#3a2616', BO), ('ponzu', '柚子ぽん酢', '#e8e48a', '#2f4a1c', MIB), ('jizake', '山の清水', '#f4f1e8', '#1c2f54', BO)):
    @item(S, 'label_'+k_, .24, .08, 620, 'print')
    def _(c, jp=jp_, bg=bg_, ink=ink_, f=f_): c.rect(0, 0, .25, .09, bg); c.rect(0, .004, .25, .006, ink); c.rect(0, .074, .25, .076, ink); [(c.text(x, .034, jp, f, .024, ink, fit=.105), c.text(x, .060, '内容量 180g', ZM, .009, ink)) for x in (.06, .18)]; paper(c)
# ---- picture cards for the turning stand, two above each other -----------------------------------------
for i_, (a_, b_) in enumerate((('lake', 'gate'), ('road', 'monkey'), ('fall', 'lake'), ('gate', 'wood'), ('monkey', 'road'), ('wood', 'fall'))):
    @item(S, 'card_%d' % i_, .17, .30, 640, 'print', bg='#2c2c2e')
    def _(c, a=a_, b=b_, i=i_):
        for j, k in enumerate((a, b)): y = .012+j*.146; c.rect(.008, y-.004, .162, y+.126, '#f7f3ea'); scene(c, .013, y+.001, .157, y+.121, k, i*2+j); c.text(.150, y+.112, ('中禅寺湖', '大鳥居', '紅葉の峠', '山のさる', '谷の滝', '秋の森')[('lake', 'gate', 'road', 'monkey', 'fall', 'wood').index(k)], HM, .011, '#ffffff', 'rm')
        [c.rect(0, y, .17, y+.004, '#9a9a96') for y in (.140, .286)]
# ---- towels that hang from the beam --------------------------------------------------------------------
for i_, k_ in enumerate(('leaf', 'wave', 'hemp', 'arrow', 'check', 'word')):
    @item(S, 'towel_'+k_, .30, .90, 300, 'cloth')
    def _(c, k=k_):
        if k == 'leaf': c.rect(0, 0, .3, .9, '#efe6d2'); strew(c, ['#c8321e', '#e0762a', '#d8a02f', '#8a2a20'], 26, .028, .055, 4)
        elif k == 'wave': seigaiha(c, '#24406a', '#e9e4d2', .05)
        elif k == 'hemp': c.rect(0, 0, .3, .9, '#7a1f2a'); asanoha(c, '#f0dfc0', .075, .0035)
        elif k == 'arrow': yagasuri(c, '#efe8d8', '#4a5a86', .05, .15)
        elif k == 'check': ichimatsu(c, '#2f4a34', '#e6dfc4', .06)
        else: c.rect(0, 0, .31, .91, '#1f2c4a'); [c.arc(.15, y, .10, 0, 360, '#e8e2d0', .008) for y in (.17,)]; c.text(.15, .172, '峠', BO, .14, '#e8e2d0'); c.vtext(.15, .33, '四十八曲り', BO, .10, '#e8e2d0', 1.05, 't', fit=.5)
        y = np.linspace(0, 1, c.H)[:, None, None]; x = np.linspace(0, 1, c.W)[None, :, None]; c.put(c.arr()*(1-.10*np.clip(np.sin(x*7+y*3), 0, 1))); c.noise(.003, .003, .05)
# ---- written by hand: prices, praise ------------------------------------------------------------------
for i_, (a_, b_) in enumerate((('一箱', '1,080円'), ('一箱', '860円'), ('袋入', '540円'), ('一本', '1,200円'), ('二箱', '1,500円'), ('お試し', '380円'))):
    @item(S, 'price_%d' % i_, .13, .08, 760, 'print')
    def _(c, a=a_, b=b_, i=i_): c.rect(0, 0, .13, .08, ('#fffbe8', '#fff27a', '#ffffff')[i % 3]); c.rect(.003, .003, .127, .077, None, RED, .002); c.text(.065, .021, a, PO, .018, INK); c.text(.065, .052, b, PO, .031, RED, fit=.115)
for k_, l_, bg_ in (('try', ('試食', 'できます'), '#ffe95a'), ('best', ('人気', '第一位'), '#ffffff'), ('season', ('秋だけ', 'の味'), '#ffd9b0')):
    @item(S, 'pop_'+k_, .22, .16, 520, 'print')
    def _(c, l=l_, bg=bg_): c.rect(0, 0, .22, .16, bg); strew(c, ['#e8863a', '#d8502a'], 5, .014, .022, len(l[1])); c.text(.11, .052, l[0], PO, .056, RED, fit=.19); c.text(.11, .115, l[1], PO, .048, INK, fit=.19)
# ---- walls and table fronts --------------------------------------------------------------------------
for i_, (k_, t_, e_) in enumerate((('road', '紅葉の峠へ', 'AUTUMN ON THE MOUNTAIN ROAD'), ('lake', '朝の湖', 'MORNING LAKE'), ('fall', '滝と渓谷', 'FALLS AND GORGE'), ('gate', '湖の町 紅葉まつり', 'LAKE TOWN FESTIVAL'))):
    @item(S, 'poster_'+k_, .52, .74, 440, 'poster')
    def _(c, k=k_, t=t_, e=e_, i=i_): c.rect(0, 0, .52, .74, '#f4eedd'); scene(c, .02, .02, .50, .57, k, i+1); c.text(.26, .632, t, BO, .068, INK, fit=.47); c.text(.26, .700, e, CZ, .020, '#8a3a20', 'mm', .08, fit=.46)
for k_, t_, s_, bg_, ink_, f_ in (('meibutsu', '日光名物', '湯波  羊羹  漬物', '#7a1614', '#fbeccb', BO), ('omiyage', 'おみやげ', '手さげ袋 さしあげます', '#1f3050', '#f4ecd8', KD), ('kashi', '銘菓', '店の奥で焼いています', '#3f5a38', '#f8f0d6', MIB), ('asa', '朝採り', 'きのこ  りんご  山菜', '#c8903a', '#2c1a10', PO)):
    @item(S, 'front_'+k_, .95, .56, 300, 'front')
    def _(c, t=t_, s=s_, bg=bg_, ink=ink_, f=f_): c.rect(0, 0, .97, .58, bg); a = mix(bg, ink, .12); [c.arc(.95*i/6+.079, .28, .10, 0, 360, a, .006) for i in range(6)]; c.rect(0, .035, .97, .042, ink); c.rect(0, .515, .97, .522, ink); c.text(.475, .235, t, f, .20, ink, 'mm', .06, fit=.84); c.text(.475, .420, s, ZM, .055, ink, 'mm', .03, fit=.84); x = np.linspace(0, 1, c.W)[None, :, None]; c.put(c.arr()*(1-.13*np.clip(np.sin(x*42)+.3*np.sin(x*97), 0, 1))); c.noise(.003, .003, .05)
if __name__ == '__main__': build(S, 2048, 2048, '#4a3a2c', None, 88)
