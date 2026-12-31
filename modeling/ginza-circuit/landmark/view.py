"""Test pictures: python3 view.py out.png "s,d,up" "s,d,up" [lens] [samples] [WxH] file.npz ...   (camera, target: course coordinates, or @x,y,z world). Env CTX=0 leaves out the grey city, LIT=0 the lamps, EXP exposure."""
import sys, os
from lib import *
import bpy
def pt(t):
    v = [float(x) for x in t.lstrip('@').split(',')]; return A(*v) if t[0] == '@' else course.pos(v[0], v[1], v[2])
COL = dict(stone_light=(.55, .5, .42), stone_dark=(.12, .12, .13), stone_warm=(.5, .4, .3), granite_rough=(.35, .34, .33), brick_red=(.28, .1, .06), tile_white=(.6, .6, .58), concrete=(.35, .34, .32), concrete_board=(.33, .32, .3), concrete_panel=(.38, .37, .35), metal_panel=(.4, .42, .44), metal_dark=(.05, .05, .055), steel_paint=(.8, .8, .8), galvanized=(.4, .42, .43), brass=(.6, .42, .16), chrome=(.6, .6, .62), glass_dark=(.02, .025, .03), plastic=(.8, .8, .8), wood=(.3, .18, .09), roof=(.1, .1, .1), asphalt=(.04, .04, .045), steel_rust=(.2, .09, .04), louver=(.3, .3, .32), corrugated=(.35, .36, .37), fabric=(.8, .8, .8), rubber=(.03, .03, .03), plaster=(.5, .48, .44), terracotta=(.35, .15, .08), kerb_granite=(.4, .4, .4), roof_=(.1,)*3)
METAL = {'metal_panel': .6, 'metal_dark': .5, 'brass': 1, 'chrome': 1, 'galvanized': .9}
TEX = WORK+'/tex'; J = lambda n: json.load(open(TEX+'/'+n)) if os.path.exists(TEX+'/'+n) else {}
TM, TS, TR = J('materials.json'), J('signs.json'), J('rooms.json')
_im = {}
def img(f, col):
    if f not in _im:
        i = bpy.data.images.load(f); i.colorspace_settings.name = 'sRGB' if col else 'Non-Color'; _im[f] = i
    return _im[f]
def material(bucket, name):
    m = bpy.data.materials.new(bucket+name); m.use_nodes = True; m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); uv = N.new('ShaderNodeUVMap')
    ti = N.new('ShaderNodeAttribute'); ti.attribute_name = 'tint'; gl = N.new('ShaderNodeAttribute'); gl.attribute_name = 'glow'; mix = N.new('ShaderNodeVectorMath'); mix.operation = 'MULTIPLY'; L.new(ti.outputs['Color'], mix.inputs[0]); mix.inputs[1].default_value = COL.get(name, (.5, .5, .5)); b.inputs['Roughness'].default_value = .5
    if bucket == 'solid':
        b.inputs['Metallic'].default_value = METAL.get(name, 0); f = TEX+'/%s_a.jpg' % name
        if os.path.exists(f) and name in TM:
            tl = TM[name]['tile']; s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = 1/tl; L.new(uv.outputs[0], s.inputs[0]); t = N.new('ShaderNodeTexImage'); t.image = img(f, 1); L.new(s.outputs[0], t.inputs[0]); L.new(t.outputs[0], mix.inputs[1])
            f2 = f.replace('_a.jpg', '_n.jpg')
            if os.path.exists(f2): t2 = N.new('ShaderNodeTexImage'); t2.image = img(f2, 0); L.new(s.outputs[0], t2.inputs[0]); sp = N.new('ShaderNodeSeparateColor'); L.new(t2.outputs[0], sp.inputs[0]); L.new(sp.outputs[2], b.inputs['Roughness'])
        L.new(mix.outputs[0], b.inputs['Base Color']); L.new(mix.outputs[0], b.inputs['Emission Color']); L.new(gl.outputs['Fac'], b.inputs['Emission Strength'])
    else:
        b.inputs['Base Color'].default_value = (.02, .02, .02, 1); b.inputs['Roughness'].default_value = .05 if bucket == 'glass' else .4; tex = None; gain = 2.
        if bucket == 'glass' and name[5:] in TR:
            r = TR[name[5:]]; gain = r.get('gain', 1.); f = TEX+'/'+r.get('file', 'rooms.jpg'); tex = (f, r['uv'])
        if bucket == 'sign' and name in TS: tex = (TEX+'/'+TS[name]['file'], None)
        if tex and os.path.exists(tex[0]):
            t = N.new('ShaderNodeTexImage'); t.image = img(tex[0], 1); v = uv.outputs[0]
            if tex[1]:
                u0, v0, u1, v1 = tex[1]; mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (u0, v0, 0); mp.inputs['Scale'].default_value = (u1-u0, v1-v0, 1); L.new(v, mp.inputs[0]); v = mp.outputs[0]
            L.new(v, t.inputs[0]); L.new(t.outputs[0], mix.inputs[1])
        else: mix.inputs[1].default_value = (.6, .6, .6)
        L.new(mix.outputs[0], b.inputs['Emission Color']); L.new(gl.outputs['Fac'], b.inputs['Emission Strength'])
        if bucket == 'glass': [L.remove(l) for l in list(b.inputs['Emission Strength'].links)]; b.inputs['Emission Strength'].default_value = gain
    g = N.new('ShaderNodeNewGeometry'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (1, 1, 1, 1); ms = N.new('ShaderNodeMixShader')
    if os.environ.get('BACK'): tr = N.new('ShaderNodeEmission'); tr.inputs[0].default_value = (1, 0, 1, 1)
    L.new(g.outputs['Backfacing'], ms.inputs[0]); L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs[0]); return m
def add_mesh(M, tag):
    for b, B in M.arrays().items():
        me = bpy.data.meshes.new(tag+b); me.vertices.add(len(B['pos'])); me.vertices.foreach_set('co', B['pos'].astype('f4').ravel()); T = B['tri']; me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype='i4')); me.update()
        u = me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector', B['uv'][T.ravel()].astype('f4').ravel()); a = me.attributes.new('tint', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', B['tint'].ravel()); a = me.attributes.new('glow', 'FLOAT', 'POINT'); a.data.foreach_set('value', B['glow'].ravel())
        k = B['mat'][T[:, 0], 0]; ids = np.unique(k); me.polygons.foreach_set('material_index', np.searchsorted(ids, k).astype('i4'))
        for i in ids: me.materials.append(material(b, M.names[i]))
        me.normals_split_custom_set_from_vertices(B['nrm'].tolist()); ob = bpy.data.objects.new(tag+b, me); bpy.context.collection.objects.link(ob)
def simple(name, V, T, col, rough=.8):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], T); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; me.materials.append(m); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob
def main(o, cams, tars, lens=24, spp=24, size='640x360', files=()):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H = map(int, size.split('x')); shots = [(pt(a), pt(b)) for a, b in zip(cams.split('|'), tars.split('|'))]; cam, tar = shots[0]
    for f in files:
        add_mesh(Mesh.load(f), os.path.basename(f)[:-4]); j = f[:-4]+'.json'
        if os.path.exists(j) and os.environ.get('LIT', '1') == '1':
            for n, l in enumerate(json.load(open(j))['lights']):
                if np.linalg.norm(A(*l['pos'])-tar) > 160 and len(shots) == 1: continue
                d = bpy.data.lights.new('l%d' % n, 'SPOT' if 'dir' in l else 'POINT'); d.energy = l['power']; d.color = l['color']; d.shadow_soft_size = max(l.get('radius', .05), .02); q = bpy.data.objects.new('l', d); q.location = l['pos']; bpy.context.collection.objects.link(q)
                if 'dir' in l:
                    from mathutils import Vector
                    d.spot_size = np.radians(min(l['angle'], 175)); d.spot_blend = .6; q.rotation_euler = Vector(l['dir']).to_track_quat('-Z', 'Y').to_euler()
    q = np.load(OUT+'/ground.npz'); z, x0, y0, st = q['z'], float(q['x0']), float(q['y0']), float(q['step']); i0, j0 = int((tar[0]-90-x0)/st), int((tar[1]-90-y0)/st); n = int(180/st); e = max(1, int(1/st)); i = np.clip(np.arange(i0, i0+n, e), 0, z.shape[1]-1); j = np.clip(np.arange(j0, j0+n, e), 0, z.shape[0]-1)
    X, Y = np.meshgrid(x0+i*st, y0+j*st); V = np.c_[X.ravel(), Y.ravel(), z[np.ix_(j, i)].ravel()]; w = len(i); g = [(b*w+a, b*w+a+1, (b+1)*w+a+1, (b+1)*w+a) for b in range(len(j)-1) for a in range(w-1)]; simple('ground', V, g, (.05, .05, .055), .25)
    if os.environ.get('CTX', '1') == '1':
        mine = {'16c8ae02', 'ba25142e', '40e1deda', '7a896f82', 'f4d2e6dd', '00f674c6', '23c6d4d0'}; V, T = [], []
        for ob in (o for f in glob.glob(DATA+'/bldg_*.pkl') for o in pickle.load(open(f, 'rb'))['objs']):
            if ob['id'][-8:] in mine and ob['id'][-8:] != '00000000': continue
            P = ob['polys'][0][3]
            if np.linalg.norm(P[0, :2]-tar[:2]) > 170+100*(len(shots) > 1): continue
            for p in ob['polys']: T.append(tuple(range(len(V), len(V)+len(p[3])))); V += p[3].tolist()
        if V: simple('ctx', V, T, (.25, .25, .27))
    c = bpy.data.cameras.new('c'); c.lens = float(lens); c.clip_end = 2000; co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); co.location = cam
    from mathutils import Vector
    sc.camera = co; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.32, .5, 1, 1); bg.inputs[1].default_value = float(os.environ.get('SKY', .35))
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = int(spp); cy.use_denoising = True; cy.max_bounces = 4; cy.sample_clamp_indirect = 4; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(os.environ.get('EXP', .5)); sc.render.filepath = os.path.abspath(o); sc.render.image_settings.file_format = 'PNG'; 
    for i, (cam, tar) in enumerate(shots): co.location = cam; co.rotation_euler = Vector(tar-cam).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.abspath(o).replace('.png', '%s.png' % (i or '')); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    a = sys.argv[1:]; f = [x if '/' in x else DIR+'/'+x+('' if x.endswith('.npz') else '.npz') for x in a[6:]]; main(*a[:6], f)
