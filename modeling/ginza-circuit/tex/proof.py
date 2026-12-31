"""python3 proof.py out.png ground wall1,wall2,wall3 [eye_height] [W]   street corner with real materials under the evening sky (small Cycles render)"""
import bpy, sys, math, numpy as np
from tx import OUT
out, grounds, walls = sys.argv[1], sys.argv[2].split(','), sys.argv[3].split(','); eye = float(sys.argv[4]) if len(sys.argv) > 4 else 1.6; W = int(sys.argv[5]) if len(sys.argv) > 5 else 960
import json; MT = json.load(open(OUT+'/materials.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, tint=(1, 1, 1), wet=0.):
    if (m := bpy.data.materials.get(n+str(tint)+str(wet))): return m
    m = bpy.data.materials.new(n+str(tint)+str(wet)); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    def img(c, cs): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{OUT}/{n}_{c}.jpg', check_existing=True); t.image.colorspace_settings.name = cs; return t
    a, q, k = img('a', 'sRGB'), img('n', 'Non-Color'), img('m', 'Non-Color'); sp = N.new('ShaderNodeSeparateColor'); L.new(q.outputs[0], sp.inputs[0]); cb = N.new('ShaderNodeCombineColor'); L.new(sp.outputs[0], cb.inputs[0]); L.new(sp.outputs[1], cb.inputs[1]); cb.inputs[2].default_value = 1; nm = N.new('ShaderNodeNormalMap'); L.new(cb.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    s2 = N.new('ShaderNodeSeparateColor'); L.new(k.outputs[0], s2.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; L.new(a.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*[t*(1-.45*wet*MT[n]['porous']) for t in tint], 1); L.new(mx.outputs[2], b.inputs['Base Color'])
    r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; L.new(sp.outputs[2], r.inputs[0]); r.inputs[1].default_value = 1-.45*wet; L.new(r.outputs[0], b.inputs['Roughness']); L.new(s2.outputs[2], b.inputs['Metallic']) if MT[n]['group'] != 'far' else None; return m
def quad(P, uv, m):
    me = bpy.data.meshes.new('q'); me.from_pydata(P, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(); [setattr(l.data[i], 'uv', uv[i]) for i in range(4)]; me.materials.append(m); o = bpy.data.objects.new('q', me); sc.collection.objects.link(o)
def plane(n, x0, y0, x1, y1, z, **k): t, tv = MT[n]['tile_xy']; quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(x0/t, y0/tv), (x1/t, y0/tv), (x1/t, y1/tv), (x0/t, y1/tv)], mat(n, **k))
g = (grounds+['line_white', 'kerb_granite', 'paving_granite'])[:4] if len(grounds) < 4 else grounds; plane(g[0], -8, -2, 1.5, 60, 0, wet=.6); plane(g[1], -.6, -2, -.45, 60, .004); plane(g[1], .9, 3, 1.2, 60, .004)
t = MT[g[2]]['tile']; quad([(1.5, -2, 0), (1.5, 60, 0), (1.5, 60, .15), (1.5, -2, .15)][::-1], [(62/t, 0) if False else (0, .15/t), (62/t, .15/t), (62/t, 0), (0, 0)], mat(g[2])); quad([(1.5, -2, .15), (1.7, -2, .15), (1.7, 60, .15), (1.5, 60, .15)], [(0, 0), (0, .2/t), (62/t, .2/t), (62/t, 0)], mat(g[2])); plane(g[3], 1.7, -2, 4.2, 60, .15, wet=.3)
y = 2.
for n in walls: t, tv = MT[n]['tile_xy']; w = 6 if MT[n]['group'] != 'far' else 12.8; quad([(4.2, y+w, .15), (4.2, y, .15), (4.2, y, 9), (4.2, y+w, 9)], [(0, 0), (w/t, 0), (w/t, 9/tv), (0, 9/tv)], mat(n)); y += w
im = bpy.data.images.load(OUT+'/sky.jpg'); G = json.load(open(OUT+'/sky.json'))['gain']; wd = bpy.data.worlds.new('w'); wd.use_nodes = True; N, L = wd.node_tree.nodes, wd.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = im; bg = N['Background']; L.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = G; sc.world = wd
def area(p, to, power, s, c):
    import mathutils; l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = s; l.color = c; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (mathutils.Vector(to)-mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-9, 9, 5), (3, 8, 1), 700, 3, (1, .78, .55)); area((-2, 16, 7), (1, 12, 0), 260, .4, (1, .85, .7)); area((3.8, 26, 3), (0, 20, 0), 200, 2, (1, .7, .42))
cam = bpy.data.cameras.new('c'); cam.lens = 28; o = bpy.data.objects.new('c', cam); o.location = (-.8, 0, eye); o.rotation_euler = (math.radians(82), 0, math.radians(-16)); sc.collection.objects.link(o); sc.camera = o; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, W*9//16; r.threads_mode = 'FIXED'; r.threads = 2; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.6; r.filepath = out; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
