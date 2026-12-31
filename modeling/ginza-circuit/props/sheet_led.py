"""props/led.jpg: dark bark with strings of tiny warm lamps, repeats every 0.6 m; entry in sheets.json"""
import numpy as np, json
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
from geo import PROPS
n = 768; T = .6; rng = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n]*(T/n); L = np.zeros((n, n)); W = np.zeros((n, n)); rows = 8; per = 11
for r in range(rows):       # every string climbs by one row per turn, so the picture closes in itself
    for k in range(per):
        px = (k+.5*(r % 2)+rng.uniform(-.16, .16))/per; py = (r+px+rng.uniform(-.10, .10))/rows; j, i = int(py*n) % n, int(px*n) % n; L[j, i] += rng.uniform(.75, 1.2) if rng.random() > .02 else .0
    t = np.arange(n); W[(((r+t/n)/rows+.004*np.sin(t/n*6.283*5+r))*n).astype(int) % n, t] = 1
dot = gf(L, 3.2, mode='wrap')*2*np.pi*3.2**2; halo = gf(L, 9, mode='wrap')*2*np.pi*81; wide = gf(L, 26, mode='wrap')*2*np.pi*26**2; core = np.clip(dot*1.6, 0, 1)
b = gf(rng.normal(size=(n, n)), (14, 4), mode='wrap'); b /= b.std(); b2 = gf(rng.normal(size=(n, n)), (2, 1.2), mode='wrap'); b2 /= b2.std(); bark = np.clip(.5+.16*b+.10*b2, .08, 1); wire = np.clip(gf(W, 1.1, mode='wrap')*2.7, 0, 1); bark = bark*(1-.85*wire)
lit = bark*(.055*halo+.014*wide); C = lit[..., None]*np.array((1., .56, .23))+core[..., None]*np.array((1., .74, .40)); C = np.clip(C, 0, 1)**(1/2.2); Image.fromarray((C*255).round().astype(np.uint8)).save(PROPS+'/led.jpg', quality=92)
f = PROPS+'/sheets.json'; q = json.load(open(f)); q['led'] = dict(file='led.jpg', px=[n, n], repeat=True, items=dict(bark=dict(uv=[0, 0, 1, 1], w=T, h=T, kind='led'))); json.dump(q, open(f, 'w'), indent=1); print('mean', (C**2.2).mean((0, 1)))
