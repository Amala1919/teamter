"""The people of the two houses: bean bakers and firefly postmen. Origin between the feet, facing +Y, arms and legs on their own pivots."""
from lib import *
import things as T
class Skin:
    """an egg with a bent back: point and outward direction at azimuth a (0 = front, + toward +X) and height v (-1..1)"""
    def __init__(s, rx, ry, rz, z0, bend=0, top=1., low=1.): s.p = (rx, ry, rz, z0, bend, top, low)
    def at(s, a, v, off=0.):
        rx, ry, rz, z0, b, tp, lw = s.p; a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); q = np.sqrt(np.clip(1-v*v, 0, 1)); k = np.where(v > 0, 1+(tp-1)*v, 1-(lw-1)*v); return np.stack([(rx+off)*q*k*np.sin(a), (ry+off)*q*k*np.cos(a)+b*v*v, z0+(rz+off)*v], -1)
    def nrm(s, a, v): e = 1e-3; p = s.at(a, v); n = np.cross(s.at(a+e, v)-p, s.at(a, v+e)-p); n /= np.linalg.norm(n); return n if n@(p-np.array([0, 0, s.p[3]])) > 0 else -n
    def mesh(s, n=24, k=14, off=0., a0=-np.pi, a1=np.pi, v0=-1., v1=1.):
        n = max(8, round(n*SEG[0])); k = max(6, round(k*SEG[0])); full = a1-a0 > 6.28; a = np.linspace(a0, a1, n+1); t = np.linspace(np.arcsin(v0), np.arcsin(v1), k); A_, V_ = np.meshgrid(a, np.sin(t)); m = weld(grid(s.at(A_, V_, off), ang=80), .5)[0]; m = Mesh(m.V, m.F); c = m.c()-np.array([0, 0, s.p[3]]); return m if np.einsum('ij,ij->i', m.fn(), c).mean() > 0 else m.flip()
    def dot(s, h, a, v, rx, rz, look, t=14, off=0.): p, n = s.at(a, v, off), s.nrm(a, v); h.add(turn(ball(t, rx, rz, 12, 7), n), look, p)
def limb(p, r, n=12, k=10):
    """an arm or a leg in one piece, its upper end rounded about the joint, so that it stays whole when it swings out of the body"""
    P = curve(np.asarray(p, float), k); R = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(r)), r); d = P[1]-P[0]; d = d/np.linalg.norm(d); a = np.radians([82, 58, 30]); m = facing(tube(np.r_[P[0]-np.outer(np.sin(a), d)*r[0], P], np.r_[np.cos(a)*r[0], R], n)); m = weld(m, .05)[0]; return Mesh(m.V, m.F)
def cap_ends(h, look, pts, r): [h.add(ball(q, n=10, k=7), look, p) for p, q in zip(pts, r)]
def bean(look, hat, name):
    h = House(name); S = Skin(270, 215, 420, 640, 95, .92, 1.05); h.add(S.mesh(28, 18), look, grain=2)
    S.dot(h, np.pi, .12, 38, 105, 'white', 16); S.dot(h, np.pi, .12, 14, 80, 'eye', 24)      # the scar every bean has
    for s in (-1, 1): S.dot(h, s*.42, .34, 27, 44, 'eye', 16); S.dot(h, s*.40, .385, 9, 11, 'white', 30); S.dot(h, s*.78, .17, 42, 27, 'cheek', 10)
    a = np.linspace(-.17, .17, 9); h.add(pipe(S.at(a, .135+.9*a*a*1.6, 4), 8, 6), 'eye')
    # apron
    b = 'indigo' if hat != 'cap' else 'red'; ap = S.mesh(18, 9, 16, -1.15, 1.15, -.78, -.12); h.add(ap, b); h.add(S.mesh(18, 9, 11, -1.15, 1.15, -.78, -.12).flip(), b); a = np.linspace(-.78, -.12, 10); [h.add(pipe(S.at(k*1.15+0*a, a, 14), 7, 5), 'cream') for k in (-1, 1)]; h.add(pipe(S.at(np.linspace(-1.15, 1.15, 16), -.78, 14), 7, 5), 'cream'); a = np.linspace(-np.pi, np.pi, 33); h.add(pipe(S.at(a, -.12+0*a, 20), 15, 6), 'cream'); S.dot(h, 0, -.42, 74, 56, 'cream', 12, 18); [S.dot(h, x, -.31, 9, 20, 'cream', 12, 18) for x in (-.11, 0, .11)]
    if hat == 'band':
        P = S.at(a, .62+.06*np.cos(a), 14); h.add(pipe(P, 30, 8), 'white'); h.add(pipe(S.at(a, .62+.06*np.cos(a), 36), 9, 5), 'red'); p = S.at(.55, .67, 40); [h.add(ball(24, 60, 24, 8, 6), 'white', p+[0, 0, 20], rx=k) for k in (35, -40)]
    if hat == 'cloth':
        m = S.mesh(26, 9, 20, v0=.52, v1=1.); h.add(m, 'white'); h.add(pipe(S.at(a, .52+0*a, 22), 17, 6), 'indigo'); p = S.at(np.pi, .5, 40); [h.add(ball(50, 26, 78, 8, 6), 'white', p+[k*52, -14, -50], ry=k*28) for k in (-1, 1)]
    if hat == 'cap':
        with h.at((0, 80, 985), rx=-7): h.add(cyl(205, 70, 14, 22), 'red', (0, 0, 10)); h.add(facing(lathe([(0, 0), (215, 0), (250, 70), (190, 130), (0, 145)], 22, ang=60)), 'red', (0, 0, 40)); h.add(torus(208, 14, 22, 6), 'brass', (0, 0, 32)); h.add(ball(150, 110, 16, 16, 6), 'ink', (0, 165, -18)); T.star(h, 0, 0, 0, 1) if 0 else h.add(turn(cyl(38, 14, 4, 10, axis=0), [0, 1, 0]), 'brass', (0, 218, 78))
    for s, k in ((1, 'R'), (-1, 'L')):
        q = np.array([s*258, 40, 700.]); h.pivot('Arm_'+k, q)
        with h.at(node='Arm_'+k): pts = [q+[-s*30, 0, 0], q+[s*45, 5, -95], q+[s*52, 40, -215]]; h.add(limb(pts, [46, 42, 44]), look); h.add(ball(62, 58, 62, 12, 8), 'white', pts[2]+np.array([0, 8, -18])); h.add(ball(24, n=8, k=6), 'white', pts[2]+np.array([-s*36, 44, -2]))
        q = np.array([s*118, 20, 270.]); h.pivot('Leg_'+k, q)
        with h.at(node='Leg_'+k): h.add(limb([q, q+[0, 0, -85], q+[0, 0, -185]], [62, 55, 50]), look); h.add(facing(lathe([(0, 0), (70, 0), (78, 40), (66, 110), (58, 130), (0, 130)], 12, ang=60)), 'indigo', q+[0, 4, -262]); h.add(ball(66, 92, 48, 12, 7), 'indigo', q+[0, 38, -226]); h.add(box(128, 215, 26, 8), 'cedar', q+[0, 26, -257])
    h.spot('Hold', (0, 330, 470)); h.spot('Head', (0, 90, 1060)); return h
def firefly(look, name, trim='plum'):
    h = House(name); S = Skin(222, 205, 205, 905, 0); B = Skin(158, 135, 245, 545, 0, .8, 1.12)
    h.add(B.mesh(20, 11), look, grain=2); h.add(S.mesh(26, 15), look, grain=2); m = S.mesh(18, 11, 7, -1.02, 1.02, -.72, .55); h.add(m, 'flyL'); a = np.linspace(-.72, .55, 12); [h.add(pipe(S.at(k*1.02+0*a, a, 3), 7, 6), look) for k in (-1, 1)]; [h.add(pipe(S.at(np.linspace(-1.02, 1.02, 16), k, 3), 7, 6), look) for k in (-.72, .55)]
    for s in (-1, 1): S.dot(h, s*.42, -.02, 31, 47, 'eye', 15, 6); S.dot(h, s*.40, .1, 10, 12, 'white', 28, 6); S.dot(h, s*.78, -.27, 36, 22, 'cheek', 9, 7)
    a = np.linspace(-.13, .13, 7); h.add(pipe(S.at(a, -.33+1.3*a*a, 10), 7, 6), 'eye')
    # glowing tail
    with h.at((0, -95, 470), rx=-38):
        h.add(ball(135, 150, 205, 16, 10), look, (0, -45, -60)); h.add(ball(142, 158, 160, 18, 10), 'glowG', (0, -58, -150)); [h.add(torus(139-i*13, 11, 18, 5), look, (0, -56, -150-i*62)) for i in (0, 1)]
    h.spot('Light_Tail', (0, -260, 330))
    # postman's cap, collar and bag
    with h.at((0, -8, 1050), rx=5): h.add(facing(lathe([(0, -10), (196, -20), (205, 40), (236, 95), (180, 135), (0, 146)], 24, ang=55)), trim); h.add(torus(201, 15, 24, 6), 'brass', (0, 0, 8)); h.add(ball(158, 118, 15, 16, 6), 'ink', (0, 165, -26)); star5(h, (0, 214, 58))
    for s in (-1, 1): h.add(pipe([(s*70, 60, 1180), (s*125, 95, 1300), (s*205, 150, 1330)], 13, 6, 9), look); h.add(ball(30, n=8, k=6), 'gold', (s*205, 150, 1330))
    h.add(torus(112, 30, 20, 7), 'red', (0, 6, 735)); [h.add(ball(34, 18, 80, 8, 6), 'red', (x, 118, 670), ry=y) for x, y in ((-28, 14), (30, -18))]
    P = [(140, 60, 735), (40, 150, 600), (-150, 105, 420), (-165, -40, 440), (-20, -150, 600), (130, -90, 735), (140, 60, 735)]; h.add(pipe(P, 15, 6, 28), 'canvas'); h.add(box(110, 270, 210, 34), 'canvas', (-228, 40, 375), rz=6); h.add(box(122, 276, 95, 20), 'plum', (-229, 40, 440), rz=6); h.add(box(14, 40, 40, 6), 'brass', (-292, 40, 392)); h.add(box(60, 210, 120, 0), 'paperW', (-215, 40, 500), rz=6, rx=5)
    for s, k in ((1, 'R'), (-1, 'L')):
        q = np.array([s*140, 10, 665.]); h.pivot('Arm_'+k, q)
        with h.at(node='Arm_'+k): pts = [q+[-s*20, 0, 0], q+[s*62, 5, -90], q+[s*78, 45, -205]]; h.add(limb(pts, [40, 36, 38]), look); h.add(ball(55, 52, 56, 12, 8), 'white', pts[2]+np.array([0, 8, -16])); h.add(ball(21, n=8, k=6), 'white', pts[2]+np.array([-s*30, 38, 0])); h.add(torus(40, 11, 12, 5), 'brass', pts[2]+np.array([0, -2, 34]))
        q = np.array([s*82, 0, 335.]); h.pivot('Leg_'+k, q)
        with h.at(node='Leg_'+k): h.add(limb([q, q+[0, 0, -109], q+[0, 0, -240]], [52, 45, 40]), look); h.add(facing(lathe([(0, 0), (64, 0), (70, 40), (58, 150), (62, 172), (0, 172)], 12, ang=60)), 'ink', q+[0, 2, -335]); h.add(ball(60, 94, 50, 12, 7), 'ink', q+[0, 38, -296])
        q = np.array([s*62, -118, 700.]); h.pivot('Wing_'+k, q)
        with h.at(q, ry=s*24, rx=24, node='Wing_'+k):
            t = np.linspace(0, 2*np.pi, 22, endpoint=False); g = Polygon(np.c_[95*np.cos(t)*(1+.15*np.sin(t)), -235+245*np.sin(t)]); m = board(g, 8); m = Mesh(m.V[:, [1, 0, 2]]*[1, 1, 1], m.F[:, ::-1], m.N[:, [1, 0, 2]]); h.add(m, 'wing'); h.add(pipe([(0, 0, 0), (0, -6, -250), (0, -4, -430)], 6, 5), look)
    h.spot('Hold', (0, 300, 440)); h.spot('Head', (0, 0, 1200)); return h
def star5(h, p): a = np.radians(90+np.arange(10)*36); q = np.where(np.arange(10) % 2, .45, 1)*46; h.add(turn(board(Polygon(np.c_[q*np.cos(a), q*np.sin(a)]), 14), [0, 1, 0]), 'brass', p)
def people(): fresh(); return [bean('bean', 'band', 'Mame_Azuki'), bean('beanG', 'cloth', 'Mame_Edamame'), bean('beanY', 'cap', 'Mame_Daizu'), firefly('fly', 'Hotaru_Yoi'), firefly('flyB', 'Hotaru_Ake', 'navy')]
def cargo():
    out = []
    for n, f in T.PROPS.items(): h = House(n); f(h); out.append(h)
    return out
def build():
    """everybody in a row, for the pictures"""
    A = House('Crew')
    for i, q in enumerate(people()):
        for p in q.P: A.P.append({**p, 'm': turned(p['m'], -55 if i < 9 else 0).shift((0, (2-i)*900, 0)), 'node': 'Body'})
    for i, q in enumerate(cargo()):
        for p in q.P: A.P.append({**p, 'm': p['m'].shift((-1500 if 1 else 0, (3.5-i)*800, 0)), 'node': 'Body'})
    return A
OPEN = {}
