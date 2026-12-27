"""Pictures of the exported FBX files, back faces in magenta as a warning: python3 view.py <kettle|lantern|crew|cargo> <view,view> [open] [night] [lod1|lod2] [w h samples]"""
import sys, os, subprocess, time, paths
V = {'kettle': {'left': ((30, 1, 7.5), (0, 1, 7), 34), 'f34': ((19, 21, 9), (0, .8, 6.6), 38), 'r34': ((17, -22, 10), (0, 0, 6.6), 38), 'far': ((-24, 9, 8), (0, .5, 6.6), 38), 'f1': ((9.5, .5, 5.2), (0, .3, 4.5), 48), 'f2': ((9.5, 0, 8), (0, 0, 7.2), 48), 'f3': ((8, 0, 10.8), (0, 0, 9.9), 42), 'low': ((9, 13, 2.2), (0, 2, 5), 50), 'back': ((-12, -9, 5), (-3, -2, 6), 46), 'under': ((7, 10, .6), (0, 0, 2.6), 60)},
     'lantern': {'left': ((38, .6, 9), (0, .6, 9.2), 32), 'f34': ((25, 25, 11), (0, .9, 8.9), 38), 'r34': ((23, -27, 12), (0, 0, 9), 38), 'far': ((-31, 11, 10), (0, .4, 9), 38), 'f1': ((8, 0, 5), (0, 0, 4.5), 44), 'f2': ((8.5, 0, 8), (0, 0, 7.3), 48), 'f3': ((9, 0, 11.2), (0, 0, 10.3), 48), 'f4': ((8.5, 0, 14.6), (0, 0, 13.6), 42), 'low': ((9, 14, 2.2), (0, 2, 7), 52), 'back': ((-12, -9, 6), (-2, -2, 7), 50), 'under': ((7, 10, .6), (0, 0, 2.6), 60)},
     'crew': {'front': ((.9, 5.2, 1.3), (0, 0, .62), 40), 'back': ((-1.5, -5, 1.6), (0, 0, .6), 40)}, 'cargo': {'front': ((2, 5, 2.8), (0, 0, .3), 42)}}
def one(what, v, flags, w, h, n):
    import bpy, numpy as np, scene as S, looks, make, importlib
    from mathutils import Matrix, Vector
    name = {'kettle': 'Yuwakashimaru', 'lantern': 'Yobinto', 'crew': 'RH_Crew', 'cargo': 'RH_Cargo'}[what]; S.reset(); make.glass_texture(); bpy.ops.import_scene.fbx(filepath=paths.W+paths.FILE+'/'+name+'.fbx'); lod = '_LOD'+next((f[3] for f in flags if f.startswith('lod')), '0')
    for o in list(bpy.data.objects):
        if ('_LOD' in o.name and not o.name.endswith(lod)) or o.name.startswith(('Col_', 'Trigger_')): bpy.data.objects.remove(o)
    old = {m.name: m for m in bpy.data.materials}
    for k, m in old.items(): m.name = 'old_'+k
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for s in o.material_slots: s.material = make.material(s.material.name[4:])
    for m in list(bpy.data.materials):
        if m.name.startswith('old_') or 'Glass' in m.name: continue
        T = m.node_tree; o = next(k for k in T.nodes if k.type == 'OUTPUT_MATERIAL'); a = o.inputs['Surface'].links[0].from_socket; g = T.nodes.new('ShaderNodeNewGeometry'); x = T.nodes.new('ShaderNodeMixShader'); e = T.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, .8, 1); lp = T.nodes.new('ShaderNodeLightPath'); mu = T.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 3; T.links.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); T.links.new(mu.outputs[0], e.inputs[1]); T.links.new(g.outputs['Backfacing'], x.inputs[0]); T.links.new(a, x.inputs[1]); T.links.new(e.outputs[0], x.inputs[2]); T.links.new(x.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.update()
    if what in ('kettle', 'lantern'):
        if 'open' in flags:
            for n_, (ax, deg, _) in importlib.import_module(what).OPEN.items():
                o = bpy.data.objects[n_]; M = o.matrix_world.copy(); o.matrix_world = Matrix.Translation(M.translation) @ Matrix.Rotation(np.radians(deg), 4, Vector(ax)) @ Matrix.Translation(-M.translation) @ M
        if 'open' in flags or 'night' in flags:
            for o in bpy.data.objects:
                if o.name.startswith(('Light_', 'Fire')) and o.type == 'EMPTY' and o.name != 'FireDoor': l = bpy.data.lights.new('l', 'POINT'); l.energy = 260 if 'night' in flags else 150; l.color = (1, .74, .42); l.shadow_soft_size = .25; q = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(q); q.location = o.matrix_world.translation+Vector((-.35, 0, 0))
    else:
        R = [o for o in bpy.data.objects if o.parent is None]
        for i, o in enumerate(sorted(R, key=lambda o: o.name)): o.location = o.location+Vector(((i-(len(R)-1)/2)*(1.05 if what == 'crew' else 1.), 0, 0))
    looks.stage('night' in flags); p, t, f = V[what][v]; c = lambda q: (-q[0], -q[1], q[2]); looks.shoot((c(p), c(t), f), paths.V+'v_%s_%s.png' % (what, v), w, h, n)
if __name__ == '__main__':
    a = sys.argv; num = [int(x) for x in a[3:] if x.isdigit()] or [960, 800, 12]; fl = [x for x in a[3:] if not x.isdigit()]; vs = a[2].split(',')
    if len(vs) == 1: one(a[1], vs[0], fl, *num); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    import numpy as np
    r = list(ThreadPoolExecutor(2).map(lambda v: subprocess.run([sys.executable, __file__, a[1], v]+a[3:], capture_output=True, text=True), vs)); [print(q.stderr[-900:]) for q in r if q.returncode]
    im = [Image.open(paths.V+'v_%s_%s.png' % (a[1], v)).convert('RGB') for v in vs]; c = Image.new('RGB', (num[0]*min(2, len(im)), num[1]*((len(im)+1)//2)))
    for i, m in enumerate(im): c.paste(m, ((i % 2)*num[0], (i//2)*num[1])); q = np.asarray(m).astype(int); print(vs[i], 'back faces: %d px' % ((q[..., 0] > 190) & (q[..., 2] > 150) & (q[..., 1] < 110)).sum())
    c.save(paths.V+'v_%s.png' % a[1])
