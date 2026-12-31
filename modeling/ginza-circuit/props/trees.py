"""Street trees: grown branch by branch, bark tubes, leaf cards; zelkovas of the lit avenue with thousands of small lamps"""
import numpy as np
from geo import *
LIBF = {}
def leafset(kind):
    """(sheet, item) pairs of one kind"""
    R = [(sh, n) for sh, v in sheets().items() for n in v['items'] if n.startswith(kind) and v['items'][n].get('kind') not in ('litter',)]
    if not R: MISSING.add(('leaves', kind)); R = [('leaves', kind)]
    return R
class Tree:
    def __init__(s, seed): s.rs = np.random.default_rng(seed); s.br = []; s.tips = []
    def wander(s, p, d, L, r0, r1, n, wob, up):
        P = [np.array(p, float)]; d = unit(d); q = L/n
        for i in range(n): d = unit(d+s.rs.normal(0, wob, 3)+np.array([0, 0, up])); P.append(P[-1]+d*q)
        P = np.array(P); R = r0+(r1-r0)*(np.linspace(0, 1, n+1)**.8); return P, R, d
def side(d, a, az):
    """direction leaning by a from d, turned by az around it"""
    M = frame((0, 0, 0), d)[:3, :3]; return M@np.array([np.sin(a)*np.cos(az), np.sin(a)*np.sin(az), np.cos(a)])
def ginkgo(seed, H=8.6, W=1.9, h0=2.9):
    t = Tree(seed); rs = t.rs; P, R, _ = t.wander((0, 0, -.1), (rs.normal(0, .02), rs.normal(0, .02), 1), H, .145, .02, 12, .035, .05); R[0] *= 1.45; t.br.append((0, P, R)); az = rs.uniform(0, 6); n = 30
    for i in range(n):
        f = (h0+(H*.97-h0)*(i/n)**.9)/H; k = f*12; j = int(min(k, 11)); p = P[j]+(P[j+1]-P[j])*(k-j); az += 2.4+rs.normal(0, .3); u = (f*H-h0)/(H-h0); L = W*(1.05-u)**.75*rs.uniform(.75, 1.15)*(.75+.5*min(u*4, 1)); d = side((0, 0, 1), np.radians(rs.uniform(48, 68)-20*u), az); q, r, e = t.wander(p, d, L, max(.045*(1-u*.7), .012), .008, 5, .09, .10); t.br.append((1, q, r))
        for m in range(int(3+L*3.2)):
            v = rs.uniform(.18, 1.); g = v*5; a = int(min(g, 4)); c = q[a]+(q[a+1]-q[a])*(g-a); b = side(unit(q[a+1]-q[a]), rs.uniform(.5, 1.1), rs.uniform(0, 6.3)); s2, r2, _ = t.wander(c, b, L*rs.uniform(.16, .34), .009, .004, 2, .15, .08); t.br.append((2, s2, r2)); t.tips += [s2[1], s2[2]]
        t.tips += [q[-1], q[-2]]
    t.c = np.array([0, 0, (H+h0)/2]); t.H = H; return t
def spread(seed, H=8.4, W=2.3, h0=2.7, limbs=5, lean=(18, 34), dense=1.):
    """broad-leaved tree: trunk that opens into rising limbs"""
    t = Tree(seed); rs = t.rs; P, R, dd = t.wander((0, 0, -.1), (rs.normal(0, .03), rs.normal(0, .03), 1), h0+.1, .15, .115, 5, .03, .04); R[0] *= 1.5; R[1] *= 1.08; t.br.append((0, P, R)); az = rs.uniform(0, 6)
    for i in range(limbs):
        az += 6.283/limbs+rs.normal(0, .25); c = i == 0; L = (H-h0)*(1.02 if c else rs.uniform(.8, .98)); d = side((0, 0, 1), np.radians(4 if c else rs.uniform(*lean)), az); q, r, _ = t.wander(P[-1]-(0, 0, .10*i), d, L, .085 if c else rs.uniform(.055, .075), .014, 8, .07, .045); t.br.append((1, q, r))
        for m in range(9):
            v = .16+.8*m/9+rs.uniform(-.03, .03); g = v*8; a = int(min(g, 7)); p = q[a]+(q[a+1]-q[a])*(g-a); o = unit(p*(1, 1, 0)+rs.normal(0, .5, 3)*(1, 1, 0)); L2 = L*rs.uniform(.24, .40)*(1.1-.55*v); b = unit(unit(q[a+1]-q[a])*.75+o*.75+rs.normal(0, .25, 3)); s2, r2, _ = t.wander(p, b, L2, max(r[a]*.5, .011), .006, 4, .11, .06); t.br.append((2, s2, r2))
            for w in range(4):
                g2 = rs.uniform(1., 4); a2 = int(min(g2, 3)); p2 = s2[a2]+(s2[a2+1]-s2[a2])*(g2-a2); b2 = side(unit(s2[a2+1]-s2[a2]), rs.uniform(.4, 1.), rs.uniform(0, 6.3)); s3, r3, _ = t.wander(p2, b2, L2*rs.uniform(.25, .5), .0065, .003, 2, .16, .05); t.br.append((3, s3, r3)); t.tips += [s3[1], s3[2]]
            t.tips.append(s2[-1])
    t.c = np.array([0, 0, h0+(H-h0)*.52]); t.H = H; return t
def lit_tube(g, P, R, n, lv, rs):
    """bark with strings of small lamps wound around it (sheet `led`, repeats every 0.6 m)"""
    from geo import frame; m = len(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; t = np.vstack([d[:1], d[:-1]+d[1:], d[-1:]]); t /= np.linalg.norm(t, axis=1)[:, None]; cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = frame((0, 0, 0), t[0])[:3, 0]; A = np.linspace(0, 2*np.pi, n+1); V, N, U = [], [], []; wd = max(round(6.283*R.mean()/.15), 1)*.25 if lv < 2 else .25; o = rs.uniform(0, 1, 2)
    for i in range(m): x = unit(x-t[i]*(x@t[i])); y = np.cross(t[i], x); q = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y; V.append(P[i]+q*(R[i]+.006)); N.append(q); U.append(np.c_[A/6.2832*wd+o[0], np.full(n+1, cum[i]/.6+o[1])])
    a = (np.arange(m-1)[:, None]*(n+1)+np.arange(n)).ravel(); g.add('sign', np.concatenate(V), np.concatenate([np.c_[a, a+1, a+n+2], np.c_[a, a+n+2, a+n+1]]), np.concatenate(U), 'led', nrm=np.concatenate(N), glow=(21., 19., 16.)[lv])
def emit(g, t, kind, lod, cards, size, tint, lights=0, bark=ONE, droop=.35, spare=1.):
    rs = np.random.default_rng(int(t.H*1000) % 9973); ns = {0: 11, 1: 6, 2: 4, 3: 3} if not lod else {0: 6, 1: 3, 2: 3}
    for lv, P, R in t.br:
        if lod and (lv > 1 or (lv == 1 and R[0] < .02)): continue
        if lod: P, R = P[::2] if len(P) % 2 else np.vstack([P[:-1:2], P[-1:]]), R[::2] if len(R) % 2 else np.r_[R[:-1:2], R[-1:]]
        if not lod and lv == 3 or kind == 'ginkgo' and lv == 2 and not lod: P, R = P[[0, -1]], R[[0, -1]]
        if lights and lv < 3 and not (lod and lv > 1): lit_tube(g, P, R, ns[lv], lv, rs)
        else: g.tube(P, R, 'bark', ns[lv], caps=False, tint=bark)
    S = leafset(kind); tips = np.array(t.tips); k = int(cards*(.40 if lod else 1)); size = size*(1.5 if lod else 1); I = rs.choice(len(tips), k, replace=k > len(tips)); V, N, U, T, by = {}, {}, {}, {}, {}
    for i in I:
        sh, nm = S[rs.integers(len(S))]; it = item(sh, nm); a, b, c, d = it['uv']; asp = (it.get('w') or 1)/max(it.get('h') or 1, 1e-6); p = tips[i]+rs.normal(0, .06, 3); o = unit(p-t.c); w = size*rs.uniform(.75, 1.25); h = w/np.clip(asp, .5, 2)
        up = unit(np.array([0, 0, .45])+o*1.0+rs.normal(0, .42, 3)); nrm = unit(np.cross(up, unit(rs.normal(0, 1, 3)+(0, 0, .01)))); nrm = nrm if nrm@(o+(0, 0, .3)) > 0 else -nrm; x = unit(np.cross(up, nrm)); y = np.cross(nrm, x); (a, c) = (a, c) if rs.random() < .5 else (c, a); q = np.array([p-x*w/2-y*h*.12, p+x*w/2-y*h*.12, p+x*w/2+y*h*.88, p-x*w/2+y*h*.88]); m = unit(o*.75+nrm*.5+(0, 0, .35)); v = rs.uniform(.72, 1.12)*(.62+.38*min(np.linalg.norm((p-t.c)/(1.7, 1.7, 2.6)), 1.)); L = by.setdefault(sh, [[], [], [], [], []]); n0 = len(L[0])*4; L[0].append(q); L[1].append([(a, b), (c, b), (c, d), (a, d)]); L[2].append(np.tile(m, (4, 1))); L[3].append(np.tile(np.array(tint)*v*(1, rs.uniform(.92, 1.05), 1), (4, 1))); L[4] += [(n0, n0+1, n0+2), (n0, n0+2, n0+3)]
    for sh, L in by.items(): g.add('leaf', np.concatenate(L[0]), L[4], np.concatenate(L[1]), sh, nrm=np.concatenate(L[2]), tint=np.concatenate(L[3]), glow=.9 if lights else 0.)
    if lights: [g.light(p, (1., .66, .33), lights, .5, 'led') for p in ((.45, 0, 1.6), (0, .7, t.H*.45), (0, -.7, t.H*.62), (-.4, 0, t.H*.8))] if not lod else None
    g.caps((0, 0, 0), (0, 0, 2.6), .17)
for v in range(3):
    LIBF[f'ginkgo_{v+1}'] = lambda g, lod, v=v: emit(g, ginkgo(11+v, 8.8-.7*v, 1.85+.12*v, 2.9), 'ginkgo', lod, 640, .52, (1.05, 1.0, .9), bark=(.95, .93, .9))
    LIBF[f'katsura_{v+1}'] = lambda g, lod, v=v: emit(g, spread(31+v, 7.6-.4*v, 2.0, 2.6, 5, (12, 26)), 'katsura', lod, 760, .50, (1.22, 1.15, 1.0), bark=(.85, .82, .8))
    LIBF[f'zelkova_lit_{v+1}'] = lambda g, lod, v=v: emit(g, spread(51+v, 8.6-.5*v, 2.4, 2.8, 6, (20, 36)), 'zelkova', lod, 190, .50, (.95, .9, .8), lights=22., bark=(1.05, 1.03, 1.))
    LIBF[f'zelkova_{v+1}'] = lambda g, lod, v=v: emit(g, spread(71+v, 9.0-.5*v, 2.4, 3.0, 6, (18, 34)), 'zelkova', lod, 700, .52, (1.15, 1.05, .95), bark=(1.05, 1.03, 1.))
def treegrate(g, lod):
    """cast iron grate 1.2 x 1.2 m around a trunk hole, granite frame, soil and leaves in the hole"""
    a, h, r = .6, .012, .23
    for M in (rot('z', k*np.pi/2) for k in range(4)):
        with g(M): g.rbox((-a, a-.05, -.05), (a-.05, a, h+.002), 'metal_dark', .004, skip='z')
    # slats around the hole in two rings
    for k in range(4):
        with g(rot('z', k*np.pi/2)):
            for i in range(9):
                y = -.52+i*.13
                x0 = r+.03 if abs(y) < r else abs(y)*0+.03+max(abs(y)-.0, 0)*1.; x0 = np.sqrt(max((r+.03)**2-y*y, 0)) if abs(y) < r+.03 else abs(y)
                if x0 < a-.08 and lod: g.solidquad((x0, y-.021, h), (a-.05-x0, 0, 0), (0, .042, 0), 'metal_dark')
                elif x0 < a-.08: g.ext([(-.022, -.03), (.022, -.03), (.02, h), (-.02, h)], (x0, y, 0), (a-.05, y, 0), 'metal_dark', caps=True)
    g.lathe([(r+.045, -.03), (r+.045, h), (r, h), (r, -.03)][1 if lod else 0:], 'metal_dark', 20); g.lathe([(r+.4, -.032), (0, -.028)], 'concrete', 12, tint=(.18, .14, .1)); g.solidquad((-a, -a, -.034), (2*a, 0, 0), (0, 2*a, 0), 'concrete', tint=(.18, .14, .1))
LIBF['treegrate'] = treegrate
def treesupport(g, lod):
    """wooden bracing: two posts, cross bar, palm-rope pads (the usual Japanese form)"""
    for s in (-1, 1): g.cyl((0, s*.42, -.1), (0, s*.36, 1.35), .036, 'wood', 9, bev=.004, tint=(.8, .75, .68))
    g.cyl((.05, -.5, 1.22), (.05, .5, 1.22), .032, 'wood', 9, bev=.004, tint=(.8, .75, .68)); g.lathe([(.10, 1.12), (.155, 1.12), (.165, 1.15), (.165, 1.30), (.155, 1.33), (.10, 1.33)], 'fabric', 12, tint=(.3, .2, .11))
    for s in (-1, 1): g.tube([(-.05, s*.38, 1.17), (.1, s*.375, 1.2), (.1, s*.375, 1.25), (-.05, s*.38, 1.27)], .007, 'rubber', 4, caps=False)
LIBF['treesupport'] = treesupport
