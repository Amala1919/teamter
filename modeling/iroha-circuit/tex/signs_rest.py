"""Sheet `rest`: signs of the tea house, the car parks and the lake shore, notices of the forest. All names invented.  python3 signs_rest.py"""
from signs_iroha import *
S = 'rest'; sheet.DENS[S] = 1.88
sheet.WEAR.update(nobori=.05, fascia=.06, board=.10, wood=.14)
@item(S, 'fascia_yonjuhachi', 6.0, .80, 150, 'fascia')
def _(c): planks(c, 3, '#3b2417'); cut(c, lambda m: (m.text(2.75, .40, '峠茶屋 四十八', BO, .50, '#ffffff', 'mm', .10), m.text(5.15, .40, 'TŌGE-CHAYA', 'cinzel-600', .13, '#ffffff', 'mm', .2))); leaf(c, .55, .40, .25, VERM, 8)
@item(S, 'fascia_mizunara', 5.0, .70, 150, 'fascia')
def _(c): c.rect(0, 0, 5, .7, '#223a34'); c.text(1.95, .35, '湖畔の宿 水楢', MIB, .36, '#efe6cf', 'mm', .10); c.text(4.05, .36, 'MIZUNARA', 'cinzel-600', .17, '#cdb67a', 'mm', .2); c.rect(.03, .03, 4.97, .67, None, '#cdb67a', .010)
@item(S, 'fascia_omiyage', 4.0, .60, 150, 'fascia')
def _(c): c.rect(0, 0, 4, .6, '#8e2018'); c.text(2.0, .30, 'おみやげ 山の店 こだま', 'kaisei-decol-700', .30, '#fff3d6', 'mm', .04, fit=3.7)
@item(S, 'fascia_boat', 3.6, .60, 150, 'fascia')
def _(c): c.rect(0, 0, 3.6, .6, '#f3f1ea'); c.rect(0, .50, 3.6, .6, '#1c5f94'); c.text(1.95, .26, 'ボートのりば', 'zen-maru-gothic-700', .33, '#1c4f7c', 'mm', .06); c.poly([(.25, .34), (.70, .34), (.60, .43), (.33, .43)], '#1c5f94'); c.poly([(.47, .08), (.47, .31), (.29, .31)], '#c9402a'); c.poly([(.50, .13), (.50, .31), (.64, .31)], '#1c5f94')
def _nobori(k, jp, bg, ink, font=MIB, sub=''):
    @item(S, 'nobori_'+k, .60, 1.80, 190, 'nobori')
    def _(c):
        c.rect(0, 0, .6, 1.8, bg); n = len(jp); c.vtext(.30, .14, jp, font, min(.40, 1.36/n/1.08), ink, 1.08, 't', fit=1.34); sub and c.text(.30, 1.66, sub, NS, .062, ink, 'mm', .05, fit=.5); y = np.linspace(0, 1, c.H)[:, None, None]; x = np.linspace(0, 1, c.W)[None, :, None]; c.put(c.arr()*(1-.10*np.clip(np.sin(x*5+y*4), 0, 1)))
_nobori('dango', '炭火だんご', '#c9341c', '#fff6df', 'potta-one-400'); _nobori('soba', '手打ちそば', '#1f2f4a', '#f6efdc', BO); _nobori('yuba', '生ゆば', '#f3e7c4', '#4a2a16', MIB, '日光名物'); _nobori('amazake', '甘酒', '#7a1f2a', '#ffe9c8', BO, 'あたたかい'); _nobori('oden', 'おでん', '#e8a21c', '#4a1a10', 'potta-one-400'); _nobori('coffee', '珈琲', '#33241c', '#e9d3a4', 'kaisei-decol-700', '挽きたて'); _nobori('momiji', '紅葉まつり', '#d9581c', '#fff3cf', BO); _nobori('kaji', '山火事注意', '#d81f1a', '#ffffff', NSB, '火の用心')
@item(S, 'noren_chaya', 2.4, .80, 170, 'noren')
def _(c):
    c.rect(0, 0, 2.4, .8, '#2b3f63'); [c.text(.3+.6*i, .42, t, BO, .40, '#f2ecdc') for i, t in enumerate('峠の茶屋')]; [c.rect(.6*i-.005, .16, .6*i+.005, .8, '#0c1220') for i in (1, 2, 3)]; c.rect(0, 0, 2.4, .05, '#1c2a45')
@item(S, 'notice_bear', .90, .90, 220, 'board')
def _(c):
    c.rect(0, 0, .9, .9, YEL); c.rect(.02, .02, .88, .88, None, INK, .014); c.disc(.45, .335, .145, INK); c.disc(.335, .215, .055, INK); c.disc(.565, .215, .055, INK); c.disc(.45, .385, .062, YEL); c.disc(.45, .362, .024, INK); c.disc(.395, .305, .015, YEL); c.disc(.505, .305, .015, YEL); c.text(.45, .60, '熊出没注意', NSB, .145, RED, fit=.80); c.text(.45, .76, 'Bears in this area', OV, .072, INK, fit=.76)
@item(S, 'notice_litter', .60, .80, 220, 'board')
def _(c): c.rect(0, 0, .6, .8, '#f2efe2'); c.rect(0, 0, .6, .15, GREEN); c.text(.30, .076, '国立公園', NSB, .080, WHITE, 'mm', .1); c.text(.30, .30, 'ごみは', NSB, .115, INK); c.text(.30, .44, '持ち帰り', NSB, .125, INK, fit=.52); c.text(.30, .58, 'ましょう', NSB, .115, INK, fit=.52); c.text(.30, .72, 'Take your litter home', OV, .043, GREEN, fit=.52)
@item(S, 'notice_chain', 1.20, .60, 180, 'board')
def _(c): c.rect(0, 0, 1.2, .6, '#0b4ea2'); c.rect(.016, .016, 1.184, .584, None, WHITE, .010); c.text(.60, .22, 'チェーン着脱場', NSB, .145, WHITE, fit=1.05); c.text(.60, .43, '← 100 m', OVB, .15, WHITE)
@item(S, 'notice_winter', 1.20, .60, 180, 'board')
def _(c): c.rect(0, 0, 1.2, .6, WHITE); c.rect(0, 0, 1.2, .13, '#0b4ea2'); c.text(.60, .066, '道路管理者からのお知らせ', NSB, .070, WHITE); c.text(.60, .275, '12月1日 – 3月31日', NSB, .105, INK, fit=1.05); c.text(.60, .45, '冬用タイヤ必携', NSB, .135, RED, fit=1.05)
@item(S, 'park_p', .60, .60, 220, 'board')
def _(c): c.rect(0, 0, .6, .6, WHITE); c.rect(.012, .012, .588, .588, '#0b4ea2'); c.text(.30, .31, 'P', OVB, .50, WHITE)
@item(S, 'park_board', 1.60, .90, 150, 'board')
def _(c): planks(c, 4, '#432819'); cut(c, lambda m: (m.text(.80, .27, '駐車場', MIB, .26, '#ffffff', 'mm', .14), m.line([(.2, .46), (1.4, .46)], '#ffffff', .008), m.text(.80, .60, '普通車 42 台   大型 6 台', NS, .085, '#ffffff'), m.text(.80, .76, '決勝当日は関係車両のみ', NS, .072, '#ffffff')))
@item(S, 'toilet', .60, .60, 220, 'board')
def _(c):
    c.rect(0, 0, .6, .6, '#432819'); 
    for x, col, sk in ((.19, '#f5f1e4', 0), (.41, '#f5f1e4', 1)):
        c.disc(x, .13, .042, col)
        if sk: c.poly([(x-.030, .19), (x+.030, .19), (x+.085, .37), (x-.085, .37)], col); [c.line([(x+q, .36), (x+q, .47)], col, .026) for q in (-.024, .024)]
        else: c.rect(x-.052, .19, x+.052, .335, col, r=.018); [c.line([(x+q, .32), (x+q, .47)], col, .036) for q in (-.028, .028)]
    c.line([(.30, .10), (.30, .47)], '#f5f1e4', .006); c.text(.30, .535, 'お手洗', NS, .070, '#f5f1e4', 'mm', .1)
@item(S, 'view_board', 1.60, .60, 170, 'board')
def _(c): planks(c, 3, '#432819'); cut(c, lambda m: (m.text(.62, .30, '展望台', MIB, .25, '#ffffff', 'mm', .1), m.text(1.32, .22, '→ 80 m', OVB, .13, '#ffffff'), m.text(1.32, .41, 'VIEW POINT', 'cinzel-600', .058, '#ffffff', 'mm', .1)))
@item(S, 'bus_stop', .45, 1.40, 200, 'board')
def _(c):
    c.rect(0, 0, .45, 1.4, WHITE); c.disc(.225, .21, .185, '#1f6b46'); c.text(.225, .21, 'バス', NSB, .125, WHITE); c.rect(0, .43, .45, .60, '#1f6b46'); c.text(.225, .515, '明智平', NSB, .105, WHITE, 'mm', .05); r = np.random.default_rng(2); [(c.text(.07, .68+.052*i, str(7+i), OVB, .034, INK), [c.text(.15+.075*j, .68+.052*i, f'{q:02d}', OV, .030, '#333333') for j, q in enumerate(sorted(r.choice(60, r.integers(2, 5), replace=False)))]) for i in range(11)]; c.rect(.03, 1.26, .42, 1.37, '#f4e6a0'); c.text(.225, 1.315, '本日 全便運休', NSB, .042, RED, fit=.36)
@item(S, 'menu_board', .60, .90, 230, 'menu')
def _(c):
    c.wood('#2b2a26', 'y', .06); c.rect(.03, .03, .57, .87, '#24302a'); c.text(.30, .10, '本日のおすすめ', 'zen-maru-gothic-700', .060, '#f4efe0'); c.line([(.07, .15), (.53, .15)], '#d9c98a', .004)
    for i, (a, b) in enumerate((('湯波そば', '980'), ('きのこ汁', '520'), ('だんご 三本', '450'), ('舞茸天ぷら', '760'), ('甘酒', '380'), ('珈琲', '420'))): c.text(.08, .215+i*.098, a, 'zen-maru-gothic-700', .050, '#f4efe0', 'lm'); c.text(.52, .215+i*.098, b, 'zen-maru-gothic-700', .048, '#f3cf7a', 'rm')
    leaf(c, .30, .81, .035, '#e0742c')
@item(S, 'lantern_chaya', .60, .90, 170, 'lantern')
def _(c): c.grad('#d8402a', '#a02216'); [c.line([(0, y), (.6, y)], '#7e170f', .004) for y in np.arange(.08, .9, .045)]; c.vtext(.30, .14, '四十八', BO, .20, '#1a0f0a', 1.05, 't', fit=.64); c.rect(0, 0, .6, .06, '#15100d'); c.rect(0, .84, .6, .9, '#15100d')
@item(S, 'park_gate', 3.0, .60, 150, 'board')
def _(c): planks(c, 3, '#3d2618'); cut(c, lambda m: (m.text(1.5, .24, '日光国立公園', MIB, .26, '#ffffff', 'mm', .16, fit=2.7), m.text(1.5, .47, 'NIKKO NATIONAL PARK', 'cinzel-600', .085, '#ffffff', 'mm', .2)))
if __name__ == '__main__': build(S, 2048, 2048, '#2a2624', None, 88)
