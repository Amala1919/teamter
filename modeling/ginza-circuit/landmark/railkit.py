"""Brick arcade, steel bridge, masts and trains of the elevated railway"""
from lib import *
BR = [dict(tint=t) for t in ((1, 1, 1), (.8, .78, .76), (1.12, 1.02, .94))]; STN = dict(tint=(.8, .78, .74)); CON = dict(tint=(.85, .84, .82)); IRON = dict(tint=(.32, .4, .37)); DK = dict(tint=(.7, .7, .72)); GAL = dict(tint=(.8, .8, .8))
RED, NAVY, WOODT = (.62, .06, .04), (.05, .08, .2), (.62, .5, .4)
def spline(pts, step):
    """evenly spaced points along a smooth line through pts"""
    from scipy.interpolate import PchipInterpolator
    p = np.asarray(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, int(round(l[-1]/step))); u = np.linspace(0, l[-1], n+1); return np.c_[PchipInterpolator(l, p[:, 0])(u), PchipInterpolator(l, p[:, 1])(u)]
def seg_arch(w, rise): r = ((w/2)**2+rise**2)/(2*rise); return r, np.arcsin(w/2/r)
class Arcade:
    """one bay after the other along a ground line; g = ground height per bay"""
    pier = 1.7; zs = 2.55; rise = 2.35; deep = .55; ztop = 9.05
    def __init__(s, pts, m, L, z=None, parapet=1.0, zdeck=9.73):
        s.P = Path(pts, smooth=40); s.m, s.L = m, L; s.par, s.zd = parapet, zdeck; s.n = len(s.P.l); c = (s.P.p[:-1]+s.P.p[1:])/2; n = -s.P.nin; s.g = ground(c+n*.8) if z is None else np.full(s.n, z)
    def world(s, u, y, z): p, o, n, t = s.P.at([u]); return [*(p[0]+n[0]*y), z]
    def bay(s, i, fill, k=0, inner=26.):
        P = s.P; a, b = P.U[i], P.U[i+1]; g = s.g[i]; q = Mesh(); w = b-a-s.pier; x0, x1 = a+s.pier/2, b-s.pier/2; xc = (a+b)/2; zs = g+s.zs; r, an = seg_arch(w, s.rise); zc = zs+s.rise-r; z0 = min(g, *(s.g[max(i-1, 0):i+2]))-.25; T = BR[[0, 0, 1, 0, 2, 0, 0, 1, 2][(i*5+k) % 9]]; T2 = BR[[0, 1, 0, 0, 2][(i*3+k) % 5]]; ring = .52; B = 'brick_red'
        for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], div(z0, zs, 1.4), B, 0., **T)                                       # piers
        ths = np.linspace(-an, an, 13); X = xc+(r)*np.sin(ths); Z = zc+(r)*np.cos(ths); X[0], X[-1] = x0, x1; zt = s.ztop
        for u0, u1 in ((a, x0), (x1, b)): grid(q, [u0, u1], [zs, (zs+zt)/2+.3, zt], B, 0., **T)
        for j in range(12):
            for f0, f1 in ((0, .5), (.5, 1)): h = lambda e, f: Z[e]*(1-f)+zt*f; q.quad('solid', [(X[j], 0, h(j, f0)), (X[j+1], 0, h(j+1, f0)), (X[j+1], 0, h(j+1, f1)), (X[j], 0, h(j, f1))], B, uv=[(X[j], h(j, f0)), (X[j+1], h(j+1, f0)), (X[j+1], h(j+1, f1)), (X[j], h(j, f1))], nrm=(0, -1, 0), **T)
        # ring of radial bricks, proud of the wall
        t = np.linspace(an, -an, 13)
        for (h0, o0), (h1, o1), nn in (((0, 0), (0, .06), 0), ((0, .06), (ring, .06), 1), ((ring, .06), (ring, 0), 2)):
            for j in range(12):
                f = lambda tt, h, o: (xc-(r+h)*np.sin(tt), -o, zc+(r+h)*np.cos(tt)); q.quad('solid', [f(t[j], h0, o0), f(t[j+1], h0, o0), f(t[j+1], h1, o1), f(t[j], h1, o1)], B, uv=[(h0+o0, -t[j]*r), (h0+o0, -t[j+1]*r), (h1+o1, -t[j+1]*r), (h1+o1, -t[j]*r)], **T2)
        # soffit and jambs
        d = inner if fill == 'passage' else s.deep
        for y0, y1 in zip(div(0, d, 3.)[:-1], div(0, d, 3.)[1:]):
            for j in range(12): q.quad('solid', [(X[j], y0, Z[j]), (X[j], y1, Z[j]), (X[j+1], y1, Z[j+1]), (X[j+1], y0, Z[j+1])], B, uv=[(j*.7, y0), (j*.7, y1), (j*.7+.7, y1), (j*.7+.7, y0)], **BR[1])
            q.quad('solid', [(x0, y0, z0), (x0, y1, z0), (x0, y1, zs), (x0, y0, zs)], B, uv=[(y0, z0), (y1, z0), (y1, zs), (y0, zs)], **BR[1]); q.quad('solid', [(x1, y1, z0), (x1, y0, z0), (x1, y0, zs), (x1, y1, zs)], B, uv=[(y1, z0), (y0, z0), (y0, zs), (y1, zs)], **BR[1])
        # stone: foot, springing, keystone
        for u0, u1, e0, e1 in ((a, x0, 0, .05), (x1, b, .05, 0)):
            bar(q, u0-e0, u1+e1, -.07, .1, z0, g+.42, 'granite_rough', 'Yz', **STN); bar(q, u0-e0, u1+e1, -.09, .12, zs-.3, zs, 'granite_rough', 'Y', **STN)
        zk = zc+r; q.box((xc-.24, -.16, zk-.06), (xc+.24, .1, zk+ring+.14), 'granite_rough', skip='Y', **STN)
        # cornice: two brick steps, dentils, stone slab, parapet, handrail
        sweep(q, [(0, zt-.62), (.06, zt-.62), (.06, zt-.5), (0, zt-.46)], [a, b], B, caps=False, **T)
        n = 18
        for j in range(n): u = a+(b-a)*(j+.5)/n; bar(q, u-.12, u+.12, -.12, 0, zt-.3, zt-.05, B, 'YZ', **T)
        sweep(q, [(0, zt-.05), (.16, zt-.05), (.16, zt+.12), (.3, zt+.14), (.32, zt+.38), (.1, zt+.46)], [a, xc, b], 'granite_rough', caps=False, **STN)
        zp = s.zd+s.par; sweep(q, [(.1, zt+.45), (.1, zp-.1), (.15, zp-.1), (.15, zp), (-.15, zp)], [a, xc, b], 'concrete', caps=False, **CON)
        for u in (a+.02, a+(b-a)/3, a+2*(b-a)/3): tube(q, [(u, -.02, zp), (u, -.02, zp+.55)], .025, 'galvanized', n=5, **GAL)
        for h in (.28, .55): tube(q, [(a, -.02, zp+h), (b, -.02, zp+h)], .022, 'galvanized', n=5, ends=False, **GAL)
        # gutter pipe, cables, bracket lamp, number plate
        for h, rr in ((-.86, .035), (-.96, .025), (-1.04, .045)): tube(q, [(a, -.07-rr, zt+h), (xc, -.07-rr, zt+h-.02), (b, -.07-rr, zt+h)], rr, 'metal_dark', n=5, ends=False, **DK)
        if i % 2 == 0:
            u = a+.32; tube(q, [(u, -.3, zt+.1), (u, -.22, zt-.15), (u, -.13, zt-.5), (u, -.13, g+.35), (u, -.22, g+.1)], .06, 'galvanized', n=7, tint=(.6, .62, .6))
            for z in np.arange(g+.8, zt-.6, 1.7): bar(q, u-.09, u+.09, -.15, 0, z, z+.05, 'galvanized', **GAL)
        else:
            u, z = a, zs+.55; tube(q, [(u, 0, z), (u, -.35, z+.22), (u, -.6, z+.15)], .022, 'metal_dark', n=5, **DK); lathe(q, [(.17, 0), (.14, .06), (.04, .12), (.03, .2)], (u, -.6, z-.05), 'metal_dark', n=9, **DK); lathe(q, [(0, -.06), (.07, -.03), (.08, .02)], (u, -.6, z-.03), 'plastic', n=8, tint=(1, .74, .42), glow=22.); s.L.append(lamp(s.world(u, -.6, z-.16), WARM, 70, .08))
            board(q, a-.17, a+.17, g+1.55, g+1.78, -.05, .05, 'road', None, back=(.12, .2, .4))
        getattr(s, 'f_'+fill)(q, x0+.02, x1-.02, xc, g, zs, zc, r, i*7+k, z0); bend(q, P, s.m)
    # ---- what stands in the arches; y = s.deep is the plane of the front ----
    def tymp(s, q, x0, x1, xc, z, zs, zc, r, y, mat, tint, n=12, du=None, **k):
        """fill between a level line z and the arch"""
        X = np.unique(np.r_[np.linspace(x0, x1, n+1)]); Z = zc+np.sqrt(np.maximum(r*r-(X-xc)**2, 0))+.12
        for j in range(n): 
            if max(Z[j], Z[j+1]) > z: a, b = max(Z[j], z+.001), max(Z[j+1], z+.001); q.quad('solid', [(X[j], y, z), (X[j+1], y, z), (X[j+1], y, b), (X[j], y, a)], mat, uv=[(X[j], z), (X[j+1], z), (X[j+1], b), (X[j], a)], nrm=(0, -1, 0), tint=tint, **k)
    def f_passage(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        for y in (3., 10., 17., 24.): 
            z = zc+r-.35; bar(q, xc-.6, xc+.6, y-.06, y+.06, z, z+.09, 'plastic', 'z', tint=(.5, .5, .5)); q.quad('solid', [(xc-.58, y+.05, z-.004), (xc+.58, y+.05, z-.004), (xc+.58, y-.05, z-.004), (xc-.58, y-.05, z-.004)], 'plastic', tint=(.92, 1, .95), glow=14.); s.L.append(lamp(s.world(xc, y, z-.12), (.9, 1, .93), 60, .2, 'tube'))
        for u in (x0+.12, x0+.25): tube(q, [(u, .1, zs+.35), (u, 25.8, zs+.35)], .04, 'galvanized', n=5, ends=False, **GAL)
        y = -.02; q.box((xc-1.6, -.2, zc+r-.62), (xc+1.6, -.12, zc+r-.34), 'kerb_paint', tint=(1, .8, .1)); board(q, xc-.9, xc+.9, zc+r+.62, zc+r+1.1, -.12, .1, 'road', pick('road', 1.8, .5, k), glow=0.)
    def f_shutter(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        y = s.deep; zb = g+2.75; n = 2 if k % 2 else 3; w = (x1-x0)/n; tn = [(.62, .66, .64), (.42, .5, .55), (.75, .72, .62)][k % 3]
        for j in range(n):
            a, b = x0+j*w, x0+(j+1)*w; q.quad('solid', [(a+.09, y, z0), (b-.09, y, z0), (b-.09, y, zb), (a+.09, y, zb)], 'corrugated', uv=[(z0, a), (z0, b), (zb, b), (zb, a)], tint=tn)
            for u in (a, b-.09): bar(q, u, u+.09, y-.08, y, z0, zb, 'galvanized', 'Yz', **GAL)
            bar(q, a+.3, b-.3, y-.02, y, g+.06, g+.14, 'metal_dark', **DK)
        bar(q, x0, x1, y-.34, y, zb, zb+.42, 'metal_panel', tint=(.55, .55, .52)); s.tymp(q, x0, x1, xc, zb+.42, zs, zc, r, y, 'plaster', (.62, .58, .5))
        s.unit(q, xc+1.2*(-1)**k, y, zb+.42, k); s.tubelamp(q, xc-.8*(-1)**k, y-.36, zb+.2, .9)
        if k % 2: board(q, x0+.35, x0+.8, g+1.3, g+1.95, y-.03, .025, 'shop', pick('shop', .6, .84, 0, 'plate'), back=(.9, .9, .85))
    def tubelamp(s, q, x, y, z, w, col=(.95, 1, .96), glow=18., p=45):
        bar(q, x-w/2, x+w/2, y-.08, y, z+.05, z+.1, 'galvanized', '', **GAL); lathe(q, [(0, 0), (.022, .001), (.022, w-.04), (0, w-.039)], (0, 0, 0), 'plastic', n=6, crease=30, M=A([0, 0, 1, x-w/2+.02], [1, 0, 0, y-.04], [0, 1, 0, z], [0, 0, 0, 1]), tint=col, glow=glow); s.L.append(lamp(s.world(x, y-.1, z-.05), col, p, .15, 'tube'))
    def unit(s, q, x, y, z, k):
        """air conditioner on brackets with pipe"""
        bar(q, x-.4, x+.4, y-.34, y-.02, z+.1, z+.68, 'plastic', '', tint=(.72, .71, .66)); lathe(q, [(.23, 0), (.23, .015), (.2, .02), (.05, .01), (0, .02)], (0, 0, 0), 'metal_dark', n=12, M=A([1, 0, 0, x-.1], [0, 0, -1, y-.341], [0, 1, 0, z+.39], [0, 0, 0, 1]), **DK)
        for u in (-.3, .3): bar(q, x+u-.02, x+u+.02, y-.4, y, z+.05, z+.1, 'galvanized', '', **GAL)
        tube(q, [(x+.42, y-.15, z+.3), (x+.55, y-.1, z+.25), (x+.57, y-.06, z-.3)], .025, 'plastic', n=5, tint=(.8, .78, .7))
    def f_storage(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        y = s.deep; zb = g+2.5; mat, tn = [('concrete', (.8, .78, .74)), ('plaster', (.55, .56, .52))][k % 2]; dx = x0+1.0; dw = 1.9
        wall(q, x0, x1, z0, zb+.35, [(dx, dx+dw, z0+.01, zb-.2), (x1-2.6, x1-.7, g+1.5, g+2.2)], mat, y=y, du=2.6, dz=1.5, depth=.14, tint=tn); s.tymp(q, x0, x1, xc, zb+.35, zs, zc, r, y, mat, tn)
        for j in range(2): a = dx+j*dw/2; bar(q, a+.01, a+dw/2-.01, y+.07, y+.12, g+.02, zb-.21, 'steel_paint', 'Yz', tint=[(.2, .3, .3), (.42, .42, .38)][k % 2]); h = a+(dw/2-.12 if j == 0 else .08); bar(q, h, h+.04, y+.02, y+.07, g+.95, g+1.15, 'chrome', '')
        q.quad('solid', [(x1-2.6, y+.1, g+1.5), (x1-.7, y+.1, g+1.5), (x1-.7, y+.1, g+2.2), (x1-2.6, y+.1, g+2.2)], 'louver', tint=(.6, .6, .6)); s.unit(q, x1-1.6, y, zb+.45, k); s.tubelamp(q, dx+dw/2, y-.02, zb-.05, .6, p=30)
        for u, z1 in ((x0+.45, zs+1.2), (x0+.6, zs+.9)): tube(q, [(u, y-.06, g), (u, y-.06, z1)], .03, 'galvanized', n=5, **GAL)
        bar(q, x0+.3, x0+.72, y-.2, y, g+1.0, g+1.6, 'plastic', tint=(.6, .6, .55)); 
        for j in range(3+k % 3): c = (.75, .6, .08) if j % 2 else (.1, .22, .5); crate(q, x1-.75-.0*j, y-.42, g+.31*j, c)
    def f_bar(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        """small eatery: timber front, half curtain, red lanterns, lit sign"""
        y = s.deep; zb = g+2.15; W = 'wood'; wt = [WOODT, (.32, .22, .16), (.9, .72, .5)][k % 3]; lite = [(1, .7, .4), (1, .78, .5), (1, .74, .45)][k % 3]; n = 6; w = (x1-x0)/n; dr = 2+k % 2
        for j in range(n):
            a, b = x0+j*w, x0+(j+1)*w; sill = g+(.0 if j == dr else .72)
            if j != dr: q.quad('solid', [(a, y, z0), (b, y, z0), (b, y, sill), (a, y, sill)], W, uv=[(z0, a), (z0, b), (sill, b), (sill, a)], tint=wt)
            for u in ([a, b-.05] if j == dr else [a+(w)*e/7 for e in range(7)]): bar(q, u, u+(.05 if j == dr else .028), y-.05, y+.0, sill, zb, W, 'YzZ', tint=wt)
            bar(q, a, b, y-.055, y, sill, sill+.06, W, 'YxX', tint=wt); 
        for a, b in ((0, dr), (dr, dr+1), (dr+1, n)):
            if b > a: u0, u1 = x0+a*w, x0+b*w; sill = g+(.0 if a == dr else .72); pane(q, u0, u1, sill, zb, y, 'cafe', k+a, lite, 3.4, wide=2.8)
        bar(q, x0, x1, y-.12, y+.02, zb, zb+.14, W, tint=wt); s.tymp(q, x0, x1, xc, zb+.14, zs, zc, r, y, ['wood', 'plaster', 'wood'][k % 3], [wt, (.7, .64, .5), wt][k % 3])
        # curtain in four cloths, a little open and wavy
        cw = min(2*w, 2.4); c0 = x0+(dr+.5)*w-cw/2; uv = pick('shop', cw, .6, k, 'noren'); cl = [NAVY, RED, (.5, .42, .3)][k % 3]; tube(q, [(c0-.1, y-.16, zb-.03), (c0+cw+.1, y-.16, zb-.03)], .016, W, n=5, tint=wt)
        for j in range(4):
            a, b = c0+cw*j/4+.012, c0+cw*(j+1)/4-.012; Y = lambda u, z: y-.16-.03*np.sin(u*9+k)*(zb-z)/.6; P_ = [(u, Y(u, z), z) for z in (zb-.62, zb-.04) for u in (a, (a+b)/2, b)]
            if uv: U = lambda u, z: (uv[0]+(uv[2]-uv[0])*(u-c0)/cw, uv[1]+(uv[3]-uv[1])*(z-zb+.62)/.58); q.add('sign', P_, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], [U(p[0], p[2]) for p in P_], 'shop', glow=.5)
            else: q.add('solid', P_, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], [(p[0], p[2]) for p in P_], 'fabric', tint=cl)
            q.add('solid', [(p[0], p[1]+.006, p[2]) for p in P_], [(1, 0, 4), (4, 0, 3), (2, 1, 5), (5, 1, 4)], [(p[0], p[2]) for p in P_], 'fabric', tint=cl)
        # lit board over the door and lanterns
        bw = min(3.6, (x1-x0)*.55); z = zb+.34; uv = pick('shop', bw, .65, k, 'fascia'); board(q, xc-bw/2, xc+bw/2, z, z+.66, y-.16, .16, 'shop', uv, glow=3., mat='wood', tint=wt, rim=.05, back=[(1, .8, .5), (.9, .2, .1), (1, .95, .85)][k % 3]); s.L.append(lamp(s.world(xc, y-.7, z+.2), lite, 40, .3, 'sign'))
        nl = 5
        for j in range(nl):
            u = x0+.6+(x1-x0-1.2)*j/(nl-1); 
            if abs(u-xc) < .1 and k % 2: continue
            chochin(q, u, y-.42, zb+.05-.1*(j % 2), .19, k+(0 if k % 3 else j)); s.L.append(lamp(s.world(u, y-.42, zb-.45), (1, .42, .2) if (k+(0 if k % 3 else j)) % 3 else (1, .75, .45), 14, .16, 'lantern'))
        tube(q, [(x0+.3, y-.42, zb+.34), (x1-.3, y-.42, zb+.34)], .012, 'metal_dark', n=4, **DK)
        for u in (x0+.35, x1-.35): tube(q, [(u, y-.42, zb+.34), (u, y, zb+.34)], .012, 'metal_dark', n=4, **DK)
        s.menu(q, x0+(dr+1)*w+.5, -.35, g, k); s.unit(q, x1-1.2, y, zs+.35, k) if k % 2 else None
        for j in range(2): crate(q, x0+.3, y-.3, g+.31*j, (.75, .55, .05))
        s.L.append(lamp(s.world(xc, y-.35, g+1.4), lite, 55, .8, 'spill', dir=[*(-s.P.at([xc])[2][0]), -.4], angle=150))
    def menu(s, q, x, y, g, k):
        uv = pick('shop', .5, .8, k, 'menu'); p = [(x-.28, y-.22, g+.02), (x+.28, y-.22, g+.02), (x+.28, y-.02, g+1.0), (x-.28, y-.02, g+1.0)]; q.quad('solid', p, 'wood', tint=(.4, .28, .2)); q.quad('solid', [(x+.28, y+.2, g+.02), (x-.28, y+.2, g+.02), (x-.28, y+.0, g+1.0), (x+.28, y+.0, g+1.0)], 'wood', tint=(.4, .28, .2)); n = np.cross(A(*p[1])-A(*p[0]), A(*p[3])-A(*p[0])); n /= np.linalg.norm(n); f = lambda a, b: A(*p[0])+(A(*p[1])-A(*p[0]))*a+(A(*p[3])-A(*p[0]))*b+n*.007
        plate(q, [f(.06, .12), f(.94, .12), f(.94, .96), f(.06, .96)], 'shop', uv, glow=.25, back=(.08, .1, .08))
    def f_glass(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        """wine bar: full arch in black steel and glass"""
        y = s.deep+.05; zt = zc+r-.02; lite = (1, .74, .46); pane(q, x0, x1, g, zt+.1, y+.02, 'cafe', k, lite, 3.2, wide=x1-x0+.1); K = dict(tint=(.6, .6, .6)); n = 6
        for j in range(n+1):
            u = x0+(x1-x0)*j/n; z = zc+np.sqrt(max(r*r-(u-xc)**2, 0)); u = min(max(u, x0+.03), x1-.03); bar(q, u-.03, u+.03, y-.08, y+.02, g, z, 'metal_dark', 'YzZ', **K)
        for z in (g+.0, g+.5, g+2.35, zs+.1): bar(q, x0, x1, y-.07, y+.02, z, z+.06, 'metal_dark', 'YxX', **K)
        bar(q, x0, x1, y-.04, y+.02, g+.06, g+.5, 'metal_dark', 'YxXzZ', **K)
        cl = [(.45, .04, .05), (.04, .16, .1), (.05, .07, .16)][k % 3]; a, b = xc-2.2, xc+2.2; z = g+2.95                         # awning
        q.quad('solid', [(a, y-1.05, z-.45), (b, y-1.05, z-.45), (b, y-.08, z), (a, y-.08, z)], 'fabric', tint=cl); q.quad('solid', [(b, y-1.05, z-.456), (a, y-1.05, z-.456), (a, y-.08, z-.006), (b, y-.08, z-.006)], 'fabric', tint=cl); plate(q, [(a, y-1.05, z-.7), (b, y-1.05, z-.7), (b, y-1.05, z-.45), (a, y-1.05, z-.45)], 'shop', pick('shop', 3, .25, k, 'awning'), glow=.3, back=cl)
        for u in (a+.02, b-.02): tube(q, [(u, y-1.04, z-.46), (u, y-.05, z-.46)], .012, 'metal_dark', n=4, **K)
        for u in (x0+.45, x1-.45): tube(q, [(u, 0, zs-.0), (u, -.14, zs+.0)], .015, 'brass', n=5, tint=(.6, .5, .4)); lathe(q, [(.07, -.12), (.08, 0), (.07, .12)], (u, .1, zs-.35), 'plastic', n=8, tint=(1, .75, .45), glow=9.); s.L.append(lamp(s.world(u, -.05, zs-.35), WARM, 22, .1))
        bw = 2.7; z = zs+.62; plate(q, [(xc-bw/2, y-.1, z), (xc+bw/2, y-.1, z), (xc+bw/2, y-.1, z+.5), (xc-bw/2, y-.1, z+.5)], 'shop', pick('shop', bw, .5, k+3, 'fascia'), glow=2.4, back=(1, .85, .6)); q.box((xc-bw/2-.03, y-.095, z-.03), (xc+bw/2+.03, y-.02, z+.53), 'metal_dark', skip='', **K)
        for u in (xc-2.9, xc+2.9): planter(q, u, -.35, g)
        s.menu(q, xc+1.3, -.5, g, k+1); s.L.append(lamp(s.world(xc, y-.5, g+1.7), lite, 80, .9, 'spill', dir=[*(-s.P.at([xc])[2][0]), -.4], angle=150))
    def f_brick(s, q, x0, x1, xc, g, zs, zc, r, k, z0):
        y = .3; h = [(xc-1.9, xc-.9, g+1.1, g+2.3), (xc+.9, xc+1.9, g+1.1, g+2.3)]; wall(q, x0, x1, z0, zs, h, 'brick_red', y=y, du=2.6, dz=1.5, depth=.12, **BR[1]); s.tymp(q, x0, x1, xc, zs, zs, zc, r, y, 'brick_red', BR[1]['tint'])
        for a in h:
            window(q, *a, y+.1, 'metal_dark', nx=3, nz=3, fr=.05, th=.025, room=room('office_dark office', k), light=(.9, .95, .8), glow=.35, fy=.03); bar(q, a[0]-.08, a[1]+.08, y-.07, y, a[2]-.1, a[2], 'granite_rough', **STN)
            for j in range(7): u = a[0]+.08+(a[1]-a[0]-.16)*j/6; tube(q, [(u, y-.05, a[2]), (u, y-.05, a[3])], .009, 'steel_rust', n=4, ends=False)
        s.unit(q, xc, y, zs+.1, k); tube(q, [(xc-.55, y-.06, zs+.2), (xc-.55, y-.06, g)], .03, 'plastic', n=5, tint=(.7, .68, .6))
def crate(q, x, y, z, c):
    for lo, hi in (((x-.2, y-.15, z), (x+.2, y+.15, z+.1)), ((x-.2, y-.15, z+.17), (x+.2, y+.15, z+.29))): q.box(lo, hi, 'plastic', tint=c)
    q.box((x-.185, y-.135, z+.1), (x+.185, y+.135, z+.17), 'plastic', skip='zZ', tint=tuple(v*.5 for v in c))
def planter(q, x, y, g):
    q.box((x-.25, y-.2, g), (x+.25, y+.2, g+.42), 'metal_dark', tint=(.6, .6, .6)); lv = tex('leaves.json'); n = [k for k in lv.get('leaf', lv).get('items', {})] if lv else []
def chochin(q, x, y, ztop, r, k=0):
    """paper lantern"""
    red = k % 3 != 0; c = (1, .13, .06) if red else (1, .82, .6); a = np.linspace(-1, 1, 7); pr = [(r*np.sqrt(max(1-(v*.86)**2, 0)), ztop-.62+.5*(v+1)/2) for v in a]; uv = pick('shop', .6, .9, 0, 'lantern', word='red' if red else 'white')
    if uv:
        t = np.linspace(0, 2*np.pi, 13)-np.pi/2; P_ = [(x+R*np.cos(b), y+R*np.sin(b), z) for R, z in pr for b in t]; N = [(np.cos(b), np.sin(b), .6*(v)) for v in a for b in t]; o = 13; T = [f for i in range(6) for j in range(12) for f in ((i*o+j, i*o+j+1, i*o+j+1+o), (i*o+j, i*o+j+1+o, i*o+j+o))]; w = abs(((np.arange(13)/12*2+.5) % 1)); U_ = [(uv[0]+(uv[2]-uv[0])*min(max(.5+np.sin(b+np.pi/2)*.5*(1 if np.sin(b) < 0 else -1), 0), 1), uv[1]+(uv[3]-uv[1])*(.08+.84*i/6)) for i in range(7) for b in t]; q.add('sign', P_, T, U_, 'shop', nrm=N, glow=2.6)
    else: lathe(q, pr, (x, y, 0), 'plastic', n=12, tint=c, glow=2.6)
    for z in (ztop-.12-.02, ztop-.64): lathe(q, [(0, 0), (r*.55, 0), (r*.55, .04), (0, .041)], (x, y, z), 'metal_dark', n=8, crease=30, tint=(.4, .4, .4))
    tube(q, [(x, y, ztop-.1), (x, y, ztop+.29)], .006, 'metal_dark', n=3, ends=False)
# ---- steel bridges ----------------------------------------------------------------------------
def girder(m, p, q, zb, h, mat='steel_paint', tint=(.32, .4, .37), fl=.4, step=1.6, outside=0, riv=False, seg=6.):
    """riveted plate girder from p to q (xy), underside zb. outside = side (+1 left, -1 right) that gets rivets"""
    p, q = A(*p), A(*q); l = np.linalg.norm(q-p); M = frame(p, q, zb); k = dict(tint=tint); n = max(1, int(round(l/seg)))
    for x0, x1 in zip(np.linspace(0, l, n+1)[:-1], np.linspace(0, l, n+1)[1:]):
        a, b = 'x' if x0 > 0 else '', 'X' if x1 < l else ''
        m.box((x0, -fl/2, 0), (x1, fl/2, .035), mat, M, skip=a+b, **k); m.box((x0, -fl/2, h-.035), (x1, fl/2, h), mat, M, skip='Z'+a+b, **k); m.box((x0, -.012, .035), (x1, .012, h-.035), mat, M, skip='zZ'+a+b, **k)
        for z in (.035, h-.15): m.box((x0, -.11, z), (x1, .11, z+.115), mat, M, skip='xX'+('z' if z < .1 else 'Z'), **k)
    ns = int(l/step)
    for i in range(ns+1): x = l*i/ns; m.box((min(x, l-.02), -.12, .15), (min(x, l-.02)+.02, .12, h-.15), mat, M, skip='zZ', **k)
    if riv and outside:
        W = lambda x, y, z: (M@A(x, y, z, 1))[:3]; s = outside; nn = M[:3, 1]*s
        for z in (.095, h-.095): rivets(m, W(0, s*.11, z), W(l, s*.11, z), nn, mat, .17, **k)
        for i in range(1, ns): x = l*i/ns; rivets(m, W(x-.05, s*.012, .2), W(x-.05, s*.012, h-.2), nn, mat, .17, **k)
def column(m, xy, z0, z1, mat='steel_paint', tint=(.32, .4, .37), s=.42, yaw=0., stone=.7):
    """steel column of four angles and lattice plates on a stone foot"""
    M = place((*xy, 0), yaw); k = dict(tint=tint); m.box((-s*.85, -s*.85, z0-.1), (s*.85, s*.85, z0+stone), 'granite_rough', M, skip='z', **STN); a = s/2; z0 += stone
    m.box((-a-.08, -a-.08, z0), (a+.08, a+.08, z0+.06), mat, M, skip='z', **k); m.box((-a-.1, -a-.1, z1-.08), (a+.1, a+.1, z1), mat, M, **k)
    for x in (-1, 1):
        for y in (-1, 1): m.box((min(x*a, x*(a-.1)), min(y*a, y*(a-.1)), z0+.06), (max(x*a, x*(a-.1)), max(y*a, y*(a-.1)), z1-.08), mat, M, skip='zZ', **k)
    m.box((-a+.02, -a+.02, z0+.06), (a-.02, a-.02, z1-.08), mat, M, skip='zZ', tint=tuple(v*.8 for v in tint)); n = int((z1-z0-.4)/.55)
    W = lambda x, y, z: (M@A(x, y, z, 1))[:3]
    for i in range(n):
        z = z0+.3+i*.55
        for (x0, y0), (x1, y1), nn in (((-a, -a-.004), (a, -a-.004), (0, -1)), ((a+.004, -a), (a+.004, a), (1, 0)), ((a, a+.004), (-a, a+.004), (0, 1)), ((-a-.004, a), (-a-.004, -a), (-1, 0))):
            m.quad('solid', [W(x0, y0, z), W(x1, y1, z+.36), W(x1, y1, z+.44), W(x0, y0, z+.08)], mat, tint=tint)
def bridge(m, L, W0, W1, E0, E1, zu, zd, n, cols, fascia='steel', h=None, lamps=2, colour=(.32, .4, .37), board_=True):
    """deck over the road: W0->W1 one edge, E0->E1 the other (xy, from one bank to the other), zu underside of girders, zd deck. cols: list of fractions 0..1 along the span with columns"""
    W0, W1, E0, E1 = map(lambda v: A(*v), (W0, W1, E0, E1)); h = h or zd-zu-.12; f = lambda a, b: (W0*(1-a)+E0*a)*(1-b)+(W1*(1-a)+E1*a)*b; k = dict(tint=colour); span = np.linalg.norm(W1-W0)
    for i in range(n): a = i/(n-1); girder(m, f(a, 0), f(a, 1), zu, h, tint=colour, outside=0 if 0 < i < n-1 else (1 if i == 0 else -1)*(1 if np.cross(np.r_[W1-W0, 0], np.r_[E0-W0, 0])[2] < 0 else -1), riv=i in (0, n-1), fl=.4)
    nb = int(span/3.2)                                                             # cross bracing between the girders, deck plate above
    for j in range(nb+1):
        b = (j+.5)/(nb+1)
        for i in range(n-1):
            p, q = f(i/(n-1), b), f((i+1)/(n-1), b); P0, P1 = A(*p, zu+.22), A(*q, zu+h-.22); Q0, Q1 = A(*p, zu+h-.22), A(*q, zu+.22); beam(m, P0, P1, .012, .09, 'steel_paint', **k); beam(m, Q0, Q1, .012, .09, 'steel_paint', **k); beam(m, A(*p, zu+.2), A(*q, zu+.2), .08, .08, 'steel_paint', skip='xX', **k)
    na, nb = max(2, int(np.linalg.norm(E0-W0)/3)), max(2, int(span/3))
    for i in range(na):
        for j in range(nb): c = [f(a/na, b/nb) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]; c = c if np.cross(np.r_[c[1]-c[0], 0], np.r_[c[2]-c[0], 0])[2] < 0 else c[::-1]; m.quad('solid', [(*x, zu+h+.02) for x in c], 'steel_rust', uv=[tuple(x) for x in c], tint=(.55, .55, .55)); m.quad('solid', [(*x, zd+.25) for x in c[::-1]], 'roof', uv=[tuple(x) for x in c[::-1]])
    for p, q, s_ in ((W0, W1, 1), (E0, E1, -1)):                                   # edge of the deck
        o_ = (1 if np.cross(np.r_[W1-W0, 0], np.r_[E0-W0, 0])[2] < 0 else -1)*s_; r = [(*p, zu+h), (*q, zu+h), (*q, zd+.25), (*p, zd+.25)]; r = r if o_ < 0 else [r[1], r[0], r[3], r[2]]; m.quad('solid', r, 'steel_paint', **k)
    for b in cols:                                                                 # cross-head and columns
        p, q = f(0, b), f(1, b); d = (q-p)/np.linalg.norm(q-p); l = np.linalg.norm(q-p); girder(m, p-d*.25, q+d*.25, zu-.62, .6, tint=colour, fl=.5, step=1.2, seg=4.); nc = max(2, int(round(l/6.))+1)
        for i in range(nc): x = p+(q-p)*(.04+.92*i/(nc-1)); g = ground(x)[0]; column(m, x, g, zu-.62, tint=colour, yaw=np.arctan2(d[1], d[0]))
    out_ = 1 if np.cross(np.r_[W1-W0, 0], np.r_[E0-W0, 0])[2] < 0 else -1          # sides: walkway bracket, cable, handrail
    for (p, q), s in (((W0, W1), out_), ((E0, E1), -out_)):
        d = (q-p)/np.linalg.norm(q-p); nn = A(-d[1], d[0])*s; l = np.linalg.norm(q-p)
        for x in np.arange(.4, l, 1.6): c = p+d*x; beam(m, A(*(c+nn*.1), zu+h-.1), A(*(c+nn*.95), zu+h+.06), .06, .08, 'steel_paint', **k)
        a, b = p+nn*.95, q+nn*.95; wa, wb = p+nn*.2, q+nn*.2; r = [(*wa, zu+h+.1), (*wb, zu+h+.1), (*b, zu+h+.1), (*a, zu+h+.1)]; up = np.cross(A(*r[1])-A(*r[0]), A(*r[2])-A(*r[0]))[2] > 0; m.quad('solid', r if up else r[::-1], 'metal_perf', tint=(.7, .7, .7)); m.quad('solid', [(x, y, z-.03) for x, y, z in (r[::-1] if up else r)], 'metal_perf', tint=(.7, .7, .7))
        beam(m, A(*a, zu+h+.08), A(*b, zu+h+.08), .05, .16, 'steel_paint', **k)
        for z in (.55, 1.1): tube(m, [(*a, zu+h+z), (*b, zu+h+z)], .024, 'galvanized', n=5, ends=False, **GAL)
        for x in np.arange(0, l+.1, 2.): c = a+d*min(x, l); tube(m, [(*c, zu+h+.1), (*c, zu+h+1.1)], .024, 'galvanized', n=4, **GAL)
        for z, rr in ((.32, .05), (.5, .035)): tube(m, [(*(p+nn*.24), zu+h*z*1.3), (*(q+nn*.24), zu+h*z*1.3)], rr, 'metal_dark', n=5, ends=False, **DK)
    for p, q, s_ in ((W0, W1, 1), (E0, E1, -1)):                                   # striped height boards on the outer girders
        o_ = (1 if np.cross(np.r_[W1-W0, 0], np.r_[E0-W0, 0])[2] < 0 else -1)*s_; d = (q-p)/np.linalg.norm(q-p); nn = A(-d[1], d[0])*o_; e = d if o_ < 0 else -d; c = (p+q)/2+nn*.24; w_ = .32; k0 = 13
        for i in range(k0):
            x = (i-k0/2)*w_; hb = lambda u, z: (*(c+e*u), z); m.quad('solid', [hb(x, zu+.02), hb(x+w_, zu+.02), hb(x+w_+.2, zu+.36), hb(x+.2, zu+.36)], 'kerb_paint', tint=(1, .75, .05) if i % 2 == 0 else (.06, .06, .06))
        beam(m, A(*(c-e*w_*k0/2-nn*.03), zu+.19), A(*(c+e*(w_*k0/2+.2)-nn*.03), zu+.19), .05, .36, 'galvanized', **GAL)
    for i in range(lamps):                                                         # tube lamps under the deck
        for b in (.3, .7): c = f((i+.5)/lamps, b); e = (W1-W0)/span; z = zu+.12; M = frame(c, c+e, z); m.box((-.65, -.06, 0), (.65, .06, .08), 'plastic', M, skip='z', tint=(.6, .6, .6)); m.quad('solid', [(M@A(*v, 1))[:3] for v in ((-.63, .05, -.004), (.63, .05, -.004), (.63, -.05, -.004), (-.63, -.05, -.004))], 'plastic', tint=(.93, 1, .96), glow=16.); L.append(lamp([*c, z-.15], (.92, 1, .95), 130, .3, 'tube'))
def abutment(m, L, p, q, zt, inner=None, mat='brick_red', k=dict(tint=(1, 1, 1))):
    """end wall under a bridge: stone foot, corners and bearing shelf. Outside right of p -> q"""
    P = Path([p, q]); w = Mesh(); g = ground((P.p[0]+P.p[1])/2-P.nin[0]*.6)[0]; l = P.len; grid(w, div(0, l, 1.9), div(g-.3, zt, 1.4), mat, **k); sweep(w, [(.1, g-.3), (.1, g+.6), (0, g+.66)], div(0, l, 3), 'granite_rough', **STN); sweep(w, [(0, zt-.7), (.12, zt-.66), (.12, zt-.02), (-.6, zt)], div(0, l, 3), 'granite_rough', **STN)
    for i in range(int((zt-.7-g-.66)/.42)):
        z = g+.66+i*.42; e = .75 if i % 2 else .5
        for a, b in ((0, e), (l-e, l)): bar(w, a, b, -.035, 0, z+.01, z+.41, 'granite_rough', **STN)
    for x in np.arange(2.2, l-1, 5.5): tube(w, [(x, -.09, zt-.1), (x, -.09, g+.1)], .055, 'galvanized', n=6, tint=(.6, .62, .6))
    for z in (zt-.95, zt-1.1): tube(w, [(0, -.05, z), (l, -.05, z)], .03, 'metal_dark', n=5, ends=False, **DK)
    bend(w, P, m)
# ---- masts and wires --------------------------------------------------------------------------
def portal(m, a, b, zd, zc=6.6, tint=(.55, .57, .56)):
    """catenary frame over all tracks from a to b (xy): two lattice masts and a lattice beam"""
    a, b = A(*a), A(*b); l = np.linalg.norm(b-a); d = (b-a)/l; n = A(-d[1], d[0]); z1 = zd+zc; k = dict(tint=tint); s = .2; M = 'galvanized'
    for c in (a, b):
        for x in (-s, s):
            for y in (-s, s): p = c+d*x+n*y; beam(m, A(*p, zd-.3), A(*p, z1+.9), .06, .06, M, up=(*d, 0), skip='xX', **k)
        for i, z in enumerate(np.arange(zd, z1+.4, .8)):
            for y in (-s, s): e = 1 if i % 2 else -1; beam(m, A(*(c+n*y-d*s*e), z), A(*(c+n*y+d*s*e), z+.8), .01, .05, M, up=(*n, 0), skip='xX', **k); beam(m, A(*(c+n*y-d*s*e), z), A(*(c+n*y+d*s*e), z+.8), .05, .01, M, up=(*n, 0), skip='xX', **k)
    for z in (z1, z1+.6):
        for y in (-s, s): beam(m, A(*(a+n*y), z), A(*(b+n*y), z), .06, .06, M, skip='xX', **k)
    nb = int(l/1.2)
    for i in range(nb):
        for y in (-s, s): u0, u1 = l*i/nb, l*(i+1)/nb; e = i % 2; beam(m, A(*(a+d*u0+n*y), z1+.6*e), A(*(a+d*u1+n*y), z1+.6*(1-e)), .035, .035, M, skip='xX', **k)
def wires(m, p, zr, step=45.):
    """messenger and contact wire above a track line p (n,2)"""
    for a, b in zip(p[:-1], p[1:]):
        l = np.linalg.norm(b-a); t = np.linspace(0, 1, 7); q = a+(b-a)*t[:, None]; s = 1-(2*t-1)**2; zm = zr+6.2-.75*s; tube(m, np.c_[q, zm], .012, 'metal_dark', n=3, ends=False); tube(m, [(*a, zr+5.1), (*b, zr+5.1)], .012, 'metal_dark', n=3, ends=False)
        for i in range(1, 6): tube(m, [(*q[i], zr+5.1), (*q[i], zm[i])], .006, 'metal_dark', n=3, ends=False)
def signal(m, p, z, look, on=2):
    """colour light signal on a post; look = direction it shows to"""
    yaw = np.arctan2(look[1], look[0])+np.pi/2; M = place((*p, z), yaw); q = Mesh(); q.box((-.2, -.08, 2.2), (.2, .08, 3.5), 'metal_dark', tint=(.6, .6, .6)); tube(q, [(0, .12, 0), (0, .12, 3.4)], .05, 'galvanized', n=6)
    for i, c in enumerate(((1, .75, .1), (1, .08, .03), (.1, 1, .45), (1, .75, .1))):
        z_ = 2.42+i*.29; lathe(q, [(.085, 0), (.06, .02), (0, .03)], (0, 0, 0), 'plastic', n=10, M=A([1, 0, 0, 0], [0, 0, -1, -.08], [0, 1, 0, z_], [0, 0, 0, 1]), tint=c, glow=18. if i == on else .03); a = np.linspace(0, np.pi, 7); 
        for a0, a1 in zip(a[:-1], a[1:]): f = lambda a_, y: (.105*np.cos(a_), y, z_+.105*np.sin(a_)); r = [f(a0, -.08), f(a0, -.26), f(a1, -.22), f(a1, -.08)]; q.quad('solid', r, 'metal_dark'); q.quad('solid', r[::-1], 'metal_dark')
    m.join(q, M)
