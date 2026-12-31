"""Single leaves as small pictures: alpha, vein map, stalk map (q px square, stalk at the bottom centre) and the autumn palettes (linear)."""
import env
from leaves import _poly, _strokes, oval, stamp, twig, curve, Sheet, f4, np, nd, hexl, srgb, lin, Image, ImageDraw
def maple(q, r, deep=.50):
    """Japanese maple: seven pointed lobes"""
    c = (.5, .34); A = np.radians([-52, -14, 28, 90-22, 90, 90+22, 152, 194, 232]); A = np.radians([-48, -8, 34, 90, 146, 188, 228]); R = np.array([.22, .36, .50, .60, .50, .36, .22])*(1+r.normal(0, .05, 7)); P = []
    for k, (a, l) in enumerate(zip(A, R)):
        a = a+r.normal(0, .05); w = .20 if k in (2, 3, 4) else .24; d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); side = []
        for t in np.linspace(.42, 1, 12): saw = 1+.16*((t*9) % 1)*(t < .96); side.append((t, w*l*np.sin(np.pi*min((1.02-t)/.78, 1))**.9*saw*.62))
        P += [tuple(np.array(c)+d*l*t-n*s) for t, s in side]+[tuple(np.array(c)+d*l*t+n*s) for t, s in side[::-1]]
        if k < 6: a2 = (A[k]+A[k+1])/2; m = min(R[k], R[k+1])*(1-deep)*r.uniform(.85, 1.1); P.append((c[0]+m*np.cos(a2), c[1]+m*np.sin(a2)))
    P.append((c[0], c[1]-.05)); b = _poly(P, q); st = _strokes([([(c[0]+.05*np.sin(3*t), c[1]*(1-t)) for t in np.linspace(0, 1, 6)], .016, 1)], q)
    v = _strokes([([c, (c[0]+.94*l*np.cos(a), c[1]+.94*l*np.sin(a))], .010, 1) for a, l in zip(A, R)]+[([(c[0]+t*l*np.cos(a), c[1]+t*l*np.sin(a)), (c[0]+(t+.22)*l*np.cos(a+s*.32), c[1]+(t+.22)*l*np.sin(a+s*.32))], .005, .7) for a, l in zip(A, R) for t in (.45, .65) for s in (-1, 1)], q); return np.maximum(b, st), v, st*(1-b)
def oak(q, r):
    """Japanese oak: widest in the upper half, coarse teeth"""
    n = 11; t = np.linspace(0, 1, 160); y = .10+.87*t; w = r.uniform(.25, .30); prof = np.clip(np.sin(np.pi*t**1.35)**.8, 0, 1); teeth = 1-.20*np.abs(((t*n) % 1)-.62)/.62*(t > .10); P = [(.5+w*p*s, yy) for p, s, yy in zip(prof, teeth, y)]+[(.5-w*p*s, yy) for p, s, yy in zip(prof[::-1], teeth[::-1], y[::-1])]; b = _poly(P, q); st = _strokes([([(.5, 0), (.5, .13)], .02, 1)], q); L = [([(.5, .1), (.5, .96)], .014, 1)]
    for k in range(n): u = (k+.3)/n; yy = .10+.87*u; pw = np.interp(min(u+.10, 1), t, prof)*w; L += [([(.5, yy), (.5+s*pw*.95, yy+.10)], .007, .8) for s in (-1, 1)]
    return np.maximum(b, st), _strokes(L, q), st*(1-b)
P = lambda *h: np.array([hexl(x) for x in h])
def lib(q, seed=3):
    r = np.random.default_rng(seed); return dict(maple=[maple(q, r) for _ in range(9)], beech=[oval(q, r, r.uniform(.25, .30), .18, 0, 9, 0, r.uniform(-.03, .03)) for _ in range(6)], oak=[oak(q, r) for _ in range(6)], birch=[oval(q, r, r.uniform(.30, .36), .30, 14, 6, .08, r.uniform(-.02, .02)) for _ in range(6)], small=[oval(q, r, r.uniform(.24, .32), .10, 8, 5) for _ in range(5)])
PAL = dict(maple_red=P('#b0221a', '#c4301c', '#96181a', '#d2441f', '#a82a22', '#7e1518', '#c8501f'), maple_orange=P('#d8621c', '#e07c22', '#cc4c1c', '#e6982e', '#c86a24', '#b8441a', '#d99a34'), beech_gold=P('#c08a34', '#b0752a', '#cf9e42', '#9c6426', '#a87a34', '#d0a850', '#8e5a28'), oak_rust=P('#8a5228', '#9e5e2a', '#754422', '#a86c30', '#6a4020', '#94602e', '#b07c38'), birch_yellow=P('#dcb83a', '#e4c650', '#cfa430', '#e0b440', '#c49a34', '#b8a448'), larch_gold=P('#d0982c', '#c08426', '#daa93c', '#b47a2a', '#c99236'), bush_red=P('#8e1e1c', '#a62c20', '#74181c', '#b84424', '#5e1a1c'), bush_yellow=P('#c8a032', '#b88c2c', '#a89a38', '#d0b048', '#8c8a38'), dead=P('#6e4a2a', '#7e5630', '#5c3e26', '#8a6438', '#4e3624', '#927044', '#664830'))
