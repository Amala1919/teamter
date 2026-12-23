"""Check pictures: shaded views, and the model's edges over the drawing."""
import numpy as np, sys
from PIL import Image
from paths import V as OV, DRAWING
from views import INV
sys.path.insert(0, '../gt300')
from ras import raster
BOX = {'side': (58,440,655,665), 'front': (160,95,545,350), 'rear': (805,95,1190,350), 'top': (705,430,1290,695)}; DEP = {'side': lambda t: t[..., 0], 'front': lambda t: -t[..., 1], 'rear': lambda t: t[..., 1], 'top': lambda t: t[..., 2]}
def overlay(parts, k=3, name='ov', views=('side','front','rear','top')):
    """parts: [(Mesh, rgb)]"""
    T = np.concatenate([m.V[m.F] for m, _ in parts]); I = np.concatenate([np.full(len(m.F), i+1) for i, (m, _) in enumerate(parts)]); C = np.concatenate([np.tile(c, (len(m.F), 1)) for m, c in parts]); im0 = Image.open(DRAWING).convert('RGB'); out = {}
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
    for v in views:
        x0, y0, x1, y1 = BOX[v]; w, h = (x1-x0)*k, (y1-y0)*k; Q = T
        def P(t): a, b = INV[v](t); return np.stack([(a-x0)*k, (b-y0)*k], -1)
        im, ti, _ = raster(Q, I, w, h, P, DEP[v]); e = np.zeros((h, w), bool); e[:, 1:] |= im[:, 1:] != im[:, :-1]; e[1:] |= im[1:] != im[:-1]
        nn = np.where((ti >= 0)[..., None], n[ti], 0)
        for ax in (0, 1): e |= ((nn*np.roll(nn, 1, ax)).sum(-1) < .75) & (ti >= 0) & (np.roll(ti, 1, ax) >= 0)
        g = np.asarray(im0.crop(BOX[v]).resize((w, h), Image.LANCZOS)).astype(float); s = np.full((h, w, 3), 255.); m = ti >= 0; s[m] = C[ti[m]]*(.4+.6*np.abs(n[ti[m]]@np.array([.35,-.45,.82])))[:, None]; o = g*.75+60; o[e] = (0, 40, 255)
        out[v] = (o, s); Image.fromarray(np.concatenate([o, s], 1 if v in ('front','rear') else 0).clip(0, 255).astype(np.uint8)).save(OV+'%s_%s.png' % (name, v))
