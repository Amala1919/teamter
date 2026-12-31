"""Cycles test pictures in the morning light of the course.
view.py sheet out.png name[@lod],...  [turn of the sun, deg]       things in a row on level ground, each beside a 1.75 m post
view.py road out.png s d up turn tilt lens [w h samples] [what]    everything at a place of the course; what = ground,forest,under,props"""
from kit import *; sys.path.append(os.path.join(HERE, '..', '..', 'ginza-circuit', 'bake'))
import scene; from scene import *; from mathutils import Matrix, Vector
SK = json.load(open(TEX+'/sky.json')); K_ = 1/220.; EV = float(os.environ.get('EV', 1.6))
_mat = scene.material
def material(bucket, name, simple=False, emit=1., on=True):
    """leaf cards let light through; their normals keep pointing outwards on both sides"""
    if bucket != 'leaf' or 'fence' in name or 'net' in name: return _mat(bucket, name, simple, emit, on)
    key = ('L', name)
    if key in scene._mt: return scene._mt[key]
    m = bpy.data.materials.new('leaf:'+name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeTexImage'); t.image = scene.image(scene.SHEETS[name][0]); t.image.alpha_mode = 'CHANNEL_PACKED'; u = N.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; L.new(u.outputs[0], t.inputs[0]); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; L.new(t.outputs[0], x.inputs[0]); L.new(a.outputs['Vector'], x.inputs[1])
    g = N.new('ShaderNodeNewGeometry'); f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = -2; f.inputs[2].default_value = 1; L.new(g.outputs['Backfacing'], f.inputs[0]); n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(g.outputs['Normal'], n.inputs[0]); L.new(f.outputs[0], n.inputs[3]); d, tr, mx = N.new('ShaderNodeBsdfDiffuse'), N.new('ShaderNodeBsdfTranslucent'), N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .45
    for b in (d, tr): L.new(x.outputs[0], b.inputs[0]); L.new(n.outputs[0], b.inputs['Normal'])
    L.new(d.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); tp, y, c = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .45; L.new(t.outputs[1], c.inputs[0]); L.new(c.outputs[0], y.inputs[0]); L.new(tp.outputs[0], y.inputs[1]); L.new(mx.outputs[0], y.inputs[2]); L.new(y.outputs[0], o.inputs[0]); scene._mt[key] = m; return m
scene.material = material
def light(turn=0.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(TEX+'/sky.jpg'); mp = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); mp.vector_type = 'TEXTURE'; mp.inputs[2].default_value = (0, 0, np.radians(turn)+np.pi); bg = next(n for n in N if n.type == 'BACKGROUND'); L.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = SK['gain']*K_
    s = bpy.data.lights.new('s', 'SUN'); s.color = SK['sun']['color']; s.energy = SK['sun']['strength']*K_; s.angle = np.radians(.53); o = bpy.data.objects.new('s', s); bpy.context.collection.objects.link(o); o.rotation_euler = (Matrix.Rotation(np.radians(turn), 3, 'Z')@Vector(SK['sun']['dir'])).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.view_settings.exposure = EV; bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'
def shot(f):
    """render once, then choose the exposure as a camera would (unless EV is given)"""
    scene.glow_all(K_); s = bpy.context.scene; s.cycles.max_bounces = 7; s.cycles.transmission_bounces = 4; s.cycles.diffuse_bounces = 4; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.filepath = f[:-4]+'.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f[:-4]+'.exr'); a = np.empty(len(i.pixels), 'f4'); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[..., :3]@np.array([.21, .72, .07]); m = np.exp(np.log(np.clip(a, 1e-5, 1.5*np.median(a)+.3)+1e-5).mean()); ev = EV if 'EV' in os.environ else float(np.clip(np.log2(.15/m), -1, 6.5)); s.view_settings.exposure = ev; s.render.image_settings.file_format = 'PNG'; i.save_render(f, scene=s); print('EV', round(ev, 2))
_me = {}
def me(name):
    if name not in _me: f = f'{LIB}/{name}.npz'; _me[name] = data(Mesh.load(f), name, False, K_) if os.path.exists(f) else None
    return _me[name]
def put(name, M):
    m = me(name)
    if m: o = bpy.data.objects.new(name, m); o.matrix_world = Matrix(M.tolist()); bpy.context.collection.objects.link(o)
def sheet(out, names, turn=0., pitch=9., w=1200, h=420, spp=8):
    S = start(1, spp); light(turn); S.cycles.transparent_max_bounces = 24; L = []; x = 0.
    for n in names:
        q = json.load(open(f"{LIB}/{n.split('@')[0]}.json")); lo, hi = np.array(q['lo']), np.array(q['hi']); wd = max(hi[1]-lo[1], hi[0]-lo[0], .6); x += wd/2; L.append((n, x, hi[2])); x += wd/2+max(.45 if wd < 4 else .6, wd*.08)
    H = max(q[2] for q in L); g = Mesh(); g.quad('solid', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], 'leaf_litter'); add(g, 'ground')
    for n, px, z in L: put(n, place((px, 0, 0), -np.pi/2)); b = Mesh(); b.box((px-.04, -1.6-.04, 0), (px+.04, -1.6+.04, 1.75), 'steel_paint', tint=(.8, .1, .05)); add(b, 'post')
    lens = 60; dist = max(x*lens/36, H*1.12*lens/36*w/h); p = np.array([x/2, -dist, H*.5+dist*np.tan(np.radians(pitch))]); camera(p, (x/2, 0, H*.48), lens, (w, h)); shot(out)
def ground_near(p, R):
    """ground files near p (boxes are remembered)"""
    f = WORK+'/props/boxes.json'; q = json.load(open(f)) if os.path.exists(f) else {}; F = [g for d in ('ground', 'structures') for g in sorted(glob.glob(f'{WORK}/{d}/*.npz'))]
    for g in F:
        k = os.path.basename(g); t = os.path.getmtime(g)
        if k not in q or q[k][0] != t:
            try: P = np.concatenate([B['pos'] for B in Mesh.load(g).arrays().values()] or [np.zeros((1, 3))]); q[k] = [t, *P.min(0).tolist(), *P.max(0).tolist()]
            except Exception: q[k] = [0, 1e9, 1e9, 0, 1e9, 1e9, 0]
    json.dump(q, open(f, 'w')); return [g for g in F for b in [q[os.path.basename(g)]] if np.hypot(max(b[1]-p[0], p[0]-b[4], 0), max(b[2]-p[1], p[1]-b[5], 0)) < (R if 'far' not in g else 3000)]
def road(out, s, d, up, turn=0., tilt=0., lens=24, w=800, h=450, spp=16, what='ground,forest,under,props', R=320., eye=None):
    C = Course(); S = start(1, spp); S.cycles.transparent_max_bounces = 20; light(); p = C.pos(s, d, up) if eye is None else np.array(eye); y = C.yaw(s)+np.radians(turn); t = np.radians(tilt); f = np.array([np.cos(y), np.sin(y)]); n = 0; hf = np.tan(np.arctan(18/lens)+.12)
    seen = lambda q, r: (lambda v: (np.hypot(*v.T) < r+15) | ((v@f > -10) & (np.abs(v@np.array([-f[1], f[0]])) < (v@f+20)*hf+12)))(q[:, :2]-p[:2])
    if 'ground' in what:
        for g in ground_near(p, R*1.5): add(Mesh.load(g), 'g', False, K_)
    KD = json.load(open(PROPS+'/kinds.json'))
    for key, file, near, mid, rng in (('forest', OUT+'/forest.npz', 34, 90, R), ('under', PROPS+'/undergrowth.npz', 1e9, 1e9, 75)):
        if key not in what or not os.path.exists(file): continue
        q = np.load(file); D = np.hypot(*(q['pos'][:, :2]-p[:2]).T); I = np.flatnonzero((D < rng) & seen(q['pos'], 25) & ~cleared(q['pos'][:, :2]))
        for i in I:
            N = KD[{'under': 'undergrowth'}.get(key, key)][str(int(q['kind'][i]))]; N = N if isinstance(N, list) else [N]; k = N[int(i) % len(N)]; put(k+('' if D[i] < near else '@1' if D[i] < mid else '@2'), place(q['pos'][i], q['yaw'][i], q['scale'][i])); n += 1
    if 'props' in what and os.path.exists(PROPS+'/placed.json'):
        for k, L in json.load(open(PROPS+'/placed.json')).items():
            L = np.array(L, float); D = np.hypot(*(L[:, :2]-p[:2]).T)
            for l in L[(D < 200) & seen(L, 20)]: put(k, place(l[:3], l[3], l[4])); n += 1
    print(n, 'things', flush=True); camera(p, p+np.array([f[0]*np.cos(t), f[1]*np.cos(t), np.sin(t)]), lens, (int(w), int(h))); bpy.context.scene.camera.data.clip_end = 20000; shot(out)
if __name__ == '__main__':
    k, out, *a = sys.argv[1:]
    if k == 'sheet': sheet(out, a[0].split(','), *[float(v) for v in a[1:2]])
    else: v = [float(x) for x in a[:9]]; road(out, *v[:6], *[int(x) for x in v[6:9]], *a[9:10])
