"""Simple stand-ins (houses as boxes with shops, a plain street, pictures, light) for parts that are not there yet, so that the page always runs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from PIL import Image, ImageDraw, ImageFilter
S = WORK+'/standin'
WALL = ['stone_light', 'stone_dark', 'tile_white', 'tile_brown', 'metal_panel', 'concrete_panel', 'stone_warm', 'terracotta']
ROOM = ['shop_a', 'shop_b', 'cafe_a', 'office_a', 'office_b', 'dark_a']
def houses():
    M = Mesh(); R = np.random.default_rng(3); Z = np.array([0, 0, 1.])
    for f in fronts():
        p0, p1 = np.array([*f['p0'], 0.]), np.array([*f['p1'], 0.]); n = np.array([*f['n'], 0.]); t = (p1-p0)/max(f['len'], .1); L = f['len']; z0 = f['z0']; z1 = max(f['z1'], z0+6); mat = WALL[R.integers(len(WALL))]
        M.quad('solid', [p0+Z*(z0-.5), p1+Z*(z0-.5), p1+Z*z1, p0+Z*z1], mat)
        fl = 3.6; k = max(int((L-1)//3.2), 1); w = (L-1)/k-.5
        if L < 3: continue
        for j in range(int((min(z1, z0+42)-z0)//fl)):
            for i in range(k):
                a = p0+t*(.75+i*(w+.5))+n*.02+Z*(z0+j*fl+(.35 if j == 0 else 1.0)); h = 2.9 if j == 0 else 1.9; room = ROOM[R.integers(3) if j == 0 else 3+min(R.integers(4), 2)]; c = R.uniform(.7, 1.3)
                M.quad('glass', [a, a+t*w, a+t*w+Z*h, a+Z*h], 'room:'+room, tint=(c, c, c), size=(w, h))
        if L > 5: a = p0+t*1+n*.3+Z*(z0+3.35); M.quad('sign', [a, a+t*min(L-2, 6), a+t*min(L-2, 6)+Z*.6, a+Z*.6], 'shop', uv=[(0, 0), (1, 0), (1, .1), (0, .1)], glow=4., tint=(1, .9, .75))
        for i in range(int(L//6)): q = place(p0+t*(3+6*i)+n*.05+Z*(z0+3.1), np.arctan2(t[1], t[0])); M.box((-.1, -.5, 0), (.1, 0, .12), 'steel_paint', q, tint=(.1, .1, .1))
    M.save(S+'/facade/fronts/all.npz')
def street():
    C = Course(); M = Mesh(); d = np.array([-20, -13, -9, -6, -3, 0, 3, 6, 9, 13, 20.]); s = np.arange(0, C.N+1, 2.); P = C.pos(np.repeat(s, len(d)), np.tile(d, len(s))); P[:, 2] = ground(P[:, :2]); n = len(d); uv = np.c_[np.repeat(s, n), np.tile(d, len(s))]
    i = (np.arange(len(s)-1)[:, None]*n+np.arange(n-1)[None]).ravel(); T = np.concatenate([np.c_[i, i+n, i+n+1], np.c_[i, i+n+1, i+1]]); M.add('solid', P, T, uv, 'asphalt', nrm=(0, 0, 1)); M.save(S+'/ground/road_all.npz')
    M = Mesh()
    for side, bar in ((1, C.barL), (-1, C.barR)):
        for a in range(0, C.N, 4):
            x = C.pos(a+2., side*(np.interp(a+2, np.arange(C.N), bar)+.3)); M.box((-1.98, -.3, 0), (1.98, .3, .95), 'concrete', place(x, C.yaw(a+2.)))
    M.save(S+'/landmark/barrier.npz'); M = Mesh()
    for a in range(0, C.N):
        for side, w in ((1, C.hwL), (-1, C.hwR)):
            p = np.array([C.pos(a+x, side*(w[a]-y), .012) for x, y in ((0, .2), (1, .2), (1, .08), (0, .08))]); k = np.cross(p[1]-p[0], p[2]-p[0])[2]; M.quad('solid', p if k > 0 else p[::-1], 'line_white')
    M.save(S+'/ground/marks_all.npz')
def rooms(px=1024):
    """rooms seen from the window plane: back wall in the middle, sides in perspective"""
    f = S+'/rooms.jpg'; im = Image.new('RGB', (px, px)); D = ImageDraw.Draw(im); J = {}; R = np.random.default_rng(5); g = px//3; col = [(255, 214, 160), (240, 236, 225), (255, 190, 120), (225, 235, 245), (235, 235, 225), (26, 28, 34)]
    for i, r in enumerate(ROOM):
        x, y = (i % 3)*g, (i//3)*g; c = np.array(col[i]); s = lambda k: tuple(int(v) for v in np.clip(c*k, 0, 255)); m = int(g*.27); D.rectangle([x, y, x+g, y+g], fill=s(.45)); D.polygon([(x, y), (x+g, y), (x+g-m, y+m), (x+m, y+m)], fill=s(.95)); D.polygon([(x, y+g), (x+g, y+g), (x+g-m, y+g-m), (x+m, y+g-m)], fill=s(.3)); D.rectangle([x+m, y+m, x+g-m, y+g-m], fill=s(.62))
        for k in range(14): a = R.integers(m, g-m); b = R.integers(int(g*.45), g-m); w = R.integers(8, 30); D.rectangle([x+a, y+b, x+a+w, y+g-m+R.integers(0, 20)], fill=tuple(int(v) for v in R.integers(10, 220, 3)*(.15 if i == 5 else .8)))
        for k in range(3): D.ellipse([x+g*(.3+.2*k)-6, y+m*.6-3, x+g*(.3+.2*k)+6, y+m*.6+3], fill=(255, 255, 240) if i < 5 else (30, 30, 36))
        J[r] = dict(uv=[x/px, 1-(y+g)/px, (x+g)/px, 1-y/px], w=3, h=2.9, depth=4, kind='shop', light=[1, .85, .6])
    os.makedirs(S, exist_ok=True); im.save(f, quality=90); return f, J
def layer(name, px=256):
    """flat noisy picture for a material that is not painted yet"""
    R = np.random.default_rng(sum(map(ord, name))); base = dict(asphalt=(.045, .045, .05), concrete=(.4, .39, .37), line=(.7, .7, .7), stone_light=(.6, .56, .5), stone_dark=(.1, .1, .11), tile=(.6, .6, .58), metal=(.5, .51, .53), brick=(.35, .13, .09), far=(.3, .3, .3), rubber=(.02, .02, .02), wood=(.3, .18, .09), paving=(.3, .29, .28)); c = np.array(next((v for k, v in base.items() if name.startswith(k)), (.6, .6, .6)))
    n = R.normal(0, 1, (px, px)); n = np.asarray(Image.fromarray((128+n*30).clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), float)/128-1; a = np.clip(c*(1+n[..., None]*.8), 0, 1)**(1/2.2); N = np.stack([.5+n*.12, .5+np.roll(n, 3, 0)*.12, np.full((px, px), .75)], -1); m = np.stack([np.ones((px, px)), .5+n*.4, np.zeros((px, px))], -1)
    if name.startswith('far'):
        y, x = np.mgrid[:px, :px]*4./px % 1; w = (x > .18) & (x < .82) & (y > .25) & (y < .8); m[..., 2] = w; a[w] = .25
    I = lambda q: Image.fromarray((np.clip(q, 0, 1)*255).astype(np.uint8)); return I(a), I(N), I(m)
def sky(w=1024, h=512):
    el = (0.5-(np.arange(h)+.5)/h)*np.pi; az = (np.arange(w)+.5)/w*2*np.pi; A, E = np.meshgrid(az, el); west = .5+.5*np.cos(A-np.radians(205)); u = np.clip(np.sin(E), 0, 1)[..., None]; z = np.array([.09, .14, .26]); hor = np.array([.35, .36, .42])+west[..., None]**3*np.array([.55, .2, .0]); c = z+(hor-z)*np.exp(-u*4.5)
    R = np.random.default_rng(1); n = sum(np.asarray(Image.fromarray(R.random((4*2**k, 8*2**k)).astype('f4')).resize((w, h), Image.BICUBIC))*.5**k for k in range(5))-.95; cl = np.clip(n*1.6, 0, 1)[..., None]*np.clip(E*3, 0, 1)[..., None]; c = c*(1-cl*.45)+cl*np.array([.12, .12, .15]); return np.where(E[..., None] < 0, .05, c)
def env(pos, F, SKY, w=256, h=128):
    """panorama at a place: sky + walls of the house fronts with lit windows. two pictures (sky part, lamp part)"""
    az = (np.arange(w)+.5)/w*2*np.pi; d = np.c_[np.cos(az), np.sin(az)]; p = np.asarray(pos[:2]); a, b = F[0]-p, F[1]-p; e = b-a; cr = lambda u, v: u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0]; D_, E_ = d[:, None], e[None]; det = cr(D_, E_); det = np.where(abs(det) < 1e-9, 1e-9, det); t = cr(a[None], E_)/det; u = cr(a[None], D_)/det; t = np.where((t > .3) & (u >= -.01) & (u <= 1.01), t, 1e9); i = t.argmin(1); D = t.min(1); U = u[np.arange(w), i]*np.linalg.norm(e, axis=1)[i]
    el = (0.5-(np.arange(h)+.5)/h)*np.pi; Z = np.tan(el)[:, None]*D[None]+pos[2]; base = F[2][i][None]; wall = (D[None] < 900) & (Z < F[3][i][None]) & (Z > base); gr = (el[:, None] < 0) & ~wall; sk = SKY[(np.arange(h)*SKY.shape[0]//h)[:, None], (np.arange(w)*SKY.shape[1]//w)[None]].copy(); sk[wall] = .06; sk[gr] = .04; L = np.zeros((h, w, 3)); zz = Z-base; fl = np.floor(zz/3.6); col = np.floor(U/3.2)[None]; on = (np.sin(fl*12.9+col*78.2+i[None]*3.1)*43758.5 % 1 < .5) & (zz/3.6 % 1 > .25) & (zz/3.6 % 1 < .8) & ((U/3.2 % 1)[None] < .8); L[wall & on] = (1.6, 1.4, 1.1); L[wall & (zz < 3.4)] = (4, 3, 1.9); L[gr] = (.12, .1, .07); return sk, L
if __name__ == '__main__': houses(); street(); print('stand-ins written')
