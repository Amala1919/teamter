"""The movements of the crew, 60 pictures a second. Every one stays in place: the game moves the figure.
CLIPS: name -> (seconds, loops, function(rig, pose, time))"""
import numpy as np
from lib import rot
from rig import Pose, RIGS, solve, smooth
FPS = 60; A = np.array; RUNG = 330.; REACH = 290.      # rungs of every ladder; from the middle of the figure to the rungs or the pole
c = lambda u: np.cos(2*np.pi*u); s = lambda u: np.sin(2*np.pi*u); mix = lambda a, b, k: a+(b-a)*k
SIDE = (('R', 1), ('L', -1)); mame = lambda r: r.kind == 'Mame'
def keys(t, *K):
    """value between keys (time, value), easing in and out of each"""
    T = [k[0] for k in K]; V = [np.asarray(k[1], float) for k in K]; i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, len(T)-2)); u = np.clip((t-T[i])/(T[i+1]-T[i]), 0, 1); return mix(V[i], V[i+1], u*u*(3-2*u))
bump = lambda t, a, b: float(np.sin(np.pi*np.clip((t-a)/(b-a), 0, 1))**2)
def wings(r, p, t, fast): 
    for k, q in SIDE: p.wing[k] = A([0, 0, 0.])+(A([8*s(t*FLAP), 20+26*s(t*FLAP), 0]) if fast else A([0, 3+3*s(t), 0]))
FLAP = 10
# ---------- on the ground
def step(u, duty, a, lift, heel, toe, speed):
    """one foot. u 0..1 from touching down. a: half the way it travels on the ground. speed: that way per whole turn of u"""
    u = u % 1
    if u < duty: k = u/duty; return A([0, a-2*a*k, 0, heel*(1-smooth(0, .2, k))-toe*smooth(.5, 1, k)**1.4, 0])
    k = (u-duty)/(1-duty); m = -speed*(1-duty); h = A([2*k**3-3*k*k+1, k**3-2*k*k+k, -2*k**3+3*k*k, k**3-k*k]); return A([0, h@A([-a, m, a, m]), lift*np.sin(np.pi*k)**1.2, mix(-toe, heel, smooth(.12, .9, k)), 0])
def gait(r, p, u, T, v, duty, lift, heel, toe, dz, bob, sway, lean, waddle, twist):
    a = v*T*duty/2
    for k, o in (('R', 0), ('L', .5)): p.foot[k] = step(u+o, duty, a, lift, heel, toe, v*T)
    m = duty/2; run = duty < .5; p.hips[:] = (sway*c(u-m), 0, dz+(-1 if run else 1)*bob*c(2*(u-m))); p.hips_r[:] = (lean*.55, 0, twist*c(u)); p.chest_r[:] = (lean*.45, waddle*c(u-m), -1.7*twist*c(u)); p.head_r[:] = (-lean*.35+(2.5 if run else 1.5)*c(2*(u-m-.1)), -waddle*.6*c(u-m-.06), twist*.7*c(u))
    q = (-1 if run else 1)*c(2*(u-m-.03)); p.chest[2] = (10 if run else 5)*q; k = 1-(.05 if run else .025)*q; p.belly = A([k, k, 1.])
def swing(p, u, fore, back, out, elbow, extra):
    for k, o in (('R', .5), ('L', 0)): w = c(u+o); p.arm[k] = (mix(-back, fore, .5+.5*w), out, 0, elbow+extra*w)
def idle(r, p, t):
    b = s(t/2-.1); p.hips[2] = -3+1.5*b; p.hips[0] = 7*s(t/4); p.chest[2] = 4*b; p.belly = A([1-.012*b, 1-.012*b, 1]); p.chest_r[:] = (.8*b, 1.5*s(t/4), 0); p.head_r[:] = (1.5*s(t/2-.2), 1.5*s(t/4-.1), 0)
    look = keys(t, (0, 0), (1.35, 0), (1.6, 16), (2.35, 16), (2.6, -9), (3.2, -9), (3.5, 0), (4, 0)); p.head_r[2] += look*(1 if not mame(r) else .5); p.chest_r[2] = look*(.25 if not mame(r) else .55)
    for k, q in SIDE: p.arm[k] = (4+3*s(t/2-.2), -2-1.5*b, 0, 10+3*b)
    p.blink = max(bump(t, 1.38, 1.56), bump(t, 3.22, 3.4), bump(t, 3.46, 3.62)); wings(r, p, t, False)
def walk(r, p, t):
    T = .5; u = t/T; gait(r, p, u, T, 900 if mame(r) else 1000, .56, 42, 16, 34, -14, 11, 15, -5, 5 if mame(r) else 3, 7); swing(p, u, 34, 30, 4, 18, 8); wings(r, p, t, False)
def run(r, p, t):
    T = .3; u = t/T; gait(r, p, u, T, 3500, .3, 75, 14, 48, 6, 24, 8, -17, 4 if mame(r) else 2, 9); swing(p, u, 62, 52, 8, 72, 14); wings(r, p, u*.3, False)
# ---------- with something in both arms
def cradle(r, p, up=0., fwd=0., tilt=0.):
    """hands under what is carried in front"""
    h = r.at[r.ix['Hold']]+A([0, fwd, up]); p.hold = h; p.hold_r = A([tilt, 0, 0])
    for k, q in SIDE:
        p.shoulder[k] = A([-22, 70, -6]) if mame(r) else A([-4, 44, 0]); p.arm[k] = {'at': h+rot(tilt, 0, 0)@(A([q*160, -155, -46]) if mame(r) else A([q*140, -135, -44])), 'turn': rot(62, 0, q*18)}
def carry_idle(r, p, t):
    b = s(t/2-.1); p.hips[2] = -8+1.5*b; p.hips_r[0] = 1.5; p.chest_r[:] = (1.5+.8*b, 0, 0); p.chest[2] = 3*b; p.head_r[:] = (-2+s(t/2-.2), 0, 0); p.belly = A([1-.012*b, 1-.012*b, 1]); cradle(r, p, 4*b); p.blink = bump(t, 1.3, 1.48); wings(r, p, t, False)
def carry_walk(r, p, t):
    T = .5; u = t/T; v = 800 if mame(r) else 900; gait(r, p, u, T, v, .58, 36, 14, 30, -18, 11, 17, 2.5, 5 if mame(r) else 3, 5); cradle(r, p, 12*c(2*(u-.36)), 0, 2*c(2*(u-.4))); p.hold[0] = 9*c(u-.32); [p.arm[k]['at'].__iadd__([9*c(u-.32), 0, 0]) for k, _ in SIDE]; wings(r, p, t, False)
def carry_run(r, p, t):
    T = .3; u = t/T; gait(r, p, u, T, 2700, .34, 62, 12, 42, 0, 19, 8, -3, 3, 5); cradle(r, p, 4-20*c(2*(u-.24)), 0, 3*c(2*(u-.3))); wings(r, p, u*.3, False)
FLOOR = lambda r: A([0, 600 if mame(r) else 530, 0.])      # where the thing stands before it is lifted
GRAB, DROP = 24/60, 20/60
def bend(r, p, k, want):
    """k 0..1 how deep the figure bows; want: middle of the thing"""
    f = mame(r); p.hips[:] = (0, (-20 if f else -30)*k, (-90 if f else -150)*k); p.hips_r[0] = (-14 if f else -16)*k; p.chest_r[0] = (-12 if f else -13)*k; p.head_r[0] = (2 if f else 8)*k
    for q in 'RL': p.foot[q][4] = 6*k
def grip(r, h, k, q):
    """hand on the side of the thing, low down"""
    return h+(A([q*225, -130, 270]) if mame(r) else A([q*230, -95, 205]))
def pick(r, p, t, T=.8):
    k = keys(t, (0, 0), (.1, -.12), (.34, 1), (GRAB, 1), (.62, -.12), (T, 0)); bend(r, p, k, None); end = Pose(); carry_idle(r, end, 0); w = smooth(.5, T, t)
    for n in ('hips', 'hips_r', 'chest', 'chest_r', 'head_r', 'belly'): setattr(p, n, mix(getattr(p, n), getattr(end, n), w))
    H = end.hold; lift = keys(t, (0, 0), (GRAB, 0), (.64, 1.07), (T, 1)); y = keys(t, (0, 0), (GRAB+.03, 0), (.64, 1), (T, 1)); f = FLOOR(r); p.hold = A([0, mix(f[1], H[1], y)+30*bump(t, GRAB, .6), mix(0, H[2], lift)]); p.hold_r = A([7*bump(t, .42, .7), 0, 0])
    rest = Pose(); idle(r, rest, 0); R, P, _ = solve(r, rest); under = smooth(.46, .62, t); a = smooth(.05, .32, t)
    for k_, q in SIDE:
        g = mix(grip(r, p.hold, 0, q), end.arm[k_]['at']-H+p.hold, under); Rp, Pp, _ = solve(r, p); h0 = Pp[r.ix['Hand_'+k_]]; p.arm[k_] = {'at': mix(h0, g, a)+A([q*60, 30, 40])*np.sin(np.pi*a), 'turn': rot(62*a, 0, q*18*a)}; p.shoulder[k_] = mix(np.zeros(3), end.shoulder[k_]*(1.25 if t < .5 else 1), a)
    p.blink = bump(t, .06, .2); wings(r, p, t, False)
def put_down(r, p, t, T=.65):
    k = keys(t, (0, 0), (DROP-.03, 1), (DROP+.05, 1), (.56, -.06), (T, 0)); bend(r, p, k, None); beg = Pose(); carry_idle(r, beg, 0); end = Pose(); idle(r, end, 0); w = 1-smooth(0, .22, t); z = smooth(.42, T, t)
    for n in ('hips', 'hips_r', 'chest', 'chest_r', 'head_r', 'belly'): setattr(p, n, mix(mix(getattr(p, n), getattr(beg, n), w), getattr(end, n), z))
    H = beg.hold; f = FLOOR(r); d = keys(t, (0, 1), (.07, 1.04), (DROP, 0), (T, 0)); y = keys(t, (0, 1), (.16, 0), (T, 0)); p.hold = A([0, mix(f[1], H[1], y), H[2]*d]); under = 1-smooth(.05, .22, t); a = 1-smooth(DROP+.02, .58, t)
    for k_, q in SIDE:
        p.arm[k_] = end.arm[k_]; g = mix(grip(r, p.hold, 0, q), beg.arm[k_]['at']-H+p.hold, under); Rp, Pp, _ = solve(r, p); h0 = Pp[r.ix['Hand_'+k_]]; p.arm[k_] = {'at': mix(h0, g, a)+A([q*70, 0, 50])*np.sin(np.pi*a), 'turn': rot(62*a, 0, q*18*a)}; p.shoulder[k_] = mix(np.zeros(3), beg.shoulder[k_]*(1.25 if t > .15 else 1), a)
    p.blink = bump(t, .4, .55); wings(r, p, t, False)
# ---------- ladder and pole
def lean(r, p, extra=0.):
    if mame(r): p.hips[:] = (0, 26, 6); p.hips_r[0] = 7+extra; p.chest_r[0] = 6
    else: p.hips[:] = (0, 66, 8); p.hips_r[0] = 9+extra; p.chest_r[0] = 5; p.head_r[0] = 10
SOLE0 = 140.       # height of the right sole when it takes its rung, at the start of the movement
def climb(r, p, t, T=.6, one=False):
    """two rungs in one turn. The rungs come down at an even speed; hands and feet stay on theirs"""
    u = t/T; V = 2*RUNG; lean(r, p); duty = .24
    p.hips[2] += 13*s(2*u-.05); p.hips[0] = 14*c(u-.15); p.hips_r[1] = 4*c(u-.15); p.chest_r[1] = -3*c(u-.15); p.chest_r[2] = 7*c(u-.15); p.head_r[2] = -5*c(u-.15); p.chest[2] = 7*s(2*u+.1); k = 1-.03*s(2*u+.1); p.belly = A([k, k, 1])
    for k, o in (('R', 0), ('L', .5)):
        w = (u+o) % 1; y = REACH-r.at[r.ix['Foot_R']][1]-(95 if mame(r) else 70); z0, z1 = SOLE0, SOLE0-V*duty
        if w < duty: p.foot[k] = A([-12, y, z0-V*w, 0, 4])
        else: g = (w-duty)/(1-duty); h = A([2*g**3-3*g*g+1, g**3-2*g*g+g, -2*g**3+3*g*g, g**3-g*g]); m = -V*(1-duty); p.foot[k] = A([-12, y-62*np.sin(np.pi*g), h@A([z1, m*.2, z0, m*.3]), -26*np.sin(np.pi*g), 4])
    x = 175 if mame(r) else 150; top = SOLE0-32
    def hand(k, q, w, on, first):
        """w 0..1 since taking the rung, on: share of the time it holds it, first: height of the rung then"""
        if w < on: return A([q*x, REACH-16, first-per*V*w])
        g = (w-on)/(1-on); last = first-per*V*on; m = -V*per*(1-on); h = A([2*g**3-3*g*g+1, g**3-2*g*g+g, -2*g**3+3*g*g, g**3-g*g]); return A([q*(x+34*np.sin(np.pi*g)), REACH-16-70*np.sin(np.pi*g), h@A([last, m*.5, first, m*.3])])
    if one: per = .5; start = .42; n = 2; first = top+n*RUNG-V*(start-.5+0); w = ((u-start) % .5)/.5; k, q = SIDE[0] if mame(r) else SIDE[1]; hands = {k: hand(k, q, w, .7, first)}
    else: per = 1.; start = .40; first = top+3*RUNG-V*start; hands = {k: hand(k, q, (u-start+o) % 1, .52, first) for (k, q), o in zip(SIDE, (0, .5))}
    for k, q in SIDE:
        if k in hands: p.shoulder[k] = A([-14, 66, 4]) if mame(r) else A([0, 26, 6]); p.arm[k] = {'at': hands[k], 'turn': rot(96, 0, 0)}
    if one: under_arm(r, p, 8*s(2*u-.12))
    wings(r, p, t, not one)
def under_arm(r, p, up=0.):
    """the thing sits on the hip, held from below: on the left for a bean, on the right for a firefly, whose bag hangs on the left"""
    f = mame(r); k, q = SIDE[1] if f else SIDE[0]; p.hold = A([q*505., 0, 500+up]) if f else A([q*415., 5, 468+up]); p.shoulder[k] = A([10, 0, -10]) if f else A([0, 0, -6]); p.arm[k] = {'at': p.hold+(A([-q*72, 0, -46]) if f else A([-q*85, 0, -46])), 'turn': rot(0, 0, 0)}; p.chest_r[1] -= q*6; p.hips_r[1] -= q*2; p.hips[0] -= q*(34 if f else 20)
def carry_climb(r, p, t): climb(r, p, t, .8, True)
def slide(r, p, t, one=False):
    lean(r, p, 3); w = s(t/.6); p.hips_r[2] = 3*w; p.chest_r[1] = 1.5*w; p.head_r[0] = -10 if not mame(r) else -4; p.hips[2] += 2*s(2*t/.6)
    for k, q in SIDE:
        p.foot[k] = A([(-58 if mame(r) else -28)+0*q, (105 if mame(r) else 130), (62 if mame(r) else 40)+(38 if q > 0 else 0)+2*w, 10, -16]); p.shoulder[k] = A([-20, 66, 4]) if mame(r) else A([-6, 30, 6]); p.arm[k] = {'at': A([q*34, REACH-34, (835 if q > 0 else 715) if mame(r) else (830 if q > 0 else 700)]), 'turn': rot(96, 0, 0)}
    if one: under_arm(r, p, 2*w)
    wings(r, p, t, not one)
def carry_slide(r, p, t): slide(r, p, t, True)
# ---------- at a post
def use(r, p, t, T=.6):
    """a push with both hands: coal door, oven, stamp. The push lands at 0.27 s"""
    k = keys(t, (0, 0), (.13, -.45), (.27, 1), (.35, .9), (T, 0)); f = mame(r); idle(r, p, 0); p.hips[:] += (0, 45*k, -34*abs(k)); p.hips_r[0] = -13*k; p.chest_r[0] = -12*k; p.head_r[0] = 8*k; q_ = keys(t, (0, 0), (.13, .2), (.27, 1), (.36, .3), (T, 0)); p.belly = A([1+.05*q_, 1+.05*q_, 1]); p.chest[2] = -14*q_
    for k_, q in SIDE:
        R, P, _ = solve(r, p); h0 = P[r.ix['Hand_'+k_]]; a = keys(t, (0, 0), (.13, .75), (.35, 1), (T, 0)); g = A([q*(120 if f else 95), keys(t, (0, 200), (.13, 215), (.27, 400), (.35, 395), (T, 200)), keys(t, (0, 600), (.13, 640), (.27, 560), (.35, 560), (T, 560))]); p.arm[k_] = {'at': mix(h0, g, a), 'turn': rot(80*a, 0, 0)}; p.shoulder[k_] = (A([-16, 62, 0]) if f else A([0, 30, 0]))*a
    p.blink = bump(t, .2, .38); wings(r, p, t, False)
HELM = {'Mame': (320, 1050, 520, -50, 22), 'Hotaru': (280, 950, 430, -55, 18)}      # figure to wheel, height of its middle, its radius, where the hands are (below level), how far it turns
def steer(r, p, t):
    u = t/2; w = s(u); f = mame(r); y, z, d, a0, a1 = HELM[r.kind]; p.hips[:] = (18*w, 10, -9+2*c(2*u)); p.hips_r[:] = (-2, 0, -3*w); p.chest_r[:] = (-3, 4*w, -3*w); p.head_r[:] = (4, 4*s(u-.06), -6*s(u+.08))
    for k, q in SIDE: g = np.radians((a0 if q > 0 else 180-a0)+a1*w); p.shoulder[k] = A([-6, 62, 0]) if f else A([4, 40, 0]); p.arm[k] = {'at': A([d*np.cos(g), y-14, z+d*np.sin(g)]), 'turn': rot(84, 0, 0)}
    p.blink = bump(t, .9, 1.08); wings(r, p, t, False)
def cheer(r, p, t, T=1.2):
    f = mame(r); hop = [np.clip((t-a)/.3, 0, 1) for a in (.18, .58)]; z = sum(4*h*(1-h) for h in hop)*(120 if f else 150); down = max(bump(t, .02, .22), bump(t, .44, .62), bump(t, .84, 1.06)*.8); idle(r, p, 0); p.hips[2] += z-46*down; p.chest[2] = 16*(z > 5)*min(z/60, 1)-14*down; k = 1+.07*down-.03*min(z/60, 1); p.belly = A([k, k, 1]); up = keys(t, (0, 0), (.1, -.12), (.26, 1), (.9, 1), (T, 0)); w = s((t-.18)/.4); p.chest_r[:] = (5*up, 6*w*up, 0); p.head_r[0] = 7*up; p.hips_r[0] = -8*down
    for k_, q in SIDE:
        kick = min(z/60, 1); p.foot[k_] = A([0, -10*kick, z+18*kick, -24*kick, 8*kick]); R, P, _ = solve(r, p); h0 = P[r.ix['Hand_'+k_]]; a = float(np.clip(up, -.12, 1)); top = R[r.ix['Chest']]@(A([q*(390 if f else 300), 60, 955 if f else 960])-r.at[r.ix['Chest']])+P[r.ix['Chest']]; p.arm[k_] = {'at': mix(h0, top+A([0, 0, 26*s((t-.1)/.2)*a]), a)+A([q*70, 60, 0])*np.sin(np.pi*np.clip(a, 0, 1)), 'turn': rot(0, -q*150*max(a, 0), 0)}
    p.blink = float(smooth(.16, .26, t)*(1-smooth(.92, 1.05, t))); wings(r, p, t, .15 < t < .95)
CLIPS = {'Idle': (4., True, idle), 'Walk': (.5, True, walk), 'Run': (.3, True, run), 'PickUp': (.8, False, pick), 'PutDown': (.65, False, put_down), 'Carry_Idle': (2., True, carry_idle), 'Carry_Walk': (.5, True, carry_walk), 'Carry_Run': (.3, True, carry_run),
         'Climb': (.6, True, climb), 'Carry_Climb': (.8, True, carry_climb), 'Slide': (.6, True, slide), 'Carry_Slide': (.6, True, carry_slide), 'Use': (.6, False, use), 'Steer': (2., True, steer), 'Cheer': (1.2, False, cheer)}
SPEED = {'Walk': {'Mame': .9, 'Hotaru': 1.}, 'Run': {'Mame': 3.5, 'Hotaru': 3.5}, 'Carry_Walk': {'Mame': .8, 'Hotaru': .9}, 'Carry_Run': {'Mame': 2.7, 'Hotaru': 2.7}, 'Climb': {'Mame': 1.1, 'Hotaru': 1.1}, 'Carry_Climb': {'Mame': .825, 'Hotaru': .825}}
def follow(x, dt, hz, damp, loop):
    """something soft that hangs behind x"""
    w = 2*np.pi*hz; y, v = x[0].astype(float).copy(), 0*x[0]; out = np.zeros_like(x, float); m = 8
    for turn in range(9 if loop else 1):
        for i, q in enumerate(x[:-1] if loop else x):
            nxt = x[i+1] if i+1 < len(x) else q
            out[i] = y
            for j in range(m): g = mix(q, nxt, j/m); v = v+(w*w*(g-y)-2*damp*w*v)*dt/m; y = y+v*dt/m
    if loop: out[-1] = out[0]
    return out
def clip(r, name, note=None):
    """the whole movement: list of (turns, places, scales) in the figure's space, one for every picture"""
    T, loop, f = CLIPS[name]; n = round(T*FPS); P = []
    for i in range(n+1): p = Pose(); f(r, p, 0. if loop and i == n else i/FPS); P.append(p)
    if not mame(r):       # feelers, tail and bag lag behind the body
        X = A([(*solve(r, p)[1][r.ix['Head']], *solve(r, p)[1][r.ix['Hips']]) for p in P]); lead = A([[p.hips_r[0]+p.chest_r[0]+p.head_r[0], p.hips_r[1]+p.chest_r[1]+p.head_r[1]] for p in P]); dt = 1/FPS
        a = follow(X[:, :3], dt, 4.2, .28, loop)-X[:, :3]; al = follow(lead, dt, 4.2, .3, loop)-lead; b = follow(X[:, 3:], dt, 3.2, .3, loop)-X[:, 3:]; base = CLIPS['Idle'][2]
        lim = lambda v, m: m*np.tanh(v/m)
        for i, p in enumerate(P):
            for k, q in SIDE: p.ant[k] = A([lim(-.22*a[i, 1]+.16*a[i, 2]+.9*al[i, 0], 32), lim(q*(.22*a[i, 0]+.9*al[i, 1])-.12*a[i, 2], 26), 0])
            p.tail = A([lim(-.2*b[i, 2]-.1*b[i, 1], 24)+6*np.sin(2*np.pi*i/n)*(name in ('Idle', 'Carry_Idle')), 0, lim(.25*b[i, 0], 14)]); p.bag = A([lim(-.3*b[i, 1]+.12*b[i, 2]-.6*p.hips_r[0], 30), lim(.25*b[i, 0]-.8*p.hips_r[1]-.12*abs(b[i, 2]), 22), 0])
    return [solve(r, p, note[i] if note is not None else None) for i, p in enumerate(P)] if note is None else [solve(r, p, note) for p in P]
