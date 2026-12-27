"""Quick pictures of the raw pieces with flat colours: python3 look.py <kettle|lantern|crew> <view,view> [open]"""
import sys, importlib, time, subprocess, paths
if ',' in sys.argv[2]:
    from concurrent.futures import ThreadPoolExecutor
    V = sys.argv[2].split(','); r = list(ThreadPoolExecutor(2).map(lambda v: subprocess.run([sys.executable, __file__, sys.argv[1], v]+sys.argv[3:], capture_output=True, text=True), V)); [print(q.stdout[-400:], q.stderr[-700:] if q.returncode else '') for q in r]
    from PIL import Image
    im = [Image.open(paths.V+'%s_%s.png' % (sys.argv[1], v)).convert('RGB') for v in V]; w, h = im[0].size; c = Image.new('RGB', (w*min(2, len(im)), h*((len(im)+1)//2))); [c.paste(a, ((i % 2)*w, (i//2)*h)) for i, a in enumerate(im)]; c.save(paths.V+sys.argv[1]+'.png'); sys.exit()
import bpy, numpy as np, looks, scene as S; from mathutils import Matrix, Vector
t = time.time(); h = importlib.import_module(sys.argv[1]).build(); S.reset(); D = {}; opened = 'open' in sys.argv
for p in h.P: D.setdefault((p['node'], p['look']), []).append(p)
from mesh import join
swing = importlib.import_module(sys.argv[1]).OPEN if opened else {}
for (n, l), q in D.items():
    m = join([p['m'] for p in q]); me = bpy.data.meshes.new(n); at = np.zeros(3)
    if n in swing: ax, deg, lift = swing[n]; piv = h.nodes[n][1]; B = np.array(Matrix.Rotation(np.radians(deg), 3, Vector(ax))); m.V = (m.V-piv)@B.T+piv+lift; m.N = m.N@B.T
    me.from_pydata((m.V*.001).tolist(), [], m.F.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(m.F)); me.normals_split_custom_set_from_vertices(m.N.tolist()); me.materials.append(looks.flat(l)); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
print(h.name, 'pieces', len(h.P), 'triangles', sum(len(p['m'].F) for p in h.P), {z: sum(len(p['m'].F) for p in h.P if p['zone'] == z) for z in ('ext', 'int')}, 'build s', round(time.time()-t, 1)); looks.stage()
TALL = {'left': ((38, .6, 9), (0, .6, 9.2), 32), 'f34': ((25, 25, 11), (0, .9, 8.9), 38), 'r34': ((23, -27, 12), (0, 0, 9), 38), 'far': ((-31, 11, 10), (0, .4, 9), 38), 'in1': ((10.5, 0, 5), (0, 0, 4.5), 42), 'in2': ((11, 0, 8), (0, 0, 7.4), 42), 'in3': ((12, 0, 11.4), (0, 0, 10.4), 42), 'in4': ((9, 0, 14.4), (0, 0, 13.6), 42)}
CAM = {'left': ((30, 1, 7.5), (0, 1, 7), 34), 'f34': ((19, 21, 9), (0, .8, 6.6), 38), 'r34': ((17, -22, 10), (0, 0, 6.6), 38), 'far': ((-24, 9, 8), (0, .5, 6.6), 38), 'in1': ((13, 0, 5), (0, 0, 4.6), 42), 'in2': ((13, 0, 8), (0, 0, 7.4), 42), 'in3': ((10, 0, 10.6), (0, 0, 9.9), 42), 'in4': ((9, 0, 14), (0, 0, 13.4), 42), 'low': ((9, 13, 2.2), (0, 2, 5), 50), 'crew': ((5.5, 0, 1.4), (0, 0, .62), 36), 'crewb': ((-3.5, 3.5, 1.6), (0, 0, .6), 36), 'props': ((6, 0, 3), (0, 0, .3), 36)}
looks.shoot((TALL if sys.argv[1] == 'lantern' else CAM).get(sys.argv[2]) or CAM[sys.argv[2]], paths.V+'%s_%s.png' % (sys.argv[1], sys.argv[2]), 960, 800 if sys.argv[1] != 'crew' else 540, 14); print('s', round(time.time()-t, 1))
