"""Sheet `shopfit`: what belongs to the shops themselves - notices, drink crates, the ice menu, menu strips. All drawn here, names invented.  python3 signs_shopfit.py"""
from signs_goods import *
S = 'shopfit'; sheet.DENS[S] = 1.42
# ---- notices, crates, the ice stand ------------------------------------------
@item(S, 'notice_iroha', .60, .84, 520, 'poster')
def _(c):
    c.rect(0, 0, .60, .84, '#fbfaf4'); c.rect(0, 0, .60, .16, RED); c.text(.30, .082, '交通規制のお知らせ', NSB, .055, '#ffffff', fit=.54); c.text(.30, .225, 'いろは峠サーキット', NSB, .050, INK, fit=.52); c.text(.30, .280, 'IROHA MOUNTAIN CIRCUIT', OVB, .026, RED, fit=.50)
    [c.text(.05, .345+i*.052, t, NS, .029, INK, 'lm', fit=.50) for i, t in enumerate(('10月26日 5:00 – 18:00', '第一・第二いろは坂と湖畔の道は', '終日 車の通り抜けができません。', '歩く方は係員の案内に従って', 'ください。町の中は歩けます。', 'ご迷惑をおかけします。'))]; c.rect(.04, .70, .56, .80, YEL); c.text(.30, .751, 'う回路 → DETOUR', NSB, .042, INK, fit=.46)
    [c.rect(x, .008, x+.045, .022, '#d9d2a8') for x in (.02, .535)]
for k_, bg_, fg_, t_ in (('red', '#a02418', '#f6ead0', '山の清水'), ('yellow', '#c8962a', '#3a1a10', '峠サイダー')):
    @item(S, 'crate_'+k_, .54, .28, 420, 'front')
    def _(c, bg=bg_, fg=fg_, t=t_):
        d = mix(bg, '#000000', .42); l = mix(bg, '#ffffff', .22); c.rect(0, 0, .56, .30, bg); [c.rect(x, .0, x+.012, .28, d if i % 2 else l) for i, x in enumerate((0, .528))]
        for y in (.018, .226): c.rect(.02, y, .52, y+.036, d); [c.rect(.02+.0625*i, y, .032+.0625*i, y+.036, bg) for i in range(9)]
        c.rect(.19, .024, .35, .050, '#120c0a'); c.rect(.06, .080, .48, .200, mix(bg, '#000000', .1)); c.text(.27, .142, t, BO, .080, fg, fit=.39); c.rect(0, 0, .56, .006, l); c.rect(0, .272, .56, .30, d); c.noise(.03, .008, .10)
@item(S, 'crate_top', .54, .40, 360, 'front')
def _(c):
    c.rect(0, 0, .56, .42, '#1a1210')
    for i in range(6):
        for j in range(4): x, y = .055+.086*i, .06+.093*j; c.disc(x, y, .037, '#2c4636' if (i+j) % 5 else '#17110f'); (i+j) % 5 and [c.disc(x, y, .018, '#8a6a2a'), c.disc(x-.003, y-.004, .013, '#e0c070')]
    [c.rect(.093+.086*i, 0, .101+.086*i, .42, '#7a2c1c') for i in range(5)]; [c.rect(0, .101+.093*j, .56, .110+.093*j, '#7a2c1c') for j in range(3)]; c.rect(0, 0, .56, .02, '#a8442c'); c.rect(0, .38, .56, .42, '#a8442c'); c.rect(0, 0, .02, .42, '#a8442c'); c.rect(.52, 0, .56, .42, '#a8442c'); c.noise(.03, .008, .08)
def cone(c, x, y, h, col, cup=False):
    """soft ice: y = lower tip"""
    w = h*.21; c.poly([(x-w*.55, y-h*.42), (x+w*.55, y-h*.42), (x+w*.16, y), (x-w*.16, y)], '#d8a050'); [c.line([(x-w*.5+w*k*.25, y-h*.42), (x-w*.14+w*k*.07, y)], '#a8702c', h*.008) for k in range(5)]; c.rect(x-w*.68, y-h*.47, x+w*.68, y-h*.40, '#c88c3c')
    for i, (r, z) in enumerate(((1., .50), (.86, .62), (.66, .73), (.42, .83))): c.poly([(x+w*r*np.cos(a), y-h*z-h*.055*np.sin(a)-h*.02*np.cos(a)) for a in np.linspace(0, 2*np.pi, 24)], mix(col, '#7a5030', .18)); c.poly([(x-w*.06+w*r*.92*np.cos(a), y-h*z-h*.012-h*.047*np.sin(a)-h*.02*np.cos(a)) for a in np.linspace(0, 2*np.pi, 24)], col)
    c.poly([(x-w*.24, y-h*.85), (x+w*.22, y-h*.85), (x+w*.06, y-h*.99)], col)
ICE = (('バニラ', '#fbf3dc', '350'), ('抹茶', '#a8bc6a', '380'), ('とちおとめ', '#f0a0a8', '400'), ('山ぶどう', '#a078b0', '400'), ('さつまいも', '#c8a0c0', '420'))
@item(S, 'menu_ice', 1.50, .62, 330, 'poster')
def _(c):
    c.rect(0, 0, 1.52, .64, '#f6efdc'); c.rect(0, 0, 1.52, .11, '#24466a'); c.text(.75, .056, '高原ソフトクリーム', KD, .070, '#fff6e0', 'mm', .08, fit=1.3)
    for i, (n, k, p) in enumerate(ICE): x = .16+.295*i; c.disc(x, .30, .125, mix(k, '#ffffff', .55)); cone(c, x, .43, .28, k); c.text(x, .487, n, ZM, .040, INK, fit=.27); c.text(x, .560, p+'円', PO, .048, RED)
@item(S, 'ice_flag', .42, .90, 300, 'poster')
def _(c): c.rect(0, 0, .43, .92, '#7fb4cc'); [c.disc(.42*x, .90*y, r, '#a8cfdf') for x, y, r in ((.2, .12, .10), (.8, .3, .13), (.15, .75, .12), (.9, .85, .1))]; cone(c, .21, .72, .62, '#fbf3dc'); c.text(.21, .815, '濃厚', PO, .085, '#24466a', fit=.36)
@item(S, 'tanzaku', 1.90, .52, 330, 'poster')
def _(c):
    c.rect(0, 0, 1.92, .54, '#b89a6c'); [c.rect(0, y, 1.92, y+.003, '#9a7c50') for y in (.17, .35)]
    for i, (n, p) in enumerate((('もりそば', '七百円'), ('かけそば', '七百円'), ('ゆばそば', '千百円'), ('山菜そば', '九百円'), ('天ざる', '千四百円'), ('きのこ汁', '四百円'), ('そばがき', '六百円'), ('岩魚塩焼', '八百円'), ('にぎり飯', '二百円'), ('甘酒', '三百円'))): x = .10+.189*i; c.rect(x-.066, .022+.006*(i % 3), x+.066, .498+.004*(i % 2), '#f3e8cc'); c.disc(x, .036+.006*(i % 3), .005, '#8a2a20'); c.vtext(x, .060, n, BO, .062, INK, 1.03, 't', fit=.27); c.vtext(x, .358, p, BO, .036, RED, 1.03, 't', fit=.125)
if __name__ == '__main__': build(S, 2048, 1024, '#4a3a2c', None, 88)
