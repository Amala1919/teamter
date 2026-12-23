"""Pictures of the exported files: python3 view.py <views> <w> <h> <samples> <sheet name> [glb|fbx0|fbx1|fbx2]"""
import sys, bpy, scene as S; from PIL import Image
v = sys.argv[1].split(','); w, h, n = map(int, sys.argv[2:5]); name = sys.argv[5]; src = sys.argv[6] if len(sys.argv) > 6 else 'glb'; S.reset()
if src == 'glb': bpy.ops.import_scene.gltf(filepath=S.WORK+'CRZ_GT300.glb')
else:
    bpy.ops.import_scene.fbx(filepath=S.OUT+'CRZ_GT300.fbx')
    for o in list(bpy.data.objects):
        if '_LOD' in o.name and not o.name.endswith('_LOD'+src[3]): bpy.data.objects.remove(o)
m = bpy.data.materials.get('CRZ_Paint')
if m: b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .03
S.studio(); S.shoot(v, name, w, h, n); im = [Image.open(S.OV+'%s_%s.png' % (name, k)).convert('RGB') for k in v]; c = Image.new('RGB', (w*min(2, len(im)), h*((len(im)+1)//2)))
for i, a in enumerate(im): c.paste(a, ((i % 2)*w, (i//2)*h))
c.save(S.OV+name+'.png')
