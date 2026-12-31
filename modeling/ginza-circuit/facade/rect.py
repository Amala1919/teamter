"""flatten the aerial wall pictures of each front and lay them out on contact sheets (to look at only)"""
import sys, os, glob, pickle, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
from PIL import Image, ImageDraw
import shapely
FD = WORK+'/facade'; os.makedirs(FD+'/rect', exist_ok=True); IM = {}
def pic(p):
    f = FD+'/img/'+os.path.basename(p)
    if f not in IM: IM[f] = np.asarray(Image.open(f).convert('RGB')) if os.path.exists(f) else None
    return IM[f]
def area(r): return np.cross(r[1:-1]-r[0], r[2:]-r[0]).sum(0)/2
def flat(o, tex, f, S=8, depth=3.):
    """picture of the front, S px per metre, row 0 = top"""
    p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; t = (p1-p0)/f['len']; W = max(4, int(f['len']*S)); H = int((f['z1']-f['z0'])*S); A = np.zeros((H, W, 3), np.uint8); Z = np.full((H, W), -9.)
    X, Y = np.meshgrid((np.arange(W)+.5)/S, f['z1']-(np.arange(H)+.5)/S); P = np.c_[X.ravel(), Y.ravel()]
    for q in o['polys']:
        if q[1] != 'WallSurface' or q[6] not in tex: continue
        a = area(q[3]); l = np.linalg.norm(a)
        if l < 2 or a[:2]@n < .85*l: continue
        r = q[3]; d = (r[:, :2]-p0)@n; u = (r[:, :2]-p0)@t
        if d.max() > 1.5 or d.min() < -depth or u.max() < .3 or u.min() > f['len']-.3: continue
        g = pic(tex[q[6]][0]); uv = tex[q[6]][1]
        if g is None: continue
        uv = uv[:len(r)] if len(uv) >= len(r) else None
        if uv is None: continue
        M = np.c_[u, r[:, 2], np.ones(len(r))]; C, *_ = np.linalg.lstsq(M, uv, rcond=None); inn = shapely.contains_xy(shapely.Polygon(np.c_[u, r[:, 2]]).buffer(0), P[:, 0], P[:, 1])&(d.mean() > Z.ravel())
        w = np.c_[P[inn], np.ones(inn.sum())]@C; h, k = g.shape[:2]; A.reshape(-1, 3)[inn] = g[np.clip(((1-w[:, 1])*h).astype(int), 0, h-1), np.clip((w[:, 0]*k).astype(int), 0, k-1)]; Z.reshape(-1)[inn] = d.mean()
    return A
if __name__ == '__main__':
    F = fronts(); objs = {}; tex = {}; want = {f['b'] for f in F}
    for p in glob.glob(DATA+'/bldg_*.pkl'):
        d = pickle.load(open(p, 'rb')); objs.update({o['id']: o for o in d['objs'] if o['id'] in want}); tex.update(d['tex'])
    for f in F: Image.fromarray(flat(objs[f['b']], tex, f)).save(FD+f'/rect/{f["id"]}.png')
    import collections
    G = {f['id']: f for f in F}
    def sheet(ids, name, h=420):
        ims = []
        for i in ids:
            a = Image.open(FD+f'/rect/{i}.png'); k = min(h/a.height, 9*1/8*1.2, 620/a.width); ims.append((i, a.resize((max(30, int(a.width*k)), int(a.height*k)), Image.LANCZOS)))
        rows = [[]]; x = 0
        for i, a in ims:
            if x+a.width+8 > 1900: rows.append([]); x = 0
            rows[-1].append((x, i, a)); x += a.width+8
        S = Image.new('RGB', (1900, len(rows)*(h+16)), 'white'); d = ImageDraw.Draw(S)
        for r, R in enumerate(rows):
            for x, i, a in R: S.paste(a, (x, r*(h+16)+14+h-a.height)); d.text((x, r*(h+16)+1), f'{i} {G[i]["len"]:.0f}x{G[i]["z1"]-G[i]["z0"]:.0f}', fill='red')
        S.save(FD+f'/{name}.png'); print(name, S.size)
    o = [f['id'] for f in F]; [sheet(o[k:k+22], f'sheet{k//22}') for k in range(0, len(o), 22)]
