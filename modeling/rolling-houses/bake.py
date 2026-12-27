"""Unwrap one zone of one house and bake its textures: python3 bake.py <kettle|lantern|crew> <ext|int> [size]"""
import sys, importlib, time, os, paths, numpy as np, bpy
from mesh import Mesh, weld, join
from lib import rot
from looks import L
NAME = {'kettle': 'Yuwakashimaru', 'lantern': 'Yobinto', 'crew': 'Crew'}; TEX = paths.W+paths.FILE+'/Textures/'; UV = paths.W+'uv/'
glass = lambda l: L[l][0] == 'glass'
def pieces(mod):
    """every piece of a house, or of the crew and cargo together (then the node name carries whose it is)"""
    M = importlib.import_module(mod)
    if mod != 'crew': return M.build().P
    import rig
    part = lambda h, p: rig.part(rig.rig_of(h.name), p) if h.name.split('_')[0] in rig.RIGS else 'Body'
    return [{**p, 'node': h.name+'/'+p['node'], 'part': h.name+'/'+part(h, p)} for h in M.people()+M.cargo() for p in h.P]
def key(p): return p.get('part', p['node'])
def plan(P, zone):
    """painted pieces of a zone, and for each the earlier one whose place in the texture it shares (wheels are all alike)"""
    I = [i for i, p in enumerate(P) if p['zone'] == zone and not glass(p['look'])]; W = {}
    for i in I:
        if P[i]['node'].startswith('Wheel_'): W.setdefault(P[i]['node'], []).append(i)
    first = {}; k = list(W.values())
    for w in k[1:]:
        assert [P[i]['look'] for i in w] == [P[i]['look'] for i in k[0]]; first.update(zip(w, k[0]))
    return I, first
def unroll(p, V):
    """a wall that runs round the house axis: angle and length along the wall instead of flat projections"""
    m = p['m']; r = np.hypot(V[:, 0], V[:, 1]); s = np.ptp(m.V, axis=0)
    if s.max() < 1100 or r.min() < 800 or p['look'] in ('ink',): return None
    d = (m.N[:, 0]*m.V[:, 0]+m.N[:, 1]*m.V[:, 1])/np.hypot(m.V[:, 0], m.V[:, 1])
    if not (d.min() > .3 or d.max() < -.3): return None
    a = np.arctan2(V[:, 1], V[:, 0]); c = np.arctan2(np.sin(a).mean(), np.cos(a).mean()); a = (a-c+np.pi) % (2*np.pi)-np.pi
    if np.ptp(a) > 5.6: return None
    o = np.argsort(V[:, 2]); z, ix = np.unique(np.round(V[o, 2], 0), return_index=True); q = r[o][ix]; l = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.clip(np.diff(q), -1e3, 1e3)))]; return np.c_[a*r.mean()*np.sign(d.mean()), np.interp(V[:, 2], z, l)]/1000
def weight(p):
    """how much of the texture a piece deserves: wide plain walls need less than furniture"""
    m = p['m']; a = np.linalg.norm(np.cross(m.V[m.F[:, 1]]-m.V[m.F[:, 0]], m.V[m.F[:, 2]]-m.V[m.F[:, 0]]), axis=1).sum()/2e6; k = L[p['look']][0]
    if a > 6 and p['look'] in ('copper', 'soot', 'rubber'): return .42
    if a > 6 and k in ('enamel', 'stone', 'washi', 'metal'): return .6
    return .7 if k == 'light' or p['look'] in ('rubber', 'iron') else 1.15 if a < .4 else 1.
def sectors(m):
    """hoops and rims are cut into short arcs, or their empty middles would waste the texture"""
    d = np.ptp(m.V, axis=0); k = int(d.argmin()); i, j = (k+1) % 3, (k+2) % 3; a = np.linalg.norm(np.cross(m.V[m.F[:, 1]]-m.V[m.F[:, 0]], m.V[m.F[:, 2]]-m.V[m.F[:, 0]]), axis=1).sum()/4
    if min(d[i], d[j]) < 700 or a > .42*d[i]*d[j]: return np.zeros(len(m.F), int)
    c = m.c()-(m.V.max(0)+m.V.min(0))/2; return (np.degrees(np.arctan2(c[:, j], c[:, i]))//30).astype(int)+6
def mesh(name, P, I, moved=None):
    """one object of many pieces; corners inside a piece are joined so that the unwrap keeps them together"""
    V, F, N, T, Rn, A, Lk, own, n = [], [], [], [], [], [], [], [], 0
    for i in I:
        p = P[i]; m = p['m']; w, ok = weld(m, .05); q = m.V if moved is None or key(p) not in moved else moved[key(p)](m.V)
        from mesh import weld_ids
        k = weld_ids(m.V, .05); keep = np.flatnonzero(ok); sec = sectors(m); cid = (k[m.F]*13+sec[:, None])[keep]; u_, f_ = np.unique(cid, return_index=True); f = m.F[keep].ravel()[f_]; V.append(q[f]); F.append(np.searchsorted(u_, cid)+n); N.append((m.N if moved is None or key(p) not in moved else moved[key(p)](m.V+m.N)-q)[m.F[keep]].reshape(-1, 3)); T.append(p['tc'][f]); A.append(m.V[f]/1000); Rn.append(np.full(len(f), p['rnd'])); Lk += [p['look']]*len(keep); own.append(np.c_[np.full(len(keep), i), keep]); n += len(f)
    V, F, N = np.concatenate(V), np.concatenate(F), np.concatenate(N); me = bpy.data.meshes.new(name); me.from_pydata((V/1000).tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.normals_split_custom_set(N.tolist())
    for a, d, t in (('tc', np.concatenate(T), 'FLOAT_VECTOR'), ('p0', np.concatenate(A), 'FLOAT_VECTOR'), ('rnd', np.concatenate(Rn), 'FLOAT')): x = me.attributes.new(a, t, 'POINT'); x.data.foreach_set('vector' if t != 'FLOAT' else 'value', d.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o, np.array(Lk), np.concatenate(own)
def unwrap(o, P, own, size):
    me = o.data; u = me.uv_layers.new(name='UVMap'); fi = np.zeros(len(me.polygons), bool); Vv = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', Vv); Vv = Vv.reshape(-1, 3)*1000; F = np.array([p.vertices[:] for p in me.polygons]); q = np.zeros((len(F), 3, 2))
    at = me.attributes['p0']; p0 = np.empty(len(Vv)*3, np.float32); at.data.foreach_get('vector', p0); p0 = p0.reshape(-1, 3)*1000
    st = np.flatnonzero(np.r_[True, own[1:, 0] != own[:-1, 0], True])
    for a, b in zip(st[:-1], st[1:]):
        f = F[a:b]; x = np.unique(f); r = unroll(P[own[a, 0]], p0[x])
        if r is not None: fi[a:b] = True; q[a:b] = r[np.searchsorted(x, f)]
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', ~fi); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=np.radians(60), island_margin=0, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    u = me.uv_layers['UVMap']; d = np.empty(len(F)*6, np.float32); u.data.foreach_get('uv', d); d = d.reshape(-1, 3, 2); d[fi] = q[fi]; u.data.foreach_set('uv', d.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); u = me.uv_layers['UVMap']; d = np.empty(len(F)*6, np.float32); u.data.foreach_get('uv', d); w = np.ones(len(F)); [w.__setitem__(slice(a, b), weight(P[own[a, 0]])) for a, b in zip(st[:-1], st[1:])]; u.data.foreach_set('uv', (d.reshape(-1, 3, 2)*w[:, None, None]).astype(np.float32).ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=1.6/2048, shape_method=os.environ.get('PACK', 'CONCAVE')); bpy.ops.object.mode_set(mode='OBJECT')
    u = me.uv_layers['UVMap']; d = np.empty(len(F)*6, np.float32); u.data.foreach_get('uv', d); return d.reshape(-1, 3, 2), int(fi.sum())
def run(mod, zone, size):
    from PIL import Image, ImageFilter
    from scipy.ndimage import gaussian_filter
    import scene as S
    t = time.time(); say = lambda *a: print(mod, zone, *a, round(time.time()-t, 1), 's', flush=True); P = pieces(mod); I, same = plan(P, zone); S.reset(); M = importlib.import_module(mod); moved = {}
    if mod != 'crew':
        H = M.build(); piv = {n: H.nodes[n][1] for n in H.nodes}
        for n, (ax, deg, _) in M.OPEN.items(): B = _axis(ax, deg); moved[n] = lambda v, B=B, c=piv[n]: (v-c)@B.T+c
        for k, n in enumerate(q for q in H.nodes if q.startswith('Wheel_')): moved[n] = lambda v, k=k: v+[0, 40000+4000*k, 0]
    else:
        for k, n in enumerate(dict.fromkeys(key(P[i]) for i in I)): moved[n] = lambda v, k=k: v+[4000*(k % 8), 4000*(k//8), 0]
    mine = [i for i in I if i not in same]; o, Lk, own = mesh('Bake', P, mine, moved); uv, rolled = unwrap(o, P, own, size); say('unwrapped', len(uv), 'rolled', rolled)
    area = lambda q: np.abs((q[:, 1, 0]-q[:, 0, 0])*(q[:, 2, 1]-q[:, 0, 1])-(q[:, 1, 1]-q[:, 0, 1])*(q[:, 2, 0]-q[:, 0, 0])).sum()/2 if q.shape[2] == 2 else np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1).sum()/2
    F = np.concatenate([P[i]['m'].V[P[i]['m'].F[own[own[:, 0] == i, 1]]] for i in mine])/1000; cov = area(uv); print(' covers %.2f of the texture, %.0f m2, %.0f px/m at 4096' % (cov, area(F), 4096*np.sqrt(cov/area(F)))); os.makedirs(UV, exist_ok=True); os.makedirs(TEX, exist_ok=True); np.savez(UV+'%s_%s.npz' % (mod, zone), uv=uv, own=own)
    if size == 0: return
    other = [i for i, p in enumerate(P) if p['zone'] != zone and not glass(p['look']) and not p['node'].startswith('Wheel_')]
    if other: mesh('Other', P, other, moved)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('T', 2)); s.cycles.use_denoising = False; s.render.bake.margin = 8; s.render.bake.margin_type = 'EXTEND'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; names = list(dict.fromkeys(Lk)); idx = [names.index(l) for l in Lk]
    def go(what, n, samples):
        im = bpy.data.images.new(what, n, n, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; o.data.materials.clear(); [o.data.materials.append(paint.material(l, im, what)) for l in (names if what != 'shade' else [None])]; o.data.polygons.foreach_set('material_index', idx if what != 'shade' else [0]*len(idx)); s.cycles.samples = samples; s.render.bake.margin = max(2, n//256)
        bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT'); a = np.empty(n*n*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); say('baked', what); return a.reshape(n, n, 4)[::-1, :, :3]
    import paint
    up = lambda a, n: np.stack([np.asarray(Image.fromarray(a[..., k]).resize((n, n), Image.BICUBIC)) for k in range(a.shape[2])], -1)
    h = min(size, 2048); sh = up(np.ascontiguousarray(go('shade', h, 2)), size); c = go('colour', size, 3 if size < 4096 else 2); v = go('value', size, 1); nm = go('normal', size, 1)
    big, small, e = np.clip(sh[..., 0], 0, 1), np.clip(sh[..., 1], 0, 1), np.clip(sh[..., 2]*3.2, 0, 1); lit = np.clip(v[..., 2]*3.4, 0, 1); ao = np.clip(.25+.75*big, 0, 1)*np.clip(.45+.55*small, 0, 1); dark = (1-ao)*(1-lit); tint = np.array([.30, .12, .20], np.float32); k = 1-dark[..., None]*(1-tint*.75)*.78
    c = np.clip(c, 0, 1)*k; c = c+(np.clip(c*1.9+.03, 0, 1)-c)*(e*.55*(1-lit))[..., None]; srgb = np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, 1)**(1/2.4)-.055); sm = np.clip(v[..., 1]-.10*dark-.08*e, 0, 1); n = MAT(mod, zone); b = lambda a: (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
    save = lambda a, f, d=TEX: Image.fromarray(b(a)).save(d+f, compress_level=4)
    save(srgb, n+'_BaseColor.png'); save(np.dstack([v[..., 0], ao, 0*ao, sm]), n+'_Mask.png'); save(nm, n+'_Normal.png'); em = srgb*(v[..., 2:]); em2 = em if size <= 2048 else em[::2, ::2]; save(em2, n+'_Emission.png'); save(np.dstack([ao, 1-sm, v[..., 0]]), n+'_ORM.png', paths.W); say('written')
def MAT(mod, zone): return paths.MAT+'_'+NAME[mod]+('' if mod == 'crew' else '_Exterior' if zone == 'ext' else '_Interior')
def _axis(ax, deg):
    from mathutils import Matrix, Vector
    return np.array(Matrix.Rotation(np.radians(deg), 3, Vector(ax)))
if __name__ == '__main__': run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1024)
