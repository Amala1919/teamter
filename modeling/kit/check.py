"""Reads the exported FBX back and measures it. Run it from a car's folder: python3 ../kit/check.py"""
import sys, os
sys.path[:0] = [os.getcwd()]
import paths, bpy, numpy as np, scene as S
from io_scene_fbx import parse_fbx
root, ver = parse_fbx.parse(S.OUT+S.FILE+'.fbx'); ax = {}; bad = []; names = []
for e in root.elems:
    if e.id == b'GlobalSettings':
        for q in e.elems[1].elems if e.elems[1].elems else e.elems[0].elems:
            if q.props[0] in (b'UpAxis', b'UpAxisSign', b'FrontAxis', b'FrontAxisSign', b'CoordAxis', b'CoordAxisSign', b'UnitScaleFactor'): ax[q.props[0].decode()] = q.props[-1]
    if e.id == b'Objects':
        for q in e.elems:
            if q.id == b'Model':
                names.append(q.props[1].split(b'\0')[0].decode())
                for r in q.elems:
                    if r.id == b'Properties70':
                        for t in r.elems:
                            if t.props[0] == b'Lcl Rotation' and max(map(abs, t.props[-3:])) > 1e-6: bad.append((names[-1], t.props[-3:]))
                            if t.props[0] == b'Lcl Scaling' and max(abs(v-t.props[-3]) for v in t.props[-3:]) > 1e-6: bad.append((names[-1], 'scale', t.props[-3:]))
print('axes', ax, '| nodes', len(names), '| turned or uneven nodes', bad)
S.reset(); bpy.ops.import_scene.fbx(filepath=S.OUT+S.FILE+'.fbx'); D = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
def V(o): v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); return v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
for l in '012':
    q = [o for o in bpy.data.objects if o.name.endswith('_LOD'+l)]; A = np.concatenate([V(o) for o in q ]); t = sum(len(o.data.polygons) for o in q); lo, hi = A.min(0), A.max(0)
    print('LOD'+l, 'objects', len(q), 'triangles', t, 'materials', len({m.name for o in q for m in o.data.materials}), 'draw calls', sum(len(o.data.materials) for o in q), 'size mm', ((hi-lo)*1000).round().astype(int), 'lowest', round(lo[2]*1000, 1), 'front y', round(lo[1]*1000), 'body', *(((v.max(0)-v.min(0))*1000).round().astype(int) for v in [np.concatenate([V(o) for o in q if o.name.startswith('Paint')])]), 'top of the paint', round(max(V(o)[:, 2].max() for o in q if o.name.startswith('Paint'))*1000))
for n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR'):
    o = bpy.data.objects[n]; w = V(bpy.data.objects[n+'_LOD0']); p = np.array(o.matrix_world)[:3, 3]; b = V(bpy.data.objects['Brake'+n[5:]+'_LOD0']).mean(0); r = np.hypot(w[:, 1]-p[1], w[:, 2]-p[2]); print(n, 'pivot', (p*1000).round(1), 'centre offset mm', ((w[:, 1:].min(0)+w[:, 1:].max(0))/2*1000-p[1:]*1000).round(2), 'radius', round(r.max()*1000, 1), 'width', round(np.ptp(w[:, 0])*1000), 'brake at', (b*1000).round())
f = bpy.data.objects['Hub_FL'].matrix_world.translation; r = bpy.data.objects['Hub_RL'].matrix_world.translation; print('wheelbase', round(abs(r.y-f.y)*1000, 1))       # along the car only: front and rear track may differ
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    m = o.data; a = np.empty(len(m.polygons)); m.polygons.foreach_get('area', a); u = np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv', u); n = np.empty(len(m.loops)*3); m.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3); fn = np.empty(len(m.polygons)*3); m.polygons.foreach_get('normal', fn); fn = np.repeat(fn.reshape(-1, 3), 3, 0); back = ((n*fn).sum(1) < 0).sum()
    e = []
    if not np.isfinite(u).all() or not np.isfinite(n).all(): e.append('bad numbers')
    if (a < 1e-10).sum(): e.append('%d zero-area faces' % (a < 1e-10).sum())
    if back > len(n)*.002: e.append('%d of %d normals against their face' % (back, len(n)))
    if o.name.startswith('Paint') and (u.min() < 0 or u.max() > 1): e.append('uv outside')
    if e: print('NOTE', o.name, e)
for f in sorted(os.listdir(S.TEX)):
    i = bpy.data.images.load(S.TEX+f); print('texture', f, tuple(i.size), os.path.getsize(S.TEX+f)//1024, 'KB')
