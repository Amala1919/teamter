"""Test pictures with Cycles. view.py sheet out.png name name ... | view.py street out.png s d yaw_deg height [range] | view.py at out.png x y z tx ty tz"""
import sys, os, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from core import *
PROPS = WORK+'/props'; LIB = PROPS+'/lib'; TEX = WORK+'/tex'
FALL = dict(concrete=(.42, .41, .39), galvanized=(.5, .52, .54), steel_paint=(.8, .8, .8), steel_rust=(.3, .15, .08), chrome=(.8, .8, .8), brass=(.7, .5, .2), plastic=(.8, .8, .8), rubber=(.03, .03, .03), wood=(.4, .27, .15), fabric=(.8, .8, .8), tarp=(.8, .8, .8), bark=(.2, .16, .12), kerb_granite=(.45, .44, .42), granite_rough=(.4, .39, .37), stone_dark=(.12, .12, .12), glass_dark=(.03, .035, .04), metal_dark=(.08, .08, .085), corrugated=(.6, .6, .6), asphalt=(.05, .05, .052), paving_granite=(.35, .34, .32))
METAL = {'galvanized', 'chrome', 'brass', 'metal_perf', 'metal_panel'}
def js(p): return json.load(open(p)) if os.path.exists(p) else {}
MATS = js(TEX+'/materials.json'); SH = {}
for f, base in ((TEX+'/signs.json', TEX), (TEX+'/leaves.json', TEX), (PROPS+'/sheets.json', PROPS)):
    for k, v in js(f).items():
        if isinstance(v, dict) and 'file' in v: SH[k] = (base+'/'+os.path.basename(v['file']), v)
_mc = {}
def img(p, data=False):
    im = bpy.data.images.load(p, check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im
def material(bucket, name):
    if (bucket, name) in _mc: return _mc[bucket, name]
    m = bpy.data.materials.new(bucket+'_'+name); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv'
    tint = N.new('ShaderNodeAttribute'); tint.attribute_name = 'tint'; gl = N.new('ShaderNodeAttribute'); gl.attribute_name = 'glow'; mix = N.new('ShaderNodeVectorMath'); mix.operation = 'MULTIPLY'; K.new(tint.outputs['Vector'], mix.inputs[1]); alpha = None; b.inputs['Roughness'].default_value = .45
    if bucket == 'solid':
        q = MATS.get(name); mix.inputs[0].default_value = FALL.get(name, (.5, .5, .5))
        if q and os.path.exists(f'{TEX}/{name}_a.jpg'):
            mp = N.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = 1/q['tile']; K.new(uv.outputs[0], mp.inputs[0]); t = N.new('ShaderNodeTexImage'); t.image = img(f'{TEX}/{name}_a.jpg'); K.new(mp.outputs[0], t.inputs[0]); K.new(t.outputs[0], mix.inputs[0])
            if os.path.exists(f'{TEX}/{name}_n.jpg'):
                t2 = N.new('ShaderNodeTexImage'); t2.image = img(f'{TEX}/{name}_n.jpg', True); K.new(mp.outputs[0], t2.inputs[0]); sp = N.new('ShaderNodeSeparateColor'); K.new(t2.outputs[0], sp.inputs[0]); K.new(sp.outputs[2], b.inputs['Roughness']); cb = N.new('ShaderNodeCombineColor'); K.new(sp.outputs[0], cb.inputs[0]); K.new(sp.outputs[1], cb.inputs[1]); cb.inputs[2].default_value = 1; nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'uv'; nm.inputs[0].default_value = .8; K.new(cb.outputs[0], nm.inputs[1]); K.new(nm.outputs[0], b.inputs['Normal'])
            b.inputs['Metallic'].default_value = float(q.get('metal', 0) or 0) if not isinstance(q.get('metal'), bool) else float(q['metal'])
        else: b.inputs['Metallic'].default_value = float(name in METAL)
        if name == 'chrome': b.inputs['Roughness'].default_value = .12
    else:
        f = SH.get(name)
        if f and os.path.exists(f[0]):
            t = N.new('ShaderNodeTexImage'); t.image = img(f[0]); K.new(uv.outputs[0], t.inputs[0]); K.new(t.outputs[0], mix.inputs[0])
            if bucket == 'leaf': alpha = t.outputs[1]
        else: mix.inputs[0].default_value = (.25, .3, .1) if bucket == 'leaf' else (.6, .6, .62)
        b.inputs['Roughness'].default_value = .5 if bucket == 'leaf' else .3
    K.new(mix.outputs[0], b.inputs['Base Color']); K.new(mix.outputs[0], b.inputs['Emission Color']); K.new(gl.outputs['Fac'], b.inputs['Emission Strength']); sh = b.outputs[0]
    if bucket == 'leaf':
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
        if alpha: K.new(alpha, mx.inputs[0])
        else: mx.inputs[0].default_value = .8 if name != 'fence' else .15
        K.new(tr.outputs[0], mx.inputs[1]); K.new(sh, mx.inputs[2]); sh = mx.outputs[0]
        if name == 'fence': m.use_backface_culling = True
    else:   # wrong-way faces show magenta
        g = N.new('ShaderNodeNewGeometry'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); e.inputs[1].default_value = 1.5; mx = N.new('ShaderNodeMixShader'); lp = N.new('ShaderNodeLightPath'); an = N.new('ShaderNodeMath'); an.operation = 'MULTIPLY'; K.new(g.outputs['Backfacing'], an.inputs[0]); K.new(lp.outputs['Is Camera Ray'], an.inputs[1]); K.new(an.outputs[0], mx.inputs[0]); K.new(sh, mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    K.new(sh, out.inputs[0]); _mc[bucket, name] = m; return m
_lib = {}
def data(name):
    """list of blender meshes of one prop"""
    if name in _lib: return _lib[name]
    m = Mesh.load(f'{LIB}/{name}.npz'); R = []
    for b, B in m.arrays().items():
        me = bpy.data.meshes.new(name+'_'+b); T = B['tri']; me.vertices.add(len(B['pos'])); me.vertices.foreach_set('co', B['pos'].ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3))
        mt = B['mat'][:, 0][T[:, 0]]; u = np.unique(mt); me.polygons.foreach_set('material_index', np.searchsorted(u, mt)); [me.materials.append(material(b, m.names[i])) for i in u]
        me.uv_layers.new(name='uv').data.foreach_set('uv', B['uv'][T.ravel()].ravel()); me.attributes.new('tint', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', B['tint'].ravel()); me.attributes.new('glow', 'FLOAT', 'POINT').data.foreach_set('value', B['glow'].ravel()); me.update()
        me.normals_split_custom_set(B['nrm'][T.ravel()].tolist()); R.append(me)
    _lib[name] = R; return R
def inst(name, M, lights=True):
    from mathutils import Matrix
    for me in data(name): o = bpy.data.objects.new(name, me); o.matrix_world = Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o)
    q = js(f"{LIB}/{name.split('@')[0]}.json")
    if lights: [lamp(l, M) for l in q.get('lights', [])]
def lamp(l, M):
    p = M[:3, :3]@np.array(l['pos'])+M[:3, 3]; L = bpy.data.lights.new('l', 'SPOT' if 'dir' in l else 'POINT'); L.energy = l['power']; L.color = l['color']; L.shadow_soft_size = l.get('radius', .1); o = bpy.data.objects.new('l', L); o.location = p
    if 'dir' in l:
        from mathutils import Vector
        L.spot_size = np.radians(l['angle']); L.spot_blend = .5; o.rotation_euler = Vector(M[:3, :3]@np.array(l['dir'])).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
def simple(name, V, F, col, rough=.4):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist()); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def world(day=False):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N = w.node_tree.nodes; K = w.node_tree.links; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); K.new(tc.outputs['Generated'], sp.inputs[0]); K.new(sp.outputs[2], r.inputs[0]); K.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = (.55, .62, .85, 1) if not day else (.9, .9, .9, 1); e[1].position = .6; e[1].color = (.10, .16, .32, 1) if not day else (.6, .7, .9, 1); bg.inputs[1].default_value = .9 if not day else 1.
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; return s
def shoot(path, eye, to, lens=28, size=(640, 360), spp=24, threads=2, expo=0.):
    from mathutils import Vector
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 3000; o = bpy.data.objects.new('c', c); o.location = eye; o.rotation_euler = (Vector(to)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o; s.render.resolution_x, s.render.resolution_y = size; s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = expo; s.render.filepath = path; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
def sheet(out, names, day=True, spp=12, turn=-90+38, tile=(420, 330), cols=3, pitch=.16):
    """one picture per prop, each beside a 1.75 m bar, camera at the front"""
    from PIL import Image; ims = []
    for n in names:
        n, *tn = n.split(':'); tr = float(tn[0]) if tn else turn; zoom = float(tn[1]) if len(tn) > 1 else 1.; zc = float(tn[2]) if len(tn) > 2 else .5
        reset(); _mc.clear(); _lib.clear(); world(day); q = js(f"{LIB}/{n.split('@')[0]}.json"); lo, hi = np.array(q['lo']), np.array(q['hi']); c = (lo+hi)/2; M = place((0, 0, 0), np.radians(tr)); m = M[:3, :3]@c; inst(n, M, lights=not day); C = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])@M[:3, :3].T; wx = C[:, 0].max()-m[0]; wy = m[1]-C[:, 1].min()
        x = C[:, 0].max()+.25; simple('bar', [(x, m[1], 0), (x+.24, m[1], 0), (x+.24, m[1], 1.75), (x, m[1], 1.75)], [(0, 1, 2, 3)], (.8, .1, .05))
        simple('g', [(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], (.22, .22, .22), .5)
        if day: L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.2; L.angle = .1; o = bpy.data.objects.new('s', L); o.rotation_euler = (.8, .15, .5); bpy.context.scene.collection.objects.link(o)
        f = 60; t = 18/f; asp = tile[0]/tile[1]; d = max((wx+.35)/t, (hi[2]-min(lo[2], 0))/2*1.08/t*asp)/zoom+wy*.8; h = hi[2]*zc; shoot(out+'_t%d.png' % os.getpid(), (m[0], m[1]-d, h+d*pitch), (m[0], m[1], h), f, tile, spp); ims.append(Image.open(out+'_t%d.png' % os.getpid()).convert('RGB').copy())
    r = -(-len(ims)//cols); S = Image.new('RGB', (tile[0]*min(cols, len(ims)), tile[1]*r)); [S.paste(im, (tile[0]*(i % cols), tile[1]*(i//cols))) for i, im in enumerate(ims)]; S.save(out)
def street(out, s, d, turn, h=1.6, rng=140, size=(640, 360), spp=24, lens=24, eye=None, to=None, expo=.6, pitch=0.):
    c = Course(); P = js(PROPS+'/placed.json'); reset(); world(); a = c.yaw(s)+np.radians(turn); e = c.pos(s, d, h) if eye is None else np.array(eye); q = np.array([np.cos(a), np.sin(a), np.tan(np.radians(pitch))]) if to is None else np.array(to)-e; f = q[:2]/np.hypot(*q[:2]); n = 0
    for name, L in P.items():
        lod = os.path.exists(f'{LIB}/{name}@1.npz')
        for r in L:
            v = np.array(r[:2])-e[:2]; D = np.hypot(*v)
            if D > rng or (v@f < -12): continue
            inst(name+'@1' if lod and D > 28 else name, place(r[:3], r[3], r[4]), lights=D < 70); n += 1
    x0, y0 = np.floor(e[:2]-rng); g = np.arange(0, 2*rng, 1.); X, Y = np.meshgrid(x0+g, y0+g); XY = np.c_[X.ravel(), Y.ravel()]; Z = ground(XY); K = surface(XY); m = len(g); i = (np.arange(m-1)[:, None]*m+np.arange(m-1)).ravel(); F = np.c_[i, i+1, i+m+1, i+m]
    for nm, col, sel, ro in (('road', (.035, .036, .04), (K == 1) | (K == 2), .18), ('walk', (.2, .195, .185), (K == 3) | (K == 0), .3)): simple(nm, np.c_[XY, Z], F[sel[i]], col, ro)
    B = pickle.load(open(OUT+'/plan.pkl', 'rb'))['B']; import shapely; w = shapely.Point(*e[:2]).buffer(rng)
    for b in B:
        if b[3]-b[2] < 4 or not b[1].intersects(w) or (b[2] > 9): continue
        for p in getattr(b[1], 'geoms', [b[1]]):
            r = np.array(p.exterior.coords)[:-1]; k = len(r); V = np.r_[np.c_[r, np.full(k, b[2]-2)], np.c_[r, np.full(k, b[3])]]; simple('b', V, [(j, (j+1) % k, (j+1) % k+k, j+k) for j in range(k)], (.3, .29, .27), .6)
    print('instances', n); shoot(out, e.tolist(), (e+q*10).tolist(), lens, size, spp, expo=expo)
if __name__ == '__main__':
    k, out, *a = sys.argv[1:]
    if k == 'sheet': sheet(out, [n for n in a if n != 'night'], day='night' not in a)
    if k == 'street': street(out, *[float(v) for v in a])
    if k == 'at': v = [float(x) for x in a]; street(out, 0, 0, 0, eye=v[:3], to=v[3:6])
