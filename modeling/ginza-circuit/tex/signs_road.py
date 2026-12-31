"""Sheet `road`: Japanese traffic signs, direction boards, street names, signal lenses, covers. Real place names, own drawings."""
from sheet import *
S = 'road'; NS, NSB, OV, OVB, MI = 'noto-sans-jp-700', 'noto-sans-jp-900', 'overpass-700', 'overpass-800', 'shippori-mincho-b1-700'
BLUE, RED, WHITE, GREEN = '#0b4ea2', '#c8141e', '#fbfbf8', '#0a7a4a'
def disc_sign(name, r=.30, dens=440, **k): return item(S, name, 2*r, 2*r, dens, 'traffic', 'disc', **k)
def _ban(c, bg=WHITE):
    r = c.w/2; c.rect(0, 0, c.w, c.h, RED); c.disc(r, r, r, WHITE); c.disc(r, r, r*.975, RED); c.disc(r, r, r*.78, bg); return r
def _speed(v):
    @disc_sign(f'speed_{v}')
    def _(c): r = _ban(c); c.text(r, r*1.01, str(v), OVB, r*1.02, '#12327e', 'mm', -.02)
for _v in (30, 40, 50): _speed(_v)
@disc_sign('no_parking')
def _(c): r = _ban(c, BLUE); c.line([(r-.56*r, r-.56*r), (r+.56*r, r+.56*r)], RED, r*.19)
@disc_sign('no_stopping')
def _(c): r = _ban(c, BLUE); q = .56*r; c.line([(r-q, r-q), (r+q, r+q)], RED, r*.19); c.line([(r-q, r+q), (r+q, r-q)], RED, r*.19)
@disc_sign('no_entry')
def _(c): r = c.w/2; c.rect(0, 0, c.w, c.h, RED); c.disc(r, r, r, WHITE); c.disc(r, r, r*.96, RED); c.rect(r*.33, r*.79, r*1.67, r*1.21, WHITE)
@disc_sign('no_vehicles')
def _(c): r = _ban(c); c.line([(r-.5*r, r-.5*r), (r+.5*r, r+.5*r)], RED, r*.17)
@disc_sign('no_uturn')
def _(c):
    r = _ban(c); c.arc(r*.93, r*.82, r*.36, 180, 360, '#12327e', r*.17); c.line([(r*1.205, r*.80), (r*1.205, r*1.5)], '#12327e', r*.17); c.line([(r*.655, r*.80), (r*.655, r*1.08)], '#12327e', r*.17); c.poly([(r*.42, r*1.04), (r*.89, r*1.04), (r*.655, r*1.42)], '#12327e'); c.line([(r-.54*r, r-.54*r), (r+.54*r, r+.54*r)], RED, r*.13)
def _arrow(c, x, y, L, w, ang, col):
    a = np.radians(ang); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); P = np.array([(0, -L/2), (w*1.55, -L/2+w*2.1), (w*.5, -L/2+w*1.75), (w*.5, L/2), (-w*.5, L/2), (-w*.5, -L/2+w*1.75), (-w*1.55, -L/2+w*2.1)])@R.T+[x, y]; c.poly([tuple(p) for p in P], col)
@disc_sign('only_straight')
def _(c): r = c.w/2; c.rect(0, 0, c.w, c.h, BLUE); c.disc(r, r, r, WHITE); c.disc(r, r, r*.965, BLUE); _arrow(c, r, r, r*1.35, r*.24, 0, WHITE)
@disc_sign('only_left')
def _(c): r = c.w/2; c.rect(0, 0, c.w, c.h, BLUE); c.disc(r, r, r, WHITE); c.disc(r, r, r*.965, BLUE); _arrow(c, r, r, r*1.35, r*.24, -90, WHITE)
@item(S, 'one_way_left', .80, .27, 420, 'traffic')
def _(c): c.rect(0, 0, .8, .27, WHITE); c.rect(.008, .008, .792, .262, BLUE); c.poly([(.06, .135), (.24, .04), (.24, .095), (.74, .095), (.74, .175), (.24, .175), (.24, .23)], WHITE)
@item(S, 'one_way_right', .80, .27, 420, 'traffic')
def _(c): c.rect(0, 0, .8, .27, WHITE); c.rect(.008, .008, .792, .262, BLUE); c.poly([(.74, .135), (.56, .04), (.56, .095), (.06, .095), (.06, .175), (.56, .175), (.56, .23)], WHITE)
@item(S, 'crossing', .60, .60, 440, 'traffic')
def _(c):
    c.rect(0, 0, .6, .6, WHITE); c.rect(.01, .01, .59, .59, BLUE); c.poly([(.30, .06), (.54, .50), (.06, .50)], WHITE); c.disc(.305, .205, .028, '#101418'); c.line([(.30, .245), (.295, .34)], '#101418', .045); c.line([(.295, .34), (.255, .445)], '#101418', .026); c.line([(.297, .34), (.345, .39), (.36, .45)], '#101418', .026); c.line([(.30, .255), (.35, .30), (.385, .30)], '#101418', .02); c.line([(.30, .255), (.25, .30), (.235, .345)], '#101418', .02)
    for i in range(5): c.rect(.135+i*.072, .465, .135+i*.072+.040, .492, '#101418')
@item(S, 'stop', .80, .70, 400, 'traffic', 'tri_down', poly=[[0, 1], [1, 1], [.5, 0]])
def _(c): c.rect(0, 0, .8, .7, RED); c.poly([(.022, .012), (.778, .012), (.4, .676)], WHITE); c.poly([(.042, .024), (.758, .024), (.4, .652)], RED); c.text(.4, .195, '止まれ', NSB, .132, WHITE, 'mm', .02)
@item(S, 'slow', .80, .70, 400, 'traffic', 'tri_down', poly=[[0, 1], [1, 1], [.5, 0]])
def _(c): c.rect(0, 0, .8, .7, RED); c.poly([(.10, .058), (.70, .058), (.4, .586)], WHITE); c.text(.4, .20, '徐行', NSB, .16, '#12327e', 'mm', .02)
@item(S, 'warn_curve', .60, .60, 440, 'traffic', 'diamond', poly=[[.5, 0], [1, .5], [.5, 1], [0, .5]])
def _(c): c.rect(0, 0, .6, .6, '#f5b81c'); c.poly([(.3, .018), (.582, .3), (.3, .582), (.018, .3)], '#15130f'); c.poly([(.3, .034), (.566, .3), (.3, .566), (.034, .3)], '#f5b81c'); c.line([(.33, .42), (.33, .33), (.26, .24)], '#15130f', .042); c.poly([(.20, .165), (.315, .205), (.225, .295)], '#15130f')
@item(S, 'sub_time', .50, .18, 480, 'traffic')
def _(c): c.rect(0, 0, .5, .18, '#20303c'); c.rect(.006, .006, .494, .174, WHITE); c.text(.25, .09, '8–20', OVB, .13, '#12327e')
@item(S, 'sub_race', .60, .30, 440, 'traffic')
def _(c): c.rect(0, 0, .6, .3, '#20303c'); c.rect(.006, .006, .594, .294, WHITE); c.text(.3, .095, '競技開催中', NSB, .085, RED); c.text(.3, .21, '車両通行止', NSB, .085, '#101418')
def _shield(c, x, y, s, n):
    c.poly([(x-.5*s, y-.34*s), (x-.33*s, y-.46*s), (x, y-.5*s), (x+.33*s, y-.46*s), (x+.5*s, y-.34*s), (x+.36*s, y+.18*s), (x, y+.52*s), (x-.36*s, y+.18*s)], WHITE); k = .92; c.poly([(x+(a-x)*k, y+(b-y)*k) for a, b in [(x-.5*s, y-.34*s), (x-.33*s, y-.46*s), (x, y-.5*s), (x+.33*s, y-.46*s), (x+.5*s, y-.34*s), (x+.36*s, y+.18*s), (x, y+.52*s), (x-.36*s, y+.18*s)]], '#0b4ea2'); c.text(x, y-.30*s, '国道', NS, .13*s, WHITE); c.text(x, y+.01*s, str(n), OVB, .40*s, WHITE)
def _hexa(c, x, y, s, n): P = [(x+.5*s*np.cos(a), y+.46*s*np.sin(a)) for a in np.radians(np.arange(6)*60)]; c.poly(P, WHITE); c.poly([(x+(a-x)*.9, y+(b-y)*.9) for a, b in P], '#0b4ea2'); c.text(x, y-.19*s, '都道', NS, .13*s, WHITE); c.text(x, y+.09*s, str(n), OVB, .30*s, WHITE)
def _board(name, w, h, fn, dens=190):
    @item(S, name, w, h, dens, 'direction')
    def _(c): c.rect(0, 0, w, h, WHITE, r=.0); c.rect(.03, .03, w-.03, h-.03, BLUE, r=.06); fn(c)
def _cross(c, x, y, up, left, right, down=.55, lw=.17):
    c.line([(x, y+down), (x, y-up)], WHITE, lw)
    if left: c.line([(x, y), (x-left, y)], WHITE, lw)
    if right: c.line([(x, y), (x+right, y)], WHITE, lw)
    for s, L in ((-1, left), (1, right)):
        if L: c.poly([(x+s*(L+.24), y), (x+s*(L-.02), y-.21), (x+s*(L-.02), y+.21)], WHITE)
    if up: c.poly([(x, y-up-.24), (x-.21, y-up+.02), (x+.21, y-up+.02)], WHITE)
def _dest(c, x, y, jp, en, s=.27, a='mm'): c.text(x, y, jp, NS, s, WHITE, a, .04); c.text(x, y+s*.95, en, OV, s*.48, WHITE, a)
_board('dir_chuo', 3.4, 2.6, lambda c: (_cross(c, 1.70, 1.62, .60, .40, .40, .72), _dest(c, 1.70, .27, '日本橋', 'Nihonbashi', .30), _dest(c, .56, 1.36, '東京駅', 'Tokyo Sta.'), _dest(c, 2.86, 1.36, '築地', 'Tsukiji'), _shield(c, 2.62, .45, .46, 15), c.text(.62, 2.28, '銀座通り', NS, .15, WHITE), c.text(.62, 2.44, 'Ginza-dori Ave.', OV, .08, WHITE)))
_board('dir_harumi', 3.4, 2.6, lambda c: (_cross(c, 1.70, 1.62, .60, .40, .40, .72), _dest(c, 1.70, .27, '築地', 'Tsukiji', .30), _dest(c, .56, 1.36, '日本橋', 'Nihonbashi'), _dest(c, 2.86, 1.36, '新橋', 'Shimbashi'), _hexa(c, 2.66, .45, .48, 304), c.text(.62, 2.28, '晴海通り', NS, .15, WHITE), c.text(.62, 2.44, 'Harumi-dori Ave.', OV, .08, WHITE)))
_board('dir_hibiya', 3.4, 2.6, lambda c: (_cross(c, 1.70, 1.62, .60, .40, .40, .72), _dest(c, 1.70, .27, '新橋', 'Shimbashi', .30), _dest(c, .56, 1.36, '銀座', 'Ginza'), _dest(c, 2.86, 1.36, '霞が関', 'Kasumigaseki'), _shield(c, 2.62, .45, .46, 1), c.text(.62, 2.28, '日比谷通り', NS, .15, WHITE), c.text(.62, 2.44, 'Hibiya-dori Ave.', OV, .08, WHITE)))
_board('dir_kajibashi', 3.4, 2.6, lambda c: (_cross(c, 1.70, 1.62, .60, .40, .40, .72), _dest(c, 1.70, .27, '日比谷', 'Hibiya', .30), _dest(c, .56, 1.36, '有楽町', 'Yurakucho'), _dest(c, 2.86, 1.36, '東京駅', 'Tokyo Sta.'), _hexa(c, 2.66, .45, .48, 406), c.text(.62, 2.28, '鍛冶橋通り', NS, .15, WHITE), c.text(.66, 2.44, 'Kajibashi-dori Ave.', OV, .08, WHITE)))
_board('dir_wide', 4.4, 1.3, lambda c: (_arrow(c, .42, .66, .85, .15, 0, WHITE), _dest(c, 1.45, .46, '日本橋', 'Nihonbashi', .33), _shield(c, 2.30, .62, .52, 15), _arrow(c, 3.02, .66, .56, .12, 90, WHITE), _dest(c, 3.78, .46, '築地', 'Tsukiji', .33)), 200)
@item(S, 'dir_expressway', 3.0, 1.3, 200, 'direction')
def _(c): c.rect(0, 0, 3, 1.3, WHITE); c.rect(.03, .03, 2.97, 1.27, GREEN, r=.06); c.text(1.82, .38, '高速道路 入口', NS, .27, WHITE); c.text(1.82, .69, 'EXPRESSWAY ENTRANCE', OV, .125, WHITE); c.text(1.82, .99, '左折 200m', NS, .18, '#ffe04a'); _arrow(c, .47, .66, .62, .13, -90, WHITE)
def _name(key, jp, en, w=1.5, h=.36):
    @item(S, 'name_'+key, w, h, 330, 'streetname')
    def _(c): c.rect(0, 0, w, h, WHITE); c.rect(.010, .010, w-.010, h-.010, BLUE, r=.02); c.text(w/2, h*.38, jp, NS, h*.42, WHITE, 'mm', .08, w-.12); c.text(w/2, h*.77, en, OV, h*.22, WHITE, 'mm', .02, w-.12)
for _a in [('ginza4', '銀座四丁目', 'Ginza 4-chome'), ('sukiyabashi', '数寄屋橋', 'Sukiyabashi'), ('yurakucho', '有楽町', 'Yurakucho'), ('kyobashi', '京橋', 'Kyobashi'), ('kajibashi', '鍛冶橋', 'Kajibashi'), ('hibiya', '日比谷', 'Hibiya'), ('chuo', '中央通り', 'Chuo-dori Ave.'), ('harumi', '晴海通り', 'Harumi-dori Ave.'), ('nakadori', '丸の内仲通り', 'Marunouchi Naka-dori Ave.'), ('ginza1', '銀座一丁目', 'Ginza 1-chome')]: _name(*_a)
@item(S, 'block_ginza', .22, .90, 420, 'streetname')
def _(c): c.rect(0, 0, .22, .9, WHITE); c.rect(.006, .006, .214, .894, '#1b5fae'); c.vtext(.11, .05, '中央区銀座', NS, .082, WHITE, 1.12); c.vtext(.11, .54, '四丁目', NS, .066, WHITE, 1.1); c.text(.11, .82, '5', OVB, .10, WHITE)
@item(S, 'block_yurakucho', .22, .90, 420, 'streetname')
def _(c): c.rect(0, 0, .22, .9, WHITE); c.rect(.006, .006, .214, .894, '#1b5fae'); c.vtext(.11, .05, '千代田区', NS, .072, WHITE, 1.12); c.vtext(.11, .40, '有楽町二丁目', NS, .058, WHITE, 1.08); c.text(.11, .83, '7', OVB, .09, WHITE)
# ---- signal faces: LED dots behind a clear lens
def _led(c, col, dim, mask=None, n=21, off='#0a0a0b'):
    r = c.w/2; c.rect(0, 0, c.w, c.h, off); a = c.arr(); y, x = np.mgrid[0:c.H, 0:c.W]/c.k; p = c.w/n; row = np.floor(y/(p*.866)); xx = ((x+(row % 2)*p/2) % p)-p/2; yy = (y % (p*.866))-p*.433; d = np.hypot(xx, yy); dot = np.clip((p*.36-d)/(p*.12), 0, 1); gl = np.exp(-(d/(p*.55))**2); inside = (np.hypot(x-r, y-c.h/2) < r*.95).astype(float) if mask is None else mask(x, y); C1 = np.array(hx(col))/255; q = a+inside[..., None]*(gl[..., None]*C1*.55+dot[..., None]*(C1*.92+.05)*dim); c.put(np.clip(q, 0, 1))
for _n, _c in (('red', '#ff1a0c'), ('yellow', '#ff9c08'), ('green', '#08f0b0')):
    def _mk(n, col):
        @item(S, 'signal_'+n, .30, .30, 640, 'signal', 'disc', bg='#0a0a0b')
        def _(c): _led(c, col, .9)
    _mk(_n, _c)
@item(S, 'signal_off', .30, .30, 420, 'signal', 'disc', bg='#0a0a0b')
def _(c): _led(c, '#2a2c2e', .12)
def _man(walk):
    def m(x, y):
        k = np.zeros_like(x); u, v = x/.25, y/.25; k += np.hypot(u-.5, v-.17) < .075
        def seg(a, b, w):
            p = np.stack([u, v], -1); a, b = np.array(a), np.array(b); t = np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1); return np.hypot(*(np.moveaxis(p-a-t[..., None]*(b-a), -1, 0))) < w
        if walk: S_ = [((.50, .32), (.48, .56), .075), ((.48, .56), (.36, .86), .045), ((.49, .56), (.62, .70), .045), ((.62, .70), (.66, .88), .04), ((.50, .30), (.33, .42), .035), ((.33, .42), (.27, .55), .03), ((.50, .30), (.64, .44), .035), ((.64, .44), (.75, .46), .03)]
        else: S_ = [((.50, .33), (.50, .56), .095), ((.455, .56), (.455, .88), .042), ((.545, .56), (.545, .88), .042), ((.385, .31), (.375, .58), .03), ((.615, .31), (.625, .58), .03)]
        for s in S_: k += seg(*s)
        return np.clip(k, 0, 1)
    return m
@item(S, 'ped_red', .25, .25, 640, 'signal', bg='#0a0a0b')
def _(c): _led(c, '#ff2412', .9, _man(False), 34)
@item(S, 'ped_green', .25, .25, 640, 'signal', bg='#0a0a0b')
def _(c): _led(c, '#12e8b4', .9, _man(True), 34)
@item(S, 'ped_button', .16, .26, 640, 'plate')
def _(c): c.rect(0, 0, .16, .26, '#f2c21b'); c.text(.08, .035, '歩行者用', NSB, .024, '#15130f'); c.text(.08, .068, '押ボタン', NSB, .026, '#15130f'); c.disc(.08, .145, .040, '#2a2a2a'); c.disc(.08, .145, .030, '#c8141e'); c.rect(.02, .205, .14, .245, '#1a0a08'); c.text(.08, .225, 'おまちください', NS, .015, '#ff5a3a')
# ---- ground covers (metal, seen from above)
def _cover(name, fn, dia=.60):
    @item(S, name, dia, dia, 560, 'cover', 'disc', bg='#4c4b49')
    def _(c):
        r = dia/2; y, x = np.mgrid[0:c.H, 0:c.W].astype(np.float32)/c.k; x -= r; y -= r; q = np.hypot(x, y); a = np.arctan2(y, x); h = fn(x/r, y/r, q/r, a); h = np.where(q > r*.93, .9, h); h = np.where(np.abs(q-r*.90) < r*.02, 0, h)
        for s in (-1, 1): h = np.where((np.abs(x-s*r*.62) < .022) & (np.abs(y) < .010), -.6, h)
        n = np.asarray(Image.fromarray(c.rng.normal(0, 1, (c.H//5, c.W//5)).astype(np.float32)).resize((c.W, c.H), Image.BICUBIC)); g = np.asarray(Image.fromarray(h.astype(np.float32)).filter(ImageFilter.GaussianBlur(1.6*SS))) if False else h
        v = .10+.26*np.clip(g, 0, 1)+.018*n; col = np.stack([v*1.03, v*.99, v*.95], -1)*1.25; ru = np.clip(n*.4-.1, 0, 1)[..., None]*(1-np.clip(g, 0, 1))[..., None]*.35; c.put(col*(1-ru)+np.array([.30, .20, .13])*ru)
def _fans(x, y, q, a):
    p = .30; j = np.floor(y/(p/2)); best = np.zeros_like(x)
    for k in range(3): cy = (j+1+k)*p/2; cx = np.round((x-((j+1+k) % 2)*p/2)/p)*p+((j+1+k) % 2)*p/2; d = np.hypot(x-cx, y-cy)/(p*.56); best = np.where((best == 0) & (d < 1), np.where(np.abs((d*4) % 1-.5) < .27, 1, .02), best) if k else np.where(d < 1, np.where(np.abs((d*4) % 1-.5) < .27, 1, .02), 0)
    return np.where(q < .9, best, 0)
_cover('manhole_fans', _fans)
def _willow(x, y, q, a): s = np.cos(a*24)*.5+.5; ring = (np.abs((q*7) % 1-.5) < .30); return np.where(q < .26, (np.cos(a*6)*.10+.15 > q), np.where(q < .30, 1, np.where(ring & (s > .18), 1, 0))).astype(np.float32)
_cover('manhole_rays', _willow)
def _studs(x, y, q, a): p = .115; u = (x+(np.floor(y/p) % 2)*p/2) % p-p/2; v = y % p-p/2; return (np.maximum(np.abs(u), np.abs(v)) < p*.30).astype(np.float32)
_cover('manhole_studs', _studs)
@item(S, 'cover_hydrant', .60, .45, 480, 'cover')
def _(c): c.rect(0, 0, .6, .45, '#d9a91c'); c.rect(.02, .02, .58, .43, '#4a4844'); c.rect(.05, .05, .55, .40, line='#d9a91c', lw=.012); c.text(.3, .18, '消火栓', NSB, .12, '#e8c23a'); c.text(.3, .31, 'HYDRANT', OVB, .06, '#e8c23a'); c.noise(.012, .012, .10); c.noise(.08, .08, .06)
@item(S, 'plate_hydrant', .60, .60, 420, 'traffic', 'disc')
def _(c): r = .3; c.rect(0, 0, .6, .6, RED); c.disc(r, r, r, WHITE); c.disc(r, r, r*.94, RED); c.vtext(r, .10, '消火栓', NSB, .125, WHITE, 1.05)
@item(S, 'plate_shelter', .60, .90, 340, 'plate')
def _(c): c.rect(0, 0, .6, .9, WHITE); c.rect(.01, .01, .59, .60, '#0a8a4e'); c.text(.3, .17, '一時滞在施設', NSB, .080, WHITE); c.disc(.24, .32, .035, WHITE); c.line([(.25, .36), (.30, .44)], WHITE, .05); c.line([(.30, .44), (.24, .54)], WHITE, .03); c.line([(.30, .44), (.38, .52)], WHITE, .03); _arrow(c, .47, .42, .16, .035, 90, WHITE); c.text(.3, .69, '災害時 ご案内', NS, .055, '#101418'); c.text(.3, .79, 'Temporary Shelter', OV, .045, '#101418')
@item(S, 'bus_stop', .50, 1.80, 330, 'board')
def _(c):
    c.rect(0, 0, .5, 1.8, '#f4f4f0'); c.disc(.25, .25, .21, '#d9661c'); c.disc(.25, .25, .17, WHITE); c.rect(.15, .16, .35, .32, '#d9661c', r=.02); c.rect(.165, .18, .335, .25, WHITE); c.disc(.19, .33, .02, '#d9661c'); c.disc(.31, .33, .02, '#d9661c'); c.text(.25, .53, '銀座四丁目', NSB, .072, '#101418'); c.text(.25, .60, 'Ginza 4-chome', OV, .036, '#101418'); c.rect(.04, .67, .46, .80, '#1f7a4a'); c.text(.25, .735, '都心循環 01', NSB, .058, WHITE)
    for i in range(14): c.text(.07, .85+i*.052, f'{7+i}', OVB, .030, '#1f7a4a'); c.text(.28, .85+i*.052, ' '.join(f'{(k*13+i*7) % 60:02d}' for k in range(5)) if False else ' '.join(f'{m:02d}' for m in sorted({(k*13+i*7) % 60 for k in range(5)})), OV, .026, '#101418'); c.line([(.04, .876+i*.052), (.46, .876+i*.052)], '#b9bdb9', .0015)
    c.text(.25, 1.66, '本日 競技開催のため運休', NSB, .032, RED); c.text(.25, 1.72, 'SUSPENDED — RACE WEEKEND', OV, .022, RED)
@item(S, 'metro_entrance', 1.60, .60, 330, 'board')
def _(c):
    c.rect(0, 0, 1.6, .6, '#17324e'); c.rect(.0, .50, 1.6, .6, '#e8a21c'); c.disc(.28, .25, .19, WHITE); c.poly([(.17, .16), (.39, .16), (.39, .20), (.22, .20), (.22, .24), (.34, .24), (.34, .28), (.22, .28), (.22, .34), (.17, .34)], '#17324e') if False else None
    for i in range(4): c.rect(.16+i*.055, .33-i*.045, .42, .37-i*.045, '#17324e')
    c.text(1.02, .17, '地下鉄 銀座駅', NS, .125, WHITE); c.text(1.02, .33, 'Subway  Ginza Station', OV, .062, WHITE); c.text(1.02, .425, '出入口 A8', NS, .060, '#ffd75a'); c.text(.28, .55, 'SUBWAY', OVB, .05, '#17324e')
@item(S, 'metro_exit', .60, .60, 360, 'board')
def _(c): c.rect(0, 0, .6, .6, '#e8a21c'); c.text(.3, .24, 'A8', OVB, .30, '#17324e'); c.text(.3, .48, '出口 Exit', NS, .085, '#17324e')
@item(S, 'taxi', .50, .90, 330, 'plate')
def _(c): c.rect(0, 0, .5, .9, BLUE); c.text(.25, .16, 'タクシー', NSB, .095, WHITE); c.text(.25, .27, 'のりば', NSB, .095, WHITE); c.rect(.09, .47, .41, .60, WHITE, r=.03); c.poly([(.14, .48), (.19, .37), (.32, .37), (.37, .48)], WHITE); c.disc(.16, .61, .04, WHITE); c.disc(.34, .61, .04, WHITE); c.text(.25, .77, 'TAXI', OVB, .13, WHITE)
@item(S, 'cone_board', .90, .60, 330, 'plate')
def _(c): c.rect(0, 0, .9, .6, '#f5f5f2'); c.rect(0, 0, .9, .15, '#e2571c'); c.text(.45, .075, 'お願い', NSB, .085, WHITE); c.text(.45, .27, '関係者以外', NSB, .115, '#101418'); c.text(.45, .43, '立入禁止', NSB, .135, RED); c.text(.45, .54, 'AUTHORIZED PERSONNEL ONLY', 'barlow-condensed-700', .045, '#101418')
@item(S, 'pole_wrap', .40, .60, 330, 'plate')
def _(c):
    c.rect(0, 0, .4, .6, '#f2c21b')
    for i in range(-3, 8): c.poly([(0, i*.15), (.4, i*.15-.2), (.4, i*.15-.125), (0, i*.15+.075)], '#15130f')
@item(S, 'chevron_left', 1.0, .5, 300, 'plate')
def _(c):
    c.rect(0, 0, 1, .5, '#15130f')
    for i in range(3): x = .08+i*.31; c.poly([(x, .25), (x+.16, .03), (x+.29, .03), (x+.13, .25), (x+.29, .47), (x+.16, .47)], '#f2c21b')
@item(S, 'chevron_right', 1.0, .5, 300, 'plate')
def _(c):
    c.rect(0, 0, 1, .5, '#15130f')
    for i in range(3): x = .92-i*.31; c.poly([(x, .25), (x-.16, .03), (x-.29, .03), (x-.13, .25), (x-.29, .47), (x-.16, .47)], '#f2c21b')
