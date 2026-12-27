"""Yobinto: a rolling night post office in the shape of a paper lantern."""
from lib import *
import things as T
WAY = (-145, -450, 740, 700); CHUTE = (-350, -430, 660, 700)      # openings around a ladder and around the pole: room for a firefly with a parcel at its right side (motioncheck.py measures it)
Z1, Z2, Z3, Z4 = 3060, 5900, 8700, 12560; B0, B1 = 3000, 12100; RIBS = 20; A = 70; LANE = 1200; TH = 90; RAD, TRACK = 1500, 2780
_g = profile([(2350, 3000), (2920, 4200), (3360, 5900), (3500, 7600), (3380, 9400), (2950, 11100), (2400, 12100)]); STEP = (B1-B0)/RIBS
G = lambda z: _g(z)+46*np.abs(np.sin(np.pi*(np.asarray(z, float)-B0)/STEP))**.8
H = lambda z: _g(np.asarray(z, float))-TH
def zs(a, b, k=4): n = max(1, round((b-a)/STEP*k)); return np.linspace(a, b, n+1)
def wheel(h):
    h.add(facing(lathe([(1370, -90), (1440, -110), (1500, -50), (1500, 50), (1440, 110), (1370, 90), (1370, -90)], 48, axis=0)), 'rubber'); h.add(ring(1392, 90, 170, 24, 48, axis=0), 'plum'); h.add(ring(1330, 34, 90, 8, 48, axis=0), 'brass')
    h.add(facing(lathe([(0, -240), (150, -240), (210, -150), (210, 150), (150, 260), (90, 330), (0, 340)], 18, axis=0)), 'brass'); h.add(ring(330, 130, 100, 14, 24, axis=0), 'lacquer')
    for i in range(16): a = i*22.5; B = rot(a, 0, 0); h.add(cyl(30, 1040, 0, 7, r2=22), 'plum', B@[0, 0, 820], rx=a); h.add(ball(52, 52, 80, 8, 6), 'brass', B@[0, 0, 1270], rx=a)
def carriage(h):
    y = np.array([-5600, -5000, -4200, -2000, 0, 2000, 4200, 5100, 5700]); z = np.array([2650, 2330, 2130, 2050, 2050, 2050, 2150, 2480, 3080]); c = curve(np.c_[0*y, y, z], 30)
    for s in (-1, 1):
        h.add(loft([[p+np.array([s*1500+a, 0, b]) for a, b in ((-130, -130), (130, -130), (130, 130), (-130, 130))] for p in c], ang=50), 'lacquer'); [h.add(box(300, 60, 300, 20), 'brass', (s*1500, y_, np.interp(y_, c[:, 1], c[:, 2]))) for y_ in (-4700, -2900, 2900, 4700)]
        for e in (0, -1): h.add(ball(190, n=14, k=8), 'brass', c[e]+[s*1500, 0, 0])
        for y_ in (-3000, 3000):
            h.add(loft([[(s*2150+dx, y_+850*t, 1560+300*(1-t*t)+dz) for dx, dz in ((-70, -26), (70, -26), (70, 26), (-70, 26))] for t in np.linspace(-1, 1, 11)]), 'iron'); h.add(loft([[(s*2150+dx, y_+640*t, 1500+200*(1-t*t)+dz) for dx, dz in ((-70, -26), (70, -26), (70, 26), (-70, 26))] for t in np.linspace(-1, 1, 9)]), 'iron'); h.add(box(260, 260, 420, 40), 'iron', (s*2150, y_, 1660)); [h.add(box(620, 160, 160, 20), 'iron', (s*1850, y_+k, 1960)) for k in (-850, 850)]
            a = np.radians(np.linspace(25, 155, 15)); h.add(loft([[(s*TRACK+dx, y_+(1610+dr)*np.cos(t), RAD+(1610+dr)*np.sin(t)) for dx, dr in ((-230, -20), (230, -20), (250, 10), (0, 50), (-250, 10))] for t in a]), 'lacquer'); h.add(pipe([(s*(TRACK+250), y_+1620*np.cos(t), RAD+1620*np.sin(t)) for t in a], 24, 6), 'brass')
    for y_ in (-4300, -1900, 0, 1900, 4300): h.add(box(3000, 240, 240, 24), 'lacquer', (0, y_, np.interp(y_, c[:, 1], c[:, 2])))
    for y_ in (-3000, 3000): h.add(cyl(85, 5200, 10, 12, axis=0), 'steel', (0, y_, RAD))
    for a, b in ((-4900, -2300), (2300, 4900)): planks(h, rect(-1350, a, 1350, b), 2330, 'oakD', 330, 90, along=0)
    # round red post box in front, sacks at the back, head lamps on stalks
    with h.at((0, 3950, 2330)):
        h.add(cyl(420, 160, 20, 24), 'ink', (0, 0, 80)); h.add(cyl(370, 1150, 20, 24), 'red', (0, 0, 735)); h.add(cyl(430, 90, 24, 24), 'red', (0, 0, 1350)); h.add(facing(lathe([(0, 0), (400, 0), (330, 130), (120, 210), (0, 215)][::1], 24, ang=60)), 'red', (0, 0, 1390)); h.add(ball(60, n=10, k=6), 'brass', (0, 0, 1640)); h.add(box(480, 60, 70, 10), 'ink', (0, 362, 1130)); h.add(box(560, 40, 150, 14), 'brass', (0, 352, 1130)); h.add(box(300, 26, 380, 6), 'cream', (0, 366, 760))
    for x, y_, a in ((-600, -4100, 20), (500, -4300, 80), (-100, -3500, 150)):
        with h.at((x, y_, 2330), rz=a): T.mailbag(h)
    with h.at((750, -3350, 2330)): T.crate(h, 620)
    with h.at((750, -3350, 2830), rz=14): T.crate(h, 420)
    for s in (-1, 1):
        h.add(pipe([(s*1500, 5050, 2550), (s*1750, 5400, 3300), (s*1750, 5700, 3800)], 45, 8, 10), 'brass'); h.add(facing(lathe([(0, 0), (150, 0), (230, 110), (230, 400), (150, 500), (0, 500)], 16, ang=30)), 'glow', (s*1750, 5700, 3270)); [h.add(cyl(245, 40, 10, 16), 'lacquer', (s*1750, 5700, z)) for z in (3280, 3770)]; [h.add(cyl(12, 480, 0, 5), 'brass', (s*1750+235*np.cos(t), 5700+235*np.sin(t), 3520)) for t in np.arange(6)*1.047]
def paper(h, a0, a1, wins=(), mark=None, inner=True):
    for lo, hi, look in ((B0, B0+2*STEP, 'plum'), (B0+2*STEP, B1-2*STEP, 'washi'), (B1-2*STEP, B1, 'plum')):
        m = shell(G, a0, a1, lo, hi, zs=zs(lo, hi))
        for a, z, r in wins:
            if a0 < a < a1 and lo < z < hi: m, _ = pierce(m, a, moved(disc(r, 28), 0, z))
        if mark and look == 'washi': m, q = pierce(m, mark[0], moved(glyph(mark[1], 2500), 0, 7650)); h.add(q, 'ink', grain=2); h.P[-1]['whole'] = True
        h.add(m, look, grain=2); h.P[-1]['whole'] = bool(mark) and look == 'washi'
    m = shell(H, a0, a1, B0, B1, inward=True, zs=zs(B0, B1, 1), da=7)
    for a, z, r in wins:
        if a0 < a < a1: m, _ = pierce(m, a, moved(disc(r, 28), 0, z))
    h.add(m, 'washiI', zone='int', grain=2); k = max(4, round((a1-a0)/6))
    for i in range(RIBS+1): z = B0+i*STEP; h.add(torus(float(_g(z))+6, 30 if i % 5 else 46, k, 6, a0, a1), 'lacquer' if i % 5 else 'brass', (0, 0, z)); (h.add(torus(float(_g(z))-TH-4, 20, k, 5, a0, a1), 'bambooD', (0, 0, z), zone='int') if 0 < i < RIBS else None)
    for a, z, r in wins:        # paper screens
        if a0 < a < a1:
            with h.at(((float(_g(z))-30)*np.cos(np.radians(a)), (float(_g(z))-30)*np.sin(np.radians(a)), z), rz=a): h.add(ring(r+70, 100, 260, 24, 28, axis=0), 'lacquer'); h.add(cyl(r, 20, 0, 24, axis=0), 'glowP'); [h.add(box(50, 34, 2*r*c, 6), 'lacquer', (0, r*k_, 0)) for k_, c in ((-.5, .86), (0, 1), (.5, .86))]; [h.add(box(50, 2*r*c, 34, 6), 'lacquer', (0, 0, r*k_)) for k_, c in ((-.45, .88), (0, 1), (.45, .88))]
def wall(h):
    paper(h, A, 360-A, [(180, 7300, 620), (180, 10200, 620), (180, 4600, 560), (125, 7300, 420), (-125, 7300, 420)])
    for a, s in ((A, -1), (-A, 1)): h.add(edge(_g, a, B0, B1, TH, s), 'lacquer', grain=2); c, d = np.cos(np.radians(a)), np.sin(np.radians(a)); h.add(pipe([((float(_g(z))+30)*c, (float(_g(z))+30)*d, z) for z in np.linspace(B0, B1, 14)], 60, 8), 'lacquer')
    h.add(facing(lathe([(0, 2250), (2300, 2250), (2620, 2420), (2620, 2900), (2520, 3000), (0, 3000)], 56)), 'lacquer'); [h.add(torus(2620, 40, 56, 7), 'brass', (0, 0, z)) for z in (2440, 2880)]
    for i in range(20): a = i*18; c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); (star(h, a))
    h.add(facing(lathe([(1950, 12100), (2520, 12100), (2620, 12180), (2620, 12420), (2950, 12470), (2950, 12560), (1950, 12560), (1950, 12100)], 56)), 'lacquer'); h.add(torus(2620, 40, 56, 7), 'brass', (0, 0, 12300)); h.add(torus(2950, 34, 56, 7), 'brass', (0, 0, 12520))
    # the letters' way down: a glass pipe round the far side
    t = np.linspace(0, 1, 40); a = np.radians(118+124*t); z = 11900-8000*t; r = _g(z)+330; p = np.c_[r*np.cos(a), r*np.sin(a), z]; h.add(pipe(np.r_[[[(r[0]-350)*np.cos(a[0]), (r[0]-350)*np.sin(a[0]), 12050]], p, [[(r[-1]-370)*np.cos(a[-1]), (r[-1]-370)*np.sin(a[-1]), z[-1]-120]]], 190, 12, caps=False), 'jar')
    for i in range(0, 40, 6): d = p[min(i+1, 39)]-p[max(i-1, 0)]; h.add(turn(ring(225, 50, 110, 12, 16, axis=0), d), 'brass', p[i]); h.add(pipe([p[i], p[i]*[.9, .9, 1]], 34, 6), 'brass')
    for i in (4, 13, 21, 33): d = p[i+1]-p[i-1]; h.add(turn(cyl(120, 330, 50, 10, axis=0), d), ('red', 'cream', 'gold', 'red')[i % 4], p[i])
def star(h, a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    with h.at((2622*c, 2622*s, 2660), rz=a): T.star(h, 0, 0, 0, 130, 'brass', 18)
def doors(h):
    for n, s, ch in (('Door_F', 1, '便'), ('Door_R', -1, '夜')):
        t = np.radians(A); h.pivot(n, (3620*np.cos(t), s*3620*np.sin(t), 0)); a0, a1 = (.4, A-1.6) if s > 0 else (-A+1.6, -.4)
        with h.at(node=n):
            paper(h, a0, a1, mark=(s*35, ch)); [h.add(edge(_g, a, B0, B1, TH, u), 'lacquer', grain=2) for a, u in ((a0, -1), (a1, 1))]
            for a in (a0+.8, a1-.8): c, d = np.cos(np.radians(a)), np.sin(np.radians(a)); h.add(pipe([((float(_g(z))+14)*c, (float(_g(z))+14)*d, z) for z in np.linspace(B0+30, B1-30, 14)], 66, 8), 'lacquer')
            b = np.radians(s*5); q = float(_g(4900))+120; h.add(cyl(32, 700, 8, 8), 'brass', (q*np.cos(b), q*np.sin(b), 4900)); [h.add(cyl(26, 130, 0, 7, axis=0), 'brass', ((q-60)*np.cos(b), (q-60)*np.sin(b), 4900+k)) for k in (-280, 280)]
    for s in (-1, 1):
        for z in (3700, 7500, 11300): r = float(_g(z))+90; t = np.radians(A+.8); h.add(cyl(80, 380, 14, 10), 'iron', (r*np.cos(t), s*r*np.sin(t), z))
def top(h):
    """the watch room, its roof, and the fishing-rod lamp"""
    r = 2150; C = lambda z: np.full_like(np.asarray(z, float), r); lo, hi = Z4, 14720; P = [a for a in range(0, 360, 30) if A <= a <= 360-A]
    def side(a0, a1, off, posts):
        h.add(shell(C, a0, a1, lo+20, lo+560, off=off), 'plum', grain=2); h.add(shell(C, a0, a1, lo+20, lo+560, off=off-60, inward=True), 'oakD', zone='int', grain=2); h.add(shell(C, a0, a1, lo+640, hi-60, off=off-30), 'pane')
        for z, t in ((lo+640, 80), (hi, 90)): h.add(slab(Polygon(np.r_[arcpts(r+off+35, a0, a1, 40), arcpts(r+off-95, a1, a0, 40)]), t, 14), 'lacquer', (0, 0, z))
        for a in posts: h.add(box(120, 120, hi-lo-20, 14), 'lacquer', ((r+off-30)*np.cos(np.radians(a)), (r+off-30)*np.sin(np.radians(a)), (lo+hi)/2), rz=a)
    side(A, 360-A, 0, [A, *P[1:-1], 360-A]); h.pivot('Hatch', (0, 0, Z4))
    with h.at(node='Hatch'): side(-A-2, A+2, 165, [-A-1, -40, 0, 40, A+1])
    h.pivot('Lid', (0, 0, hi))
    with h.at(node='Lid'):
        h.add(facing(lathe([(0, hi+10), (2750, hi+10), (2980, hi+110), (2900, hi+170), (2350, hi+400), (1650, hi+900), (1000, hi+1620), (480, hi+2380), (260, hi+2700), (0, hi+2700)], 48, ang=50)), 'roof')
        for i in range(12):
            a = np.radians(i*30); q = [(2960, hi+130), (2360, hi+430), (1660, hi+930), (1010, hi+1650), (490, hi+2400)]; h.add(pipe([(x*np.cos(a), x*np.sin(a), z) for x, z in q], 42, 6, 10), 'brass'); e = (3000*np.cos(a), 3000*np.sin(a)); h.add(ball(75, n=8, k=6), 'brass', (*e, hi+130)); h.add(cyl(8, 150, 0, 4), 'iron', (*e, hi)); h.add(facing(lathe([(0, 0), (40, 0), (70, -80), (105, -150), (0, -120)][::-1], 10)), 'brass', (*e, hi-60))
        h.add(cyl(330, 160, 40, 20), 'brass', (0, 0, hi+2760)); h.add(cyl(40, 700, 0, 8), 'brass', (0, 0, hi+3150)); m = disc(620, 60).difference(moved(disc(520, 60), 230, 130)); h.add(board(m, 90, 14), 'gold', (45, 0, hi+3950)); T.star(h, 0, 190, hi+4010, 190, 'gold', 70)
    rail(h, arcpts(2820, A+4, 360-A-4, 60), 12560, 800, 'brass', 'lacquer', 22)
    # lamp on a long bent pole
    p = curve([(0, 3130, 10720), (0, 3640, 11700), (0, 4700, 13000), (0, 6000, 13350), (0, 6900, 12750), (0, 7050, 12100)], 30); h.add(pipe(p, np.linspace(130, 46, 30), 10), 'lacquer'); [h.add(turn(ring(np.interp(i, [0, 29], [150, 66]), 40, 90, 10, 14, axis=0), p[i+1]-p[i-1]), 'brass', p[i]) for i in (5, 12, 19, 25)]; h.add(box(420, 230, 700, 50), 'lacquer', (0, 3150, 10680), rx=17); h.pivot('Lamp', (0, 7050, 12100))
    with h.at((0, 7050, 12100), node='Lamp'):
        h.add(cyl(14, 500, 0, 5), 'brass', (0, 0, -250)); h.add(cyl(260, 90, 16, 20), 'lacquer', (0, 0, -540)); n = 9; v = np.linspace(-1, 1, n*2+1); h.add(facing(lathe([(0, -1), *[(620*np.sqrt(1-(.88*t)**2)+16*(i % 2), 560*t) for i, t in enumerate(v)], (0, 1)], 24, ang=70)), 'glow', (0, 0, -1140)); [h.add(torus(620*np.sqrt(1-(.88*t)**2)+4, 12, 24, 5), 'lacquer', (0, 0, -1140+560*t)) for t in v[2:-1:2]]; h.add(cyl(260, 90, 16, 20), 'lacquer', (0, 0, -1740)); h.add(cyl(26, 520, 0, 8, r2=60), 'red', (0, 0, -2040)); h.add(ball(60, n=8, k=6), 'gold', (0, 0, -1810)); h.spot('Light_Lamp', (0, 0, -1140))
    for i in range(8): q = p[7+i*2]; w = rot(0, 0, 0); h.add(cyl(6, 230, 0, 4), 'cord', q-[0, 0, 170]); h.add(box(16, 300, 210, 0), ('paperW', 'paperB', 'paperP')[i % 3], q-[0, 0, 390]); h.add(box(22, 60, 60, 0), 'red', q-[0, -90, 340])
def tail(h):
    """a folding fan that steers the house"""
    h.add(box(300, 760, 500, 60), 'lacquer', (0, -3870, 7700)); h.pivot('Fan', (0, -4150, 7700)); n = 13; a = np.radians(np.linspace(108, 252, n)); f = lambda q, t, x=0: np.array([x, q*np.cos(t), q*np.sin(t)])
    with h.at((0, -4150, 7700), node='Fan'):
        for i in range(n-1):
            m = (a[i]+a[i+1])/2; rr = np.linspace(1050, 2900, 5)
            for u, v, x, y in ((a[i], m, 0, 90), (m, a[i+1], 90, 0)):
                P = np.stack([[f(q, u, x*q/2900) for q in rr], [f(q, v, y*q/2900) for q in rr]]); g = grid(P)
                for k, look in enumerate(('navy', 'navy', 'washi', 'plum')):
                    b = g.take(np.arange(len(g.F)) % 4 == k); h.add(b.move(5), look); h.add(b.flip().move(5), look)
        for t in a: h.add(loft([[f(q, t, x)+d*np.array([0, -np.sin(t), np.cos(t)]) for x, d in ((-26, -w), (26, -w), (26, w), (-26, w))] for q, w in ((0, 60), (1100, 46), (2960, 20))]), 'lacquer')
        h.add(cyl(130, 260, 24, 16, axis=0), 'brass')
def inside(h):
    q = lambda z, e=30: disc(float(_g(z))-TH-e, 64); hole = lambda x, y, w=900, d=800: rect(x-d/2, y-w/2, x+d/2, y+w/2); X = 330; D = {1: (X, -1150), 2: (X, 2250), 3: (X, -900)}; PO = (X, 950); way = lambda x, y: (x+WAY[0], y+WAY[1], x+WAY[2], y+WAY[3]); chute = (PO[0]+CHUTE[0], PO[1]+CHUTE[1], PO[0]+CHUTE[2], PO[1]+CHUTE[3])
    planks(h, q(3020), Z1, 'oakD', 330, 110); planks(h, q(5830).difference(rect(*way(*D[1]))).difference(rect(*chute)), Z2, 'oak', 380, 130); fl = q(8630).difference(rect(*way(*D[2]))).difference(rect(*chute)); planks(h, fl, Z3, 'pine', 420, 130)
    mats = rect(-2600, -2700, -250, 650).intersection(disc(3050)); [h.add(slab(mats.intersection(rect(-2600+i*1180, -2700+j*1120, -2600+(i+1)*1180-24, -2700+(j+1)*1120-24)), 50, 10), 'tatami', (0, 0, Z3+50)) for i in range(2) for j in range(3) if mats.intersects(rect(-2600+i*1180, -2700+j*1120, -2600+(i+1)*1180-24, -2700+(j+1)*1120-24).buffer(-60))]
    planks(h, disc(2020, 56).difference(rect(*way(*D[3]))), Z4, 'oakD', 340, 110); h.add(facing(lathe([(1700, 12390), (2100, 12390), (2100, 12450), (1700, 12450), (1700, 12390)], 40)), 'oakD')
    for i, (z, r) in enumerate(((Z2, 3200), (Z3, 3300), (Z4, 2250)), 1): Q = [way(*D[i])]+([chute] if i < 3 else []); beams(h, np.arange(-2, 3)*(r/2.7), r, z-235, (160, 210, 20), 'lacquer', Q); [frame_hole(h, a, z, 130 if i < 3 else 110, 'lacquer') for a in Q]
    for i, (z, zz) in enumerate(((Z1, Z2), (Z2, Z3), (Z3, Z4)), 1): x, y = D[i]; ladder(h, x, y, z, zz+1250, 600, 'lacquer'); n = 'Ladder_%d' % i; h.spot(n+'_Low', (LANE, y, z)); h.spot(n+'_High', (LANE, y, zz)); h.col('Trigger_'+n, (900, 700, zz-z), (x+300, y, (z+zz)/2))
    h.add(cyl(46, Z3+2300-Z1, 0, 12), 'brass', (*PO, (Z1+Z3+2300)/2)); h.add(cyl(150, 50, 14, 16), 'brass', (*PO, Z1+25)); h.spot('Pole_High', (LANE, PO[1], Z3)); h.spot('Pole_Mid', (LANE, PO[1], Z2)); h.spot('Pole_Low', (LANE, PO[1], Z1))
    for p in ((700, -300, Z2-150), (1480, 1600, Z3-150), (800, -1500, Z3-150), (800, 1500, Z4-600), (800, -1800, Z4-900), (300, 200, 14700)): lamp(h, p, 420, 150)
    # ---- the light room
    with h.at((-650, 150, Z1)):
        h.add(cyl(900, 260, 50, 32), 'lacquer', (0, 0, 130)); h.add(ring(880, 90, 110, 24, 32), 'brass', (0, 0, 310)); h.add(facing(lathe([(0, 340), (640, 350), (780, 700), (780, 1250), (560, 1720), (360, 1850), (0, 1860)], 32, ang=60)), 'jar'); h.add(cyl(420, 150, 30, 24), 'brass', (0, 0, 1900)); h.add(cyl(130, 700, 0, 12), 'brass', (0, 0, 2250)); h.add(torus(700, 40, 32, 7), 'brass', (0, 0, 480))
        for i in range(12): a = i*2.4; r = 150+34*i; h.add(ball(95+26*(i % 4), n=12, k=8), 'glow' if i % 3 else 'glowG', (r*np.cos(a), r*np.sin(a), 560+95*i))
        [h.add(cyl(34, 1560, 0, 8), 'brass', (830*np.cos(a), 830*np.sin(a), 1040)) for a in (.8, 2.4, 3.9, 5.5)]; h.spot('Fire', (0, 0, 1100)); h.spot('Task_Lamp', (LANE+650, 0, 0))
        h.add(cyl(200, 260, 24, 16, axis=0), 'brass', (900, 0, 260)); h.add(cyl(150, 270, 0, 16, axis=0), 'ink', (904, 0, 260))
    h.pivot('Gear', (-900, -1250, Z1+980)); h.pivot('Gear2', (-840, -1780, Z1+1500))
    with h.at((-900, -1250, Z1+980), node='Gear'): h.add(T.gear(560, 120, 18), 'brass'); h.add(cyl(90, 260, 14, 12, axis=0), 'iron')
    with h.at((-840, -1780, Z1+1500), node='Gear2'): h.add(T.gear(300, 120, 10), 'copper'); h.add(cyl(70, 240, 12, 12, axis=0), 'iron')
    h.add(box(150, 1300, 180, 20), 'iron', (-1060, -1250, Z1+90)); h.add(box(130, 170, 1500, 20), 'iron', (-1060, -1500, Z1+800))
    with h.at((-900, 1500, Z1)):
        T.shelf(h, 900, 3, 520, 460)
        for i in range(6):
            with h.at((30, -210+(i % 2)*420, 60+(i // 2)*520)): T.glowjar(h, 140, 340)
    h.spot('Task_Jars', (LANE, 1500, Z1))
    # ---- sorting room: pigeonholes round the back
    n, m, a0, a1, r1, zb, dz = 13, 6, 112, 248, 3080, Z2+120, 360
    for i in range(n+1): a = a0+(a1-a0)*i/n; c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); h.add(box(430, 34, m*dz+60, 8), 'oakD', ((r1-215)*c, (r1-215)*s, zb+m*dz/2), rz=a)
    for j in range(m+1): h.add(slab(Polygon(np.r_[arcpts(r1-20, a0-.6, a1+.6, 40), arcpts(r1-450, a1+.6, a0-.6, 40)]), 34, 6), 'oak', (0, 0, zb+j*dz+17))
    h.add(slab(Polygon(np.r_[arcpts(r1-10, a0-1, a1+1, 40), arcpts(r1-480, a1+1, a0-1, 40)]), 110, 16), 'lacquer', (0, 0, Z2+110))
    for i in range(n):
        for j in range(m):
            a = a0+(a1-a0)*(i+.5)/n
            with h.at(((r1-300)*np.cos(np.radians(a)), (r1-300)*np.sin(np.radians(a)), zb+j*dz+17), rz=a+180):
                k = R.integers(0, 6)
                for e in range(k): h.add(box(260, 26, R.uniform(170, 260), 0), ('paperW', 'paperB', 'paperP', 'kraft', 'red')[R.integers(0, 5)], (0, -190+e*62+R.uniform(-8, 8), 118), rx=R.uniform(-7, 7), grain=0)
                h.add(box(14, 150, 44, 0), 'brass', (132, 0, -17))
    with h.at((-650, 0, Z2)):
        h.add(box(760, 3000, 130, 24), 'lacquer', (0, 0, 760)); h.add(box(560, 3040, 40, 10), 'rubber', (0, 0, 840)); [h.add(cyl(70, 600, 10, 12, axis=0), 'steel', (0, y, 810)) for y in (-1500, 1500)]; [h.add(box(110, 110, 700, 14), 'oakD', (x, y, 350)) for x in (-280, 280) for y in (-1300, 0, 1300)]; [h.add(box(200, 290, 18, 0), ('paperW', 'paperB', 'paperP')[i % 3], (R.uniform(-150, 150), -1200+i*330, 870), rz=R.uniform(-30, 30)) for i in range(8)]
        h.add(facing(lathe([(120, 0), (150, 0), (420, 520), (380, 520), (120, 30)], 20)), 'brass', (0, -900, 1420)); h.add(cyl(130, 900, 0, 14), 'brass', (0, -900, 1000+0)) if 0 else h.add(cyl(135, 420, 10, 14), 'brass', (0, -900, 1230)); h.add(cyl(190, 700, 0, 14), 'jar', (0, -900, 2290)); h.spot('Task_Sort', (LANE+650, -300, 0))
    for y, a in ((-2350, 0), (-1950, 60)):
        with h.at((-1300 if a else -700, y, Z2), rz=a): T.mailbag(h)
    h.spot('Task_Bags', (LANE, -2300, Z2))
    # ---- stamping room, hammocks
    with h.at((-900, -350, Z3+50)):
        h.add(box(900, 1500, 110, 20), 'oak', (0, 0, 720)); [h.add(box(110, 110, 670, 14), 'oakD', (x, y, 335)) for x in (-340, 340) for y in (-620, 620)]
        for s in (-1, 1): h.add(cyl(60, 1350, 10, 12), 'iron', (0, 330+s*330, 1450))
        h.add(box(300, 900, 190, 40), 'plum', (0, 330, 2120)); h.add(box(520, 760, 70, 14), 'iron', (0, 330, 810)); h.pivot('Stamp', (0, 330, 1500))
        with h.at((0, 330, 1500), node='Stamp'): h.add(cyl(75, 1150, 0, 12), 'steel', (0, 0, 420)); h.add(cyl(230, 240, 30, 22), 'brass', (0, 0, -120)); h.add(cyl(200, 40, 8, 22), 'red', (0, 0, -260)); h.add(torus(330, 34, 24, 7), 'red', (0, 0, 960)); [h.add(cyl(24, 640, 0, 7, axis=k), 'iron', (0, 0, 960)) for k in (0, 1)]
        with h.at((100, -420, 775), rz=12): T.letters(h)
        h.add(cyl(130, 60, 12, 16), 'ink', (240, -60, 805)); h.add(cyl(110, 66, 8, 16), 'red', (240, -60, 806)); h.spot('Task_Stamp', (LANE+900, 330, -50))
    with h.at((-300, -1500, Z3+50)): T.stool(h, 380, 'indigo')
    h.add(cyl(620, 120, 24, 36, axis=0), 'lacquer', (-2330, 1300, 10350)); h.add(cyl(540, 140, 10, 36, axis=0), 'cream', (-2325, 1300, 10350)); [h.add(box(20, 30, 90, 4), 'ink', (-2250, 1300+450*np.sin(t), 10350+450*np.cos(t)), rx=-np.degrees(t)) for t in np.arange(12)*np.pi/6]
    for n_, L, w, ln in (('Clock_Hour', 280, 46, 0), ('Clock_Minute', 420, 30, 1)):
        h.pivot(n_, (-2240+ln*22, 1300, 10350))
        with h.at((-2240+ln*22, 1300, 10350), node=n_): h.add(box(16, w, L, 5), 'ink' if ln else 'plum', (0, 0, L/2-40))
    with h.at((-2300, 1250, Z3)):
        T.shelf(h, 1500, 2, 460, 400)
        for j in range(2):
            y = -680
            while y < 600: w = R.uniform(50, 110); hh = R.uniform(250, 370); h.add(box(270, w, hh, 8), ('plum', 'indigo', 'moss', 'red', 'cream', 'gold')[R.integers(0, 6)], (30, y+w/2, 60+j*460+hh/2)); y += w+8
        with h.at((0, 300, 980)): T.glowjar(h, 130, 300)
    for y, z, look in ((-2050, 10400, 'indigo'), (-2050, 11250, 'plum')):
        x = -900; t = np.linspace(-1, 1, 13); g = grid(np.stack([[(x+e*(330-120*abs(u)**3)*1.0, y+u*820, z-360*(1-u*u)+(90*(1-abs(u)**3) if abs(e) == 1 else 0)) for e in (-1, -.5, 0, .5, 1)] for u in t]), ang=70); g = g if g.fn()[:, 2].mean() > 0 else g.flip(); h.add(puff(g, 9), look, grain=1); h.add(puff(g.flip(), 9), look, grain=1); [h.add(pipe([(x, y+s*820, z), (x, y+s*(1010 if s > 0 else 760), z+130)], 16, 5), 'rope') for s in (-1, 1)]; h.add(ball(210, 130, 90, 12, 7), 'cream', (x, y+560, z-110))
    h.add(cyl(70, 3300, 10, 10), 'lacquer', (-900, -1020, Z3+1650)); h.spot('Task_Hammock', (LANE, -2000, Z3))
    # ---- watch room
    h.add(cyl(110, 900, 16, 12), 'lacquer', (-150, 1330, Z4+450)); h.pivot('SteeringWheel', (-150, 1130, Z4+950))
    with h.at((-150, 1130, Z4+950), node='SteeringWheel'):
        h.add(ring(430, 60, 70, 18, 32, axis=1), 'plum'); h.add(cyl(110, 170, 20, 16, axis=1), 'brass'); [h.add(cyl(26, 370, 6, 8), 'brass', rot(0, a, 0)@[0, 0, 230], ry=a) for a in np.arange(5)*72]
    h.spot('Task_Helm', (LANE, 1000, Z4)); h.add(facing(lathe([(0, 0), (330, 0), (300, 70), (90, 140), (70, 600), (0, 600)], 18)), 'oakD', (-900, 100, Z4)); h.pivot('Globe', (-900, 100, Z4+1080))
    with h.at((-900, 100, Z4+1080), rx=20, node='Globe'): h.add(ball(420, n=24, k=14), 'navy'); [h.add(torus(424, 9, 32, 5, axis=k), 'brass') for k in (0, 1)]; [T.star(h, *(B@np.array([418, 0, 0])), 46, 'gold', 26) if 0 else h.add(ball(20, n=6, k=5), 'gold', B@np.array([420, 0, 0])) for B in (rot(0, b, c) for b, c in zip(R.uniform(-60, 60, 26), R.uniform(0, 360, 26)))]
    h.add(torus(520, 30, 32, 7, -80, 170, axis=1), 'brass', (-900, 100, Z4+1080)); h.pivot('Telescope', (-650, -950, Z4+1150))
    [h.add(pipe([(-650, -950, Z4+1120), (-650+420*np.cos(a), -950+420*np.sin(a), Z4)], 26, 6), 'oakD') for a in (.4, 2.5, 4.6)]
    with h.at((-650, -950, Z4+1150), rx=-28, rz=180, node='Telescope'): h.add(cyl(110, 700, 14, 14, axis=1), 'plum', (0, 250, 0)); h.add(cyl(85, 500, 10, 14, axis=1), 'brass', (0, -300, 0)); h.add(cyl(60, 160, 10, 12, axis=1), 'ink', (0, -600, 0)); h.add(ring(125, 24, 80, 8, 16, axis=1), 'brass', (0, 590, 0)); h.add(cyl(100, 12, 0, 14, axis=1), 'water', (0, 600, 0))
    for n, z, r in (('Floor1', Z1, 2230), ('Floor2', Z2, 3180), ('Floor3', Z3, 3270), ('Floor4', Z4, 2000)): w = np.sqrt(r*r-LANE*LANE); h.col(n, (1500, 2*w, 130), (LANE, 0, z-65)); [h.col('Wall%s_%s' % (n[-1], 'FR'[s < 0]), (1500, 100, 2500), (LANE, s*(w+50), z+1250)) for s in (-1, 1)]
def build():
    fresh()
    h = House('Yobinto')
    for y, n in ((3000, 'F'), (-3000, 'R')):
        for s, k in ((1, 'R'), (-1, 'L')):
            p = h.pivot('Steer_'+k, (s*TRACK, y, RAD)) if n == 'F' else 'Body'; w = h.pivot('Wheel_'+n+k, (s*TRACK, y, RAD), p)
            with h.at((s*TRACK, y, RAD), rz=0 if s > 0 else 180, node=w): wheel(h)
    carriage(h); wall(h); doors(h); top(h); tail(h)
    with h.at(zone='int'): inside(h)
    return h
OPEN = {'Door_F': ((0, 0, 1), 128, 0), 'Door_R': ((0, 0, 1), -128, 0), 'Hatch': ((0, 0, 1), 178, 0)}
