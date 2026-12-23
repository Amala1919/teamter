"""Files for the web viewer: car.glb with every detail level, shade.png (how open the skin is), ground.png (soft shadow under the car).
Run it from a car's folder, after make.py: python3 ../kit/viewer.py <folder>"""
import sys, os
sys.path[:0] = [os.getcwd()]
import paths, bpy, pickle, numpy as np, scene as S, make, parts, multiprocessing as mp
from PIL import Image
from scipy.ndimage import gaussian_filter
from mathutils.bvhtree import BVHTree
W, H, N = 112, 192, 72
def row(j):
    i = np.arange(N)+.5; r = np.sqrt(i/N); t = i*2.399963; R = np.c_[r*np.cos(t), r*np.sin(t), np.sqrt(1-r*r)].tolist(); y = np.linspace(-3600, 3600, H)[j]; return [sum(T.ray_cast((x, y, 1.), d, 2500)[3] is not None for d in R)/N for x in np.linspace(-2100, 2100, W)]
if __name__ == '__main__':
    D = sys.argv[1]+'/'; os.makedirs(D, exist_ok=True); L = pickle.load(open(paths.W+'parts.pkl', 'rb')); S.reset(); S.car(L, make.AXLES, parts.COCKPIT)
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=D+'car.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='AUTO')
    Image.fromarray(np.asarray(Image.open(S.TEX+S.MAT+'_Paint_Mask.png'))[..., 1]).resize((1024, 1024), Image.BOX).save(D+'shade.png')
    p, w, k, u = L[1]; ms = [m for m, _ in p.values()]+[(m if s > 0 else m.mirror()).shift((s*h, y, r)) for e, (y, h, r) in make.AXLES.items() for m, _ in w[e].values() for s in (1, -1)]
    o = np.cumsum([0]+[len(m.V) for m in ms]); T = BVHTree.FromPolygons(np.concatenate([m.V for m in ms]).tolist(), np.concatenate([m.F+a for m, a in zip(ms, o)]).tolist())
    with mp.get_context('fork').Pool(4) as pool: A = np.array(pool.map(row, range(H)))
    gy, gx = np.mgrid[-1:1:H*1j, -1:1:W*1j]; A = gaussian_filter(A, 1.2)*np.clip((1-np.maximum(np.abs(gx)**2.5, np.abs(gy)**2.5))*2.2, 0, 1); im = np.zeros((H, W, 4), np.uint8); im[..., 3] = (A**1.15*235).clip(0, 255); Image.fromarray(im).resize((W*4, H*4), Image.BICUBIC).save(D+'ground.png')
    print({f: os.path.getsize(D+f) for f in ('car.glb', 'shade.png', 'ground.png')})
