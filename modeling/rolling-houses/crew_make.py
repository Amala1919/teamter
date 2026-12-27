"""The crew with bones and movements: one FBX for each figure, one FBX of movements for each kind, and the same as GLB for the web viewer.
python3 crew_make.py [names]     names: Mame_Azuki ... Mame_Motions Hotaru_Motions; all of them if none is given"""
import sys, os, time, json, paths, numpy as np, bpy, scene as S, bake, crew, make, rig, motions
from mathutils import Matrix
C = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0.]])      # building frame -> game frame: +Y up, front +Z
OUT = paths.W+paths.FILE+'/'
def skeleton(r, name):
    # Unity folds away the top of a file only if it is the only one, so figures and movements both have a single top with 'Rig' under it: their bones then have the same paths
    top = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(top); a = bpy.data.armatures.new('Rig'); o = bpy.data.objects.new('Rig', a); bpy.context.collection.objects.link(o); o.parent = top; bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); E = []
    for i, n in enumerate(r.names):
        b = a.edit_bones.new(n); h = C@r.at[i]/1000; b.head = h; b.tail = h+[0, .06, 0]; b.align_roll((0, 0, 1)); b.use_deform = n not in ('Root', 'Hold', 'Head_Top', 'Light_Tail'); b.inherit_scale = 'FULL'; b.use_connect = False
        if r.par[i] is not None: b.parent = E[r.par[i]]
        E.append(b)
    bpy.ops.object.mode_set(mode='OBJECT'); assert max(np.abs(np.array(b.matrix_local)[:3, :3]-np.eye(3)).max() for b in a.bones) < 1e-5; return o
def skinned(h, base, U, r, arm):
    """one mesh in the rest pose, its points shared out among the bones"""
    V, F, N, uv, W, ix, ms, n = [], [], [], [], [], [], [], 0; mat = lambda p: paths.MAT+('_Glass' if bake.glass(p['look']) else '_Crew')
    for i, p in enumerate(h.P):
        q = {**p, 'node': p['node'].split('/')[-1]}; m = p['m']; k = mat(p)
        if k not in ms: ms.append(k)
        f, u = U[base+i]; V.append(m.V@C.T/1000); W.append(rig.weights(r, q)); F.append(m.F[f]+n); N.append((m.N@C.T)[m.F[f]].reshape(-1, 3)); uv.append(np.asarray(u).reshape(-1, 2)); ix += [ms.index(k)]*len(f); n += len(m.V)
    V, F, N, W = np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(W); used, inv = np.unique(F, return_inverse=True); V, W = V[used], W[used]; me = bpy.data.meshes.new(h.name+'_Mesh'); me.from_pydata(V.tolist(), [], inv.reshape(-1, 3).tolist()); [me.materials.append(make.material(k)) for k in ms]; me.polygons.foreach_set('material_index', ix); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(uv).astype(np.float32).ravel()); me.normals_split_custom_set(N.tolist())
    W[W < .004] = 0; W /= W.sum(1)[:, None]; assert (W > 0).sum(1).max() <= 4; o = bpy.data.objects.new(h.name+'_Mesh', me); bpy.context.collection.objects.link(o); o.parent = arm.parent
    for j, b in enumerate(r.names):
        w = W[:, j].round(3)
        if w.any():
            g = o.vertex_groups.new(name=b)
            for v in np.unique(w[w > 0]): g.add(np.flatnonzero(w == v).tolist(), float(v), 'REPLACE')
    k = o.modifiers.new('Armature', 'ARMATURE'); k.object = arm; return V, W, len(F)
def animate(r, arm):
    ad = arm.animation_data_create(); rest = {i: (r.at[i]-(r.at[j] if j is not None else 0)) for i, j in enumerate(r.par)}
    for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    for name in motions.CLIPS:
        Q = [rig.local(r, *q) for q in motions.clip(r, name)]; act = bpy.data.actions.new(name); slot = act.slots.new(id_type='OBJECT', name=arm.name); bag = act.layers.new('Layer').strips.new(type='KEYFRAME').channelbag(slot, ensure=True); n = len(Q); T = np.arange(n, dtype=float)
        for i, b in enumerate(r.names):
            loc = np.array([C@(q[1][i]-rest[i])/1000 for q in Q]); qs = [Matrix((C@q[0][i]@C.T).tolist()).to_quaternion() for q in Q]
            for a, z in zip(qs, qs[1:]):
                if a.dot(z) < 0: z.negate()
            for path, D in (('location', loc), ('rotation_quaternion', np.array([list(q) for q in qs])), ('scale', np.array([q[2][i][[0, 2, 1]] for q in Q]))):
                for k in range(D.shape[1]): c = bag.fcurves.new('pose.bones["%s"].%s' % (b, path), index=k); c.keyframe_points.add(n); c.keyframe_points.foreach_set('co', np.c_[T, D[:, k]].ravel()); c.keyframe_points.foreach_set('interpolation', [1]*n); c.update()
        t = ad.nla_tracks.new(); t.name = name; s = t.strips.new(name, 0, act); s.name = name; s.action_slot = slot
    ad.action = None
def write(name, anim):
    import io_scene_fbx.export_fbx_bin as X
    sc = bpy.context.scene; sc.render.fps = motions.FPS; sc.frame_start, sc.frame_end = 0, round(max(c[0] for c in motions.CLIPS.values())*motions.FPS); [o.select_set(True) for o in bpy.data.objects]; t = time.time()
    bpy.ops.export_scene.gltf(filepath=paths.W+'crew/'+name+'.glb', export_format='GLB', use_selection=True, export_yup=False, export_image_format='NONE', export_tangents=False, export_animations=anim, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False, export_rest_position_armature=True); g = time.time()
    keep = dict(X.RIGHT_HAND_AXES); X.RIGHT_HAND_AXES[('Z', 'Y')] = keep[('Y', '-Z')]
    bpy.ops.export_scene.fbx(filepath=OUT+name+'.fbx', use_selection=True, object_types={'EMPTY', 'ARMATURE', 'MESH'}, axis_forward='Y', axis_up='Z', apply_scale_options='FBX_SCALE_ALL', mesh_smooth_type='OFF', add_leaf_bones=False, primary_bone_axis='Y', secondary_bone_axis='X', use_armature_deform_only=False, path_mode='RELATIVE', bake_anim=anim, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.); X.RIGHT_HAND_AXES.update(keep); print(name, 'glb %.1f s, fbx %.1f s, %.2f MB' % (g-t, time.time()-g, os.path.getsize(OUT+name+'.fbx')/1e6))
def one(what):
    P = bake.pieces('crew'); U = make.uvs('crew', P); base = 0; make.glass_texture()
    for h in crew.people():
        if h.name == what: S.reset(); r = rig.rig_of(h.name); V, W, n = skinned(h, base, U, r, skeleton(r, h.name)); np.savez_compressed(paths.W+'crew/'+h.name+'.npz', V=V, W=W, n=n); write(h.name, False)
        base += len(h.P)
    for k, r in rig.RIGS.items():
        if k+'_Motions' == what: S.reset(); animate(r, skeleton(r, k+'_Motions')); write(k+'_Motions', True)
if __name__ == '__main__':
    os.makedirs(paths.W+'crew', exist_ok=True); every = [h.name for h in crew.people()]+[k+'_Motions' for k in rig.RIGS]; what = sys.argv[1:] or every
    if len(what) == 1: one(what[0])
    else:
        from concurrent.futures import ThreadPoolExecutor
        import subprocess
        for o in ThreadPoolExecutor(3).map(lambda n: subprocess.run([sys.executable, __file__, n], capture_output=True, text=True), sorted(what, key=lambda n: 'Motions' not in n)): print('\n'.join(l for l in o.stdout.splitlines() if ' glb ' in l), o.stderr[-1500:] if o.returncode else '')
        json.dump({n: int(np.load(paths.W+'crew/'+n+'.npz')['n']) for n in every[:5]}, open(paths.W+'RH_Crew.json', 'w'))
