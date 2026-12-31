"""Clock-tower corner building (stone, 1932 manner). Plan, heights and tower place from the city data; the order of the facade is drawn new."""
from lib import *
S = dict(tint=(1, .97, .92)); S2 = dict(tint=(.84, .8, .74)); BZ = dict(tint=(.55, .42, .3)); GR = dict(tint=(.8, .78, .76)); ST, BRZ = 'stone_light', 'brass'
def arc_path():
    a, b, c, d = A(-62.671, -206.9), A(-52.0, -218.0), A(-31.6, -217.8), A(-22.6, -207.2); t0 = (b-a)/np.linalg.norm(b-a); t1 = (d-c)/np.linalg.norm(d-c); th = np.arccos(t0@t1); X = np.linalg.solve(np.c_[t0, -t1], c-b); I = b+t0*X[0]     # corner point of both fronts
    T = min(np.linalg.norm(I-b), np.linalg.norm(I-c)); T = (np.linalg.norm(I-b)+np.linalg.norm(I-c))/2; R = T/np.tan(th/2); p, q = I-t0*T, I+t1*T; n = A(-t0[1], t0[0]); C = p+n*R; a0 = np.arctan2(*(p-C)[::-1]); k = np.linspace(0, th, 7*3+1); return Path([a, *[C+R*A(np.cos(a0+x), np.sin(a0+x)) for x in k], d]), np.linalg.norm(p-a), R*th
P, U1, UA = arc_path(); L = P.len; U2 = P.U[-2]; U1 = P.U[1]; Z0 = 4.07; UA = U2-U1; print('front', L, U1, U2, 'R part', UA)
B1, B2 = (U1-1.5)/4, (L-U2-.9)/4
BAY = [(1.5+i*B1, 1.5+(i+1)*B1) for i in range(4)]+[(U1+i*UA/7, U1+(i+1)*UA/7) for i in range(7)]+[(U2+i*B2, U2+(i+1)*B2) for i in range(4)]; CX = [(a+b)/2 for a, b in BAY]; EDGE = [0.75]+[a for a, b in BAY]+[BAY[-1][1]]; us = lambda a=0, b=L, du=3.: P.breaks(a, b, du)
JO = [b[0] for b in BAY]+[BAY[-1][1]]            # pier axes
m = Mesh(); LT = []
SHOW = ['watches', 'jeweller', 'gallery', 'bags', 'jeweller', 'dresses', 'watches', 'depart', 'stationery', 'jeweller', 'shoes', 'gallery', 'kimono', 'watches', 'bags']
def mk(f):
    q = Mesh(); f(q); bend(q, P, m, Z0); print(getattr(f, '__name__', '?'), sum(q.count().values()))
# ---- ground floor: rusticated piers, round-arched show windows ----
W, ZS, H1 = 2.44, 3.15, 5.25; R = W/2
def ground_floor(q):
    holes = [(x-R, x+R, .75, ZS, 'arch') for i, x in enumerate(CX) if i != 7]+[(CX[7]-R, CX[7]+R, .0, ZS, 'arch')]
    wall(q, 0, L, 0, H1, holes, ST, y=.05, du=1.6, dz=1.5, depth=.55, extra=us(du=None), **S2)
    sweep(q, [(.1, 0), (.1, .34), (.07, .42), (.07, .68), (.0, .75), (-.05, .75)], us(0, CX[7]-R-.02), 'granite_rough', **GR); sweep(q, [(.1, 0), (.1, .34), (.07, .42), (.07, .68), (.0, .75), (-.05, .75)], us(CX[7]+R+.02, L), 'granite_rough', **GR)
    ch = .025; courses = np.linspace(.75, ZS, 5)                                    # blocks of the piers, joints 3 cm
    def block(a, b, z0, z1, o=.0):
        y0, y1 = .05, -o; p = [(a, y0, z0), (b, y0, z0), (b, y0, z1), (a, y0, z1), (a+ch, y1, z0+ch), (b-ch, y1, z0+ch), (b-ch, y1, z1-ch), (a+ch, y1, z1-ch)]
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): q.quad('solid', [p[i] for i in f], ST, uv=[(p[i][0], p[i][2]) for i in f], **S)
    seams = [0]+[x+s*R for x in CX for s in (-1, 1)]+[L]
    for a, b in zip(seams[::2], seams[1::2]):
        for j, (z0, z1) in enumerate(zip(courses[:-1], courses[1:])):
            c = [a+.0, *[x for x in P.U if a+.35 < x < b-.35], b-.0]
            if b-a > 1.2: c = [a, a+(b-a)*(.36 if j % 2 else .64), b]
            for x0, x1 in zip(c[:-1], c[1:]): block(x0, x1, z0+.012, z1-.012)
    for i, x in enumerate(CX):                                                     # wedge stones and keystone
        n = 11; t = np.linspace(np.pi, 0, n+1)
        for j in range(n):
            a, b = t[j]-.012, t[j+1]+.012; key = j == n//2; ro = R+(.95 if key else .62+.0*(j % 2)); o = .1 if key else .0; pr = [(R, a), (R, b), (ro, b), (ro, a)]; f = [(x+r*np.cos(w), -o, ZS+r*np.sin(w)) for r, w in pr]; g = [(u, .05, v) for u, _, v in f]
            for w in ((f[0], f[1], f[2], f[3]), (g[1], g[0], f[0], f[1])[::-1], (g[2], g[1], f[1], f[2])[::-1], (g[3], g[2], f[2], f[3])[::-1], (g[0], g[3], f[3], f[0])[::-1]): q.quad('solid', w, ST, uv=[(c[0], c[2]) for c in w], **S)
        lathe(q, [(.0, .1), (.05, .085), (.09, .04), (.1, 0)][::-1], (0, 0, 0), ST, n=10, M=A([1, 0, 0, x], [0, 0, -1, -.1], [0, 1, 0, ZS+R+.42], [0, 0, 0, 1]), **S)
    # upper fill between the arches: flat stones
    for i in range(len(CX)+1):
        a = CX[i-1]+R+.45 if i else 0; b = CX[i]-R-.45 if i < len(CX) else L
        if b-a > .15: block(a, b, ZS+R+.02, H1-.02)
    for i, x in enumerate(CX):
        y = .45
        if i != 7:
            pane(q, x-R, x+R, .75, ZS+R, y, 0, 0, (1, .9, .76), 4.5, name=SHOW[i % len(SHOW)])
            bar(q, x-R, x+R, y-.1, y, .75, .93, BRZ, **BZ); bar(q, x-R, x+R, y-.08, y, ZS-.05, ZS+.05, BRZ, **BZ)
            for s in (-1, 1): bar(q, x+s*R-(.09 if s > 0 else 0), x+s*R+(.09 if s < 0 else 0), y-.1, y, .93, ZS, BRZ, **BZ)
        else: door(q, x, y)
        arch_mould(q, x, ZS, R, [(0, -.35), (-.001, -.35), (-.09, -.35), (-.09, -.45)][::-1], BRZ, n=16, **BZ)
        for w in (np.pi/4, np.pi/2, 3*np.pi/4): c, s = np.cos(w), np.sin(w); q.quad('solid', spoke(x, y-.05, c, s), BRZ, **BZ)
        arch_mould(q, x, ZS, .42, [(.03, -y+.0), (.03, -y+.06), (-.03, -y+.06), (-.03, -y+.0)][::-1], BRZ, n=8, **BZ)
def spoke(x, y, c, s, r0=.42, w=.022): a, b = (x+r0*c, ZS+r0*s), (x+R*c, ZS+R*s); d = (-s*w, c*w); return [(a[0]-d[0], y, a[1]-d[1]), (b[0]-d[0], y, b[1]-d[1]), (b[0]+d[0], y, b[1]+d[1]), (a[0]+d[0], y, a[1]+d[1])]
def door(q, x, y):
    pane(q, x-R, x+R, 0, ZS+R, y, 'lobby', 0, (1, .88, .7), 4.); bar(q, x-R, x+R, y-.12, y, 2.55, 2.75, BRZ, **BZ)
    for s in (-1, 0, 1): bar(q, x+s*(R-.06)-.06, x+s*(R-.06)+.06, y-.1, y, 0, 2.55, BRZ, **BZ)
    for s in (-1, 1):
        bar(q, x+min(s*.06, s*(R-.12)), x+max(s*.06, s*(R-.12)), y-.05, y, 0, .32, BRZ, **BZ); tube(q, [(x+s*.16, y-.16, .85), (x+s*.16, y-.16, 1.75)], .018, BRZ, tint=(1, 1, 1))
        for z in (.9, 1.7): bar(q, x+s*.16-.012, x+s*.16+.012, y-.15, y-.04, z-.012, z+.012, BRZ, tint=(1, 1, 1))
    for z in (.0, ): bar(q, x-1.6, x+1.6, -.38, .6, -.02, .14, 'granite_rough', **GR)
mk(ground_floor)
def lantern(q, x, z, y=-.02):
    """bronze wall lantern"""
    tube(q, [(x, y, z), (x, y-.18, z+.05), (x, y-.32, z-.02), (x, y-.36, z-.12)], .022, BRZ, n=5, **BZ); lathe(q, [(.05, -.05), (.08, 0), (.05, .05), (0, .055)], (x, y+.0, z), BRZ, n=8, M=None, **BZ)
    c = (x, y-.36, z-.62); lathe(q, [(0, -.06), (.06, 0), (.12, .06), (.0, .06)], c, BRZ, n=6, crease=10, **BZ); lathe(q, [(.095, .06), (.13, .38)], c, 'plastic', n=6, crease=10, tint=(1, .8, .52), glow=9.); lathe(q, [(.0, .38), (.17, .38), (.08, .46), (.03, .5), (0, .56)], c, BRZ, n=6, crease=10, **BZ)
    for t in np.arange(6)*np.pi/3: tube(q, [(x+.1*np.cos(t), c[1]+.1*np.sin(t), c[2]+.05), (x+.137*np.cos(t), c[1]+.137*np.sin(t), c[2]+.39)], .008, BRZ, n=3, ends=False, **BZ)
    return c
PIER = [(CX[i]+CX[i+1])/2 for i in range(len(CX)-1)]; LAN = [PIER[i] for i in (0, 2, 4, 6, 7, 9, 11, 13)]
mk(lambda q: [lantern(q, x, 3.35) for x in LAN])
def world(u, y, z): p, o, n, t = P.at([u]); return [*(p[0]+n[0]*y), z+Z0]
for x in LAN: LT.append(lamp(world(x, -.62, 2.95), WARM, 26, .1))
# ---- belt, upper floors ----
Zb, Zc = H1, 21.6
def belt(q):
    sweep(q, [(.03, Zb), (.03, Zb+.1), (.07, Zb+.1), (.07, Zb+.22), (.1, Zb+.24), (.1, Zb+.62), (.16, Zb+.66), (.2, Zb+.74), (.34, Zb+.78), (.34, Zb+.88), (.4, Zb+.94), (.4, Zb+.98), (.0, Zb+1.06)], us(), ST, **S)
    n = int(L/.52)
    for i in range(n+1): x = .1+(L-.2)*i/n; bar(q, x-.09, x+.09, -.32, -.1, Zb+.62, Zb+.78, ST, 'YZ', **S)           # blocks under the ledge
    for x in JO[1:-1]: q.quad('solid', [(x-.2, -.105, Zb+.3), (x+.2, -.105, Zb+.3), (x+.2, -.105, Zb+.56), (x-.2, -.105, Zb+.56)], ST, **S2); lathe(q, [(.13, 0), (.11, .03), (.05, .035), (.04, .06), (0, .065)], (0, 0, 0), ST, n=10, M=A([1, 0, 0, x], [0, 0, -1, -.1], [0, 1, 0, Zb+.43], [0, 0, 0, 1]), **S)
mk(belt)
F = [(6.95, 9.75), (11.05, 13.35), (14.35, 16.65), (17.65, 19.75)]; ww = 1.72
def upper(q):
    holes = [(x-ww/2, x+ww/2, a, b) for x in CX for a, b in F]; wall(q, 0, L, Zb+1., Zc, holes, ST, y=.0, du=3., dz=3., depth=.38, extra=us(du=None), **S)
    for i, x in enumerate(CX):
        for j, (a, b) in enumerate(F):
            lit = (i*7+j*5) % 9; g = [2.4, 2.0, 0.25, 2.6, 1.6, 2.2, .3, 2.3, 1.9][lit]; tn = [(1, .84, .62), (1, .88, .7), (1, .8, .55)][(i+j) % 3]
            window(q, x-ww/2, x+ww/2, a, b, .34, 'metal_dark', nx=2, nz=1, fr=.08, th=.06, room=room('shop_big' if j == 0 else 'shop' if j < 2 else 'office', i*3+j), light=tn, glow=g if j else max(g, 2.6), bars=[b-.62], k=BZ)
            e = .16; bar(q, x-ww/2-e-.06, x+ww/2+e+.06, -.17, 0, a-.14, a, ST, **S)                                    # sill
            for s in (-1, 1): bar(q, x+s*(ww/2+e/2)-e/2, x+s*(ww/2+e/2)+e/2, -.06, 0, a, b, ST, 'YzZ', **S)
            sweep(q, [(.06, b), (.06, b+.16), (.1, b+.18), (.1, b+.22), (0, b+.24)], [x-ww/2-e, x+ww/2+e], ST, **S)
            if j == 0:                                                              # gable or bow over the first upper floor
                z = b+.24; w = ww/2+.34; sweep(q, [(.08, z), (.22, z+.06), (.24, z+.14), (.0, z+.16)], [x-w, x+w], ST, **S)
                for s in (-1, 1): bar(q, x+s*(ww/2+.1)-.08, x+s*(ww/2+.1)+.08, -.18, 0, b-.2, z+.02, ST, 'YZ', **S)
                if i % 2:
                    r = (w*w+.42**2)/(2*.42); a0 = np.arcsin(w/r); arch_mould(q, x, z+.14+.42-r, r, [(-.14, 0), (-.14, .1), (-.04, .2), (.02, .24), (.02, 0)], ST, n=10, a0=np.pi/2+a0, a1=np.pi/2-a0, **S)
                else:
                    for s in (-1, 1): p0, p1 = (x+s*w, z+.14), (x, z+.62); slope(q, p0 if s < 0 else p1, p1 if s < 0 else p0)
                from shapely.geometry import Polygon; front(q, Polygon([(x-w, z+.15), (x+w, z+.15), (x, z+.6)]) if not i % 2 else Polygon([(x+r*np.sin(t), z+.14+.42-r+r*np.cos(t)) for t in np.linspace(-a0, a0, 11)]), ST, y=-.05, **S2)
                shell(q, x, z+.34)
            else:
                z0, z1 = F[j-1][1]+.28, a-.16                                       # carved panel under the window
                if j > 1:
                    q.quad('solid', [(x-ww/2, -.0065, z0), (x+ww/2, -.0065, z0), (x+ww/2, -.0065, z1), (x-ww/2, -.0065, z1)], ST, **S2); panel(q, x, (z0+z1)/2, ww-.1, z1-z0-.1)
    # balustrade panels of the first upper floor
    for x in CX:
        for k in range(6): u = x-.72+k*.288; lathe(q, [(.06, 0), (.06, .04), (.035, .07), (.065, .2), (.03, .36), (.06, .44), (.06, .48)], (u, -.22, Zb+1.06), ST, n=6, **S)
        bar(q, x-.98, x+.98, -.32, -.12, Zb+1.54, Zb+1.66, ST, 'Y', **S); 
        for s in (-1, 1): bar(q, x+s*.92-.07, x+s*.92+.07, -.31, .0, Zb+1.03, Zb+1.54, ST, 'YZ', **S)
def slope(q, a, b):
    """raking moulding of a gable from a to b (x, z)"""
    d = A(b[0]-a[0], b[1]-a[1]); l = np.linalg.norm(d); d /= l; n = (-d[1], d[0]); f = lambda t, h, o: (a[0]+d[0]*t+n[0]*h, -o, a[1]+d[1]*t+n[1]*h); pr = [(-.13, 0), (-.13, .1), (-.03, .2), (.02, .24), (.02, 0)]
    for (h0, o0), (h1, o1) in zip(pr[:-1], pr[1:]): q.quad('solid', [f(0, h0, o0), f(l, h0, o0), f(l, h1, o1), f(0, h1, o1)], ST, **S)
def shell(q, x, z, r=.17):
    for t in np.linspace(.15, np.pi-.15, 7): c, s = np.cos(t), np.sin(t); w = .035; p = [(x, -.055, z-.08), (x+r*c+w*s, -.055, z-.08+r*s-w*c), (x+r*1.08*c, -.11, z-.08+r*1.08*s), (x+r*c-w*s, -.055, z-.08+r*s+w*c)]; q.add('solid', p, [(0, 1, 2), (0, 2, 3)], [(a[0], a[2]) for a in p], ST, **S)
def panel(q, x, z, w, h):
    """relief: ring with rosette, two scrolls and leaves"""
    f = lambda u, v, o: (x+u, -o, z+v); r = h*.42; lathe(q, [(r, 0), (r, .035), (r*.8, .05), (r*.72, .02), (r*.5, .02), (0, .07)], (0, 0, 0), ST, n=9, M=A([1, 0, 0, x], [0, 0, -1, -.007], [0, 1, 0, z], [0, 0, 0, 1]), **S)
    for s in (-1, 1):
        t = np.linspace(0, 1, 9); rr = h*.3*(1-.75*t); an = np.pi*(1-s)/2+s*(t*1.6*np.pi*1.4+np.pi); c = A(s*(r+h*.36), 0); pts = [f(c[0]+a*np.cos(b), a*np.sin(b), .02) for a, b in zip(rr, an)]; tube(q, pts, .028*(1-.4*t), ST, n=3, ends=False, **S)
        a0 = s*(r+h*.72); b0 = s*(w/2-.03); 
        for v in (-1, 1): p = [f(a0, 0, .01), f((a0+b0)/2, v*h*.3, .01), f(b0, v*h*.06, .01), f((a0+b0)/2, v*h*.1, .055)]; T = [(0, 3, 1), (3, 2, 1), (0, 2, 3)]; T = T if s*v > 0 else [t_[::-1] for t_ in T]; q.add('solid', p, T, [(a_[0], a_[2]) for a_ in p], ST, **S)
mk(upper)
def pilasters(q):
    z0, z1 = Zb+1.06, Zc; w = .74
    for i, x in enumerate(JO):
        o = .22; a, b = x-w/2, x+w/2
        if b > L: a, b = L-w, L
        bar(q, a-.07, b+.07, -o-.08, 0, z0, z0+.5, ST, 'Yz', **S); sweep(q, [(o+.08, z0+.5), (o+.1, z0+.54), (o+.08, z0+.6), (o+.03, z0+.62), (o+.05, z0+.68), (o, z0+.72)], [a-.05, b+.05], ST, **S)
        # shaft with three hollows
        zt = z1-.95; X = [a, a+.09]; e = (w-.18)/3
        for z in div(z0+.72, zt, 4.)[:-1]:
            zz = z+(zt-z0-.72)/len(div(z0+.72, zt, 4.)[1:])
            for u0, u1 in ((a, a+.09), (b-.09, b), (a+.09+e-.03, a+.09+e+.03), (a+.09+2*e-.03, a+.09+2*e+.03)): q.quad('solid', [(u0, -o, z), (u1, -o, z), (u1, -o, zz), (u0, -o, zz)], ST, uv=[(u0, z), (u1, z), (u1, zz), (u0, zz)], **S)
            for g in range(3):
                g0 = a+.09+g*e+(.03 if g else 0); g1 = a+.09+(g+1)*e-(.03 if g < 2 else 0); c = (g0+g1)/2
                q.quad('solid', [(g0, -o, z), (c, -o+.045, z), (c, -o+.045, zz), (g0, -o, zz)], ST, **S); q.quad('solid', [(c, -o+.045, z), (g1, -o, z), (g1, -o, zz), (c, -o+.045, zz)], ST, **S)
            q.quad('solid', [(a, 0, z), (a, -o, z), (a, -o, zz), (a, 0, zz)], ST, **S); q.quad('solid', [(b, -o, z), (b, 0, z), (b, 0, zz), (b, -o, zz)], ST, **S)
        capital(q, (a+b)/2, zt, w, o)
def capital(q, x, z, w, o):
    """leaf capital: bell, two rows of leaves, corner scrolls, slab"""
    sweep(q, [(o, z), (o+.05, z+.02), (o+.05, z+.06), (o, z+.08), (o, z+.3), (o+.1, z+.72), (o+.12, z+.8)], [x-w/2, x+w/2], ST, **S); bar(q, x-w/2-.13, x+w/2+.13, -o-.24, 0, z+.8, z+.95, ST, 'Y', **S)
    def leaf(u, z0, h, lw, out0): pr = [(0, 0), (.045, .45), (.08, .8), (.15, 1), (.14, .86)]; P_ = [(u+s*lw*k, -out0-a, z0+b*h) for (a, b), k in zip(pr, (.8, 1, .9, .6, .3)) for s in (-1, 0, 1)]; P_ = [(p[0], p[1]-(.02 if i % 3 == 1 else 0), p[2]) for i, p in enumerate(P_)]; T = [t for r in range(4) for c in range(2) for t in ((r*3+c, r*3+c+1, r*3+c+4), (r*3+c, r*3+c+4, r*3+c+3))]; q.add('solid', P_, T, [(p[0], p[2]) for p in P_], ST, **S)
    for k in range(4): leaf(x-w/2+w*(k+.5)/4, z+.08, .34, w/9, o+.005)
    for k in range(3): leaf(x-w/2+w*(k+1)/4, z+.16, .5, w/9, o+.01)
    for s in (-1, 1): t = np.linspace(0, 1, 9); r = .11*(1-.7*t); an = np.pi/2+s*-1*t*2.6*np.pi; tube(q, [(x+s*(w/2-.02)+a*np.cos(b), -o-.17, z+.68+a*np.sin(b)) for a, b in zip(r, an)], .03, ST, n=4, **S)
mk(pilasters)
# ---- main entablature ----
Ze = Zc+2.35
def entab(q):
    z = Zc; sweep(q, [(-.02, z), (.24, z), (.24, z+.16), (.27, z+.17), (.27, z+.36), (.3, z+.38), (.36, z+.44), (.36, z+.48), (.22, z+.5), (.22, z+1.3), (.28, z+1.34), (.34, z+1.42), (.34, z+1.62), (.42, z+1.68), (.5, z+1.72), (.5, z+1.86), (1.08, z+1.9), (1.08, z+2.04), (1.14, z+2.08), (1.24, z+2.22), (1.26, z+2.28), (.0, z+2.4)], us(), ST, **S)
    n = int(L/.27)
    for i in range(n+1): x = .08+(L-.16)*i/n; bar(q, x-.08, x+.08, -.46, -.34, z+1.44, z+1.62, ST, 'YZ', **S)
    n = int(L/.82)
    for i in range(n+1):
        x = .2+(L-.4)*i/n; pr = [(.5, 1.68), (.62, 1.64), (.72, 1.7), (.86, 1.8), (.98, 1.78), (1.03, 1.84), (1.02, 1.9)]
        for (a, b), (c, d) in zip(pr[:-1], pr[1:]): q.quad('solid', [(x-.11, -a, z+b), (x-.11, -c, z+d), (x+.11, -c, z+d), (x+.11, -a, z+b)][::-1], ST, uv=[(0, a), (0, c), (.22, c), (.22, a)][::-1], **S)
        for s in (-1, 1): p = [(x+s*.11, -a, z+b) for a, b in pr]+[(x+s*.11, -.5, z+1.9)]; T = [(7, k, k+1) for k in range(6)]; q.add('solid', p, [t if s > 0 else t[::-1] for t in T], [(a_[1], a_[2]) for a_ in p], ST, **S)
    # carved frieze: running vine
    w = 1.62; n = int(round(L/w)); w = L/n; zc = z+.9; y = -.225
    for i in range(n):
        x0 = i*w; t = np.linspace(0, 1, 10); tube(q, [(x0+w*a, y-.01, zc+.2*np.sin(2*np.pi*a)) for a in t], .034, ST, n=3, ends=False, **S)
        for s, xc in ((1, .25), (-1, .75)):
            t = np.linspace(0, 1, 10); r = .27*(1-.72*t); an = -s*np.pi/2+s*t*2.7*np.pi; c = (x0+w*xc, zc-s*.06); tube(q, [(c[0]+a*np.cos(b), y-.012, c[1]+a*np.sin(b)) for a, b in zip(r, an)], .032*(1-.35*t), ST, n=3, ends=False, **S)
            lathe(q, [(.085, 0), (.06, .045), (0, .065)], (0, 0, 0), ST, n=6, M=A([1, 0, 0, c[0]], [0, 0, -1, y], [0, 1, 0, c[1]], [0, 0, 0, 1]), **S)
            for an in (.6, 2.1, 4.2):
                a_ = an*s; e, g = (np.cos(a_), np.sin(a_)); b0 = A(c[0]+.27*e, c[1]+.27*g); tip = b0+.17*A(e, g)+.06*A(-g, e); sd = .055*A(-g, e); p = [(*b0,), (*(.5*(b0+tip)+sd),), (*tip,), (*(.5*(b0+tip)-sd),)]; p = [(u, y-.004 if k != 9 else y, min(max(v, z+.52), z+1.28)) for k, (u, v) in enumerate(p)]+[(*[(b0[0]+tip[0])/2], y-.05, min(max((b0[1]+tip[1])/2, z+.52), z+1.28))]
                q.add('solid', p, [t_[::-1] for t_ in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4))], [(a[0], a[2]) for a in p], ST, **S)
mk(entab)
# ---- attic, parapet ----
Zt = 27.35; ZR = 28.35
def attic(q):
    a = [(x-.62, x+.62, 24.75, 26.35) for x in CX]; wall(q, 0, L, Ze-.02, Zt, a, ST, y=.0, du=3., dz=3., depth=.3, extra=us(du=None), **S)
    for i, x in enumerate(CX):
        window(q, x-.62, x+.62, 24.75, 26.35, .27, 'metal_dark', nx=2, nz=1, fr=.07, room=room('office', i), light=(1, .86, .66), glow=[1.5, .2, 1.2, .9][i % 4], bars=[25.9], k=BZ)
        for s in (-1, 1): bar(q, x+s*.7-.08, x+s*.7+.08, -.05, 0, 24.75, 26.35, ST, 'YzZ', **S)
        bar(q, x-.82, x+.82, -.09, 0, 26.35, 26.52, ST, **S); bar(q, x-.82, x+.82, -.09, 0, 24.62, 24.75, ST, **S)
    for x in JO: b = min(x+.33, L); bar(q, b-.66, b, -.12, 0, Ze, Zt, ST, 'Yz', **S); bar(q, b-.52, b-.14, -.15, -.12, 24.6, 26.6, ST, 'Y', **S2)
    sweep(q, [(-.02, Zt-.01), (.13, Zt), (.13, Zt+.12), (.2, Zt+.14), (.24, Zt+.2), (.5, Zt+.24), (.52, Zt+.36), (.6, Zt+.46), (.0, Zt+.5)], us(), ST, **S); n = int(L/.4)
    for i in range(n+1): x = .1+(L-.2)*i/n; bar(q, x-.09, x+.09, -.42, -.2, Zt+.12, Zt+.24, ST, 'YZ', **S)
    # balustrade between posts
    sweep(q, [(.1, Zt+.48), (.1, Zt+.7), (.04, Zt+.72), (-.3, Zt+.72)], us(), ST, caps=False, **S); sweep(q, [(-.28, Zt+1.38), (.02, Zt+1.38), (.05, Zt+1.42), (.05, Zt+1.5), (.02, Zt+1.54), (-.28, Zt+1.54)], us(), ST, **S)
    for i, (a, b) in enumerate(BAY):
        k = 9
        for j in range(k): lathe(q, [(.07, 0), (.04, .1), (.075, .26), (.035, .48), (.07, .66)], (a+.42+(b-a-.84)*j/(k-1), .13, Zt+.72), ST, n=4, **S)
    for x in JO+[.4]: b = min(x+.3, L); bar(q, b-.6, b, -.12, .34, Zt+.5, Zt+1.62, ST, 'z', **S); bar(q, b-.66, b+.06, -.17, .4, Zt+1.62, Zt+1.74, ST, '', **S)
    for x in JO[4:12:7]+JO[:1]+JO[-1:]: b = min(x+.3, L)-.3; lathe(q, [(.2, 0), (.2, .06), (.08, .14), (.08, .2), (.3, .5), (.34, .72), (.26, .84), (.3, .9), (.12, 1.0), (.06, 1.12), (.09, 1.2), (0, 1.3)], (b, .11, Zt+1.74), ST, n=9, **S)
mk(attic)
# ---- other sides and roof ----
fp = footprint(building('16c8ae02')); i1 = np.linalg.norm(fp-P.p[-1], axis=1).argmin(); i0 = np.linalg.norm(fp-P.p[0], axis=1).argmin()
back = [P.p[-1], *[fp[i] for i in (3, 2, 1)], P.p[0]] if i1 == 4 else [P.p[-1], P.p[0]]
q = Mesh(); BP = Path(back); wall(q, 0, BP.len, 0, Zt+1.3, [], ST, du=6, dz=6, extra=BP.U, **S2); bend(q, BP, m, Z0)
from shapely.geometry import Polygon
flat(m, Polygon(np.r_[P.p, back[1:-1]]).buffer(-.05), 'roof', Z0+Zt+.72, tint=(1, 1, 1))
# ---- tower: turned to the four points of the compass, as the real one ----
def tower():
    q = np.concatenate([p[3] for p in building('16c8ae02')['polys'] if p[1] == 'WallSurface' and 42.8 < p[3][:, 2].max() < 43.2])[:, :2]; q = q[np.linalg.norm(q-A(-40.7, -218.3), axis=1) < 5]; return (q.min(0)+q.max(0))/2, np.radians(3.)
(TC, TA) = tower(); T0 = Zt+.72+Z0
def side(k, f): q = Mesh(); f(q); m.join(q, place((TC[0], TC[1], T0), k*np.pi/2-TA))
def face(q):
    h = 3.25; b = 2.95                                                              # half widths of base and clock stage; front at y = -h
    grid(q, div(-h, h, 2.4), [0, 1.2, 2.4], ST, -h, **S); r = lambda o, z: (o, z); q2 = Mesh()
    for a, bb in ((-h, -1.5), (1.5, h)): bar(q, a+.2, bb-.2, -h-.06, -h, .5, 2.05, ST, **S)
    bar(q, -1.2, 1.2, -h-.06, -h, .5, 2.05, ST, **S)
    moul(q, h, [(0, 2.4), (.08, 2.44), (.12, 2.54), (.32, 2.6), (.34, 2.72), (.0, 2.8), (-(h-b), 2.84)])
    w = b; r_ = 1.42; zc = 5.55; zt = 8.4                                         # clock stage with a round dial in a deep ring
    from shapely.geometry import box, Point
    g = box(-w, 2.8, w, zt).difference(Point(0, zc).buffer(r_+.2, 24)); front(q, g, ST, y=-b, **S)
    n = 40; arch_mould(q, 0, zc, r_, [(.0, -.22), (.0, .04), (.06, .1), (.12, .1), (.16, .05), (.26, .05), (.3, .12), (.36, .12), (.4, .0)], ST, y=-b, n=n, a0=np.pi, a1=-np.pi, **S)
    dial(q, zc, r_, -b+.2)
    for s in (-1, 1):                                                              # corner pilasters, scrolls beside the stage
        bar(q, s*(w-.3)-.3, s*(w-.3)+.3, -b-.14, -b, 2.84, zt-.5, ST, 'Yz', **S); capital_s(q, s*(w-.3), zt-.5, .6, -b-.14)
        lathe(q, [(.2, 0), (.2, .1), (.1, .2), (.22, .5), (.26, .7), (.12, .82), (.05, .95), (0, 1.05)], (s*(h-.32), -h+.32, 2.82), ST, n=8, **S)
    t = np.linspace(0, 1, 13); None
    for s in (-1, 1): tube(q, [(s*(1.5+.55*a), -b-.05, 7.25-.42*np.sin(np.pi*a)) for a in t], .05+.045*np.sin(np.pi*t), ST, n=5, **S)
    moul(q, b, [(-.02, zt-.01), (.14, zt), (.14, zt+.2), (.17, zt+.21), (.17, zt+.42), (.24, zt+.5), (.24, zt+.62), (.62, zt+.68), (.64, zt+.82), (.74, zt+.98), (.0, zt+1.06), (-.7, zt+1.1)])
    for i in range(15): x = -2.8+5.6*i/14; bar(q, x-.09, x+.09, -b-.38, -b-.24, zt+.46, zt+.62, ST, 'YZ', **S)
    moul(q, b-.7, [(0, zt+1.1), (0, zt+1.55), (.08, zt+1.6), (.08, zt+1.7), (-.6, zt+1.74)])
def moul(q, h, prof):
    """one side of a square moulding with mitred ends"""
    p = np.asarray(prof, float); a, b = smooth_line(p); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for i in range(len(p)-1):
        (o0, z0), (o1, z1) = p[i], p[i+1]; q.add('solid', [(-h-o0, -h-o0, z0), (h+o0, -h-o0, z0), (h+o1, -h-o1, z1), (-h-o1, -h-o1, z1)], [(0, 1, 2), (0, 2, 3)], [(-h-o0, L_[i]), (h+o0, L_[i]), (h+o1, L_[i+1]), (-h-o1, L_[i+1])], ST, nrm=[(0, a[i, 0], -a[i, 1])]*2+[(0, b[i, 0], -b[i, 1])]*2, **S)
def capital_s(q, x, z, w, y): bar(q, x-w/2-.04, x+w/2+.04, y-.04, y+.14, z, z+.08, ST, **S); bar(q, x-w/2, x+w/2, y, y+.14, z+.08, z+.36, ST, **S); bar(q, x-w/2-.1, x+w/2+.1, y-.1, y+.14, z+.36, z+.5, ST, **S)
def dial(q, zc, r, y):
    n = 48; t = np.linspace(0, 2*np.pi, n, endpoint=False); q.add('solid', np.r_[[(0, y, zc)], np.c_[r*np.sin(t), np.full(n, y), zc+r*np.cos(t)]], [(0, (i+1) % n+1, i+1) for i in range(n)], np.r_[[(0, 0)], np.c_[np.sin(t), np.cos(t)]], 'plastic', nrm=(0, -1, 0), tint=(1, .93, .78), glow=2.1)
    def rod(an, r0, r1, w0, w1, o, mat='metal_dark', tint=(.5, .5, .5)): d = A(np.sin(an), np.cos(an)); e = A(d[1], -d[0]); f = lambda a, w: (d*a+e*w); P_ = [f(r0, -w0), f(r0, w0), f(r1, w1), f(r1, -w1)]; F_ = [(p[0], y-o, zc+p[1]) for p in P_]; B_ = [(p[0], y-o+.02, zc+p[1]) for p in P_]; q.quad('solid', F_, mat, tint=tint); [q.quad('solid', [B_[i], B_[(i+1) % 4], F_[(i+1) % 4], F_[i]], mat, tint=tint) for i in range(4)]
    for i in range(12): a = i*np.pi/6; [rod(a+d_, .8*r, .97*r, .042, .05, .025) for d_ in ((-.05, .05) if i % 3 == 0 else (0,))]
    for i in range(60):
        if i % 5: a = i*np.pi/30; rod(a, .92*r, .97*r, .012, .012, .02)
    H, M_ = np.radians(152.5), np.radians(30.); rod(H, -.2*r, .56*r, .085, .055, .06); rod(M_, -.25*r, .88*r, .06, .035, .09); lathe(q, [(.08, 0), (.08, .13), (0, .15)], (0, 0, 0), BRZ, n=10, M=A([1, 0, 0, 0], [0, 0, -1, y], [0, 1, 0, zc], [0, 0, 0, 1]), **BZ)
for k in range(4): side(k, face)
flat(m, Polygon([(TC[0]+a, TC[1]+b) for a, b in ((-3.65, -3.65), (3.65, -3.65), (3.65, 3.65), (-3.65, 3.65))]), ST, T0+2.83, **S2)
def top(q):
    z = 8.4+1.74; n = 8; r = 1.95                                                 # eight-sided lantern with columns and a dome
    r = 1.5; lathe(q, [(r, z-.05), (r, z+.18), (r-.06, z+.22), (.2, z+.23)], (0, 0, 0), ST, n=8, crease=10, **S)
    for i in range(8): t = i*np.pi/4; lathe(q, [(.13, 0), (.13, .06), (.09, .1), (.08, .92), (.13, 1.0), (.14, 1.08)], (1.2*np.cos(t), 1.2*np.sin(t), z+.22), ST, n=6, **S)
    lathe(q, [(.62, z+.22), (.62, z+1.3)], (0, 0, 0), 'plastic', n=10, tint=(1, .78, .5), glow=6.)
    lathe(q, [(.6, z+1.3), (1.34, z+1.3), (1.34, z+1.42), (1.5, z+1.5), (1.52, z+1.58), (1.25, z+1.62), (1.25, z+1.7)], (0, 0, 0), ST, n=16, **S)
    a = np.linspace(0, np.pi/2*.92, 7); lathe(q, [(1.22*np.cos(x), z+1.7+1.0*np.sin(x)) for x in a], (0, 0, 0), 'metal_panel', n=16, tint=(.42, .6, .5))
    for i in range(8): t = i*np.pi/4; tube(q, [(1.25*np.cos(x)*np.cos(t), 1.25*np.cos(x)*np.sin(t), z+1.7+1.03*np.sin(x)) for x in a], .04, 'metal_panel', n=3, ends=False, tint=(.42, .6, .5))
    lathe(q, [(.2, z+2.6), (.2, z+2.68), (.1, z+2.74), (.14, z+2.9), (.05, z+3.1), (.02, z+4.2)], (0, 0, 0), BRZ, n=6, **BZ)
q = Mesh(); top(q); m.join(q, place((TC[0], TC[1], T0), -TA))
LT.append(lamp([*TC, T0+10.9], WARM, 110, .7, 'inner'))
for k in range(4):                                                                 # uplights at the foot of the clock stage
    a = k*np.pi/2; d = A(np.sin(a-TA), -np.cos(a-TA)); e = A(d[1], -d[0])
    for s in (-1, 1): LT.append(lamp([*(TC+d*3.75+e*s*1.7), T0+3.0], WARM, 750, .08, 'up', dir=[*(-d*.35), 1], angle=80))
for x in JO[1:-1]: LT.append(lamp(world(x, -1.3, 6.55), WARM, 1600, .06, 'up', dir=[*(P.at([x])[2][0]*.2), 1], angle=48))      # uplights along the pilasters, standing on the belt
for i, x in enumerate(CX): LT.append(lamp(world(x, -.9, 24.2), WARM, 320, .06, 'up', dir=[*(P.at([x])[2][0]*.35), 1], angle=90))
for x in CX: LT.append(lamp(world(x, -.5, 2.2), (1, .8, .58), 40, .6, 'spill', dir=[*(-P.at([x])[2][0]), -.35], angle=140))
for x in np.linspace(3, P.len-3, 5): LT.append(lamp(world(x, -20, 9.), (1, .84, .64), 8500, .5, 'wash', dir=[*P.at([x])[2][0], .3], angle=78))      # soft wash from the roofs opposite, no visible lamp
def fittings(q):
    for x in JO[1:-1]: bar(q, x-.12, x+.12, -.42, -.3, Zb+1.0, Zb+1.14, 'metal_dark', '', tint=(1, 1, 1)); q.quad('solid', [(x-.1, -.41, Zb+1.146), (x+.1, -.41, Zb+1.146), (x+.1, -.31, Zb+1.146), (x-.1, -.31, Zb+1.146)], 'plastic', tint=(1, .8, .55), glow=14.)
mk(fittings)
out('clock', m, LT)
