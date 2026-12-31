"""The other corners of the 4-chome crossing and the curved twin hall: masses from the city data, facades of own design"""
from lib import *
from railkit import spline, planter
from road import blade, world
SL, SD, GD = 'stone_light', 'stone_dark', 'glass_dark'; PALE = dict(tint=(1.12, 1.08, 1.02)); BZ = dict(tint=(.55, .42, .3)); WHT = dict(tint=(1, 1, 1)); LITE = [(1, .86, .66), (1, .9, .76), (1, .82, .58), (.95, .97, 1)]
def bays(P, step, a=0., b=None):
    """bay lines: every straight or round run cut evenly"""
    b = P.len if b is None else b; k = [a]+[u for u, s in zip(P.U, P.sm) if not s and a+.5 < u < b-.5]+[b]; return np.concatenate([np.linspace(x, y, max(1, int(round((y-x)/step)))+1)[:-1] for x, y in zip(k[:-1], k[1:])]+[[b]])
def ground_z(P, u): p, o, n, t = P.at([u]); return float(ground(p-n*1.2)[0])
def show(q, L, P, a, b, g, h, i, kinds='shop_big shop', y=.35, frame_='brass', fk=BZ, glow=5., col=SL, ck=PALE, pw=.8, foot='granite_rough'):
    """show window between stone posts"""
    x0, x1 = a+pw/2, b-pw/2; lite = LITE[i % 3]
    for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], div(g-.25, h, 1.5), col, 0., **ck); sweep(q, [(.05, g-.25), (.05, g+.5), (0, g+.54)], [u0, u1], foot, caps=False)
    for u, s in ((x0, 1), (x1, -1)):
        for z0, z1 in zip(div(g-.25, h, 1.5)[:-1], div(g-.25, h, 1.5)[1:]): r = [(u, 0, z0), (u, y+.15, z0), (u, y+.15, z1), (u, 0, z1)]; q.quad('solid', r if s > 0 else r[::-1], col, uv=[(0, z0), (y, z0), (y, z1), (0, z1)], **ck)
    zt = h-.55; bar(q, x0, x1, y-.12, y+.1, g-.25, g+.42, foot); bar(q, x0, x1, .06, y+.1, zt, h, col, 'YxX', **ck)
    pane(q, x0, x1, g+.42, zt, y, kinds, i, lite, glow, wide=x1-x0+1)
    for c0, c1, d0, d1 in ((x0, x0+.07, g+.42, zt), (x1-.07, x1, g+.42, zt), (x0+.07, x1-.07, g+.42, g+.5), (x0+.07, x1-.07, zt-.08, zt)): bar(q, c0, c1, y-.1, y, d0, d1, frame_, 'Y', **fk)
    L.append(lamp(world(P, (a+b)/2, -.4, g+2.2), lite, 170, 1., 'spill', dir=[*(-P.at([(a+b)/2])[2][0]), -.45], angle=150))
def doors(q, L, P, a, b, g, h, i, y=.8, pw=.8, col=SL, ck=PALE):
    x0, x1 = a+pw/2, b-pw/2; zt = h-.5
    for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], div(g-.25, h, 1.5), col, 0., **ck)
    for u, s in ((x0, 1), (x1, -1)): r = [(u, 0, g-.25), (u, y+.1, g-.25), (u, y+.1, h), (u, 0, h)]; q.quad('solid', r if s > 0 else r[::-1], col, **ck)
    q.quad('solid', [(x0, y+.1, zt), (x1, y+.1, zt), (x1, 0, zt), (x0, 0, zt)], 'plastic', tint=(1, .86, .66), glow=2.5); bar(q, x0, x1, 0, .1, zt, h, col, 'YxXz', **ck); q.quad('solid', [(x0, 0, g+.012), (x1, 0, g+.012), (x1, y, g+.012), (x0, y, g+.012)], 'granite_rough'); pane(q, x0, x1, g, zt, y, 'lobby', i, (1, .9, .74), 4.5, wide=x1-x0+1); n = 4
    for j in range(n+1): u = min(max(x0+(x1-x0)*j/n, x0+.04), x1-.04); bar(q, u-.04, u+.04, y-.1, y, g, zt, 'brass', 'YzZ', **BZ)
    bar(q, x0, x1, y-.1, y, g+2.5, g+2.6, 'brass', 'YxX', **BZ); bar(q, x0, x1, y-.08, y, g, g+.18, 'brass', 'YxXz', **BZ)
    for j in range(1, n): 
        for s in (-1, 1): u = x0+(x1-x0)*j/n+s*.13; tube(q, [(u, y-.16, g+.75), (u, y-.16, g+1.75)], .018, 'brass', n=5)
    L.append(lamp(world(P, (a+b)/2, .3, h-1.), (1, .86, .66), 200, .5, 'door'))
def canopy(q, L, P, a, b, z, out_=2.0, th=.22, glow=3.):
    """flat metal canopy with a lit underside, hung from rods"""
    us = P.breaks(a, b); sweep(q, [(out_, z), (out_, z+th), (0, z+th+.03)], us, 'brass', **BZ)
    for u0, u1 in zip(us[:-1], us[1:]): q.quad('solid', [(u0, 0, z), (u1, 0, z), (u1, -out_, z), (u0, -out_, z)], 'metal_panel', tint=(.8, .8, .8))
    n = max(1, int((b-a)/1.3))
    for j in range(n): u = a+(b-a)*(j+.5)/n; q.quad('solid', [(u-.42, -.35, z-.007), (u+.42, -.35, z-.007), (u+.42, -out_+.35, z-.007), (u-.42, -out_+.35, z-.007)], 'plastic', tint=(1, .88, .7), glow=glow)
    for u in (a+.4, b-.4): tube(q, [(u, -out_+.2, z+th), (u, 0, z+th+1.5)], .02, 'chrome', n=5)
    L.append(lamp(world(P, (a+b)/2, -out_/2, z-.25), (1, .86, .66), 60*(b-a)**.5, .6, 'canopy'))
def solid_side(m, P, z0, z1, mat, k, step=8.): q = Mesh(); wall(q, 0, P.len, z0, z1, [], mat, du=step, dz=6., extra=P.U, **k); bend(q, P, m)
def roof(m, xy, z, mat='roof', **k):
    from shapely.geometry import Polygon
    flat(m, Polygon(xy).buffer(0), mat, z, **k)
def rnd(i, j, n=7): return ((i*7919+j*104729+i*j*31) % 1000)/1000.
def store():
    """department store: pale stone fins over two floors of show windows"""
    m, L = Mesh(), []; F = [(60.3, -228.5), (23.4, -198.1), (-14.1, -241.1), (-13.3, -252.4), (-6.1, -259.1)]; P = Path(F, smooth=5); U = bays(P, 5.2); g0 = 3.95; H1 = g0+5.0; H2 = g0+9.8; ZT = 43.4; ZP = 46.9; q = Mesh(); flo = np.linspace(H2+.9, ZT, 9); n = len(U)-1; print('store bays', n, U.round(1)); uc = P.U[1]; vis = lambda i: U[i] > uc-22
    for i in range(n):
        a, b = U[i], U[i+1]; g = ground_z(P, (a+b)/2); w = b-a; main = uc <= a < P.U[2]-.1; ent = main and i in ENT(U, P); 
        if not vis(i): grid(q, div(a, b, 3), [g-.2, H1, H2, *flo[::2], ZP], SL, 0., **PALE); continue
        (doors if ent else show)(q, L, P, a, b, g, H1, i)
        # second floor window with bronze frame, thin stone lintel between
        sweep(q, [(0, H1), (.12, H1+.04), (.12, H1+.34), (.02, H1+.4)], [a, b], SL, caps=False, **PALE); h = [(a+.55, b-.55, H1+.75, H2-.55)]; wall(q, a, b, H1+.4, H2, h, SL, du=2.6, dz=2.4, depth=.4, **PALE); x0, x1, z0, z1 = h[0]; window(q, x0, x1, z0, z1, .38, 'brass', nx=3, nz=1, fr=.08, th=.05, room=room('shop_big shop', i+3), light=LITE[(i+1) % 3], glow=3.4, k=BZ)
        sweep(q, [(0, H2), (.2, H2+.06), (.3, H2+.1), (.3, H2+.42), (.06, H2+.5), (0, H2+.9)], [a, b], SL, caps=False, **PALE); bar(q, a+.2, b-.2, -.2, -.1, H2+.52, H2+.58, 'plastic', 'zY', tint=(1, .82, .6), glow=9.)
        # veil: fins of stone, glass between, spandrels
        nf = 3; fw = w/nf
        for j in range(nf):
            x = a+j*fw; d = .55 if j == 0 else .38; tk = .2 if j == 0 else .12
            for z0, z1 in zip([H2+.9, 24., 34.], [24., 34., ZT+.6]): bar(q, x-tk/2, x+tk/2, -d, .3, z0, z1, SL, 'YzZ', **PALE)
            for k, (z0, z1) in enumerate(zip(flo[:-1], flo[1:])):
                lit = rnd(i*3+j, k); gl = 1.3 if lit < .42 else .55 if lit < .68 else .07; pane(q, x+tk/2, x+fw-(.1 if j == nf-1 else .06), z0+.75, z1, .26, 'shop_big' if k < 3 else 'office shop_big', i*3+j+k*5, LITE[(k+i) % 3], gl, wide=fw+1)
        for k, z in enumerate(flo[:-1]): sweep(q, [(-.24, z), (-.12, z), (-.12, z+.72), (-.24, z+.75)], [a, b], GD if k % 2 else 'metal_panel', caps=False, tint=(1, 1, 1) if k % 2 else (.8, .78, .74)); bar(q, a, b, -.02, .3, z+.72, z+.8, 'brass', 'YxX', **BZ)
        sweep(q, [(-.32, ZT-.02), (.0, ZT-.02), (.0, ZT+.5), (.5, ZT+.6), (.6, ZT+.75), (.6, ZT+1.1), (.2, ZT+1.25), (.2, ZP), (-.3, ZP)], [a, b], SL, caps=False, **PALE)
        if i % 2 == 0 and main:                                                     # big prints, flags
            c = (a+b)/2; board(q, c-1.75, c+1.75, H2+5.6, H2+10.85, -.68, .1, 'ads', pick('ads', 4, 6, i//2, top=5), glow=.9, back=(1, .9, .8), skip=''); [tube(q, [(c+s*1.5, -.6, z), (c+s*1.5, .2, z)], .03, 'galvanized', n=4, ends=False) for s in (-1, 1) for z in (H2+6., H2+10.5)]; [L.append(lamp(world(P, c+s*1.2, -2.2, H2+5.2), (1, .92, .82), 140, .1, 'spot', dir=[*(P.at([c])[2][0]*.5), 1], angle=70)) for s in (0,)]
        if main or a >= P.U[2]-.1: flagpole(q, a, H2-.9, i)
        L.append(lamp(world(P, a, -.9, H2+.7), (1, .8, .56), 1500, .1, 'up', dir=[*(P.at([a+.01])[2][0]*.16), 1], angle=56)); L.append(lamp(world(P, (a+b)/2, -.7, ZT-.5), (1, .84, .62), 260, .1, 'up', dir=[*(P.at([a+.01])[2][0]*.5), .8], angle=110))
        if main and not ent: awn(q, a+.45, b-.45, H1-.35, (.07, .16, .13))
    E_ = [i for i in range(n) if i in ENT(U, P)]; canopy(q, L, P, U[E_[0]]-.3, U[E_[-1]+1]+.3, H1+.05, 2.2); c = (U[E_[0]]+U[E_[-1]+1])/2; plate(q, [(c-3.5, -2.24, H1+.34), (c+3.5, -2.24, H1+.34), (c+3.5, -2.24, H1+1.34), (c-3.5, -2.24, H1+1.34)], 'shop', pick('shop', 7, 1.2, 0, 'fascia', top=1), glow=3.); bar(q, c-3.52, c+3.52, -2.23, -2.15, H1+.28, H1+1.36, 'metal_dark', '')
    bend(q, P, m); fp = footprint(building('ba25142e')); roof(m, fp, ZT+.6, tint=(1, 1, 1))
    B = Path([(-6.1, -259.1), (-2.9, -255.6), (-1.7, -256.7), (3.5, -250.9)]); solid_side(m, B, 3.7, ZP, SL, PALE)
    for (x, y, sx, sy, h) in ((30, -232, 7, 5, 3.2), (12, -236, 4, 4, 2.4)): m.box((-sx/2, -sy/2, ZT+.6), (sx/2, sy/2, ZT+.6+h), 'louver', place((x, y, 0), .7), skip='z')
    R_ = [(60.3, -228.5), (46.1, -245.4), (85., -278.), (53.8, -315.2), (23.7, -287.2), (33.3, -275.9), (17.1, -261.9), (3.5, -250.9)][::-1]; solid_side(m, Path(R_), 3.7, 59., 'far_tile', dict(tint=(1, 1, 1)), 12.); roof(m, R_, 59.); solid_side(m, Path([(58., -231.), (6., -252.)]), ZP-1., 59., 'far_tile', dict(tint=(1, 1, 1)), 12.); report(m, 'corner_store'); out('corner_store', m, L)
def ENT(U, P): i = int(np.argmin(np.abs(U-(P.U[1]+P.U[2])/2))); return (i-1, i)
def awn(q, a, b, z, c):
    q.quad('solid', [(a, -1.0, z-.5), (b, -1.0, z-.5), (b, -.02, z), (a, -.02, z)], 'fabric', tint=c); q.quad('solid', [(b, -1.0, z-.507), (a, -1.0, z-.507), (a, -.02, z-.007), (b, -.02, z-.007)], 'fabric', tint=c); plate(q, [(a, -1.0, z-.74), (b, -1.0, z-.74), (b, -1.0, z-.5), (a, -1.0, z-.5)], 'shop', pick('shop', 3, .25, 1, 'awning'), glow=.2, back=c)
    for u, s in ((a, -1), (b, 1)): r = [(u, -.02, z-.007), (u, -1., z-.507), (u, -1., z-.5), (u, -.02, z)]; tube(q, [(u, -1., z-.51), (u, -.02, z-.51)], .012, 'metal_dark', n=4)
def flagpole(q, u, z, i, sheet='race'):
    """banner on a slanting pole, both sides"""
    tube(q, [(u, 0, z+3.1), (u, -1.25, z+3.5)], .025, 'brass', n=5, **BZ); tube(q, [(u, 0, z), (u, -1.2, z)], .02, 'brass', n=5, **BZ); uv = pick(sheet, 1., 3., i, 'flag', top=12)
    if uv is None: uv = pick('shop', .55, 1.6, i, 'flag')
    for s in (-1, 1): p = [(u+s*.006, -.12, z+.02), (u+s*.006, -1.12, z+.02), (u+s*.006, -1.12, z+3.02), (u+s*.006, -.12, z+3.02)]; plate(q, p if s < 0 else [p[1], p[0], p[3], p[2]], sheet, uv, glow=.35)
def report(m, name):
    s, d = course.sd(m.arrays()['solid']['pos']); i = np.clip(s, 0, course.N-1).astype(int); print(name, 'nearest beyond the barrier', np.where(d > 0, d-course.barL[i], -d-course.barR[i]).min().round(2))
def glasstower():
    """tower with a round glass lantern on the corner"""
    m, L = Mesh(), []; F = [(-21.9, -294.8), (-34.7, -283.4), (-40.1, -281.4), (-46., -281.9), (-50.5, -284.), (-61., -295.8)]; P = Path(F, smooth=5); g0 = 4.05; ZT = 61.3; ZP = 64.2; q = Mesh(); C = A(-41.9, -288.6); R = 7.1
    a1, a2 = P.U[1], P.U[4]; U = np.r_[bays(P, 4.3, 0, a1), bays(P, 4.6, a2, P.len)]; flo = [g0, g0+4.8, *np.linspace(g0+8.8, ZT, 13)]
    for i in range(len(U)-1):
        a, b = U[i], U[i+1]
        if a1-.1 < a < a2-.1: continue
        g = ground_z(P, (a+b)/2); show(q, L, P, a, b, g, flo[1], i, col=SD, ck=dict(tint=(1.2, 1.2, 1.25)), frame_='chrome', fk=WHT, pw=.5, foot=SD)
        for k, (z0, z1) in enumerate(zip(flo[1:-1], flo[2:])):
            lit = rnd(i+3, k); gl = 1.7 if lit < .5 else .5 if lit < .72 else .07; sweep(q, [(-.3, z0-.02), (0, z0), (.18, z0+.02), (.18, z0+.1), (.02, z0+.12), (.02, z0+.95), (-.27, z0+1.01)], [a, b], SD, caps=False, tint=(1.2, 1.2, 1.25)); pane(q, a, b, z0+1., z1, .25, 'shop office cafe' if k < 5 else 'cafe office', i*3+k*2, LITE[(k+i) % 4], gl, wide=2.3)
            for j in range(3): x = a+(b-a)*j/3; bar(q, x-.04, x+.04, -.12 if j == 0 else .1, .25, z0+1., z1, 'metal_dark', 'YzZ')
        sweep(q, [(-.3, ZT-.02), (0, ZT), (.3, ZT+.1), (.3, ZT+.6), (0, ZT+.7), (0, ZP), (-.3, ZP)], [a, b], SD, caps=False, tint=(1.2, 1.2, 1.25))
        if i == 0 or i == len(U)-2: x = a if i == 0 else b-.3; bar(q, x, x+.3, -.18, .3, flo[1], ZT, SD, 'zZ', tint=(1.2, 1.2, 1.25))
        if i % 3 == 1: blade(q, L, P, a, flo[2]+.4, flo[3]+1.4, i+4, w=1.)
    bend(q, P, m)
    # the lantern: rings of light, bars, inner screen with a woven pattern
    n = 40; an = np.linspace(0, np.pi*2, n+1); vis = lambda t: np.sin(t) > -.35; ck = dict(tint=(1, 1, 1))
    for k, z in enumerate(np.arange(g0+4.6, ZT+6.6, 3.85)):
        lathe(m, [(R-1.08, z-.01), (R+.05, z-.01), (R+.05, z+.32), (R-1.08, z+.32)], (*C, 0), 'steel_paint', n=n, arc=(-.36, np.pi+.36), **ck); lathe(m, [(R+.055, z+.1), (R+.1, z+.1), (R+.1, z+.2), (R+.055, z+.2)], (*C, 0), 'plastic', n=n, arc=(-.36, np.pi+.36), tint=(1, .9, .74), glow=7.)
    zl = np.arange(g0+4.92, ZT+6.4, 3.85/3)
    for t in np.linspace(-.36, np.pi+.36, 33):
        p = C+R*A(np.cos(t), np.sin(t)); M = place((*p, 0), t); m.box((-.12, -.03, g0+4.9), (.05, .03, ZT+5.6), 'steel_paint', M, skip='zZx', **ck)
    ts = np.linspace(-.36, np.pi+.36, 25); r2 = R-1.0
    for i in range(24):
        for k in range(16):
            z0 = g0+4.92+k*3.85/1; 
            if z0 > ZT+1.8: break
            f = lambda t, z: (*(C+r2*A(np.cos(t), np.sin(t))), z); c = [(1, .66, .3), (1, .8, .52), (1, .56, .22), (1, .9, .72)][(i*3+k*5+(i*k) % 3) % 4]; gl = .9+1.5*rnd(i, k)*(.5+.5*np.sin(i*.52+k*.7)); zm = z0+3.53; tm = (ts[i]+ts[i+1])/2; s = 1 if (i+k) % 2 else -1
            m.quad('solid', [f(ts[i], z0), f(ts[i+1], z0), f(ts[i+1], zm), f(ts[i], zm)], 'plastic', tint=c, glow=gl)
            p, q_ = A(*f(ts[i] if s > 0 else ts[i+1], z0)), A(*f(ts[i+1] if s > 0 else ts[i], zm)); e = A(np.cos(tm), np.sin(tm), 0)*.06; w = A(0, 0, .16); r = [p+e-w, q_+e-w, q_+e+w, p+e+w]; m.quad('solid', r if s > 0 else r[::-1], 'steel_paint', tint=(1, 1, 1), glow=.3)
    lathe(m, [(R-1., ZT+5.9), (R+.1, ZT+5.9), (R+.25, ZT+6.1), (R+.25, ZT+6.5), (R-.6, ZT+6.7), (R-1.2, ZT+6.75), (0, ZT+6.8)], (*C, 0), 'metal_panel', n=n, tint=(.9, .9, .92)); lathe(m, [(R-1.05, ZT-1), (R-1.05, ZT+5.9)], (*C, 0), 'plastic', n=n, tint=(1, .8, .5), glow=1.2)
    # street level under the lantern: round shop with a canopy
    g = ground([C+A(0, 9)])[0]; RP = Path([C+(R-.7)*A(np.cos(t), np.sin(t)) for t in np.linspace(-.2, np.pi+.2, 25)][::-1], smooth=40); q = Mesh(); RP = Path(RP.p[::-1], smooth=40) if RP.nin[12]@(C-RP.p[12]) < 0 else RP
    for i in range(0, 24, 3): a, b = RP.U[i], RP.U[i+3]; pane(q, a, b, g+.1, g+4.3, .1, 'shop_big shop', i, (1, .86, .64), 4.5, wide=9.); bar(q, a-.06, a+.06, -.05, .1, g-.2, g+4.4, 'chrome', 'YzZ')
    sweep(q, [(.08, g-.2), (.08, g+.1), (-.1, g+.12)], RP.U, SD, caps=False); sweep(q, [(-.12, g+4.3), (.0, g+4.3), (.0, g+4.7)], RP.U, 'metal_dark', caps=False); bend(q, RP, m); lathe(m, [(R-1.1, g+4.45), (R+.8, g+4.5), (R+.85, g+4.62), (R+.85, g+4.8), (R-.9, g+4.95)], (*C, 0), 'metal_panel', n=n, arc=(-.36, np.pi+.36), tint=(.9, .9, .92))
    for i in range(9): t = .1+i*(np.pi-.2)/8; p = C+(R+.1)*A(np.cos(t), np.sin(t)); lathe(m, [(0, g+4.478), (.16, g+4.48)], (*p, 0), 'plastic', n=8, tint=(1, .86, .66), glow=14.); 
    for i in range(5): t = .3+i*(np.pi-.6)/4; d = A(np.cos(t), np.sin(t)); L.append(lamp([*(C+d*(R+.2)), g+4.2], (1, .86, .66), 130, .3, 'canopy')); L.append(lamp([*(C+d*(R+1.6)), g+16], (1, .72, .4), 700, 2., 'glow', dir=[*d, -.5], angle=160)); L.append(lamp([*(C+d*(R+1.6)), g+38], (1, .72, .4), 500, 2., 'glow', dir=[*d, -.2], angle=160))
    f = lambda t: C+R*A(np.cos(t), np.sin(t)); solid_side(m, Path([P.p[1], f(.45)]), 3.8, ZP, 'metal_panel', dict(tint=(.5, .52, .55)), 3.); solid_side(m, Path([f(np.pi-.45), P.p[4]]), 3.8, ZP, 'metal_panel', dict(tint=(.5, .52, .55)), 3.)
    fp = footprint(building('40e1deda')); roof(m, fp, ZT+.5); solid_side(m, Path([(-61., -295.8), (-44.8, -310.2)]), 3.8, ZP, 'metal_panel', dict(tint=(.5, .52, .55))); solid_side(m, Path([(-29.3, -303.1), (-21.9, -294.8)]), 18, ZP, 'metal_panel', dict(tint=(.5, .52, .55))); report(m, 'corner_tower'); out('corner_tower', m, L)
def lattice():
    """small jeweller's house: white openwork of petals in front of a lit wall"""
    m, L = Mesh(), []; P = Path([(-24.9, -308.5), (-17.2, -299.3), (-21.9, -295.3)], smooth=5); g0 = 4.05; ZT = 19.2; ZP = 21.0; H1 = g0+4.6; q = Mesh(); k = dict(tint=(1.05, 1.05, 1.05)); uc = P.U[1]
    U = np.r_[np.linspace(0, uc, 4), P.len]
    for i in range(4):
        a, b = U[i], U[i+1]; g = ground_z(P, (a+b)/2)
        (doors if i == 3 else show)(q, L, P, a, b, g, H1, i+2, col='tile_white', ck=WHT, pw=.6)
        grid(q, div(a, b, 1.6), div(H1, ZP-.4, 1.9), 'plastic', .55, tint=(1, .86, .68), glow=1.5)
    sweep(q, [(-.55, H1), (.12, H1), (.12, H1+.16), (-.55, H1+.2)], U, 'steel_paint', caps=False, **k); sweep(q, [(-.55, ZP-.4), (.12, ZP-.4), (.12, ZP), (-.6, ZP)], U, 'steel_paint', caps=False, **k)
    c = 1.03; nz = int((ZP-.4-H1-.2)/(c*.87)); zz = (ZP-.4-H1-.2)/nz                    # honeycomb of rings with petals between: the own pattern
    for i in range(2):
        a, b = (0, uc) if i == 0 else (uc, P.len); n = max(1, int(round((b-a)/c))); w = (b-a)/n
        for r in range(nz):
            for j in range(n+(r % 2)):
                x = a+w*(j+(0 if r % 2 else .5)); z = H1+.2+zz*(r+.5); R = min(w, zz)*.5
                full = not (x-R < a-.01 or x+R > b+.01); a0, a1 = (np.pi, -np.pi) if full else ((np.pi/2, -np.pi/2) if x-R < a-.01 else (np.pi*1.5, np.pi/2)); ns = 12 if full else 6; ri = R*(.62+.16*np.sin(r*1.3+j*2.1))
                ring(q, x, z, ri, R*1.04, a0, a1, ns, k)
    bend(q, P, m); q = Mesh(); solid_side(m, Path([(-21.9, -295.3), (-29.7, -304.5)]), 3.8, ZP, 'tile_white', WHT); roof(m, P.p.tolist()+[(-29.7, -304.5)], ZP-.5)
    for u in (1.5, 5., 9., 13.5, 16.5): d = -P.at([u])[2][0]; [L.append(lamp(world(P, u, -1.6, z), (1, .84, .62), 260, 1.4, 'glow', dir=[*d, -.3], angle=160)) for z in (H1+3., H1+10)]
    c_ = P.U[1]+(P.len-P.U[1])/2; q = Mesh(); board(q, c_-1.5, c_+1.5, H1-.5, H1+.1, -.2, .14, 'shop', pick('shop', 3., .6, 12, 'fascia'), glow=2.4, skip=''); bend(q, P, m); report(m, 'corner_lattice'); out('corner_lattice', m, L)
def ring(q, x, z, r0, r1, a0, a1, n, k):
    t = np.linspace(a0, a1, n+1); C, S = np.cos(t), np.sin(t); o = n+1; I = np.arange(n)
    for (ra, ya), (rb, yb), nn in (((r0, .16), (r0, -.03), (-1, 0)), ((r0, -.03), (r1, -.1), (0, -1))):
        V = np.r_[np.c_[x+ra*C, np.full(o, ya), z+ra*S], np.c_[x+rb*C, np.full(o, yb), z+rb*S]]; N = np.c_[nn[0]*C, np.full(o, float(nn[1])), nn[0]*S]; q.add('solid', V, np.r_[np.c_[I, I+1, I+1+o], np.c_[I, I+1+o, I+o]], V[:, [0, 2]], 'steel_paint', nrm=np.r_[N, N], **k)
def twin():
    """curved twin hall: stone and mirror glass bands, tall passage between the two halves"""
    m, L = Mesh(), []; F = [(-288.3, 48.8), (-299., -1.3), (-294., -6.9), (-286., -13.5), (-277.5, -17.8), (-262.2, -22.7), (-253.6, -24.4), (-239.3, -26.3), (-227.9, -26.1), (-211.1, -20.4), (-200.3, 29.5)]
    f = A(*F); arc = spline(f[1:10], 2.2); P = Path([f[0], *arc, f[10]], smooth=16); g0 = 3.55; uA = P.near((-262.2, -22.7)); uB = P.near((-249.5, -24.9)); U1, U2 = P.U[1], P.U[-2]; H1 = g0+5.4; H2 = g0+11.; TOP = lambda u: 76.4 if u < (uA+uB)/2 else 88.2; print('twin', P.len, U1, uA, uB, U2); st = dict(tint=(1.05, 1., .95)); q = Mesh()
    zones = [(U1-24, U1), (U1, uA), (uB, U2), (U2, U2+24)]
    for zi, (za, zb) in enumerate(zones):
        U = np.linspace(za, zb, max(2, int(round((zb-za)/(6.6 if zi in (1, 2) else 8.))))+1); top = TOP((za+zb)/2)
        for i in range(len(U)-1):
            a, b = U[i], U[i+1]; g = ground_z(P, (a+b)/2); k0 = i+zi*7
            grid(q, [a, a+.5], div(g-.25, H1, 1.8), SL, 0., **st); grid(q, [b-.5, b], div(g-.25, H1, 1.8), SL, 0., **st)
            pane(q, a+.5, b-.5, g+.35, H1-.7, .4, 'shop_big shop', k0, LITE[k0 % 3], 4.4, wide=3.2); bar(q, a+.5, b-.5, .2, .45, g-.25, g+.35, SD, 'YxXz'); bar(q, a+.5, b-.5, .1, .45, H1-.7, H1, SL, 'YxX', **st)
            for u, s in ((a+.5, 1), (b-.5, -1)): r = [(u, 0, g-.2), (u, .4, g-.2), (u, .4, H1), (u, 0, H1)]; q.quad('solid', r if s > 0 else r[::-1], SL, **st)
            for j in range(3): u = a+.5+(b-a-1)*j/2; u = min(max(u, a+.54), b-.54); bar(q, u-.04, u+.04, .3, .4, g+.35, H1-.7, 'chrome', 'YzZ')
            L.append(lamp(world(P, (a+b)/2, -.4, g+2.4), LITE[k0 % 3], 200, 1., 'spill', dir=[*(-P.at([(a+b)/2])[2][0]), -.4], angle=150))
            sweep(q, [(0, H1), (1.5, H1+.05), (1.5, H1+.3), (0, H1+.4)], P.breaks(a, b), 'metal_panel', caps=False, tint=(.8, .8, .8)); q.quad('solid', [(a+.6, -.3, H1-.0), (b-.6, -.3, H1-.0), (b-.6, -1.2, H1+.025), (a+.6, -1.2, H1+.025)], 'plastic', tint=(1, .88, .7), glow=2.2)
            pane(q, a+.3, b-.3, H1+1., H2-.7, .3, 'shop_big shop cafe', k0*3+1, LITE[(k0+1) % 3], 2.6, wide=3.); grid(q, P.breaks(a, b, 3.4), [H1+.4, H1+1.], SL, 0., **st); grid(q, P.breaks(a, b, 3.4), [H2-.7, H2+.2], SL, 0., **st); grid(q, [a, a+.3], [H1+1, H2-.7], SL, 0., **st); grid(q, [b-.3, b], [H1+1, H2-.7], SL, 0., **st)
            # body: bands of stone and glass, slender fins; the left half has upright bands, the right half level ones
            fz = np.linspace(H2+.2, top-7.5, int(round((top-7.7-H2)/4.4))+1); n = 2
            for kf, (z0, z1) in enumerate(zip(fz[:-1], fz[1:])):
                lit = rnd(k0, kf); gl = 1.7 if lit < .38 else .5 if lit < .6 else 0.
                if zi < 2:
                    e = (b-a)*.2; grid(q, [a, a+e], [z0, z1], SL, -.06, **st)
                    if gl: pane(q, a+e, b, z0+1.1, z1, .14, 'office shop_big', k0+kf*3, LITE[(kf+k0) % 4], gl, wide=2.7); q.quad('solid', [(a+e, .14, z0), (b, .14, z0), (b, .14, z0+1.1), (a+e, .14, z0+1.1)], GD)
                    else: q.quad('solid', [(a+e, .14, z0), (b, .14, z0), (b, .14, z1), (a+e, .14, z1)], GD)
                    bar(q, a+e, b, .05, .14, z0+1.05, z0+1.13, 'metal_panel', 'YxX')
                else:
                    sweep(q, [(-.2, z0-.02), (.05, z0-.02), (.05, z0+1.5), (-.2, z0+1.56)], P.breaks(a, b), SL, caps=False, **st)
                    if gl: pane(q, a, b, z0+1.55, z1, .14, 'office shop_big', k0+kf*3, LITE[(kf+k0) % 4], gl, wide=3.3)
                    else: q.quad('solid', [(a, .14, z0+1.55), (b, .14, z0+1.55), (b, .14, z1), (a, .14, z1)], GD)
            zb0, zt0 = H2+.2, top-7.5
            for j in range(1, 5) if zi < 2 else range(0, 4): x = a+(b-a)*(.2+.2*(j-1) if zi < 2 else j/4); bar(q, x-.05, x+.05, -.18, .14, zb0, zt0, 'metal_panel', 'YzZ', tint=(.9, .92, .95))
            if zi < 2: r = [(a+(b-a)*.2, -.06, zb0), (a+(b-a)*.2, .14, zb0), (a+(b-a)*.2, .14, zt0), (a+(b-a)*.2, -.06, zt0)]; q.quad('solid', r[::1], SL, **st)
            sweep(q, [(-.2, zt0-.02), (.3, zt0-.02), (.3, zt0+.5), (.1, zt0+.6), (.1, top-.8), (.45, top-.7), (.45, top), (-.3, top)], P.breaks(a, b), SL, caps=False, **st); bar(q, a+.3, b-.3, -.24, -.12, zt0+.62, zt0+.7, 'plastic', 'zY', tint=(1, .85, .66), glow=7.)
            L.append(lamp(world(P, (a+b)/2, -1.1, H2+.3), (1, .84, .62), 1300, .1, 'up', dir=[*(P.at([(a+b)/2])[2][0]*.12), 1], angle=60))
    for zi, (za, zb) in enumerate(zones):                                         # half columns, shop names, blades of light, planters
        U = np.linspace(za, zb, max(2, int(round((zb-za)/(6.6 if zi in (1, 2) else 8.))))+1)
        for i, u in enumerate(U):
            g = ground_z(P, u); lathe(q, [(.52, g-.2), (.52, g+.3), (.44, g+.36), (.42, H1-.7), (.5, H1-.6), (.54, H1-.4), (.54, H1)], (u, .05, 0), SL, n=10, arc=(-np.pi, 0), **st)
            if i < len(U)-1:
                a, b = u, U[i+1]; c = (a+b)/2; uv = pick('shop', 3.6, .6, i*3+zi*5, 'fascia', top=14); w_ = 1.9; board(q, c-w_, c+w_, H1+.36, H1+.98, -1.42, .09, 'shop', uv, glow=2.2, skip=''); 
                for j in (-1, 1): q.box((c+j*1.5-.02, -1.36, H1+.3), (c+j*1.5+.02, -1.32, H1+.5), 'galvanized', skip='zZ')
                for j in range(1, 4): x = a+.3+(b-a-.6)*j/4; bar(q, x-.04, x+.04, .14, .3, H1+1., H2-.7, 'chrome', 'YzZ')
                bar(q, a+.3, b-.3, .12, .3, H1+2.1, H1+2.18, 'chrome', 'YxX'); tube(q, [(a+.35, -.1, H1+1.95), (b-.35, -.1, H1+1.95)], .03, 'chrome', n=5)
                for j in range(4): x = a+.35+(b-a-.7)*j/3; tube(q, [(x, -.1, H1+.95), (x, -.1, H1+1.95)], .018, 'chrome', n=4, ends=False)
                for j in range(2): x = a+1.4+(b-a-2.8)*j; lathe(q, [(.2, 0), (.27, .42), (.22, .44), (0, .4)], (x, -.7, g), SD, n=10)
    # the passage: arched portal, glass bridges, banners of invented theatres
    w = uB-uA; q2 = Mesh(); c = (uA+uB)/2; g = ground_z(P, c); a, b = uA, uB; xj = 1.1; hr = (w-2*xj)/2; zs = g+13.; wall(q, a, b, g-.25, zs+hr+3., [(a+xj, b-xj, g-.24, zs, 'arch')], SL, y=-.35, du=2.2, dz=2.4, depth=1.2, **st); arch_mould(q, c, zs, hr, [(0, .35), (0, .6), (.35, .7), (.6, .6), (.7, .35)], SL, n=20, **st)
    for u, s in ((a, -1), (b, 1)): r = [(u, -.35, g-.25), (u, .2, g-.25), (u, .2, zs+hr+3.), (u, -.35, zs+hr+3.)]; q.quad('solid', r[::-1] if s < 0 else [(u, .2, g-.25), (u, -.35, g-.25), (u, -.35, zs+hr+3.), (u, .2, zs+hr+3.)][::-1], SL, **st)
    q.quad('solid', [(a, -.35, zs+hr+3.), (b, -.35, zs+hr+3.), (b, .3, zs+hr+3.), (a, .3, zs+hr+3.)], SL, **st); D = 34.
    for y0, y1 in zip(div(.8, D, 5.)[:-1], div(.8, D, 5.)[1:]):                      # inside of the passage: shop fronts, lamps, floor
        for u, s in ((a+xj-.4, 1), (b-xj+.4, -1)):
            for z0, z1, mt, gl in ((g-.1, g+.5, SD, 0), (g+4.2, g+5.4, SL, .1), (g+9.4, g+10.4, SL, .1), (g+13.6, 60., 'metal_panel', .06)): r = [(u, y0, z0), (u, y1, z0), (u, y1, z1), (u, y0, z1)]; q.quad('solid', r if s > 0 else r[::-1], mt, tint=st['tint'], glow=gl)
            for z0, z1, gl in ((g+.5, g+4.2, 4.), (g+5.4, g+9.4, 2.6), (g+10.4, g+13.6, 1.8)): r = [(u, y0+.12, z0), (u, y1-.12, z0), (u, y1-.12, z1), (u, y0+.12, z1)]; r = r if s > 0 else [r[1], r[0], r[3], r[2]]; nm = room('shop shop_big cafe', int(y0*3+z0*5+s)); q.quad('glass', r, nm, tint=LITE[int(y0) % 3], glow=gl, size=(y1-y0-.24, z1-z0))
    q.quad('solid', [(a+xj-.4, .8, g+.012), (b-xj+.4, .8, g+.012), (b-xj+.4, D, g+.012), (a+xj-.4, D, g+.012)], 'paving_granite', tint=(1, 1, 1)); q.quad('solid', [(a+xj-.4, D, g), (b-xj+.4, D, g), (b-xj+.4, D, g+30), (a+xj-.4, D, g+30)], 'stone_warm', glow=.25); pane(q, a+xj+1, b-xj-1, g+.1, g+4.4, D-.1, 'lobby', 0, (1, .9, .74), 3.5)
    for i, y in enumerate((9., 18., 27.)): z = g+10.4+4.6*(i % 2); q.box((a+xj-.4, y, z), (b-xj+.4, y+2.6, z+.45), 'metal_panel', skip='xX', tint=(1, .97, .92), glow=.25); q.quad('solid', [(a+xj, y+1.6, z-.006), (b-xj, y+1.6, z-.006), (b-xj, y+1., z-.006), (a+xj, y+1., z-.006)], 'plastic', tint=(1, .86, .66), glow=7.); tube(q, [(a+xj-.4, y+.05, z+1.5), (b-xj+.4, y+.05, z+1.5)], .04, 'chrome', n=4, ends=False)
    q.quad('solid', [(a+xj-.4, D, g+30), (b-xj+.4, D, g+30), (b-xj+.4, .8, g+30), (a+xj-.4, .8, g+30)], 'metal_panel', tint=(1, .97, .92), glow=.35)
    for y in (3., 10., 18., 26.): L.append(lamp(world(P, c, y, g+9.8), (1, .87, .68), 700, .6, 'inner'))
    top = 76.4; fz = np.arange(zs+hr+3., top-4, 4.4)                                 # glass joint above the portal
    for z0 in fz: q.quad('solid', [(a, .9, z0), (b, .9, z0), (b, .9, z0+4.4), (a, .9, z0+4.4)], 'plastic', tint=(1, .85, .62), glow=.55); bar(q, a, b, .5, .9, z0, z0+.4, 'metal_panel', 'YxX'); [bar(q, a+w*j/6-.04, a+w*j/6+.04, .6, .9, z0+.4, z0+4.4, 'steel_paint', 'YzZ') for j in range(1, 6)]
    for u, s in ((a, 1), (b, -1)): r = [(u, -.1, zs+hr+3.), (u, .9, zs+hr+3.), (u, .9, 80.), (u, -.1, 80.)]; q.quad('solid', r if s > 0 else r[::-1], SL, **st)
    for i, (u, kind) in enumerate(((uA-3.4, 'theatre'), (uA-10., 'exhibition'), (uB+3.4, 'fashion'), (uB+10., 'theatre'), (uB+23.2, 'perfume'), (U1+10., 'piano'))):
        z0 = H2+3.; h = 4.6*1.45; uv = pick('ads', 3., 4.2, 0, word=kind)
        board(q, u-2.3, u+2.3, z0, z0+h, -.95, .16, 'ads', uv, glow=2.4, back=(.8, .3, .2), skip=''); [q.box((u+e-.04, -.8, z), (u+e+.04, .1, z+.08), 'galvanized', skip='yY') for e in (-1.8, 1.8) for z in (z0+.6, z0+h-.8)]; L.append(lamp(world(P, u, -2., z0+h/2), (1, .9, .8), 120, 1.6, 'sign'))
    zf = g+6.1; uv = pick('shop', 8, 1.2, 0, 'fascia', top=2); q.box((c-4.2, -1.9, zf), (c+4.2, -.35, zf+.3), 'metal_dark', skip='Y'); board(q, c-4., c+4., zf+.3, zf+1.5, -1.85, .3, 'shop', uv, glow=3., skip='')     # marquee of the theatres
    for j in range(28): x = c-4.1+8.2*j/27; q.quad('solid', [(x-.05, -1.906, zf+.1), (x+.05, -1.906, zf+.1), (x+.05, -1.906, zf+.2), (x-.05, -1.906, zf+.2)], 'plastic', tint=(1, .84, .6), glow=16.)
    q.quad('solid', [(c-4., -.5, zf-.006), (c+4., -.5, zf-.006), (c+4., -1.8, zf-.006), (c-4., -1.8, zf-.006)], 'plastic', tint=(1, .88, .7), glow=5.); L.append(lamp(world(P, c, -1.2, zf-.3), (1, .86, .66), 400, 1., 'canopy'))
    for j, x in enumerate((c-3.1, c, c+3.1)): tube(q, [(x, 5., g), (x, 5., g+1.0)], .025, 'brass', n=5); lathe(q, [(.17, 0), (.17, .02), (.03, .04)], (x, 5., g), 'brass', n=10)
    bend(q, P, m)
    for u0, u1 in ((0, U1-24), (U2+24, P.len)): solid_side(m, Path([P.at([u0])[0][0], P.at([u1])[0][0]]), 3.2, 76.4, 'far_strip', dict(tint=(1, 1, 1)))
    solid_side(m, Path([(-200.3, 29.5), (-248.1, 40.2), (-288.3, 48.8)]), 3.2, 76.4, 'far_strip', dict(tint=(1, 1, 1))); roof(m, [*P.p[1:-1], (-200.3, 29.5), (-248.1, 40.2), (-288.3, 48.8)], 72.); report(m, 'twinhall'); out('twinhall', m, L)
if __name__ == '__main__': [globals()[w]() for w in (sys.argv[1:] or ['store', 'glasstower', 'lattice', 'twin'])]
