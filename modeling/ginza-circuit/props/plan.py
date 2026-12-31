"""plan.py out.png s0 s1 [scale]: drawing of all placements around a stretch, seen from above"""
import sys, colorsys
from lay import *
from PIL import Image, ImageDraw
out, s0, s1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); LIB = WORK+'/props/lib'; Q = json.load(open(WORK+'/props/placed.json')); p = C.c[np.arange(int(s0), int(s1)) % N]; m0, m1 = p.min(0)-28, p.max(0)+28; Z = float(sys.argv[4]) if len(sys.argv) > 4 else 1500/max(m1-m0); f = lambda q: [((x-m0[0])*Z, (m1[1]-y)*Z) for x, y in np.asarray(q)[:, :2]]; W, H = ((m1-m0)*Z).astype(int); im = Image.new('RGB', (W, H), '#cfc6b8'); d = ImageDraw.Draw(im)
def poly(g, c):
    for q in polys(g): d.polygon(f(q.exterior.coords), fill=c); [d.polygon(f(h.coords), fill='#cfc6b8') for h in q.interiors]
poly(ROAD.intersection(shapely.box(*m0, *m1)), '#77797d'); [poly(b, '#e9ecff') for b in BL if b.intersects(shapely.box(*m0, *m1))]; [poly(b, '#caa0ff') for b in PR if b.intersects(shapely.box(*m0, *m1))]
for sd, b in ((1, C.barL), (-1, C.barR)): d.line(f(np.r_[C.c+sd*C.n*b[:, None]]), fill='red', width=1)
COL = [('barrier', '#222222'), ('board', None), ('gate', '#ffd000'), ('pitwall', '#a00000'), ('garage', '#d06020'), ('pitstand', '#802080'), ('lamp', '#ff8800'), ('ginkgo', '#c8a800'), ('kats', '#607020'), ('zelk', '#406040'), ('stand', '#3060c0'), ('truck', '#c03060'), ('van', '#c06080'), ('signal', '#00a0a0'), ('sign', '#0040ff'), ('flood', '#ff00ff'), ('tv', '#ff60ff'), ('tyrew', '#000000'), ('eblock', '#3090ff'), ('litter', '#a08040'), ('tree', None), ('drain', '#333333'), ('manhole', '#333333'), ('banner', None)]
for n, L in Q.items():
    c = next((v for k, v in COL if n.startswith(k)), '#208040')
    if c is None: continue
    q = json.load(open(f'{LIB}/{n}.json')); a, b, e, g = q['lo'][0], q['lo'][1], q['hi'][0], q['hi'][1]
    tr = n.startswith(('ginkgo', 'kats', 'zelk'))
    for x, y, z, yaw, sc, _ in L:
        if not (m0[0] < x < m1[0] and m0[1] < y < m1[1]): continue
        if tr: d.ellipse([(x-m0[0]-.4)*Z, (m1[1]-y-.4)*Z, (x-m0[0]+.4)*Z, (m1[1]-y+.4)*Z], fill=c); r = e*sc; d.ellipse([(x-m0[0]-r)*Z, (m1[1]-y-r)*Z, (x-m0[0]+r)*Z, (m1[1]-y+r)*Z], outline=c); continue
        k = np.array([(a, b), (e, b), (e, g), (a, g)])*sc; co, si = np.cos(yaw), np.sin(yaw); k = np.c_[k[:, 0]*co-k[:, 1]*si+x, k[:, 0]*si+k[:, 1]*co+y]; d.polygon(f(k), fill=c, outline='black'); d.line(f([k[1:3].mean(0), k.mean(0)]), fill='white')
        if not n.startswith(('barrier', 'pitwall', 'tyrew', 'eblock', 'drain', 'manhole', 'litter', 'rail', 'cone', 'water', 'hedge', 'planter')): d.text(f([(x, y)])[0], n[:9], fill='black')
for s in range(int(s0)//20*20, int(s1), 20): d.text(f([C.c[s % N]])[0], str(s), fill='white')
im.save(out)
