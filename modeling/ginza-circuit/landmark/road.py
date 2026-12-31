"""Elevated motorway over the course: at Kyobashi (s 402 to 428) and Sukiyabashi (s 1866 to 1896), with shops underneath"""
from lib import *
from railkit import abutment, crate, GAL, DK, CON
GIR = dict(tint=(.5, .6, .62)); CO = dict(tint=(.92, .91, .88)); CB = 'concrete_board'
def shopbay(q, L, P, a, b, g, zt, i, y=.35, two=True):
    """one lit shop between two concrete posts: glass front, fascia, upper floor with windows or louvres"""
    pw = .5; x0, x1 = a+pw/2, b-pw/2; w = x1-x0; h1 = g+2.75; fz = h1+.95; fk = [(.15, .15, .16), (.6, .58, .54), (.2, .08, .06), (.08, .14, .12), (.75, .73, .7)][i % 5]; fm = ['metal_dark', 'metal_panel', 'wood', 'steel_paint', 'tile_white'][i % 5]; ft = (1, 1, 1) if fm != 'steel_paint' else fk; lite = [(1, .86, .66), (1, .92, .8), (1, .8, .56), (.95, .97, 1)][i % 4]
    for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], div(g-.25, zt, 1.6), 'concrete', 0., **CO)
    for u, s in ((x0, 1), (x1, -1)): r = [(u, 0, g-.25), (u, y+.2, g-.25), (u, y+.2, zt), (u, 0, zt)]; q.quad('solid', r if s > 0 else r[::-1], 'concrete', **CO)
    bar(q, x0, x1, y-.08, y+.1, g-.25, g+.12, 'stone_dark')                       # sill, panes, frame
    if i % 9 == 7:                                                                # closed for the race
        q.quad('solid', [(x0, y, g+.1), (x1, y, g+.1), (x1, y, h1), (x0, y, h1)], 'corrugated', uv=[(0, 0), (0, w), (2.7, w), (2.7, 0)], tint=(.7, .72, .7)); board(q, (x0+x1)/2-.3, (x0+x1)/2+.3, g+1.2, g+2.04, y-.03, .02, 'shop', pick('shop', .6, .84, 0, 'plate', word='race'))
    else:
        n = max(2, int(round(w/1.5))); pane(q, x0, x1, g+.12, h1, y, 'shop cafe', i*3+1, lite, 4.2, wide=3.2); dr = (i*2+1) % n
        for j in range(n+1): u = min(max(x0+w*j/n, x0+.03), x1-.03); bar(q, u-.03, u+.03, y-.07, y, g+.12, h1, 'metal_dark', 'YzZ')
        bar(q, x0, x1, y-.07, y, h1-.07, h1, 'metal_dark', 'YxX'); bar(q, x0+w*dr/n, x0+w*(dr+1)/n, y-.05, y, g+2.2, g+2.27, 'metal_dark', 'YxX'); u = x0+w*(dr+.86)/n; tube(q, [(u, y-.12, g+.8), (u, y-.12, g+1.5)], .016, 'chrome', n=5)
        L.append(lamp(world(P, (x0+x1)/2, -.5, g+1.8), lite, 130, .9, 'spill', dir=[*(-P.at([(x0+x1)/2])[2][0]), -.4], angle=150))
    bar(q, x0, x1, -.12, y+.05, h1, fz, fm, 'Y', tint=ft); sw = min(w-.5, 4.6); c = (x0+x1)/2; uv = pick('shop', sw, .68, i*2+1, 'fascia', top=9); plate(q, [(c-sw/2, -.13, h1+.14), (c+sw/2, -.13, h1+.14), (c+sw/2, -.13, h1+.82), (c-sw/2, -.13, h1+.82)], 'shop', uv, glow=2.6)
    for j in range(3):
        u = x0+w*(j+.5)/3; tube(q, [(u, -.12, fz-.05), (u, -.5, fz+.04), (u, -.52, fz-.02)], .012, 'metal_dark', n=4); lathe(q, [(0, .02), (.055, 0), (.03, .1), (0, .101)], (u, -.52, fz-.12), 'metal_dark', n=6)
    L.append(lamp(world(P, c, -.75, fz-.15), (1, .85, .66), 45, .3, 'sign'))
    if i % 3 == 0:                                                               # sheet awning under the fascia
        cl = [(.5, .06, .05), (.05, .16, .11), (.06, .08, .18)][i//3 % 3]; q.quad('solid', [(x0+.1, -.95, h1-.38), (x1-.1, -.95, h1-.38), (x1-.1, -.0, h1-.02), (x0+.1, -.0, h1-.02)], 'fabric', tint=cl); q.quad('solid', [(x1-.1, -.95, h1-.386), (x0+.1, -.95, h1-.386), (x0+.1, 0, h1-.026), (x1-.1, 0, h1-.026)], 'fabric', tint=cl); q.quad('solid', [(x0+.1, -.95, h1-.6), (x1-.1, -.95, h1-.6), (x1-.1, -.95, h1-.38), (x0+.1, -.95, h1-.38)], 'fabric', tint=cl)
    if two and zt-fz > 1.6:
        z0, z1 = fz+.35, zt-.5; grid(q, div(x0, x1, 2.5), [fz, z0], CB, y-.1, **CO); grid(q, div(x0, x1, 2.5), [z1, zt], CB, y-.1, **CO)
        if i % 4 != 2:
            n = max(2, int(round(w/1.7))); lit = i % 5 != 1; pane(q, x0, x1, z0, z1, y, 'cafe shop office' if lit else 'office_dark', i*5+2, (1, .84, .62), 2.4 if lit else .4, wide=2.8)
            for j in range(n+1): u = min(max(x0+w*j/n, x0+.03), x1-.03); bar(q, u-.03, u+.03, y-.07, y, z0, z1, 'metal_dark', 'YzZ')
            bar(q, x0, x1, y-.07, y, z0, z0+.06, 'metal_dark', 'YxX'); bar(q, x0, x1, y-.07, y, z1-.06, z1, 'metal_dark', 'YxX')
        else:
            q.quad('solid', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], 'louver', tint=(.8, .8, .78)); uv = pick('ads', 3., 2., i, 'poster'); board(q, c-1.5, c+1.5, z0-.2, z0+1.8, -.1, .12, 'ads', uv, glow=2.2); L.append(lamp(world(P, c, -.8, z0+.8), (1, .92, .85), 50, .8, 'sign'))
        if i % 2: blade(q, L, P, a, fz-.1, zt-.35, i)
    tube(q, [(a+.0, -.07, zt), (a+.0, -.07, g+.05)], .045, 'galvanized', n=6, tint=(.75, .77, .76))
def blade(q, L, P, u, z0, z1, i, w=.72):
    """lit vertical sign standing out from the wall, readable from both sides"""
    h = min(z1-z0, 3.4); z0 = z1-h; uv = pick('shop', w, h, i, 'blade', top=12); y0, y1 = -.22-w, -.22; t = .11
    for z in (z0+.35, z1-.35): q.box((u-.03, y1, z-.03), (u+.03, 0, z+.03), 'galvanized', skip='yY', **GAL)
    q.box((u-t, y0, z0), (u+t, y1, z1), 'metal_dark', skip='xX')
    for s in (-1, 1): p = [(u+s*t, y1, z0), (u+s*t, y0, z0), (u+s*t, y0, z1), (u+s*t, y1, z1)]; plate(q, p if s < 0 else [p[1], p[0], p[3], p[2]], 'shop', uv, glow=3.2)
    L.append(lamp(world(P, u-.7, (y0+y1)/2, (z0+z1)/2), (1, .85, .7), 30, .6, 'sign')); L.append(lamp(world(P, u+.7, (y0+y1)/2, (z0+z1)/2), (1, .85, .7), 30, .6, 'sign'))
def world(P, u, y, z): p, o, n, t = P.at([u]); return [*(p[0]+n[0]*y), z]
def block(m, L, pts, zt, k=0, step=5.2, two=True):
    """row of shops along a corner line; every side is cut into bays of about `step`"""
    p = A(*pts); q_ = [p[0]]; 
    for a, b in zip(p[:-1], p[1:]): n = max(1, int(round(np.linalg.norm(b-a)/step))); q_ += [a+(b-a)*j/n for j in range(1, n+1)]
    P = Path(q_, smooth=20); q = Mesh()
    for i in range(len(P.l)):
        g = float(ground([(P.p[i]+P.p[i+1])/2-P.nin[i]*1.])[0])
        if P.l[i] > 2.6: shopbay(q, L, P, P.U[i], P.U[i+1], g, zt, i+k, two=two)
        else: grid(q, [P.U[i], P.U[i+1]], div(g-.25, zt, 1.6), CB, 0., **CO)
    bend(q, P, m)
def deck(m, L, A_, B_, zd, cross, piers, nb=5, d=1.5, name='', far=()):
    """deck between edge lines A_ (outside on the right) and B_ (going the same way). cross = (i0, i1) stations between which it hangs free over the road"""
    a, b = A(*A_), A(*B_); zs = zd-.38; zu = zs-d
    from shapely.geometry import Polygon
    n = len(a)
    for i in range(n-1):
        free = cross[0] <= i < cross[1]; c = [a[i], a[i+1], b[i+1], b[i]]; l = np.linalg.norm(a[i+1]-a[i]); ns = max(1, int(np.ceil(l/4))) if free else 1; nw = 6 if free else 1
        for s in range(ns):
            for w in range(nw):
                f = lambda x, y: (a[i]*(1-x)+a[i+1]*x)*(1-y)+(b[i]*(1-x)+b[i+1]*x)*y; r = [f(s/ns, w/nw), f((s+1)/ns, w/nw), f((s+1)/ns, (w+1)/nw), f(s/ns, (w+1)/nw)]; up = np.cross(np.r_[r[1]-r[0], 0], np.r_[r[2]-r[0], 0])[2] > 0; r = r if up else r[::-1]
                m.quad('solid', [(*x, zd) for x in r], 'asphalt', uv=[tuple(x) for x in r])
                if free: m.quad('solid', [(*x, zs) for x in r[::-1]], 'steel_paint', uv=[tuple(x) for x in r[::-1]], **GIR)
    f = lambda i, y: a[i]*(1-y)+b[i]*y
    for k in range(nb):                                                          # box girders over the road, cross beams between them
        y = (k+.5)/nb
        for i in range(cross[0], cross[1]):
            p, q = f(i, y), f(i+1, y); M = frame(p, q, 0); l = np.linalg.norm(q-p); ns = max(1, int(l/4))
            for x0, x1 in zip(np.linspace(0, l, ns+1)[:-1], np.linspace(0, l, ns+1)[1:]): m.box((x0, -.75, zu+.06), (x1, .75, zs), 'steel_paint', M, skip='xXzZ', **GIR); m.box((x0, -.9, zu), (x1, .9, zu+.06), 'steel_paint', M, skip='xX', **GIR); [m.box((x1-.05, -.79, zu+.06), (x1+.05, .79, zs-.02), 'steel_paint', M, skip='zZ', **GIR)]
            for x in np.arange(1.2, l, 2.4):
                for s in (-1, 1): m.box((x, min(s*.75, s*.87), zu+.06), (x+.02, max(s*.75, s*.87), zs), 'steel_paint', M, skip='zZ', **GIR)
    nc = max(2, int(np.linalg.norm(a[cross[1]]-a[cross[0]])/7))
    for j in range(nc+1):
        t = j/nc; i = cross[0]; e = cross[1]; p, q = f(i, .03)*(1-t)+f(e, .03)*t, f(i, .97)*(1-t)+f(e, .97)*t; beam(m, A(*p, zs-.45), A(*q, zs-.45), .3, .9, 'steel_paint', kind='I', skip='Z', **GIR)
    for line, s in ((a, 1), (b[::-1], -1)):                                      # edge: cantilever, parapet, rail, gutter pipe
        Q = Path(line, smooth=30); q = Mesh(); i0, i1 = (cross if s > 0 else (n-1-cross[1], n-1-cross[0]))
        sweep(q, [(-.9, zs-.0), (-.05, zs+.02), (.06, zs+.02), (.06, zd+.95), (.02, zd+1.0), (-.2, zd+1.0), (-.24, zd+.02)], Q.breaks(0, Q.len, 6), 'concrete', caps=False, **CO)
        for u in np.arange(1, Q.len, 2.5): q.box((u-.035, -.02, zd+1.0), (u+.035, .1, zd+1.42), 'galvanized', skip='z', **GAL)
        tube(q, [(u, .04, zd+1.42) for u in Q.breaks(0, Q.len, 12)], .045, 'galvanized', n=6, **GAL)
        for u in np.arange(3, Q.len, 9.): q.quad('solid', [(u-.012, -.066, zs+.05), (u+.012, -.066, zs+.05), (u+.012, -.066, zd+.93), (u-.012, -.066, zd+.93)], 'rubber')
        u0, u1 = Q.U[i0], Q.U[i1]; tube(q, [(u0, .28, zs-.24), (u1, .28, zs-.24)], .09, 'plastic', n=7, tint=(.62, .66, .66))
        for u in np.arange(u0+1, u1, 3.): q.box((u-.02, .17, zs-.36), (u+.02, .39, zs), 'galvanized', skip='Z', **GAL)
        for u in np.arange(4., Q.len, 21.):                                       # lamps on the parapet
            tube(q, [(u, .05, zd+1.0), (u, .05, zd+6.5), (u, .25, zd+7.6), (u, .9, zd+8.1), (u, 1.7, zd+8.2)], [.075, .065, .055, .05, .045], 'galvanized', n=6, **GAL); q.box((u-.14, 1.5, zd+8.12), (u+.14, 2.2, zd+8.24), 'galvanized', **GAL); q.quad('solid', [(u-.12, 2.18, zd+8.114), (u+.12, 2.18, zd+8.114), (u+.12, 1.52, zd+8.114), (u-.12, 1.52, zd+8.114)], 'plastic', tint=(1, .9, .72), glow=24.); L.append(lamp(world(Q, u, 1.85, zd+8.0), (1, .9, .72), 500, .15, 'lamp', dir=[0, 0, -1], angle=150))
        for u in (u0+.3*(u1-u0), u0+.7*(u1-u0)): 
            z = zs-.02; q.box((u-.7, .55, z-.1), (u+.7, .7, z), 'plastic', skip='Z', tint=(.6, .62, .62)); q.quad('solid', [(u-.68, .69, z-.104), (u+.68, .69, z-.104), (u+.68, .56, z-.104), (u-.68, .56, z-.104)], 'plastic', tint=(.95, 1, .95), glow=16.); L.append(lamp(world(Q, u, .8, z-.3), (.95, 1, .95), 160, .4, 'tube'))
        bend(q, Q, m)
    for (p, q) in piers: portal_pier(m, A(*p), A(*q), zu)
    return zu
def portal_pier(m, p, q, zu, s=1.3, n=None):
    """concrete cross beam on two or three square columns with cut corners"""
    from shapely.geometry import box as sb
    l = np.linalg.norm(q-p); d = (q-p)/l; n = n or max(2, int(round(l/9))+1); k = CO; M = frame(p, q, 0)
    for x0, x1 in zip(np.linspace(0, l, max(2, int(l/2.5))+1)[:-1], np.linspace(0, l, max(2, int(l/2.5))+1)[1:]): m.box((x0, -s/2-.1, zu-1.25), (x1, s/2+.1, zu-.12), 'concrete', M, skip=('' if x0 == 0 else 'x')+('' if x1 == l else 'X'), **k)
    for i in range(n):
        x = s*.7+(l-1.4*s)*i/(n-1); c = p+d*x; g = ground([c])[0]; r = sb(-s/2, -s/2, s/2, s/2).buffer(-.14, join_style=2).buffer(.14, quad_segs=1); q_ = Mesh()
        for z0, z1 in zip(div(g-.2, zu-1.25, 1.6)[:-1], div(g-.2, zu-1.25, 1.6)[1:]): extrude(q_, r, z0, z1, 'concrete', top=False, **k)
        m.join(q_, place((*c, 0), np.arctan2(d[1], d[0])))
        for h, t in ((g+.0, (1, .75, .05)), ): m.box((x-s/2-.012, -s/2-.012, h+.5), (x+s/2+.012, s/2+.012, h+1.3), 'kerb_paint', M, skip='zZ', tint=t)
        for e in (-.35, .35): m.box((x+e-.2, -.25, zu-.12), (x+e+.2, .25, zu), 'rubber', M, skip='zZ')
        tube(m, [(M@A(x+s/2+.08, -s/2+.2, z, 1))[:3] for z in (zu-1.25, g+.1)], .07, 'plastic', n=6, tint=(.62, .66, .66))
def clear(m, name):
    for b, B in m.arrays().items():
        p = B['pos']; s, d = course.sd(p); i = np.clip(s, 0, course.N-1).astype(int); bad = (d < course.barL[i]) & (d > -course.barR[i]) & (p[:, 2]-course.z[i] < 4.6) & (p[:, 2]-course.z[i] > -1); print('  inside the barriers below 4.6 m:', name, b, int(bad.sum()), p[bad][:4].round(1).tolist() if bad.any() else '')
def pier_line(p0, p1, q0, q1, d, side, gap=1.3):
    """where the two edges p0-p1 and q0-q1 are `gap` outside of the barrier"""
    r = []
    for a, b in ((p0, p1), (q0, q1)):
        a, b = A(*a), A(*b); t = np.linspace(-.6, 1.6, 1500); x = a+(b-a)*t[:, None]; s, D_ = course.sd(x); i = np.clip(s, 0, course.N-1).astype(int); f = (D_-course.barL[i]) if side > 0 else (-D_-course.barR[i]); r.append(x[np.abs(f-gap).argmin()])
    return r
if __name__ == '__main__':
    which = sys.argv[1:] or ['kyo', 'suki']
    if 'kyo' in which:
        m, L = Mesh(), []; S = [(226.2, 178.3), (240., 177.), (277.8, 175.9), (290., 174.3), (299.5, 172.2), (339., 155.9), (376.2, 140.3)]; Nn = [(226.2, 205.), (247., 200.8), (281.7, 200.3), (297.5, 198.6), (307.5, 195.7), (349., 179.1), (376.2, 167.5)]
        pw, pe = pier_line(S[4], S[5], Nn[4], Nn[5], 0, 1), pier_line(S[4], S[5], Nn[4], Nn[5], 0, -1); zu = deck(m, L, S, Nn, 12.62, (4, 5), [pw, pe], nb=7)
        block(m, L, [S[1], S[2], S[3], S[4], Nn[4], Nn[3], Nn[2], Nn[1]], 12.2, 1); block(m, L, [Nn[6], Nn[5], S[5], S[6]], 12.2, 4)
        M = frame(A(*S[4]), A(*S[5]), 0); l = np.linalg.norm(A(*S[5])-A(*S[4])); uv = pick('road', 3., 1.3, 0, 'direction', word='expressway'); q = Mesh(); board(q, l*.5-1.6, l*.5+1.6, 11.6, 12.98, -.35, .12, 'road', uv, glow=.8); [q.box((l*.5+x-.03, -.23, 11.8), (l*.5+x+.03, -.06, 11.86), 'galvanized', skip='yY') for x in (-1.1, 1.1)]; m.join(q, M)
        clear(m, 'kyobashi'); out('road_kyobashi', m, L)
    if 'suki' in which:
        m, L = Mesh(), []; S = [(-340., -95.6), (-297.5, -83.6), (-273.3, -76.8), (-226., -62.6), (-211., -58.3), (-184., -51.4), (-172., -46.)]; Nn = [(-343., -83.4), (-302.2, -70.3), (-287., -65.6), (-241.4, -53.4), (-230.5, -43.), (-190., -19.2), (-172.5, -12.6)]
        pw, pe = pier_line(S[2], S[3], Nn[2], Nn[3], 0, -1, 2.), pier_line(S[2], S[3], Nn[2], Nn[3], 0, 1, 2.); zu = deck(m, L, S, Nn, 11.82, (2, 3), [pw, pe], nb=4)
        block(m, L, [S[0], S[1], S[2], Nn[2], Nn[1], Nn[0]], 11.4, 2); block(m, L, [(-172.5, -12.6), (-232.8, -34.6), (-230.5, -43.), (-248., -48.6), (-241.4, -53.4), S[3], S[4], S[5], S[6]], 11.4, 5)
        from shapely.geometry import Polygon
        flat(m, Polygon([(-230.5, -43.), (-248., -48.6), (-241.4, -53.4)]), 'concrete', 11.42); flat(m, Polygon([(-230.5, -43.), (-232.8, -34.6), (-190, -19.2)]), 'concrete', 11.42)
        clear(m, 'sukiyabashi'); out('road_sukiyabashi', m, L)
