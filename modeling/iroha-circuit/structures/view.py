"""Test pictures in the morning light: view.py out.png "s,d,up|..." "s,d,up|..." lens samples WxH name ...   (course places, or @x,y,z world; several shots with |)
Env: GND ground folder, EV exposure steps, BACK=1 reversed faces in magenta, LAMP factor of the lamps, SUN=0 no sun."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import paths; sys.path.append(os.path.join(paths.H, '..', 'ginza-circuit', 'bake'))
import glob, scene; from scene import *; from mathutils import Matrix, Vector
C = Course(); SK = json.load(open(TEX+'/sky.json')); K_ = 1/220.; EV = float(os.environ.get('EV', 1.4)); GND = os.environ.get('GND', WORK+'/ground'); OUTD = WORK+'/structures'; _mat = scene.material
def pt(t): v = [float(x) for x in t.lstrip('@').split(',')]; return np.array(v) if t[0] == '@' else C.pos(v[0], v[1], v[2])
def material(bucket, name, simple=False, emit=1., on=True):
    new = (bucket, name, simple, on) not in scene._mt; m = _mat(bucket, name, simple, emit*(1 if bucket == 'x' else 1), on)
    if new and os.environ.get('BACK'):
        N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); f = o.inputs[0].links[0].from_socket; g, e, x = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeEmission'), N.new('ShaderNodeMixShader'); e.inputs[0].default_value = (1, 0, 1, 1); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(f, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    return m
scene.material = material
def light():
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(TEX+'/sky.jpg'); mp = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); mp.vector_type = 'TEXTURE'; mp.inputs[2].default_value = (0, 0, np.pi); bg = next(n for n in N if n.type == 'BACKGROUND'); L.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = SK['gain']*K_
    s = bpy.data.lights.new('s', 'SUN'); s.color = SK['sun']['color']; s.energy = SK['sun']['strength']*K_*float(os.environ.get('SUN', 1)); s.angle = np.radians(.53); o = bpy.data.objects.new('s', s); bpy.context.collection.objects.link(o); o.rotation_euler = Vector(SK['sun']['dir']).to_track_quat('Z', 'Y').to_euler(); v = bpy.context.scene.view_settings; v.exposure = EV; v.look = 'AgX - Medium High Contrast'
def main(out, cams, tars, lens, spp, size, names):
    s = start(1, int(spp)); light(); cy = s.cycles; cy.transparent_max_bounces = 16; T = [pt(t) for t in tars.split('|')]; P = [pt(t) for t in cams.split('|')]; Q = np.array(P+T)[:, :2]; pcs = {int(C.sd(np.array([p[:2]]))[0][0]//120)+k for p in P+T for k in (-1, 0, 1, 2)}; x0, y0 = float(np.load(OUT+'/ground.npz')['x0']), float(np.load(OUT+'/ground.npz')['y0'])
    for f in sorted(glob.glob(GND+'/*.npz')):
        k = os.path.basename(f)[:-4].split('_')
        if k[0] == 'terr': c = np.array([x0+(int(k[1])+.5)*160, y0+(int(k[2])+.5)*160]); ok = np.abs(Q-c).max(1).min() < 330
        else: ok = k[0] == 'far' or int(k[-1])%132 in pcs
        if ok: add(Mesh.load(f), '_'.join(k))
    for n in names:
        f = n if '/' in n else OUTD+'/'+n+'.npz'; add(Mesh.load(f), n); j = f[:-4]+'.json'
        if os.path.exists(j): L = json.load(open(j))['lights']; L = [l for l in L if np.linalg.norm(Q-np.array(l['pos'][:2]), axis=1).min() < 90]; lights(L, scale=K_*float(os.environ.get('LAMP', 1)))
    for i in scene.SW: i.default_value = K_
    for i, (a, b) in enumerate(zip(P, T)): camera(a, b, float(lens), tuple(int(x) for x in size.split('x'))); shot(os.path.abspath(out).replace('.png', '%s.png' % (i or '')))
if __name__ == '__main__': main(*sys.argv[1:7], sys.argv[7:])
