"""Yuwakashi-maru: a rolling steamed-bun shop in the shape of a kettle."""
from lib import *
import things as T
WAY = (-130, -800, 650, 470)      # opening around a ladder: room for a bean with a steamer at its left side (motioncheck.py measures it)
F = profile([(3900, 2450), (4330, 2850), (4700, 3600), (4900, 4700), (4880, 5700), (4680, 6900), (4280, 7900), (3700, 8600), (3420, 8900)]); TH = 130      # outer skin
Z1, Z2, Z3 = 3000, 5900, 8760; CAB = lambda z: np.full_like(np.asarray(z, float), 3300.); A = 70; LANE = 1700
WHEEL = ((3500, 'F'), (0, 'M'), (-3500, 'R')); TRACK, RAD = 3150, 1350
def wheel(h):
    """wooden disc wheel with a tyre; axle along x, outside toward +x"""
    h.add(facing(lathe([(1130, -330), (1290, -330), (1350, -250), (1350, 250), (1290, 330), (1130, 330), (1130, -330)], 40, axis=0, ang=40)), 'rubber')
    for a in np.arange(24)*15: B = rot(a, 0, 0); h.add(box(620, 150, 46, 10), 'rubber', B@[0, 0, 1352], rx=a, grain=0)
    h.add(facing(lathe([(0, 120), (1120, 120), (1120, -200), (0, -200)][::-1], 40, axis=0)), 'oak', grain=1); h.add(ring(1150, 110, 520, 30, 40, axis=0), 'copper')
    for i in range(-3, 4): w = np.sqrt(1080**2-(i*300)**2)*2; h.add(box(50, 285, w, 14), 'oak', (140, i*300, 0), grain=2)
    h.add(box(70, 1900, 230, 24), 'oakD', (180, 0, 0), rx=38); h.add(box(70, 1900, 230, 24), 'oakD', (170, 0, 0), rx=-52); h.add(cyl(330, 300, 40, 20, axis=0), 'iron', (210, 0, 0)); h.add(ball(190, 190, 190, 14, 8), 'brass', (360, 0, 0))
    rivets(h, [(365, 255*np.cos(a), 255*np.sin(a)) for a in np.arange(8)*np.pi/4], 30, 'brass')
def carriage(h):
    for s in (-1, 1):
        h.add(box(420, 9600, 480, 40), 'oakD', (s*2050, -100, 2080)); h.add(box(60, 9400, 150, 12), 'iron', (s*2275, -100, 2080)); rivets(h, [(s*2310, y, 2080) for y in np.arange(-4600, 4601, 575)], 42)
        for y, _ in WHEEL:      # springs and mudguards
            for i in range(4): w = 1500-i*330; p = np.linspace(-1, 1, 9); h.add(loft([[(s*2500+dx, y+w/2*t, 1720+i*48+230*t*t+dz) for dx, dz in ((-130, -20), (130, -20), (130, 20), (-130, 20))] for t in p]), 'iron')
            a = np.radians(np.linspace(28, 152, 15)); h.add(loft([[(s*TRACK+dx, y+(1560+dr)*np.cos(t), RAD+(1560+dr)*np.sin(t)) for dx, dr in ((-480, -40), (480, -40), (480, 25), (300, 60), (-300, 60), (-480, 25))] for t in a]), 'cream'); h.add(loft([[(s*(TRACK+480)+dx, y+(1560+dr)*np.cos(t), RAD+(1560+dr)*np.sin(t)) for dx, dr in ((-10, -70), (40, -70), (40, 60), (-10, 60))] for t in a]), 'copper')
    for y in (-4500, -1750, 1750, 4500): h.add(box(4100, 380, 420, 30), 'oak', (0, y, 2060))
    for y, n in WHEEL: h.add(cyl(130, 5300, 10, 14, axis=0), 'iron', (0, y, RAD)); h.add(box(700, 520, 520, 60), 'iron', (0, y, RAD+40))
    # bumpers, steps, a water tank slung underneath
    for f, y in ((1, 5150), (-1, -5150)):
        h.add(box(5200, 260, 380, 50), 'oak', (0, y, 1980)); h.add(box(5260, 60, 200, 14), 'iron', (0, y+f*140, 1980))
        for s in (-1, 1): h.add(cyl(230, 170, 30, 18, axis=1), 'red', (s*1500, y+f*220, 1980)); h.add(cyl(120, 260, 10, 12, axis=1), 'iron', (s*1500, y+f*130, 1980))
    h.add(cyl(560, 2500, 90, 24, axis=1), 'copper', (0, 0, 1500)); [h.add(ring(585, 40, 120, 8, 24, axis=1), 'iron', (0, y, 1500)) for y in (-800, 800)]
    for s in (-1, 1):       # head lamps
        with h.at((s*1950, 5250, 2520)): h.add(cyl(60, 330, 10, 8), 'iron', (0, 0, -170)); h.add(facing(lathe([(0, -200), (150, -190), (270, -60), (300, 130), (250, 130), (0, 60)], 20, axis=1)), 'brass', (0, 0, 150)); h.add(ball(235, 90, 235, 16, 8), 'glow', (0, 120, 150)); h.add(torus(290, 26, 20, 6, axis=1), 'brass', (0, 130, 150))
EMB = [moved(disc(620, 40).intersection(rect(-700, -120, 700, 700)).union(moved(rect(-560, -200, 560, -60).buffer(60), 0, 0)), 0, -160)]
def steam(x, s=1.): t = np.linspace(0, 1, 16); return shapely.geometry.LineString(np.c_[x+95*np.sin(t*2*np.pi)*s, 620+t*560]).buffer(52, cap_style='round')
def emblem(): return shapely.unary_union([shapely.affinity.scale(disc(640, 48), 1, .74, origin=(0, 0)).difference(rect(-800, -900, 800, -300)), steam(-300), steam(0), steam(300)])
def skin(h, a0, a1, ports=(), hole=None, mark=None, z0=2560, z1=8780):
    """outer and inner skin of a wedge, with round windows (angle, height, radius)"""
    zs = lambda a, b: np.linspace(a, b, max(2, round((b-a)/300)+1))
    for lo, hi, look in ((2450 if z0 < 2500 else z0, 3650, 'copperH'), (3650, 6480, 'enamel'), (6480, 6760, 'cream'), (6760, z1, 'enamel')):
        m = shell(F, a0, a1, lo, hi, zs=zs(lo, hi))
        for a, z, r in ports:
            if lo-r < z < hi+r and a0 < a < a1: m, _ = pierce(m, a, moved(disc(r, 28), 0, z))
        if hole and a0 < hole[0] < a1: m, _ = pierce(m, hole[0], hole[1])
        if mark and look == 'enamel' and lo < mark[1] < hi: m, q = pierce(m, mark[0], moved(emblem(), 0, mark[1], mark[2])); h.add(q, 'cream', grain=2); h.P[-1]['whole'] = True
        h.add(m, look, grain=2); h.P[-1]['whole'] = bool(mark) or look == 'cream'
    m = shell(F, a0, a1, z0 if a1-a0 < 120 else max(z0, 2700), z1, off=-TH, inward=True, da=7)
    for a, z, r in ports:
        if a0 < a < a1: m, _ = pierce(m, a, moved(disc(r, 28), 0, z))
    if hole and a0 < hole[0] < a1: m, _ = pierce(m, hole[0], hole[1])
    h.add(m, 'plaster', zone='int', grain=2)
    for lo, hi in ((Z1+20, Z1+960), (Z2+20, Z2+860)):       # boarding along the foot of each wall
        n = max(1, round((a1-a0)/5)); w = (a1-a0)/n
        for i in range(n):
            c0, c1 = a0+i*w+.12, a0+(i+1)*w-.12
            if hole and abs((c0+c1)/2-hole[0]) < 20 and lo < 4000: continue
            if any(abs((c0+c1)/2-p % 360) < 7.5 and lo-r < z < hi+r for p, z, r in ports): continue
            h.add(shell(F, c0, c1, lo, hi, off=-TH-26, inward=True, da=9, dz=500), 'pine', zone='int', grain=2)
        if not (hole and lo < 4000): h.add(torus(float(F(hi))-TH-24, 34, max(6, round((a1-a0)/6)), 6, a0+.5, a1-.5), 'oakD', (0, 0, hi), zone='int')
    for a, z, r in ports:
        if a0 < a < a1:
            sl = np.degrees(np.arctan((F(z+40)-F(z-40))/80)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); q = F(z)-TH/2
            with h.at((q*c, q*s, z), rz=a):
                with h.at(ry=sl): h.add(ring(r+95, 125, 300, 24, 28, axis=0), 'copper'); h.add(cyl(r, 26, 0, 24, axis=0), 'pane'); h.add(box(40, 2*r, 44, 8), 'copper'); h.add(box(40, 44, 2*r, 8), 'copper'); rivets(h, [(150, (r+48)*np.cos(t), (r+48)*np.sin(t)) for t in np.arange(12)*np.pi/6], 26)
def bands(h, a0, a1):
    for z, r, t in ((3650, 0, 62), (6480, 0, 34), (6760, 0, 34)): h.add(torus(float(F(z))+r, t, round(72*(a1-a0)/360)+2, 7, a0, a1), 'copper', (0, 0, z))
    a = np.radians(np.arange(a0+3, a1-2, 6.)); r = float(F(3480))+8; rivets(h, np.c_[r*np.cos(a), r*np.sin(a), 0*a+3480], 44)
def wall(h):
    PORT = [(105, 7250, 420), (-105, 7250, 420), (145, 7250, 420), (215, 7250, 420), (145, 4550, 380), (215, 4550, 380)]; shop = moved(rect(-1450, 3950, 1450, 5350).buffer(120), 0, 0)
    skin(h, A, 360-A, PORT, (180, shop), z0=2450, z1=8900)
    for a, s in ((A, -1), (-A, 1)): h.add(edge(F, a, 2560, 8780, TH, s), 'cream', grain=2)
    skin(h, -A, A, z0=2450, z1=2560) if 0 else h.add(shell(F, -A, A, 2450, 2560), 'copperH'); bands(h, A, 360-A); h.add(shell(F, -A, A, 8780, 8900), 'enamel')
    h.add(facing(lathe([(0, 2380), (3860, 2380), (3990, 2500), (3900, 2560), (0, 2560)], 64)), 'copper'); h.add(torus(3440, 90, 72, 8), 'copper', (0, 0, 8890)); a = np.arange(36)*np.pi/18; rivets(h, np.c_[3560*np.cos(a), 3560*np.sin(a), 0*a+8800], 40)
    for a in (A+1.5, -A-1.5):       # posts the doors hang on
        for z in (3300, 5700, 7900): r = float(F(z))+70; h.add(cyl(85, 420, 16, 12), 'iron', (r*np.cos(np.radians(a)), r*np.sin(np.radians(a)), z))
def doors(h):
    for n, s in (('Door_F', 1), ('Door_R', -1)):
        t = np.radians(A); h.pivot(n, (5010*np.cos(t), s*5010*np.sin(t), 0)); a0, a1 = (.3, A-.4) if s > 0 else (-A+.4, -.3)
        with h.at(node=n):
            skin(h, a0, a1, [(s*35, 7480, 430)], z0=2570, z1=8770, mark=(s*35, 5060, 1.15)); bands(h, a0, a1); h.add(edge(F, a0, 2570, 8770, TH, -1), 'cream', grain=2); h.add(edge(F, a1, 2570, 8770, TH, 1), 'cream', grain=2)
            for z, u in ((2570, -1), (8770, 1)): r = float(F(z)); g = Polygon(np.r_[arcpts(r, a0, a1, 18), arcpts(r-TH, a1, a0, 18)]); h.add(slab(g, 6), 'cream', (0, 0, z+(3 if u > 0 else 3)))
            for z in (3300, 5700, 7900): r = float(F(z))+40; b = s*(A-6); h.add(box(60, 900, 150, 16), 'iron', (r*np.cos(np.radians(b)), r*np.sin(np.radians(b)), z), rz=b)
            z = 4100; r = float(F(z))+60; b = s*4; h.add(cyl(36, 620, 8, 10), 'brass', (np.cos(np.radians(b))*(r+90), np.sin(np.radians(b))*(r+90), z)); [h.add(cyl(30, 130, 0, 8, axis=0), 'brass', (np.cos(np.radians(b))*(r+30), np.sin(np.radians(b))*(r+30), z+k)) for k in (-250, 250)]
def spout(h):
    N = 44; t = np.linspace(0, 2*np.pi, 30, endpoint=False); c = curve([(0, 4600, 5180), (0, 5350, 5480), (0, 6200, 6500), (0, 6800, 8000), (0, 7350, 9350), (0, 7900, 10150)], N); r = np.interp(np.linspace(0, 1, N), [0, .15, .4, .75, .93, 1], [1500, 1180, 830, 600, 600, 700]); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    sec = lambda e=0: np.array([c[i]+(r[i]+e)*(np.cos(t)[:, None]*[1, 0, 0]+np.sin(t)[:, None]*np.cross([1, 0, 0], d[i])) for i in range(N)]); o = sec(); out = lambda p: np.hypot(p[..., 0], p[..., 1])-F(p[..., 2])
    m = grid(o, closed_v=True); m = m if m.fn()[0]@(m.c()[0]-c[0]) > 0 else m.flip(); m = m.take(~(out(m.V) < -80)[m.F].any(1)); h.add(m, 'enamel'); i = grid(sec(-70)[N//3:], closed_v=True); i = i if i.fn()[0]@(i.c()[0]-c[N//3]) < 0 else i.flip(); h.add(i, 'soot')
    l = grid(np.array([o[-1], sec(-70)[-1]]), closed_v=True); h.add(l if l.fn()[0]@d[-1] > 0 else l.flip(), 'copper')
    w = out(o); seam = []        # where the spout meets the body
    for q in range(30): k = np.flatnonzero((w[:-1, q] < 0) & (w[1:, q] >= 0)); k = k[-1] if len(k) else 0; f = np.clip(-w[k, q]/(w[k+1, q]-w[k, q]), 0, 1); seam.append(o[k, q]+(o[k+1, q]-o[k, q])*f)
    seam = np.array(seam); g = seam.mean(0); h.add(pipe(np.r_[seam, seam[:1]], 84, 8), 'copper')
    for k, w_ in ((round(N*.56), 45), (N-1, 65)): h.add(pipe(np.r_[o[k], o[k][:1]], w_, 8), 'copper')
    b = seam+(seam-g)/np.linalg.norm(seam-g, axis=1)[:, None]*190; a = np.arctan2(b[:, 1], b[:, 0]); rr = F(b[:, 2])+8; rivets(h, np.c_[rr*np.cos(a), rr*np.sin(a), b[:, 2]][np.arange(22)*30//22], 40); h.spot('Steam_Spout', c[-1])
    # a figurehead bell under the spout, and the stay that carries it
    h.add(cyl(26, 760, 0, 6), 'iron', (0, 6120, 4880)); h.add(facing(lathe([(0, 0), (60, 0), (110, -60), (170, -260), (260, -360), (225, -360), (120, -220), (0, -80)][::-1], 20)), 'brass', (0, 6120, 4560)); h.add(ball(60, n=10, k=6), 'iron', (0, 6120, 4170))
def bail(h):
    """the big handle, a bridge over the roof"""
    p = curve([(0, 4620, 8050), (0, 4880, 9600), (0, 4100, 12200), (0, 2200, 13700), (0, 0, 14050), (0, -2200, 13700), (0, -4100, 12200), (0, -4880, 9600), (0, -4620, 8050)], 46)
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.cross([1, 0, 0], d); h.add(loft([[p[i]+x*np.array([1, 0, 0])+y*n[i] for x, y in ((-190, -90), (190, -90), (230, 0), (190, 90), (-190, 90), (-230, 0))] for i in range(46)], ang=50), 'copper')
    for i in range(14, 32): h.add(ring(290, 90, 190, 40, 16, axis=1), 'rattan', p[i], rx=np.degrees(np.arctan2(d[i, 2], d[i, 1])), grain=0)
    for s in (-1, 1):
        h.add(cyl(420, 520, 60, 24, axis=0), 'copper', (0, s*4620, 8050)); h.add(cyl(200, 700, 40, 16, axis=0), 'iron', (0, s*4620, 8050)); sl = -float(F(7850)-F(7750))/100; e = np.arctan(sl); h.add(box(700, 300, 820, 60), 'copper', (0, s*(float(F(7800))+95*np.cos(e)), 7800+95*np.sin(e)), rx=s*np.degrees(e))
    for i, look in zip(range(4), ('red', 'cream', 'gold', 'enamel')): pass
    q = np.array([p[9]+[0, 0, -100], (0, 5000, 10900), (0, 6000, 10350), (0, 7300, 10350)]); w = curve(q, 24); h.add(pipe(w, 14, 5), 'rope')
    for k in range(9): c = w[2+k*2+(k > 4)]; h.add(board(Polygon([(-150, 0), (150, 0), (0, -340)]), 14), ('red', 'cream', 'gold')[k % 3], c, grain=2)
    # two paper lanterns under the grip
    for y in (-1900, 1900): z = float(np.interp(-abs(y), [-2200, 0], [13700, 14050]))-250; h.add(cyl(12, 260, 0, 5), 'iron', (0, y, z-130)); h.add(cyl(130, 50, 10, 12), 'ink', (0, y, z-270)); h.add(facing(lathe([(0, 0), (130, 0), (225, -90), (255, -230), (225, -370), (130, -460), (0, -460)][::-1], 18, ang=60)), 'glowR', (0, y, z-295)); h.add(cyl(130, 50, 10, 12), 'ink', (0, y, z-780))
def cabin(h):
    """wheelhouse on top and the lid that covers it"""
    H0, H1 = 8900, 10650; r = 3300; posts = [a for a in range(0, 360, 20) if not -A < (a+180) % 360-180 < A]
    h.add(shell(CAB, A, 360-A, H0, H0+620), 'cream', grain=2); h.add(shell(CAB, A, 360-A, H0, H0+620, off=-90, inward=True), 'pine', zone='int', grain=2); g = Polygon(np.r_[arcpts(r+50, A, 360-A, 48), arcpts(r-140, 360-A, A, 48)]); h.add(slab(g, 80, 16), 'copper', (0, 0, H0+690)); h.add(slab(g, 160, 20), 'copper', (0, 0, H1+40))
    for a in [A, 360-A]+posts: c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); h.add(box(150, 130, H1-H0, 18), 'oakD', ((r-50)*c, (r-50)*s, (H0+H1)/2), rz=a)
    h.add(shell(CAB, A, 360-A, H0+690, H1-110, off=-60), 'pane')
    h.pivot('Hatch', (0, 0, H1-40))        # runs round the cabin like a sliding door
    with h.at(node='Hatch'):
        a = A+1; B0 = H0+120; h.add(shell(CAB, -a, a, B0, H0+620, off=190), 'cream', grain=2); h.add(shell(CAB, -a, a, B0, H0+620, off=120, inward=True), 'pine', zone='int', grain=2)
        for z, t in ((H0+690, 80), (H1-30, 90), (B0+30, 60)): h.add(slab(Polygon(np.r_[arcpts(r+225, -a, a, 30), arcpts(r+90, a, -a, 30)]), t, 14), 'copper', (0, 0, z))
        for b in (-a+1, -46, -23, 0, 23, 46, a-1): h.add(box(110, 120, H1-B0-80, 16), 'oakD', ((r+157)*np.cos(np.radians(b)), (r+157)*np.sin(np.radians(b)), (B0+H1)/2-20), rz=b)
        h.add(shell(CAB, -a, a, H0+690, H1-110, off=150), 'pane')
        for y in (-420, 420): h.add(cyl(30, 460, 8, 8), 'brass', (r+290, y, H0+480)); [h.add(cyl(24, 120, 0, 7, axis=0), 'brass', (r+240, y, H0+480+k)) for k in (-190, 190)]
    h.pivot('Lid', (0, 0, H1))
    with h.at(node='Lid'):
        h.add(facing(lathe([(0, H1+30), (3720, H1+30), (3820, H1+90), (3760, H1+190), (3450, H1+260)], 64)), 'copper')
        D = [(3450, H1+230), (3300, H1+520), (2850, H1+930), (2100, H1+1290), (1200, H1+1490), (560, H1+1540), (0, H1+1540)]; p = curve([(a, 0, b) for a, b in D], 18)[:, [0, 2]]; p[-1, 0] = 0; h.add(facing(lathe(np.r_[p, [[0, H1+60]], [[3300, H1+60]]], 64, ang=50)), 'enamel'); h.add(torus(2900, 40, 64, 6), 'copper', (0, 0, H1+880))
        h.add(cyl(620, 120, 30, 28), 'copper', (0, 0, H1+1580)); h.add(cyl(230, 320, 20, 18), 'copper', (0, 0, H1+1780)); h.add(facing(lathe([(0, 0), (260, 20), (520, 170), (600, 400), (480, 620), (220, 730), (0, 750)], 28, ang=60)), 'oak', (0, 0, H1+1900), grain=2)
def outside(h):
    """balcony with crane at the back, chimney, the shop window on the far side"""
    fl = Polygon(np.r_[arcpts(4350, 238, 302, 20), [(1900, -5950), (-1900, -5950)]]); planks(h, fl, 3000, 'oak', 330, 110)
    rail(h, [(1950, -4250), (1900, -5880), (700, -5880)], 3000); rail(h, [(-700, -5880), (-1900, -5880), (-1950, -4250)], 3000)
    for x in (-1700, 1700): h.add(pipe([(x, -4300, 2450), (x, -5700, 2900)], 80, 8), 'iron')
    for i in range(6): h.add(box(1200, 270, 70, 14), 'oak', (0, -6050-i*250, 2750-i*400)); 
    for s in (-1, 1): h.add(box(80, 2500, 170, 14), 'oakD', (s*600, -6700, 1700), rx=57.8)
    with h.at((1350, -5050, 3000)): T.steamer(h, 6)
    with h.at((-1300, -5200, 3000)): T.steamer(h, 4)
    with h.at((-1300, -4720, 3000), rz=30): T.sack(h)
    # crane
    h.add(cyl(130, 3900, 20, 14), 'iron', (1500, -4980, 6000)); h.pivot('Crane', (1500, -4980, 7600))
    with h.at((1500, -4980, 7600), node='Crane'):
        h.add(cyl(210, 420, 30, 16), 'red', (0, 0, 0)); h.add(box(200, 2400, 230, 30), 'red', (0, -1100, 260)); h.add(pipe([(0, -150, -500), (0, -1500, 170)], 55, 8), 'iron'); h.add(cyl(210, 130, 14, 18, axis=0), 'iron', (0, -2200, 260)); h.add(cyl(14, 1500, 0, 5), 'rope', (0, -2400, -520)); h.add(torus(120, 34, 12, 6, -160, 110, axis=0), 'iron', (0, -2400, -1390)); h.add(cyl(70, 160, 14, 10), 'brass', (0, -2400, -1230)); h.spot('Crane_Hook', (0, -2400, -1500))
    # stove chimney
    P = curve([(-2300, -2180, 7450), (-2950, -2780, 7820), (-3280, -3030, 8600), (-3300, -3050, 9700), (-3300, -3050, 12100)], 90); P = P[np.r_[0:44, 44:90:7, 89]]; m = pipe(P, 270, 16); m = m.take(~(np.hypot(m.V[:, 0], m.V[:, 1]) < F(np.minimum(m.V[:, 2], 8850))-80)[m.F].any(1)); h.add(m, 'copperH'); k = int(np.argmax(np.hypot(P[:, 0], P[:, 1]) > F(P[:, 2])-20)); q = turn(ring(380, 130, 120, 30, 20, axis=0), P[k+1]-P[k-1]); V = q.V+P[k]; e = np.hypot(V[:, 0], V[:, 1]); V[:, :2] *= (np.maximum(e, F(V[:, 2])-110)/e)[:, None]; h.add(Mesh(V, q.F, q.N), 'copper'); h.add(cyl(360, 160, 30, 18), 'iron', (-3300, -3050, 12100)); h.add(cyl(480, 330, 0, 18, r2=60), 'copper', (-3300, -3050, 12620)); [h.add(cyl(26, 380, 0, 6), 'iron', (-3300+230*np.cos(a), -3050+230*np.sin(a), 12320)) for a in (0, 2.1, 4.2)]; h.spot('Smoke_Chimney', (-3300, -3050, 12400)); [h.add(ring(300, 40, 90, 8, 18), 'brass', (-3300, -3050, z)) for z in (9500, 10800)]
    # shop window, angle 180
    with h.at(rz=180):
        x = float(F(4650)); h.add(box(660, 3300, 150, 24), 'oakD', (x-250, 0, 5480)); h.add(box(1150, 3300, 110, 24), 'oak', (x-85, 0, 3880)); [h.add(box(640, 170, 1600, 20), 'oakD', (x-250, s*1580, 4680)) for s in (-1, 1)]; [h.add(pipe([(x-60, s*1300, 3400), (x+400, s*1300, 3810)], 50, 8), 'iron') for s in (-1, 1)]
        for i in range(10): w = 350; y = -1575+i*w; h.add(loft([[(x+40+1250*t, y+e, 5820-420*t-90*t*t+k) for e, k in ((0, 0), (w, 0), (w, 24), (0, 24))] for t in np.linspace(0, 1, 6)]), ('red', 'cream')[i % 2], grain=0); h.add(board(moved(disc(w/2, 16), y+w/2, 5330).union(rect(y, 5330, y+w, 5340)).intersection(rect(y, 5080, y+w, 5345)), 22), ('red', 'cream')[i % 2], (x+1302, 0, 0))
        for s in (-1, 1): h.add(pipe([(x+40, s*1560, 4900), (x+1250, s*1560, 5300)], 34, 6), 'iron')
        for i in range(4): y = -1100+i*733; h.add(box(26, 640, 640, 6), 'indigo', (x-30, y, 5080), grain=2); h.add(board(glyph('むしぱん'[i], 400), 14), 'cream', (x-14, y, 5080))
        with h.at((x+140, -950, 3935)): T.steamer(h, 2, lid=False, buns=True)
        with h.at((x+140, 900, 3935)): T.steamer(h, 3)
        with h.at((x+900, 2150, 6000)): h.add(pipe([(-1000, 0, 700), (0, 0, 700)], 40, 8), 'iron'); [h.add(cyl(12, 260, 0, 5), 'iron', (0, y, 560)) for y in (-250, 250)]; h.add(cyl(470, 110, 24, 28, axis=0), 'oakD'); h.add(cyl(400, 130, 10, 28, axis=0), 'cream'); [h.add(board(glyph('湯', 520), 20).shift((76, 0, 0)) if s > 0 else turned(board(glyph('湯', 520), 20).shift((76, 0, 0)), 180), 'ink') for s in (1, -1)]
        for i in range(5): h.add(box(950, 270, 70, 14), 'oak', (x+300+i*270, 0, 3300-i*560), rz=90, grain=0)
        for s in (-1, 1): h.add(box(80, 170, 2650, 14), 'oakD', (x+850, s*480, 2050), ry=-25.8)
def inside(h):
    """three floors. People walk along x = LANE; furniture stands behind them"""
    q = lambda z, e=20: disc(float(F(z))-TH-e, 72); hole = lambda x, y, w=940, d=860: rect(x-d/2, y-w/2, x+d/2, y+w/2); HL = (560, -650); HU = (560, 1450); LIFT = (1700, -3050); L1 = hole(*LIFT, 1300, 1300); way = lambda x, y: (x+WAY[0], y+WAY[1], x+WAY[2], y+WAY[3])
    planks(h, q(2990), Z1, 'oak', 440, 140); planks(h, q(5830).difference(rect(*way(*HL))).difference(L1), Z2, 'pine', 440, 140); planks(h, disc(3180, 64).difference(rect(*way(*HU))), Z3, 'oak', 400, 130)
    for z, r, Q in ((Z2, 4700, (way(*HL), L1.bounds)), (Z3, 3150, (way(*HU),))): beams(h, np.arange(-3, 4)*(r/3.6), r, z-280, (200, 260, 24), 'oakD', Q); frame_hole(h, Q[0], z, 140 if z == Z2 else 130, 'oakD')
    for n, (x, y), z in (('Ladder_1', HL, Z1), ('Ladder_2', HU, Z2)): ladder(h, x, y, z, (Z2 if z == Z1 else Z3)+1250); h.spot(n+'_Low', (LANE, y, z)); h.spot(n+'_High', (LANE, y, Z2 if z == Z1 else Z3)); h.col('Trigger_'+n, (900, 700, 2900), (x+300, y, z+1450))
    lamp(h, (900, 700, Z2-150)); lamp(h, (900, -2000, Z2-150)); lamp(h, (900, 0, Z3-140)); lamp(h, (900, 2700, Z3-420), 260); lamp(h, (300, 0, 10650), 360, 190)
    # lift
    h.pivot('Lift', (*LIFT, Z1)); x, y = LIFT
    with h.at((x, y, Z1), node='Lift'): h.add(box(1200, 1200, 90, 16), 'oakD', (0, 0, 45)); h.add(ring(560, 40, 40, 6, 20), 'brass', (0, 0, 95)); [h.add(box(60, 60, 1500, 10), 'iron', (-540, s*560, 800)) for s in (-1, 1)]; h.add(box(70, 1200, 90, 10), 'iron', (-540, 0, 1540)); h.add(box(24, 1080, 420, 6), 'red', (-540, 0, 420))
    for s in (-1, 1): h.add(box(90, 90, 5000, 10), 'iron', (x-690, y+s*560, Z1+2500)); h.add(cyl(18, 4400, 0, 5), 'rope', (x-600, y+s*300, Z1+2900))
    h.add(cyl(230, 700, 20, 18, axis=1), 'red', (x-620, y, Z1+5050)); h.spot('Lift_Low', (x, y, Z1)); h.spot('Lift_High', (x, y, Z2))
    # ---- first floor: boiler, engine, firewood
    with h.at((-700, 2350, Z1)):
        h.add(facing(lathe([(0, 120), (1080, 120), (1200, 240), (1230, 1000), (1200, 1750), (950, 2150), (480, 2320), (0, 2360)], 40, ang=45)), 'copperH'); h.add(ring(1330, 260, 160, 30, 40), 'iron', (0, 0, 80)); [h.add(ring(1262, 40, 130, 12, 40), 'copper', (0, 0, z)) for z in (330, 1000, 1700)]
        for z in (330, 1000, 1700): a = np.arange(20)*np.pi/10; rivets(h, np.c_[1262*np.cos(a), 1262*np.sin(a), 0*a+z], 32)
        h.add(box(240, 900, 760, 60), 'iron', (1180, 0, 660)); h.add(box(60, 660, 520, 10), 'ember', (1290, 0, 660)); h.add(box(500, 860, 60, 14), 'iron', (1500, 0, 260)); [h.add(box(50, 60, 520, 8), 'iron', (1325, y, 660)) for y in (-220, 0, 220)]
        h.pivot('FireDoor', (1330, 420, 660)); h.spot('Fire', (1420, 0, 660)); h.spot('Task_Firebox', (LANE+700, 0, 0))
        with h.at((1330, 420, 660), node='FireDoor'): h.add(box(70, 800, 660, 24), 'iron', (50, -410, 0)); h.add(ring(200, 70, 30, 6, 18, axis=0), 'brass', (95, -410, 0)); h.add(cyl(36, 220, 8, 8, axis=0), 'brass', (150, -730, 0)); [h.add(cyl(50, 170, 8, 10), 'brass', (40, 0, z)) for z in (-220, 220)]
        for y, z in ((-560, 1380), (560, 1380)): h.add(cyl(210, 100, 16, 20, axis=0), 'brass', (1130, y, z)); h.add(cyl(170, 108, 0, 20, axis=0), 'cream', (1134, y, z)); h.add(box(20, 24, 150, 4), 'red', (1192, y+20, z+40), rx=-30)
        h.add(pipe([(0, 0, 2300), (0, 0, 2550), (0, 700, 2600), (0, 1500, 2600)], 130, 12, 12), 'copper'); h.add(pipe([(0, -500, 2150), (0, -900, 2520), (0, -2200, 2520), (-300, -3050, 2520), (-500, -3500, 1700)], 90, 10, 18), 'brass'); h.add(torus(170, 28, 16, 6, axis=0), 'red', (150, -1500, 2520)); h.add(cyl(26, 180, 0, 6, axis=0), 'iron', (75, -1500, 2520))
    h.pivot('Flywheel', (-600, -1700, Z1+1130))
    with h.at((-600, -1700, Z1+1130), node='Flywheel'): h.add(ring(930, 170, 240, 24, 36, axis=0), 'red'); h.add(cyl(190, 420, 24, 18, axis=0), 'iron'); [h.add(box(120, 150, 800, 20), 'red', rot(a, 0, 0)@[0, 0, 420], rx=a) for a in np.arange(6)*60]; h.add(cyl(70, 300, 10, 10, axis=0), 'brass', (260, 0, 330))
    h.pivot('Piston', (-340, -3000, Z1+1130))
    with h.at((-340, -3000, Z1+1130), node='Piston'): h.add(cyl(60, 900, 8, 10, axis=1), 'steel', (0, 120, 0)); h.add(box(200, 220, 260, 30), 'brass', (0, 480, 0))
    with h.at((-600, 0, Z1)): h.add(box(900, 2700, 260, 30), 'iron', (0, -2300, 130)); [h.add(box(260, 320, 900, 30), 'iron', (x, -1700, 600)) for x in (-420,)]; h.add(cyl(330, 1000, 40, 24, axis=1), 'copperH', (260, -3300, 1130)); [h.add(cyl(380, 90, 16, 24, axis=1), 'iron', (260, y, 1130)) for y in (-3790, -2810)]; h.add(box(500, 700, 760, 30), 'iron', (260, -3300, 480))
    h.pivot('Gear', (-260, -720, Z1+1560))
    with h.at((-260, -720, Z1+1560), node='Gear'): h.add(T.gear(430, 120, 14), 'brass'); h.add(cyl(110, 260, 16, 12, axis=0), 'iron')
    with h.at((-1100, 350, Z1)):
        for i in range(5):
            for j in range(4-(i > 2)): T.log(h, 0, -330+j*215+(i % 2)*100, 100+i*178, 900, 98)
        [h.add(box(80, 80, 1150, 12), 'oakD', (x, s*560, 575)) for x in (-300, 300) for s in (-1, 1)]
    h.spot('Task_Firewood', (LANE, 350, Z1)); 
    with h.at((1050, 700, Z1), rz=20): T.pail(h)
    with h.at((-2900, -1500, Z1)): T.barrel(h, 420, 1100)
    with h.at((-2700, 900, Z1)): T.barrel(h, 380, 1000)
    # ---- second floor: the bakery
    with h.at((-1200, 2700, Z2)):
        n = 44; t = np.linspace(0, 1, 9); h.add(facing(lathe([(0, 0), (1280, 0), (1300, 520), (1200, 1050), (900, 1500), (450, 1760), (0, 1830)], n, ang=50)), 'brick'); h.add(ring(1360, 200, 200, 30, 40), 'stone', (0, 0, 100)); h.add(box(500, 1200, 1050, 70), 'brick', (1130, 0, 525), grain=1); h.add(box(60, 640, 520, 6), 'ember', (1385, 0, 690)); [h.add(box(180, 170, 210, 26), 'stone', (1330, 430*np.cos(a), 690+430*np.sin(a)), rx=np.degrees(a)-90) for a in np.linspace(0, np.pi, 7)]; h.add(box(700, 1300, 110, 24), 'stone', (1300, 0, 370)); h.add(cyl(260, 700, 0, 16), 'copperH', (-100, 0, 2060)); h.spot('Oven', (1450, 0, 700)); h.spot('Task_Oven', (LANE+1200, 0, 0))
        h.pivot('OvenDoor', (1440, 0, 1000))
        with h.at((1440, 0, 1000), node='OvenDoor'): h.add(box(50, 700, 560, 20), 'iron', (20, 0, -300)); h.add(box(60, 260, 50, 14), 'brass', (70, 0, -460))
        with h.at((1330, 420, 425)): bunrow = [T.bun(h, 0, 0, 0)]
    with h.at((-300, 0, Z2)):
        h.add(box(1100, 2300, 130, 24), 'oak', (0, 0, 830)); [h.add(box(150, 150, 780, 18), 'oakD', (x, y, 390)) for x in (-420, 420) for y in (-1000, 1000)]; h.add(box(900, 2100, 60, 12), 'oakD', (0, 0, 300)); h.add(ball(260, 330, 150, 18, 9), 'dough', (100, -500, 930)); h.add(cyl(60, 620, 16, 10, axis=1), 'pine', (330, 100, 955)); [h.add(cyl(26, 860, 8, 8, axis=1), 'oakD', (330, 100, 955))]; h.add(cyl(300, 40, 8, 20), 'flour', (-100, 200, 900)); [T.bun(h, 180-(i // 4)*230, 480+(i % 4)*170, 895, 70) for i in range(8)]; h.spot('Task_Table', (LANE+300, 0, 0))
        [T.sack(h) if 0 else None]
        with h.at((0, -600, 330), rz=10): T.steamer(h, 2)
        with h.at((0, 400, 330)): T.crate(h, 420, 'cedar', False)
    with h.at((-600, -2100, Z2)):
        h.add(box(1200, 1300, 760, 40), 'stone', (0, 0, 380)); h.add(box(60, 620, 300, 10), 'ember', (590, 0, 330)); h.add(ring(520, 80, 120, 16, 28), 'iron', (0, 0, 800)); h.add(facing(lathe([(0, 760), (400, 780), (560, 1010), (500, 1010), (0, 940)], 28)), 'iron')
        with h.at((0, 0, 1010)): T.steamer(h, 4)
    for x, y, a in ((-1500, -3300, 0), (-900, -3550, 40), (-1300, -2950, 200), (-1150, -3280, 80)):
        with h.at((x, y, Z2+(0 if a != 80 else 560)), rz=a): T.sack(h)
    h.spot('Task_Flour', (LANE, -1900, Z2))
    with h.at((-3950, 0, Z2+900)):
        T.shelf(h, 2600, 2, 470, 420)
        for i in range(12): z = 60+(i // 6)*470; y = -1080+(i % 6)*430; h.add(cyl(130, 260, 24, 12), ('jarB', 'cream', 'red', 'jarB', 'gold', 'cream')[(i*5) % 6], (20, y, z+130)); h.add(cyl(110, 50, 10, 12), 'oakD', (20, y, z+285))
    h.add(pipe([(-300, -1300, 8000), (-300, 1700, 8000)], 30, 6), 'brass')
    for i, y in enumerate(np.arange(-1100, 1601, 300)): h.add(cyl(10, 90, 0, 5), 'iron', (-300, y, 7950)); (h.add(cyl(18, 520, 0, 6), 'steel', (-300, y, 7650)), h.add(ball(105, 105, 60, 12, 6), 'copper', (-300, y, 7380))) if i % 2 else h.add(cyl(200, 34, 8, 16, axis=0), 'iron', (-300, y, 7700))
    # ---- wheelhouse
    h.add(cyl(130, 1050, 20, 14), 'oakD', (0, 2250, Z3+525)); h.pivot('SteeringWheel', (0, 2020, Z3+1050))
    with h.at((0, 2020, Z3+1050), node='SteeringWheel'):
        h.add(ring(520, 90, 90, 24, 32, axis=1), 'oak'); h.add(cyl(130, 200, 24, 16, axis=1), 'brass')
        for a in np.arange(8)*45: B = rot(0, a, 0); h.add(cyl(32, 420, 6, 8), 'oak', B@[0, 0, 300], ry=a); h.add(cyl(42, 200, 16, 8), 'oakD', B@[0, 0, 620], ry=a)
    h.spot('Task_Helm', (LANE, 1900, Z3))
    with h.at((-1500, 1700, Z3)): h.add(cyl(160, 900, 30, 14), 'brass', (0, 0, 450)); h.add(cyl(260, 160, 24, 20, axis=0), 'brass', (0, 0, 1010)); h.add(cyl(215, 170, 0, 20, axis=0), 'cream', (0, 0, 1010)); h.add(box(30, 40, 330, 8), 'red', (110, 40, 1100), rx=-35)
    with h.at((-1700, -400, Z3)): h.add(box(900, 1700, 90, 18), 'oak', (0, 0, 780)); [h.add(box(110, 110, 740, 14), 'oakD', (x, y, 370)) for x in (-350, 350) for y in (-740, 740)]; h.add(box(620, 1000, 10, 0), 'map', (40, 100, 831), rz=4); h.add(cyl(70, 60, 8, 12), 'brass', (200, -350, 860)); h.add(cyl(45, 640, 10, 8, axis=1), 'paperW', (-260, 0, 870)); h.add(cyl(60, 160, 10, 10), 'red', (-100, 700, 910))
    with h.at((-700, -500, Z3)): T.stool(h)
    with h.at((-600, -2300, Z3)):
        h.add(box(700, 1500, 380, 24), 'oakD', (-900, 0, 190), rz=0); h.add(box(640, 1440, 130, 50), 'indigo', (-900, 0, 440)); h.add(box(500, 380, 150, 60), 'cream', (-900, 480, 560)); h.add(cyl(200, 330, 20, 14, r2=240), 'terra', (300, -150, 165)); [h.add(ball(120, 250, 40, 10, 6), 'leaf', (300+140*np.cos(a), -150+140*np.sin(a), 480+70*(i % 3)), rx=35*np.sin(a), ry=-35*np.cos(a), rz=np.degrees(a)+90) for i, a in enumerate(np.arange(9)*.7)]
    h.add(cyl(10, 700, 0, 5), 'rope', (1330, 900, 10300)); h.add(ball(50, n=8, k=6), 'red', (1330, 900, 9930)); h.spot('Task_Whistle', (LANE, 900, Z3))
    # collisions
    for n, z, r in (('Floor1', Z1, 4250), ('Floor2', Z2, 4650), ('Floor3', Z3, 3150)):
        cut = sorted([(y, w) for y, w in {'Floor1': [], 'Floor2': [(LIFT[1], 1300)], 'Floor3': []}[n]]); y0 = -r
        for y, w in cut: h.col(n+'_a', (2*1300, y-w/2-y0, 140), (LANE, (y0+y-w/2)/2, z-70)); y0 = y+w/2
        h.col(n+('_b' if cut else ''), (2*1300, r-y0, 140), (LANE, (y0+r)/2, z-70))
    for i, (z, r) in enumerate(((Z1, 4150), (Z2, 4550), (Z3, 3100))): [h.col('Wall%d_%s' % (i+1, 'FR'[s < 0]), (2600, 100, 2700), (LANE, s*(np.sqrt(r*r-LANE*LANE)+50), z+1350)) for s in (-1, 1)]
def build():
    fresh()
    h = House('Yuwakashimaru')
    for y, n in WHEEL:
        for s, k in ((1, 'R'), (-1, 'L')):
            p = 'Body'
            if n == 'F': p = h.pivot('Steer_'+k, (s*TRACK, y, RAD))
            w = h.pivot('Wheel_'+n+k, (s*TRACK, y, RAD), p)
            with h.at((s*TRACK, y, RAD), rz=0 if s > 0 else 180, node=w): wheel(h)
    carriage(h); wall(h); doors(h); spout(h); bail(h); cabin(h); outside(h)
    with h.at(zone='int'): inside(h)
    return h
OPEN = {'Door_F': ((0, 0, 1), 125, 0), 'Door_R': ((0, 0, 1), -125, 0), 'Hatch': ((0, 0, 1), 178, 0)}
