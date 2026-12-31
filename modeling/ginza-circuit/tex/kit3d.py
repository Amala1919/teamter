"""Small modelling kit for the shop and office rooms (Blender/Cycles). x to the right, y into the room (0 = window), z up; metres."""
import bpy, os, math, zlib, numpy as np
from tx import OUT, WORK, hexl
PIC = WORK+'/tex_cache/pics'; os.makedirs(PIC, exist_ok=True)
WARM, SOFT, NEUT, COOL = (1., .70, .42), (1., .80, .58), (1., .90, .78), (.93, .97, 1.)
def rot(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
class Room:
    def __init__(s, w, h, d, seed=1):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.w, s.h, s.d = w, h, d; s.B = {}; s.mats = {}; s.rng = np.random.default_rng(seed); s.sc = bpy.context.scene
    # ---- materials
    def mat(s, name, col=(.5, .5, .5), rough=.5, metal=0., img=None, tile=1., glow=0., bump=None, glass=False, coat=0., uv=False, trans=0., noise=0., nscale=6., stretch=None):
        """img: a layer name of materials.json (box mapped, tile metres) or a picture file (uv=True: mapped by uv)"""
        if name in s.mats: return name
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N.get('Principled BSDF'); col = hexl(col) if isinstance(col, str) else np.array(col, float); I = b.inputs
        I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .05
        if glass: I['Transmission Weight'].default_value = 1.; I['IOR'].default_value = 1.45; I['Roughness'].default_value = .0
        if trans: I['Transmission Weight'].default_value = trans
        if glow: I['Emission Color'].default_value = (*col, 1); I['Emission Strength'].default_value = glow; I['Base Color'].default_value = (0, 0, 0, 1)
        co = N.new('ShaderNodeTexCoord')
        if img:
            t = N.new('ShaderNodeTexImage')
            if uv: t.image = bpy.data.images.load(img, check_existing=True); L.new(co.outputs['UV'], t.inputs[0])
            else:
                mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/tile,)*3; L.new(co.outputs['Object'], mp.inputs[0]); t.image = bpy.data.images.load(f'{OUT}/{img}_a.jpg', check_existing=True); t.projection = 'BOX'; t.projection_blend = .02; L.new(mp.outputs[0], t.inputs[0])
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); L.new(mx.outputs[2], I['Emission Color' if glow else 'Base Color'])
        elif noise:
            mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch or (1, 1, 1); L.new(co.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = nscale; n.inputs['Detail'].default_value = 6; L.new(mp.outputs[0], n.inputs[0]); r = N.new('ShaderNodeMapRange'); L.new(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .25; r.inputs[2].default_value = .75; r.inputs[3].default_value = 1-noise; r.inputs[4].default_value = 1+noise; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*col, 1); L.new(r.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], I['Base Color'])
            if bump: bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01; L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
        s.mats[name] = m; return name
    def c(s, col, rough=.55, metal=0., **k):
        """quick plain material"""
        key = f'q{col}{rough}{metal}{sorted(k.items())}'; return s.mat(key, col, rough, metal, **k)
    # ---- geometry (all world coordinates, one mesh per material)
    def add(s, mat, V, F, smooth=False, uv=None):
        b = s.B.setdefault((mat, smooth), dict(v=[], f=[], uv=[], n=0)); V = np.asarray(V, float).reshape(-1, 3); b['v'].append(V); b['f'] += [tuple(int(i)+b['n'] for i in f) for f in F]; b['n'] += len(V); b['uv'].append(np.zeros((len(V), 2)) if uv is None else np.asarray(uv, float))
    def box(s, x0, y0, z0, x1, y1, z1, mat, M=None, at=None, ry=0., uvf=None):
        V = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)
        if at is not None: V = V@rot(ry).T+np.array(at, float)
        s.add(mat, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
    def quad(s, P, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))): s.add(mat, P, [(0, 1, 2, 3)], uv=uv)
    def lathe(s, x, y, z, prof, mat, n=28, sx=1., sy=1., a0=0., a1=2*math.pi, smooth=True):
        """prof = [(radius, height)]"""
        full = abs(a1-a0-2*math.pi) < 1e-6; k = n if full else n+1; A = a0+(a1-a0)*np.arange(k)/n; P = np.array(prof, float); V = np.stack([np.stack([x+r*np.cos(A)*sx, y+r*np.sin(A)*sy, np.full(k, z+h)], -1) for r, h in P]).reshape(-1, 3); F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(P)-1) for j in range(n if full else k-1)]; s.add(mat, V, F, smooth)
    def cyl(s, x, y, z0, z1, r, mat, n=20, r1=None): r1 = r if r1 is None else r1; s.lathe(x, y, 0, [(1e-4, z0), (r, z0)], mat, n, smooth=False); s.lathe(x, y, 0, [(r, z0), (r1, z1)], mat, n); s.lathe(x, y, 0, [(r1, z1), (1e-4, z1)], mat, n, smooth=False)
    def ball(s, x, y, z, r, mat, n=16, sz=1.): s.lathe(x, y, z, [(max(r*math.cos(t), 1e-4), r*sz*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n//2+1)], mat, n)
    def tube(s, P, r, mat, n=8, smooth=True):
        P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; up = np.where(np.abs(T[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); U = np.cross(T, up); U /= np.linalg.norm(U, axis=1)[:, None]; W = np.cross(T, U); A = np.arange(n)*2*np.pi/n; R = np.broadcast_to(np.asarray(r, float), (len(P),)); V = (P[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*U[:, None]+np.sin(A)[None, :, None]*W[:, None])).reshape(-1, 3); s.add(mat, V, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range((len(P)-1)*n, len(P)*n))], smooth)
    def loft(s, rings, mat, smooth=True, cap=True, closed=True):
        """rings: (m, n, 3)"""
        R = np.asarray(rings, float); m, n = R.shape[:2]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n if closed else n-1)]
        if cap and closed: F += [tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]
        s.add(mat, R.reshape(-1, 3), F, smooth)
    def prism(s, P, z0, z1, mat, at=(0, 0, 0), ry=0., smooth=False):
        """flat outline P (x, y) counter-clockwise, from z0 to z1"""
        n = len(P); P = np.asarray(P, float); V = np.vstack([np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]])@rot(ry).T+np.array(at, float); s.add(mat, V, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], smooth); s.add(mat, V, [tuple(range(n))[::-1], tuple(range(n, 2*n))])
    # ---- light
    def light(s, kind, loc, power, col=SOFT, size=.1, size_y=None, to=None, angle=70, blend=.6):
        L = bpy.data.lights.new('l', kind); L.energy = power; L.color = col
        if kind == 'AREA': L.shape = 'RECTANGLE' if size_y else 'DISK'; L.size = size; L.size_y = size_y or size
        else: L.shadow_soft_size = size
        if kind == 'SPOT': L.spot_size = math.radians(angle); L.spot_blend = blend
        o = bpy.data.objects.new('l', L); o.location = loc; s.sc.collection.objects.link(o)
        if to is not None:
            import mathutils; o.rotation_euler = (mathutils.Vector(to)-mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False; return o
    def down(s, x, y, power=28, col=SOFT, angle=80, z=None, to=None, r=.045):
        """recessed spot in the ceiling with a bright lens"""
        z = s.h if z is None else z; s.light('SPOT', (x, y, z-.03), power, col, .03, to=to or (x, y, 0), angle=angle); g = s.mat(f'lens{col}', col, glow=40.); s.lathe(x, y, z-.004, [(1e-3, 0), (r, 0)][::-1], g, 16, smooth=False); s.lathe(x, y, z-.012, [(r*1.35, .010), (r*1.35, 0), (r, 0), (r, .010)], s.c((.7, .7, .7), .4), 16)
    def strip(s, x0, y0, z0, x1, y1, z1, power, col=SOFT, w=.012, down=True, vis=14.):
        """thin LED line between two points, shining down (or towards the window)"""
        a, b = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); L = np.linalg.norm(b-a); o = s.light('AREA', tuple((a+b)/2+np.array([0, 0, -.004])), power, col, L, w*2); o.rotation_euler = (0, 0, math.atan2(b[1]-a[1], b[0]-a[0])) if down else (math.pi/2, 0, 0); s.tube([a, b], w*.5, s.mat(f'led{col}{vis}', col, glow=vis), 6)
    def panel(s, x0, y0, x1, y1, z, power, col=NEUT, vis=16.): s.quad([(x0, y1, z-.005), (x1, y1, z-.005), (x1, y0, z-.005), (x0, y0, z-.005)], s.mat(f'pan{col}{vis}', col, glow=vis)); s.light('AREA', ((x0+x1)/2, (y0+y1)/2, z-.02), power, col, abs(x1-x0), abs(y1-y0))
    # ---- shell
    def shell(s, floor, wall, ceil, back=None, skirting=None):
        w, h, d = s.w/2, s.h, s.d; e = .0; back = back or wall; s.quad([(-w, -e, 0), (w, -e, 0), (w, d, 0), (-w, d, 0)], floor); s.quad([(-w, d, h), (w, d, h), (w, -e, h), (-w, -e, h)], ceil); s.quad([(-w, d, 0), (w, d, 0), (w, d, h), (-w, d, h)], back); s.quad([(-w, 0, 0), (-w, d, 0), (-w, d, h), (-w, 0, h)], wall); s.quad([(w, d, 0), (w, 0, 0), (w, 0, h), (w, d, h)], wall)
        if skirting: s.box(-w, d-.015, 0, w, d, .09, skirting); s.box(-w, 0, 0, -w+.015, d, .09, skirting); s.box(w-.015, 0, 0, w, d, .09, skirting)
    # ---- finish
    def build(s):
        for (mat, sm), b in s.B.items():
            me = bpy.data.meshes.new('m'); V = np.vstack(b['v']); me.from_pydata([tuple(v) for v in V], [], b['f']); uv = np.vstack(b['uv']); la = me.uv_layers.new(); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); la.data.foreach_set('uv', uv[li].astype(np.float32).ravel()); me.materials.append(s.mats[mat]); me.polygons.foreach_set('use_smooth', [sm]*len(me.polygons)); me.update(); o = bpy.data.objects.new('o', me); s.sc.collection.objects.link(o)
    def render(s, W, H, path, spp=96, threads=1, sky=.025, front=.20):
        s.build(); sc = s.sc; P = sum(o.data.energy for o in sc.objects if o.type == 'LIGHT' and o.data.type == 'SPOT') or 60; s.light('AREA', (0, -.05, s.h-.30), P*front, SOFT if s.w > 4 else NEUT, s.w*.9, .25, to=(0, 1.1, .3)) if front else None; cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'HORIZONTAL'; cam.angle_x = 2*math.atan(s.w/2/s.d); cam.clip_start = s.d; cam.clip_end = 100; o = bpy.data.objects.new('c', cam); o.location = (0, -s.d, s.h/2); o.rotation_euler = (math.pi/2, 0, 0); sc.collection.objects.link(o); sc.camera = o
        wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.72, .80, 1., 1); wd.node_tree.nodes['Background'].inputs[1].default_value = sky; sc.world = wd
        r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.threads_mode = 'FIXED'; r.threads = threads; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 7; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.blur_glossy = 1.; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .015
        sc.view_settings.view_transform = 'Raw' if False else 'Standard'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.filepath = path+'.exr'; bpy.ops.render.render(write_still=True); a = s.read(path+'.exr')
        m = bpy.data.materials.new('z'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = s.d; mr.inputs[2].default_value = 2*s.d; em = N.new('ShaderNodeEmission'); ou = N.new('ShaderNodeOutputMaterial'); L.new(cd.outputs['View Z Depth'], mr.inputs[0]); L.new(mr.outputs[0], em.inputs[0]); L.new(em.outputs[0], ou.inputs[0]); sc.view_layers[0].material_override = m; cy.samples = 1; cy.use_denoising = False; cy.pixel_filter_type = 'BOX' if hasattr(cy, 'pixel_filter_type') else None; cy.filter_width = .01; r.filepath = path+'_z.exr'; bpy.ops.render.render(write_still=True); z = s.read(path+'_z.exr')[..., 0]; np.savez_compressed(path+'.npz', a=a.astype(np.float16), z=z.astype(np.float16)); os.remove(path+'.exr'); os.remove(path+'_z.exr'); return a, z
    def read(s, f): im = bpy.data.images.load(f); im.colorspace_settings.name = 'Linear Rec.709'; W, H = im.size; a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)[::-1, :, :3].copy()
