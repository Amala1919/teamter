"""Waterfall in the cut above the bridge at s 15,031: the terrain itself drops 45 m there, so the water follows the ground. Falling water = many narrow white strands over wet rock; pool, stream under the bridge, boulders"""
from iro import *
WHITE = dict(tint=(.95, .97, .98), glow=5.); PALE = dict(tint=(.62, .7, .75), glow=1.5); WET = dict(tint=(.86, .86, .82))
g = lambda p: float(ground([p[:2]])[0])
def resample(P, st): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = div(0, l[-1], st); return np.c_[np.interp(t, l, P[:, 0]), np.interp(t, l, P[:, 1])]
def bed():
    """line of the stream, high to low, always falling"""
    sd = [(15040, 100), (15045, 90), (15047, 82), (15046, 76), (15047, 70), (15049, 65), (15050, 60), (15052, 55.5), (15057, 50), (15061, 44), (15060, 38), (15054, 32), (15049, 25), (15040, 17.5), (15031, 11), (15027, 0), (15023, -10), (15016, -19), (15006, -26), (14994, -33)]
    P = resample(np.array([W(s, d, 0)[:2] for s, d in sd]), 1.6); P[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4; z = np.array([g(p) for p in P]); z = np.minimum.accumulate(z); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return P, z, t
def strands(m, P, z, t, i0, i1, n, w, r, lift=.75, mid=0., step=.5):
    """n threads of water between the stations i0 and i1; w = half width at the top and at the foot, mid = middle beside the line, step = how far the water springs from the rock"""
    q = np.c_[-t[:, 1], t[:, 0]]; fall = np.maximum(np.gradient(z)/-1.6, 0); tt = P[min(len(P)-1, int(round(i1)))]-P[int(round(i0))]; tt = tt/np.linalg.norm(tt)
    for k in range(n):
        a = float(i0) if k % 3 else r.uniform(i0, i0+(i1-i0)*.5); b = i1-r.uniform(0, .3); nn = max(3, int(np.ceil((b-a)*1.2))); I = np.linspace(a, b, nn+1); f = (I-i0)/max(1, i1-i0); o0 = r.uniform(-1, 1); wd = r.uniform(.035, .13); c = mid+o0*(w[0]+(w[1]-w[0])*f**.8)+np.cumsum(r.normal(0, .05, nn+1)); u = np.linspace(0, 1, nn+1); off = lift+r.uniform(0, .3)+step*np.sin(np.pi*(.15+.75*u)); half = wd*(.75+.5*u)*np.where((u == 0) | (u == 1), .2, 1); tn = WHITE if k % 5 < 3 else PALE; V = []
        for j, x in enumerate(I): at = lambda Y: np.array([np.interp(x, np.arange(len(Y)), v) for v in np.atleast_2d(Y.T)]); p_, q_, t_ = at(P), at(q), at(t); fl = at(fall)[0]; e = A(t_[0]*fl, t_[1]*fl, 1.); e /= np.linalg.norm(e); base = A(*(p_+q_*c[j]), at(z)[0])+e*off[j]; V.append((base+A(*q_, 0)*half[j], base-A(*q_, 0)*half[j], A(*tt, .9)/1.345))
        for (l0, r0, n0), (l1, r1, n1) in zip(V, V[1:]): p = [r0, l0, l1, r1]; N_ = np.cross(p[1]-p[0], p[2]-p[0]); s_ = 1 if N_ @ n0 > 0 else -1; m.quad('solid', p[::s_], 'plaster', nrm=[n0, n0, n1, n1][::s_], **tn)
def veil(m, P, z, t, i0, i1, w, r, mid=0., lift=.55, step=.4):
    """closed sheet of water below the threads, uneven borders"""
    q = np.c_[-t[:, 1], t[:, 0]]; fall = np.maximum(np.gradient(z)/-1.6, 0); tt = P[min(len(P)-1, int(round(i1)))]-P[int(round(i0))]; tt = tt/np.linalg.norm(tt); n = max(3, int((i1-i0)*1.2)); rows = []
    for j in range(n+1):
        u = j/n; x = i0+(i1-i0)*u; at = lambda Y: np.array([np.interp(x, np.arange(len(Y)), v) for v in np.atleast_2d(Y.T)]); fl = at(fall)[0]; t_, q_ = at(t), at(q); e = A(t_[0]*fl, t_[1]*fl, 1.); e /= np.linalg.norm(e); h = (w[0]+(w[1]-w[0])*u**.8)*1.02; O = [mid+h*(o+(r.uniform(-.16, .16) if abs(o) == 1 else 0)) for o in (-1, -.3, .35, 1)]; rows.append(([A(*(at(P)+q_*o), at(z)[0])+e*(lift+step*np.sin(np.pi*(.15+.75*u))+r.uniform(-.06, .06)) for o in O], A(*tt, .9)/1.345))
    for (a, na), (b, nb) in zip(rows, rows[1:]):
        for k in range(3): p = [a[k], b[k], b[k+1], a[k+1]]; s_ = 1 if np.cross(p[1]-p[0], p[2]-p[0]) @ na > 0 else -1; m.quad('solid', p[::s_], 'plaster', nrm=[na, nb, nb, na][::s_], tint=(.62, .7, .75) if k == 1 else (.95, .97, .98), glow=1.5 if k == 1 else 3.)
def foam(m, p, n, w, r):
    for k in range(n): v = p+A(r.uniform(-w, w), r.uniform(-w, w), r.uniform(0, .25)); s_ = r.uniform(.12, .5); m.quad('solid', [v+s_*A(np.cos(b)*r.uniform(.6, 1.2), np.sin(b)*r.uniform(.6, 1.2), 0) for b in (0, 1.6, 3.1, 4.7)], 'stone_light', nrm=(0, 0, 1), **WHITE)
def wetbed(m, P, z, t, i0, i1, w):
    """dark wet rock below the water, its sides run into the ground"""
    q = np.c_[-t[:, 1], t[:, 0]]; R_ = np.random.default_rng(4); fall = np.maximum(np.gradient(z)/-1.6, 0); rows = []; O = np.array([-1., -.75, -.35, .1, .5, .8, 1.])
    for i in range(i0, i1+1): e = A(*(t[i]*fall[i]), 1.); e /= np.linalg.norm(e); f = (i-i0)/(i1-i0); W_ = w[0]+(w[1]-w[0])*f; Wl, Wr = W_*R_.uniform(.65, 1.35, 2); rows.append([A(*(P[i]+q[i]*o*(Wl if o < 0 else Wr)), z[i])+e*(([-1.3, .35, .5, .4, .5, .35, -1.3][j])+R_.uniform(-.3, .3)*(j not in (0, 6))) for j, o in enumerate(O)])
    for a, b in zip(rows, rows[1:]):
        for j in range(6): p = [a[j], b[j], b[j+1], a[j+1]]; N_ = np.cross(p[1]-p[0], p[2]-p[0]); m.quad('solid', p if N_[2]+N_[:2] @ t[i0] > 0 else p[::-1], 'rock', **WET)
def boulder(m, p, r, R_, k):
    u = np.array([(np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)) for b, n in ((-.35, 7), (.45, 7), (1.05, 5)) for a in np.arange(n)*2*np.pi/n+b*2]+[(0, 0, 1)]); from scipy.spatial import ConvexHull
    v = u*A(r*R_.uniform(.8, 1.35), r*R_.uniform(.75, 1.1), r*R_.uniform(.55, .85))*R_.uniform(.85, 1.12, (len(u), 1)); a = R_.uniform(0, 6.3); v[:, :2] = v[:, :2] @ A([np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]); h = ConvexHull(v)
    for f, e in zip(h.simplices, h.equations):
        if e[2] < -.85: continue
        w = v[f]; w = w if np.cross(w[1]-w[0], w[2]-w[0]) @ e[:3] > 0 else w[::-1]; n = [x/np.linalg.norm(x)*.6+e[:3]*.4 for x in w]; ax = np.argmax(abs(e[:3])); m.add('solid', w+p, [(0, 1, 2)], np.delete(w, ax, 1), 'moss_rock', nrm=[x/np.linalg.norm(x) for x in n], **k)
def main():
    m = Mesh(); r = np.random.default_rng(15); P, z, t = bed(); d = np.array([C.sd(p[None])[1][0] for p in P]); at = lambda v: int(np.argmin(abs(d-v)+(np.arange(len(d)) > len(d)*.5)*(v > 20)*50)); top, foot = at(84), at(55); print('fall', z[top].round(1), z[foot].round(1), 'stations', top, foot, len(P))
    wetbed(m, P, z, t, top-1, foot, (2.6, 4.6)); L_ = [top, top+3, top+8, top+11, top+16, foot]; q = np.c_[-t[:, 1], t[:, 0]]
    for i, (a, b, o, w) in enumerate(zip(L_, L_[1:], (0, .12, -.15, .15, 0), ((.55, .85), (.75, 1.25), (1.1, 1.5), (1.3, 1.9), (1.7, 2.6)))):   # five falls one below the other, each on its own ledge
        veil(m, P, z, t, a, b+.3, w, r, mid=o); strands(m, P, z, t, a, b+.35, [9, 13, 11, 16, 18][i], w, r, mid=o); i in (1, 3) and strands(m, P, z, t, a+1, b, 4, (.2, .3), r, mid=o+(1.9 if i == 1 else -2.4)); foam(m, A(*(P[b]+q[b]*o), z[b]+1.), 5, w[1], r)
        for e in (-1, 1): s_ = r.uniform(.7, 1.3); p = P[b]+q[b]*(o+e*(w[1]+s_*.8)); boulder(m, A(*p, g(p)+.35), s_, r, WET)
    q = np.c_[-t[:, 1], t[:, 0]]; c = P[foot+2]; lv = z[foot]+.35; ring = [(*(c+4.4*r.uniform(.8, 1.15)*A(np.cos(a), np.sin(a))), lv) for a in np.arange(12)*np.pi/6]; m.add('solid', ring+[(*c, lv)], [(12, i, (i+1) % 12) for i in range(12)], np.array(ring+[(*c, lv)])[:, :2], 'water', nrm=(0, 0, 1))
    for a in np.arange(26): v = P[foot]+q[foot]*r.uniform(-3.4, 3.4)+t[foot]*r.uniform(-.4, 2.2); s_ = r.uniform(.15, .55); m.quad('solid', [(*(v+s_*A(np.cos(b), np.sin(b))*r.uniform(.6, 1.2)), lv+.02+.004*(a % 7)) for b in (0, 1.6, 3.1, 4.7)], 'stone_light', nrm=(0, 0, 1), **WHITE)
    I = np.arange(foot+3, len(P)); lw = np.minimum.accumulate(np.minimum(z[I]+.3, lv-.05))                       # stream
    for a, b, h0, h1 in zip(I, I[1:], lw, lw[1:]):
        w0, w1 = [1.25+.35*np.sin(x*.9)+.5*(x > foot+22) for x in (a, b)]; u = A(t[a][0]*(h0-h1), t[a][1]*(h0-h1), 1.6); u /= np.linalg.norm(u); sp = h0-h1 > .5; m.quad('solid', [(*(P[a]-q[a]*w0), h0), (*(P[b]-q[b]*w1), h1), (*(P[b]+q[b]*w1), h1), (*(P[a]+q[a]*w0), h0)], 'rock' if sp else 'water', nrm=u.tolist(), **(WET if sp else {}))
    st = np.flatnonzero(-np.diff(lw) > .5); gr = np.split(st, np.flatnonzero(np.diff(st) > 1)+1) if len(st) else []
    for k in gr: a, b = I[k[0]], min(len(P)-2, I[k[-1]]+1); [boulder(m, A(*(P[i]+q[i]*o), g(P[i]+q[i]*o)+.3), s_, r, dict(tint=(1, 1, 1)) if o > 0 else WET) for i, o, s_ in ((a-1, 1.1, .8), (a-1, -1.2, .95), (a, 1.7, .7), ((a+b)//2, -1.9, .9), ((a+b)//2+1, 1.8, 1.), (b, -1.9, .8), (b, 1.9, .65))]; veil(m, P, z, t, a-.6, b+.2, (.55, 1.3), r, lift=.42, step=.12); strands(m, P, z, t, a, b+.4, 9, (.9, 1.3), r, lift=.5, step=.12); foam(m, A(*P[b], z[b]+.45), 6, 1.2, r)
    print('cascades', len(gr))
    for i, w in [(foot, 4.6), (foot, -4.8), (foot-2, 5.), (foot-3, -4.8), (foot+2, 5.), (foot+3, -4.9), (foot+4, 3.6)]+[(int(k), r.choice([-1, 1])*r.uniform(1.5, 3.2)) for k in np.arange(foot+5, len(P)-1, 1)]: p = P[i]+q[i]*w+t[i]*r.uniform(-.7, .7); s_ = r.uniform(.35, 1.) if i > foot+4 else r.uniform(.9, 1.7); boulder(m, A(*p, g(p)+s_*.12), s_, r, dict(tint=(1, 1, 1)) if r.random() < .6 else WET)
    for i in np.arange(foot+1, len(P)-2, 2): p = P[i]+q[i]*r.choice([-1, 1])*r.uniform(2., 3.6); tuft(m, (*p, g(p)-.05), ['fern_brown', 'kumazasa', 'bush_red', 'susuki_b'][i % 4], r.uniform(.6, 1.2), n=2)
    out('falls', m); pg = []
    for a, b in zip(range(top-2, len(P)-3, 3), range(top+1, len(P), 3)): w = 4.6 if a < foot+3 else 2.4; pg.append([(P[a]-q[a]*w).round(2).tolist(), (P[b]-q[b]*w).round(2).tolist(), (P[b]+q[b]*w).round(2).tolist(), (P[a]+q[a]*w).round(2).tolist()])
    pg.append([W(15022, 8.5, 0)[:2], W(15060, 8.5, 0)[:2], W(15064, 58, 0)[:2], W(15034, 58, 0)[:2]]); json.dump(pg, open(DIR+'/.keep_falls', 'w'))
main() if __name__ == '__main__' else None
