"""own test pictures: python3 preview.py out.png s=.. d=.. [eye=1.6 yaw=.. (degrees from the driving direction, + = left) pitch=.. fov=.. r=140 w=640 spp=24 ev=0] ; loads fronts, near and far meshes round the camera"""
import sys, os, glob, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
import bpy
A = dict(a.split('=') for a in sys.argv[2:]); g = lambda k, d: type(d)(A.get(k, d)); FD = WORK+'/facade'; TEX = WORK+'/tex'; C = Course(); t0 = time.time()
CAMS = [[float(x) for x in q.split(':')] for q in A['list'].split(',')] if 'list' in A else [[g('s', 0.), g('d', 0.), g('yaw', 0.), g('pitch', 4.), g('fov', 75.), g('eye', 1.6)]]      # s:d:yaw:pitch[:fov[:eye]]
CAMS = [q+[4., 75., 1.6][len(q)-3:] for q in CAMS]; PC = np.array([C.pos(q[0], q[1], q[5]) for q in CAMS]); cam = PC[0]; R = g('r', 140.); W = g('w', 640); H = g('h', W*9//16)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = g('spp', 24); cy.use_denoising = True; cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.use_adaptive_sampling = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = g('threads', 2); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = g('ev', 0.); cy.sample_clamp_indirect = 4
signs = json.load(open(TEX+'/signs.json')) if os.path.exists(TEX+'/signs.json') else {}; rooms = json.load(open(TEX+'/rooms.json')) if os.path.exists(TEX+'/rooms.json') else {}; mats = json.load(open(TEX+'/materials.json')); RI = TEX+'/'+rooms.get('_file', 'rooms.jpg')
if 'rooms' in signs: RI = TEX+'/'+signs['rooms']['file']
M = {}
def img(p, nc=False): i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return i
def mat(bucket, name):
    if (bucket, name) in M: return M[bucket, name]
    m = bpy.data.materials.new(bucket+':'+name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; b = N['Principled BSDF']; m.use_backface_culling = True; at = lambda n: (lambda a: (setattr(a, 'attribute_name', n), a)[1])(N.new('ShaderNodeAttribute')); mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1; A_, B_, O_ = mul.inputs[6], mul.inputs[7], mul.outputs[2]; mul.clamp_result = False
    L.new(at('tint').outputs['Color'], B_); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; t = N.new('ShaderNodeTexImage'); f = None; vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs['Scale'].default_value = 1; L.new(uv.outputs[0], vm.inputs[0]); L.new(vm.outputs[0], t.inputs[0])
    if bucket == 'solid':
        f = f'{TEX}/{name}_a.jpg'; vm.inputs['Scale'].default_value = 1/mats.get(name, {}).get('tile', 1.); 
        if os.path.exists(f):
            t.image = img(f); L.new(t.outputs[0], A_); n = N.new('ShaderNodeTexImage'); n.image = img(f'{TEX}/{name}_n.jpg', True); L.new(vm.outputs[0], n.inputs[0]); sp = N.new('ShaderNodeSeparateColor'); L.new(n.outputs[0], sp.inputs[0]); L.new(sp.outputs[2], b.inputs['Roughness'])
        b.inputs['Metallic'].default_value = float(mats.get(name, {}).get('metal', 0) or 0); L.new(O_, b.inputs['Base Color']); L.new(O_, b.inputs['Emission Color']); L.new(at('glow').outputs['Fac'], b.inputs['Emission Strength'])
    elif bucket == 'glass':
        k = name[5:]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .02; q = rooms.get(k)
        if q and os.path.exists(RI):
            u = q['uv']; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (u[2]-u[0], u[3]-u[1], 1); mp.inputs['Location'].default_value = (u[0], u[1], 0); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); t.image = img(RI); L.new(t.outputs[0], A_)
        else: A_.default_value = (.05, .06, .08, 1) if 'dark' in k else (1, .8, .55, 1) if any(z in k for z in ('shop', 'cafe', 'home')) else (.85, .95, 1, 1)
        L.new(O_, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = q['gain'] if q else 2.
    else:
        q = signs.get(name); b.inputs['Roughness'].default_value = .4
        if q: t.image = img(TEX+'/'+q['file']); L.new(t.outputs[0], A_)
        L.new(O_, b.inputs['Base Color']); L.new(O_, b.inputs['Emission Color']); L.new(at('glow').outputs['Fac'], b.inputs['Emission Strength'])
    M[bucket, name] = m; return m
def add(m, label):
    for bk, B in m.arrays().items():
        if bk == 'leaf': continue
        me = bpy.data.meshes.new(label+bk); P, tri = B['pos'], B['tri']; me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(tri.size); me.loops.foreach_set('vertex_index', tri.astype('i4').ravel()); me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start', np.arange(0, tri.size, 3, dtype='i4')); mi = B['mat'][tri[:, 0], 0]; us = np.unique(mi)
        for i in us: me.materials.append(mat(bk, m.names[i]))
        me.polygons.foreach_set('material_index', np.searchsorted(us, mi).astype('i4')); ul = me.uv_layers.new(name='uv'); ul.data.foreach_set('uv', B['uv'][tri.ravel()].astype('f4').ravel()); a = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[B['tint'], np.ones(len(P))].astype('f4').ravel()); a = me.attributes.new('glow', 'FLOAT', 'POINT'); a.data.foreach_set('value', B['glow'].astype('f4').ravel()); me.update(); me.validate()
        me.normals_split_custom_set_from_vertices(B['nrm'].astype('f4')); o = bpy.data.objects.new(label+bk, me); sc.collection.objects.link(o)
n = 0
for f in glob.glob(FD+'/fronts/*.npz')+(glob.glob(FD+'/back/*.npz') if g('back', 1) else []):
    q = np.load(f); p = q[[k for k in q.files if k.endswith('.pos')][0]]; lo, hi = p.min(0)[:2], p.max(0)[:2]; dd = min(np.hypot(*np.maximum(0, np.maximum(lo-c_, c_-hi))) for c_ in PC[:, :2])
    if dd < (R if 'fronts' in f else R*3): add(Mesh.load(f), os.path.basename(f)[:-4]); n += 1
# ground: the ground worker's meshes when there, else a plain sheet
gf = [f for f in glob.glob(WORK+'/ground/*.npz') if not os.path.basename(f).startswith('far') or 1] if g('gnd', 1) else []; ng = 0
for f in gf:
    q = np.load(f); ks = [k for k in q.files if k.endswith('.pos')]
    if not ks: continue
    p = np.concatenate([q[k] for k in ks]); lo, hi = p.min(0)[:2], p.max(0)[:2]
    if min(np.hypot(*np.maximum(0, np.maximum(lo-c_, c_-hi))) for c_ in PC[:, :2]) < min(R, 90): add(Mesh.load(f), 'g'+os.path.basename(f)[:-4]); ng += 1
if not ng:
    G = np.arange(-min(R, 160), min(R, 160)+1, 2.); X, Y = np.meshgrid(cam[0]+G, cam[1]+G); XY = np.c_[X.ravel(), Y.ravel()]; Z = ground(XY); k = len(G); tr = np.array([(j*k+i, j*k+i+1, (j+1)*k+i+1) for j in range(k-1) for i in range(k-1)]+[(j*k+i, (j+1)*k+i+1, (j+1)*k+i) for j in range(k-1) for i in range(k-1)]); m = Mesh(); m.add('solid', np.c_[XY, Z], tr, XY, 'paving_granite', nrm=(0, 0, 1)); add(m, 'ground')
if os.environ.get('LIGHTS', '1') == '1':
    for f in glob.glob(FD+'/fronts/*.json'):
        for l in json.load(open(f))['lights']:
            if np.hypot(*(np.array(l['pos'])[:2]-PC[:, :2]).T).min() < 90: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['power']; d.color = l['color']; d.shadow_soft_size = l['radius']; o = bpy.data.objects.new('l', d); o.location = l['pos']; o.visible_camera = False; sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; T = w.node_tree; tc = T.nodes.new('ShaderNodeTexCoord'); sx = T.nodes.new('ShaderNodeSeparateXYZ'); cr = T.nodes.new('ShaderNodeValToRGB'); T.links.new(tc.outputs['Generated'], sx.inputs[0]); T.links.new(sx.outputs[2], cr.inputs[0]); T.links.new(cr.outputs[0], T.nodes['Background'].inputs[0]); e = cr.color_ramp.elements; e[0].position, e[0].color = 0., (.62, .5, .48, 1); e[1].position, e[1].color = 1, (.08, .13, .25, 1); z = e.new(.25); z.color = (.25, .33, .5, 1); T.nodes['Background'].inputs[1].default_value = g('sky', 1.)
c = bpy.data.cameras.new('c'); c.clip_end = 2500; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; sc.render.image_settings.file_format = 'PNG'; print('files', n, ng, 'load', round(time.time()-t0, 1), flush=True)
for i, (q, p) in enumerate(zip(CAMS, PC)):
    t1 = time.time(); c.angle = np.radians(q[4]); o.location = p; o.rotation_euler = (np.radians(90+q[3]), 0, float(C.yaw(q[0]))+np.radians(q[2])-np.pi/2); f = os.path.abspath(sys.argv[1]); f = f if len(CAMS) == 1 else f[:-4]+f'_{i}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); print(f, 'render', round(time.time()-t1, 1), flush=True)
if len(CAMS) > 1:
    from PIL import Image, ImageDraw
    k = 2 if W > 500 else 3; I = [Image.open(os.path.abspath(sys.argv[1])[:-4]+f'_{i}.png') for i in range(len(CAMS))]; O = Image.new('RGB', (W*k, H*((len(I)+k-1)//k)))
    for i, x in enumerate(I): O.paste(x, (i % k*W, i//k*H)); ImageDraw.Draw(O).text((i % k*W+4, i//k*H+4), ':'.join(f'{v:g}' for v in CAMS[i]), fill='yellow')
    O.save(os.path.abspath(sys.argv[1]))
