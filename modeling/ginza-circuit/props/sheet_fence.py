"""props/fence.png: chain-link mesh that repeats every 0.4 m (6 x 6 diamonds, wire 4 mm), colour + alpha; entry in sheets.json"""
import numpy as np, json, os
from PIL import Image
from geo import PROPS
n = 1024; T = .4; k = 6; y, x = np.mgrid[0:n, 0:n]*(T/n)*1.0; p = T/k; r = .0022
def band(u): v = (u/p+.5) % 1-.5; return v*p/np.sqrt(2), np.floor(u/p+.5)      # distance to the nearest wire axis, wire number
a, ia = band(x+y); b, ib = band(x-y); ja = np.floor((x-y)/p); jb = np.floor((x+y)/p)
def wire(d): t = np.clip(d/r, -1, 1); cov = np.clip((r-np.abs(d))/(T/n)+.5, 0, 1); return cov, np.sqrt(1-t*t*.98), t
ca, ha, ta = wire(a); cb, hb, tb = wire(b); over = ((ia+ib) % 2 == 0)        # weave: which wire lies on top at a crossing
wa = np.where(over, ca, ca*(1-cb)); wb = np.where(over, cb*(1-ca), cb); al = np.clip(wa+wb, 0, 1)
rng = np.random.default_rng(3); from scipy.ndimage import gaussian_filter as gf
noise = gf(rng.normal(size=(n, n)), 5, mode='wrap'); noise /= noise.std()
sh = (wa*(.30+.55*ha-.18*ta)+wb*(.30+.55*hb-.18*tb))/np.maximum(al, 1e-3); near = np.exp(-(np.minimum(np.abs(a), 1)/(.006))**2)*np.exp(-(np.abs(b)/.006)**2); sh = sh*(1-.35*near)*(1+.06*noise)
# colour also between the wires (for the smaller copies)
m = gf(sh*al, 8, mode='wrap')/np.maximum(gf(al, 8, mode='wrap'), 1e-3); sh = np.where(al > .02, sh, m); sh = np.clip(sh, 0, 1); rgb = np.stack([sh*.78, sh*.80, sh*.82], -1)
Image.fromarray((np.dstack([rgb, al])*255).round().astype(np.uint8), 'RGBA').save(PROPS+'/fence.png', optimize=True); f = PROPS+'/sheets.json'; q = json.load(open(f)) if os.path.exists(f) else {}
q['fence'] = dict(file='fence.png', px=[n, n], repeat=True, cover=round(float(al.mean()), 3), items=dict(mesh=dict(uv=[0, 0, 1, 1], w=T, h=T, kind='fence'))); json.dump(q, open(f, 'w'), indent=1); print('cover', al.mean())
