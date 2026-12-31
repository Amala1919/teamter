"""Upper floors: one function per style, all take (k, v0, v1, o) = kit, bottom, top of the wall zone, options"""
import numpy as np
from kit import *
from shops import *
def floors(v0, v1, fh): return np.linspace(v0, v1, max(1, int(round((v1-v0)/fh)))+1)
def cells(a, b, w): return np.linspace(a, b, max(1, int(round((b-a)/w)))+1)
def grid(k, v0, v1, o):
    """stone or tile wall with a regular grid of windows; o: nx, ww, wh (shares), d, ribs, course, spand, pat (widths of windows in one bay)"""
    P = o['wall']; F = floors(v0, v1, o.get('fh', 3.6)); m = o.get('m', .35); fr = o.get('frame', 'fblack'); d = o.get('d', .22); nx = o.get('nx') or max(1, int(round((k.L-2*m)/o.get('cw', 2.9)))); X = np.linspace(m, k.L-m, nx+1); ww, wh = o.get('ww', .6), o.get('wh', .55); a, b = o.get('u0', 0), k.L; ops, W = [], []
    pat = o.get('pat')
    if pat: z = np.r_[0, np.cumsum(pat)]/sum(pat)*(k.L-2*m)+m; C = [((z[i]+z[i+1])/2, (z[i+1]-z[i])*ww) for i in range(len(pat))]
    else: C = [((X[i]+X[i+1])/2, (X[1]-X[0])*ww) for i in range(nx)]
    for f, (p, q) in enumerate(zip(F, F[1:])):
        h = q-p; c = p+h*(1-wh)*.62; e = c+h*wh
        for u, w_ in C: W.append((f, u-w_/2, u+w_/2, c, e))
        if o.get('course') and p > v0+.1: k.mould(0, k.L, [(0, p-.09), (.07, p-.05), (.07, p+.07), (0, p+.12)], o.get('trim', P), ends=False)
    if o.get('spand'):                     # window strips: dark panels between the windows of a column
        S = o['spand']; ops = [(u-w_/2, u+w_/2, v0+.25, v1-.35) for u, w_ in C]; k.wall(0, k.L, v0, v1, 0, ops, P)
        for (A, B, c, e) in ops: k.reveal(A, B, c, e, 0, d, P)
        for f, A, B, c, e in W: k.win(A, B, c, e, .1, -d+.1, S, fr, nm=o.get('nm', 1), tr=o.get('tr', ()), fl=f, sill=False); 
        for u, w_ in C:
            y = [v0+.25]+[z for f, A, B, c, e in W if abs((A+B)/2-u) < .01 for z in (c, e)]+[v1-.35]
            for c, e in zip(y[::2], y[1::2]):
                if e-c > .02: k.face(u-w_/2, c, u+w_/2, e, -d+.1, S)
    else:
        k.wall(0, k.L, v0, v1, 0, [w[1:] for w in W], P)
        for f, A, B, c, e in W:
            k.win(A, B, c, e, d, 0., o.get('rev', P), fr, nm=o.get('nm', 1 if B-A > 1.3 else 0), tr=o.get('tr', ()), fl=f, sill=o.get('sill', P) if o.get('sill', 1) else False)
            if o.get('sur') and c < 40: k.frame(A-.14, B+.14, c-.14, e+.14, 0, o.get('trim', P), .14, .05, out=True)
    if o.get('ribs'):
        rw = o['ribs']; x = np.r_[[(C[i][0]+C[i+1][0])/2 for i in range(len(C)-1)]]
        for u in [rw/2, *x, k.L-rw/2]: k.box(u-rw/2, v0, 0, u+rw/2, v1, o.get('rd', .14), o.get('trim', P), 'wv')
def curtain(k, v0, v1, o):
    """glass wall; o: ms (mullion spacing), sp (spandrel height), md (mullion depth), P spandrel, mid (transom share), slab"""
    F = floors(v0, v1, o.get('fh', 3.9)); fr = o.get('frame', 'fblack'); a, b = o.get('u0', 0), o.get('u1', k.L); w = o.get('w', -.06); U = cells(a, b, o.get('ms', 1.35)); sp = o.get('sp', .95); md = o.get('md', .14); P = o.get('sand', 'gdark'); mid = o.get('mid')
    for f, (p, q) in enumerate(zip(F, F[1:])):
        for x, y in zip(U, U[1:]): k.face(x, p, y, p+sp, w, P)
        k.row(U, p+sp, q, w, f, o.get('room', 4.5)); k.bar_h(p+sp, a, b, w, .055, md*.75, fr); k.bar_h(p, a, b, w, .055, md*.75, fr)
        if mid: k.bar_h(p+sp+(q-p-sp)*mid, a, b, w, .04, md*.6, fr)
        if o.get('slab'): k.box(a, p-.12, w, b, p+.14, w+o['slab'], o.get('slabP', 'panelw'), 'w')
    if not o.get('nomull'):
        for u in U: u = np.clip(u, a+.03, b-.03); k.box(u-.028, v0, w, u+.028, v1, w+md, fr, 'wv')
    k.bar_h(v1-.03, a, b, w, .06, md, fr)
    if o.get('w', -.06) < 0: k.face_down(a, b, v1, w, 0, o['wall']); k.q((a, v0, 0), (b, v0, 0), (b, v0, w), (a, v0, w), o['wall'])
def fins(k, v0, v1, o):
    """curtain wall behind standing fins; o: step, fd, fw, fin, stag (rows of fins shifted from floor to floor), gap"""
    curtain(k, v0, v1, dict(o, md=.07, ms=o.get('ms', o.get('step', 1.0)*o.get('every', 1)))); k.box(0, v0-.22, 0, k.L, v0+.02, o.get('fd', .3)+.05, o['wall'], 'w'); F = floors(v0, v1, o.get('fh', 3.9)); st, fd, fw, P = o.get('step', 1.), o.get('fd', .3), o.get('fw', .07), o.get('fin', 'panelw'); n = max(2, int(round(k.L/st))); X = np.linspace(fw/2+.01, k.L-fw/2-.01, n+1); s = X[1]-X[0]
    if o.get('stag'):
        for f, (p, q) in enumerate(zip(F, F[1:])):
            x = X[:-1]+s*(.25 if f % 2 else .75)
            for u in x: k.box(u-fw/2, p+.05, -.02, u+fw/2, q-.05, fd, P, 'w')
            k.box(0, p-.05, -.05, k.L, p+.05, fd*.6, 'fblack', 'w')
    else:
        g = o.get('gap', 0)
        for u in X:
            if g: [k.box(u-fw/2, p+g/2, -.02, u+fw/2, q-g/2, fd, P, 'w') for p, q in zip(F[::2], [*F[2::2], v1][:len(F[::2])]) if q-p > .5]
            else: k.box(u-fw/2, v0, -.02, u+fw/2, v1, fd, P, 'w')
    if o.get('floorcap'): [k.box(0, p-.1, 0, k.L, p+.1, fd+.05, o['floorcap'], 'w') for p in F[1:-1]]
def bands(k, v0, v1, o):
    """ribbon windows between parapet bands; o: sp, po (how far the bands stand out), m (end piers), d, round"""
    F = floors(v0, v1, o.get('fh', 3.7)); P = o['wall']; sp = o.get('sp', 1.55); po = o.get('po', .12); m = o.get('m', .5); d = o.get('d', .25); fr = o.get('frame', 'fblack'); a, b = m, k.L-o.get('mr', m); w = -d; U = cells(a, b, o.get('ms', 1.5)); T = o.get('trim', P)
    ops = [(a, b, p+sp*.72, q-sp*.28) for p, q in zip(F, F[1:])]; k.wall(0, k.L, v0, v1, 0, ops, o.get('pier', P))
    for f, (p, q) in enumerate(zip(F, F[1:])):
        c, e = p+sp*.72, q-sp*.28; k.reveal(a, b, c, e, 0, d, P); k.row(U, c, e, w+.004, f, 4.6); k.frame(a, b, c, e, w, fr, .05, .07); [k.bar_v(u, c, e, w, .05, .08, fr) for u in U[1:-1]]
        if o.get('mid'): k.bar_h(c+(e-c)*o['mid'], a, b, w, .04, .06, fr)
        lo, hi = (v0 if f == 0 else p-sp*.28), c
        if po:
            if o.get('round'): h = hi-lo; pr = [(0, lo)]+[(po*np.sin(t)**.6, lo+h*(1-np.cos(t))/2) for t in np.linspace(.25, np.pi-.25, 6)]+[(0, hi)]; k.mould(a-.05, b+.05, pr, P)
            else: k.box(a-.05, lo+.01, 0, b+.05, hi-.01, po, P, 'w'); k.box(a-.05, hi-.01, 0, b+.05, hi+.03, po+.03, T if T != P else fr, 'w')
        else: k.box(a-.03, c-.04, 0, b+.03, c+.005, .05, fr, 'w')
    if po and not o.get('round'): k.box(a-.05, v1-sp*.28, 0, b+.05, v1, po, P, 'w')
def rail(k, a, b, v, w, P='fgrey', h=1.1, solid=None, step=.12, sides=None):
    """balcony railing along u, returns to the wall at both ends"""
    if solid: k.box(a, v, w-.06, b, v+h, w, solid, ''); return
    k.box(a, v+h-.045, w-.05, b, v+h, w, P, ''); k.box(a, v+.07, w-.035, b, v+.1, w-.015, P, ''); [k.box(u-.008, v+.1, w-.033, u+.008, v+h-.045, w-.017, P, 'wvV') for u in np.arange(a+step/2, b, step)]
def stairs(k, a, b, p, q, w0, P='fgrey'):
    """one storey of open steel stair, two flights side by side in depth, seen from the street"""
    n = 9; m = (p+q)/2; xs = np.linspace(a+.35, b-.35, n+1); dv = (m-p)/n
    for i in range(n): k.box(xs[i], p+(i+1)*dv-.04, w0-1.0, xs[i+1]+.02, p+(i+1)*dv, w0, P, ''); k.box(xs[::-1][i+1], m+(i+1)*dv-.04, w0-2.1, xs[::-1][i]+.02, m+(i+1)*dv, w0-1.1, P, 'w')
    for (x0, y0, x1, y1, z) in ((xs[0], p, xs[-1], m, w0+.02), (xs[-1], m, xs[0], q, w0-1.08)):
        L_, R_ = ((x0, y0), (x1, y1)) if x0 < x1 else ((x1, y1), (x0, y0)); k.q((L_[0], L_[1]-.2, z), (R_[0], R_[1]-.2, z), (R_[0], R_[1]+.05, z), (L_[0], L_[1]+.05, z), P); k.rod((x0, y0+1., z), (x1, y1+1., z), .02, P, 5); [k.rod((x0+(x1-x0)*t, y0+(y1-y0)*t, z), (x0+(x1-x0)*t, y0+(y1-y0)*t+1., z), .012, P, 4) for t in (.0, .33, .66, 1.)]
def core(k, a, b, F, o, kind='stair'):
    """open stair or balcony bay, 1.3 to 2.2 m deep: slabs, back wall, steel door, lamp, railing"""
    d = 2.3 if kind == 'stair' else 1.1; P = o['wall']; B = o.get('core', 'plasterg')
    for f, (p, q) in enumerate(zip(F, F[1:])):
        on = k.r.random() < .85
        k.reveal(a, b, p, q, 0, d, B, 'bt'); k.box(a, p-.08, -d, b, p+.09, .0, P, 'wuU'); k.face(a, p, b, q, -d, B); dr = a+.12; k.box(dr, p+.09, -d, dr+.8, p+2.1, -d+.04, k.r.choice(['fgrey', 'fbrown', 'galv']), 'w'); k.box(dr+.7, p+1.0, -d+.04, dr+.74, p+1.12, -d+.09, 'chrome', 'w')
        k.box((a+b)/2-.3, q-.2, -d*.5-.05, (a+b)/2+.3, q-.1, -d*.5+.05, 'lamp', '', glow=9. if on else 0.); rail(k, a, b, p+.09, -.02, o.get('rail', 'fgrey'), 1.1, o.get('railsolid'))
        if kind == 'stair': stairs(k, a, b, p+.05, q+.05, -.12, 'fgrey')
        elif k.r.random() < .8: ac(k, b-.95 if b-dr > 1.9 else dr+.02, p+.09, -d+.35)
def ac(k, u, v, w, P='panel'):
    """outdoor unit of an air conditioner"""
    k.box(u, v+.05, w-.3, u+.8, v+.65, w, P, 'wv'); a = np.arange(13)*2*np.pi/12; k.smooth([(u+.3, v+.35, w+.006)]+[(u+.3+.23*np.cos(x), v+.35+.23*np.sin(x), w+.006) for x in a], [(0, i+1, i+2) for i in range(12)], [(0, 0)]*14, [(0, 0, 1)]*14, 'pblack'); [k.rod((u+.3+.24*np.cos(x), v+.35+.24*np.sin(x), w+.015), (u+.3-.24*np.cos(x), v+.35-.24*np.sin(x), w+.015), .004, 'fgrey', 3) for x in (0, .8, 1.6, 2.4)]; k.rod((u+.7, v+.2, w-.1), (u+.9, v+.0, w-.1), .02, 'fwhite', 5)
def pencil(k, v0, v1, o):
    """narrow house: stair or balcony bay on one side, a window and a tenant's sign on every floor; o: side, bw, kind"""
    F = floors(v0, v1, o.get('fh', 3.3)); P = o['wall']; bw = o.get('bw', 0 if k.L < 4 else min(2.3, k.L*.36)); sd = o.get('side', 'l' if k.r.random() < .5 else 'r'); a, b = (bw, k.L) if sd == 'l' else (0, k.L-bw); fr = o.get('frame', 'fgrey')
    if bw: x, y = (0.12, bw-.02) if sd == 'l' else (k.L-bw+.02, k.L-.12); core(k, x, y, F, o, o.get('kind', 'stair' if bw > 2.05 else 'balcony')); k.face(*((0, v0, x) if sd == 'l' else (y, v0, k.L)), v1, 0, P); k.face(*((y, v0, a) if sd == 'l' else (b, v0, x)), v1, 0, P)
    m = .28; ops = []
    for f, (p, q) in enumerate(zip(F, F[1:])): ops.append((a+m, b-m, p+o.get('sill', .95), q-o.get('head', .5)))
    k.wall(a, b, v0, v1, 0, ops, P)
    for f, (A, B, c, e) in enumerate(ops):
        n = max(1, int(round((B-A)/1.1)))-1; k.win(A, B, c, e, .16, 0, P, fr, nm=n, tr=(.72,) if e-c > 1.6 and o.get('tr', 1) else (), fl=f, sill=P)
        if o.get('course'): k.box(a, F[f]-.06, 0, b, F[f]+.08, .08, o.get('trim', P), 'w')
        if k.r.random() < o.get('ps', .45): w_ = min(B-A, 3.2); fascia(k, (A+B)/2-w_/2, (A+B)/2+w_/2, c-.78, c-.1, 0.0, .1, k.r.uniform(1.8, 3.5), 'fwhite')
        if k.r.random() < .25: vent(k, B-.25, c-.35)
def prewar(k, v0, v1, o):
    """stone front of the thirties: rusticated or plain base storey, pilasters or half columns, cornice with teeth, attic; o: nx, order (floors under the pilasters), arch (arched top row), col (round columns)"""
    P = o['wall']; T = o.get('trim', P); fr = o.get('frame', 'fbrown'); H = v1-v0; ca = min(1.1, H*.08); nx = o.get('nx') or max(2, int(round(k.L/3.1))); m = .5; X = np.linspace(m, k.L-m, nx+1); F = floors(v0+.45, v1-ca-.5, o.get('fh', 3.9)); pw = (X[1]-X[0])*.3; d = .32; ops = []
    for i in range(nx):
        for f, (p, q) in enumerate(zip(F, F[1:])): ops.append((X[i]+pw*.62, X[i+1]-pw*.62, p+.55, q-.32, f, i))
    top = len(F)-2; ar = o.get('arch', True); R = [(o_[1]-o_[0])/2 for o_ in ops][0]; k.wall(0, k.L, v0, v1, 0, ops, P)
    for a, b, c, e, f, i in ops:
        k.win(a, b, c, e, d, 0, P, fr, nm=1, tr=(.68,), fl=f, sill=T)
        if ar and f == top: archhead(k, a, b, e, 0, d, P, T)
        elif f < top and o.get('sp', True): k.box(a, e+.06, 0, b, e+.3, .035, T, 'w')
    k.mould(0, k.L, [(0, v0-.05), (.12, v0+.02), (.12, v0+.2), (.22, v0+.26), (.22, v0+.36), (0, v0+.42)], T)
    for i in range(nx+1):                 # pilasters with base and capital
        u = np.clip(X[i], pw/2+.02, k.L-pw/2-.02); y0, y1 = v0+.42, F[-1]+.1
        if o.get('col'): r = pw*.36; k.cyl(u, .02, r, y0+.35, y1-.5, P, 14, r1=r*.88); k.box(u-r*1.25, y0, 0, u+r*1.25, y0+.35, r*1.25, T, 'w'); k.box(u-r*1.3, y1-.5, 0, u+r*1.3, y1-.25, r*1.3, T, 'w'); k.box(u-r*1.15, y1-.25, 0, u+r*1.15, y1, r*1.1, T, 'w')
        else: k.box(u-pw/2, y0, 0, u+pw/2, y1, .16, P, 'w'); k.box(u-pw/2-.04, y0, 0, u+pw/2+.04, y0+.3, .21, T, 'w'); k.mould(u-pw/2-.05, u+pw/2+.05, [(.16, y1-.5), (.24, y1-.35), (.24, y1-.18), (.3, y1-.1), (.3, y1), (0, y1)], T)
    y = F[-1]+.1; e = .42 if o.get('col') else .3; k.mould(0, k.L, [(0, y), (e-.08, y), (e-.08, y+.35), (e, y+.4), (e, y+.45), (.2, y+.45), (.2, y+.62)], T)
    n = int(k.L/.42); [k.box(u-.09, y+.46, 0, u+.09, y+.62, .36, T, 'wV') for u in np.linspace(.2, k.L-.2, n)]; k.mould(0, k.L, [(.2, y+.62), (.55, y+.64), (.62, y+.78), (.62, y+.88), (0, y+.95)], T)
def archhead(k, a, b, e, w, d, P, T=None, n=10):
    """round head in the top of a hole a..b whose top is e: corner pieces, soffit, moulding"""
    r = (b-a)/2; c = (a+b)/2; t = np.linspace(np.pi, 0, n+1); x, y = c+r*np.cos(t), e-r+r*np.sin(t)*.999
    for i in range(n): k.q((x[i], y[i], w-.004), (x[i+1], y[i+1], w-.004), (x[i+1], e, w-.004), (x[i], e, w-.004), P)
    k.smooth([(x[i], y[i], z) for z in (w-d, w-.004) for i in range(n+1)], [q for i in range(n) for q in ((i, i+1, i+n+2), (i, i+n+2, i+n+1))], [(i*.2, z) for z in (0, d) for i in range(n+1)], [(-np.cos(q), -np.sin(q), 0) for _ in (0, 1) for q in t], P)
    if T:
        R = r+.16; X, Y = c+R*np.cos(t), e-r+R*np.sin(t)
        for i in range(n): k.q((x[i], y[i], w+.04), (x[i+1], y[i+1], w+.04), (X[i+1], Y[i+1], w+.04), (X[i], Y[i], w+.04), T); k.q((X[i], Y[i], w+.04), (X[i+1], Y[i+1], w+.04), (X[i+1], Y[i+1], w), (X[i], Y[i], w), T); k.q((x[i], y[i], w), (x[i+1], y[i+1], w), (x[i+1], y[i+1], w+.04), (x[i], y[i], w+.04), T)
def baywin(k, v0, v1, o):
    """tiled wall with bay windows; o: nb, bd (depth)"""
    P = o['wall']; F = floors(v0, v1, o.get('fh', 3.4)); nb = o.get('nb') or max(1, int(round(k.L/3.6))); X = np.linspace(0, k.L, nb+1); bd = o.get('bd', .55); fr = o.get('frame', 'fbrown'); T = o.get('trim', P); ops = []
    for i in range(nb): g = (X[i+1]-X[i])*.15; ops.append((X[i]+g, X[i+1]-g, v0+.3, v1-.35))
    k.wall(0, k.L, v0, v1, 0, ops, P)
    for (a, b, c, e) in ops:
        pts = [(a, 0), (a+.28, bd), (b-.28, bd), (b, 0)]
        for f, (p, q) in enumerate(zip(F, F[1:])):
            p0, q0 = max(p, c), min(q, e); s0, h0 = p0+.85, q0-.42; k.strip(pts, p0, s0, o.get('apron', P)); k.strip(pts, h0, q0, o.get('apron', P)); y = [(u, w-.05) for u, w in pts]; k.gstrip(pts, s0, h0, *k.lit(f, a))
            k.slab([(a-.02, 0), (a+.26, bd+.05), (b-.26, bd+.05), (b+.02, 0)], 0, s0-.05, s0+.03, fr)
            k.slab([(a-.02, 0), (a+.26, bd+.03), (b-.26, bd+.03), (b+.02, 0)], 0, h0-.03, h0+.03, fr)
            for u, w in ((a+.28, bd), (b-.28, bd)): k.box(u-.035, s0, w-.04, u+.035, h0, w+.02, fr, 'wvV')
            m = max(1, int(round((b-a-.56)/1.1))); [k.box(u-.025, s0, bd, u+.025, h0, bd+.04, fr, 'wvV') for u in np.linspace(a+.28, b-.28, m+1)[1:-1]]; k.box(a+.3, s0+(h0-s0)*.7, bd, b-.3, s0+(h0-s0)*.7+.04, bd+.035, fr, 'w')
        z = [(u, w) for u, w in pts]; k.slab(z, 0, c-.1, c, T); k.slab(z, 0, e, e+.12, T)
    [k.box(X[i]-.0, p-.05, 0, X[i+1], p+.05, .03, T, 'w') for i in range(nb) for p in F[1:-1:3]]
def bronze(k, v0, v1, o):
    """dark metal boutique with fine standing ribs and one tall lit window; o: slit (share), pos, rib, lat (gold lattice)"""
    P = o['wall']; T = o.get('trim', 'gold'); L = k.L; sw = L*o.get('slit', .32); u = L*o.get('pos', .5); a, b = max(.5, u-sw/2), min(L-.5, u+sw/2); e = v0+(v1-v0)*o.get('sh', .72); c = v0+.35; F = floors(c, e, o.get('fh', 3.9)); k.wall(0, L, v0, v1, 0, [(a, b, c, e)], P); k.reveal(a, b, c, e, 0, .45, T)
    x = -.45; U = cells(a, b, 1.5); k.frame(a, b, c, e, x, T, .06, .09)
    for f, (p, q) in enumerate(zip(F, F[1:])): k.panes(U, p, q, x+.004, k.r.choice(rooms('shop', 'shop_big', 'lobby')), (1.1, .98, .82)); k.box(a, q-.22, x, b, q+.05, x+.12, 'metal', 'w'); k.box(a, q-.24, x+.06, b, q-.225, x+.1, 'lamp', 'wuU', glow=6.)
    [k.bar_v(z, c, e, x, .05, .12, T) for z in U[1:-1]]; k.frame(a-.12, b+.12, c-.12, e+.12, 0, T, .12, .1, out=True)
    st = o.get('rib', .42); R = floors(v0, v1, o.get('rh', 7.4))
    for z in np.arange(st/2, L, st):
        for p, q in zip(R, R[1:]):
            for y0, y1 in ([(p, q)] if z < a-.15 or z > b+.15 else [(p, min(q, c-.13)), (max(p, e+.13), q)]):
                if y1-y0 > .1: k.box(z-.025, y0+.03, 0, z+.025, y1-.03, .07, o.get('ribP', P), 'w')
    for p in R[1:-1]: k.box(0, p-.02, 0, L, p+.02, .02, 'fblack', 'w')
    if o.get('lat'):                       # gold lattice in front of the window
        s = 1.05; r_ = .022
        for i in range(-int((e-c)/s)-1, int((b-a)/s)+1):
            for d_ in (1, -1):
                y0, y1 = c, e; g = lambda y: (a+i*s+(y-c)) if d_ > 0 else (b-i*s-(y-c)); lo, hi = sorted((g(y0), g(y1)))
                if hi < a or lo > b: continue
                ya = c+np.clip((a-(a+i*s)) if d_ > 0 else 0, 0, None) if d_ > 0 else c+max(0, (b-i*s)-b); yb = min(e, c+(b-(a+i*s))) if d_ > 0 else min(e, c+(b-i*s)-a)
                if yb-ya > .3: k.rod((g(ya), ya, -.05), (g(yb), yb, -.05), r_, T, 4)
def screen(k, v0, v1, o):
    """perforated metal panels in front of a glowing wall; o: pw, ph, gap, wave, glow, open"""
    g = o.get('glow', 1.2); L = k.L; k.face(0, v0, L, v1, -.02, 'lamp', g*.5); X, Y = cells(.02, L-.02, o.get('pw', 1.25)), floors(v0, v1, o.get('ph', 1.15)); gp = o.get('gap', .035); P = o.get('scr', 'perf'); r = k.r; ph = r.uniform(0, 6)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for j, (c, e) in enumerate(zip(Y, Y[1:])):
            y = lambda u, v: .12+o.get('wave', .12)*(1+.5*(np.sin(u*.9+v*.35+ph)+np.sin(v*.6-u*.4))); a_, b_, c_, e_ = a+gp, b-gp, c+gp, e-gp
            if r.random() < o.get('open', .06): k.panes([a_, b_], c_, e_, .0, r.choice(rooms('shop', 'cafe')), (1, .95, .85)); k.frame(a_, b_, c_, e_, .0, 'fblack', .05, .2, out=True); continue
            n = o.get('gl', .22)*r.uniform(.6, 1.3); w = y((a+b)/2, (c+e)/2); d = [y(a, c)-.03, y(b, c)-.03, y(b, e)+.03, y(a, e)+.03]; k.q((a_, c_, d[0]), (b_, c_, d[1]), (b_, e_, d[2]), (a_, e_, d[3]), P, round(n*8)/8); k.q((a_, e_, d[3]), (b_, e_, d[2]), (b_, e_, d[2]-.05), (a_, e_, d[3]-.05), 'galv')
            for u, s0, s1 in ((a_, d[0], d[3]), (b_, d[1], d[2])): q = [(u, c_, s0-.05), (u, c_, s0), (u, e_, s1), (u, e_, s1-.05)]; k.q(*(q if u == a_ else q[::-1][1:]+q[::-1][:1]), 'galv')
    for p in Y[::4]: k.box(0, p-.04, -.02, L, p+.04, .1, 'fgrey', 'w')
def louvre(k, v0, v1, o):
    """blades lying (or standing, o.vert) in front of dark glass; o: step, bd (depth), blade"""
    curtain(k, v0, v1, dict(o, md=.05, ms=o.get('ms', 2.2), w=-.3, sp=o.get('sp', .5))); L = k.L; st, bd, P = o.get('step', .42), o.get('bd', .24), o.get('blade', 'panel'); r = o.get('rails', 2.9)
    k.reveal(0, L, v0, v1, 0, .3, o['wall'], 'bt')
    if o.get('vert'):
        for u in np.arange(st/2, L, st): k.box(u-.03, v0, -.05, u+.03, v1, bd, P, 'w')
        [k.box(0, p-.1, -.1, L, p+.1, bd*.6, P, 'w') for p in floors(v0, v1, o.get('fh', 3.9))[1:-1]]
    else:
        for v in np.arange(v0+st/2, v1, st): k.q((0, v-.07, bd), (L, v-.07, bd), (L, v+.05, .0), (0, v+.05, .0), P); k.q((0, v+.02, -.0), (L, v+.02, -.0), (L, v-.1, bd), (0, v-.1, bd), P); k.q((0, v-.1, bd), (L, v-.1, bd), (L, v-.07, bd), (0, v-.07, bd), P)
        for u in cells(0, L, r): u = np.clip(u, .04, L-.04); k.box(u-.035, v0, -.28, u+.035, v1, .06, 'fgrey', 'w')
def punched(k, v0, v1, o):
    """white boutique: thick wall with openings of different size, thrown freely but on floor lines"""
    P = o['wall']; F = floors(v0, v1, o.get('fh', 3.9)); r = k.r; ops = []
    for f, (p, q) in enumerate(zip(F, F[1:])):
        u = r.uniform(.4, 1.6)
        while u < k.L-.9:
            w = min(r.choice([.6, .9, 1.4, 2.4, 3.2]), k.L-u-.4); h = r.choice([.6, .75, .75])*(q-p)
            if w > .5 and r.random() < o.get('dens', .8): c = p+(q-p-h)*r.choice([.35, .6]); ops.append((u, u+w, c, c+h, f))
            u += w+r.uniform(.5, 1.6)
    k.wall(0, k.L, v0, v1, 0, ops, P)
    for a, b, c, e, f in ops: k.win(a, b, c, e, .42, 0, P, o.get('frame', 'gold'), nm=0 if b-a < 1.7 else 1, fl=f, sill=False); k.lamp((a+b)/2, e-.006, -.2, .04, 20)
def tower(k, v0, v1, o):
    """office block: strong piers every bay, floors of windows set back between them; o: bay, pier, pd, nw, spand"""
    P = o['wall']; F = floors(v0, v1, o.get('fh', 4.)); n = max(1, int(round(k.L/o.get('bay', 6.4)))); X = np.linspace(0, k.L, n+1); pw, pd = o.get('pier', .9), o.get('pd', .25); fr = o.get('frame', 'fblack'); S = o.get('spand', P); wh = o.get('wh', .62); dz = o.get('d', .2)
    for i in range(n):
        a, b = X[i]+pw/2, X[i+1]-pw/2; m = o.get('nw') or max(1, int(round((b-a)/1.7))); U = np.linspace(a, b, m+1); t = o.get('mw', .22); ops = [(U[j]+(t/2 if j else 0), U[j+1]-(t/2 if j < m-1 else 0), p+(q-p)*(1-wh)*.6, p+(q-p)*(1-wh)*.6+(q-p)*wh, f) for f, (p, q) in enumerate(zip(F, F[1:])) for j in range(m)]; k.wall(a, b, v0, v1, 0, ops, S)
        for A, B, c, e, f in ops: k.win(A, B, c, e, dz, 0, S, fr, nm=0, tr=(.75,) if o.get('tr') else (), fl=f, sill=(S if o.get('sill', 1) and c < 30 else False))
    for i in range(n+1): a, b = max(0, X[i]-pw/2), min(k.L, X[i]+pw/2); k.face(a, v0, b, v1, 0, P); k.box(a+(.0 if i == 0 else 0), v0, 0, b, v1, pd, P, 'wv')
    if o.get('course'): [k.box(0, p-.12, 0, k.L, p+.12, o.get('cd', .12), o.get('trim', P), 'w') for p in F[1:-1:o['course']]]
def raw(k, v0, v1, o):
    """exposed concrete with one big deep opening per floor, thrown to alternate sides"""
    P = o['wall']; F = floors(v0, v1, o.get('fh', 3.8)); ops = []; L = k.L
    for f, (p, q) in enumerate(zip(F, F[1:])): w = L*(.62 if f % 3 else .8); a = .35 if f % 2 else L-.35-w; ops.append((a, a+w, p+.45, q-.5, f)); r_ = (.35, L-w-.7) if not f % 2 else (.7+w, L-.35); (r_[1]-r_[0] > .5) and ops.append((r_[0]+.1, min(r_[0]+.6, r_[1]), p+.45, q-.5, f))
    k.wall(0, L, v0, v1, 0, ops, P)
    for a, b, c, e, f in ops: k.win(a, b, c, e, .55, 0, P, 'fblack', nm=max(0, int((b-a)/2.)), fl=f, sill=False); k.box(a, c, -.12, b, c+.03, -.07, 'fgrey', 'w'); (b-a > 1) and rail(k, a+.02, b-.02, c-.05, -.06, 'fblack', 1.0, step=.14)
    for p in F[1:-1]: k.box(0, p-.012, -.001, L, p+.012, .004, 'fgrey', 'wuU')
def scales(k, v0, v1, o):
    """lozenge panels, each folded a little; some are windows"""
    P = o['wall']; s = o.get('s', 1.35); L = k.L; nx = max(2, int(round(L/s))); s = L/nx; ny = int(round((v1-v0)/s)); t = (v1-v0)/ny; k.face(0, v0, L, v1, -.12, o.get('back', 'fgrey')); r = k.r; cl = lambda u, v: (float(np.clip(u, 0, L)), float(np.clip(v, v0, v1)))
    hot = [(r.uniform(.1, .9)*L, r.uniform(v0+2, v1-2)) for _ in range(max(3, int(L*(v1-v0)/75)))]
    for j in range(2*ny+1):
        for i in range(nx+1):
            u = (i+(.5 if j % 2 else 0))*s; v = v0+j*t/2; g = .035; pts = [(u, v-t/2+g), (u+s/2-g, v), (u, v+t/2-g), (u-s/2+g, v)]; n = min(np.hypot(u-a, v-b) for a, b in hot)
            if u > L+.01 or (u-s/2 < -.01 and u+s/2 <= .01): continue
            edge = u-s/2 < -.01 or u+s/2 > L+.01 or v-t/2 < v0-.01 or v+t/2 > v1+.01
            if n < s*1.5 and r.random() < .7 and not edge:
                p = [(a, b, .02) for a, b in pts]; k.G.append((tuple(p), [((a-u)/s+.5, (b-v)/t+.5) for a, b in pts], r.choice(rooms('shop', 'cafe', 'lobby')), (1.1, 1., .86), (s, t), (0, 0))); [k.rod(p[z], p[(z+1) % 4], .03, o.get('trim', 'gold'), 4) for z in range(4)]
            else:
                c = (*cl(u, v), .09+.03*r.random()); q = [(*cl(a, b), .0) for a, b in pts]
                for z in range(4):
                    a, b = q[z], q[(z+1) % 4]
                    if np.linalg.norm(np.cross(np.subtract(b, a), np.subtract(c, a))) > 1e-3: k.smooth([a, b, c], [(0, 1, 2)], [a[:2], b[:2], c[:2]], [np.cross(np.subtract(b, a), np.subtract(c, a))/np.linalg.norm(np.cross(np.subtract(b, a), np.subtract(c, a)))]*3, P)
def pleat(k, v0, v1, o):
    """folded glass: every bay a shallow V, floors as thin plates; o: bay, bd, lean (folds change from floor to floor)"""
    F = floors(v0, v1, o.get('fh', 4.1)); n = max(2, int(round(k.L/o.get('bay', 2.6)))); X = np.linspace(0, k.L, n+1); bd = o.get('bd', .55); fr = o.get('frame', 'galv'); sp = o.get('sp', .55); P = o.get('sand', 'gdark'); k.face(0, v0, k.L, v1, -.05, 'fblack')
    for f, (p, q) in enumerate(zip(F, F[1:])):
        x = [0]; sh = .5 if not o.get('lean') else (.32 if f % 2 else .68); pts = [(0, .02)]
        for i in range(n): pts += [(X[i]+(X[i+1]-X[i])*sh, bd), (X[i+1], .02)]
        k.strip(pts, p+.09, p+sp, P)
        for i in range(0, len(pts)-1, 2): k.gstrip(pts[i:i+3], p+sp, q-.09, *k.lit(f, X[i//2]))
        k.slab([(u, w+.06) for u, w in pts], -.05, p-.09, p+.09, o.get('slabP', 'panelw'))
        for u, w in pts[(0 if f % 2 else 0):]: u = float(np.clip(u, .03, k.L-.03)); k.box(u-.025, p+.09, w-.03, u+.025, q-.09, w+.035, fr, 'wvV')
        for (a, b), (c, d) in zip(pts, pts[1:]): k.q((a, p+sp-.025, b+.03), (c, p+sp-.025, d+.03), (c, p+sp+.025, d+.03), (a, p+sp+.025, b+.03), fr)
def arcs(k, v0, v1, o):
    """curved balcony bands that swing left and right from floor to floor"""
    F = floors(v0, v1, o.get('fh', 3.7)); L = k.L; P = o['wall']; bd = o.get('bd', .8); fr = o.get('frame', 'fblack'); k.face(0, v0, L, v0+.02, 0, P)
    for f, (p, q) in enumerate(zip(F, F[1:])):
        s_ = o.get('same', f % 2); t = np.linspace(0, 1, 11); w = .06+bd*(np.sin(np.pi*t**(.55 if s_ else 1.8))**1.2); pts = [(float(x*L), float(y)) for x, y in zip(t, w)]; k.slab(pts, -.15, p-.1, p+.92, P, sm=True, under='fwhite')
        U = cells(.1, L-.1, 1.3); k.row(U, p+.92, q-.1, -.15, f, 4.5); [k.bar_v(u, p+.92, q-.1, -.15, .05, .08, fr) for u in U]; k.face(0, p+.92, .1, q-.1, -.15, P); k.face(L-.1, p+.92, L, q-.1, -.15, P); k.box(0, p+1.0, .02, L, p+1.04, .05, 'chrome', 'w')
    k.slab([(0, .1), (L, .1)], -.15, v1-.1, v1, P)
def milk(k, v0, v1, o):
    """back-lit white glass skin with open joints and point fixings, brightest just above each floor line; o: pw, ph, glow, shaft (u shares with a chequered window shaft)"""
    X, Y = cells(0, k.L, o.get('pw', 1.5)), floors(v0, v1, o.get('ph', 1.9)); g = o.get('glow', .5); P = o.get('skin', 'milk'); k.face(0, v0, k.L, v1, -.06, 'fgrey'); S = o.get('shaft', []); r = k.r; J = .012; w = .1; fl = floors(v0, v1, 3.9); fh = fl[1]-fl[0]
    lv = {j: r.choice([.3, .55, .9, 1., 1.2]) for j in range(len(fl))}; zone = {}; lum = lambda j, y: (.35+1.1*np.exp(-((y-v0) % fh)/fh*1.9))
    for i, (a, b) in enumerate(zip(X, X[1:])):
        sh = any(X[i] <= s*k.L < X[i+1] for s in S)
        for j, (c, e) in enumerate(zip(Y, Y[1:])):
            if sh and j % 2 == 0: k.panes([a+J, (a+b)/2, b-J], c+J, e-J, .02, *k.lit(j)); k.frame(a+J, b-J, c+J, e-J, .02, 'fblack', .05, .1, out=True); k.bar_v((a+b)/2, c+J, e-J, .02, .05, .08, 'fblack'); continue
            f = int(np.clip(np.searchsorted(fl, (c+e)/2)-1, 0, len(fl)-2)); z = zone.setdefault((f, i//3), r.choice([.55, .8, 1., 1., 1.15])); m = g*lv[f]*z*r.uniform(.94, 1.06); fade = 1.15-.35*((c-v0)/(v1-v0))
            k.grad((a+J, c+J, w), (b-J, c+J, w), (b-J, e-J, w), (a+J, e-J, w), P, m*lum(f, c+.01)*fade, m*lum(f, min(e, fl[f+1])-.02)*fade)
            for q in (((a+J, c+J, w-.03), (a+J, c+J, w), (a+J, e-J, w), (a+J, e-J, w-.03)), ((b-J, c+J, w), (b-J, c+J, w-.03), (b-J, e-J, w-.03), (b-J, e-J, w))): k.q(*q, P)
    for u in X[1:-1]:
        k.box(u-.02, v0, -.05, u+.02, v1, .04, 'fgrey', 'wvV')
        for p in Y[1:-1:1 if k.L < 20 else 2]: k.box(u-.06, p-.06, w, u+.06, p+.06, w+.035, 'chrome', 'w') if p < 25 else None
    for p in fl[1:-1]: k.box(0, p-.035, w-.02, k.L, p+.035, w+.05, 'galv', 'w')
def panel(k, v0, v1, o):
    """big plain wall of a department store: large panels with joints, window shafts, framed pictures, a gutter line of light"""
    P = o['wall']; S = o.get('shaft', [.33, .8]); X, Y = cells(0, k.L, o.get('pw', 2.2)), floors(v0, v1, o.get('ph', 1.6)); k.face(0, v0, k.L, v1, 0, 'fgrey'); J = .012; r = k.r; col = {i: any(X[i] <= s*k.L < X[i+1] for s in S) for i in range(len(X)-1)}
    ad = o.get('ads', []); bx = [(u*k.L, u*k.L+w, v, v+h) for u, w, v, h in ad]
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for j, (c, e) in enumerate(zip(Y, Y[1:])):
            if any(a > B[0]+.0 and b < B[1]-.0 and c > B[2] and e < B[3] for B in bx): continue
            if col[i]:
                if (j+i) % 2: k.panes([a+J, b-J], c+J, e-J, .015, *k.lit(j)); k.frame(a+J, b-J, c+J, e-J, .015, 'fblack', .05, .09, out=True)
                else: k.box(a+J, c+J, 0, b-J, e-J, .05, 'gdark', 'w')
                continue
            k.box(a+J, c+J, 0, b-J, e-J, .06 if (i//2+j//3) % 4 else .13, P if o.get('skin') or (i*7+j*5) % 9 else {'conc': 'board', 'panelg': 'panel'}.get(P, P), 'w' if not o.get('skin') else 'wW'); g_ = .3*(.78+.44*((i*7+j*5) % 9)/8); (o.get('skin') and k.grad(*[(u_, v_, .06 if (i//2+j//3) % 4 else .13) for u_, v_ in ((a+J, c+J), (b-J, c+J), (b-J, e-J), (a+J, e-J))], 'milk', g_*(1.25-j/len(Y)), g_*(1.25-(j+1)/len(Y))))
    for i_, u in enumerate(X[1:-1], 1):      # upright fins between the panels, broken where a picture hangs
        if col.get(i_) or col.get(i_-1) or (o.get('skin') and i_ % 4 == 2) or i_ % o.get('finstep', 1): continue
        y = [v0+.35]+[z for B in sorted((B for B in bx if B[0]-.45 < u < B[1]+.45), key=lambda B: B[2]) for z in (B[2]-.35, B[3]+.35)]+[v1-.25]
        for c, e in zip(y[::2], y[1::2]): (e-c > .6) and k.box(u-.045, c, .0, u+.045, e, .4, o.get('fin', 'fgrey'), 'w')
    if o.get('skin'):
        for u in X[2:-1:4]:
            if not any(B[0]-.3 < u < B[1]+.3 for B in bx): k.box(u-.035, v0+.4, .05, u+.035, v1-.4, .12, 'lamp', 'w', glow=2.2)
        for p in Y[3:-1:5]:
            x = [0]+[z for B in sorted(B for B in bx if B[2]-.4 < p < B[3]+.4) for z in (B[0]-.3, B[1]+.3)]+[k.L]
            for a, b in zip(x[::2], x[1::2]): k.box(a, p-.07, .05, b, p+.07, .3, 'fgrey', 'w')
    for a, b, c, e in bx: poster(k, a, b, c, e, .06, 1.8, 'fgrey', .15, kinds=('billboard', 'wide', 'poster', 'ad')); [k.box(u-.03, e+.02, .2, u+.03, e+.07, 1.0, 'fgrey', '') or k.box(u-.12, e+.0, .9, u+.12, e+.1, 1.05, 'fblack', 'v') or k.face_down(u-.1, u+.1, e-.004, .92, 1.03, 'lamp', 18.) for u in np.arange(a+1., b-.4, 2.2)]
def checker(k, v0, v1, o):
    """square glass panes, each leaning a little another way, some of them pearl or metal"""
    s = o.get('s', 1.3); X, Y = cells(0, k.L, s), floors(v0, v1, s); r = k.r; k.face(0, v0, k.L, v1, -.1, 'fblack'); G = o.get('mix', ['gdark', 'gblue', 'panelb', 'milk'])
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for j, (c, e) in enumerate(zip(Y, Y[1:])):
            t = r.normal(0, .035, 2); g = .012; p = [(a+g, c+g, .05-t[0]-t[1]), (b-g, c+g, .05+t[0]-t[1]), (b-g, e-g, .05+t[0]+t[1]), (a+g, e-g, .05-t[0]+t[1])]; x = r.random()
            if x < o.get('win', .3): rm, ti = k.lit(j//3); k.G.append((tuple(p), [(0, 0), (1, 0), (1, 1), (0, 1)], rm, ti, (s, s), (0, 0)))
            else: k.q(*p, G[r.integers(len(G))] if x < .85 else 'gdark', .3 if x > .8 else 0)
            for q0, q1 in ((p[0], p[1]), (p[1], p[2]), (p[2], p[3]), (p[3], p[0])): k.q((*q0[:2], q0[2]-.05), (*q1[:2], q1[2]-.05), q1, q0, 'fgrey')
def chevron(k, v0, v1, o):
    """dark panels with a lit relief of zigzag bars"""
    P = o['wall']; L = k.L; s = o.get('s', 1.15); m = .7; n = max(3, int((L-2*m)/s)); s = (L-2*m)/n; X, Y = cells(0, L, 1.25), floors(v0, v1, 2.4); k.face(0, v0, L, v1, 0, P); [k.box(u-.01, v0, 0, u+.01, v1, .012, 'fblack', 'wv') for u in X[1:-1]]; [k.box(0, p-.01, 0, L, p+.01, .012, 'fblack', 'w') for p in Y[1:-1]]
    q = lambda a, b: k.q((a[0], a[1]-.24, .09), (b[0], b[1]-.24, .09), (b[0], b[1]+.24, .09), (a[0], a[1]+.24, .09), o.get('trim', 'milk'), .9); q2 = lambda a, b: (k.q((a[0], a[1]+.24, .09), (b[0], b[1]+.24, .09), (b[0], b[1]+.24, 0), (a[0], a[1]+.24, 0), 'fgrey'), k.q((a[0], a[1]-.24, 0), (b[0], b[1]-.24, 0), (b[0], b[1]-.24, .09), (a[0], a[1]-.24, .09), 'fgrey'))
    for r_, v in enumerate(np.arange(v0+1.5, v1-2.2, s*1.15)):
        for i in range(n):
            if (i+r_*2) % 5 == 4: continue
            up = i % 2 == 0; a, b = (m+i*s, v+(0 if up else s*.5)), (m+(i+1)*s, v+(s*.5 if up else 0)); q(a, b); q2(a, b)
def shed(k, v0, v1, o):
    """low plain building by the railway: a few windows, door, pipes, vents, one lamp"""
    P = o['wall']; F = floors(v0, v1, 3.4); ops = []; r = k.r
    for f, (p, q) in enumerate(zip(F, F[1:])):
        for a, b in zip(*(lambda X: (X[:-1], X[1:]))(cells(0, k.L, 3.4))):
            if r.random() < .6 and q-p > 2.4: w = min(1.6, (b-a)*.6); ops.append(((a+b)/2-w/2, (a+b)/2+w/2, p+1., p+2.1, f))
    k.wall(0, k.L, v0, v1, 0, ops, P); [k.win(a, b, c, e, .12, 0, P, 'galv', nm=1, fl=f) for a, b, c, e, f in ops]; [vent(k, r.uniform(.5, k.L-.5), r.uniform(v0+.4, v1-.4)) for _ in range(int(k.L/5))]; [pipe(k, u, 0, v1) for u in np.arange(.4, k.L, 7.)]
def vault(k, v0, v1, o):
    """brick arches under the railway with small bars in them; takes the whole height from the ground"""
    P = o['wall']; n = max(1, int(round(k.L/5.4))); X = np.linspace(0, k.L, n+1); hw = min(5.2, k.H-1.6); ops = [(X[i]+.55, X[i+1]-.55, 0, hw) for i in range(n)]; k.wall(0, k.L, k.lo, k.H-.7, 0, ops, P); T = o.get('trim', 'grey')
    for i, (a, b, c, e) in enumerate(ops):
        r_ = min((b-a)/2, hw-1.6); k.reveal(a, b, 0, hw, 0, .5, P, 'bt'); archhead(k, a, b, hw, 0, .5, P, T, 14); x = -.5; k.q((a, 0, 0), (b, 0, 0), (b, 0, x), (a, 0, x), 'pave'); k.box(a, 0, x, b, .5, x+.05, 'wood', 'w'); U = cells(a, b, 1.1); R = (k.r.choice(rooms('cafe')), (1.1, .95, .8)); op = (a, b, 0, hw); d0 = U[1]; k.frame(a, b, .5, hw, x, 'fbrown', .06, .09); k.bar_h(2.5, a, b, x, .08, .1, 'fbrown'); [k.bar_v(u, 0, hw, x, .05, .09, 'fbrown') for u in U[1:-1]]
        [pane(k, p, q, .5, hw, x+.004, R, op) for p, q in zip(U, U[1:])]; awning(k, a+.1, b-.1, 2.95, 1., k.r.choice(['awred', 'awnavy', 'awblack']), .4, .25); fascia(k, (a+b)/2-1.2, (a+b)/2+1.2, 3.1, 3.65, -.45, .1, 3.2, 'wood'); k.light((a+b)/2, 2.2, .6, WARM, 45, .4)
        for u in np.linspace(a+.3, b-.3, 5): k.rod((u, 2.52, .95), (u, 2.45, .95), .012, 'fblack', 4); k.cyl(u, .95, .09, 2.2, 2.45, 'awred' if i % 2 else 'awcream', 8, glow=6.)
    for u in X: u = np.clip(u, .28, k.L-.28); k.box(u-.28, k.lo, 0, u+.28, hw-.6, .07, T, 'w')
    k.mould(0, k.L, [(0, k.H-1.3), (.12, k.H-1.2), (.12, k.H-1.0), (.25, k.H-.9), (.25, k.H-.7), (0, k.H-.7)], T); k.face(0, k.H-.7, k.L, k.H, 0, 'concd'); rail(k, 0, k.L, k.H, -.05, 'galv', 1.1, step=.35)
def proj(st, o):
    """how far a style sticks out"""
    return dict(pleat=o.get('bd', .55)+.1, louvre=o.get('bd', .24)+.02, fins=o.get('fd', .3)+.06, arcs=o.get('bd', .8)+.1, bands=o.get('po', .12)+.04, tower=o.get('pd', .25)+.02, screen=.42, milk=.16, panel=.14, baywin=o.get('bd', .55)+.1, curtain=max(.1, o.get('slab', 0)+.0), grid=max(.06, o.get('rd', .14) if o.get('ribs') else 0)).get(st, .06)
STYLES = dict(grid=grid, curtain=curtain, fins=fins, bands=bands, pencil=pencil, prewar=prewar, baywin=baywin, bronze=bronze, screen=screen, louvre=louvre, punched=punched, tower=tower, raw=raw, scales=scales, pleat=pleat, arcs=arcs, milk=milk, panel=panel, checker=checker, chevron=chevron, shed=shed, vault=vault)
