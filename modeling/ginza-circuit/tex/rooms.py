"""Shop and office rooms behind the windows, rendered with Cycles.
python3 rooms.py [names] [--spp 96] [--scale 1] [--threads 1]   renders into the cache; python3 rooms.py --sheet   packs rooms.jpg, rooms_z.jpg, rooms.json"""
import sys, time
from furn import *
import rooms_layout as RL
CL = RL.cells(); ROOM = {}; H_ = 'shippori-mincho-b1-800'
def room(fn): ROOM[fn.__name__] = fn; return fn
def base(R, floor='wood', ftile=1.5, fcol=(1, 1, 1), wall='#cfc4b2', ceil='#e9e6df', back=None, frough=.35, skirt='#3a2c20', noise=.05):
    f = R.mat('floor', fcol, frough, img=floor, tile=ftile) if floor else R.mat('floor', fcol, frough, noise=.12, nscale=3); w = R.mat('wall', wall, .8, noise=noise, nscale=2.5) if isinstance(wall, str) and wall[0] == '#' else R.mat('wall', (1, 1, 1), .6, img=wall, tile=2.4); c = R.mat('ceil', ceil, .9); b = back and (R.mat('back', back, .7, noise=noise, nscale=2) if back[0] == '#' else R.mat('back', (1, 1, 1), .5, img=back, tile=2.4)); R.shell(f, w, c, b, R.c(skirt, .5) if skirt else None)
def downs(R, nx, ny, p=26, col=SOFT, y0=.8, y1=None, angle=80):
    for i in range(nx):
        for j in range(ny): R.down((i+.5)/nx*R.w-R.w/2, y0+((y1 or R.d-.7)-y0)*(j/max(ny-1, 1)), p, col, angle)
@room
def jeweller(R):
    base(R, 'stone_warm', 2.4, wall='#4c5a63', ceil='#e6e0d4', back='#33434e', skirt='#c0a368'); br = R.c((.80, .62, .32), .22, 1.); vel = R.c('#1c2a3a', .95); iv = R.c('#efe8dc', .7); pearl = R.mat('pearl', '#f3e9e2', .18, coat=1.); wood = R.mat('dkwood', (.55, .45, .40), .3, img='wood', tile=1.5); r = R.rng
    for x0, x1 in ((-2.05, -.75), (.75, 2.05)): z = showcase(R, x0, x1, 2.3, 2.85, 1.0, wood, power=9); [busts(R, x, 2.60, z, .16, vel, pearl, br, k) for k, x in enumerate(np.linspace(x0+.2, x1-.2, 5))]
    z = showcase(R, -.6, .6, 3.2, 3.7, 1.0, wood, power=9); [R.box(x-.05, 3.35, z, x+.05, 3.45, z+.05, iv) for x in np.linspace(-.5, .5, 7)]; [R.lathe(x, 3.40, z+.075, [(.010, -.003), (.012, 0), (.010, .003)], br, 14) for x in np.linspace(-.5, .5, 7)]
    for x in (-1.75, -1.05, 1.05, 1.75):                       # lit niches in the back wall
        R.box(x-.30, 4.80, 1.0, x+.30, 4.99, 1.03, br); R.box(x-.30, 4.80, 2.35, x+.30, 4.99, 2.38, br); [R.box(x+s*.30-.012, 4.80, 1.0, x+s*.30+.012, 4.99, 2.38, br) for s in (-1, 1)]; R.quad([(x-.29, 4.985, 1.03), (x+.29, 4.985, 1.03), (x+.29, 4.985, 2.35), (x-.29, 4.985, 2.35)], R.c('#e8dcc8', .8)); R.strip(x-.27, 4.83, 2.33, x+.27, 4.83, 2.33, 7, SOFT, .01); busts(R, x, 4.90, 1.03, .24, iv, pearl, br, int(x*10)+30); R.box(x-.29, 4.82, 1.66, x+.29, 4.98, 1.672, R.c((.7, .7, .72), .1, 1.)); busts(R, x-.10, 4.90, 1.672, .15, vel, pearl, br, int(x*10)+50); busts(R, x+.12, 4.90, 1.672, .12, vel, pearl, br, int(x*10)+70)
    framed(R, 0, 4.99, 1.95, .62, .62, textpic('shirashio', 640, 640, (20, 34, 48), [(320, 300, 'SHIRASHIO', 'cinzel-400', 74, (240, 232, 218)), (320, 400, '白汐', 'shippori-mincho-b1-700', 60, (240, 232, 218))]), '#b99a58', mat=False)
    for x in (-1.7, -.55, .55, 1.7):                           # window display close to the glass
        h = .95 if abs(x) > 1 else .78; R.box(x-.22, .42, 0, x+.22, .82, h, iv); busts(R, x, .62, h, .30, vel if abs(x) > 1 else R.c('#5a1c26', .95), pearl, br, int(x*7)+90); R.down(x, .45, 30, SOFT, 34, to=(x, .62, h))
    for x in (-1.1, 1.1): chair(R, x, 1.95, math.pi, R.c('#7d8f98', .9), br)
    pendant(R, 0, 2.6, 2.55, .30, iv, SOFT, 45, 9, form='ball'); downs(R, 4, 3, 20, SOFT, 1.4)
def busts(R, x, y, z, s, m, pearl, br, seed=0):
    """neck form with a string of pearls, s = height"""
    A = np.arange(20)*P2/20; g = np.random.default_rng(abs(seed)); R.loft([np.c_[x+np.cos(A)*a*s, y+np.sin(A)*b*s, np.full(20, z+t*s)] for t, a, b in ((0, .36, .20), (.05, .42, .24), (.38, .40, .20), (.55, .24, .15), (.68, .145, .13), (.95, .13, .12), (1., .11, .10))], m); n = 26; kind = g.integers(3); rr = (.020, .013, .009)[kind]*s/.3*1.0; lo = (.30, .36, .22)[kind]
    for i in range(n+1): t = math.pi*i/n; px = x+math.cos(t)*.20*s*(1+.25*math.sin(t)); pz = z+(.64-lo*math.sin(t))*s; f = np.interp((pz-z)/s, [.05, .38, .55, .68], [.24, .20, .15, .13])*s; py = y-f*math.sqrt(max(1-((px-x)/(.42*s))**2, .15))-rr*.6; R.ball(px, py, pz, rr*(.8+.35*math.sin(t)), pearl if kind != 1 else br, 10)
@room
def bags(R):
    base(R, 'wood', 1.5, (.75, .62, .55), wall='#c9b79f', back='#b59f84'); oak = R.mat('oak', (.80, .72, .66), .4, img='wood', tile=1.5); cols = ['#7a3b1e', '#1a1a1c', '#a8642c', '#8a1f24', '#2c3d2f', '#d8c3a0', '#33415c', '#5a2f22']; M = [R.mat(f'lea{i}', c, .38, noise=.10, nscale=18, bump=.15, coat=.15) for i, c in enumerate(cols)]; r = R.rng; k = 0
    for x0, x1 in ((-2.25, -.85), (-.70, .70), (.85, 2.25)):
        for z in shelf(R, x0, x1, 4.98, .38, .55, 2.65, 4, oak, SOFT, 9, R.c('#e2d4bd', .8)):
            for x in np.linspace(x0+.24, x1-.24, 3): bag(R, x, 4.80, z, r.uniform(.26, .36), M[k % 8], r.uniform(-.25, .25), k % 3); k += 1 if r.random() < .8 else 3
    for s in (-1, 1):
        for z in side_shelf(R, s, 1.6, 4.2, .34, .55, 2.65, 4, oak, SOFT, 9, R.c('#e2d4bd', .8)):
            for y in np.linspace(1.9, 3.9, 5): bag(R, s*2.22, y, z, r.uniform(.25, .34), M[r.integers(8)], -s*math.pi/2+r.uniform(-.3, .3), r.integers(3))
    table(R, 0, 2.7, 1.9, .85, .80, oak, R.c('#2a1c14', .4)); [bag(R, x, 2.7+r.uniform(-.12, .12), .80, .34, M[i], r.uniform(-.3, .3), i % 3) for i, x in enumerate((-.65, -.1, .55))]
    for i, x in enumerate((-1.75, -.6, .6, 1.75)): h = (.75, .45, .60, .90)[i]; R.box(x-.27, .40, 0, x+.27, .90, h, R.c('#efe6d6', .6)); bag(R, x, .65, h, .42, M[(i*3+1) % 8], .2*(-1)**i, i % 3); R.down(x, .5, 32, SOFT, 36, to=(x, .65, h))
    plant(R, -2.05, 1.15, 1.5, seed=3); downs(R, 3, 3, 26, SOFT, 1.7)
@room
def shoes(R):
    base(R, 'stone_light', 2.4, (.8, .76, .72), wall='#e4d8c6', back='#dccdb6'); wh = R.c('#f2ece2', .5); br = R.c((.80, .62, .32), .25, 1.); cols = ['#8a1c22', '#151517', '#7a4424', '#d9b48a', '#22365a', '#e9e4da', '#b8763a', '#40302a']; M = [R.mat(f'sh{i}', c, .22, coat=.6) for i, c in enumerate(cols)]; r = R.rng; k = 0
    for x0, x1 in ((-2.25, -.1), (.1, 2.25)):
        for z in shelf(R, x0, x1, 4.98, .32, .5, 2.7, 6, wh, SOFT, 7, R.c('#efe4d2', .8)):
            for x in np.arange(x0+.14, x1-.1, .30): kd = k % 3; [shoe(R, x+s*.045, 4.80, z, .12*s, M[(k*5) % 8], kd if z < 2 else kd % 2) for s in (-1, 1)]; k += 1
    for s in (-1, 1):
        for z in side_shelf(R, s, 1.4, 4.3, .30, .5, 2.7, 6, wh, SOFT, 7, R.c('#efe4d2', .8)):
            for y in np.arange(1.55, 4.2, .32): shoe(R, s*2.24, y, z, -s*math.pi/2+.4*s, M[r.integers(8)], r.integers(2)); shoe(R, s*2.24, y+.09, z, -s*math.pi/2+.3*s, M[r.integers(8)], 0)
    sofa(R, 0, 2.9, 0, 1.9, R.mat('velv', '#7c3a3a', .95), br); [shoe(R, .75+.1*s, 2.25, 0, .3, M[1], 1) for s in (-1, 1)]; R.box(-1.2, 1.9, 0, -.8, 2.2, .12, R.c('#c9482c', .6)); R.box(-1.18, 1.9, .12, -.82, 2.18, .24, R.c('#efe8dc', .6))
    for i, x in enumerate((-1.8, -1.1, -.4, .4, 1.1, 1.8)): h = (.9, .6, .4, .5, .75, 1.0)[i]; R.lathe(x, .62, 0, [(.001, 0), (.17, 0), (.17, h), (.001, h)], wh, 32); [shoe(R, x+s*.055, .62, h, .35+.15*s, M[(i*3) % 8], (0, 1, 0, 2, 0, 1)[i]) for s in (-1, 1)]; R.down(x, .5, 24, SOFT, 32, to=(x, .62, h))
    downs(R, 3, 3, 26, SOFT, 1.7)
@room
def kimono_(R):
    base(R, None, 1, '#8f8a55', wall='#d9d2c4', ceil='#cfc2ae', back='#e4dccb', frough=.9, skirt='#4a3220'); wd = R.mat('hinoki', (.95, .85, .70), .45, img='wood', tile=1.5); dk = R.mat('dkw', (.35, .28, .24), .35, img='wood', tile=1.5); C = [('k_blue', (24, 44, 84), [(200, 215, 232), (240, 240, 245), (120, 160, 205), (225, 150, 160)]), ('k_red', (150, 30, 38), [(235, 190, 110), (250, 235, 215), (240, 200, 90), (245, 170, 170)]), ('k_pale', (226, 214, 196), [(140, 170, 140), (190, 80, 90), (90, 120, 160), (220, 170, 90)]), ('k_black', (18, 16, 20), [(200, 170, 100), (190, 60, 70), (230, 220, 210), (90, 130, 110)])]; K = [R.mat(n, (1, 1, 1), .55, img=kimono_cloth(n, b, m), uv=True) for n, b, m in C]
    kimono(R, -1.35, .95, .38, K[0], dk, ry=.18); kimono(R, 1.35, .95, .38, K[1], dk, ry=-.18); kimono(R, -.95, 4.6, .55, K[2], dk); kimono(R, .95, 4.6, .55, K[3], dk); r = R.rng
    R.box(-2.4, 1.9, 0, 2.4, 4.98, .28, wd); R.box(-2.4, 1.9, .28, 2.4, 4.98, .30, R.mat('tatami', '#a8a27a', .9, noise=.10, nscale=60, stretch=(1, 14, 1))); [R.box(x-.02, 1.92, .30, x+.02, 4.98, .303, R.c('#23301f', .9)) for x in (-1.2, 0, 1.2)]; bolts = ['#8a2432', '#2b4a6e', '#d9c7a4', '#5a7a5a', '#c98a9a', '#3a2a4a', '#d8a13a', '#e9e2d4', '#7a4a2a']
    for s in (-1, 1):
        for z in side_shelf(R, s, 2.2, 4.7, .42, .34, 2.4, 5, wd, WARM, 5):
            for y in np.arange(2.30, 4.62, .085): R.tube([(s*2.02, y, z+.036), (s*2.36, y, z+.036)], .035, R.c(bolts[r.integers(9)], .7), 12)
    R.box(-.75, 2.5, .30, .75, 3.2, .62, dk)
    for i in range(5): R.tube([(-.55+i*.12, 2.6, .66), (-.55+i*.12, 3.0, .66)], .036, R.c(bolts[(i*2) % 9], .7), 14)
    R.add(R.c('#b02a3a', .6), [(.1, 2.55, .626), (.62, 2.60, .626), (.60, 3.1, .626), (.08, 3.05, .626)], [(0, 1, 2, 3)]); framed(R, 0, 4.98, 2.15, .36, 1.1, textpic('scroll', 360, 1100, (238, 230, 212), [(180, 330, '花', 'yuji-boku-400', 250, (24, 20, 18)), (180, 640, '鳥', 'yuji-boku-400', 250, (24, 20, 18))]), '#7a6038', mat=False)
    for x in (-1.1, 1.1): R.box(x-.17, 3.4, 2.7, x+.17, 3.74, 3.05, R.mat('andon', '#ffd9a0', glow=6.)); R.light('POINT', (x, 3.57, 2.6), 40, WARM, .15); [R.box(x+a-.008, 3.39, 2.68, x+a+.008, 3.40, 3.07, dk) for a in (-.17, 0, .17)]; R.cyl(x, 3.57, 3.05, 3.6, .006, dk, 6)
    for x in (-1.35, 1.35): R.down(x, .35, 60, SOFT, 60, to=(x, .95, 1.0))
    downs(R, 3, 2, 22, WARM, 2.2, 4.0)
ROOM['kimono'] = ROOM.pop('kimono_')
@room
def stationery(R):
    base(R, 'wood', 1.5, (.95, .85, .75), wall='#ece6d8', back='#e4dccb'); ok = R.mat('oak', (.95, .88, .80), .45, img='wood', tile=1.5); r = R.rng; C = ['#d9482c', '#2b5a8a', '#e8b83a', '#3a7a5a', '#f1ede2', '#1f2a44', '#c97a8a', '#8a8f96', '#6a4a8a']
    for k, z in enumerate(shelf(R, -2.3, 2.3, 4.98, .34, .45, 2.75, 6, ok, NEUT, 8, R.c('#f3eee2', .8))):
        if k < 2: boxes(R, -2.25, 2.25, 4.95, z, .30, .28, 10+k, C)
        elif k < 4: books(R, -2.25, 2.25, 4.95, z, .28, .2, 20+k, 1., ['#e9e2d2', '#d9482c', '#2b5a8a', '#1f2a44', '#e8b83a', '#3a7a5a', '#f4f0e6'])
        else: [R.lathe(x, 4.82, z, [(.001, 0), (.045, 0), (.05, .12), (.042, .12), (.001, .02)], R.c(C[r.integers(9)], .4), 14) for x in np.arange(-2.2, 2.2, .16)]
    for s in (-1, 1):
        for z in side_shelf(R, s, 1.5, 4.4, .3, .45, 2.75, 6, ok, NEUT, 8):
            for y in np.arange(1.6, 4.3, .15): h = r.uniform(.02, .16); R.box(*sorted((s*2.15, s*2.36))[:1], y, z, sorted((s*2.15, s*2.36))[1], y+.13, z+h, R.c(C[r.integers(9)], .6))
    for y, w in ((2.0, 2.6), (3.35, 2.6)):
        table(R, 0, y, w, .85, .82, ok, R.c('#2c2a28', .4)); R.box(-w/2+.1, y-.38, .25, w/2-.1, y+.38, .28, ok); boxes(R, -w/2+.15, w/2-.15, y+.3, .28, .35, .5, int(y*9), C)
        for i in range(13): x = -w/2+.12+i*(w-.24)/12; [R.box(x-.075, yy-.10, .82, x+.075, yy+.10, .82+r.uniform(.01, .11), R.c(C[r.integers(9)], .55)) for yy in (y-.24, y+.02)]; R.lathe(x, y+.28, .82, [(.001, 0), (.035, 0), (.035, .10), (.03, .10), (.001, .01)], R.c((.7, .7, .7), .3, 1.), 12); [R.tube([(x+.01*math.cos(t), y+.28+.01*math.sin(t), .84), (x+.03*math.cos(t), y+.28+.03*math.sin(t), .99)], .004, R.c(C[int(t*3) % 9], .4), 5) for t in np.linspace(0, 6, 7)]
    for i, x in enumerate((-1.7, -.85, 0, .85, 1.7)):
        h = (.8, .5, .65, .45, .85)[i]; R.box(x-.26, .40, 0, x+.26, .86, h, R.c('#f4f0e6', .7)); [R.box(x-.14+.01*q, .52, h+.03*q, x+.12+.01*q, .72, h+.03*q+.028, R.c(C[(i*2+q) % 9], .5)) for q in range(4)]; R.tube([(x+.17, .55, h+.01), (x+.20, .74, h+.02)], .008, R.c('#101a30', .2), 10); R.down(x, .5, 22, NEUT, 34, to=(x, .62, h))
    for x in (-1., 1.): pendant(R, x, 2.7, 2.45, .24, R.c('#23463c', .4), SOFT, 40)
    downs(R, 4, 3, 22, NEUT, 1.4)
@room
def watches(R):
    base(R, 'stone_dark', 2.4, (1.6, 1.5, 1.5), wall='#23282c', ceil='#3a3c3e', back='#1b2430', skirt='#8a7440', frough=.12); br = R.c((.80, .62, .32), .2, 1.); st = R.c((.62, .63, .65), .18, 1.); blk = R.mat('lac', '#0f1114', .15, coat=1.); iv = R.c('#e9e2d4', .8); dials = [R.c(c, .3) for c in ('#0e2238', '#f1eee6', '#13281f', '#1a1a1a', '#6a1c22')]; straps = [R.c(c, .7) for c in ('#5a3018', '#141414', '#1d2b45')]; r = R.rng
    def watch(x, y, z, s=1., k=0):
        R.lathe(x, y, z, [(.034*s, 0), (.030*s, .055*s)], iv, 20); a = np.linspace(-.6, math.pi+.6, 14); n = 10
        R.add(straps[k % 3] if k % 2 else st, np.array([(x+w*.010*s, y-.036*s*math.sin(t), z+.028*s+.045*s*math.cos(t)+.02*s) for t in a for w in (-1, 1)]), [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(13)]); c = np.array([x, y-.040*s, z+.048*s]); A = np.arange(24)*P2/24
        for rr, dy, m in ((.021, 0, br if k % 3 == 0 else st), (.0185, -.0045, dials[k % 5])): R.add(m, np.vstack([np.c_[c[0]+rr*s*np.cos(A), np.full(24, c[1]+dy*s-.004*s), c[2]+rr*s*np.sin(A)], np.c_[c[0]+rr*s*np.cos(A), np.full(24, c[1]+.008*s), c[2]+rr*s*np.sin(A)]]), [tuple(range(24))]+[(i, 24+i, 24+(i+1) % 24, (i+1) % 24) for i in range(24)])
        h = R.c('#f4f2ea', .3); [R.tube([(c[0], c[1]-.010*s, c[2]), (c[0]+L*s*math.cos(t), c[1]-.010*s, c[2]+L*s*math.sin(t))], .0009*s, h, 4) for L, t in ((.015, 1.1), (.010, 2.6))]
    for x0, x1 in ((-2.1, -.75), (-.6, .6), (.75, 2.1)):
        z = showcase(R, x0, x1, 2.5, 3.0, 1.02, blk, power=10); [watch(x, 2.72, z, 1.6, k) for k, x in enumerate(np.linspace(x0+.12, x1-.12, 7))]
        R.box(x0, 4.80, .9, x1, 4.99, 2.5, blk); R.quad([(x0+.05, 4.79, .95), (x1-.05, 4.79, .95), (x1-.05, 4.79, 2.45), (x0+.05, 4.79, 2.45)], R.c('#d9cbb0', .9))
        for zz in (.97, 1.35, 1.73, 2.11): R.box(x0+.05, 4.62, zz, x1-.05, 4.79, zz+.012, st); R.strip(x0+.08, 4.64, zz+.34, x1-.08, 4.64, zz+.34, 5, SOFT, .008); [watch(x, 4.70, zz+.012, 2.0, int(zz*10)+k) for k, x in enumerate(np.linspace(x0+.2, x1-.2, 5))]
    for i, x in enumerate((-1.8, -1.1, -.4, .4, 1.1, 1.8)): h = (.95, .7, .85, .8, .65, 1.0)[i]; R.box(x-.16, .46, 0, x+.16, .78, h, blk); watch(x, .62, h, 3.4, i); R.down(x, .35, 34, NEUT, 26, to=(x, .62, h))
    c = R.c('#f1eee6', .4)
    for x in (-1.45, 1.45): R.add(br, [(x+.30*math.cos(t), 4.76, 2.95+.30*math.sin(t)) for t in np.arange(40)*P2/40], [tuple(range(40))]); R.add(c, [(x+.275*math.cos(t), 4.755, 2.95+.275*math.sin(t)) for t in np.arange(40)*P2/40], [tuple(range(40))]); [R.box(x+.24*math.sin(t)-.008, 4.745, 2.95+.24*math.cos(t)-.008, x+.24*math.sin(t)+.008, 4.75, 2.95+.24*math.cos(t)+.008, blk) for t in np.arange(12)*P2/12]; R.tube([(x, 4.745, 2.95), (x+.10, 4.745, 3.09)], .007, blk, 5); R.tube([(x, 4.745, 2.95), (x-.10, 4.745, 2.88)], .010, blk, 5)
    for x in (-1.4, 0, 1.4): stool(R, x, 2.15, .62, R.c('#6a2a2a', .8), br)
    downs(R, 4, 3, 26, SOFT, 1.4)
@room
def patisserie(R):
    base(R, 'tile_white', 1., (1, .95, .9), wall='#f0dfd6', back='#e6c9c0', skirt='#b98a7a'); wh = R.c('#f6f1ea', .4); mar = R.mat('marb', '#efeae4', .15, noise=.08, nscale=3, coat=.5); br = R.c((.80, .60, .32), .25, 1.); red = R.mat('berry', '#b0141c', .2, coat=.8); r = R.rng; cb = [R.c(c, .7) for c in ('#f7f0e2', '#6a3a22', '#e8a8a8', '#f3dc9a', '#a8c08a', '#3a2016')]; ct = [R.c(c, .3) for c in ('#fdf8f0', '#3a1c10', '#d8687a', '#f0c040', '#8aa860', '#22120c')]
    for z0, (y0, y1) in ((.55, (2.35, 3.05)),): R.box(-2.1, y0, 0, 1.2, y1, .50, mar); R.box(-2.1, y0+.1, .5, 1.2, y1, .52, wh); [R.box(-2.08, y0+.06+.12*k, .52+.30*k, 1.18, y1-.05, .53+.30*k, R.c((.8, .8, .82), .1, 1.)) for k in range(3)]; [R.strip(-2.05, y0+.10+.10*k, .80+.30*k, 1.15, y0+.10+.10*k, .80+.30*k, 11, NEUT, .009) for k in range(3)]; R.box(-2.1, y0, 1.40, 1.2, y1, 1.44, mar); [R.box(x-.012, y0, .5, x+.012, y0+.02, 1.40, br) for x in (-2.09, 1.19)]; q = 0
    for k in range(3):
        for x in np.arange(-1.98, 1.1, .185): q += 1; j = int(r.integers(6)); (cake(R, x, 2.56+.10*k, .535+.30*k, .062, r.uniform(.04, .075), cb[j], ct[j], red if j in (0, 3) else ct[(j+1) % 6]), cake(R, x, 2.76+.08*k, .535+.30*k, .062, .055, cb[(j+2) % 6], ct[(j+2) % 6], red))
    R.box(1.25, 2.35, 0, 2.3, 3.0, 1.0, mar); R.box(1.45, 2.6, 1.0, 1.85, 2.85, 1.28, R.c('#22242a', .4)); cup(R, 2.05, 2.6, 1.004, wh)
    for z in shelf(R, -2.3, 2.3, 4.98, .32, .9, 2.8, 4, wh, SOFT, 9, R.c('#f6e4dc', .8)): boxes(R, -2.2, 2.2, 4.93, z, .36, .26, int(z*10), ['#e8a8a8', '#f3dc9a', '#7a2a3a', '#f7f0e2', '#b98a5a', '#9ab0a0'], .06)
    for i, x in enumerate((-1.75, -.9, 0, .9, 1.75)):
        h = (.85, .65, .95, .6, .8)[i]; R.cyl(x, .66, 0, h, .21, wh, 32); col = [('#f4b8c0', '#d8687a'), ('#fbf5ea', '#e9dcc4'), ('#f6d98a', '#e0a83a'), ('#c8d8a8', '#8aa860'), ('#f7efe4', '#b0141c')][i]
        if i == 2: [R.lathe(x+q_*math.cos(t), .66+q_*math.sin(t), h+.04*lv, [(.001, 0), (.022, .003), (.023, .014), (.020, .018), (.023, .022), (.022, .033), (.001, .037)], R.c(['#f4b8c0', '#c8d8a8', '#f6d98a', '#b98ac0', '#7a4a2a'][(lv+int(t*3)) % 5], .6), 12) for lv in range(11) for q_ in [.155*(1-lv/11.5)] for t in np.arange(0, P2, .30+.02*lv)]
        else: [R.lathe(x, .66, h+.13*lv, [(.18-.045*lv, 0), (.18-.045*lv, .125), (.001, .13)], R.c(col[0], .5), 36) for lv in range(3)]; [R.ball(x+(.18-.045*lv)*math.cos(t), .66+(.18-.045*lv)*math.sin(t), h+.13*lv+.008, .014, R.c(col[1], .5), 8) for lv in range(3) for t in np.linspace(0, P2, 22-4*lv, endpoint=False)]; R.ball(x, .66, h+.42, .03, red, 14)
        R.down(x, .5, 26, SOFT, 34, to=(x, .66, h))
    for x in (-1.5, -.5, .5): pendant(R, x, 2.7, 2.25, .17, br, WARM, 26)
    framed(R, 1.75, 4.65, 2.2, .6, .4, textpic('lunelle', 600, 400, (246, 238, 230), [(300, 170, 'Lunelle', 'great-vibes-400', 150, (90, 44, 56)), (300, 300, 'pâtisserie', 'josefin-sans-400', 40, (90, 44, 56))]), '#b08d6a', mat=False) if False else None; downs(R, 4, 3, 24, SOFT, 1.5)
@room
def books_(R):
    base(R, 'wood', 1.5, (.6, .5, .45), wall='#3c4a44', ceil='#d9d2c2', back='#2c3833'); dk = R.mat('dkw', (.42, .34, .29), .4, img='wood', tile=1.5); r = R.rng
    for x0, x1 in ((-2.3, -.8), (-.76, .76), (.8, 2.3)):
        for k, z in enumerate(shelf(R, x0, x1, 4.98, .28, .12, 3.2, 9, dk, WARM, 3.5, R.c('#2a211a', .8), vis=8)): books(R, x0+.01, x1-.01, 4.95, z, .31, .2, int(x0*10)+k*7+90)
    for s in (-1, 1):
        zs = side_shelf(R, s, 1.2, 4.5, .28, .12, 3.2, 9, dk, WARM, 3.5)
        for k, z in enumerate(zs):
            y = 1.22; g = np.random.default_rng(k*3+s+1)
            while y < 4.45: w = g.uniform(.014, .045); hh = .31*g.uniform(.66, .95); a, b = sorted((s*2.36, s*(2.36-g.uniform(.14, .2)))); R.box(a, y, z, b, y+w-.0015, z+hh, R.c(['#7a2a22', '#23405e', '#d8cdb4', '#2f4a34', '#1c1c1e', '#b88a3a', '#e6e2d6', '#5a3a28', '#c4502e'][g.integers(9)], .55)); y += w
    for y in (1.9, 3.2):
        table(R, 0, y, 2.4, .8, .78, dk, dk, legr=.035)
        for i in range(9):
            for j in range(3): x = -1.05+i*.262; n = r.integers(1, 7); [R.box(-.075, -.105, q*.022, .075, .105, q*.022+.021, R.c(['#c4502e', '#e6e2d6', '#23405e', '#d8a13a', '#2f4a34', '#8a2432', '#f1ede2'][r.integers(7)], .5), at=(x, y-.26+.25*j, .78), ry=r.uniform(-.06, .06)) for q in range(n)]
    for i in range(12): x = -1.95+i*.355; h = .72+.10*(i % 3); R.box(x-.12, .55, 0, x+.12, .80, h, dk); q = np.array([(-.085, 0, 0), (.085, 0, 0), (.085, .07, .23), (-.085, .07, .23)])+[x, .60, h]; R.quad(q, R.mat(f'cov{i}', (1, 1, 1), .5, img=abstract(f'cover{i}', [[(230, 224, 208), (190, 60, 40), (30, 50, 80)], [(24, 44, 60), (230, 180, 70), (240, 235, 225)], [(170, 40, 44), (245, 235, 215), (30, 26, 24)], [(210, 200, 170), (50, 90, 70), (200, 120, 50)]][i % 4], i % 4), uv=True))
    for x in (-1.1, 0, 1.1): pendant(R, x, 2.5, 2.35, .20, R.c('#2f5a44', .3), WARM, 38)
    for x in (-1.5, 0, 1.5): R.down(x, .4, 34, SOFT, 60, to=(x, .65, .8))
    plant(R, 2.0, .9, 1.3, seed=8); downs(R, 3, 2, 22, WARM, 1.6, 4.2)
ROOM['books'] = ROOM.pop('books_')
@room
def flowers_(R):
    base(R, 'concrete', 3., (.8, .8, .78), wall='#5c6b58', back='brick_red', ceil='#d6d2c6', skirt=None, frough=.4); zn = R.c((.5, .51, .52), .4, 1.); wd = R.mat('ok', (.8, .7, .6), .5, img='wood', tile=1.5); r = R.rng; C = [['#d8304a', '#e8687a'], ['#f4c0cc', '#e89ab0'], ['#f7f3ea', '#efe6d0'], ['#f2c21b', '#e8a01c'], ['#7a4ab0', '#a070d0'], ['#e8642c', '#f08a3a'], ['#c01c3a', '#8a1024'], ['#f0a0b8', '#fbe0e6'], ['#4a6ac0', '#8aa0e0']]; k = 0
    for row, (y, z, n) in enumerate(((4.55, .95, 9), (4.05, .55, 8), (3.55, .15, 8))):
        R.box(-2.3, y-.25, 0, 2.3, y+.25, z, wd)
        for x in np.linspace(-2.05, 2.05, n): bucket(R, x, y, z, .13, .30, zn); flowers(R, x, y, z+.12, 13, C[(k*4) % 9], .16, r.uniform(.42, .62), k, .05); k += 1
    for row, (y, z, n) in enumerate(((1.15, .42, 6), (.70, .02, 7))):
        R.box(-2.3, y-.2, 0, 2.3, y+.2, z+.001, wd)
        for x in np.linspace(-2.0, 2.0, n): bucket(R, x, y, z, .14, .30, zn if k % 3 else R.c('#d9d2c2', .6)); flowers(R, x, y, z+.10, 15, C[(k*4+1) % 9], .18, r.uniform(.38, .52), k, .055); k += 1
    table(R, .9, 2.4, 1.6, .7, .88, wd, zn); flowers(R, .5, 2.4, .9, 14, C[2], .15, .35, 77); R.lathe(1.3, 2.4, .88, [(.001, 0), (.09, 0), (.12, .16), (.06, .28), (.075, .32), (.001, .3)], R.c('#2c5a6a', .2), 24); flowers(R, 1.3, 2.4, 1.12, 12, C[1], .14, .32, 78); plant(R, -1.9, 2.5, 2.2, seed=5, leaves=120); plant(R, -1.3, 2.75, 1.4, seed=6, leaves=80); plant(R, 2.1, 2.9, 1.9, seed=9, leaves=110)
    for x in (-1.6, -.55, .55, 1.6): pendant(R, x, 2.3, 2.5, .15, R.c('#1c1c1c', .4), WARM, 42)
    R.box(-.9, 4.90, 2.45, .9, 4.98, 2.95, wd); framed(R, 0, 4.90, 2.70, 1.6, .38, textpic('tsuyu', 1280, 304, (36, 56, 42), [(640, 150, '露 草', 'kaisei-decol-700', 170, (242, 240, 226))]), '#c9b58a', mat=False, t=.02); downs(R, 4, 3, 28, NEUT, .55)
ROOM['flowers'] = ROOM.pop('flowers_')
@room
def dresses(R):
    base(R, 'wood', 1.5, (1.05, .95, .85), wall='#e6e0d6', back='#d8d0c4'); br = R.c((.80, .62, .32), .25, 1.); r = R.rng; cl = [R.mat(f'cl{i}', c, .75, noise=.05, nscale=40) for i, c in enumerate(('#141518', '#8a1c2c', '#d9cbb2', '#1f3a5c', '#5a6b4a', '#c98a3a', '#e9e3d8', '#6a4a6a'))]
    for i, (x, ry) in enumerate(((-1.75, .25), (-.62, -.1), (.62, .15), (1.75, -.25))): mannequin(R, x, .80+.12*(i % 2), cl[(0, 1, 3, 2)[i]], ry, seed=i, L=(1.12, .95, 1.18, .9)[i], flare=(.36, .30, .40, .28)[i]); R.down(x, .2, 52, NEUT, 44, to=(x, .85, 1.1)); R.down(x+.35, 1.9, 24, SOFT, 50, to=(x, .85, 1.2))
    for s in (-1, 1):
        for y0, y1 in ((1.9, 3.1), (3.3, 4.6)): R.tube([(s*2.12, y0, 0), (s*2.12, y0, 1.62), (s*2.12, y1, 1.62), (s*2.12, y1, 0)], .014, br, 10); [garment(R, s*2.12, y, 1.60, cl[r.integers(8)], r.uniform(.75, 1.1), r) for y in np.arange(y0+.08, y1-.04, .075)]
        for z in (2.05, 2.4): R.box(*sorted((s*1.98, s*2.38))[:1], 1.9, z, sorted((s*1.98, s*2.38))[1], 4.6, z+.025, R.c('#f1ece2', .5)); [bag(R, s*2.18, y, z+.025, .26, cl[r.integers(8)], -s*1.4, 1) for y in np.arange(2.2, 4.5, .55)]
    for x in (-1.45, 1.45): R.box(x-.48, 4.93, .15, x+.48, 4.97, 2.35, br); R.quad([(x-.46, 4.925, .17), (x+.46, 4.925, .17), (x+.46, 4.925, 2.33), (x-.46, 4.925, 2.33)], R.c((.88, .88, .88), .02, 1.))
    curtain(R, -.8, .8, 4.85, .05, 2.6, R.mat('velv', '#7a3040', .95), 9, .04); table(R, 0, 3.0, 1.5, .8, .78, R.c('#f1ece2', .4), br); [R.box(-.62+i*.32, 2.78+.02*(i % 2), .78, -.36+i*.32, 3.14, .78+.035*(1+i % 3), cl[(i*3) % 8]) for i in range(4)]; flowers(R, .55, 3.15, .8, 10, ['#f4e8e0', '#e8b8b8'], .12, .34, 5); sofa(R, 0, 4.0, 0, 1.4, R.c('#c9bba6', .9), br); downs(R, 3, 3, 30, SOFT, 1.8)
def garment(R, x, y, z, m, L, r):
    """dress or coat on a hanger, seen edge on from the aisle"""
    a = np.linspace(0, P2, 12, endpoint=False); rg = [np.c_[x+np.cos(a)*w, y+np.sin(a)*t*(1+.3*np.cos(3*a+z_*9)), np.full(12, z-z_)] for z_, w, t in ((.02, .05, .012), (.06, .19, .018), (.35, .17, .022), (L*.8, .20, .026), (L, .21, .028))]; R.loft(rg, m)
@room
def pianos(R):
    base(R, 'wood', 1.5, (.75, .58, .48), wall='#6e2f2a', ceil='#e6dcca', back='#5a2622', skirt='#caa564', frough=.18); bk = R.mat('pblk', '#08080a', .06, coat=1.); wn = R.mat('walnut', (.5, .36, .28), .15, img='wood', tile=1.5, coat=.8); wh = R.mat('pwh', '#efece4', .10, coat=1.)
    grand_piano(R, -.95, 1.2, .45, bk); grand_piano(R, 1.25, 3.0, .30, wn); upright(R, -1.55, 5.55, 0, wn); upright(R, .15, 5.55, 0, bk); upright(R, 1.75, 5.55, 0, wh); upright(R, 2.05, 1.5, -math.pi/2, bk) if False else None
    for i, x in enumerate((-1.6, 0, 1.6)): framed(R, x, 5.99, 2.2, .62, .78, abstract(f'pi{i}', [[(228, 218, 196), (40, 36, 34), (170, 60, 40)], [(30, 40, 56), (200, 170, 100), (236, 230, 216)], [(210, 190, 150), (90, 40, 30), (40, 60, 60)]][i], (1, 2, 0)[i]), '#b99a58')
    ch = R.c((.80, .62, .32), .2, 1.); g = R.mat('bulbw', WARM, glow=22.)
    for t in np.arange(10)*P2/10: R.tube([(0, 2.9, 2.75), (.28*math.cos(t), 2.9+.28*math.sin(t), 2.60), (.46*math.cos(t), 2.9+.46*math.sin(t), 2.74)], .009, ch, 6); R.lathe(.46*math.cos(t), 2.9+.46*math.sin(t), 2.74, [(.001, 0), (.012, .01), (.016, .04), (.001, .09)], g, 10)
    R.cyl(0, 2.9, 2.7, 3.6, .012, ch, 8); R.ball(0, 2.9, 2.68, .06, ch); R.light('POINT', (0, 2.9, 2.45), 130, WARM, .3); [R.down(x, y, 42, WARM, 60, to=(x, y+.4, .8)) for x, y in ((-1.2, 1.0), (.9, 1.0), (-1.4, 2.6), (1.3, 3.2), (-1.5, 4.9), (0, 4.9), (1.6, 4.9))]; plant(R, 2.05, .9, 1.7, seed=2); R.box(-.6, 1.9, .001, 2.2, 4.6, .006, R.mat('rug', '#3a1c22', .95, noise=.25, nscale=9))
@room
def coffee(R):
    base(R, 'wood', 1.5, (.5, .42, .36), wall='#6a4a34', ceil='#c9b698', back='#4c3324'); dk = R.mat('dkw', (.42, .32, .26), .3, img='wood', tile=1.5, coat=.4); br = R.c((.78, .55, .28), .25, 1.); cr = R.c((.7, .7, .72), .12, 1.); wh = R.c('#f3efe6', .3); r = R.rng
    R.box(-2.35, 4.2, 0, 1.1, 4.75, 1.02, dk); R.box(-2.38, 4.12, 1.02, 1.14, 4.80, 1.07, R.mat('ctop', (.7, .5, .4), .15, img='wood', tile=1.5, coat=.8)); R.box(-.7, 4.35, 1.07, .15, 4.72, 1.52, cr); [R.cyl(x, 4.33, 1.24, 1.30, .035, cr, 12) for x in (-.55, -.28, 0)]; [cup(R, x, 4.45, 1.53, wh) for x in np.arange(-.62, .1, .11)]
    for x in (-2.0, -1.7, -1.4, -1.1): R.lathe(x, 4.42, 1.07, [(.05, 0), (.065, .02), (.058, .08), (.02, .115), (.02, .13)], R.mat('gl', (1, 1, 1), 0, glass=True), 18); R.lathe(x, 4.42, 1.20, [(.012, 0), (.055, .085)], wh, 18)
    for k, z in enumerate(shelf(R, -2.3, 1.1, 5.98, .28, 1.25, 2.75, 4, dk, WARM, 7, R.c('#3a261a', .8))):
        for x in np.arange(-2.2, 1.05, .125): (cup(R, x, 5.85, z+.004, R.c(['#f3efe6', '#2c4a6a', '#b0472a', '#d8b86a', '#4a6a4a'][r.integers(5)], .25), .042) if k % 2 else R.lathe(x, 5.85, z, [(.001, 0), (.048, 0), (.048, .16), (.040, .19), (.001, .19)], R.c(['#7a4424', '#c9a25a', '#23332a', '#8a2a1c'][r.integers(4)], .4), 14))
    for x in (-2.0, -1.3, -.6, .1, .8): stool(R, x, 3.75, .72, R.c('#8a2a22', .4), br)
    red = R.mat('red', '#8a2420', .55); cl = R.c('#e9dcc4', .7)
    for x, y in ((-1.55, 1.05), (.15, 1.35), (1.75, 1.05), (-1.1, 2.55), (.75, 2.75)):
        R.cyl(x, y, .02, .69, .03, dk, 12); R.lathe(x, y, 0, [(.22, 0), (.20, .02), (.03, .05)], dk, 24); R.lathe(x, y, .69, [(.001, 0), (.35, 0), (.36, .012), (.35, .025), (.001, .025)], dk, 36); cup(R, x+.12, y-.1, .72, wh); cup(R, x-.14, y+.08, .72, wh); R.lathe(x, y+.02, .715, [(.001, 0), (.03, 0), (.028, .09), (.001, .09)], br, 12)
        for s in (-1, 1): chair(R, x+s*.60, y, s*math.pi/2, red, dk)
    for x, y in ((-1.55, 1.05), (.15, 1.35), (1.75, 1.05), (-1.1, 2.55), (.75, 2.75)): pendant(R, x, y, 2.05, .16, R.c('#b8481c', .35), WARM, 24)
    for x in (-1.6, -.5, .6): pendant(R, x, 4.4, 2.35, .13, br, WARM, 20)
    framed(R, 1.75, 5.99, 1.9, .7, .9, abstract('cf', [(60, 40, 30), (220, 180, 110), (180, 70, 40), (230, 220, 200)], 3), '#c9a25a'); plant(R, 2.05, 4.9, 1.8, seed=4); [framed(R, s*2.4, y, 1.75, .45, .6, abstract(f'cs{i}{s}', [(214, 200, 172), (120, 60, 40), (50, 70, 80)], i % 3), '#2a1a12', 'l' if s < 0 else 'r') for s in (-1, 1) for i, y in enumerate((1.2, 2.4, 3.4))]; downs(R, 3, 2, 16, WARM, .6, 3.4)
@room
def depart(R):
    base(R, 'stone_warm', 2.4, (1.15, 1.15, 1.15), wall='stone_warm', ceil='#f2eee4', frough=.12, skirt=None); wh = R.mat('gloss', '#f6f3ec', .15, coat=.7); br = R.c((.80, .62, .32), .2, 1.); r = R.rng; C = [R.c(c, .3) for c in ('#b0304a', '#e8c0b8', '#d8b05a', '#1c1c20', '#f3efe8', '#5a2a4a', '#8ab0b8')]
    for y in (2.6, 5.2, 7.8):
        for x in (-1.35, 1.35): R.box(x-.24, y-.24, 0, x+.24, y+.24, 3.6, wh); R.box(x-.27, y-.27, 1.0, x+.27, y+.27, 1.03, br); R.quad([(x-.20, y-.245, 1.15), (x+.20, y-.245, 1.15), (x+.20, y-.245, 2.55), (x-.20, y-.245, 2.55)], R.mat('litp', (1., .92, .82), glow=3.2)); R.box(x-.27, y-.27, 3.1, x+.27, y+.27, 3.14, br)
    for y0, xs in ((1.5, (0,)), (3.7, (-1.35, 0, 1.35)), (6.2, (-1.35, 0, 1.35))):
        for x in xs: z = showcase(R, x-.55, x+.55, y0, y0+.55, 1.0, wh, power=9); [R.box(a-.02, y0+.2, z, a+.02, y0+.24, z+r.uniform(.05, .12), C[r.integers(7)]) for a in np.linspace(x-.46, x+.46, 12)]; [R.lathe(a, y0+.35, 1.0, [(.001, 0), (.026, 0), (.026, .06), (.010, .07), (.010, .10), (.001, .10)], C[r.integers(7)], 12) for a in np.linspace(x-.42, x+.42, 8)]; R.box(x-.2, y0+.44, 1.0, x+.2, y0+.47, 1.45, br); R.quad([(x-.18, y0+.435, 1.02), (x+.18, y0+.435, 1.02), (x+.18, y0+.435, 1.43), (x-.18, y0+.435, 1.43)], R.mat(f'ad{int(x*10)}', (1, 1, 1), glow=2.6, img=abstract(f'cos{int(x)}{int(y0)}', [(240, 214, 206), (190, 50, 70), (230, 190, 120)], 2), uv=True))
    for s in (-1, 1):
        for y0 in (.6, 3.0, 5.4):
            for z in side_shelf(R, s, y0, y0+2.1, .32, .7, 2.5, 4, wh, NEUT, 9, R.mat('sgl', (1., .94, .86), glow=.9)): [R.box(*sorted((s*2.20, s*2.32))[:1], y, z, sorted((s*2.20, s*2.32))[1], y+r.uniform(.05, .12), z+r.uniform(.08, .26), C[r.integers(7)]) for y in np.arange(y0+.08, y0+2., .16)]
    for y in (1.6, 4., 6.4): R.panel(-.9, y-.5, .9, y+.5, 3.6, 60, NEUT, 7); [R.box(a, y-.56, 3.52, b, y+.56, 3.6, wh) for a, b in ((-.98, -.9), (.9, .98))]
    for x0, x1 in ((-2.0, -.5), (.5, 2.0)): R.box(x0, 8.6, 0, x1, 8.98, 2.4, wh); R.quad([(x0+.06, 8.59, .1), (x1-.06, 8.59, .1), (x1-.06, 8.59, 2.3), (x0+.06, 8.59, 2.3)], R.c((.75, .72, .66), .15, 1.))
    framed(R, 0, 8.99, 2.95, 2.4, .5, textpic('ginsen', 1920, 400, (122, 31, 34), [(960, 205, '銀扇百貨店', H_, 210, (250, 226, 180))]), '#c9a25a', mat=False); [mannequin(R, x, .8, R.c(c, .7), ry, seed=i+20) for i, (x, c, ry) in enumerate(((-1.8, '#c9a25a', .3), (1.8, '#7a2434', -.3)))]; flowers(R, 0, 1.75, 1.0, 22, ['#f4e0e4', '#e8a0b0', '#f7f3ea'], .28, .65, 3, .06); [R.down(x, y, 32, SOFT, 60) for x in (-1.9, 1.9) for y in (.6, 2.4, 4.2, 6.0, 7.8)]
@room
def gallery(R):
    base(R, 'concrete', 3., (1.1, 1.08, 1.05), wall='#efeeea', ceil='#e6e5e1', back='#f1f0ec', skirt=None, frough=.25, noise=.01); P = [[(238, 230, 212), (196, 62, 40), (28, 52, 84), (228, 176, 60)], [(26, 40, 58), (224, 180, 90), (210, 80, 60), (232, 228, 218)], [(214, 206, 188), (60, 90, 80), (170, 120, 70), (30, 30, 32)], [(180, 44, 40), (242, 226, 196), (30, 28, 30), (220, 140, 60)]]; blk = R.c('#1a1a1a', .4)
    for i, (x, w, h) in enumerate(((-1.55, .95, 1.2), (0, 1.25, 1.55), (1.6, .9, 1.1))): framed(R, x, 5.99, 1.65, w, h, abstract(f'g{i}', P[i], (0, 1, 2)[i]), '#1a1512' if i % 2 else '#c9b58a'); R.down(x, 4.6, 46, NEUT, 40, to=(x, 6, 1.6))
    for s in (-1, 1):
        for i, y in enumerate((1.4, 3.0, 4.6)): framed(R, s*2.4, y, 1.6, .9, 1.15, abstract(f'gs{i}{s}', P[(i+s+1) % 4], (i+s+2) % 4), '#1a1512', 'l' if s < 0 else 'r'); R.down(s*1.1, y, 40, NEUT, 46, to=(s*2.4, y, 1.6))
    for s in (-1, 1): R.tube([(s*1.1, .3, 3.52), (s*1.1, 5.6, 3.52)], .016, blk, 6)
    R.box(-1.1, 1.0, 0, -.6, 1.5, 1.0, R.c('#f4f3ef', .7)); br = R.mat('bronze', '#4a3422', .3, 1.); t = np.linspace(0, P2, 60); R.tube(np.c_[-.85+.17*np.cos(2*t)*(1+.4*np.cos(3*t)), 1.25+.17*np.sin(2*t)*(1+.4*np.cos(3*t)), 1.24+.17*np.sin(3*t)], .032, br, 12); R.down(-.85, .6, 40, NEUT, 30, to=(-.85, 1.25, 1.2))
    R.box(.7, 1.3, 0, 1.15, 1.75, .8, R.c('#f4f3ef', .7)); R.lathe(.925, 1.52, .8, [(.001, 0), (.09, 0), (.16, .16), (.13, .30), (.05, .42), (.07, .50), (.001, .47)], R.mat('cela', '#6a9a8a', .12, coat=1.), 36); R.down(.925, 1.0, 36, NEUT, 30, to=(.925, 1.52, 1.)); R.box(-.7, 3.4, .40, .7, 3.85, .46, R.mat('oak', (1, .95, .9), .4, img='wood', tile=1.5)); [R.box(x-.02, 3.45, 0, x+.02, 3.8, .40, blk) for x in (-.6, .6)]; R.panel(-.8, 1., .8, 5., 3.6, 40, NEUT, 4)
@room
def lobby(R):
    base(R, 'stone_light', 2.4, (.8, .75, .68), wall='stone_dark', ceil='#d9d3c6', back='stone_warm', frough=.1, skirt=None); wd = R.mat('walnut', (.6, .48, .40), .3, img='wood', tile=1.5); br = R.c((.80, .62, .32), .2, 1.); st = R.c((.55, .54, .52), .25, 1.)
    for i in range(24): R.box(-2.4+i*.05, 7.92, 0, -2.4+i*.05+.03, 7.98, 3.6, wd)
    for x in (.5, 1.75): R.box(x-.52, 7.90, 0, x+.52, 7.99, 2.35, br); R.box(x-.46, 7.86, 0, x-.004, 7.91, 2.28, st); R.box(x+.004, 7.86, 0, x+.46, 7.91, 2.28, st); R.box(x-.12, 7.88, 2.45, x+.12, 7.99, 2.55, R.c('#101010', .4)); R.box(x-.05, 7.87, 2.47, x+.05, 7.875, 2.53, R.mat('elev', (1., .5, .15), glow=6.))
    R.box(-2.1, 5.4, 0, -.5, 6.0, 1.08, wd); R.box(-2.15, 5.34, 1.08, -.45, 6.05, 1.13, R.mat('dstone', (1.5, 1.5, 1.5), .1, img='stone_dark', tile=2.4)); R.strip(-2.1, 5.36, 1.06, -.5, 5.36, 1.06, 10, WARM, .01); monitor(R, -1.6, 5.8, 1.13, math.pi, .45); flowers(R, -.8, 5.7, 1.13, 16, ['#f7f3ea', '#e8d8c0'], .2, .5, 9)
    fa, lg = R.mat('sofaf', '#8a7a66', .95), br; sofa(R, -.9, 2.9, 0, 2., fa, lg); sofa(R, 1.55, 2.2, math.pi/2, 1.5, R.mat('sofag', '#3c4a4a', .95), lg); R.box(-1.6, 1.3, .001, 1.3, 3.4, .008, R.mat('rug', '#b8aa90', .98, noise=.16, nscale=7)); table(R, -.4, 1.95, 1.1, .6, .38, R.mat('mtop', '#e9e4da', .1, coat=1., noise=.1), br); R.lathe(-.5, 1.95, .38, [(.001, 0), (.12, 0), (.16, .06), (.001, .02)], R.c('#2c4a5a', .2), 28); plant(R, -2.0, 1.2, 2.3, '#3a3a3a', 12, 140); plant(R, 2.05, 5.6, 2.0, '#3a3a3a', 13, 110)
    for k, (z, rr) in enumerate(((2.55, .55), (2.75, .42), (2.95, .28))): R.tube([(rr*math.cos(t), 3.2+rr*math.sin(t), z) for t in np.linspace(0, P2, 48)], .018, R.mat('ringg', WARM, glow=12.), 8); [R.tube([(rr*math.cos(t), 3.2+rr*math.sin(t), z), (rr*math.cos(t), 3.2+rr*math.sin(t), 3.6)], .0015, br, 4) for t in (0, 2.1, 4.2)]
    R.light('POINT', (0, 3.2, 2.35), 150, WARM, .4); [R.down(x, y, 34, SOFT, 60) for x in (-1.9, 1.9) for y in (.7, 2.4, 4.4, 6.4)]; R.strip(-2.35, 7.7, 3.55, 2.35, 7.7, 3.55, 40, WARM, .02); framed(R, 2.4, 4.0, 1.8, 1.4, .95, abstract('lob', [(40, 52, 60), (200, 170, 110), (120, 70, 50), (228, 222, 208)], 3), '#b99a58', 'r')
@room
def tailor(R):
    base(R, 'wood', 1.5, (.62, .50, .42), wall='#2f4438', ceil='#d9d0bd', back='#273a30'); dk = R.mat('mah', (.48, .30, .22), .3, img='wood', tile=1.5, coat=.4); br = R.c((.80, .62, .32), .25, 1.); r = R.rng; C = ['#23293a', '#3a3a3e', '#5a4a38', '#1a1b1e', '#6a6a68', '#7a6a50', '#2c3a34', '#4a2c2c', '#8a8578']; cl = [R.mat(f'wo{i}', c, .9, noise=.08, nscale=60) for i, c in enumerate(C)]; felt = [R.c(c, .9) for c in ('#3a2a20', '#1c1c1e', '#6a6458', '#23303f', '#5a2026', '#8a7a60')]
    for i, (x, k) in enumerate(((-1.7, 0), (-.55, 4), (.6, 2), (1.75, 1))): suit(R, x, .95, cl[k], tie=('#7a1c22', '#23405e', '#3a5a3a', '#8a6a2a')[i], ry=(.25, .05, -.05, -.25)[i]); R.down(x, .3, 44, SOFT, 40, to=(x, .95, 1.2))
    for k, z in enumerate(shelf(R, -2.3, -.5, 4.98, .40, .35, 2.75, 6, dk, WARM, 6)): [R.box(-2.27+i*.148, 4.62, z, -2.27+i*.148+.135, 4.95, z+r.uniform(.18, .33), cl[r.integers(9)]) for i in range(12)]
    for k, z in enumerate(shelf(R, .5, 2.3, 4.98, .40, .35, 2.75, 6, dk, WARM, 6)): [hat(R, x, 4.76, z+.02, felt[r.integers(6)], r.integers(2)) for x in np.linspace(.72, 2.08, 4)]
    R.box(-.42, 4.9, .1, .42, 4.97, 2.6, br); R.quad([(-.39, 4.895, .13), (.39, 4.895, .13), (.39, 4.895, 2.57), (-.39, 4.895, 2.57)], R.c((.88, .88, .88), .02, 1.)); R.box(-1.2, 2.7, 0, 1.2, 3.5, .84, dk); R.box(-1.25, 2.65, .84, 1.25, 3.55, .88, dk); [R.tube([(-1.0+i*.15, 2.8, .92), (-1.0+i*.15, 3.4, .92)], .042, cl[(i*2) % 9], 14) for i in range(5)]; R.add(cl[4], [(.0, 2.66, .885), (.8, 2.70, .885), (.85, 3.4, .885), (.05, 3.45, .885)], [(0, 1, 2, 3)]); R.tube([(.2, 2.9, .892), (.5, 3.0, .892), (.8, 2.92, .892), (1.0, 3.1, .892)], .006, R.c('#e8c23a', .5), 6)
    for s in (-1, 1): R.tube([(s*2.14, 1.9, 0), (s*2.14, 1.9, 1.6), (s*2.14, 4.2, 1.6), (s*2.14, 4.2, 0)], .014, br, 10); [garment(R, s*2.14, y, 1.58, cl[r.integers(9)], .85, r) for y in np.arange(2.0, 4.15, .08)]; [hat(R, s*2.16, y, 2.0, felt[r.integers(6)], 0) for y in (2.3, 3.0, 3.7)]; R.box(*sorted((s*1.98, s*2.38))[:1], 1.9, 1.96, sorted((s*1.98, s*2.38))[1], 4.2, 1.99, dk)
    for x in (-.8, .8): pendant(R, x, 3.1, 2.3, .22, R.c('#23463c', .35), WARM, 50)
    downs(R, 3, 3, 26, WARM, 1.8)
def hat(R, x, y, z, m, kind=0): R.lathe(x, y, z, [(.001, .0), (.10, .005), (.165, .012 if kind == 0 else .03), (.168, .018 if kind == 0 else .036), (.105, .014), (.098, .05), (.092, .11), (.06, .125), (.001, .105 if kind == 0 else .13)], m, 28, 1., 1.15); R.lathe(x, y, z, [(.1035, .018), (.0995, .045)], R.c('#141210', .5), 28, 1., 1.15)
# ---------------------------------------------------------------- upper floors, 3.2 x 2.8 m openings
def office_shell(R, floor='#5a5f66', wall='#dcdad3', back=None, grid=True):
    f = R.mat('carpet', floor, .95, noise=.12, nscale=30); w, c = R.mat('wall', wall, .85), R.mat('ceil', '#e4e4df', .95); R.shell(f, w, c, back and R.mat('back', back, .85), R.c('#6a6a68', .6))
    if grid: g = R.c('#c4c4be', .8); [R.box(-R.w/2, y-.008, R.h-.006, R.w/2, y+.008, R.h, g) for y in np.arange(.6, R.d, .6)]; [R.box(x-.008, 0, R.h-.006, x+.008, R.d, R.h, g) for x in np.arange(-1.2, 1.3, .6)]
def cabinet(R, x0, x1, y, h, col='#c9cac6', n=3, d=.42):
    m = R.c(col, .5); R.box(x0, y-d, 0, x1, y, h, m); w = (x1-x0)/max(round((x1-x0)/.8), 1)
    for i in range(int(round((x1-x0)/w))):
        for j in range(n): R.box(x0+i*w+.008, y-d-.012, h*j/n+.02, x0+(i+1)*w-.008, y-d, h*(j+1)/n-.01, m); R.box(x0+i*w+w*.4, y-d-.02, h*(j+.75)/n, x0+i*w+w*.6, y-d-.012, h*(j+.75)/n+.012, R.c('#6a6c6e', .3, 1.))
def binders(R, x0, x1, y, z, seed): books(R, x0, x1, y, z, .32, .26, seed, .92, ['#2b5a8a', '#e6e2d6', '#3a7a5a', '#d9a62b', '#8a2432', '#c9cac6', '#23293a'])
@room
def office_a(R):
    office_shell(R, '#4c5560', back='#c8cdcc'); wt, gr = R.c('#e6e2d8', .5), R.c((.5, .5, .52), .4, 1.)
    for i, (x, y, ry) in enumerate(((-.8, 1.15, math.pi), (.85, 1.15, math.pi), (-.8, 2.9, 0), (.85, 2.9, 0), (-.8, 4.2, math.pi), (.85, 4.2, math.pi))): desk_set(R, x, y, ry, wt, gr, i+1, i != 3)
    cabinet(R, -1.6, 1.6, 5.98, 1.1); [R.box(x, 5.6, 1.1, x+.3, 5.9, 1.1+.1*(1+i % 3), R.c(('#b08a5a', '#c9a070', '#e6e2d6')[i % 3], .8)) for i, x in enumerate(np.arange(-1.4, 1.2, .42))]; framed(R, .5, 5.99, 1.85, 1.2, .7, picture('wb', 512, 300, lambda d, im, r: (d.rectangle([0, 0, 512, 300], fill=(246, 247, 247)), [d.line([(r.uniform(20, 200), y), (r.uniform(240, 480), y+r.uniform(-6, 6))], fill=[(30, 60, 140), (170, 40, 40), (40, 40, 40)][int(r.integers(3))], width=3) for y in range(30, 280, 22)])), '#b9bbbd', mat=False); plant(R, -1.3, 5.3, 1.5, seed=1)
    for y in (1.2, 3.0, 4.8): R.panel(-.9, y-.15, -.3, y+.15, 2.8, 26, COOL, 14); R.panel(.3, y-.15, .9, y+.15, 2.8, 26, COOL, 14)
@room
def office_b(R):
    office_shell(R, '#6a5f55', '#e4ddd0', '#b8a68a', False); wd, bk = R.mat('oak', (.95, .85, .75), .45, img='wood', tile=1.5), R.c('#1c1d1f', .4)
    table(R, 0, 2.4, 2.4, 1.1, .73, wd, bk, legr=.03); S = screens(); [monitor(R, x, 2.4+s*.12, .73, (0 if s > 0 else math.pi), .56, S[i % 3]) for i, (x, s) in enumerate(((-.75, 1), (.05, 1), (.8, 1), (-.4, -1), (.5, -1)))]; [office_chair(R, x, y, a, R.c(c, .85)) for x, y, a, c in ((-.75, 1.55, 0, '#2a3a4a'), (.1, 1.5, .3, '#4a4a4a'), (.85, 1.6, -.4, '#2a3a4a'), (-.4, 3.3, math.pi, '#7a3a2a'), (.6, 3.3, 2.8, '#4a4a4a'))]
    for z in shelf(R, -1.55, .2, 5.98, .34, .05, 2.3, 6, wd, None, 0): binders(R, -1.5, .15, 5.95, z, int(z*20))
    framed(R, .95, 5.99, 1.6, .6, .8, abstract('ob', [(236, 230, 214), (40, 80, 100), (210, 100, 50)], 2), '#1a1a1a'); plant(R, 1.25, 4.9, 1.7, seed=2); [pendant(R, x, 2.4, 1.95, .19, R.c('#2a2c2e', .4), NEUT, 34) for x in (-.7, .7)]; [R.down(x, y, 26, NEUT, 80) for x in (-1., 1.) for y in (.7, 3.9, 5.2)]
@room
def office_c(R):
    office_shell(R, '#3c444c', back='#b9c0c2'); wt, gr = R.c('#d8dad8', .5), R.c((.5, .5, .52), .4, 1.); pt = R.c('#5a6f7c', .9)
    for j, y in enumerate((1.3, 3.0, 4.7, 6.3)): R.box(-1.5, y+.36, 0, 1.5, y+.39, 1.15, pt); [desk_set(R, x, y, 0 if j % 2 == 0 else 0, wt, gr, j*3+i, (i+j) % 3 != 0, 1.35) for i, x in enumerate((-.78, .78))]
    cabinet(R, -1.6, 1.6, 7.98, 1.8, '#b8bcbb', 4)
    for y in (.9, 2.4, 3.9, 5.4, 6.9): [R.panel(x-.6, y-.1, x+.6, y+.1, 2.8, 24, COOL, 16) for x in (-.8, .8)]
@room
def office_dark(R):
    office_shell(R, '#3a4048', '#b8b6ae'); wt, gr = R.c('#c9c4b8', .5), R.c((.5, .5, .52), .4, 1.); [desk_set(R, x, y, math.pi if y < 2 else 0, wt, gr, i+30, i == 1) for i, (x, y) in enumerate(((-.8, 1.2), (.85, 1.2), (-.8, 3.3), (.85, 3.3)))]; cabinet(R, -1.6, .6, 5.98, 1.4); R.box(1.0, 5.93, 0, 1.55, 5.99, 2.1, R.c('#8a8478', .6)); R.box(.98, 5.90, 2.25, 1.5, 5.97, 2.42, R.mat('exit', (.10, .9, .35), glow=3.)); R.light('POINT', (1.2, 5.7, 2.2), .22, (.35, 1., .55), .08); bs = R.c('#1a1a1a', .4); R.tube([(1.35, 1.1, .73), (1.38, 1.05, 1.1), (1.1, 1.0, 1.25)], .010, bs, 8); R.lathe(1.08, 1.0, 1.17, [(.085, 0), (.03, .09), (.001, .10)], bs, 20); R.ball(1.08, 1.0, 1.185, .03, R.mat('bulbw', WARM, glow=30), 10); R.light('SPOT', (1.08, 1.0, 1.17), 14, WARM, .04, to=(1.0, 1.0, 0), angle=120)
@room
def meeting(R):
    office_shell(R, '#4a4f58', '#e2dfd8', '#8fa0a6', False); wd = R.mat('oak', (.75, .62, .52), .3, img='wood', tile=1.5); bk = R.c('#1c1d1f', .4); O = [(-.62, 1.0), (.62, 1.0), (.75, 2.3), (.62, 3.8), (-.62, 3.8), (-.75, 2.3)]; R.prism(O, .70, .74, wd); [R.box(-.05, y-.25, 0, .05, y+.25, .70, bk) for y in (1.6, 3.2)]
    for i, y in enumerate((1.3, 2.05, 2.8, 3.5)): office_chair(R, -1.05, y, -math.pi/2+.1*(-1)**i, R.c('#2c343c', .8)); office_chair(R, 1.05, y, math.pi/2+.12*(-1)**i, R.c('#2c343c', .8))
    R.box(-.8, 4.93, 1.05, .8, 4.98, 1.98, bk); R.quad([(-.78, 4.925, 1.07), (.78, 4.925, 1.07), (.78, 4.925, 1.96), (-.78, 4.925, 1.96)], R.mat('slide', (1, 1, 1), glow=2.2, img=picture('slide', 640, 360, lambda d, im, r: (d.rectangle([0, 0, 640, 360], fill=(244, 246, 248)), d.rectangle([0, 0, 640, 54], fill=(28, 60, 104)), [d.rectangle([60+i*70, 310-int(h), 100+i*70, 310], fill=(60, 130, 170) if i % 3 else (220, 120, 50)) for i, h in enumerate((60, 90, 80, 130, 150, 190, 210))])), uv=True)); [R.box(x-.1, y-.14, .742, x+.1, y+.14, .748, R.c('#f4f3ef', .8)) for x, y in ((-.4, 1.4), (.4, 1.9), (-.42, 2.6), (.38, 3.2))]; [R.panel(-.12, y-.55, .12, y+.55, 2.8, 34, NEUT, 14) for y in (1.6, 3.2)]; [R.down(x, y, 16, NEUT) for x in (-1.2, 1.2) for y in (.7, 2.4, 4.2)]; plant(R, 1.25, 4.5, 1.5, seed=7)
@room
def blinds(R):
    office_shell(R, '#5a5f66', back='#cfd2cf'); wt, gr = R.c('#e6e2d8', .5), R.c((.5, .5, .52), .4, 1.); [desk_set(R, x, y, 0, wt, gr, i+60) for i, (x, y) in enumerate(((-.8, 1.5), (.85, 1.5), (-.8, 3.4), (.85, 3.4)))]; cabinet(R, -1.6, 1.6, 4.98, 1.8, '#c9c6bc', 4); sl = R.c('#e9e6dc', .6)
    for x0, x1, zb in ((-1.59, -.02, 1.15), (.02, 1.59, 1.62)):
        for z in np.arange(zb, 2.76, .032): R.add(sl, [(x0, .075, z), (x1, .075, z), (x1, .098, z+.012), (x0, .098, z+.012)], [(0, 1, 2, 3)]); R.add(sl, [(x0, .098, z+.0115), (x1, .098, z+.0115), (x1, .075, z-.0005), (x0, .075, z-.0005)], [(0, 1, 2, 3)])
        R.box(x0, .07, zb-.03, x1, .10, zb-.012, sl); R.box(x0, .06, 2.75, x1, .11, 2.80, sl); [R.box(x-.002, .070, zb, x+.002, .072, 2.75, sl) for x in (x0+.2, x1-.2)]
    for y in (1.2, 3.2): [R.panel(x-.6, y-.1, x+.6, y+.1, 2.8, 30, COOL, 16) for x in (-.8, .8)]
@room
def restaurant(R):
    base(R, 'wood', 1.5, (.55, .44, .38), wall='#7a4a38', ceil='#d8c8ae', back='#5c3428'); br = R.c((.80, .62, .32), .25, 1.); cl = R.mat('linen', '#f2ece0', .85); dk = R.mat('dkw', (.42, .32, .26), .3, img='wood', tile=1.5); gl = R.mat('gl', (1, 1, 1), 0, glass=True); wh = R.c('#f6f3ec', .25)
    for x, y in ((-.95, .95), (.95, 1.1), (-.95, 2.7), (.95, 2.85), (0, 4.3)):
        R.box(x-.42, y-.42, .72, x+.42, y+.42, .74, cl); n = 40; A = np.linspace(0, P2, n, endpoint=False); sq = lambda t, k: (np.sign(np.cos(t))*np.minimum(np.abs(np.cos(t))*1.42, 1)*k, np.sign(np.sin(t))*np.minimum(np.abs(np.sin(t))*1.42, 1)*k); R.loft([np.c_[x+sq(A, .42+.015*i*np.cos(A*12)*i)[0], y+sq(A, .42+.015*i*np.cos(A*12)*i)[1], np.full(n, .738-.17*i)] for i in range(3)], cl, cap=False); R.cyl(x, y, 0, .7, .04, dk, 10)
        for s in (-1, 1): chair(R, x+s*.70, y, s*math.pi/2, R.c('#7a2a26', .8), dk); R.lathe(x+s*.24, y, .741, [(.001, .002), (.075, 0), (.115, .014), (.11, .016), (.07, .005), (.001, .005)], wh, 28); R.lathe(x+s*.22, y+.17, .741, [(.03, 0), (.004, .006), (.004, .09), (.032, .13), (.036, .17), (.030, .20)], gl, 16)
        R.lathe(x, y, .741, [(.03, 0), (.035, .07)], gl, 14); R.lathe(x, y, .745, [(.001, 0), (.02, 0), (.02, .03), (.001, .05)], R.mat('cand', (1., .62, .28), glow=14.), 10); R.light('POINT', (x, y, .85), 3, (1., .62, .30), .03)
    for k, z in enumerate(shelf(R, -1.5, 1.5, 5.98, .3, 1.0, 2.6, 4, dk, WARM, 7, R.c('#2a1a12', .8))): [bottle(R, x, 5.85, z, .31, R.c(('#1c2e1c', '#2c1410', '#d8c890', '#3a1c22')[int(x*37+k) % 4], .1, coat=1.), R.c(('#efe8d4', '#c9a25a')[int(x*19) % 2], .6)) for x in np.arange(-1.42, 1.45, .092)]
    [pendant(R, x, y, 1.95, .17, br, WARM, 22) for x, y in ((-.95, .95), (.95, 1.1), (-.95, 2.7), (.95, 2.85), (0, 4.3))]; [framed(R, s*1.6, y, 1.6, .5, .65, abstract(f're{i}{s}', [(60, 40, 34), (200, 150, 80), (150, 60, 40)], (i+1) % 4), '#b99a58', 'l' if s < 0 else 'r') for s in (-1, 1) for i, y in enumerate((1.6, 3.4))]; downs(R, 2, 3, 12, WARM, 1.)
@room
def bar(R):
    base(R, 'wood', 1.5, (.35, .28, .24), wall='#1f2430', ceil='#2c2a2a', back='#1a1412', skirt='#1a1410'); dk = R.mat('mah', (.40, .24, .18), .2, img='wood', tile=1.5, coat=.7); br = R.c((.80, .62, .32), .2, 1.); r = R.rng; R.box(-1.6, 2.5, 0, 1.1, 3.0, 1.05, dk); R.box(-1.6, 2.42, 1.05, 1.16, 3.05, 1.10, dk); R.tube([(-1.6, 2.36, .25), (1.1, 2.36, .25)], .02, br, 10); C = ('#7a3a0c', '#c97a1c', '#1c3a1c', '#d8d8d8', '#2a5a8a', '#8a1c1c', '#e8c878')
    for k, z in enumerate(shelf(R, -1.5, 1.5, 4.95, .26, 1.0, 2.5, 4, dk, WARM, 6, R.mat('bk', (1., .68, .36), glow=1.1), vis=14)): [bottle(R, x, 4.82, z, r.uniform(.24, .32), R.mat(f'bot{(i*3+k) % 7}', C[(i*3+k) % 7], .05, trans=.75), R.c(('#efe8d4', '#1a1a1a', '#c9a25a')[(i+k) % 3], .6), r.uniform(.032, .045)) for i, x in enumerate(np.arange(-1.42, 1.45, .10))]
    [stool(R, x, 2.05, .74, R.c('#6a1c1c', .4), br) for x in (-1.2, -.6, 0, .6)]; gl = R.mat('gl', (1, 1, 1), 0, glass=True); [R.lathe(x, 2.62, 1.10, [(.03, 0), (.038, .09)], gl, 14) for x in (-1.1, -.5, .1, .55)]; [pendant(R, x, 2.7, 1.85, .10, br, WARM, 11, 18) for x in (-1.2, -.6, 0, .6)]; table(R, 1.0, 1.0, .6, .6, .7, dk, br); chair(R, .45, .95, -math.pi/2, R.c('#3a2a2a', .8), dk); chair(R, 1.0, 1.55, math.pi, R.c('#3a2a2a', .8), dk); R.box(-1.55, .8, 0, -.95, 1.0, 1.0, dk); framed(R, 1.6, 2.6, 1.6, .5, .7, textpic('matchi', 400, 560, (18, 14, 12), [(200, 200, '燐寸', 'yuji-syuku-400', 150, (255, 190, 90)), (200, 400, 'BAR', 'cinzel-400', 60, (255, 190, 90))]), '#c9a25a', 'r'); R.down(1., 1., 14, WARM, 50); R.strip(-1.5, 2.46, 1.03, 1.05, 2.46, 1.03, 6, WARM, .01)
@room
def salon(R):
    base(R, 'tile_white', 1., (.95, .92, .88), wall='#e9d9d2', back='#e2cfc6'); wh = R.c('#f5f2ec', .4); bk = R.mat('chairb', '#1c1c1e', .35, coat=.3); cr = R.c((.75, .75, .77), .12, 1.); g = R.mat('bulbn', SOFT, glow=18.)
    for s in (-1, 1):
        for y in (1.1, 2.5, 3.9): a, b = sorted((s*1.59, s*1.55)); R.box(a, y-.42, .75, b, y+.42, 1.95, wh); X = s*1.545; P = [(X, y-.34*s, .85), (X, y+.34*s, .85), (X, y+.34*s, 1.85), (X, y-.34*s, 1.85)]; R.quad(P[::-1], R.c((.88, .88, .88), .02, 1.)); [R.ball(s*1.53, y+q*.385, z, .025, g, 10) for q in (-1, 1) for z in np.linspace(.9, 1.8, 6)]; a, b = sorted((s*1.59, s*1.25)); R.box(a, y-.45, .70, b, y+.45, .74, wh); [bottle(R, s*1.42, y+q, .74, .17, R.c(c, .3), None, .025) for q, c in ((-.3, '#e89ab0'), (-.2, '#f4f0e6'), (.3, '#8ab0b8'))]; R.light('POINT', (s*1.35, y, 1.4), 22, SOFT, .2); x = s*.78; R.lathe(x, y, 0, [(.001, 0), (.25, 0), (.24, .02), (.04, .04), (.04, .36)], cr, 28); at = (x, y, 0); ry = s*math.pi/2*1.; R.box(-.26, -.26, .38, .26, .26, .50, bk, at=at, ry=ry); R.box(-.25, -.34, .50, .25, -.24, 1.0, bk, at=at, ry=ry); [R.box(q*.29-.03, -.24, .50, q*.29+.03, .2, .68, bk, at=at, ry=ry) for q in (-1, 1)]
    z = shelf(R, -1.4, 1.4, 4.98, .28, .9, 2.3, 4, wh, SOFT, 7, R.c('#f6eae4', .8)); [boxes(R, -1.35, 1.35, 4.95, q, .28, .2, int(q*11), ['#e89ab0', '#f4f0e6', '#8ab0b8', '#c9a25a', '#e8c8c0'], .04) for q in z]; downs(R, 2, 4, 20, NEUT, .8); plant(R, 0, 4.5, 1.3, seed=3)
@room
def storage(R):
    office_shell(R, '#7a7a76', '#c4c2ba', grid=False); gr = R.c('#8a8d90', .5, .6); r = R.rng; C = ['#a8845a', '#b8946a', '#987448', '#c4a27a', '#e2ded4', '#8a9aa6']
    for x0, x1 in ((-1.55, -.35), (.35, 1.55)):
        for y in (1.6, 3.95):
            for z in shelf(R, x0, x1, y, .5, .15, 2.4, 4, gr, None, 0, sides=False):
                x = x0+.02
                while x < x1-.2: w = r.uniform(.22, .42); hh = r.uniform(.2, .46); w = min(w, x1-x); R.box(x, y-.46+r.uniform(0, .08), z, x+w-.01, y-.03, z+hh, R.c(C[r.integers(6)], .85)); R.box(x+w*.42, y-.465, z+hh-.12, x+w*.58, y-.455, z+hh, R.c('#d8c89a', .5)) if r.random() < .5 else None; x += w+.015
            [R.box(a-.02, b-.02, 0, a+.02, b+.02, 2.45, gr) for a in (x0, x1) for b in (y-.48, y-.02)]
    R.box(-.25, 1.0, 0, .2, 1.5, .4, R.c(C[1], .85)); R.box(-.2, 1.05, .4, .18, 1.42, .72, R.c(C[3], .85)); [R.panel(-.06, y-.6, .06, y+.6, 2.8, 24, COOL, 18) for y in (1.0, 3.0)]
@room
def home(R):
    base(R, 'wood', 1.5, (1., .9, .8), wall='#e6dccb', back='#d9ccb6'); r = R.rng; [curtain(R, x0, x1, .12, .02, 2.7, R.mat('curt', '#d8cbb4', .9, trans=.25), 7, .035) for x0, x1 in ((-1.6, -.85), (.95, 1.6))]; sofa(R, -.2, 3.2, 0, 1.9, R.mat('sofaf', '#6a7a80', .95), R.c('#4a3424', .5)); [R.box(x-.2, 3.05, .47, x+.2, 3.2, .82, R.c(c, .9)) for x, c in ((-.75, '#d8a13a'), (.35, '#b8503a'))]; table(R, -.2, 2.2, 1.0, .5, .38, R.mat('oak', (.9, .8, .7), .4, img='wood', tile=1.5), R.c('#2a2a2a', .4)); books(R, -.5, -.2, 2.3, .38, .2, .14, 5); cup(R, .1, 2.15, .384, R.c('#f3efe6', .3)); ok = R.mat('oak', (.9, .8, .7), .4, img='wood', tile=1.5); [books(R, .95, 1.5, 3.95, z, .3, .2, int(z*30)) for z in shelf(R, .92, 1.55, 3.98, .28, .1, 1.9, 5, ok, None, 0)]
    st = R.c('#2a2a2a', .4); R.cyl(-1.35, 3.4, .02, 1.45, .012, st, 8); R.lathe(-1.35, 3.4, 0, [(.001, 0), (.14, 0), (.13, .02)], st, 20); R.lathe(-1.35, 3.4, 1.38, [(.20, 0), (.14, .26)], R.mat('shade', (1., .74, .44), glow=5.), 28); R.light('POINT', (-1.35, 3.4, 1.5), 45, WARM, .1); pendant(R, .1, 2.2, 1.9, .20, R.c('#e8e0d0', .5), WARM, 45); framed(R, -.3, 3.99, 1.75, .7, .5, abstract('home', [(222, 214, 196), (90, 120, 130), (200, 130, 70), (60, 70, 80)], 3), '#c9b58a'); plant(R, 1.25, .8, 1.4, seed=15)
@room
def tatami(R):
    base(R, None, 1, '#8f8a55', wall='#c4b087', ceil='#9a7a50', back='#c9b78d', frough=.9, skirt='#4a3220'); dk = R.mat('dkw', (.35, .27, .22), .3, img='wood', tile=1.5, coat=.3); tm = R.mat('tatami', '#a89f62', .9, noise=.10, nscale=60, stretch=(1, 14, 1)); R.box(-1.6, .3, .02, 1.6, 4.4, .06, tm); [R.box(x-.02, .3, .06, x+.02, 4.4, .062, R.c('#23301f', .9)) for x in (-.8, 0, .8)]; pa = R.mat('shoji', (1., .86, .64), glow=1.6)
    for x0 in (-1.55, -.75): R.quad([(x0, 4.40, .06), (x0+.76, 4.40, .06), (x0+.76, 4.40, 2.2), (x0, 4.40, 2.2)], pa); [R.box(x0+q*.76/4-.008, 4.38, .06, x0+q*.76/4+.008, 4.40, 2.2, dk) for q in range(5)]; [R.box(x0, 4.38, z-.008, x0+.76, 4.40, z+.008, dk) for z in np.linspace(.06, 2.2, 9)]
    R.box(.25, 3.9, .06, 1.6, 4.48, .22, dk); framed(R, .95, 4.49, 1.45, .36, 1.1, textpic('scroll2', 360, 1100, (238, 230, 212), [(180, 330, '月', 'yuji-boku-400', 250, (24, 20, 18)), (180, 640, '白', 'yuji-boku-400', 250, (24, 20, 18))]), '#7a6038', mat=False); R.lathe(.55, 4.15, .22, [(.001, 0), (.05, 0), (.08, .12), (.03, .24), (.04, .27), (.001, .25)], R.c('#3a5a5a', .25), 24); flowers(R, .55, 4.15, .42, 5, ['#e8c8a0', '#c0304a'], .08, .4, 4); wh = R.c('#ece6d8', .4)
    for y in (1.3, 2.9): table(R, 0, y, 1.5, .75, .40, dk, dk, legr=.035, t=.04); [R.box(x-.25, y+s*.62-.24, .06, x+.25, y+s*.62+.24, .12, R.c('#5a2430', .9)) for x in (-.4, .4) for s in (-1, 1)]; [R.lathe(x, y+s*.16, .40, [(.001, 0), (.05, 0), (.08, .03), (.001, .012)], R.c(c, .3), 20) for x in (-.45, -.2, .2, .45) for s, c in ((-1, '#2c4a5a'), (1, '#d8d0bc'))]; [R.lathe(x, y, .40, [(.001, 0), (.028, 0), (.03, .06), (.012, .10), (.016, .13), (.001, .12)], wh, 14) for x in (-.05, .06)]
    for y in (1.3, 2.9): R.box(-.2, y-.2, 1.95, .2, y+.2, 2.25, R.mat('andon', '#ffd9a0', glow=5.)); [R.box(a-.008, y-.205, 1.93, a+.008, y-.2, 2.27, dk) for a in (-.2, 0, .2)]; R.cyl(0, y, 2.25, 2.8, .005, dk, 6); R.light('POINT', (0, y, 1.85), 42, WARM, .15)
@room
def clinic(R):
    base(R, 'wood', 1.5, (1.25, 1.2, 1.1), wall='#eef1ee', back='#dfe9e6', ceil='#f0f0ec'); wh = R.c('#f6f6f2', .4); gn = R.c('#4a9a92', .8); R.box(-1.5, 3.4, 0, .5, 3.9, 1.05, wh); R.box(-1.52, 3.36, 1.05, .52, 3.92, 1.09, R.mat('oak', (1.1, 1., .9), .4, img='wood', tile=1.5)); monitor(R, -.9, 3.7, 1.09, math.pi, .45); framed(R, -.5, 4.99, 1.9, 1.5, .42, textpic('clin', 1000, 280, (15, 100, 112), [(500, 140, '青磁クリニック', 'zen-kaku-gothic-new-900', 100, (255, 255, 255))]), '#ffffff', mat=False); [chair(R, -1.25, y, -math.pi/2, gn, wh) for y in (.9, 1.5, 2.1)]; [chair(R, 1.25, y, math.pi/2, gn, wh) for y in (.9, 1.5, 2.1)]; table(R, 1.2, 2.75, .5, .5, .5, wh, wh); books(R, 1.05, 1.35, 2.9, .5, .24, .16, 3); plant(R, 1.2, 4.4, 1.7, seed=21); [framed(R, 1.6, y, 1.6, .5, .7, abstract(f'cl{i}', [(232, 240, 238), (90, 170, 160), (240, 190, 120)], 2), '#c4ccc8', 'r') for i, y in enumerate((1.2, 2.2, 3.2))]; [R.panel(x-.3, y-.3, x+.3, y+.3, 2.8, 26, NEUT, 11) for x in (-.8, .8) for y in (1.1, 3.0)]; R.box(1.0, 4.95, 0, 1.55, 4.99, 2.05, R.mat('oak', (1.1, 1., .9), .4, img='wood', tile=1.5))
@room
def studio(R):
    base(R, 'concrete', 3., (.9, .9, .9), wall='#dedbd4', back='brick_red', ceil='#3a3b3c', skirt=None); ok, bk = R.mat('oak', (.95, .85, .75), .45, img='wood', tile=1.5), R.c('#1c1d1f', .4); S = screens(); r = R.rng
    for i, y in enumerate((1.3, 3.2)): table(R, 0, y, 2.5, .95, .74, ok, bk, legr=.025); [monitor(R, x, y+.2, .74, .1*(-1)**j, .62, S[(i+j) % 3], 2.8) for j, x in enumerate((-.75, .55))]; [office_chair(R, x, y-.75, a, R.c(c, .8)) for x, a, c in ((-.7, .2, '#d8a13a'), (.6, -.3, '#2c4a5a'))]; [R.box(x-.15, y-.2, .742, x+.15, y, .745+.01*r.random(), R.c('#f4f3ef', .8)) for x in (-1.0, -.1, 1.05)]; pendant(R, -.6, y, 1.95, .22, R.c('#c9482c', .4), NEUT, 40); pendant(R, .6, y, 1.95, .22, R.c('#c9482c', .4), NEUT, 40)
    for i in range(14): x, z = -1.3+(i % 7)*.40, 1.15+.62*(i//7)+r.uniform(-.05, .05); w = r.uniform(.24, .34); R.quad([(x-w/2, 5.985, z), (x+w/2, 5.985, z), (x+w/2, 5.985, z+w*1.35), (x-w/2, 5.985, z+w*1.35)], R.mat(f'pin{i}', (1, 1, 1), .7, img=abstract(f'pin{i}', [[(240, 236, 226), (200, 70, 50), (40, 60, 90)], [(30, 44, 60), (240, 200, 110), (220, 220, 214)], [(226, 214, 190), (60, 110, 100), (30, 30, 30)]][i % 3], i % 4), uv=True))
    [books(R, -1.55, .6, 5.95, z, .3, .22, int(z*17)) for z in shelf(R, -1.58, .65, 5.98, .3, .1, .95, 2, bk, None, 0)]; plant(R, 1.2, 5.3, 1.8, seed=22); R.tube([(-1.3, .2, 2.6), (-1.3, 5.8, 2.6)], .05, R.c((.6, .6, .62), .35, 1.), 14); R.tube([(1.2, .2, 2.65), (1.2, 5.8, 2.65)], .02, bk, 8); [R.down(1.2, y, 28, NEUT, 60, z=2.62, to=(.5, y, 0)) for y in (1., 2.6, 4.2)]; [R.down(-.9, y, 22, NEUT, 60, z=2.62, to=(-.8, 6, 1.4)) for y in (4.6,)]
# ---------------------------------------------------------------- run
TARGET = dict(shop=2.6, shop_big=2.6, cafe=1.7, office=1.7, office_dark=.16, home=.9, lobby=2., store=1.1); SPECIAL = dict(bar=.65, books=2.1, watches=1.8, tailor=2.0, tatami=1.3, restaurant=1.2)
FRONT = dict(office_dark=0, bar=.05, books=.40, watches=.15, gallery=.12, lobby=.10, kimono=.25, blinds=0, tatami=0, home=.05)      # share of the light that falls from the window head inwards
from scipy import ndimage as nd
CACHE = WORK+'/tex_cache/rooms'; os.makedirs(CACHE, exist_ok=True)
def bloom(a, s): from scipy import ndimage as nd; return a+.05*np.stack([nd.gaussian_filter(np.minimum(a[..., i], 30), s) for i in range(3)], -1)-.05*a
def sheet():
    from PIL import Image; from tx import srgb; at = np.zeros((RL.PX, RL.PX, 3), np.float32); az = np.ones((RL.PX, RL.PX), np.float32); info = {}; old = json.load(open(OUT+'/rooms.json')); RL.placeholder() if False else None; prev = np.asarray(Image.open(OUT+'/rooms.jpg'), np.float32)/255; pz = np.asarray(Image.open(OUT+'/rooms_z.jpg').resize((RL.PX, RL.PX)), np.float32)/255
    for n, c in CL.items():
        f = f'{CACHE}/{n}.npz'; s_ = np.s_[c['y']-2:c['y']+c['H']+2, c['x']-2:c['x']+c['W']+2]
        if not os.path.exists(f): at[s_] = prev[s_]; az[s_] = pz[s_]; info[n] = {k: old[n][k] for k in ('gain', 'light')}; continue
        q = np.load(f); a, z = q['a'].astype(np.float32), q['z'].astype(np.float32)
        a = np.maximum(a, 0); lum = a@np.array([.2126, .7152, .0722], np.float32); k = SPECIAL.get(n, TARGET[c['kind']])/np.minimum(lum, np.quantile(lum, .97)).mean(); a = bloom(a*k, 3.); g = float(np.clip(np.quantile(a.max(-1), .994), 1.0 if c['kind'] != 'office_dark' else .5, 12)); e = np.clip(srgb(a/g), 0, 1)
        if e.shape[:2] != (c['H'], c['W']): e = np.stack([np.asarray(Image.fromarray(e[..., i]).resize((c['W'], c['H']), Image.LANCZOS)) for i in range(3)], -1); e = e+.35*(e-np.stack([nd.gaussian_filter(e[..., i], .9) for i in range(3)], -1)); z = np.asarray(Image.fromarray(z).resize((c['W'], c['H']), Image.NEAREST))      # enlarged after the gain: no rings round the lamps
        at[s_] = np.pad(e, ((2, 2), (2, 2), (0, 0)), 'edge'); az[s_] = np.pad(np.clip(z, 0, 1), 2, 'edge'); info[n] = dict(gain=round(g, 3), light=[round(float(v), 3) for v in np.minimum(a, g*1.5).mean((0, 1))])
    Image.fromarray((np.clip(at, 0, 1)*255+.5).astype(np.uint8)).save(OUT+'/rooms.jpg', quality=90, subsampling=0 if False else 2, optimize=True); Image.fromarray((np.clip(az, 0, 1)*255+.5).astype(np.uint8)).resize((RL.PX//2, RL.PX//2), Image.NEAREST).save(OUT+'/rooms_z.jpg', quality=90, optimize=True); RL.write(info); print('sheet', os.path.getsize(OUT+'/rooms.jpg')//1024, 'KB', os.path.getsize(OUT+'/rooms_z.jpg')//1024, 'KB')
import json
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k)+1]) if k in a else d; spp, sc, th = opt('--spp', 96), opt('--scale', 1.), opt('--threads', 1); names = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i-1].startswith('--') or a[i-1] == '--sheet')]
    if '--sheet' in a and not names: sheet(); sys.exit()
    for n in names or list(CL):
        c = CL[n]; t0 = time.time(); R = Room(c['w'], c['h'], c['depth'], zlib.crc32(n.encode()) % 9999); ROOM[n](R); R.render(int(c['W']*sc), int(c['H']*sc), f'{CACHE}/{n}', spp, th, front=FRONT.get(n, .22 if c['w'] > 4 else .08)); print(f'{n:12s} {time.time()-t0:6.1f}s  {sum(b["n"] for b in R.B.values())} vertices', flush=True)
        if '--pack' in a: q_ = sheet()
