"""The user's three cars (FBX with three detail levels) -> packed blocks for the page. Car axes: x forward, y left, z up, metres.
vertex: tint = palette colour (linear), extra = roughness, metal, material (0 trim 1 paint 2 glass 3 head lamp 4 tail lamp 5 carbon 6 grille) * 30, alpha"""
import sys, os, json, gzip, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
import bpy
from core import WORK
from PIL import Image
import codec
W = os.path.join(WORK, '..'); OUTD = WORK+'/web/data/cars'; os.makedirs(OUTD, exist_ok=True); Image.MAX_IMAGE_PIXELS = None
CARS = [dict(id='crz', path='crz-gt300/CRZ_GT300', file='CRZ_GT300', pre='CRZ', label='CR-Z GT300 No.55', cls='GT300、ハイブリッド', base=2.555, mass=1200, power=310, rev=9000, rf=.355, rr=.355), dict(id='rd350r', path='vemac-rd350r/VEMAC_RD350R', file='VEMAC_RD350R', pre='RD350R', label='VEMAC RD350R No.62', cls='GT300、ミッドシップ', base=2.728, mass=1150, power=300, rev=8500, rf=.34, rr=.355), dict(id='ts010', path='ts010/TOYOTA_TS010', file='TOYOTA_TS010', pre='TS010', label='Toyota TS010 No.36', cls='グループC、1993年', base=2.75, mass=780, power=640, rev=11500, rf=.305, rr=.345)]
MATS = ['Trim', 'Paint', 'Glass', 'HeadLight', 'TailLight', 'Carbon', 'Grille']
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def arrays(o):
    """triangle corners of one object, turned to car axes, about its own origin"""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); lo = np.empty(n*3, 'i4'); me.loop_triangles.foreach_get('loops', lo); mi = np.empty(n, 'i4'); me.loop_triangles.foreach_get('material_index', mi); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(len(me.loops)*3, 'f4'); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(len(me.loops)*2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    M = np.array(o.matrix_world); L = M[:3, :3]; p = co[vi[lo]]@L.T; nn = nr[lo]@np.linalg.inv(L); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; t = M[:3, 3]; names = [m.name.split('_')[-1].split('.')[0] for m in me.materials]; R = lambda v: np.c_[-v[:, 1], v[:, 0], v[:, 2]]; return R(p), R(nn), uv[lo], np.repeat(np.array([MATS.index(x) for x in names])[mi], 3), R(t[None])[0]
if __name__ == '__main__':
    out = []
    for c in CARS:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f"{W}/{c['path']}/{c['file']}.fbx"); T = f"{W}/{c['path']}/Textures/{c['pre']}_"; pal = np.asarray(Image.open(T+'Trim.png').convert('RGB'), float)/255; msk = np.asarray(Image.open(T+'Trim_Mask.png').convert('RGBA'), float)/255; gl = np.asarray(Image.open(T+'Glass.png').convert('RGBA'), float)/255; raw = b''; L = {}
        for l in (0, 1, 2):
            G = {}
            for o in list(bpy.data.objects):
                if o.type != 'MESH' or not o.name.endswith('_LOD%d' % l): continue
                p, n, uv, m, t = arrays(o); k = o.name.rsplit('_', 1)[0]; part = k.lower() if k.startswith(('Wheel', 'Brake')) else 'body'
                if part == 'body': p = p+t
                col = np.ones((len(p), 3)); ex = np.zeros((len(p), 8), np.uint8); px = lambda im, w: im[np.clip(((1-uv[w, 1] % 1)*im.shape[0]).astype(int), 0, im.shape[0]-1), np.clip((uv[w, 0] % 1*im.shape[1]).astype(int), 0, im.shape[1]-1)]
                w = m == 0; q = px(msk, w); col[w] = lin(px(pal, w)); ex[w, 0] = (255*(1-q[:, 3])).round(); ex[w, 1] = (255*q[:, 0]).round(); w = m == 2; q = px(gl, w); col[w] = lin(q[:, :3]); ex[w, 0] = 10; ex[w, 3] = (q[:, 3]*255).round(); w = m == 5; ex[w, 0] = 85; col[w] = .02; w = m == 6; ex[w, 0] = 150; col[w] = .012; ex[m == 1, 0] = 70; ex[m == 3, 0] = 40; ex[m == 4, 0] = 20; ex[:, 2] = m*30
                uv = np.where(((m == 1) | (m == 5) | (m == 6))[:, None], uv, 0.); g = np.where(m == 2, 1, 0)
                for z in (0, 1):
                    w = np.repeat((g == z).reshape(-1, 3)[:, 0], 3)
                    if not w.any(): continue
                    a = G.setdefault((part+('_glass' if z and part == 'body' else ''), tuple(np.round(t, 4)) if part != 'body' else (0, 0, 0)), [[] for _ in range(6)]); [x.append(v[w]) for x, v in zip(a, (p, n, uv, col, ex, m))]
            for (part, t), a in G.items():
                a = [np.concatenate(x) for x in a]; tri = np.arange(len(a[0])).reshape(-1, 3); e, info = codec.encode(a[0], a[1], a[2], a[3], np.zeros(len(a[0])), np.zeros(len(a[0]), int), a[4], np.zeros(len(a[0])), tri, sort=False, fine=1/8192); info.update(off=len(raw), part=part, at=[float(x) for x in t]); raw += e; L.setdefault(l, []).append(info)
        z = gzip.compress(raw, 9, mtime=0); open(f"{OUTD}/{c['id']}.bin", 'wb').write(z); im = Image.open(T+'Paint.png').convert('RGB').resize((2048, 2048), Image.LANCZOS); im.save(f"{OUTD}/{c['id']}.webp", quality=88, method=6); q = {k: v for k, v in c.items() if k not in ('path', 'pre')}; H = [i for i in L[0] if i['part'].startswith('body')]
        q.update(file=f"cars/{c['id']}.bin", bytes=len(z), raw=len(raw), paint=dict(file=f"cars/{c['id']}.webp", bytes=os.path.getsize(f"{OUTD}/{c['id']}.webp")), lods=[L[k] for k in sorted(L)], lo=np.min([i['box'][:3] for i in H], 0).tolist(), hi=np.max([i['box'][3:] for i in H], 0).tolist()); out.append(q); print(c['id'], len(z), q['paint']['bytes'], [sum(i['ni'] for i in L[k])//3 for k in L], q['lo'], q['hi'])
    json.dump(out, open(OUTD+'/cars.json', 'w'))
