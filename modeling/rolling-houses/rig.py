"""Bones of the crew: where they are, which points they move, and how a pose is solved.
Millimetres, +X the figure's right, +Y forward, +Z up. Every bone lies straight in the rest pose, so a rotation of zero is the pose as modelled."""
import numpy as np
from lib import rot
def smooth(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
class Rig: pass
def make(kind):
    r = Rig(); r.kind = kind; bean = kind == 'Mame'; r.arm_max, r.leg_max = 1.5, 1.42
    if bean: sh, el, wr, hip, kn, an = (258, 40, 700), (303, 45, 605), (310, 80, 485), (118, 20, 270), (118, 31, 185), (118, 20, 100); body = [('Hips', 'Root', (0, 0, 300)), ('Belly', 'Hips', (0, 0, 440)), ('Chest', 'Hips', (0, 0, 470)), ('Head', 'Chest', (0, 0, 880))]; r.eye = 'Chest'; eyes = (100, 192, 783); r.sole = (-82, 134); hold, top = (0, 495, 528), (0, 60, 1100)
    else: sh, el, wr, hip, kn, an = (140, 10, 665), (202, 15, 575), (218, 55, 460), (82, 0, 335), (82, 12, 226), (82, 0, 120); body = [('Hips', 'Root', (0, 0, 385)), ('Belly', 'Hips', (0, 0, 465)), ('Chest', 'Hips', (0, 0, 500)), ('Head', 'Chest', (0, 0, 740))]; r.eye = 'Head'; eyes = (93, 195, 901); r.sole = (-68, 132); hold, top = (0, 425, 470), (0, 0, 1260)
    B = [('Root', None, (0, 0, 0))]+body
    for s, k in ((1, 'R'), (-1, 'L')):
        m = lambda p: (s*p[0], p[1], p[2]); B += [('Eye_'+k, r.eye, m(eyes)), ('Shine_'+k, r.eye, m(eyes)), ('UpperArm_'+k, 'Chest', m(sh)), ('LowerArm_'+k, 'UpperArm_'+k, m(el)), ('Hand_'+k, 'LowerArm_'+k, m(wr)), ('UpperLeg_'+k, 'Hips', m(hip)), ('LowerLeg_'+k, 'UpperLeg_'+k, m(kn)), ('Foot_'+k, 'LowerLeg_'+k, m(an))]
        if not bean: B += [('Wing_'+k, 'Chest', m((62, -118, 700))), ('Antenna_'+k, 'Head', m((80, 65, 1185)))]
    if not bean: B += [('Tail', 'Hips', (0, -95, 480)), ('Light_Tail', 'Tail', (0, -260, 330)), ('Bag', 'Hips', (-170, 30, 470))]
    B += [('Hold', 'Chest', hold), ('Head_Top', 'Head', top)]
    r.names = [b[0] for b in B]; r.ix = {n: i for i, n in enumerate(r.names)}; r.par = [None if b[1] is None else r.ix[b[1]] for b in B]; r.at = np.array([b[2] for b in B], float); return r
RIGS = {k: make(k) for k in ('Mame', 'Hotaru')}
def rig_of(name): return RIGS[name.split('_')[0]]
def weights(r, p):
    """share of every bone in every point of one piece: (points, bones)"""
    V = p['m'].V; x, y, z = V.T; n = p['node']; W = np.zeros((len(V), len(r.names))); w = lambda b: r.ix[b]; c = (V.min(0)+V.max(0))/2; at = r.at
    def limb(a, b, d, e1, e2):
        L = [at[w(k+n[-2:])] for k in (a, b, d)]; u = np.clip((V-L[0])@(L[1]-L[0])/((L[1]-L[0])@(L[1]-L[0])), 0, 1); q = L[2]-L[1]; v = np.clip((V-L[1])@q/(q@q), 0, 1.2); s = np.where(v > 0, 1+v, u)
        lo = smooth(1-e1, 1+e1, s); ha = smooth(2-e2, 2.02, s); W[:, w(a+n[-2:])] = 1-lo; W[:, w(b+n[-2:])] = lo*(1-ha); W[:, w(d+n[-2:])] = lo*ha
    if n.startswith('Arm_'):
        if p['look'] not in ('white', 'brass'): limb('UpperArm', 'LowerArm', 'Hand', .5, .3)
        else: W[:, w('Hand'+n[-2:])] = 1
    elif n.startswith('Leg_'):
        if p['look'] not in ('indigo', 'cedar', 'ink'): limb('UpperLeg', 'LowerLeg', 'Foot', .55, .5)
        else: W[:, w('Foot'+n[-2:])] = 1
    elif n.startswith('Wing_'): W[:, w(n)] = 1
    elif r.kind == 'Mame':
        eye = c[1] > 150 and 730 < c[2] < 830 and 70 < abs(c[0]) < 130 and np.ptp(x) < 60
        if eye: W[:, w(('Shine_' if p['look'] == 'white' else 'Eye_')+('R' if c[0] > 0 else 'L'))] = 1
        else:
            up = smooth(330, 610, z); b = .8*np.sin(np.pi*np.clip((z-250)/420, 0, 1))**2; hd = smooth(880, 1010, z); hd = np.maximum(hd, .0) if c[2] < 960 or np.ptp(z) > 400 else np.maximum(hd, .85)
            W[:, w('Belly')] = b; W[:, w('Hips')] = (1-b)*(1-up); W[:, w('Chest')] = (1-b)*up*(1-hd); W[:, w('Head')] = (1-b)*up*hd
    else:
        L = p['look']
        if L == 'eye' and np.ptp(z) > 60 or L == 'white': W[:, w(('Shine_' if L == 'white' else 'Eye_')+('R' if c[0] > 0 else 'L'))] = 1
        elif L == 'glowG' or (c[1] < -140 and c[2] < 460): W[:, w('Tail')] = 1
        elif V[:, 2].max() > 1250: k = 'Antenna_R' if c[0] > 0 else 'Antenna_L'; a = smooth(1178, 1235, z); W[:, w(k)] = a; W[:, w('Head')] = 1-a
        elif c[2] > 745 or np.ptp(x) > 420: W[:, w('Head')] = 1
        elif L == 'red' and np.ptp(x) > 200: W[:, w('Head')] = .5; W[:, w('Chest')] = .5
        elif L == 'red': W[:, w('Chest')] = 1
        elif c[0] < -150: W[:, w('Bag')] = 1
        else:
            up = smooth(390, 610, z); b = .7*np.sin(np.pi*np.clip((z-300)/330, 0, 1))**2; g = np.zeros(len(V)) if L != 'canvas' else smooth(-110, -165, x)*smooth(560, 470, z)
            W[:, w('Belly')] = b*(1-g); W[:, w('Hips')] = (1-b)*(1-up)*(1-g); W[:, w('Chest')] = (1-b)*up*(1-g); W[:, w('Bag')] = g
    assert np.allclose(W.sum(1), 1), (n, p['look'], W.sum(1).min()); return W
# ---------- poses
class Pose:
    """what a movement sets. Angles in degrees. arm: (forward, out, turn, elbow) or a dict: at (place of the hand), turn, bend (elbow out, elbow forward); foot: x and y from rest, lift, pitch (toes up +), turn (toes out +)"""
    def __init__(s):
        s.hips = np.zeros(3); s.hips_r = np.zeros(3); s.chest = np.zeros(3); s.chest_r = np.zeros(3); s.head_r = np.zeros(3); s.belly = np.ones(3); s.blink = 0.; s.foot = {'R': np.zeros(5), 'L': np.zeros(5)}; s.arm = {'R': (4, 0, 0, 8), 'L': (4, 0, 0, 8)}; s.hand = {'R': np.zeros(3), 'L': np.zeros(3)}; s.shoulder = {'R': np.zeros(3), 'L': np.zeros(3)}; s.hold = None; s.hold_r = np.zeros(3); s.wing = {'R': np.zeros(3), 'L': np.zeros(3)}; s.tail = np.zeros(3); s.ant = {'R': np.zeros(3), 'L': np.zeros(3)}; s.bag = np.zeros(3)
def arc(a, b):
    """shortest turn from a to b"""
    a = a/np.linalg.norm(a); b = b/np.linalg.norm(b); v = np.cross(a, b); k = a@b; X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+X+X@X/max(1+k, 1e-6)
def hang_arm(d): return arc(np.array([0, 1., 0]), d)@rot(90, 0, 0)       # an arm hanging down, turned toward d; safe everywhere but straight back
def hang_leg(d): d = d/np.linalg.norm(d); x = np.array([1, 0, 0])-d[0]*d; x /= np.linalg.norm(x); return np.stack([x, np.cross(-d, x), -d], 1)     # knees bend round the figure's own left-right axis
def two(A, T, e0, w0, bend, hang, base, most):
    """two-part limb from A to T. e0, w0: rest vectors of its parts; bend: where the joint goes on a hanging limb; base: turn of the body part it hangs on. Returns both turns, the middle, the end, the stretch and how far the end falls short"""
    a, b = np.linalg.norm(e0), np.linalg.norm(w0); D = base.T@(T-A); d = np.linalg.norm(D); k = min(max(1., d/((a+b)*.998)), most); a_, b_ = a*k, b*k; g = max(min(d, (a_+b_)*.999), abs(a_-b_)*1.02+1); u = D/d
    p = np.array([bend[0], bend[1], 0.]); p /= np.linalg.norm(p); x = (a_*a_-b_*b_+g*g)/(2*g); y = np.sqrt(max(a_*a_-x*x, 0)); m = np.array([0, 0, -x])+p*y; G, G0 = hang(u), hang(e0+w0); B = base@G
    return B@arc(G0.T@e0, m)@G0.T, B@arc(G0.T@w0, np.array([0, 0, -g])-m)@G0.T, A+B@m, A+base@u*g, k, np.linalg.norm(T-A-base@u*g)
def solve(r, p, note=None):
    """world turn, place and scale of every bone"""
    n = len(r.names); R = np.tile(np.eye(3), (n, 1, 1)); P = r.at.copy(); S = np.ones((n, 3)); ix = r.ix; at = r.at; O = lambda b, q: at[ix[b]]-at[ix[q]]
    def put(b, turn=np.eye(3), move=0): i = ix[b]; j = r.par[i]; R[i] = R[j]@turn; P[i] = P[j]+R[j]@(at[i]-at[j]+move)
    put('Hips', rot(*p.hips_r), p.hips); put('Belly'); S[ix['Belly']] = p.belly; put('Chest', rot(*p.chest_r), p.chest); P[ix['Belly']] = (P[ix['Hips']]*.45+P[ix['Chest']]*.55)+R[ix['Hips']]@np.array([0, 0, O('Belly', 'Hips')[2]-.55*O('Chest', 'Hips')[2]]); put('Head', rot(*p.head_r))
    for k, s in (('R', 1), ('L', -1)):
        put('Eye_'+k); put('Shine_'+k); S[ix['Eye_'+k]] = (1+.12*p.blink, 1, 1-.88*p.blink); S[ix['Shine_'+k]] = np.full(3, max(1-1.4*p.blink, .02)); m = np.array([s, 1, 1.])
        put('UpperArm_'+k, move=p.shoulder[k]*m); i, j, l = (ix[q+k] for q in ('UpperArm_', 'LowerArm_', 'Hand_')); C = R[ix['Chest']]; q = p.arm[k]
        if isinstance(q, dict):
            b = q.get('bend', (1, -.7)); R[i], R[j], P[j], P[l], f, miss = two(P[i], np.asarray(q['at'], float), at[j]-at[i], at[l]-at[j], (s*b[0], b[1]), hang_arm, C, r.arm_max); R[l] = q['turn'] if 'turn' in q else R[j]
            if note is not None: note.append(('arm', k, f, miss))
        else: R[i] = C@rot(q[0], -s*q[1], s*q[2]); P[j] = P[i]+R[i]@(at[j]-at[i]); R[j] = R[i]@rot(q[3], 0, 0); P[l] = P[j]+R[j]@(at[l]-at[j]); R[l] = R[j]
        R[l] = R[l]@rot(*(p.hand[k]*[1, s, s]))
        put('UpperLeg_'+k); i, j, l = (ix[q+k] for q in ('UpperLeg_', 'LowerLeg_', 'Foot_')); x, y, z, pit, yaw = p.foot[k]; Q = rot(0, 0, -s*yaw)@rot(pit, 0, 0); a = at[l]; v = np.array([0, r.sole[0] if pit > 0 else r.sole[1], -a[2]]); g = np.array([a[0]+s*x, a[1]+y, z]); T = g+rot(0, 0, -s*yaw)@(v+[0, 0, a[2]])-Q@v
        R[i], R[j], P[j], P[l], f, miss = two(P[i], T, at[j]-at[i], at[l]-at[j], (s*.2, 1.), hang_leg, R[ix['Hips']], r.leg_max); R[l] = Q
        if note is not None: note.append(('leg', k, f, miss))
        if r.kind == 'Hotaru': put('Wing_'+k, rot(*(p.wing[k]*[1, s, s]))); put('Antenna_'+k, rot(*(p.ant[k]*[1, s, s])))
    if r.kind == 'Hotaru': put('Tail', rot(*p.tail)); put('Light_Tail'); put('Bag', rot(*p.bag))
    put('Head_Top'); put('Hold')
    if p.hold is not None: P[ix['Hold']] = p.hold; R[ix['Hold']] = rot(*p.hold_r)
    return R, P, S
def local(r, R, P, S):
    """turn, place and scale of every bone in its parent. Only bones without children are scaled"""
    r_, p_ = R.copy(), P.copy()
    for i, j in enumerate(r.par):
        if j is not None: r_[i] = R[j].T@R[i]; p_[i] = R[j].T@(P[i]-P[j])
    return r_, p_, S
def part(r, p):
    """the part of the body a piece swings with. Parts are baked apart, or the shadow of an arm would stay on the body when the arm is raised"""
    n = r.names[int(weights(r, p).sum(0).argmax())]; k = n[:-2]
    return 'Eye'+n[-2:] if k in ('Eye', 'Shine') else 'Arm'+n[-2:] if k in ('UpperArm', 'LowerArm', 'Hand') else 'Leg'+n[-2:] if k in ('UpperLeg', 'LowerLeg', 'Foot') else n if k == 'Wing' or n == 'Bag' else 'Body'
def skin(r, R, P, S, V, W):
    """points of the skin in a pose"""
    q = np.einsum('bij,nbj->nbi', R, (V[:, None]-r.at)*S)+P; return np.einsum('nb,nbi->ni', W, q)
