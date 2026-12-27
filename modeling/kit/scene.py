"""Blender side: seven materials, the object tree with three levels of detail, check pictures, FBX and GLB."""
import bpy, numpy as np, os
from PIL import Image
from mesh import join, Mesh
from paths import W as WORK, V as OV, FILE, MAT      # FILE: name of the model and its folder, MAT: prefix of its materials
OUT = WORK+FILE+'/'; TEX = OUT+'Textures/'
# small flat colours share one palette texture: colour (sRGB), metallic, smoothness
PAL = {'black': ((.016,.016,.017), 0, .35), 'interior': ((.055,.057,.06), 0, .35), 'cage': ((.62,.63,.64), .1, .55), 'red': ((.62,.03,.035), 0, .5), 'yellow': ((.9,.68,.05), 0, .5), 'gold': ((.55,.38,.12), .8, .6), 'lampbase': ((.07,.072,.078), .5, .65), 'screen': ((.05,.16,.22), 0, .8),
       'metal': ((.55,.55,.56), 1, .66), 'chrome': ((.86,.87,.88), 1, .92), 'rubber': ((.022,.022,.023), 0, .2), 'rimpaint': ((.66,.67,.69), .85, .68), 'silver': ((.7,.71,.73), .55, .62), 'clearlens': ((.74,.72,.72), .3, .86), 'farglass': ((.03,.034,.038), 0, .92), 'white': ((.9,.9,.9), 0, .6)}
GLA = {'glass': ((.05,.06,.065), .42), 'darkglass': ((.012,.014,.016), .86), 'lens': ((.6,.7,.88), .16)}
OTHER = {'paint': 'Paint', 'carbon': 'Carbon', 'mesh': 'Grille', 'light': 'HeadLight', 'redlens': 'TailLight'}
TILE = {'Carbon': 60., 'Grille': 48.}
def slot(t): return 'Trim' if t in PAL else 'Glass' if t in GLA else OTHER[t]
def cell(t):
    k = list(PAL if t in PAL else GLA).index(t); return ((k % 4+.5)/4, 1-(k//4+.5)/4)
def textures():
    import livery; os.makedirs(TEX, exist_ok=True); g = np.zeros((128, 128, 3)); m = np.zeros((128, 128, 4)); o = np.zeros((128, 128, 3)); m[..., 1] = o[..., 0] = 1; a = np.zeros((128, 128, 4))
    for t, (c, me, s) in PAL.items(): u, v = cell(t); i, j = int((1-v)*4), int(u*4); q = np.s_[i*32:i*32+32, j*32:j*32+32]; g[q] = c; m[q] = (me, 1, 0, s); o[q] = (1, 1-s, me)
    for t, (c, al) in GLA.items(): u, v = cell(t); i, j = int((1-v)*4), int(u*4); a[i*32:i*32+32, j*32:j*32+32] = (*c, al)
    f = lambda x, n: Image.fromarray((x*255).round().astype(np.uint8)).save(n); f(g, TEX+MAT+'_Trim.png'); f(m, TEX+MAT+'_Trim_Mask.png'); f(o, WORK+MAT+'_Trim_ORM.png'); f(a, TEX+MAT+'_Glass.png'); livery.carbon(TEX+MAT+'_Carbon.png'); livery.grille(TEX+MAT+'_Grille.png')
def lin(c): c = np.asarray(c, float); return tuple(np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4))
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def material(n):
    if MAT+'_'+n in bpy.data.materials: return bpy.data.materials[MAT+'_'+n]
    m = bpy.data.materials.new(MAT+'_'+n); m.use_nodes = True; T = m.node_tree; b = next(k for k in T.nodes if k.type == 'BSDF_PRINCIPLED'); I = b.inputs
    def tex(f, data=False): t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
    if n in ('Paint', 'Trim', 'Carbon', 'Grille', 'Glass'): t = tex(TEX+MAT+'_%s.png' % n); T.links.new(t.outputs['Color'], I['Base Color'])
    if n == 'Paint': I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .03; I['Roughness'].default_value = .3
    if n == 'Trim': o = tex(WORK+MAT+'_Trim_ORM.png', True); s = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(o.outputs['Color'], s.inputs['Color']); T.links.new(s.outputs['Green'], I['Roughness']); T.links.new(s.outputs['Blue'], I['Metallic'])
    if n == 'Carbon': I['Roughness'].default_value = .34
    if n == 'Grille': I['Roughness'].default_value = .6
    if n == 'Glass': T.links.new(t.outputs['Alpha'], I['Alpha']); I['Roughness'].default_value = .04; m.surface_render_method = 'BLENDED'
    if n == 'HeadLight': I['Base Color'].default_value = (1, .95, .85, 1); I['Emission Color'].default_value = (1, .92, .76, 1); I['Emission Strength'].default_value = 1.5; I['Roughness'].default_value = .2
    if n == 'TailLight': I['Base Color'].default_value = lin((.55, .02, .03))+(1,); I['Roughness'].default_value = .08
    return m
def onesided(m):
    """do not draw back faces, for check pictures"""
    if not m.use_nodes: return
    T = m.node_tree; o = next((k for k in T.nodes if k.type == 'OUTPUT_MATERIAL'), None); l = o and o.inputs['Surface'].links
    if not l: return
    a = l[0].from_socket; g = T.nodes.new('ShaderNodeNewGeometry'); x = T.nodes.new('ShaderNodeMixShader'); c = T.nodes.new('ShaderNodeBsdfTransparent'); T.links.new(g.outputs['Backfacing'], x.inputs[0]); T.links.new(a, x.inputs[1]); T.links.new(c.outputs[0], x.inputs[2]); T.links.new(x.outputs[0], o.inputs['Surface'])
def boxmap(m, tile):
    n = np.abs(m.fn()); k = n.argmax(1); a = np.where(k == 0, 1, 0); b = np.where(k == 2, 1, 2); q = m.V[m.F]; i = np.arange(len(m.F))[:, None]; j = np.arange(3)[None]; return np.stack([q[i, j, a[:, None]], q[i, j, b[:, None]]], -1)/tile
def obj(name, groups, parent=None, loc=(0, 0, 0), scale=.001):
    """groups: [(Mesh, material, uv or None)] -> one object, metres"""
    m = join([g[0] for g in groups]); me = bpy.data.meshes.new(name); me.from_pydata((m.V*scale).tolist(), [], m.F.tolist()); mats = []; idx = []; uv = []
    for g, t, u in groups:
        s = slot(t)
        if s not in mats: mats.append(s); me.materials.append(material(s))
        idx += [mats.index(s)]*len(g.F); uv.append(np.asarray(u)[g.F] if u is not None else np.broadcast_to(np.array(cell(t)), (len(g.F), 3, 2)) if t in PAL or t in GLA else boxmap(g, TILE.get(s, 1000.)))
    me.polygons.foreach_set('material_index', idx); me.polygons.foreach_set('use_smooth', [True]*len(m.F)); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.concatenate(uv).astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(m.N.tolist()); me.validate(clean_customdata=False); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = np.asarray(loc)*scale
    if parent: o.parent = parent
    return o
def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); o.parent = parent; o.location = np.asarray(loc)*.001; o.empty_display_size = .1; return o
def thin(o, ratio):
    """fewer triangles, for the far version"""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-4); b.to_mesh(o.data); b.free()
    if 'custom_normal' in o.data.attributes: o.data.attributes.remove(o.data.attributes['custom_normal'])
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data = me; me.set_sharp_from_angle(angle=np.radians(38))
def group(n, t, cockpit): return 'Cockpit' if n in cockpit else 'Glass' if t in GLA else 'Wing' if n.startswith('wing') else 'Paint' if t == 'paint' else 'Trim'
def car(L, axles, cockpit, lods=(0, 1, 2), far=(.42, .3, .45), whole=('band_blue', 'band_yellow')):
    """whole: painted parts that the last version keeps as they are, because their edges are the edges of a colour. L[lod] = (body parts, wheels {F, R}, brake, unwrapped paint). axles {F, R}: y, half track, tyre radius. far: share of triangles kept in the last version, for paint, wheels, rest"""
    root = empty(FILE); hub = {e+d: empty('Hub_'+e+d, root, (k*h, y, r)) for e, (y, h, r) in axles.items() for d, k in (('L', 1), ('R', -1))}; spin = {c: empty('Wheel_'+c, h) for c, h in hub.items()}; count = {}
    for l in lods:
        P, W, K, U = L[l]; k = [q for q in U if l == 2 and q[0] in whole]; g = {'Paint': [(m, 'paint', uv) for n, m, uv in U if not k or n not in whole]}; new = []
        for n, (m, t) in P.items():
            if t == 'paint': continue
            if l == 2 and t in GLA: t = 'farglass'
            g.setdefault(group(n, t, cockpit), []).append((m, t, None))
        for n, q in g.items(): new.append(obj('%s_LOD%d' % (n, l), q, root))
        for c in hub:
            f = (lambda m: m) if c[1] == 'L' else (lambda m: m.mirror()); new.append(obj('Wheel_%s_LOD%d' % (c, l), [(f(m), t, None) for m, t in W[c[0]].values()], spin[c]))
            if l < 2: new.append(obj('Brake_%s_LOD%d' % (c, l), [(f(m), t, None) for m, t in K.values()], hub[c]))
        if l == 2:
            for o in new: thin(o, far[0] if o.name.startswith('Paint') else far[1] if 'Wheel' in o.name else far[2])
            if k:
                o = new[0]; e = obj('whole', [(m, 'paint', uv) for _, m, uv in k], root); bpy.ops.object.select_all(action='DESELECT'); e.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
        count[l] = sum(len(p.vertices)-2 for o in new for p in o.data.polygons)
    return root, count
CAM = {'f34':((2.9,-4.7,1.35),(0,-.15,.45),40),'r34':((3.1,4.6,1.5),(0,.15,.5),40),'f34r':((-3.4,-4.3,.95),(0,-.2,.45),40),'r34r':((-3.6,4.2,1.35),(0,.2,.45),40),'side':((7.6,-.02,.9),(0,-.02,.5),36),'top':((0,.05,11.5),(0,.051,.3),25),'left':((12,-.02,.75),(0,-.02,.52),24),'nose':((.9,-4.2,.75),(.25,-1.8,.4),30),'tail':((-1.2,4.5,1.05),(0,1.8,.5),32),'cab':((1.3,-2.3,1.5),(.1,-.3,.75),40),
       'corner':((2.0,3.3,.7),(.75,1.75,.45),26),'low':((1.6,-4.0,.45),(.3,-1.9,.3),30),'front':((0,-9,.6),(0,0,.58),20),'rear':((0,9,.6),(0,0,.58),20),'inside':((-.33,.1,.86),(-.2,-1.2,.62),75),'pod':((2.6,-1.2,.5),(.8,.1,.3),34),'hood':((0,-3.6,1.9),(0,-1.4,.6),36),'roof':((2.0,1.6,2.2),(.2,.1,.95),36),'under':((1.8,3.4,.25),(.2,1.9,.3),30),'lamp':((1.4,-3.3,.8),(.68,-1.95,.48),18)}
def studio():
    from mathutils import Vector
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 32; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .3
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; T = w.node_tree; bg = next(k for k in T.nodes if k.type == 'BACKGROUND'); g = T.nodes.new('ShaderNodeTexGradient'); r = T.nodes.new('ShaderNodeValToRGB'); c = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, np.radians(90), 0); T.links.new(c.outputs['Generated'], mp.inputs['Vector']); T.links.new(mp.outputs['Vector'], g.inputs['Vector']); T.links.new(g.outputs['Color'], r.inputs['Fac']); T.links.new(r.outputs['Color'], bg.inputs['Color'])
    r.color_ramp.elements[0].color = (.3, .34, .4, 1); r.color_ramp.elements[1].color = (.3, .34, .4, 1); r.color_ramp.elements[0].position = .0; bg.inputs[1].default_value = .9; T.links.remove(bg.inputs['Color'].links[0]); bg.inputs['Color'].default_value = (.42, .47, .53, 1)
    me = bpy.data.meshes.new('ground'); me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)], [], [(0,1,2,3)]); o = bpy.data.objects.new('ground', me); m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.1,.103,.108,1); b.inputs['Roughness'].default_value = .6; me.materials.append(m); bpy.context.collection.objects.link(o)
    for loc, sz, e in (((0, 0, 6.5), (5, 9), 330), ((9, -6, 5), (5, 5), 520)):
        L = bpy.data.lights.new('a', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = sz; L.energy = e; q = bpy.data.objects.new('a', L); q.location = loc; q.rotation_euler = (Vector((0, 0, .4))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(q)
def shoot(views, name='r', w=1280, h=720, n=24):
    from mathutils import Vector
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h; s.cycles.samples = n; c = bpy.data.objects.get('cam')
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(c); s.camera = c; c.data.clip_start = .02
    for v in views:
        p, t, f = CAM[v]; c.location = p; c.data.angle = np.radians(f); c.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(OV, '%s_%s.png' % (name, v)); bpy.ops.render.render(write_still=True)
def export(glb=True):
    """GLB: closest version only. FBX: all three. Its axes are written into the points, so every node arrives in Unity without a rotation."""
    from mathutils import Matrix
    import io_scene_fbx.export_fbx_bin as X
    for o in bpy.data.objects: o.select_set(not o.name.endswith(('_LOD1', '_LOD2')))
    if glb: bpy.ops.export_scene.gltf(filepath=WORK+FILE+'.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='AUTO')
    T = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    for m in bpy.data.meshes: m.transform(T)
    for o in bpy.data.objects: o.location = T @ o.location; o.select_set(True)
    keep = dict(X.RIGHT_HAND_AXES); X.RIGHT_HAND_AXES[('Z', 'Y')] = keep[('Y', '-Z')]
    bpy.ops.export_scene.fbx(filepath=OUT+FILE+'.fbx', use_selection=True, object_types={'EMPTY', 'MESH'}, axis_forward='Y', axis_up='Z', apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False, path_mode='RELATIVE'); X.RIGHT_HAND_AXES.update(keep)
