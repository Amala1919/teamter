"""Ground floors: shop fronts, entrances, lobbies, canopies, signs over the pavement, small fittings"""
import numpy as np
from kit import *
# brands: sheet item -> (kind of shop, rooms that suit it)
BRAND = dict(noctuelle=('lux', 'dresses'), oriel=('lux', 'dresses', 'bags'), kanade=('lux', 'pianos'), harukawa=('lux', 'bags'), shirashio=('lux', 'jeweller'), kashiwaba=('lux', 'tailor'), minori=('lux', 'dresses'), kizamiya=('lux', 'watches'), fujigae=('lux', 'kimono'), yohaku=('lux', 'gallery'), hariya=('lux', 'watches', 'jeweller'),
    machikado24=('street', 'stationery'), ginsaji=('street', 'stationery'), ankodo=('street', 'watches'), karakoro=('street', 'shoes'), yonaga=('street', 'books'), sumigami=('street', 'stationery'), tsuyukusa=('street', 'flowers'), sayozuki=('street', 'patisserie'),
    suzuran=('cafe', 'coffee'), lunelle=('cafe', 'patisserie'), sawase=('cafe', 'tatami', 'restaurant'), sarashina=('cafe', 'tatami', 'restaurant'), tenhomare=('cafe', 'restaurant', 'tatami'), nishikigi=('cafe', 'restaurant'), coppelia=('cafe', 'restaurant', 'bar'), gisen=('store', 'depart'), ginshoza=('theatre', 'lobby'))
def brand(k, kind):
    """a brand for a shop of this kind, the one used farthest away"""
    n = ['fascia_'+b for b, v in BRAND.items() if v[0] == kind]; it = k.pick('shop', n) if SIGNS else None
    return (it, BRAND[it[2][7:]][1:], it[2][7:]) if it else (None, (), '')
WARM, COOL, NEUT = (1, .74, .46), (.86, .94, 1), (1, .88, .7)
def pane(k, a, b, c, e, w, R, op):
    """pane a..b x c..e of the room R = (name, tint) that fills the opening op = (A, B, C, E)"""
    A, B, C, E = op; f = lambda u, v: ((u-A)/(B-A), (v-C)/(E-C)); k.G.append((((a, c, w), (b, c, w), (b, e, w), (a, e, w)), [f(a, c), f(b, c), f(b, e), f(a, e)], R[0], R[1], (B-A, E-C), k.r.normal(0, .002, 2)))
def door(k, a, b, h, w, fr, R, op, n=None, pull='chrome', solid=None):
    """glass door leaves with rails, handles, threshold"""
    n = n or (2 if b-a > 1.35 else 1); x = np.linspace(a, b, n+1); k.box(a, 0, w-.12, b, .025, w+.1, 'galv')
    for u in x: k.face(max(a, u-.02), .02, min(b, u+.02), h, w-.004, 'rubber')      # behind the joints
    for i in range(n):
        c, d = x[i]+.008, x[i+1]-.008; k.frame(c, d, .03, h, w, fr, .055, .045); k.box(c+.055, .085, w, d-.055, .2, w+.04, fr, 'wuUv')
        if solid: k.face(c+.05, .2, d-.05, h-.05, w+.015, solid)
        else: pane(k, c, d, .03, h, w+.012, R, op)
        s_ = 1 if (i == 0 and n == 2) or (n == 1) else -1; u = d-.11 if s_ > 0 else c+.11; k.cyl(u, w+.1, .014, .75, 1.75 if pull != 'brass' else 1.35, pull, 6)
        for v in (.82, 1.25 if pull == 'brass' else 1.68): k.rod((u, v, w+.04), (u, v, w+.1), .009, pull, 5)
        k.box(c+.02, h-.11, w+.045, c+.32, h-.055, w+.09, 'galv', 'w')       # closer
def slab_canopy(k, a, b, v, pr, P, th=.22, lit=1.4, lamps=0, w0=0.):
    """flat canopy with lit soffit, metal edge and drip"""
    k.box(a, v, w0, b, v+th, w0+pr, P, 'wv'); k.face_down(a+.0, b-.0, v, w0, w0+pr, P)
    if lit: n = max(1, int((b-a)/1.6)); x = np.linspace(a+.12, b-.12, n+1); [k.face_down(p+.04, q-.04, v-.007, w0+pr*.45, w0+pr*.45+.16, 'lamp', lit*4) for p, q in zip(x, x[1:])]
    for u in np.linspace(a, b, lamps+2)[1:-1]: k.lamp(u, v-.008, w0+pr*.72, .05, 28)
    k.box(a, v-.03, w0+pr-.025, b, v+.0, w0+pr, P, ''); k.box(a, v+th, w0+pr-.06, b, v+th+.035, w0+pr+.015, 'galv', 'w')
def face_down(k, a, b, v, w0, w1, P, glow=0.): k.q((a, v, w0), (b, v, w0), (b, v, w1), (a, v, w1), P, glow)
Kit.face_down = face_down
def awning(k, a, b, v, pr, P, drop=.55, val=.22, w0=0.):
    """folding fabric awning with valance and arms"""
    n = max(1, int(round((b-a)/.9))); x = np.linspace(a, b, n+1)
    for i in range(n):
        p, q = x[i], x[i+1]; sag = .0; k.q((p, v-drop, w0+pr), (q, v-drop, w0+pr), (q, v, w0+.05), (p, v, w0+.05), P); k.q((p, v-.012, w0+.05), (q, v-.012, w0+.05), (q, v-drop-.012, w0+pr), (p, v-drop-.012, w0+pr), P, .12)
        k.q((p+.004, v-drop-val, w0+pr+.012), (q-.004, v-drop-val, w0+pr+.012), (q, v-drop, w0+pr), (p, v-drop, w0+pr), P); k.q((q-.004, v-drop-val, w0+pr+.006), (p+.004, v-drop-val, w0+pr+.006), (p, v-drop, w0+pr-.006), (q, v-drop, w0+pr-.006), P)
    for u in (a+.03, b-.03): k.rod((u, v-drop+.0, w0+pr-.03), (u, v-drop-.25, w0+.02), .012, 'fgrey', 5)
    k.box(a, v-.02, w0, b, v+.1, w0+.12, 'fgrey', 'w'); k.rod((a, v-drop, w0+pr), (b, v-drop, w0+pr), .018, 'fgrey', 6)
def shutter(k, a, b, h, w, P='corr'):
    """closed roller shutter with guides, bottom bar, lock"""
    n = int(h/.09)
    k.face(a, .06, b, h, w, P); k.box(a, .0, w, b, .07, w+.05, 'galv', 'w'); [k.box(u-.035, 0, w, u+.035, h, w+.07, 'galv', 'w') for u in (a+.035, b-.035)]; k.box((a+b)/2-.06, .5, w, (a+b)/2+.06, .56, w+.02, 'galv', 'w'); k.box(a, h-.3, w, b, h, w+.22, 'fgrey', 'w')
def plates(k, u0, v0, w, n, wd=.34, ht=.2, face='W'):
    """a stack of small tenant plates in a metal frame"""
    k.box(u0-.03, v0-.03, w, u0+wd+.03, v0+n*(ht+.015)+.03, w+.025, 'fgrey', 'w')
    for i in range(n): v = v0+i*(ht+.015); k.sign((u0, v, w+.032), (u0+wd, v, w+.032), (u0+wd, v+ht, w+.032), (u0, v+ht, w+.032), k.pick('shop', ('plate_building',), wd/ht), float(k.r.choice([.2, .9, 1.3])))
def intercom(k, u, w, v=1.25): k.box(u-.06, v, w, u+.06, v+.24, w+.025, 'galv', 'w'); k.box(u-.035, v+.13, w+.025, u+.035, v+.2, w+.03, 'pblack', 'w'); k.box(u-.03, v+.03, w+.025, u+.03, v+.09, w+.031, 'fgrey', 'w')
def siamese(k, u, w=0., v=.55):
    """fire brigade inlet: plate and two caps"""
    k.box(u-.2, v, w, u+.2, v+.34, w+.02, 'chrome', 'w')
    for x in (-.09, .09): k.rod((u+x, v+.16, w+.02), (u+x, v+.14, w+.1), .045, 'brass', 8); k.box(u+x-.04, v+.1, w+.1, u+x+.04, v+.18, w+.105, 'brass', 'w')
    k.box(u-.12, v+.38, w, u+.12, v+.46, w+.012, 'fred', 'w')
def vent(k, u, v, w=0., a=.35, b=.3, P='fgrey'):
    k.box(u-a/2, v-b/2, w, u+a/2, v+b/2, w+.05, P, 'w'); [k.q((u-a/2+.03, v-b/2+.03+i*.05, w+.075), (u+a/2-.03, v-b/2+.03+i*.05, w+.075), (u+a/2-.03, v-b/2+.075+i*.05, w+.054), (u-a/2+.03, v-b/2+.075+i*.05, w+.054), P) for i in range(int((b-.06)/.05))]
def pipe(k, u, v0, v1, w=.09, r=.05, P='galv'):
    k.cyl(u, w, r, v0, v1, P, 7); [k.box(u-r-.015, v, w-r-.06, u+r+.015, v+.035, w+r+.012, P, 'w') for v in np.arange(v0+1., v1, 2.4)]
def hood_lamp(k, u, v, w=0., P='fblack', glow=22):
    """small wall lamp that shines down"""
    k.box(u-.045, v, w, u+.045, v+.2, w+.1, P, 'wv'); k.lamp(u, v+.004, w+.052, .036, glow); k.face_down(u-.045, u+.045, v, w, w+.1, P)
def blade(k, u, v0, v1, wd=.85, w0=.18, th=.24, it='blade', glow=3.2, P='fgrey', kinds=None):
    """sign sticking out over the pavement, lit on both faces"""
    a, b = u-th/2, u+th/2; i = k.pick('shop', kinds or ('blade',), wd/(v1-v0)); e = .035
    if i: v1 = v0+(wd-2*e)*i[1]['h']/i[1]['w']+2*e
    k.box(a, v0, w0, b, v1, w0+wd, P, 'uU')
    for x, s_ in ((a, -1), (b, 1)):
        p = [(x, v0, w0), (x, v0, w0+wd), (x, v1, w0+wd), (x, v1, w0)]; p = p if s_ < 0 else [p[1], p[0], p[3], p[2]]; k.q(*p, P); y = x+s_*.008; q = [(y, v0+e, w0+e), (y, v0+e, w0+wd-e), (y, v1-e, w0+wd-e), (y, v1-e, w0+e)]; k.sign(*(q if s_ < 0 else [q[1], q[0], q[3], q[2]]), i, glow)
    for v in (v0+.12*(v1-v0), v1-.12*(v1-v0)): k.box(u-.04, v-.04, -.02, u+.04, v+.04, w0, 'galv', 'wW')
    return v1
def fascia(k, a, b, v0, v1, w=.0, dp=.1, glow=3., P='fblack', kinds=('fascia',), it=None, tight=False):
    """sign box or panel on the wall; the sign keeps its own proportions, the rest is plain"""
    it = it or k.pick('shop', kinds, (b-a)/(v1-v0)); h = v1-v0-.06; wd = b-a-.06
    if it: r = it[1]['w']/it[1]['h']; wd, h = min(wd, h*r), min(h, wd/r)
    if tight: a, b = (a+b)/2-wd/2-.03, (a+b)/2+wd/2+.03; v0, v1 = (v0+v1)/2-h/2-.03, (v0+v1)/2+h/2+.03
    k.box(a, v0, w, b, v1, w+dp, P, 'w')
    c, v = (a+b)/2, (v0+v1)/2; k.sign((c-wd/2, v-h/2, w+dp+.008), (c+wd/2, v-h/2, w+dp+.008), (c+wd/2, v+h/2, w+dp+.008), (c-wd/2, v+h/2, w+dp+.008), it, glow)
def poster(k, a, b, v0, v1, w=.0, glow=2.4, P='fgrey', dp=.12, kinds=('poster', 'billboard', 'ad')):
    k.box(a, v0, w, b, v1, w+dp, P, 'w'); e = .06; x = w+dp+.008; it = k.pick('ads', kinds, (b-a)/(v1-v0)); glow = glow if it and it[1]['kind'] == 'led' else min(glow, 2.1); k.sign((a+e, v0+e, x), (b-e, v0+e, x), (b-e, v1-e, x), (a+e, v1-e, x), it, glow)
def shop(k, a, b, h, o, kind='lux'):
    """one shop unit a..b, storey height h"""
    r = k.r; W = b-a; wp = o.get('base', o['wall']); fr = o.get('sfr') or {'lux': ['bronze', 'fblack', 'brass', 'metal'], 'street': ['fgrey', 'fblack', 'fwhite'], 'cafe': ['fgreen', 'fnavy', 'wood', 'fbrown']}.get(kind, ['fgrey']*3)[r.integers(3)]
    pr = min(.5, W*.07) if kind != 'street' else .22; A, B = a+pr, b-pr; hw = min(h-.75, {'lux': r.uniform(3.3, 3.9), 'street': r.uniform(2.75, 3.1), 'cafe': r.uniform(2.7, 3.0)}.get(kind, 3.)); d = {'lux': .35, 'street': .18, 'cafe': .22}.get(kind, .3)
    k.wall(a, b, k.lo, h, 0, [(A, B, 0, hw)], wp); k.reveal(A, B, 0, hw, 0, d+.002, wp, 'b'); k.q((A, 0, 0), (B, 0, 0), (B, 0, -1.3), (A, 0, -1.3), 'pave')
    if kind == 'shutter':
        shutter(k, A, B, hw, -d); fascia(k, A, B, hw+.12, min(h-.1, hw+.75), dp=.12, glow=.0, P='fgrey'); return
    dw = 1.9 if W > 4.6 else 1.0; pos = r.choice([.5, .5, .2, .8]) if W > 6 else r.choice([.15, .85]); dc = np.clip(A+(B-A)*pos, A+dw/2+.06, B-dw/2-.06); D0, D1 = dc-dw/2, dc+dw/2; dh = 2.35 if kind != 'lux' else min(hw-.12, r.choice([2.5, 2.7, 3.1])); rec = r.choice([.0, .55, .8]) if kind == 'lux' else r.choice([0, 0, .4])
    BR = o['brand'] if o.get('brand') else brand(k, 'store' if o.get('store') else kind); RM = list(o.get('rm') or BR[1]) or rooms('shop'); x = -d; R = (r.choice(RM if RM[0] in ROOMS else rooms('shop')), tuple(np.round(np.array([(1, 1, 1), (1.05, .96, .84), (.94, 1, 1.04)][r.integers(3)])*r.uniform(.68, 1.02), 2))); rz = {'lux': r.choice([.12, .3, .45]), 'street': .12, 'cafe': .6}.get(kind, .2); op = (A, B, 0, hw); rp = {'lux': o.get('plinth', 'black'), 'street': 'dark', 'cafe': 'wood'}.get(kind, 'black')
    if (B-A) > 9.5: ops = [(A, (A+B)/2, 0, hw), ((A+B)/2, B, 0, hw)]
    else: ops = [op]
    k.box(A, 0, x-.02, D0, rz, x+.09, rp, 'wu' if D0-A > .3 else 'w'); k.box(D1, 0, x-.02, B, rz, x+.09, rp, 'wU')
    for p, q in ((A, D0), (D1, B)):         # show windows
        if q-p < .15: k.box(p, 0, x, q, hw, x+.09, fr, 'wvV'); continue
        n = max(1, int(round((q-p)/r.uniform(1.7, 2.6)))); U = np.linspace(p, q, n+1); k.frame(p, q, rz, hw, x, fr, .05, .09)
        for u in U[1:-1]: k.bar_v(u, rz, hw, x, .045, .08, fr)
        if kind == 'cafe': k.bar_h(hw-.55, p, q, x, .04, .07, fr); [k.bar_v(u, hw-.55, hw, x, .03, .05, fr) for u in np.linspace(p, q, 2*n+1)[1::2]]
        cut = sorted({p, q, *[o_[0] for o_ in ops if p < o_[0] < q]})
        for y0, y1 in zip(cut, cut[1:]):
            for u0, u1 in zip(U, U[1:]):
                l, m = max(u0, y0), min(u1, y1)
                if m-l > .05: o_ = [z for z in ops if z[0] <= (l+m)/2 <= z[1]][0]; pane(k, l, m, rz, hw, x+.006, (R[0], R[1]), o_)
    (D0-A >= .15) and k.box(D0-.05, rz, x, D0, hw, x+.09, fr, 'wWvVu'); (B-D1 >= .15) and k.box(D1, rz, x, D1+.05, hw, x+.09, fr, 'wWvVU')      # the show window frames stand in front of the door frame
    y = x-rec                               # door, set back or not
    o_ = [z for z in ops if z[0] <= dc <= z[1]][0]; door(k, D0, D1, dh, y, fr, R, o_, pull='brass' if fr in ('brass', 'bronze', 'fgreen', 'fnavy', 'wood') else 'chrome')
    if hw-dh > .1: k.frame(D0, D1, dh, hw, y, fr, .05, .08); k.face_down(D0, D1, dh, y+.04, y+.08, fr); pane(k, D0, D1, dh, hw, y+.006, R, o_)
    if rec:
        k.q((D0, 0, x+.05), (D0, 0, y), (D0, hw, y), (D0, hw, x+.05), wp if kind == 'lux' else fr); k.q((D1, 0, y), (D1, 0, x+.05), (D1, hw, x+.05), (D1, hw, y), wp if kind == 'lux' else fr); k.face_down(D0, D1, hw-.004, y, x+.05, 'fwhite'); k.lamp(dc, hw-.012, (x+y)/2, .06, 30); k.box(D0, 0, y+.12, D1, .012, x+.02, 'rubber', 'wv')
    if kind == 'lux' and r.random() < .7:   # metal surround of the opening
        k.frame(A-.12, B+.12, -.12, hw+.12, 0., fr, .12, .07, out=True) if r.random() < .5 else k.box(A-.1, hw, 0, B+.1, hw+.1, .1, fr, 'w')
    # above the opening
    ca = o.get('canopy') or r.choice({'lux': ['slab', 'none', 'none', 'thin'], 'street': ['slab', 'none', 'awn'], 'cafe': ['awn', 'awn', 'none']}.get(kind, ['none'])); f0, f1 = hw+.18, min(h-.12, hw+{'lux': .85, 'street': .95, 'cafe': .75}.get(kind, .8))
    if f1-f0 > .25:
        if o.get('nosign'): pass
        elif kind == 'street': fascia(k, a+.08, b-.08, f0-.08, f1, dp=.16, glow=round(r.uniform(3, 5), 1), P=fr, it=BR[0])
        else: w_ = min(B-A, (f1-f0)*r.uniform(3.5, 6)); fascia(k, (A+B)/2-w_/2, (A+B)/2+w_/2, f0, f1, dp=.06, glow=round(r.uniform(2, 4), 1), P=fr, it=BR[0], tight=True)
    if ca == 'slab': slab_canopy(k, A-.05, B+.05, hw+.02, r.uniform(.7, 1.1), fr, .14, lit=1.2, lamps=max(1, int((B-A)/1.5)))
    elif ca == 'thin': slab_canopy(k, D0-.5, D1+.5, dh+.35 if hw-dh > .5 else hw+.02, .9, fr, .08, lit=0, lamps=2)
    elif ca == 'awn':
        P = o.get('aw') or r.choice(['awred', 'awnavy', 'awcream', 'awgreen', 'awblack']); n = 1 if kind == 'street' else max(1, int((B-A)/2.6)); U = np.linspace(A, B, n+1); [awning(k, p+.05, q-.05, hw+.1, .85, P, .5) for p, q in zip(U, U[1:])]
    else: [k.lamp(u, hw-.006, -d*.5, .04, 26) for u in np.linspace(A, B, max(2, int((B-A)/1.3))+1)[1:-1]]
    if kind == 'lux' and pr > .3 and r.random() < .6: [hood_lamp(k, u, 2.25) for u in (a+pr/2, b-pr/2)]
    if W > 3 and r.random() < .5 and not o.get('nosign'): blade(k, (b-.12) if r.random() < .5 else a+.12, 2.75 if h < 4 else 3.5, 3.4 if h < 4 else 4.15, .6, .12, .12, kinds=('plate_kashiwaba', 'plate_shirashio', 'plate_open', 'lantern', 'menu_bar', 'plate_parking'), glow=round(r.uniform(1.5, 3), 1))
    # things at the door
    if kind == 'cafe' or BR[2] in ('sayozuki', 'fujigae'):
        if BR[2] in ('sawase', 'sarashina', 'tenhomare', 'sayozuki') or (BR[2] == 'nishikigi' and items('shop', 'noren_sento')):
            it = k.pick('shop', ('noren_'+BR[2].replace('nishikigi', 'sento'),)); w_ = min(D1-D0+.3, 2.2); h_ = w_*it[1]['h']/it[1]['w'] if it else .8; z = y+.13; k.rod((dc-w_/2-.06, dh-.02, z), (dc+w_/2+.06, dh-.02, z), .016, 'wood', 6); k.sign((dc-w_/2, dh-.04-h_, z+.05), (dc+w_/2, dh-.04-h_, z+.05), (dc+w_/2, dh-.03, z+.004), (dc-w_/2, dh-.03, z+.004), it, .25); k.q((dc+w_/2, dh-.04-h_, z+.044), (dc-w_/2, dh-.04-h_, z+.044), (dc-w_/2, dh-.03, z-.002), (dc+w_/2, dh-.03, z-.002), 'awcream', .2)
        u = a+pr/2 if D0-A > .4 else b-pr/2; it = k.pick('shop', ('menu',)); w_ = min(.42, max(.24, pr*.8)); k.box(u-w_/2-.03, 1.12, 0, u+w_/2+.03, 1.18+w_*1.5, .05, 'wood', 'w'); k.sign((u-w_/2, 1.15, .056), (u+w_/2, 1.15, .056), (u+w_/2, 1.15+w_*1.5, .056), (u-w_/2, 1.15+w_*1.5, .056), it, 1.2); hood_lamp(k, u, 1.3+w_*1.5, 0, 'fblack', 16)
    elif pr > .24: u = b-pr/2; w_ = min(.34, pr*.75); it = k.pick('shop', ('plate_hours', 'plate_open', 'plate_shirashio', 'plate_kashiwaba')); h_ = w_*(it[1]['h']/it[1]['w'] if it else .7); k.box(u-w_/2-.012, 1.4-.012, 0, u+w_/2+.012, 1.4+h_+.012, .018, 'brass', 'w'); k.sign((u-w_/2, 1.4, .025), (u+w_/2, 1.4, .025), (u+w_/2, 1.4+h_, .025), (u-w_/2, 1.4+h_, .025), it, .3)
    if kind == 'street' and r.random() < .5 and D0-A > 1.6: it = k.pick('shop', ('window_sale', 'board_theatre')); u = A+.45; k.sign((u, rz+.75, x+.03), (u+.85, rz+.75, x+.03), (u+.85, rz+.75+1.2, x+.03), (u, rz+.75+1.2, x+.03), it, .5)
    k.light((a+b)/2, hw*.75, .5, NEUT if R[1][2] > .9 else WARM, round(20+9*W), .5, 'shop')
def entrance(k, a, b, h, o, lobby=False):
    """way in to the upper floors: niche with letter boxes, tenants' plates, intercom, glass door"""
    r = k.r; wp = o.get('base', o['wall']); W = b-a; pr = max(.18, (W-2.1)/2) if not lobby else .3; A, B = a+pr, b-pr; hw = min(h-.6, 2.9); d = 1.5; P = r.choice(['dark', 'warm', 'galv', 'wood', 'tdark']) if not lobby else 'dark'
    k.wall(a, b, k.lo, h, 0, [(A, B, 0, hw)], wp); k.reveal(A, B, 0, hw, 0, d, P, 'bt'); k.q((A, .02, 0), (B, .02, 0), (B, .02, -d), (A, .02, -d), 'pave'); k.box(A, k.lo, -.02, B, .02, .012, 'pave', 'w'); k.face_down(A, B, hw, -d, 0, 'fwhite'); k.face_down(A+.25, B-.25, hw-.008, -d*.62, -d*.45, 'lamp', 9.)
    R = (r.choice(rooms('lobby')), (1., 1., 1.)); door(k, A+.05, B-.05, 2.25, -d, 'galv', R, (A, B, 0, hw)); k.box(A, 0, -d-.01, A+.058, 2.3, -d+.05, 'galv', 'wuvV'); k.box(B-.058, 0, -d-.01, B, 2.3, -d+.05, 'galv', 'wUvV'); k.frame(A, B, 2.25, hw, -d, 'galv'); pane(k, A, B, 2.25, hw, -d+.004, R, (A, B, 0, hw))
    for i in range(3):                       # letter boxes on the left cheek
        for j in range(4): z0, v0 = -1.15+i*.32, .85+j*.16; k.box(A, v0, z0, A+.02, v0+.14, z0+.3, 'galv', 'u'); k.box(A+.02, v0+.1, z0+.05, A+.024, v0+.115, z0+.25, 'pblack', 'u')
    intercom(k, B+min(.12, pr*.5), 0)
    n = int(np.clip((k.H-h)/3.6, 2, 9))
    it = k.pick('shop', ('tenant',))
    if pr >= .16 and it: h_ = 1.45; w_ = h_*it[1]['w']/it[1]['h']; u = A-pr/2; w_ = min(w_, pr*.9); h_ = w_*it[1]['h']/it[1]['w']; k.box(u-w_/2-.02, 1.1, 0, u+w_/2+.02, 1.14+h_, .05, 'fgrey', 'w'); k.sign((u-w_/2, 1.12, .057), (u+w_/2, 1.12, .057), (u+w_/2, 1.12+h_, .057), (u-w_/2, 1.12+h_, .057), it, 1.6)
    fascia(k, A, B, hw+.12, hw+.42, dp=.04, glow=1.2, P='fgrey', kinds=('plate_building',), tight=True)
def lobby(k, a, b, h, o):
    """tall office lobby behind stone piers"""
    r = k.r; wp = o.get('base', o['wall']); n = max(1, int(round((b-a)/o.get('bay', 6.4)))); X = np.linspace(a, b, n+1); pw = o.get('pier', .9); hw = h-o.get('head', .8); d = o.get('dep', .7); ent = {n//2} | ({1, n-2} if n > 7 else set()); ops = [(X[i]+pw/2, X[i+1]-pw/2, 0, hw) for i in range(n)]
    k.wall(a, b, k.lo, h, 0, ops, wp); fr = o.get('sfr', 'fblack'); kinds = o.get('gk', ['lobby', 'lobby', 'shop_big', 'cafe'])
    for i, (A, B, _, _) in enumerate(ops):
        k.reveal(A, B, 0, hw, 0, d, wp, 'b'); k.q((A, .0, 0), (B, .0, 0), (B, .0, -d), (A, .0, -d), 'pave'); x = -d; e = i in ent; m = max(2, int(round((B-A)/1.5))); U = np.linspace(A, B, m+1); R = (r.choice(rooms('lobby' if e else r.choice(kinds))), tuple(np.round(np.array((1, .97, .9))*r.uniform(.9, 1.2), 2)))
        op = (A, B, 0, hw); k.frame(A, B, 0 if e else .15, hw, x, fr, .06, .1); k.bar_h(2.7, A, B, x, .06, .09, fr)
        for u in U[1:-1]: k.bar_v(u, 0 if not e else 2.7, hw, x, .05, .1, fr)
        if not e: k.box(A, 0, x-.02, B, .15, x+.1, 'black', 'wuU')
        if e:
            c = (A+B)/2; w2 = min(1.0, (B-A)/2-.1); door(k, c-w2, c+w2, 2.65, x, fr, R, op); pane(k, A, c-w2, 0, 2.7, x+.004, R, op); pane(k, c+w2, B, 0, 2.7, x+.004, R, op); k.bar_v(c-w2-.03, 0, 2.7, x, .06, .1, fr); k.bar_v(c+w2+.03, 0, 2.7, x, .06, .1, fr); slab_canopy(k, A-.2, B+.2, 3.3, 1.8, fr, .2, lit=1.2, lamps=4); plates(k, A-pw*.75, 1.3, 0, 2, .4, .25); k.box(c-w2, .0, x+.15, c+w2, .014, -.05, 'rubber', 'wv')
            k.light(c, 3.1, .9, NEUT, 90, .6, 'canopy', True, 130)
        for u0, u1 in zip(U, U[1:]): pane(k, u0, u1, 2.7, hw, x+.004, R, op); (None if e else pane(k, u0, u1, .15, 2.7, x+.004, R, op))
        for u in U[:-1]: k.lamp(u+(U[1]-U[0])/2, hw-.008, -d*.45, .05, 26)
    for i in range(n+1): u0, u1 = max(a, X[i]-pw/2-.02), min(b, X[i]+pw/2+.02); k.box(u0, k.lo, 0, u1, .45, .035, 'black' if wp != 'black' else 'rough', 'w')
    k.light((a+b)/2, 3.5, .6, NEUT, 60+4*(b-a), 1., 'shop')
def blank(k, a, b, h, o):
    """service side: closed wall with steel door, louvred openings, lamp, fire inlet"""
    r = k.r; wp = o.get('base', o['wall']); W = b-a; n = max(1, int(W/5)); X = np.linspace(a, b, n+1); ops = []
    for i in range(n):
        c = (X[i]+X[i+1])/2; t = r.choice(['door', 'louvre', 'shutter', 'win']) if X[i+1]-X[i] > 3.4 else 'door'; w_ = {'door': 1.0, 'louvre': 2.4, 'shutter': 3.0, 'win': 2.2}[t]; ops.append((c-w_/2, c+w_/2, 0 if t in ('door', 'shutter') else 1.0, {'door': 2.15, 'louvre': 2.9, 'shutter': 2.9, 'win': 2.5}[t], t))
    k.wall(a, b, k.lo, h, 0, ops, wp)
    for A, B, c, e, t in ops:
        k.reveal(A, B, c, e, 0, .16, wp); x = -.16
        if t == 'door': k.box(A, 0, x-.02, B, e, x+.03, r.choice(['fgrey', 'fbrown', 'galv']), 'w'); k.box(B-.16, 1., x+.03, B-.1, 1.12, x+.1, 'chrome', 'w'); hood_lamp(k, (A+B)/2, e+.15); intercom(k, B+.22, 0)
        elif t == 'shutter': shutter(k, A, B, e, x)
        elif t == 'win': k.win(A, B, c, e, .16, 0, wp, 'fgrey', nm=1, fl=0, rev=False)
        else: k.face(A, c, B, e, x, 'fblack'); [k.q((A, v, x+.08), (B, v, x+.08), (B, v+.1, x+.01), (A, v+.1, x+.01), 'galv') for v in np.arange(c, e-.05, .11)]
    if r.random() < .5: siamese(k, a+.5)
def ground_floor(k, h, o):
    """split the front into units given by o['gf'] (list of kinds) or a natural mix"""
    r = k.r; g = o.get('gf'); m0, m1 = o.get('marg', (0, 0)); wp = o.get('base', o['wall'])       # plain strips at corners with another front, so that niches do not meet
    if m0: k.face(0, k.lo, m0, h, 0, wp); k.box(0, k.lo, 0, m0, .45, .03, 'black', 'w')
    if m1: k.face(k.L-m1, k.lo, k.L, h, 0, wp); k.box(k.L-m1, k.lo, 0, k.L, .45, .03, 'black', 'w')
    if g == 'lobby': return lobby(k, m0, k.L-m1, h, o)
    if not g:
        L = k.L; g = ['ent', 'street'] if L < 6 and L >= 4.4 else ['street'] if L < 4.4 else ['lux', 'ent'] if L < 11 else ['lux', 'ent', r.choice(['cafe', 'street', 'lux'])] if L < 17 else ['lux', 'lux', 'ent', 'cafe', 'street', 'lux'][:max(3, int(L/6.5))]
    W = [2.1 if x == 'ent' else 0 for x in g]; o.update(gf_=g); n = W.count(0); wt = [0 if w else r.uniform(.8, 1.2) for w in W]; rest = k.L-m0-m1-sum(W); W = [w or rest*q/sum(wt) for w, q in zip(W, wt)]; X = m0+np.r_[0, np.cumsum(W)]
    for x, a, b in zip(g, X, X[1:]):
        if x == 'ent': entrance(k, a, b, h, o)
        elif x == 'blank': blank(k, a, b, h, o)
        else: shop(k, a, b, h, o, x)
    wp = o.get('base', o['wall']); k.mould(0, k.L, [(0, h-.14), (.1, h-.1), (.1, h-.02), (0, h+.02)], o.get('trim', wp))
