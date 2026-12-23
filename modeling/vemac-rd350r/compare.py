"""compare.py <mesh pickle | glb> <photo letters> : the model seen by the camera of each photo, next to it and as red outlines on top of it."""
import paths, sys, pickle, numpy as np, bpy, os
from mathutils import Matrix
from scipy.spatial.transform import Rotation as R
from scipy import ndimage as nd
from PIL import Image
from scene import onesided
FILE = {'A': 'rds350.png', 'B': 'view_Motegi-2005-09-04-062.jpg', 'C': 'view_Fuji-2005-05-04-062.jpg', 'D': 'view_Sugo-2006-07-23-096.jpg', 'E': 'view_Okayama-2006-04-09-096.jpg'}
CROP = {'A': (20, 60, 1500, 830), 'B': (20, 100, 790, 345), 'C': (50, 120, 780, 400), 'D': (10, 50, 790, 400), 'E': (15, 90, 790, 340)}
def shot(parts, k, cams, n=6):
    """parts: [(Mesh, rgb)], or 'glb' for the exported car in its paint"""
    C, _, SIZE = cams; c = C[k]; w, h = SIZE[k]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = n; s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.transparent_max_bounces = 24; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True
    q = 2 if w < 1000 else 1; s.render.resolution_x, s.render.resolution_y = w*q, h*q
    if parts == 'glb':
        bpy.ops.import_scene.gltf(filepath=paths.W+paths.FILE+'.glb'); [onesided(m) for m in bpy.data.materials]
    for i, (m, col) in enumerate(parts if parts != 'glb' else []):
        me = bpy.data.meshes.new('m'); me.from_pydata((m.V*.001).tolist(), [], m.F.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(m.F)); me.normals_split_custom_set_from_vertices(m.N.tolist()); t = bpy.data.materials.new('t'); t.use_nodes = True; b = next(x for x in t.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .35; onesided(t); me.materials.append(t); bpy.context.collection.objects.link(bpy.data.objects.new('m', me))
    r = R.from_rotvec(c[:3]).as_matrix(); p = -r.T@c[3:6]; M = np.eye(4); M[:3, :3] = r.T@np.diag([1, -1, -1]); M[:3, 3] = p; cam = bpy.data.cameras.new('c'); cam.lens = float(np.exp(c[6])*1000)*36/w; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'; cam.clip_end = 500; o = bpy.data.objects.new('c', cam); o.matrix_world = Matrix(M.tolist()); bpy.context.collection.objects.link(o); s.camera = o
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; next(x for x in wd.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (.55, .58, .62, 1); L = bpy.data.lights.new('s', 'SUN'); L.energy = 3; L.angle = .1; l = bpy.data.objects.new('s', L); l.rotation_euler = (.5, .35, 0); bpy.context.collection.objects.link(l)
    f = paths.V+'raw_%s.png' % k; s.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGBA'), q
def sheet(im, q, k):
    P = Image.open(os.path.join(paths.PHOTOS, FILE[k])).convert('RGB'); w, h = P.size; P = P.resize((w*q, h*q), Image.LANCZOS); a = np.asarray(im).astype(float); g = nd.gaussian_filter(a[..., :3].mean(2)*a[..., 3]/255, .7); e = np.hypot(nd.sobel(g, 0), nd.sobel(g, 1)); al = a[..., 3]; ea = np.hypot(nd.sobel(al, 0), nd.sobel(al, 1)); m = np.clip(np.maximum(e/90, ea/300), 0, 1)[..., None]
    o = np.asarray(P).astype(float); o = o*(1-m)+np.array([255, 0, 0])*m; bg = Image.new('RGBA', im.size, (90, 95, 100, 255)); bg.alpha_composite(im); box = [v*q for v in CROP[k]]; A, B = Image.fromarray(o.astype(np.uint8)).crop(box), bg.convert('RGB').crop(box); c = Image.new('RGB', (A.width, A.height*2)); c.paste(A, (0, 0)); c.paste(B, (0, A.height)); return c
if __name__ == '__main__':
    parts = 'glb' if sys.argv[1] == 'glb' else pickle.load(open(sys.argv[1], 'rb')); cams = pickle.load(open(os.environ.get('CAMS', paths.W+'cams.pkl'), 'rb'))
    for k in sys.argv[2]: sheet(*shot(parts, k, cams), k).save(paths.V+'match_%s.png' % k)
