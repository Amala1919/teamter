"""Everything after the textures: tree of moving parts, three levels of detail, FBX and GLB. python3 make.py <kettle|lantern|crew|cargo> [small]"""
import sys, os, time, json, importlib, paths, numpy as np, bpy, scene as S, bake, looks
from mesh import Mesh, join
from looks import L
TURN = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]])       # building frame -> front toward -Y, as every model of the kit
GL = ['pane', 'jar', 'wing']; GA = {'pane': .16, 'jar': .2, 'wing': .42}
def glass_texture():
    from PIL import Image
    a = np.zeros((32, 128, 4), np.uint8)
    for i, l in enumerate(GL): a[:, i*32:i*32+32] = [*(round(v*255) for v in looks.rgb(L[l][1])), round(GA[l]*255)]
    a[:, 96:] = a[:, :32]; os.makedirs(bake.TEX, exist_ok=True); Image.fromarray(a).save(bake.TEX+paths.MAT+'_Glass.png')
def material(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; I = next(k for k in T.nodes if k.type == 'BSDF_PRINCIPLED').inputs
    def tex(f, data=False): t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
    if n == paths.MAT+'_Glass': t = tex(bake.TEX+n+'.png'); T.links.new(t.outputs[0], I['Base Color']); T.links.new(t.outputs[1], I['Alpha']); I['Roughness'].default_value = .05; m.surface_render_method = 'BLENDED'; return m
    T.links.new(tex(bake.TEX+n+'_BaseColor.png').outputs[0], I['Base Color'])
    if os.path.exists(paths.W+n+'_ORM.png'):
        s = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(tex(paths.W+n+'_ORM.png', True).outputs[0], s.inputs[0]); T.links.new(s.outputs[1], I['Roughness']); T.links.new(s.outputs[2], I['Metallic']); k = T.nodes.new('ShaderNodeNormalMap'); T.links.new(tex(bake.TEX+n+'_Normal.png', True).outputs[0], k.inputs['Color']); T.links.new(k.outputs[0], I['Normal']); T.links.new(tex(bake.TEX+n+'_Emission.png').outputs[0], I['Emission Color']); I['Emission Strength'].default_value = 3.4
    return m
def uvs(mod, P):
    """corner UVs of every piece, and the faces that count: {piece: (faces, uv)}"""
    out = {}
    for z in ('ext', 'int'):
        f = bake.UV+'%s_%s.npz' % (mod, z)
        if not any(p['zone'] == z for p in P): continue
        d = np.load(f); own, uv = d['own'], d['uv']; I, same = bake.plan(P, z); st = np.flatnonzero(np.r_[True, own[1:, 0] != own[:-1, 0], True]); at = {int(own[a, 0]): (a, b) for a, b in zip(st[:-1], st[1:])}
        for i in I: a, b = at[same.get(i, i)]; out[i] = (own[a:b, 1], uv[a:b])
    for i, p in enumerate(P):
        if i not in out: F = p['m'].F; c = ((GL.index(p['look'])+.5)/4, .5); out[i] = (np.arange(len(F)), np.broadcast_to(np.array(c), (len(F), 3, 2)))
    return out
def obj(name, Q, U, parent, loc, lod, keep, ratio, mat):
    """Q: piece numbers with their pieces -> one object in metres round its own pivot"""
    big = [(i, p) for i, p in Q if np.linalg.norm(np.ptp(p['m'].V, axis=0)) >= keep]
    if not big: return None
    V, F, N, uv, ix, ms, n = [], [], [], [], [], [], 0
    for i, p in big:
        m = p['m']; k = mat(p)
        if k not in ms: ms.append(k)
        f, u = U[i]; V.append((m.V-loc)@TURN.T); F.append(m.F[f]+n); N.append((m.N@TURN.T)[m.F[f]].reshape(-1, 3)); uv.append(u.reshape(-1, 2)); ix += [ms.index(k)]*len(f); n += len(m.V)
    V, F, N = np.concatenate(V)/1000, np.concatenate(F), np.concatenate(N); used, inv = np.unique(F, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[used].tolist(), [], inv.reshape(-1, 3).tolist()); [me.materials.append(material(k)) for k in ms]; me.polygons.foreach_set('material_index', ix); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(uv).astype(np.float32).ravel()); me.normals_split_custom_set(N.tolist()); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent; bpy.context.view_layer.update()
    if ratio < 1: S.thin(o, ratio)
    return o
def kind(p):
    """for the far version: marks and small flat things stay whole, thin ones are thinned gently, big ones hard"""
    if p.get('whole') or len(p['m'].F) <= 24: return 0
    q = p['m'].V-p['m'].V.mean(0); s = np.sort(np.ptp(q@np.linalg.eigh(q.T@q)[1], axis=0)); return 1 if s[1] < 150 or s[0] < 60 or len(p['m'].F) <= 48 else 2
FAR = (1., .24, .12)
def far_(name, Q, U, parent, loc, lod, keep, mat):
    G = [o for o in (obj('%s_%d' % (name, k), [q for q in Q if kind(q[1]) == k], U, parent, loc, lod, keep, FAR[k], mat) for k in (0, 1, 2)) if o]
    if not G: return None
    for o in G:
        if 'custom_normal' in o.data.attributes: o.data.attributes.remove(o.data.attributes['custom_normal']); o.data.set_sharp_from_angle(angle=np.radians(38))
    if len(G) > 1:
        with bpy.context.temp_override(active_object=G[0], object=G[0], selected_objects=G, selected_editable_objects=G): bpy.ops.object.join()
    G[0].name = G[0].data.name = name; return G[0]
LODS = ((0, 0., 1.), (1, 95., .5), (2, 420., 0))
def house(h, mod, U, base=0, mat=None, lods=LODS, far=(0, 0, 0), one=False):
    """one tree: empties at the pivots, meshes under them. one: a figure or a piece of cargo, no separate rooms"""
    P = [{**p, 'node': p['node'].split('/')[-1]} for p in h.P]; root = S.empty(h.name, None, TURN@np.asarray(far, float)); E = {'Body': root}
    mat = mat or (lambda p: paths.MAT+'_Glass' if bake.glass(p['look']) else bake.MAT(mod, p['zone']))
    for n, (par, at) in h.nodes.items():
        if n != 'Body': E[n] = S.empty(n if not one else h.name+'_'+n, E[par], TURN@(at-h.nodes[par][1]))
    count = {}
    for l, keep, ratio in lods:
        for n in h.nodes:
            Q = [(base+i, p) for i, p in enumerate(P) if p['node'] == n]
            if n == 'Body' and not one: G = {'Body': [q for q in Q if q[1]['zone'] == 'ext'], 'Rooms': [q for q in Q if q[1]['zone'] == 'int']}
            else: G = {h.name if one and n == 'Body' else (h.name+'_'+n if one else n): Q}
            for k, q in G.items():
                small = np.linalg.norm(np.ptp(np.concatenate([p['m'].V for _, p in q]), axis=0)) if q else 0; o = None if not q else obj('%s_LOD%d' % (k, l) if len(lods) > 1 else k+'_Mesh', q, U, E[n], h.nodes[n][1], l, min(keep, small*.35), ratio, mat) if ratio else far_('%s_LOD%d' % (k, l), q, U, E[n], h.nodes[n][1], l, min(keep, small*.35), mat)
                if o: count[l] = count.get(l, 0)+sum(len(f.vertices)-2 for f in o.data.polygons)
    for n, at in h.spots.items(): S.empty((h.name+'_'+n if one else n), root, TURN@at)
    if h.solid:
        c = S.empty('Colliders', root)
        for n, size, at, A in h.solid:
            q = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])*size/2000@A.T@TURN.T; f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; me = bpy.data.meshes.new(n); me.from_pydata(q.tolist(), [], f); o = bpy.data.objects.new(n if n.startswith('Trigger') else 'Col_'+n, me); bpy.context.collection.objects.link(o); o.parent = c; o.location = TURN@at/1000
    return root, count
def write(name):
    S.FILE = name; S.OUT = paths.W+paths.FILE+'/'; S.WORK = paths.W
    for o in bpy.data.objects: o.select_set(not o.name.endswith(('_LOD1', '_LOD2')))
    bpy.ops.export_scene.gltf(filepath=paths.W+name+'.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE', export_tangents=False)
    S.export(glb=False)
def build(what):
    glass_texture(); S.reset()
    if what in ('kettle', 'lantern'): h = importlib.import_module(what).build(); return h.name, house(h, what, uvs(what, h.P))[1]
    import crew
    P = bake.pieces('crew'); U = uvs('crew', P); n = 0; c = {}; A = crew.people(); B = crew.cargo(); mat = lambda p: paths.MAT+'_Glass' if bake.glass(p['look']) else paths.MAT+'_Crew'
    for g, H in (('crew', A), ('cargo', B)):
        for k, h in enumerate(H):
            if g == what: c[h.name] = house(h, 'crew', U, n, mat, lods=((0, 0., 1.),), one=True, far=(0, 0, 0))[1][0]
            n += len(h.P)
    return ('RH_Crew' if what == 'crew' else 'RH_Cargo'), c
if __name__ == '__main__':
    t = time.time(); name, count = build(sys.argv[1]); write(name); json.dump(count, open(paths.W+name+'.json', 'w')); print(name, 'triangles', count, 'objects', len(bpy.data.objects), 'glb MB', round(os.path.getsize(paths.W+name+'.glb')/1e6, 1), 'fbx MB', round(os.path.getsize(paths.W+paths.FILE+'/'+name+'.fbx')/1e6, 1), round(time.time()-t, 1), 's')
