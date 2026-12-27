"""Reads an exported FBX back and measures it. python3 check.py <Yuwakashimaru|Yobinto|RH_Cargo>      (the crew: crewcheck.py)"""
import sys, os, json, paths, bpy, numpy as np, scene as S
from io_scene_fbx import parse_fbx
name = sys.argv[1]; F = paths.W+paths.FILE+'/'+name+'.fbx'; root, ver = parse_fbx.parse(F); bad, names, unit = [], [], None
for e in root.elems:
    if e.id == b'GlobalSettings':
        for p in e.elems:
            for q in p.elems: unit = {**(unit or {}), q.props[0].decode(): q.props[-1]} if q.props and q.props[0] in (b'UpAxis', b'UpAxisSign', b'FrontAxis', b'FrontAxisSign', b'CoordAxis', b'CoordAxisSign', b'UnitScaleFactor') else unit
    if e.id == b'Objects':
        for q in e.elems:
            if q.id != b'Model': continue
            names.append(q.props[1].split(b'\0')[0].decode())
            for r in q.elems:
                if r.id == b'Properties70':
                    for t in r.elems:
                        v = t.props[-3:]
                        if t.props[0] == b'Lcl Rotation' and max(map(abs, v)) > 1e-6: bad.append((names[-1], v))
                        if t.props[0] == b'Lcl Scaling' and max(abs(k-v[0]) for k in v) > 1e-6: bad.append((names[-1], 'scale', v))
print(name, unit, '| nodes', len(names), 'same name twice', len(names)-len(set(names)), '| turned or uneven', bad[:6])
S.reset(); bpy.ops.import_scene.fbx(filepath=F); bpy.context.view_layer.update(); O = bpy.data.objects
def V(o): v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); return v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
at = lambda n: np.array(O[n].matrix_world)[:3, 3]; M = [o for o in O if o.type == 'MESH']; seen = [o for o in M if not o.name.startswith(('Col_', 'Trigger_'))]; H = name in ('Yuwakashimaru', 'Yobinto')
for l in ('0', '1', '2') if H else ('',):
    q = [o for o in seen if o.name.endswith('_LOD'+l if H else '_Mesh')]; A = np.concatenate([V(o) for o in q]); lo, hi = A.min(0), A.max(0); print(' LOD'+l, 'objects', len(q), 'triangles', sum(len(o.data.polygons) for o in q), 'draw calls', sum(len(o.data.materials) for o in q), 'materials', sorted({m.name for o in q for m in o.data.materials}), 'size m (across, along, up)', (hi-lo).round(2), 'lowest', round(float(lo[2]), 3), 'front end y', round(float(lo[1]), 2))
if H:
    print(' colliders', sum(o.name.startswith('Col_') for o in M), 'triggers', sum(o.name.startswith('Trigger_') for o in M), 'spots', sorted(o.name for o in O if o.type == 'EMPTY' and o.name.startswith(('Task', 'Ladder', 'Light', 'Lift_', 'Pole_'))).__len__())
    for n in sorted(o.name for o in O if o.name.startswith('Wheel_') and o.type == 'EMPTY'):
        w = V(O[n+'_LOD0']); p = at(n); r = np.hypot(w[:, 1]-p[1], w[:, 2]-p[2]); print(' ', n, 'pivot', p.round(3), 'off the middle mm', (((w[:, 1:].min(0)+w[:, 1:].max(0))/2-p[1:])*1000).round(1), 'radius', round(float(r.max()), 3), 'touches the ground at', round(float(w[:, 2].min()), 3))
    for n in ('Door_F', 'Door_R', 'Hatch'): w = V(O[n+'_LOD0']); p = at(n); print(' ', n, 'hinge', p.round(2), 'nearest point of it m', round(float(np.hypot(*(w-p)[:, :2].T).min()), 3), 'reaches', round(float(np.hypot(*(w-p)[:, :2].T).max()), 2))
    body = V(O['Rooms_LOD0']); boxes = [(V(o).min(0), V(o).max(0)) for o in M if o.name.startswith('Col_Floor')]; print('  floors at m', sorted({round(float(b[1][2]), 2) for b in boxes}))
for o in M:
    m = o.data; a = np.empty(len(m.polygons)); m.polygons.foreach_get('area', a); n = np.empty(len(m.loops)*3); m.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3); fn = np.empty(len(m.polygons)*3); m.polygons.foreach_get('normal', fn); back = ((n*np.repeat(fn.reshape(-1, 3), 3, 0)).sum(1) < 0).sum(); e = []
    if o in seen:
        u = np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv', u)
        if not np.isfinite(u).all() or u.min() < -1e-4 or u.max() > 1.0001: e.append('uv outside %.3f %.3f' % (u.min(), u.max()))
        if back > len(n)*.004: e.append('%d of %d normals against their face' % (back, len(n)))
        if (a < 1e-10).sum() > len(a)*.002: e.append('%d of %d faces with no area' % ((a < 1e-10).sum(), len(a)))
    if not np.isfinite(n).all(): e.append('bad numbers')
    if e: print('  NOTE', o.name, e)
