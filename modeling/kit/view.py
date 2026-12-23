"""Pictures of the exported files, back faces not drawn, as in a game. Run it from a car's folder:
python3 ../kit/view.py <views> <w> <h> <samples> <sheet name> [glb|fbx0|fbx1|fbx2]   one process per view, four at a time"""
import sys, os, subprocess
sys.path[:0] = [os.getcwd()]
import paths
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def one(v, w, h, n, name, src):
    import bpy, scene as S
    S.reset()
    if src == 'glb': bpy.ops.import_scene.gltf(filepath=S.WORK+S.FILE+'.glb')
    else:
        bpy.ops.import_scene.fbx(filepath=S.OUT+S.FILE+'.fbx')
        for o in list(bpy.data.objects):
            if '_LOD' in o.name and not o.name.endswith('_LOD'+src[3]): bpy.data.objects.remove(o)
    for m in bpy.data.materials:
        if m.name == S.MAT+'_Paint': b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .03
        S.onesided(m)
    S.studio(); S.shoot([v], name, w, h, n)
if __name__ == '__main__':
    v = sys.argv[1].split(','); w, h, n = map(int, sys.argv[2:5]); name = sys.argv[5]; src = sys.argv[6] if len(sys.argv) > 6 else 'glb'
    if len(v) == 1: one(v[0], w, h, n, name, src); sys.exit()
    run = lambda k: subprocess.run([sys.executable, __file__, k]+sys.argv[2:5]+[name, src], capture_output=True, text=True)
    with ThreadPoolExecutor(4) as pool: r = list(pool.map(run, v))
    for q in r: print(q.stderr[-900:]) if q.returncode else None
    im = [Image.open(paths.V+'%s_%s.png' % (name, k)).convert('RGB') for k in v]; c = Image.new('RGB', (w*min(2, len(im)), h*((len(im)+1)//2)))
    for i, a in enumerate(im): c.paste(a, ((i % 2)*w, (i//2)*h))
    c.save(paths.V+name+'.png')
