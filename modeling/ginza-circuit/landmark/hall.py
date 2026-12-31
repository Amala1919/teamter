"""Glass hall along the lane: 200 m long lens, glass wall with fins and cables, real space behind it (galleries, ramps, keel roof). The panes themselves are a separate optional file."""
from lib import *
from railkit import spline
WH = dict(tint=(1, 1, 1)); ST = 'steel_paint'; SD = 'stone_dark'; IN = dict(tint=(1, .97, .92))
LANE = [(-170.2, 248.8), (-145.4, 268.4), (-117.2, 299.1), (-100.3, 320.), (-82.9, 347.3), (-71.3, 366.8), (-59.3, 393.5), (-47., 429.3), (-43.6, 440.)]
G0 = 2.95; ZW = 34.6; ZR = 58.4; m = Mesh(); L = []; panes = Mesh()
P = Path(spline(LANE, 2.5), smooth=60); N = len(P.l); TS = Path([*spline([(-154.5, 307.), (-165.3, 281.8), (-172.1, 260.8)], 2.9), (-170.2, 248.8)], smooth=22); TN = Path([(-43.6, 440.), (-53., 443.), *spline([(-56.3, 432.5), (-64.3, 425.9), (-85.7, 406.1)], 2.9)], smooth=22); print('panels', N, len(TS.l), len(TN.l), 'length', P.len)
LV = [G0+1.05, G0+3.6, *np.arange(G0+6.2, ZW-.6, 2.6)]                             # cross bars
def curtain(P, near=True):
    q = Mesh(); U = P.U; n = len(P.l); L_ = P.len; g = [float(ground([P.p[i]-P.nin[min(i, n-1)]*.8])[0]) for i in range(n+1)]
    for i in range(n):
        a, b = U[i], U[i+1]; w = b-a; gg = min(g[i], g[i+1])-.2
        sweep(q, [(.1, gg), (.1, G0+.78), (.13, G0+.8), (.13, G0+.9), (-.35, G0+.92)], [a, b], SD, caps=False, tint=(1, 1, 1)); q.quad('solid', [(b, .35, gg+.3), (a, .35, gg+.3), (a, .35, G0+.92), (b, .35, G0+.92)], SD)
        for z in LV: q.box((a+.03, -.03, z-.03), (b-.03, .03, z+.03), ST, skip='xX' if near else 'xXZ', **WH)
        if near or i % 2 == 0:
            for z0, z1 in zip(LV[:-1], LV[1:]):
                if z0 < 20: tube(q, [(a+.03, -.05, (z0+z1)/2), (b-.03, -.05, (z0+z1)/2)], .011, 'chrome', n=3, ends=False)
        q.quad('solid', [(a+.03, -.02, G0+.92), (b-.03, -.02, G0+.92), (b-.03, -.02, G0+1.02), (a+.03, -.02, G0+1.02)], 'metal_dark')
        sweep(q, [(.0, ZW-.6), (.18, ZW-.55), (.18, ZW+.35), (0, ZW+.4)], [a, b], 'metal_panel', caps=False, tint=(.9, .92, .95)); q.quad('solid', [(b, .3, ZW-.6), (a, .3, ZW-.6), (a, .3, ZW+.4), (b, .3, ZW+.4)], 'metal_panel', tint=(.9, .92, .95))
        for z0, z1 in zip([G0+1.02, *LV[1::2]], [*LV[1::2], ZW-.6]): panes.add('glass', [(*x, z) for x, z in ((P.p[i], z0), (P.p[i+1], z0), (P.p[i+1], z1), (P.p[i], z1))], [(0, 1, 2), (0, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'room:clear', size=(w, z1-z0))
        # floor light in the ledge
        if i % 2 == 0: q.box(((a+b)/2-.12, -.115, G0+.905), ((a+b)/2+.12, -.045, G0+.935), 'plastic', skip='z', tint=(1, .8, .55), glow=10.)
    zs = [G0+.92, G0+4, G0+8.5, G0+14, G0+22, ZW-.55]
    for i in range(n+1):
        u = min(max(U[i], .03), L_-.03)
        for z0, z1 in zip(zs[:-1], zs[1:]): q.box((u-.028, -.3, z0), (u+.028, .12, z1), ST, skip='zZ', **WH)
        if near:
            for s in (-1, 1): q.quad('solid', [(u+.034, -.292, zs[0]+.02), (u+.034, -.25, zs[0]+.02), (u+.034, -.25, ZW-.6), (u+.034, -.292, ZW-.6)] if s > 0 else [(u-.034, -.25, zs[0]+.02), (u-.034, -.292, zs[0]+.02), (u-.034, -.292, ZW-.6), (u-.034, -.25, ZW-.6)], 'chrome')
            for z in LV[1:6]: q.box((u-.05, -.075, z-.05), (u+.05, -.03, z+.05), 'chrome', skip='Y'); tube(q, [(u, -.27, z+.32), (u, -.06, z+.03)], .012, 'chrome', n=3, ends=False)
    bend(q, P, m)
curtain(P); curtain(TS, False); curtain(TN, False)
# ---- inside, part 1: strips along the lane (y = metres behind the glass) ----
def strip(q, u0, u1, y0, y1, z0, z1, mat, k=IN, ends=False, zu=None): 
    for a, b in zip(P.breaks(u0, u1)[:-1:2], np.r_[P.breaks(u0, u1)[2::2], u1] if len(P.breaks(u0, u1)) % 2 == 0 else P.breaks(u0, u1)[2::2]): q.box((a, y0, z0), (b, y1, z1), mat, skip='xX', **k)
q = Mesh(); fl = Mesh(); cols = P.U[3::4]
for a, b in zip(P.U[:-1:2], P.U[2::2]):
    for y0, y1 in ((.35, 5.), (5., 11.)): fl.quad('solid', [(a, y0, G0+.02), (b, y0, G0+.02), (b, y1, G0+.02), (a, y1, G0+.02)], 'paving_granite', uv=[(a, y0), (b, y0), (b, y1), (a, y1)], tint=(1, .98, .95), glow=.06)
GAL = [G0+5.1+i*4.5 for i in range(6)]
for j, z in enumerate(GAL):
    strip(q, 6, P.len-6, 7.2, 10.6, z-.34, z, 'plaster', dict(tint=(1, .97, .92), glow=.32)); strip(q, 6, P.len-6, 7.06, 7.2, z-.42, z+.06, ST, dict(tint=(1, 1, 1), glow=.1))
    for i, (a, b) in enumerate(zip(P.U[2:-3:2], P.U[4:-1:2])):
        for y in ((8.0, 9.6) if j < 3 else (8.8,)): q.quad('solid', [(a+.5, y+.07, z-.346), (b-.5, y+.07, z-.346), (b-.5, y-.07, z-.346), (a+.5, y-.07, z-.346)], 'plastic', tint=(1, .8, .55), glow=9.)
        for h in (.55, 1.05): tube(q, [(a, 7.12, z+h), (b, 7.12, z+h)], .022, 'chrome', n=3, ends=False)
        q.box((a-.02, 7.1, z), (a+.02, 7.15, z+1.06), 'chrome', skip='zZ')
    # back of the galleries: lit rooms and doors, some open to the hall
    for i, (a, b) in enumerate(zip(P.U[4:-5:4], P.U[8:-1:4])):
        if (i*5+j*3) % 7 in (0, 3): 
            q.quad('solid', [(a, 10.6, z), (b, 10.6, z), (b, 10.6, z+4.16), (a, 10.6, z+4.16)], 'wood' if (i+j) % 2 else 'stone_warm', tint=(1, .95, .88), glow=.28)
            q.box((a+1.0, 10.52, z), (a+3.2, 10.6, z+2.5), 'metal_dark', skip='Yz'); q.quad('solid', [(a+1.06, 10.51, z+.03), (a+3.14, 10.51, z+.03), (a+3.14, 10.51, z+2.44), (a+1.06, 10.51, z+2.44)], 'wood', tint=(.7, .5, .4), glow=.12)
for u in cols: lathe(q, [(.3, G0), (.26, G0+.1), (.24, GAL[-1])], (u, 7.6, 0), ST, n=8, tint=(1, 1, 1), glow=.12)
# ground floor: walls, desks, light boxes, benches
for i, (a, b) in enumerate(zip(P.U[3:-4:5], P.U[8:-1:5])):
    k = i % 4
    if k in (0, 1): 
        q.quad('solid', [(a, 10.6, G0), (b, 10.6, G0), (b, 10.6, GAL[0]-.34), (a, 10.6, GAL[0]-.34)], 'stone_warm', tint=(1, .97, .92), glow=.35)
        for j in range(3): x = a+1.6+j*3.6; board(q, x, x+2.2, G0+.7, G0+3.7, 10.42, .16, 'ads', pick('ads', 2.2, 3., i*3+j, 'poster'), glow=2.6, back=(1, .9, .75))
    if k == 2:
        c = (a+b)/2; q.box((c-2.4, 6.4, G0), (c+2.4, 7.3, G0+1.05), 'wood', skip='z', tint=(.9, .7, .5)); q.box((c-2.45, 6.3, G0+1.05), (c+2.45, 7.4, G0+1.12), 'stone_light', tint=(1, .97, .92)); q.box((c-2.2, 8.6, G0), (c+2.2, 8.8, G0+3.1), 'stone_dark', skip='z'); plate(q, [(c-1.6, 8.59, G0+2.1), (c+1.6, 8.59, G0+2.1), (c+1.6, 8.59, G0+2.6), (c-1.6, 8.59, G0+2.6)], 'shop', pick('shop', 3.6, .6, 9, 'fascia'), glow=2.)
        for x in (-1.6, 0, 1.6): lathe(q, [(.02, G0+2.2), (.16, G0+2.25), (.18, G0+2.4), (.05, G0+2.5), (.01, G0+4.7)], (c+x, 6.85, 0), 'plastic', n=8, tint=(1, .82, .6), glow=6.)
    if k == 3:
        for x in np.arange(a+1.5, b-1, 3.): q.box((x-.9, 5.2, G0+.36), (x+.9, 5.75, G0+.46), 'wood', tint=(.9, .7, .5)); [q.box((x+s*.7-.04, 5.25, G0), (x+s*.7+.04, 5.7, G0+.36), 'chrome', skip='zZ') for s in (-1, 1)]
bend(fl, P, m); bend(q, P, m)
def W(u, y, z): p, o, n, t = P.at([u]); return [*(p[0]+o[0]*y), z]
for i, u in enumerate(np.arange(8, P.len-4, 12.)):
    d = -P.at([u])[2][0]; L.append(lamp(W(u, 1.0, G0+5.), (1, .83, .62), 900, 1.6, 'spill', dir=[*d, -.45], angle=150)); L.append(lamp(W(u, 5., G0+4.4), (1, .84, .64), 260, .5, 'inner'))
    if i % 2: L.append(lamp(W(u, 1., G0+16.), (1, .83, .62), 900, 2., 'spill', dir=[*d, -.5], angle=150)); L.append(lamp(W(u, 6., G0+13), (1, .84, .64), 500, .6, 'inner'))
# ---- part 2: the tall lens behind ----
EAST = [(-168.9, 265.1), (-156.7, 275.5), (-141.9, 289.7), (-126.6, 306.4), (-107.7, 330.5), (-91.2, 356.), (-75.9, 385.), (-65.9, 408.2), (-59.4, 427.)]; WEST = [(-168.9, 265.1), (-163.7, 281.2), (-152.9, 306.3), (-140.1, 331.9), (-123.3, 357.9), (-103.9, 383.7), (-84.6, 405.), (-63.2, 424.7), (-59.4, 427.)]
def par(pts, n): p = A(*pts); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]/1; l /= l[-1]; from scipy.interpolate import PchipInterpolator as I; t = np.linspace(0, 1, n); return np.c_[I(l, p[:, 0])(t), I(l, p[:, 1])(t)]
nr = 41; e_, w_ = par(EAST, nr), par(WEST, nr); mid = (e_+w_)/2; wid = np.linalg.norm(e_-w_, axis=1); K = dict(tint=(1, .97, .92), glow=.34); wm = wid.max()
fl2 = Mesh()
for i in range(nr-1):                                                             # floor of the hall, roof skin with light bands
    for f0, f1 in ((0, .5), (.5, 1)):
        c = [e_[i]*(1-f0)+w_[i]*f0, e_[i]*(1-f1)+w_[i]*f1, e_[i+1]*(1-f1)+w_[i+1]*f1, e_[i+1]*(1-f0)+w_[i+1]*f0]; up = np.cross(np.r_[c[1]-c[0], 0], np.r_[c[2]-c[0], 0])[2] > 0; c = c if up else c[::-1]; m.quad('solid', [(*x, G0+.02) for x in c], 'paving_granite', uv=[tuple(x) for x in c], glow=.08); m.quad('solid', [(*x, ZR) for x in c[::-1]], 'metal_panel', uv=[tuple(x) for x in c[::-1]], tint=(1, .97, .92), glow=.16); m.quad('solid', [(*x, 60.5) for x in c], 'roof', uv=[tuple(x) for x in c])
a5 = [P.at([u])[0][0]+P.at([u])[1][0]*11. for u in P.U]                          # floor between the wing and the lens
for i in range(1, nr-1):                                                          # ribs like the frames of a hull
    if wid[i] < 3: continue
    dp = 9.5*(wid[i]/wm)**.8; t = np.linspace(0, 1, 13); xy = e_[i]+(w_[i]-e_[i])*t[:, None]; lo = ZR-.5-dp*(1-(2*t-1)**2)**.75; hi = ZR-.35-.12*dp*(1-(2*t-1)**2); d = (w_[i]-e_[i])/wid[i]; n = A(-d[1], d[0]); M = frame(e_[i], w_[i]); X = t*wid[i]; r = Mesh()
    for x0, x1, a, b in zip(X[:-1], X[1:], lo[:-1], lo[1:]):
        h = .42; q4 = [(x0, a), (x1, b), (x1, b+h), (x0, a+h)]
        for s in (-1, 1): p4 = [(x, s*.09, z) for x, z in q4]; r.quad('solid', p4 if s < 0 else p4[::-1], ST, **K)
        r.quad('solid', [(x0, .16, a), (x1, .16, b), (x1, -.16, b), (x0, -.16, a)], ST, **K)
    for j in range(2, 11, 2): tube(r, [(X[j], 0, lo[j]+.4), (X[j], 0, ZR)], .05, ST, n=4, ends=False, **K); tube(r, [(X[j], 0, lo[j]+.4), (X[j-1] if j < 6 else X[j+1], 0, ZR)], .035, ST, n=3, ends=False, **K)
    m.join(r, M)
for f in (.16, .33, .5, .67, .84):                                                # keel tubes from end to end
    y = e_*(1-f)+w_*f; dp = 9.5*(wid/wm)**.8; z = ZR-.4-dp*(1-(2*f-1)**2)**.75; tube(m, np.c_[y, z][1:-1], .42 if f == .5 else .24, ST, n=8 if f == .5 else 5, ends=False, **K)
for i in (10, 30):                                                                 # the two great columns
    zt = ZR-9.5*(wid[i]/wm)**.8-.6; h = zt-G0; lathe(m, [(1.1*np.sin(np.pi*(.18+.64*v))+.35, G0+h*v) for v in np.linspace(0, 1, 13)], (*mid[i], 0), ST, n=18, tint=(1, .97, .92), glow=.22)
    for k in range(8): b = k*np.pi/4; tube(m, [(*(mid[i]+.8*A(np.cos(b), np.sin(b))), zt-1.), (*(mid[i]+4.*A(np.cos(b), np.sin(b))), zt+2.2)], .13, ST, n=5, **K)
back = Path(w_[::-1], smooth=60); q = Mesh()                                      # far wall, seen from inside: y points into the hall
for i in range(len(back.l)):
    a, b = back.U[i], back.U[i+1]
    for z0, z1 in ((G0, 12), (12, 24), (24, 36), (36, 47), (47, ZR)): q.quad('solid', [(b, 0, z0), (a, 0, z0), (a, 0, z1), (b, 0, z1)][::1], 'glass_dark', tint=(1, 1, 1), glow=.35)
    q.box((a-.06, .0, G0), (a+.06, .45, ZR), ST, skip='yzZ', tint=(1, .97, .92), glow=.12)
    for z in np.arange(G0+3.5, ZR, 3.5): q.box((a, .0, z-.05), (b, .14, z+.05), ST, skip='xXy', tint=(1, .97, .92), glow=.12)
# ramps along the far wall and bridges
R0, R1 = back.len*.12, back.len*.88; zz = [G0+2.2, G0+9., G0+15.8, G0+22.6, G0+29.4]
for j, (z0, z1) in enumerate(zip(zz[:-1], zz[1:])):
    u = np.linspace(R0, R1, 27) if j % 2 == 0 else np.linspace(R1, R0, 27); z = np.linspace(z0, z1, 27)
    if j % 2: u, z = u[::-1], z[::-1]
    for a, b, za, zb in zip(u[:-1], u[1:], z[:-1], z[1:]):
        y0, y1 = 2.6, 5.4
        q.quad('solid', [(b, y0, zb-.35), (a, y0, za-.35), (a, y1, za-.35), (b, y1, zb-.35)][::-1], 'plaster', tint=(1, .95, .88), glow=.5); q.quad('solid', [(b, y1, zb-.35), (a, y1, za-.35), (a, y1, za+.05), (b, y1, zb+.05)], ST, tint=(1, 1, 1), glow=.4)
        q.quad('solid', [(b, y1-.01, zb-.352-.0), (a, y1-.01, za-.352), (a, y1-.25, za-.352), (b, y1-.25, zb-.352)], 'plastic', tint=(1, .8, .55), glow=8.); tube(q, [(a, y1, za+1.05), (b, y1, zb+1.05)], .035, 'chrome', n=3, ends=False, glow=.1)
        None
        q.box((a-.025, y1-.03, za), (a+.025, y1+.02, za+1.05), 'chrome', skip='zZ')
def bend_in(src):
    """the far wall is seen from the inside: its y points into the hall"""
    bend(src, back, m)
bend_in(q)
for i in range(4, nr-3, 4): L.append(lamp([*mid[i], ZR-12], (1, .86, .68), 2600, 1., 'inner')); L.append(lamp([*mid[i], G0+9], (1, .86, .68), 900, 1., 'inner'))
# lens outside above the wing: posts, bars, roof edge
for pts, s in ((e_, 1), (w_[::-1], 1)):
    Q = Path(pts, smooth=60); q = Mesh()
    for i in range(len(Q.l)):
        a, b = Q.U[i], Q.U[i+1]; q.box((a-.05, -.25, ZW), (a+.05, .1, ZR), ST, skip='zZ', **WH)
        for z in np.arange(ZW+2.6, ZR, 3.4): q.box((a, -.05, z-.04), (b, .05, z+.04), ST, skip='xXY', **WH)
        sweep(q, [(.1, ZR-.2), (.5, ZR+.1), (.9, ZR+.9), (.9, ZR+1.5), (0, 60.6)], [a, b], 'metal_panel', caps=False, tint=(.9, .92, .95))
    bend(q, Q, m)
q = Mesh(); u = P.U                                                                # glass roof of the wing: rafters from the lane wall to the lens
for i in range(2, len(u)-2, 2):
    a, b = A(*W(u[i], .2, ZW+.2)), A(*W(u[i], 10.8, ZW+1.2)); beam(m, a, b, .1, .35, ST, **K)
for y in (3.5, 7.): 
    r = [W(x, y, ZW+.2+y*.09) for x in u[2:-2:2]]; tube(m, r, .05, ST, n=4, ends=False, **K)
# entrance on the lane: canopy, doors, name
ud = P.near(course.pos(1128., -7.)[:2]); q = Mesh(); q.box((ud-3.4, -1.15, G0+3.15), (ud+3.4, .0, G0+3.3), 'metal_panel', tint=(.9, .92, .95)); q.quad('solid', [(ud-3.2, -.1, G0+3.146), (ud+3.2, -.1, G0+3.146), (ud+3.2, -1.05, G0+3.146), (ud-3.2, -1.05, G0+3.146)], 'plastic', tint=(1, .86, .66), glow=5.)
for x in (-2.5, 0., 2.5): q.box((ud+x-.05, -.13, G0-.1), (ud+x+.05, -.105, G0+3.15), 'chrome', skip='zZ')
pane(q, ud-2.45, ud+2.45, G0, G0+2.6, -.118, 'lobby', 0, (1, .88, .7), 3.2); plate(q, [(ud-1.8, -1.16, G0+3.32), (ud+1.8, -1.16, G0+3.32), (ud+1.8, -1.16, G0+3.85), (ud-1.8, -1.16, G0+3.85)], 'shop', pick('shop', 3.6, .6, 4, 'fascia'), glow=2.4); q.box((ud-1.84, -1.15, G0+3.3), (ud+1.84, -1.1, G0+3.88), 'metal_dark', skip='z')
for s in (-1, 1): None
bend(q, P, m); L.append(lamp(W(ud, -.6, G0+3.0), (1, .86, .66), 160, .5, 'door'))
s, d = course.sd(m.arrays()['solid']['pos']); print('nearest to the track', np.abs(d[(s > 1000) & (s < 1250)]).min()); out('glasshall', m, L); out('optional/glasshall_panes', panes, [], optional=True, what='clear panes of the glass hall: reflection of the lane only, no room behind (mat room:clear is not in rooms.json)')
