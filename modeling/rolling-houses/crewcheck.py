"""Reads the crew's FBX files back with ufbx, moves the skin the way a game engine does, and compares it with the movements as computed. python3 crewcheck.py"""
import paths, numpy as np, ufbx, rig, motions, crew
from concurrent.futures import ProcessPoolExecutor
F = paths.W+paths.FILE+'/'; C = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0.]])
def mat(m): return np.array([[m.c0.x, m.c1.x, m.c2.x, m.c3.x], [m.c0.y, m.c1.y, m.c2.y, m.c3.y], [m.c0.z, m.c1.z, m.c2.z, m.c3.z], [0, 0, 0, 1.]])
def path(n): return (path(n.parent)+'/' if n.parent and n.parent.name else '')+n.name
def unity(s):
    """paths of the bones as Unity names them: the top of the file is folded into the prefab only if it is the only one"""
    one = len(s.root_node.children) == 1; return sorted(path(n).split('/', 1)[1] if one else path(n) for n in s.nodes if n.bone)
def figure(name):
    k = name.split('_')[0]; r = rig.RIGS[k]; s = ufbx.load_file(F+name+'.fbx'); m = [n for n in s.nodes if n.mesh][0]; me = m.mesh; sk = me.skin_deformers[0]; G = mat(m.geometry_to_world); V = np.array([(v.x, v.y, v.z) for v in me.vertices]); out = ['%s: axes up %s, unit %s m, %d points, %d triangles, %d materials %s, %d bones move the skin' % (name, s.settings.axes.up, s.settings.unit_meters, len(V), sum(f.num_indices-2 for f in me.faces), len(me.materials), sorted(x.name for x in me.materials), len(sk.clusters))]
    turned = [n.name for n in s.nodes if n.bone and max(abs(n.local_transform.rotation.x), abs(n.local_transform.rotation.y), abs(n.local_transform.rotation.z)) > 1e-5]; far = [n.name for n in s.nodes if n.bone and n.name in r.ix and np.abs(mat(n.node_to_world)[:3, 3]-C@r.at[r.ix[n.name]]/1000).max() > 1e-4]; miss = set(r.names)-{n.name for n in s.nodes}
    B, W, at = [], np.zeros((len(V), len(sk.clusters))), []
    for j, c in enumerate(sk.clusters): B.append(c.bone_node.name); at.append(mat(c.geometry_to_bone)); W[np.array(c.vertices, int), j] = np.array(c.weights)
    a = ufbx.load_file(F+k+'_Motions.fbx'); same = unity(s) == unity(a) and unity(a)[0].startswith('Rig/'); d = np.load(paths.W+'crew/'+name+'.npz'); V0, W0 = d['V']*1000@C, d['W']; worst = (0, '')
    out.append('  bones turned at rest %s, out of place %s, missing %s | same bone paths as the movements, the way Unity counts them: %s (%s) | shares add up to 1: %s, most bones for one point %d' % (turned, far, sorted(miss), same, max(unity(s), key=len), np.abs(W.sum(1)-1).max() < 2e-3, (W > 0).sum(1).max()))
    for st in a.anim_stacks:
        T, loop, _ = motions.CLIPS[st.name]; Q = motions.clip(r, st.name); assert abs(st.time_end-st.time_begin-T) < 1e-3, (st.name, st.time_end)
        for i in np.unique(np.linspace(0, len(Q)-1, 6).astype(int)):
            e = ufbx.evaluate_scene(a, st.anim, i/motions.FPS); N = {n.name: mat(n.node_to_world) for n in e.nodes if n.bone}; X = sum(W[:, j:j+1]*((V@(M := N[b]@at[j])[:3, :3].T)+M[:3, 3]) for j, b in enumerate(B)); Y = rig.skin(r, *Q[i], V0, W0)@C.T/1000; g = np.linalg.norm(X-Y, axis=1).max()*1000 if len(X) == len(Y) else 1e9; worst = max(worst, (g, st.name+' picture %d' % i))
    out.append('  %d movements read back; the skin is at most %.2f mm from where it was computed (%s)' % (len(a.anim_stacks), *worst)); return '\n'.join(out)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: print('\n'.join(ex.map(figure, [h.name for h in crew.people()])))
