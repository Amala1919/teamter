"""Sheet `shop`: 60 odd signs of invented shops. All names are made up."""
from sheet import *
MI, MIB, ANT, KG, KGB, NS, NSB = 'shippori-mincho-b1-500', 'shippori-mincho-b1-800', 'zen-antique-400', 'zen-kaku-gothic-new-500', 'zen-kaku-gothic-new-900', 'noto-sans-jp-700', 'noto-sans-jp-900'
YB, YS, KD, MAR, DELA = 'yuji-boku-400', 'yuji-syuku-400', 'kaisei-decol-700', 'zen-maru-gothic-700', 'dela-gothic-one-400'
CG, PF, PFB, CZ, BM, JS, JSL, BC, IT, GV, LB, AF, MO, OSW, LIM = 'cormorant-garamond-600', 'playfair-display-400', 'playfair-display-900', 'cinzel-400', 'bodoni-moda-400', 'josefin-sans-400', 'josefin-sans-300', 'barlow-condensed-600', 'italiana-400', 'great-vibes-400', 'libre-baskerville-400', 'abril-fatface-400', 'montserrat-400', 'oswald-600', 'limelight-400'
S = 'shop'
def fascia(name, w, h=.7, dens=220, **k): return item(S, 'fascia_'+name, w, h, dens, 'fascia', **k)
def blade(name, w=.8, h=3.6, dens=200, **k): return item(S, 'blade_'+name, w, h, dens, 'blade', **k)
def lit(c, x, y, t, font, size, col='#fff3dc', halo='#ffcf8a', track=0., k=.45, a='mm'):
    c.halo(lambda q: q.text(x, y, t, font, size, '#ffffff', a, track), halo, size*.10, k); c.text(x, y, t, font, size, col, a, track)
# ---- fascias
@fascia('fujigae', 4.8)
def _(c): c.wood('#2a1d14', 'x', .12); lit(c, 2.4, .36, '藤ヶ枝', YS, .44, track=.35); c.text(.35, .35, '染 織', MI, .13, '#c9ab78', 'lm', .2); c.text(4.45, .35, '創業明治三十二年', MI, .085, '#c9ab78', 'rm', .12)
@fascia('sumigami', 4.2)
def _(c): c.grad('#f1ece0', '#e6dfcf'); c.text(1.9, .34, '墨紙堂', ANT, .40, '#1c1a18', 'mm', .22); c.text(3.15, .27, 'BOKUSHIDO', CG, .12, '#1c1a18', 'lm', .14); c.text(3.15, .43, '紙・筆・万年筆', MI, .085, '#5a3a2a', 'lm', .1); c.rect(.28, .17, .62, .53, '#a32a22'); c.vtext(.45, .19, '文具', ANT, .15, '#f6eee0', 1.05)
@fascia('shirashio', 4.8)
def _(c):
    c.grad('#0d1b2a', '#0a1420'); lit(c, 2.4, .31, 'SHIRASHIO', CZ, .30, '#f7f2ea', '#cfd8e6', .28); c.text(2.4, .57, '白汐真珠店   ESTABLISHED IN GINZA', MI, .075, '#b9c3cf', 'mm', .22)
@fascia('kashiwaba', 3.6)
def _(c): c.wood('#16241c', 'x', .05); c.rect(.06, .06, 3.54, .64, line='#b0945a', lw=.008); c.text(1.8, .30, 'KASHIWABA', LB, .23, '#d8bd80', 'mm', .16); c.text(1.8, .53, '紳士服仕立  柏葉  BESPOKE TAILORS', MI, .078, '#d8bd80', 'mm', .14)
@fascia('tenhomare', 3.6)
def _(c): c.wood('#8d6a42', 'x', .09); c.text(1.9, .35, '天ほまれ', YB, .46, '#1a120c', 'mm', .08); c.text(.5, .35, '天麩羅', YS, .16, '#6e1f16', 'mm', .05); c.disc(3.2, .35, .20, '#8e2a1c'); c.text(3.2, .35, '江戸前', YS, .10, '#f3e6cf')
@fascia('sawase', 3.0, .6)
def _(c): c.wood('#b89567', 'x', .06); c.text(1.5, .30, '鮨  さわ瀬', YS, .32, '#1d130c', 'mm', .1)
@fascia('suzuran', 3.6)
def _(c): c.wood('#3b2114', 'x', .10); lit(c, 1.8, .28, '珈琲室 すずらん', KD, .27, '#ffe9bd', '#ffb765', .08); c.text(1.8, .55, 'COFFEE ROOM SUZURAN  since 1954', PF, .10, '#dcb77c', 'mm', .08)
@fascia('kanade', 6.0, .8)
def _(c):
    c.grad('#121212', '#060606'); lit(c, 3.35, .40, 'KANADE PIANOS', BM, .36, '#f7e7bd', '#d9a94e', .12)
    for i in range(14): c.rect(.25+i*.075, .16, .25+i*.075+.068, .64, '#f3efe4')
    for i in range(13):
        if i % 7 not in (2, 6): c.rect(.25+i*.075+.047, .16, .25+i*.075+.097, .45, '#0a0a0a')
@fascia('yohaku', 3.6, .6)
def _(c): c.grad('#f7f6f3', '#ecebe7'); c.text(.3, .3, 'GALLERY', JSL, .16, '#202020', 'lm', .3); c.text(1.55, .3, '余白', MI, .26, '#202020', 'lm', .3); c.text(3.35, .3, 'B1 – 2F', JSL, .11, '#606060', 'rm', .1)
@fascia('minori', 3.0, .6)
def _(c):
    c.grad('#6a1f27', '#551820'); c.text(1.65, .25, 'Chapeau Minori', PF, .24, '#f1dfc0', 'mm', .03); c.text(1.65, .47, '帽子専門店 みのり', MI, .085, '#f1dfc0', 'mm', .2); c.d.pieslice([c.p(.22), c.p(.14), c.p(.52), c.p(.50)], 180, 360, fill=hx('#f1dfc0')); c.rect(.12, .31, .62, .35, '#f1dfc0', r=.02)
@fascia('lunelle', 4.2)
def _(c): c.grad('#efe3dc', '#e6d6cd'); c.text(2.1, .29, 'Pâtisserie Lunelle', GV, .36, '#5a2c38', 'mm'); c.text(2.1, .56, 'GÂTEAUX  ·  CHOCOLATS  ·  GLACES', JS, .075, '#5a2c38', 'mm', .25); c.line([(.25, .56), (.95, .56)], '#b08d6a', .005); c.line([(3.25, .56), (3.95, .56)], '#b08d6a', .005)
@fascia('gisen', 8.0, 1.2, 160)
def _(c):
    c.metal('#9f9484', '#c8bda9'); lit(c, 4.35, .60, '銀扇百貨店', MIB, .62, '#ffffff', '#fff0d0', .30, .5)
    for i in range(9): a = np.radians(200+i*17.5); c.poly([(.95, .88), (.95+.62*np.cos(a-.12), .88+.62*np.sin(a-.12)), (.95+.62*np.cos(a+.12), .88+.62*np.sin(a+.12))], '#7a1f22' if i % 2 == 0 else '#d6b25a')
    c.disc(.95, .88, .07, '#2a2018')
@fascia('ginshoza', 7.0, 1.2, 160)
def _(c): c.grad('#7d1518', '#5e0e12'); c.rect(.08, .08, 6.92, 1.12, line='#e0b75a', lw=.03); lit(c, 3.5, .52, '銀宵座', YB, .74, '#ffe6a6', '#ffbe4a', .45, .5); c.text(3.5, 1.0, 'THE GINSHOZA THEATRE', CZ, .11, '#f0cf86', 'mm', .3)
@fascia('harukawa', 4.8)
def _(c): c.grad('#2e211a', '#231812'); lit(c, 2.4, .33, 'HARUKAWA', BM, .32, '#f5e3c8', '#e6a765', .34); c.text(2.4, .59, '鞄  春川  LEATHER GOODS', KG, .07, '#cdb393', 'mm', .3)
@fascia('karakoro', 3.6, .6)
def _(c): c.grad('#f3c33a', '#e8b52a'); c.text(1.5, .3, 'からころ靴店', MAR, .28, '#3a2212', 'mm', .06); c.text(3.05, .3, 'shoes', PFB, .2, '#b3301f', 'mm')
@fascia('kizamiya', 4.2)
def _(c):
    c.grad('#f4f2ec', '#e8e5dc'); c.text(2.3, .27, 'KIZAMIYA', LB, .25, '#14233a', 'mm', .22); c.text(2.3, .53, '時計  刻屋', MI, .12, '#14233a', 'mm', .3); c.disc(.55, .35, .24, '#ffffff', '#14233a', .018)
    for i in range(12): a = i*np.pi/6; c.line([(.55+.19*np.cos(a), .35+.19*np.sin(a)), (.55+.215*np.cos(a), .35+.215*np.sin(a))], '#14233a', .010)
    c.line([(.55, .35), (.55-.09, .35-.07)], '#14233a', .018); c.line([(.55, .35), (.55+.12, .35-.10)], '#14233a', .012)
@fascia('yonaga', 3.6, .6)
def _(c): c.wood('#1c2b33', 'x', .06); c.text(1.35, .3, '書肆 夜長', ANT, .28, '#efe6cf', 'mm', .15); c.text(3.35, .3, 'BOOKS & PRINTS', CG, .12, '#efe6cf', 'rm', .12)
@fascia('tsuyukusa', 3.6, .6)
def _(c):
    c.grad('#24382a', '#1c2d21'); c.text(1.8, .28, '花  露草', KD, .28, '#f2f0e2', 'mm', .15); c.text(1.8, .51, 'FLEURISTE TSUYUKUSA', JS, .07, '#c9d6b8', 'mm', .3)
@fascia('oriel', 6.0, .8)
def _(c): c.grad('#fbfaf8', '#f0efec'); c.text(3.0, .41, 'ATELIER ORIEL', IT, .42, '#111111', 'mm', .30)
@fascia('noctuelle', 4.8, .8)
def _(c): c.grad('#111016', '#0b0a0f'); lit(c, 2.4, .40, 'noctuelle', PF, .46, '#ffffff', '#c3b6ff', .10)
@fascia('nishikigi', 3.6)
def _(c): c.wood('#4a1512', 'x', .08); lit(c, 1.95, .35, 'すき焼 錦木', YS, .34, '#ffe7b8', '#ffa640', .08); c.text(.32, .36, '牛', YB, .34, '#ffd27a')
@fascia('sarashina', 3.0, .6)
def _(c): c.wood('#d3b98c', 'x', .05); c.text(1.5, .30, 'そば処 更待', YB, .32, '#20140c', 'mm', .06)
@fascia('sayozuki', 3.6, .6)
def _(c): c.grad('#f0e7d2', '#e6dabf'); c.disc(.45, .3, .19, '#e4b94a'); c.disc(.53, .25, .17, '#ebe0c8'); c.text(1.95, .28, '御菓子司 小夜月', MIB, .24, '#3b1f2b', 'mm', .12); c.text(1.95, .50, 'SAYOZUKI CONFECTIONERY', CG, .075, '#6d4a4a', 'mm', .25)
@fascia('ginsaji', 3.6)
def _(c): c.grad('#0c8a4e', '#0a7a45'); c.tubes(2); c.text(1.75, .35, 'くすり 銀のさじ', KGB, .33, '#ffffff'); c.rect(3.12, .27, 3.40, .43, '#ffffff'); c.rect(3.18, .21, 3.34, .49, '#ffffff')
@fascia('machikado24', 4.8, .8)
def _(c): c.grad('#ffffff', '#f6f6f6'); c.rect(0, .60, 4.8, .69, '#e2622a'); c.rect(0, .69, 4.8, .8, '#1f7f8e'); c.text(2.0, .32, 'まちかど', MAR, .38, '#1f5f6e', 'mm', .04); c.text(3.6, .33, '24', DELA, .44, '#e2622a'); c.tubes(2, .08)
@fascia('hariya', 3.0, .6)
def _(c): c.grad('#e9eef0', '#dbe2e5'); c.text(1.75, .30, '眼鏡 玻璃屋', ANT, .26, '#17343d', 'mm', .12); c.disc(.38, .3, .12, None, '#17343d', .02); c.disc(.68, .3, .12, None, '#17343d', .02); c.arc(.53, .30, .05, 200, 340, '#17343d', .018)
@fascia('ankodo', 3.6, .6)
def _(c): c.grad('#c4161c', '#b01217'); c.text(1.55, .30, 'カメラ 暗箱堂', NSB, .28, '#ffffff', 'mm', .03); iris(c, 3.185, .30, .19, '#ffffff', '#b81419'); c.tubes(2, .08)
@fascia('coppelia', 4.2, .6)
def _(c): c.grad('#1d2f5e', '#182850'); c.text(2.1, .29, 'Ristorante Coppélia', CG, .30, '#f3ead2', 'mm', .06); c.text(2.1, .52, 'CUCINA ITALIANA', JS, .06, '#d5b66e', 'mm', .4)
# ---- vertical blade signs (sode-kanban)
@blade('fujigae')
def _(c): c.wood('#2a1d14', 'y', .10); c.rect(.04, .04, .76, 3.56, line='#a88752', lw=.012); c.vtext(.4, .95, '藤ヶ枝', YS, .52, '#f3e2ba', 1.35); c.vtext(.4, .16, '染織', MI, .20, '#c9ab78', 1.3); c.text(.4, 3.36, '二階', MI, .13, '#c9ab78')
@blade('kissa')
def _(c): c.grad('#c93a20', '#b52f18'); c.vtext(.4, .22, '喫茶', KD, .50, '#fff3d2', 1.10); c.rect(.10, 1.38, .70, 1.395, '#fff3d2'); c.vtext(.4, 1.52, 'すずらん', KD, .40, '#fff3d2', 1.10); c.text(.4, 3.38, 'B1F', PFB, .20, '#ffd98a'); c.tubes(2, .12, True)
@blade('camera')
def _(c): c.grad('#fefefe', '#f4f4f2'); c.rect(0, 0, .8, .72, '#c4161c'); iris(c, .4, .36, .25, '#ffffff', '#c4161c'); c.vtext(.4, .84, 'カメラ暗箱堂', NSB, .40, '#1a1a1a', 1.10); c.tubes(2, .12, True)
@blade('yakiniku')
def _(c): c.grad('#191210', '#100b0a'); c.vtext(.4, .25, '炭火焼', YB, .34, '#ffd27a', 1.12); c.vtext(.4, 1.55, '牛火', YB, .66, '#ff5a2e', 1.12); c.text(.4, 3.30, '5F・6F', NSB, .20, '#ffffff'); c.tubes(2, .10, True)
@blade('izakaya')
def _(c): c.grad('#f6e9cd', '#eedcb7'); c.vtext(.4, .20, '酒処', YB, .34, '#a1261c', 1.1); c.vtext(.4, 1.05, '千どり', YB, .62, '#1c1410', 1.12); c.rect(.12, 3.18, .68, 3.44, '#a1261c'); c.text(.4, 3.31, 'B1', NSB, .19, '#fff4dd'); c.tubes(2, .14, True)
@blade('dental')
def _(c): c.grad('#ffffff', '#f4fafb'); c.rect(0, 0, .8, .70, '#2a9db0'); c.text(.4, .35, '4F', NSB, .36, '#ffffff'); c.vtext(.4, .84, '青磁歯科医院', KGB, .38, '#176b7a', 1.10); c.tubes(2, .10, True)
@blade('hair')
def _(c): c.grad('#101418', '#0c0f12'); c.vtext(.4, .30, 'HAIR', JS, .30, '#ffffff', 1.25); c.rect(.36, 1.92, .44, 1.94, '#ff7aa8'); c.vtext(.4, 2.10, 'MOMENT', JSL, .20, '#ff9dbf', 1.15)
@blade('karaoke', .9, 4.2)
def _(c):
    for i, (t, q) in enumerate(zip('カラオケ', ('#e6257c', '#f2a71b', '#19a7d8', '#3bb14a'))): c.rect(0, i*.78, .9, (i+1)*.78, q); c.text(.45, i*.78+.39, t, DELA, .56, '#ffffff')
    c.rect(0, 3.12, .9, 4.2, '#1a1430'); c.text(.45, 3.42, '歌鈴虫', NSB, .25, '#ffe14a'); c.text(.45, 3.72, '3–7F', NSB, .22, '#ffffff'); c.text(.45, 3.98, '24H OPEN', BC, .15, '#7fe3ff'); c.tubes(2, .10, True)
@blade('ramen')
def _(c): c.grad('#ffd21f', '#f7c60f'); c.vtext(.4, .18, '中華そば', NSB, .38, '#b3121a', 1.08); c.rect(.06, 1.92, .74, 3.48, '#b3121a', r=.05); c.vtext(.4, 2.04, '兎丸', YB, .58, '#ffffff', 1.12); c.tubes(2, .12, True)
@blade('kampo')
def _(c): c.grad('#f3f7ec', '#e6eed8'); c.vtext(.4, .22, '漢方薬局', MIB, .42, '#1f5a35', 1.12); c.rect(.16, 2.18, .64, 2.66, '#1f5a35'); c.rect(.34, 2.24, .46, 2.60, '#ffffff'); c.rect(.22, 2.36, .58, 2.48, '#ffffff'); c.vtext(.4, 2.80, '青柳', MIB, .30, '#1f5a35', 1.1); c.tubes(2, .10, True)
@blade('gofuku')
def _(c): c.grad('#3d2352', '#321b45'); c.vtext(.4, .25, '呉服', ANT, .50, '#f0e3f7', 1.1); c.vtext(.4, 1.65, 'むらさき野', ANT, .30, '#d9bfe8', 1.12)
@blade('watch')
def _(c): c.grad('#0d1f3a', '#0a182d'); c.disc(.4, .42, .30, '#f7f5ee', '#c8a95e', .03); c.line([(.4, .42), (.4, .22)], '#101820', .022); c.line([(.4, .42), (.53, .50)], '#101820', .028); c.vtext(.4, .95, '時計', MIB, .44, '#f1e6c8', 1.1); c.vtext(.4, 2.10, '刻屋', MIB, .52, '#f1e6c8', 1.15)
@blade('eikaiwa')
def _(c): c.grad('#1a55c4', '#1549ab'); c.vtext(.4, .22, '英会話', KGB, .44, '#ffffff', 1.10); c.text(.4, 1.98, 'PARLA', BC, .28, '#ffe14a'); c.text(.4, 2.45, '8F', NSB, .36, '#ffffff'); c.text(.4, 2.95, '無料体験', NSB, .16, '#ffffff'); c.text(.4, 3.20, '受付中', NSB, .16, '#ffffff'); c.tubes(2, .12, True)
@blade('sushi')
def _(c): c.wood('#c9a776', 'y', .06); c.vtext(.4, .20, '鮨', YB, .66, '#7a1a14'); c.vtext(.4, 1.10, 'さわ瀬', YS, .50, '#1d130c', 1.15); c.text(.4, 3.28, '地階', MI, .20, '#1d130c')
@blade('beauty')
def _(c): c.grad('#fff0f3', '#ffe2e9'); c.vtext(.4, .25, '美容室', KG, .40, '#b03060', 1.12); c.text(.4, 1.95, 'Fleur', GV, .40, '#b03060', 'mm', 0, .60); c.text(.4, 2.6, '3F', PF, .40, '#b03060'); c.tubes(2, .12, True)
@blade('hotel', .9, 4.6)
def _(c): c.grad('#0f3b34', '#0b2e29'); c.vtext(.45, .28, 'HOTEL', CZ, .40, '#ffe7ae', 1.20); c.rect(.2, 2.80, .7, 2.815, '#c8a95e'); c.vtext(.45, 2.98, '柳影', MIB, .46, '#ffe7ae', 1.15); c.text(.45, 4.32, 'YANAGIKAGE', CZ, .095, '#ffe7ae', 'mm', .05)
@blade('parking', .8, 2.6)
def _(c): c.grad('#1a4fb0', '#164399'); c.text(.4, .48, 'P', NSB, .72, '#ffffff'); c.rect(.06, .95, .74, 2.02, '#ffffff', r=.03); c.vtext(.4, 1.02, '空車', NSB, .40, '#0a8f3c', 1.12); c.text(.4, 2.18, '30分 400円', NSB, .115, '#ffffff'); c.text(.4, 2.40, '24H', BC, .24, '#ffe14a'); c.tubes(2, .10, True)
# ---- tenant boards of bar and office buildings
BARS = [[('9F', 'Piano Bar 夜想曲', '#f7efe0', '#20304a'), ('8F', '会員制 紫苑', '#5a2a6a', '#f7e6ff'), ('7F', 'BAR 燐寸', '#16110e', '#ffb14a'), ('6F', '小料理 はつ雪', '#f4ead6', '#3a2016'), ('5F', 'club LAPIS', '#10327a', '#e9f2ff'), ('4F', '鉄板焼 火と水', '#a3281c', '#fff0d6'), ('3F', 'ラウンジ 蒼', '#0c5a66', '#dff8ff'), ('2F', 'Old Compass', '#23331f', '#e9dcae'), ('B1', '酒肆 月の舟', '#efe2c2', '#2b1b10')],
        [('8F', 'BAR ハル・アキ', '#101010', '#ffffff'), ('7F', '麻雀 白板', '#1c6b3a', '#ffffff'), ('6F', 'スナック 風見鶏', '#c94f7c', '#ffffff'), ('5F', '占い 星読館', '#2b1a55', '#ffd75a'), ('4F', 'Whisky 樽の底', '#5a3214', '#ffe2ae'), ('3F', '串揚げ 三国', '#f2c21b', '#8a1414'), ('2F', '沖縄料理 はいさい亭', '#e8602c', '#ffffff'), ('1F', '珈琲 灯影', '#f5efe2', '#3b2418'), ('B1', 'Jazz 裏通り', '#0a0d18', '#5fd0ff')],
        [('7F', '和食 汐見', '#eee6d3', '#1f2a36'), ('6F', 'クラブ 緋扇', '#8a1022', '#ffe1b0'), ('5F', 'Bar Quincaille', '#f7f4ec', '#111111'), ('4F', 'ダイニング 穂のか', '#4a5a2a', '#f7f2d8'), ('3F', '焼鳥 とさか', '#d4341c', '#ffffff'), ('2F', 'WINE 葡萄棚', '#3a1030', '#ffd6e6'), ('1F', '寿し 一文字', '#ffffff', '#16243c')],
        [('9F', '弁護士法人 楠本事務所', '#f5f5f2', '#222222'), ('8F', '美術梱包 東亜企画', '#f5f5f2', '#222222'), ('7F', '青磁内科クリニック', '#e6f3f3', '#0f6470'), ('6F', '翻訳 トランスリンク', '#f5f5f2', '#222222'), ('5F', '国際特許 野分', '#f5f5f2', '#222222'), ('4F', '歯科 しろつめ', '#eaf6ea', '#1f6a3a'), ('3F', 'ネイル mimosa', '#fff1c8', '#a05a10'), ('2F', '貸会議室 二番町', '#f5f5f2', '#222222')]]
def _tenant(k, w, h, name, font):
    @item(S, name, w, h, 230, 'tenant')
    def _(c):
        c.grad('#24262a', '#1b1c1f'); L = BARS[k]; m = .03; hh = (h-m)/len(L)
        for i, (f, t, bg, fg) in enumerate(L):
            y = m+i*hh; c.rect(m, y, w-m, y+hh-m, bg); c.text(m+.045, y+(hh-m)/2, f, 'barlow-condensed-700', hh*.40, fg, 'lm'); fo = [font, YS, KD, MIB, KGB, YB, ANT, PF][(i*3+k) % 7] if k < 3 else KG; c.text(.5*(w+.20), y+(hh-m)/2, t, fo, hh*.42, fg, 'mm', .02, w-.36)
        c.tubes(len(L), .05)
for _k, (_w, _h, _n, _f) in enumerate([(1.1, 4.0, 'tenant_ginnan5', KD), (1.1, 4.0, 'tenant_komorebi', MAR), (1.1, 3.2, 'tenant_hisen', MIB), (1.1, 2.6, 'tenant_office', KG)]): _tenant(_k, _w, _h, _n, _f)
# ---- small plates
def plate(name, w, h, dens=520, **k): return item(S, 'plate_'+name, w, h, dens, 'plate', **k)
def _screws(c, col='#6a5a36'):
    for x in (.02, c.w-.02):
        for y in (.02, c.h-.02): c.disc(x, y, .006, col)
@plate('shirashio', .45, .30)
def _(c): c.metal('#a9894e', '#d8bd7e'); c.text(.225, .12, 'SHIRASHIO', CZ, .045, '#2a2010', 'mm', .15); c.text(.225, .20, '白汐真珠店', MI, .028, '#2a2010', 'mm', .2); _screws(c)
@plate('kashiwaba', .45, .30)
def _(c): c.metal('#a9894e', '#d8bd7e'); c.rect(.02, .02, .43, .28, line='#3a2c14', lw=.003); c.text(.225, .11, 'KASHIWABA', LB, .038, '#2a2010', 'mm', .1); c.text(.225, .17, 'BESPOKE TAILORS', LB, .018, '#2a2010', 'mm', .2); c.text(.225, .225, '御来店は御予約にて', MI, .022, '#2a2010', 'mm', .1); _screws(c)
@plate('building_a', .60, .24)
def _(c): c.metal('#6f7072', '#a9abad'); c.text(.30, .10, '第五銀杏ビルヂング', MIB, .050, '#1b1b1b', 'mm', .05); c.text(.30, .175, 'DAIGO GINNAN BUILDING', CG, .026, '#1b1b1b', 'mm', .12); _screws(c, '#4a4a4a')
@plate('building_b', .60, .24)
def _(c): c.metal('#2b2724', '#3d3733'); c.text(.30, .10, '千代紙ビル', ANT, .055, '#d9c08a', 'mm', .12); c.text(.30, .175, 'CHIYOGAMI BLDG.', CG, .026, '#d9c08a', 'mm', .15); _screws(c, '#8d7a50')
@plate('clinic', .50, .70, 360)
def _(c):
    c.grad('#fbfdfd', '#eef4f4'); c.rect(0, 0, .5, .13, '#0f6470'); c.text(.25, .065, '青磁内科クリニック', KGB, .038, '#ffffff'); c.text(.25, .19, '内科・循環器内科・健診', KG, .028, '#222222')
    for i, t in enumerate(['診療時間  月 火 水 木 金 土', '9:30–13:00  ●  ●  ●  ●  ●  ●', '15:00–18:30 ●  ●  休  ●  ●  休']): c.text(.25, .27+i*.055, t, KG, .023, '#222222'); c.line([(.04, .297+i*.055), (.46, .297+i*.055)], '#9ab', .002)
    c.text(.25, .47, '休診日  日曜・祝日', KG, .024, '#b02020'); c.rect(.10, .53, .40, .64, '#0f6470', r=.01); c.text(.25, .585, '7F  エレベーター', NS, .028, '#ffffff')
@plate('open', .36, .24)
def _(c): c.wood('#d9c39a', 'x', .05); c.text(.18, .10, '営業中', YS, .075, '#2a1a10', 'mm', .1); c.text(.18, .19, 'OPEN', CG, .035, '#2a1a10', 'mm', .3)
@plate('closed_race', .60, .84, 360)
def _(c):
    c.grad('#ffffff', '#f7f7f5'); c.rect(0, 0, .6, .16, '#c4161c'); c.text(.3, .08, '交通規制のお知らせ', NSB, .050, '#ffffff'); c.text(.3, .23, '銀座ストリートサーキット', NS, .038, '#111111'); c.text(.3, .285, 'GINZA STREET CIRCUIT', 'barlow-condensed-700', .040, '#c4161c')
    for i, t in enumerate(['開催に伴い、下記の区間は', '終日 車両通行止めとなります。', '中央通り・鍛冶橋通り・日比谷通り', '晴海通り・丸の内仲通り', '歩行者は迂回路をご利用ください。', 'ご迷惑をおかけいたします。']): c.text(.05, .37+i*.055, t, KG, .029, '#222222', 'lm')
    c.rect(.05, .71, .55, .80, '#f2c21b'); c.text(.3, .755, '迂回路 →  DETOUR', NSB, .036, '#111111')
@plate('hours', .30, .42)
def _(c): c.grad('#141414', '#0c0c0c'); c.text(.15, .09, 'ATELIER ORIEL', IT, .032, '#f0ece2', 'mm', .1); c.text(.15, .20, '11:00 – 20:00', JS, .030, '#f0ece2'); c.text(.15, .25, '水曜定休', KG, .022, '#b8b3a6'); c.text(.15, .34, '銀座四丁目店', MI, .022, '#b8b3a6')
@plate('smoke', .30, .42)
def _(c): c.grad('#ffffff', '#f5f5f5'); c.disc(.15, .15, .11, None, '#c4161c', .02); c.rect(.08, .14, .20, .165, '#333333'); c.line([(.075, .075), (.225, .225)], '#c4161c', .02); c.text(.15, .31, '路上禁煙地区', NSB, .036, '#c4161c'); c.text(.15, .365, 'NO SMOKING ON THE STREET', BC, .020, '#333333')
# ---- noren (cloth), menus, boards, windows
def noren(name, w, col, fn, n=4, h=.9):
    @item(S, 'noren_'+name, w, h, 240, 'noren', bg=col)
    def _(c):
        c.grain(.03, 'x'); c.grain(.03, 'y'); fn(c); a = c.arr(); x = np.linspace(0, n, c.W, dtype=np.float32) % 1; a = a*(1-.10*np.cos(2*np.pi*x*1.5+.6)*.6)[None, :, None]; c.put(a)
        for i in range(1, n): c.rect(w*i/n-.004, .16, w*i/n+.004, h, '#0c0a09')
noren('tenhomare', 2.4, '#21304f', lambda c: [c.text(2.4*(i+.5)/4, .52, t, YB, .40, '#f2ead8') for i, t in enumerate('天ほまれ')])
noren('sawase', 1.8, '#ece5d3', lambda c: [c.text(1.8*(i+.5)/3, .52, t, YB, .38, '#1b2a4a') for i, t in enumerate('さわ瀬')], 3)
noren('sarashina', 2.4, '#5a2a1c', lambda c: [c.text(2.4*(i+.5)/4, .52, t, YS, .40, '#f4e6c8') for i, t in enumerate('手打そば')])
noren('sayozuki', 1.8, '#4a2440', lambda c: [c.disc(.9, .50, .28, '#e8c46a'), c.disc(1.0, .43, .25, '#4a2440')], 3)
noren('sento', 1.8, '#1f5a86', lambda c: [c.text(1.8*(i+.5)/3, .52, t, YS, .40, '#ffffff') for i, t in enumerate('小料理')], 3)
def _menu(name, w, h, bg, fg, title, sub, rows, font, tf, frame='#3a2616', dens=440):
    @item(S, 'menu_'+name, w, h, dens, 'menu')
    def _(c):
        c.wood(frame, 'y', .10); c.rect(.035, .035, w-.035, h-.035, bg); c.text(w/2, .13, title, tf, .062, fg, 'mm', .05, w-.12); c.text(w/2, .195, sub, font, .026, fg, 'mm', .08, w-.12); c.line([(.08, .23), (w-.08, .23)], fg, .003); dy = (h-.30)/len(rows)
        for i, (a, b) in enumerate(rows): y = .265+dy*(i+.4); c.text(.07, y, a, font, min(.034, dy*.62), fg, 'lm', 0, w*.62); c.text(w-.07, y, b, font, min(.034, dy*.62), fg, 'rm')
_menu('suzuran', .60, .90, '#23332a', '#f3efe0', '本日の珈琲', 'COFFEE ROOM SUZURAN', [('ブレンド', '780'), ('深煎り 夜汽車', '880'), ('カフェ・オ・レ', '850'), ('ウインナ珈琲', '920'), ('チーズケーキ', '750'), ('ナポリタン', '1,280'), ('厚切りトースト', '680'), ('クリームソーダ', '950')], MAR, KD)
_menu('tenhomare', .60, .90, '#f4ecd8', '#1f1610', '御献立', '天ほまれ', [('昼 天丼', '2,400'), ('穴子天丼', '3,200'), ('天ぷら御膳', '4,800'), ('おまかせ 梅', '9,000'), ('おまかせ 松', '14,000'), ('かき揚げ茶漬', '1,900')], YS, YB)
_menu('coppelia', .60, .90, '#f7f3ea', '#1b2850', 'Menu del giorno', 'RISTORANTE COPPÉLIA', [('Antipasto misto', '2,200'), ('Tagliolini al tartufo', '4,600'), ('Risotto ai funghi', '3,100'), ('Branzino al forno', '4,900'), ('Tagliata di manzo', '6,800'), ('Tiramisù', '1,300')], CG, PF)
_menu('bar', .45, .70, '#0f0e0d', '#f0dcb0', 'BAR 燐寸', '7F  OPEN 18:00', [('Charge', '1,000'), ('Highball', '1,300'), ('Martini', '1,700'), ('季節のカクテル', '1,800')], CG, YS, '#1c1410')
@item(S, 'board_theatre', 1.8, 2.7, 260, 'poster')
def _(c):
    c.grad('#e9dcc0', '#d9c69c'); c.disc(1.15, .95, .62, '#c0341f'); c.poly([(0, 1.75), (.5, 1.42), (.9, 1.62), (1.4, 1.30), (1.8, 1.52), (1.8, 2.0), (0, 2.0)], '#2a3a4a'); c.poly([(0, 1.95), (.6, 1.72), (1.2, 1.90), (1.8, 1.70), (1.8, 2.1), (0, 2.1)], '#16222c'); c.vtext(.36, .18, '十一月公演', MIB, .13, '#1a1412', 1.12); c.vtext(1.45, .20, '雪待橋', YB, .42, '#14100e', 1.10); c.rect(0, 2.02, 1.8, 2.7, '#16222c'); c.text(.9, 2.20, '昼の部 十一時半  夜の部 十七時', MIB, .085, '#f0dfb4', 'mm', 0, 1.65); c.text(.9, 2.38, '一等席 一六、〇〇〇円  三階席 四、〇〇〇円', MI, .065, '#e6d8b8', 'mm', 0, 1.65); c.text(.9, 2.56, '銀宵座', YB, .16, '#ffd98a', 'mm', .3); c.grain(.01, 'x')
@item(S, 'board_playbill', 3.6, 1.8, 200, 'poster')
def _(c):
    q = ['#8a1f24', '#e8dcc0', '#1d3a52', '#d9a62b']
    for i in range(4): c.rect(i*.9, 0, (i+1)*.9, 1.8, q[i])
    for i, (t, f) in enumerate(zip(['雪待橋', '夕霧帖', '恋の飛石', '連獅子舞'], ['#ffe9c0', '#2a1a14', '#f3ead4', '#3a1a10'])): c.vtext(i*.9+.45, .16, t, YB, .34, f, 1.10, fit=1.5)
    for i in range(1, 4): c.rect(i*.9-.012, 0, i*.9+.012, 1.8, '#14100c')
@item(S, 'window_sale', 1.2, 1.7, 260, 'poster')
def _(c): c.grad('#b3141c', '#9c1018'); c.text(.6, .55, 'WINTER', BM, .26, '#ffffff', 'mm', .05); c.text(.6, .85, 'SALE', AF, .42, '#ffffff'); c.text(.6, 1.22, '11.28 FRI – 12.7 SUN', JS, .075, '#ffffff', 'mm', .08); c.text(.6, 1.42, '銀扇百貨店', MIB, .12, '#ffe3b8', 'mm', .15)
@item(S, 'floor_guide', 1.0, 1.9, 280, 'board')
def _(c):
    c.grad('#f4f1ea', '#e9e5da'); c.text(.5, .13, '銀扇百貨店 フロアガイド', MIB, .062, '#2a2018', 'mm', .04, .9)
    for i, (f, a, col) in enumerate([('8', 'レストラン・屋上庭園', '#b5542c'), ('7', '催事場・美術画廊', '#8a6a2c'), ('6', '呉服・和雑貨', '#7a2c5a'), ('5', '紳士服', '#2c4a7a'), ('4', '子供・玩具', '#d08a1c'), ('3', '婦人服', '#b03a5a'), ('2', '婦人靴・鞄', '#a0522c'), ('1', '化粧品・宝飾', '#c08a8a'), ('B1', '和洋菓子・惣菜', '#3a7a3a'), ('B2', '食品・酒', '#2c6a6a')]): y = .27+i*.155; c.rect(.06, y, .20, y+.125, col); c.text(.13, y+.063, f, 'barlow-condensed-700', .085, '#ffffff'); c.text(.25, y+.063, a, KG, .052, '#2a2018', 'lm')
@item(S, 'lantern_red', .60, .90, 300, 'lantern')
def _(c):
    c.grad('#d8301c', '#b82412'); a = c.arr(); y = np.linspace(0, 1, c.H, dtype=np.float32)[:, None, None]; c.put(a*(.90+.10*np.cos(2*np.pi*y*14))); c.vtext(.3, .15, '酒処', YB, .28, '#1a0c08', 1.08); c.rect(0, 0, .6, .06, '#15100e'); c.rect(0, .84, .6, .9, '#15100e')
@item(S, 'lantern_white', .60, .90, 300, 'lantern')
def _(c):
    c.grad('#fff6e2', '#f6e6c6'); a = c.arr(); y = np.linspace(0, 1, c.H, dtype=np.float32)[:, None, None]; c.put(a*(.93+.07*np.cos(2*np.pi*y*14))); c.vtext(.3, .14, '銀座', YB, .28, '#1a1410', 1.08); c.rect(0, 0, .6, .06, '#15100e'); c.rect(0, .84, .6, .9, '#15100e')
@item(S, 'flag_street', .55, 1.6, 260, 'flag')
def _(c): c.grad('#1a2f5c', '#152548'); c.text(.275, .20, 'GINZA', CZ, .115, '#f5e8c8', 'mm', .06); c.disc(.275, .52, .16, None, '#f5e8c8', .012); c.poly([(.275, .40), (.36, .60), (.19, .60)], '#f5e8c8'); c.vtext(.275, .80, '銀座中央通り', MIB, .105, '#f5e8c8', 1.10)
@item(S, 'awning_edge', 3.0, .25, 220, 'awning')
def _(c):
    for i in range(20): c.rect(i*.15, 0, (i+1)*.15, .25, '#7a1f24' if i % 2 else '#f0e6d2')
    c.rect(.9, .04, 2.1, .21, '#f0e6d2'); c.text(1.5, .125, 'PÂTISSERIE LUNELLE', PF, .075, '#7a1f24', 'mm', .05)
@item(S, 'awning_green', 3.0, .25, 220, 'awning')
def _(c): c.grad('#1f3d2c', '#183223'); c.text(1.5, .125, 'TSUYUKUSA  ·  FLEURS', PF, .09, '#efe8d0', 'mm', .08)
