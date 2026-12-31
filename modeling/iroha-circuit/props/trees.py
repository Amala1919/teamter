"""The forest: 9 kinds x 3 shapes, each near, @1 and @2 (crossed far cards). python3 trees.py [name ...]"""
from kit import *
SHADE = np.array([.52, .66, .80, .94, 1.08])       # few steps of brightness, so that few materials come out of it
unitv = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
PEAR = lambda t: np.sin(np.pi*np.clip(.20+.74*t, 0, 1))**.65
# H height, h0 first branch (share of H), W crown half width (share of H), limbs, angle of the limbs from the trunk low/high, size of a leaf card, number of cards, flat = how level the sprays lie, bark, far = pictures in the sheet tree_far, sw = trunk bend
SPEC = dict(
 maple_red=dict(leaf='maple_red', H=(10.4, 9.2, 11.6), h0=.24, W=.40, limbs=11, ang=(62, 24), size=1.65, cards=295, flat=.55, bark=('bark', (1., .95, .9)), r=.0150, prof=PEAR, sw=.10, far=('maple_red_a', 'maple_red_b')),
 maple_orange=dict(leaf='maple_orange', H=(11.2, 9.6, 10.4), h0=.25, W=.40, limbs=11, ang=(64, 26), size=1.65, cards=295, flat=.55, bark=('bark', (1., .95, .9)), r=.0150, prof=PEAR, sw=.10, far=('maple_orange_a', 'maple_orange_b')),
 beech=dict(leaf='beech_gold', H=(16.2, 14.4, 17.6), h0=.30, W=.27, limbs=12, ang=(56, 20), size=1.95, cards=285, flat=.65, bark=('bark', (1.75, 1.8, 1.85)), r=.0125, prof=PEAR, sw=.05, far=('beech_gold_a', 'beech_gold_b', 'beech_gold_c')),
 oak=dict(leaf='oak_rust', H=(14.0, 12.4, 15.6), h0=.28, W=.32, limbs=10, ang=(66, 28), size=1.95, cards=300, flat=.40, bark=('bark', (1.05, 1., .92)), r=.0150, prof=PEAR, sw=.09, far=('oak_rust_a', 'oak_rust_b')),
 birch=dict(leaf='birch_yellow', H=(13.4, 12.2, 14.8), h0=.32, W=.21, limbs=13, ang=(46, 18), size=1.55, cards=270, flat=.25, bark=('stone_light', (1.45, 1.42, 1.36)), r=.0088, prof=PEAR, sw=.05, far=('birch_yellow_a', 'birch_yellow_b')),
 larch=dict(con=1, leaf='larch_gold', H=(18.2, 16.4, 19.6), h0=0.136, W=0.171, whorls=35, per=7, droop=.10, size=1., wide=.72, bark=('bark', (1.05, .9, .8)), r=.0095, far=('larch_gold_a',)),
 cedar=dict(con=1, lum=1.55, leaf='cedar_green', H=(19.4, 17.2, 21.6), h0=0.109, W=0.160, whorls=39, per=7, droop=-.12, size=1., wide=.80, bark=('bark', (1.35, .95, .72)), r=.0120, far=('cedar_green_a', 'cedar_green_b')),
 bare=dict(leaf='bare_twigs', H=(13.6, 11.8, 15.4), h0=.28, W=.28, limbs=12, ang=(54, 22), size=1.9, cards=190, flat=.15, bark=('bark', (1.5, 1.5, 1.5)), r=.0125, prof=PEAR, sw=.06, far=('bare_a', 'bare_b')))
BUSH = [('bush_red', 'bush_red_b'), ('bush_yellow', 'bush_yellow_b'), ('bush_red_b', 'bush_yellow_b')]
def path(rs, p, d, L, n, wob, up):
    P = [np.array(p, float)]; d = unitv(np.array(d, float))
    for i in range(n): d = unitv(d+rs.normal(0, wob, 3)+np.array([0, 0, up])); P.append(P[-1]+d*L/n)
    return np.array(P)
def on(P, t):
    k = np.clip(t, 0, .9999)*(len(P)-1); i = int(k); return P[i]*(1-k+i)+P[i+1]*(k-i), unitv(P[i+1]-P[i])
class Cards:
    """leaf cards of one tree: place, up direction, facing, size, picture"""
    def __init__(s): s.L = []
    def put(s, p, up, nrm, w, name, h=None): s.L.append((np.array(p, float), unitv(np.array(up, float)), np.array(nrm, float), w, name, h or w))
    def mesh(s, g, c, e, sheet='autumn', only=None, grow=1., lum=1., sky=.34):
        """c, e = middle and half size of the crown: normals bend outwards from there, the inside gets darker"""
        I = range(len(s.L)) if only is None else only; P, U, N, T = [], [], [], []
        for i in I:
            p, up, n, w, name, h = s.L[i]; a, b, a2, b2 = item(sheet, name)['uv']; w, h = w*grow, h*grow; x = np.cross(up, n); x = x/max(np.linalg.norm(x), 1e-6); y = up; n = np.cross(x, y); q = np.array([p-x*w/2, p+x*w/2, p+x*w/2+y*h, p-x*w/2+y*h]); m = p+y*h*.5; o = (m-c)/e; r = np.linalg.norm(o); out = unitv(np.array([o[0], o[1], max(o[2]*.8, -.10)+sky])); n = n if n@out > 0 else -n      # never facing down: the light comes from the sky
            k = unitv(out*.85+n*.20+(q-m)/max(w, h)*.45+(0, 0, .12 if sky > .3 else .02)); P.append(q); N.append(k); f = (i*7919 % 13) < 6; U.append([(a2 if f else a, b), (a if f else a2, b), (a if f else a2, b2), (a2 if f else a, b2)])
            lv = .30+.62*min(r, 1.1)+.16*np.clip(o[2], -1, 1)+((i*104729 % 17)/17-.5)*.22; T.append(np.repeat(SHADE[[np.abs(SHADE-(.52+.56*np.clip(lv, 0, 1))).argmin()]], 4))
        k = len(P); i = np.arange(k)[:, None]*4; g.add('leaf', np.concatenate(P), np.concatenate([i+[0, 1, 2], i+[0, 2, 3]]), np.concatenate(U), sheet, nrm=np.concatenate(N), tint=np.concatenate(T)[:, None]*np.ones(3)*lum)
def pick(P, k):
    """k points well spread among P"""
    P = np.asarray(P); I = [int(np.argmax(P[:, 2]))]; d = np.linalg.norm(P-P[I[0]], axis=1)
    while len(I) < min(k, len(P)): j = int(np.argmax(d)); I.append(j); d = np.minimum(d, np.linalg.norm(P-P[j], axis=1))
    return I
_half = {}
def half(nm):
    """half width and top of the crown in a picture of tree_far, as shares of the picture"""
    if nm not in _half:
        from PIL import Image
        f = sheets()['tree_far']; im = np.asarray(Image.open(TEX+'/'+f['file']))[..., 3]; h, w = im.shape; u = f['items'][nm]['uv']; q = im[int((1-u[3])*h):int((1-u[1])*h), int(u[0]*w):int(u[2]*w)] > 110; q = q[:int(len(q)*.72)]; c = np.abs(np.nonzero(q)[1]/q.shape[1]-.5); _half[nm] = (float(np.quantile(c, .97)), 1-np.quantile(np.nonzero(q)[0], .004)/im.shape[0]/(u[3]-u[1]))
    return _half[nm]
def whole(g, q, v, H, angles, tint, bend=1.):
    """pictures of a whole tree standing across each other"""
    F = q['far']; c = np.array([0, 0, H*.60])
    for k, a in enumerate(angles):
        nm = F[(v+(k if len(angles) > 2 else 0)) % len(F)]; u = item('tree_far', nm)['uv']; hw, tp = half(nm); h = (H+.25)/tp; w = q['W']*H/hw*(1.04 if not q.get('con') else .98); w = np.clip(w, .60*h, 1.15*h); mir = (v >= len(F)) != (k % 2 == 1)
        x = np.array([np.cos(a), np.sin(a), 0]); f = np.cross(x, (0, 0, 1)); rows = ((0, 1.), (.42, 1.), (.76, .62), (1., .07)) if q.get('con') else ((0, 1.), (1., 1.)); P = np.array([(-1)**(i+1)*x*w/2*r+(0, 0, h*y-.25) for y, r in rows for i in (0, 1)]); N = unitv(np.maximum((P-c)/h*2.2*(1, 1, .7), (-9, -9, -.2))+(0, 0, .42)); a0, a1 = (u[2], u[0]) if mir else (u[0], u[2])      # conifers: cut to a point at the top
        g.add('leaf', P, [t for i in range(0, 2*len(rows)-2, 2) for t in ((i, i+1, i+3), (i, i+3, i+2))], [((a0+a1)/2+(a1-a0)/2*r*(2*i-1), u[1]+(u[3]-u[1])*y) for y, r in rows for i in (0, 1)], 'tree_far', nrm=N, tint=(tint*q.get('lum', 1.),)*3)
def far(g, q, v, H, n2):
    """@2: two crossed pictures of a whole tree and a level leaf card for the view from above"""
    whole(g, q, v, H, (.35, .35+np.pi/2), 1.1)
    if n2: W = q['W']*H*(1.5 if q.get('con') else 1.9); z = H*(.42 if q.get('con') else .66); a, b, a2, b2 = item('autumn', q['leaf']+('_b' if q['leaf'] != 'bare_twigs' else ''))['uv']; P = np.array([(-W/2, -W/2, z), (W/2, -W/2, z), (W/2, W/2, z), (-W/2, W/2, z)]); g.add('leaf', P, [(0, 1, 2), (0, 2, 3)], [(a, b), (a2, b), (a2, b2), (a, b2)], 'autumn', nrm=unitv(P*(.10, .10, 0)+(0, 0, 1)), tint=(.8, .8, .8))
def wood(g, name, B, mat, tint, ns):
    for lv, P, R in B: tr = tint if name != 'birch' else np.repeat([tint if (lv == 0 and i % 2 == 0) or lv == 1 else (.55, .52, .48) if lv == 0 and i == 1 else (1.2, 1.15, 1.08) if lv == 0 else (.35, .3, .27) for i in range(len(P))], ns[lv]+1, 0); g.tube(P, R, mat, ns[lv], caps=False, tint=tr)
def mats(name, B, C, ctr, ext, mat, tint, r0): g = G(); wood(g, name, B, mat, tint, {0: 7, 1: 3, 2: 3}); C.mesh(g, ctr, ext); g.caps((0, 0, 0), (0, 0, 3.), r0); return g
# near crowns: w = size of a spray low in the crown, n = how many, level = steepest lean of the leaf plane (deg), droop = fold at the middle (deg), fill = inner cards of the dense sheet and their size, lum = brightness against @1
NEAR = dict(maple_red=dict(w=.60, n=390, level=38, droop=(18, 38), fill=(170, 1.15), lum=1.45), maple_orange=dict(w=.60, n=390, level=38, droop=(18, 38), fill=(170, 1.15), lum=1.42),
 beech=dict(w=.66, n=390, level=45, droop=(20, 40), fill=(170, 1.25), lum=1.62), oak=dict(w=.72, n=390, level=52, droop=(15, 35), fill=(170, 1.25), lum=1.5), birch=dict(w=.62, n=390, level=62, droop=(25, 45), fill=(160, 1.05), lum=1.78))
def bent(g, p, d, nr, w, h, fold, name, sheet, N, tint, cut=.5, mir=0, flat=False):
    """a card that hangs over at the middle: two quads; N = normals for the light (6 rows: foot, middle, tip)"""
    a, b, a2, b2 = item(sheet, name)['uv']; a, a2 = (a2, a) if mir else (a, a2); x = unitv(np.cross(d, nr))
    if flat: d = unitv(d-nr*np.tan(fold/2)); q = [p-x*w/2, p+x*w/2, p+x*w/2+d*h, p-x*w/2+d*h]; g.add('leaf', q, [(0, 1, 2), (0, 2, 3)], [(a, b), (a2, b), (a2, b2), (a, b2)], sheet, nrm=N[[0, 0, 2, 2]], tint=tint); return
    d2 = d*np.cos(fold)-nr*np.sin(fold); m = p+d*h*cut; e = m+d2*h*(1-cut); vm = b+(b2-b)*cut; q = [p-x*w/2, p+x*w/2, m+x*w/2, m-x*w/2, m-x*w/2, m+x*w/2, e+x*w/2, e-x*w/2]; g.add('leaf', q, [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)], [(a, b), (a2, b), (a2, vm), (a, vm), (a, vm), (a2, vm), (a2, b2), (a, b2)], sheet, nrm=N[[0, 0, 1, 1, 1, 1, 2, 2]], tint=tint)
def light(p, ctr, ext, key):
    """brightness step and outward direction of a place in the crown, as for the cards of @1"""
    o = (p-ctr)/ext; r = np.linalg.norm(o); lv = .30+.62*min(r, 1.1)+.16*np.clip(o[2], -1, 1)+((key*104729 % 17)/17-.5)*.22; return SHADE[np.abs(SHADE-(.52+.56*np.clip(lv, 0, 1))).argmin()], unitv(np.array([o[0], o[1], max(o[2]*.8, -.10)+.12])), r
def sprays(name, v, B, T, H, h0, W, ctr, ext, C, mat, tint, r0):
    """crown of small bent twigs with single leaves that sit on the forks of the branches, a thin dense part inside"""
    K = NEAR[name]; q = SPEC[name]; rs = np.random.default_rng(sum(map(ord, name))+v*17+5); g = G(); leaf = q['leaf']; axis = lambda z: on(T, min((max(z, 0)+.6)/(H*.93+.6), 1))[0]
    sub = [(P, R) for l, P, R in B if l == 2]; lim = [(P, R) for l, P, R in B if l == 1]; E = []       # third order: twigs from the side branches and the limb ends
    for i, (P, R) in enumerate(sub):
        for t, s in ((.55, 1), (1., -1)): p, e = on(P, t); L = np.linalg.norm(P[-1]-P[0])*rs.uniform(.45, .75)+.25; c = axis(p[2]); out = unitv(np.array([*(p-c)[:2], 0.])+1e-6); s_ = unitv(np.cross(e, (0, 0, 1)))*(s if i % 2 else -s); b = path(rs, p, e*.5+s_*(.7 if t < .9 else .25)+out*.35+(0, 0, .10), L, 1, .1, .04); E.append((3, b, np.array([max(R[-1]*.8, .009), .004])))
    low = sorted(range(len(E)), key=lambda i: E[i][1][-1][2])[:30]; wood(g, name, B, mat, tint, {0: 7, 1: 3, 2: 3}); [g.tube(E[i][1], E[i][2], mat, 3, caps=False, tint=tint if name != 'birch' else (.35, .3, .27)) for i in low]
    seg = [(b, 1.) for _, b, _ in E]+[(P, 1.) for P, _ in sub]+[(P[1:], .9) for P, _ in lim]+[(T[5:], .7)]; wt = np.array([np.linalg.norm(b[-1]-b[0])*k for b, k in seg]); wt = wt/wt.sum()
    # inside: forked branch ends in their true leaf size, along the branches and where the big cards of @1 have their middle
    nf, wf = K['fill']; O = np.array([c[0]+c[1]*c[3]*.5 for c in C.L]); rr = np.linalg.norm((O-ctr)/ext, axis=1); I = [i for i in np.argsort(rr) if rr[i] < .95]; I = [I[j] for j in pick(O[I], nf)]; D = Cards()
    for i in I: p, up, nr, w, nm, h = C.L[i]; m = p+up*h*.5; ww = wf*rs.uniform(.85, 1.2)*(1+.25*np.clip((m[2]-4.)/9., 0, 1)); c = axis(m[2]); m = np.array([*(c[:2]+(m-c)[:2]*.94), m[2]]); D.put(m-up*ww*.5, up, nr, ww, leaf+'_x')
    D.mesh(g, ctr, ext*1.06, 'spray', lum=K['lum'], sky=.12)
    # outside: sprays, two of three on the branches, the others on the outline between them
    n = K['n']; lev = np.radians(K['level']); J = rs.choice(len(seg), n, p=wt); ph = [k for k in C.L]
    for k in range(n):
        if k % 5 < 3: b, _ = seg[J[k]]; t = rs.uniform(.15, 1.)**.7; p, d = on(b, t); s = (1 if k % 2 else -1); sd = unitv(np.cross(d, (0, 0, 1))+1e-6); d = unitv(d*(.9 if t > .85 else .45)+sd*s*rs.uniform(.4, .95)*(t < .92)); p = p+rs.normal(0, .06, 3)
        else: c = C.L[rs.integers(len(C.L))]; p = c[0]+c[1]*c[3]*rs.uniform(.3, .9)+rs.normal(0, .25, 3); a = axis(p[2]); d = unitv(np.array([*(p-a)[:2], 0.])+rs.normal(0, .5, 3)*(1, 1, .4)); p = p-d*.2
        w = K['w']*rs.uniform(.80, 1.18)*(1+.55*np.clip((p[2]-4.)/9., 0, 1)); d = unitv(d*(1, 1, .5)+(0, 0, rs.uniform(-.05, .28))); lean = lev*np.sqrt(rs.random()); a = rs.uniform(0, 6.283); nr = np.array([np.cos(a)*np.sin(lean), np.sin(a)*np.sin(lean), np.cos(lean)]); nr = unitv(nr-d*(nr@d)); fold = np.radians(rs.uniform(*K['droop'])); tip = p+d*w
        c = axis(p[2]); u = np.clip((p[2]-h0)/(H-h0), 0, 1); far_ = np.hypot(*(tip-c)[:2]); mx = W*q['prof'](u)*1.12+.25
        if far_ > mx: p = p-np.array([*(tip-c)[:2]/far_*(far_-mx), 0])
        if p[2]+max(d[2]*w, 0) > H: p[2] = H-max(d[2]*w, 0)-rs.uniform(0, .25)
        if (p+d*w)[2] < 4.9 and np.hypot(*(p+d*w)[:2]) > 3.: r_ = 3./np.hypot(*(p+d*w)[:2]); p = p*(r_, r_, 1)
        sh, out, r = light(p+d*w*.5, ctr, ext, k); nn = nr if nr@out > 0 else -nr; f2 = unitv(nr*np.cos(fold)+d*np.sin(fold)); N = unitv(np.array([out+x*.18+(0, 0, .04) for x in (nr, unitv(nr+f2), f2)])); bent(g, p, d, nr, w, w, fold, leaf, 'spray', N, np.ones(3)*sh*K['lum'], mir=k % 2, flat=p[2] > 7.8)
    g.caps((0, 0, 0), (0, 0, 3.), r0); return g
def broad(name, v):
    q = SPEC[name]; rs = np.random.default_rng(sum(map(ord, name))*7+v*31); H = q['H'][v]; h0 = q['h0']*H*rs.uniform(.92, 1.1); W = q['W']*H; mat, tint = q['bark']; bare = name == 'bare'; r0 = q['r']*H
    a0 = rs.uniform(0, 6.3); T = path(rs, (0, 0, -.6), (q['sw']*np.cos(a0), q['sw']*np.sin(a0), 1), H*.93+.6, 8, q['sw']*.55, .10); T[:, :2] *= np.clip(H*.45/np.maximum(np.abs(T[:, :2]).max(), .01), 0, 1); z = np.linspace(0, 1, 9); R = r0*np.maximum(1-z, .05)**.75; R[0] *= 1.55; R[1] *= 1.05; B = [(0, T, R)]; C = Cards(); ctr = np.array([*on(T, .62)[0][:2], (h0+H)/2]); ext = np.array([W, W, (H-h0)/2*1.02]); g2 = a0; tips = []
    n = q['limbs']+(2 if bare else 0)
    for i in range(n):
        u = (i+rs.uniform(.1, .7))/n; t = (h0+(H*.93-h0)*u**.92+.6)/(H*.93+.6); p, d = on(T, min(t, .985)); g2 += 2.4+rs.normal(0, .3); L = W*q['prof'](u)*rs.uniform(.86, 1.16)/max(np.sin(np.radians(q['ang'][0]*(1-u)+q['ang'][1]*u+14)), .45); a = np.radians(q['ang'][0]*(1-u)+q['ang'][1]*u+rs.normal(0, 5)); dr = np.array([np.cos(g2)*np.sin(a), np.sin(g2)*np.sin(a), np.cos(a)])
        b = path(rs, p, dr, L, 3, .10, .05); rb = max(r0*(1-t)**.75*.50, .022); B.append((1, b, np.linspace(rb, rb*.30, 4)))
        for j in range(4 if bare else 3):
            w = .30+.62*(j+rs.uniform(.2, .8))/(4 if bare else 3); p2, e = on(b, w); s = unitv(np.cross(e, (0, 0, 1))+rs.normal(0, .3, 3))*(1 if (i+j) % 2 else -1); L2 = L*rs.uniform(.34, .5)*(1.15-.5*w); b2 = path(rs, p2, e*.7+s*.8+(0, 0, .12), L2, 1, .10, .05); B.append((2, b2, np.linspace(rb*.42, rb*.16, len(b2)))); tips.append((b2, L2, .8))
        tips.append((b, L, 1.2))
    for lv_, P, R in B[1:]:      # branch ends stay inside the leaves
        zc = H*.80; P[:, 2] = np.where(P[:, 2] > zc, zc+(P[:, 2]-zc)*(.8 if bare else .42), P[:, 2]); c = np.array([on(T, min((max(z_, 0)+.6)/(H*.93+.6), 1))[0][:2] for z_ in P[:, 2]]); r = np.linalg.norm(P[:, :2]-c, axis=1); lim = W*(.98 if bare else .80); P[:, :2] = c+(P[:, :2]-c)*np.where(r > lim, (lim+(r-lim)*.3)/np.maximum(r, 1e-6), 1.)[:, None]
    tips.append((T[5:], (T[-1]-T[5])[2], 1.3)); wt = np.array([l*k for _, l, k in tips]); wt = wt/wt.sum(); nc = q['cards']; al = [q['leaf'], q['leaf'], q['leaf']+'_b'] if bare else [q['leaf'], q['leaf']+'_b', q['leaf']+'_b']
    ph = rs.uniform(0, 6.3, 4); lump = lambda a, z: np.sin(2*a+ph[0]+z*.5)+np.sin(3*a+ph[1]-z*.9)+np.sin(z*1.7+ph[2]+a)      # hollows and bulges of the crown
    for k0, l in zip(range(nc), rs.choice(len(tips), nc, p=wt)):
        if k0 % 9 < 4:      # along the branches
            b, L, k = tips[l]; t = rs.uniform(.12, 1.)**.8; p, d = on(b, t); p = p+rs.normal(0, .30, 3)
        else:      # between them, up to the outline of the crown
            for _ in range(6):
                u = rs.uniform(-.06, 1.02); a = rs.uniform(0, 6.283); f = rs.uniform(.12, 1.)**.45; z = h0+(H-h0)*u
                if lump(a, z) > -.9 or f < .6: break
            r = W*q['prof'](np.clip(u, 0, 1))*f*(1+.07*lump(a, z)); c = on(T, min((max(z, 0)+.6)/(H*.93+.6), 1))[0]; p = np.array([c[0]+np.cos(a)*r, c[1]+np.sin(a)*r, z]); d = unitv(np.array([np.cos(a), np.sin(a), .35+.8*u]))
        o = unitv((p-ctr)/ext); w = q['size']*rs.uniform(.78, 1.2)*(1.05-.25*max(o[2], 0)); up = unitv(d*.55+o*.65+rs.normal(0, .45, 3)+(0, 0, .14)); nr = unitv(np.array([0, 0, 1.])*q['flat']+o*.45+rs.normal(0, .5, 3)); p = p-up*w*.42
        if (p+up*w)[2] < 5.2 and np.hypot(*(p+up*w)[:2]) > 3.: p = p*(3./np.hypot(*(p+up*w)[:2]), 3./np.hypot(*(p+up*w)[:2]), 1)      # nothing low over the road
        tz = p[2]+up[2]*w+.38*w*np.sqrt(max(1-up[2]**2, 0)); p[2] -= max(tz-H, 0)+(rs.uniform(0, .6) if tz > H else 0)
        C.put(p, up, nr, w, al[rs.integers(3)])
    G0 = sprays(name, v, B, T, H, h0, W, ctr, ext, C, mat, tint, r0) if not bare else mats(name, B, C, ctr, ext, mat, tint, r0)
    G1 = G(); G1.tube(T[[0, 1, 3, 5, 8]], B[0][2][[0, 1, 3, 5, 8]], mat, 4, caps=False, tint=tint)
    whole(G1, q, v, H, (.2, .2+np.pi/4, .2+np.pi/2, .2+np.pi*.75), 1.3); O = [c[0]+c[1]*c[3]*.5 for c in C.L]; rim = [i for i in range(len(O)) if .55 < np.linalg.norm((O[i]-ctr)/ext) < .93]; I = pick([O[i] for i in rim], 42); C.mesh(G1, ctr, ext, only=[rim[i] for i in I], grow=1.15)
    G2 = G(); far(G2, q, v, H, True); return G0, G1, G2
CONE = dict(larch=dict(x=230, n=300, w=.64, roll=(.15, 1.05), fold=(10, 30), lum=1.86), cedar=dict(x=250, n=290, w=.70, roll=(.15, 1.0), fold=(15, 40), lum=1.14))
def needletree(g, name, v, T, H, h0, ctr, ext, C, mat, tint):
    """branches of the cards of @1's source, each now a row of branch ends and short bent sprays in true size"""
    K = CONE[name]; q = SPEC[name]; leaf = q['leaf']; rs = np.random.default_rng(sum(map(ord, name))+v*17+5); lum = q.get('lum', 1.)*K['lum']; B = [(p, d, h*(1.04+.24*float(np.clip((p[2]-5.)/8., 0, 1)))) for p, d, nr, w, nm, h in C.L[:-6] if h > .3]; ln = np.array([h for *_, h in B]); D = Cards(); cum = np.cumsum(ln)/ln.sum()
    def at(k, n): i = int(np.searchsorted(cum, (k+rs.random())/n)); return B[min(i, len(B)-1)]
    def turn(d, r): s = unitv(np.cross(d, (0, 0, 1))+1e-6); return unitv(np.cross(s, d)*np.cos(r)+s*np.sin(r))
    for k in range(K['x']): p, d, h = at(k, K['x']); w = 1.22*rs.uniform(.85, 1.2)*(1+.35*np.clip((p[2]-5.)/9., 0, 1)); w = min(w, max(h*1.05, .6)); t = rs.uniform(0, max(h-w, 0)); D.put(p+d*t, d, turn(d, (1 if k % 2 else -1)*rs.uniform(*K['roll'])), w, leaf+'_x')
    for z, w in ((.86, .062), (.925, .040)): [D.put((*on(T, .93)[0][:2], H*z), (0, 0, 1), (np.cos(a), np.sin(a), 0), H*w, leaf+'_x', H*.085) for a in (.4, 1.45, 2.5)]
    D.mesh(g, ctr, ext, 'spray', lum=lum, sky=.12); dn = -1. if name == 'cedar' else -.4
    for k in range(K['n']):
        p, d, h = at(k, K['n']); w = K['w']*rs.uniform(.8, 1.2)*(1+.6*np.clip((p[2]-4.)/10., 0, 1)); w = min(w, max(h*.8, .4)); t = max(h*rs.uniform(.25, 1.06)**.6-w*.75, 0); s = unitv(np.cross(d, (0, 0, 1))+1e-6)*(1 if k % 2 else -1); e = unitv(d+s*rs.uniform(.0, .9)+(0, 0, rs.uniform(-.25, .15))); p = p+d*t; nr = turn(e, rs.uniform(*K['roll'])*(1 if k % 4 < 2 else -1)); fold = np.radians(rs.uniform(*K['fold'])); sh, out, r = light(p+e*w*.5, ctr, ext, k); f2 = unitv(nr*np.cos(fold)+e*np.sin(fold)); nn = lambda x: x if x@out > 0 else -x
        N = unitv(np.array([out+nn(x)*.18+(0, 0, .04) for x in (nr, unitv(nr+f2), f2)])); bent(g, p, e, nr, w, w, fold, leaf, 'spray', N, np.ones(3)*sh*lum, mir=k % 3 == 0, flat=p[2] > 9.)
    low = [b for b in B if 1. < b[2] and b[0][2] < h0+5.5]; [g.tube([p, p+d*h*.75], (.022, .008), mat, 3, caps=False, tint=tint) for p, d, h in low[::max(len(low)//32, 1)][:32]]
def conifer(name, v):
    q = SPEC[name]; rs = np.random.default_rng(sum(map(ord, name))*7+v*31); H = q['H'][v]; h0 = q['h0']*H*rs.uniform(.85, 1.15); W = q['W']*H; mat, tint = q['bark']; r0 = q['r']*H; T = path(rs, (0, 0, -.6), (rs.normal(0, .015), rs.normal(0, .015), 1), H+.6-.3, 7, .008, .05); R = r0*np.maximum(1-np.linspace(0, 1, 8), .03)**.9; R[0] *= 1.6; C = Cards(); g2 = 0.; n = q['whorls']; cd = name == 'cedar'; prof = lambda t: (1-t)**(.80 if not cd else .72)*(.62+.38*min(t/.10, 1))
    ctr = np.array([*on(T, .5)[0][:2], h0+(H-h0)*.36]); ext = np.array([W*.8, W*.8, (H-h0)*.62]); lv = q['leaf']
    for i in range(n):
        t = ((i+rs.uniform(.1, .9))/n)**.92; z = h0+(H*.985-h0)*t; p, _ = on(T, (z+.6)/(H+.3)); L = max(W*prof(t)*rs.uniform(.92, 1.30), .46); g2 += 1.05+rs.normal(0, .1); m = max(int(round(q['per']*(1-.35*t))), 3)
        for j in range(m):
            a = g2+j*6.283/m+rs.normal(0, .16); el = (.12+.75*t**2 if cd else .10+.55*t**2)+rs.normal(0, .12); d = np.array([np.cos(a)*np.cos(el), np.sin(a)*np.cos(el), np.sin(el)-(.20 if cd else .02)]); l = L*rs.uniform(.82, 1.1); w = max(l*q['wide'], .55); roll = rs.normal(0, .55); s = np.cross(d, (0, 0, 1)); nr = unitv(np.cross(s, d)*np.cos(roll)+s*np.sin(roll)); C.put(p+d*.05, d, nr, w*1.15, lv if rs.random() < .5 else lv+'_b', l)
            if l > 1.: a3 = a+rs.uniform(-.3, .3); d3 = unitv(np.array([np.cos(a3), np.sin(a3), rs.uniform(-.1, .5)])); C.put(p+d*l*.42+(0, 0, -.12), d3, unitv(np.cross(d3, (0, 0, 1))*rs.uniform(-1, 1)+np.array([0, 0, 1.])*.6+d3*.2), l*.62, lv if rs.random() < .5 else lv+'_b', l*.62)
    [C.put((*on(T, .93)[0][:2], H*z), (0, 0, 1), (np.cos(a), np.sin(a), 0), H*w, lv, H*.085) for z, w in ((.86, .062), (.925, .040)) for a in (.4, 1.45, 2.5)]
    G0 = G(); G0.tube(T, R, mat, 7, caps=False, tint=tint); needletree(G0, name, v, T, H, h0, ctr, ext, C, mat, tint); G0.caps((0, 0, 0), (0, 0, 3.), r0)
    for _ in range(int(h0/.45)): z = rs.uniform(1.8, h0+1.); a = rs.uniform(0, 6.3); p, _d = on(T, (z+.6)/(H+.3)); G0.tube([p, p+np.array([np.cos(a), np.sin(a), rs.uniform(-.3, .25)])*rs.uniform(.4, 1.1)], (.018, .006), mat, 3, caps=False, tint=(.8, .75, .7))      # dead twigs below the crown
    G1 = G(); G1.tube(T[[0, 1, 4, 7]], R[[0, 1, 4, 7]], mat, 4, caps=False, tint=tint); K = 40; whole(G1, q, v, H, (.2, .2+np.pi/3, .2+np.pi*2/3), 1.3); C1 = Cards(); g2 = 0.
    for i in range(K): t = ((i+.5)/K)**1.0; z = h0+(H*.97-h0)*t; p, _ = on(T, (z+.6)/(H+.3)); g2 += 2.4; l = max(W*prof(t), .6)*1.05; d = unitv(np.array([np.cos(g2), np.sin(g2), .15+.6*t*t-(.2 if cd else 0)])); s = np.cross(d, (0, 0, 1)); r = [.5, -.6, 1.2][i % 3]; C1.put(p, d, unitv(np.cross(s, d)*np.cos(r)+s*np.sin(r)), max(l*1.25, .9), lv+('_b' if i % 2 else ''), l)
    C1.mesh(G1, ctr, ext, lum=q.get('lum', 1.)); G2 = G(); far(G2, q, v, H, True); return G0, G1, G2
def bush(v):
    """many-stemmed shrub 1.2 to 2 m"""
    rs = np.random.default_rng(900+v); H = (1.7, 1.35, 2.0)[v]; W = (.95, .85, .80)[v]; nm = BUSH[v]; c = np.array([0, 0, H*.45]); e = np.array([W, W, H*.6]); C = Cards()
    for i in range(46): a = i*2.4+rs.normal(0, .3); r = W*np.sqrt(rs.uniform(0, 1))*.62; el = rs.uniform(.35, 1.45) if r > .2 else 1.4; w = rs.uniform(.62, .95)*H/1.7; d = np.array([np.cos(a)*np.cos(el), np.sin(a)*np.cos(el), np.sin(el)]); s = np.array([-np.sin(a), np.cos(a), 0]); p = np.array([np.cos(a)*r, np.sin(a)*r, rs.uniform(-.05, .5)*H*(1-r/W*.5)]); C.put(p, d, unitv(s*rs.normal(0, .8)+np.cross(s, d)*-1+rs.normal(0, .3, 3)), w, nm[rs.integers(2)])
    G0 = G(); C.mesh(G0, c, e, 'undergrowth')
    for i in range(6): a = i*1.05; d = np.array([np.cos(a)*.45, np.sin(a)*.45, 1.]); G0.tube(path(rs, (d[0]*.15, d[1]*.15, -.15), d, H*.7, 2, .08, 0), (.016, .010, .005), 'bark', 3, caps=False)
    G1 = G(); C.mesh(G1, c, e, 'undergrowth', only=pick([k[0]+k[1]*k[3]*.5 for k in C.L], 11), grow=1.55); G2 = G()
    for a in (.3, .3+np.pi/2): x = np.array([np.cos(a), np.sin(a), 0]); w = W*2.3; h = H*1.05; u = item('undergrowth', nm[0])['uv']; P = np.array([-x*w/2, x*w/2, x*w/2+(0, 0, h), -x*w/2+(0, 0, h)])-(0, 0, .06); G2.add('leaf', P, [(0, 1, 2), (0, 2, 3)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], 'undergrowth', nrm=unitv((P-c)/e+(0, 0, .3)), tint=(.94, .94, .94))
    G0.caps((0, 0, 0), (0, 0, H*.8), W*.5); return G0, G1, G2
KINDS = ['maple_red', 'maple_orange', 'beech', 'oak', 'birch', 'larch', 'cedar', 'bare', 'bush']
if __name__ == '__main__':
    a = sys.argv[1:]; tab = {str(i): [f'{n}_{c}' for c in 'abc'] for i, n in enumerate(KINDS)}; f = PROPS+'/kinds.json'; o = json.load(open(f)) if os.path.exists(f) else {}; o['forest'] = tab; json.dump(o, open(f, 'w'), indent=1)
    for n in KINDS:
        if a and n not in a: continue
        t = [[write(f'{n}_{c}', x, l) for l, x in enumerate(bush(v) if n == 'bush' else (conifer if SPEC[n].get('con') else broad)(n, v))] for v, c in enumerate('abc')]; print(f'{n:14s} near/@1/@2', t)
