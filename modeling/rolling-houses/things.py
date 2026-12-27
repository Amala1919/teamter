"""Loose cargo and furniture shared by the two houses. Each function draws round the origin, standing on z=0."""
from lib import *
def log(h, x, y, z, l=700, r=85, a=0, look='bark'):
    with h.at((x, y, z), rz=a): h.add(facing(lathe([(0, -l/2), (r, -l/2), (r*1.04, 0), (r*.97, l/2), (0, l/2)], 9, axis=0)), look, grain=0); [h.add(cyl(r*.93, 12, 0, 9, axis=0), 'cut', (s*(l/2+1), 0, 0)) for s in (-1, 1)]
def firewood(h):
    for x, z in ((-90, 90), (90, 90), (0, 245)): log(h, 0, x, z, 620)
    h.add(torus(215, 18, 14, 5, axis=0), 'rope', (0, 0, 160))
def sack(h, look='linen', mark='粉'):
    m = lathe([(0, 0), (215, 10), (285, 120), (290, 300), (235, 470), (120, 560), (95, 610), (165, 690), (120, 700), (0, 660)], 16, ang=60); V = m.V*[1, .82, 1]; h.add(outward(Mesh(V, m.F)), look, grain=2); h.add(torus(100, 20, 12, 5), 'rope', (0, 0, 605))
    if mark: h.add(board(glyph(mark, 210), 22), 'ink', (296, 0, 270))
def steamer(h, n=3, lid=True, buns=False):
    for i in range(n): h.add(ring(330, 34, 170, 14, 20), 'bamboo', (0, 0, 85+i*176)); h.add(ring(342, 16, 40, 5, 20), 'bambooD', (0, 0, 40+i*176)); h.add(cyl(306, 16, 0, 16), 'bambooD', (0, 0, 30+i*176))
    t = n*176
    if lid: h.add(facing(lathe([(0, 96), (190, 84), (320, 30), (345, 0), (0, 0)][::-1], 20)), 'bamboo', (0, 0, t)); h.add(torus(48, 15, 10, 5, axis=0), 'bambooD', (0, 0, t+118))
    if buns:
        for a in range(5): bun(h, 180*np.cos(a*1.257), 180*np.sin(a*1.257), t-70)
        bun(h, 0, 0, t-70)
def bun(h, x=0, y=0, z=0, r=88): h.add(ball(r, r, r*.78, 12, 7), 'bun', (x, y, z+r*.6)); h.add(cyl(r*.16, 8, 0, 6), 'red', (x, y, z+r*1.36))
def pail(h): h.add(facing(lathe([(0, 0), (190, 0), (240, 380), (205, 380), (165, 50), (0, 50)], 14)), 'cedar', grain=2); h.add(torus(208, 16, 16, 5), 'copper', (0, 0, 110)); h.add(torus(232, 16, 16, 5), 'copper', (0, 0, 310)); h.add(cyl(200, 12, 0, 14), 'water', (0, 0, 330)); h.add(torus(230, 14, 12, 5, 0, 180, axis=0), 'iron', (0, 0, 380))
def crate(h, s=520, look='kraft', string=True, mark=None):
    h.add(box(s, s*1.15, s*.8, 20), look, (0, 0, s*.4))
    if string: h.add(box(s*1.03, 34, s*.83, 5), 'cord', (0, 0, s*.4)); h.add(box(34, s*1.18, s*.83, 5), 'cord', (0, 0, s*.4)); h.add(box(8, 150, 100, 0), 'paperW', (s/2+4, s*.3, s*.52)); h.add(box(8, 60, 60, 0), 'red', (s/2+9, s*.36, s*.55))
def letters(h, look='paperW'):
    for i in range(9): h.add(box(330, 470, 26, 0), ('paperW', 'paperB', 'paperP')[i % 3], (R.uniform(-12, 12), R.uniform(-14, 14), 14+i*30), rz=R.uniform(-4, 4))
    h.add(box(350, 40, 290, 6), 'cord', (0, 0, 142)); h.add(box(40, 490, 290, 6), 'cord', (0, 0, 142)); h.add(cyl(52, 14, 4, 12), 'red', (0, 0, 292))
def mailbag(h): m = lathe([(0, 0), (240, 15), (300, 150), (285, 380), (210, 560), (225, 640), (190, 640), (170, 560), (0, 520)], 14, ang=60); h.add(outward(Mesh(m.V*[1, .85, 1], m.F)), 'canvas', grain=2); h.add(torus(216, 20, 14, 5), 'rope', (0, 0, 566)); h.add(box(20, 250, 170, 6), 'plum', (282, 0, 300)); star(h, 295, 0, 300, 62)
def star(h, x, y, z, r, look='brass', t=16, k=5):
    a = np.radians(90+np.arange(2*k)*180/k); q = np.where(np.arange(2*k) % 2, .45, 1)*r; h.add(board(Polygon(np.c_[q*np.cos(a), q*np.sin(a)]), t), look, (x+t/2, y, z))
def glowjar(h, r=170, s=420):
    h.add(cyl(r*.95, 50, 10, 16), 'brass', (0, 0, 25)); h.add(facing(lathe([(0, 50), (r, 60), (r*1.05, s*.5), (r*.8, s*.85), (r*.55, s*.95), (0, s*.95)], 16)), 'jar'); h.add(cyl(r*.6, 70, 10, 14), 'brass', (0, 0, s*.98)); h.add(torus(r*.5, 13, 12, 5, 0, 180, axis=0), 'brass', (0, 0, s*1.03))
    for x, y, z, q in ((0, 40, .3, .36), (-50, -50, .52, .27), (55, -10, .66, .2)): h.add(ball(r*q, n=10, k=6), 'glow', (x*r/170, y*r/170, z*s))
def barrel(h, r=330, s=800, look='cedar'):
    h.add(facing(lathe([(0, 0), (r*.86, 0), (r, s*.5), (r*.86, s), (r*.76, s), (r*.76, s-40), (0, s-40)], 20)), look, grain=2)
    for z, q in ((.12, .92), (.33, 1.0), (.67, 1.0), (.88, .92)): h.add(ring(r*q+12, 14, 60, 4, 20), 'iron', (0, 0, z*s))
def stool(h, z=430, look='oak'):
    h.add(cyl(210, 60, 14, 16), look, (0, 0, z-30)); [h.add(cyl(26, z-50, 5, 7), 'oakD', (130*np.cos(a), 130*np.sin(a), (z-50)/2)) for a in (.5, 2.6, 4.7)]
def shelf(h, w, n, dz=430, dep=330, look='oakD'):
    for s in (-1, 1): h.add(box(dep, 50, n*dz+40, 10), look, (0, s*w/2, (n*dz+40)/2))
    for i in range(n+1): h.add(box(dep, w, 40, 8), look, (0, 0, 40+i*dz))
def gear(r, t, n=16, bore=.28):
    a = np.radians(np.arange(n*4)*90/n); q = np.where(np.arange(n*4) % 4 < 2, r, r*.84); g = Polygon(np.c_[q*np.cos(a), q*np.sin(a)]).difference(disc(r*bore, 16))
    for k in range(5): g = g.difference(moved(disc(r*.17, 10), r*.55*np.cos(k*1.2566), r*.55*np.sin(k*1.2566)))
    m = board(g, t, 6); return m.shift((t/2, 0, 0))
PROPS = dict(Firewood=firewood, FlourSack=sack, Steamer=lambda h: steamer(h, 2), Pail=pail, Parcel=crate, Letters=letters, MailBag=mailbag, GlowJar=glowjar)
