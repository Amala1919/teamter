"""Whole trees grown from branches and leaves, rendered in Cycles.
python3 trees.py side     -> sheet `tree_far` (16 trees seen from the side, soft light from the left baked in)
python3 trees.py top      -> layers forest_far (80 m) and canopy (12 m) from straight above
--spp n --threads n --only name,name"""
import env, sys, os, time, zlib, numpy as np
import bpy
from tx import f4, WORK, hexl, srgb, T, smooth, save, OUT
import foliage as fo
CACHE = WORK+'/tex_cache/trees'; os.makedirs(CACHE, exist_ok=True)
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
P = fo.PAL; GREEN = np.array([[.030, .050, .022], [.040, .064, .026], [.024, .040, .018], [.056, .070, .028]])
# form: H height, first = first branch, n = branches per level, ang = angle from the parent, rel = length of a child, prof = crown outline over the height, leaf = size, dens = leaves per spray
KIND = dict(
 beech=dict(H=15, first=.15, n=(26, 9, 5), ang=(1.0, .80, .75), lean=.08, w=.44, prof=lambda t: np.sin(np.pi*np.clip(.22+.75*t, 0, 1))**.7, up=.075, leaf=.145, dens=50, flat=.55, bark=(.17, .16, .148), r=.0125),
 maple=dict(H=10, first=.14, n=(22, 9, 5), ang=(1.12, .80, .75), lean=.18, w=.56, prof=lambda t: np.sin(np.pi*np.clip(.26+.70*t, 0, 1))**.6, up=.060, leaf=.115, dens=52, flat=.35, bark=(.10, .083, .068), r=.0125),
 oak=dict(H=14, first=.18, n=(20, 8, 5), ang=(1.1, .85, .8), lean=.16, w=.52, prof=lambda t: np.sin(np.pi*np.clip(.22+.72*t, 0, 1))**.6, up=.065, leaf=.18, dens=40, flat=.75, bark=(.10, .086, .070), r=.0145),
 birch=dict(H=14, first=.20, n=(26, 8, 4), ang=(.85, .75, .7), lean=.08, w=.34, prof=lambda t: np.sin(np.pi*np.clip(.20+.78*t, 0, 1))**.7, up=.09, leaf=.110, dens=44, flat=.9, bark=(.46, .44, .40), r=.0085),
 larch=dict(H=18, first=.10, n=(90, 10, 0), ang=(1.45, .95, .7), lean=.03, w=.215, prof=lambda t: (1-t)**.85*(.55+.45*np.minimum(t/.12, 1))+.012, up=.015, leaf=.075, dens=44, flat=1.4, bark=(.11, .082, .062), r=.0085, con=1),
 cedar=dict(H=20, first=.05, n=(130, 11, 0), ang=(1.58, .85, .7), lean=.02, w=.185, prof=lambda t: (1-t)**.80*(.65+.35*np.minimum(t/.10, 1))+.010, up=-.02, leaf=.17, dens=50, flat=1.2, bark=(.10, .062, .040), r=.0095, con=1))
def path(p, d, L, up, r, wob, n):
    Q = [p]; st = L/n
    for i in range(n): d = unit(d+r.normal(0, wob, 3)+np.array([0, 0, up])); p = p+d*st; Q.append(p)
    return np.array(Q)
def grow(k, seed, bare=False):
    q = KIND[k]; r = np.random.default_rng(seed); H = q['H']*r.uniform(.9, 1.08); con = q.get('con', 0); B = []; S = []; tr = path(np.zeros(3), unit(np.array([r.normal(0, q['lean']*.5), r.normal(0, q['lean']*.5), 1.])), H*(.985 if con else .84), .10, r, .015 if con else .075, 16); R0 = H*q['r']; rad = lambda t: R0*(1-t)**(.9 if con else .75)+.012; B.append((tr, rad(np.linspace(0, .98, 17))*np.r_[1.25, np.ones(16)])); g = r.uniform(0, 6.3)
    at = lambda Q, t: (Q[min(int(t*(len(Q)-1)), len(Q)-2)]*(1-(t*(len(Q)-1)-min(int(t*(len(Q)-1)), len(Q)-2)))+Q[min(int(t*(len(Q)-1)), len(Q)-2)+1]*(t*(len(Q)-1)-min(int(t*(len(Q)-1)), len(Q)-2)), unit(Q[min(int(t*(len(Q)-1)), len(Q)-2)+1]-Q[min(int(t*(len(Q)-1)), len(Q)-2)]))
    n1, n2, n3 = q['n']; n3 = n3 or 0
    for i in range(n1):
        t = q['first']+(1-q['first'])*((i+r.uniform(-.3, .3)+.5)/n1)**(.95 if con else .85); t = min(t, .985); p, d = at(tr, t); g += 2.39996+r.normal(0, .25); u = (t-q['first'])/(1-q['first']); L = H*q['w']*q['prof'](u)*r.uniform(.78, 1.15); a = q['ang'][0]*(1.0 if con else 1.12-.62*u)+r.normal(0, .08); h = np.array([np.cos(g), np.sin(g), 0]); d1 = unit(h*np.sin(a)+np.array([0, 0, 1])*np.cos(a)) if con else unit(d*np.cos(a)+h*np.sin(a)); L = max(L, .22); b1 = path(p, d1, L, q['up'], r, .05 if con else .10, 9); B.append((b1, max(rad(t)*.50, .012)*np.linspace(1, .22, 10))); S.append((b1[-1], unit(b1[-1]-b1[-2]), min(.30, .15+L*.12)))
        for j in range(n2):
            v = .22+.76*(j+r.random())/n2; p2, e = at(b1, v); side = 1 if j % 2 else -1; z = np.array([0, 0, 1.]); s = unit(np.cross(e, z)+r.normal(0, .35, 3))*side; a2 = q['ang'][1]*r.uniform(.8, 1.15); L2 = L*(.52 if not con else .40)*(1.15-v*.75)*r.uniform(.75, 1.2); b2 = path(p2, unit(e*np.cos(a2)+s*np.sin(a2)), L2, q['up']*.7, r, .10, 6); B.append((b2, max(rad(t)*.2, .007)*np.linspace(1, .3, 7)))
            if con or not n3: [S.append((*at(b2, w), min(.17, .07+L*.06))) for w in np.linspace(.1, .99, max(int(L2/.22), 2))]; continue
            for m in range(n3): w = .25+.74*(m+r.random())/n3; p3, f = at(b2, w); s = unit(np.cross(f, z)+r.normal(0, .5, 3))*(1 if m % 2 else -1); L3 = max(L2*.45*(1.1-.5*w)*r.uniform(.7, 1.2), .25); b3 = path(p3, unit(f*.75+s*.65), L3, q['up']*.5, r, .14, 4); B.append((b3, np.linspace(.0075, .003, 5))); S.append((*at(b3, .50), L3*.50)); S.append((*at(b3, .98), L3*.46))
            if bare:
                for m in range(9): w = r.uniform(.2, .99); p3, f = at(b2, w); b3 = path(p3, unit(f+r.normal(0, .8, 3)), r.uniform(.3, .9), .05, r, .16, 4); B.append((b3, np.linspace(.0085, .0035, 5)))
    return H, B, S, r
def mesh(k, name, pal, seed, bare=False, keep=1.):
    q = KIND[k]; H, B, S, r = grow(k, seed, bare); V, F, C = [], [], []; off = 0; K = 5; ca = np.arange(K)*2*np.pi/K
    for b, w in B:
        n = len(b); d = unit(np.gradient(b, axis=0)); a = unit(np.cross(d, [.31, .17, .93])); c = np.cross(d, a); ring = b[:, None]+w[:, None, None]*(a[:, None]*np.cos(ca)[None, :, None]+c[:, None]*np.sin(ca)[None, :, None]); V.append(ring.reshape(-1, 3)); i = np.arange((n-1)*K).reshape(n-1, K); j = np.roll(i, -1, 1); F.append(np.stack([i, j, j+K, i+K], -1).reshape(-1, 4)+off); off += n*K; C.append(np.tile(np.array(q['bark'])*r.uniform(.8, 1.2), (n*K, 1)))
    if not bare or keep < 1:
        p = np.array([s[0] for s in S]); e = np.array([s[1] for s in S]); sp = np.array([s[2] for s in S]); m = int(q['dens']*(1 if not bare else 1)); I = np.repeat(np.arange(len(p)), m); I = I[r.random(len(I)) < keep]; N = len(I); con = q.get('con', 0); o = r.normal(0, 1, (N, 3))*[1, 1, .42 if not con else .55]; pos = p[I]+o*(sp[I]*(.62 if not con else .85))[:, None]; nrm = unit(np.array([0, 0, 1.])+r.normal(0, q['flat'], (N, 3))); dr = unit(e[I]*.8+r.normal(0, .8, (N, 3))+[0, 0, -.25]) if not con else unit(e[I]+r.normal(0, .55, (N, 3))+[0, 0, .25 if k == 'larch' else .05]); dr = unit(dr-nrm*(dr*nrm).sum(1, keepdims=True)); sd = np.cross(nrm, dr); L = q['leaf']*r.uniform(.7, 1.25, N)[:, None]*(1 if not con else 1.5); w = L*(.36 if not con else .17); v = np.stack([pos, pos+dr*L*.45+sd*w, pos+dr*L, pos+dr*L*.45-sd*w], 1).reshape(-1, 3)
        base = pal[r.integers(len(pal))]; tone = np.array([pal[r.integers(len(pal))] for _ in range(len(p))]); big = (np.sin(p@r.normal(0, .35, 3)+r.uniform(0, 6))*.5+.5)[:, None]; c = (base*.35+tone[I]*.40+pal[r.integers(len(pal), size=N)]*.25)*(1+r.normal(0, .14, (N, 1)))*(.88+.24*big[I]); V.append(v); F.append(np.arange(N*4).reshape(N, 4)+off); C.append(np.repeat(c, 4, 0))
    V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(f4).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32)*4); me.update(calc_edges=True); at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(f4).ravel()); me.validate(); return me, V.min(0), V.max(0), len(F)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def material(mode):
    m = bpy.data.materials.new(mode); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'
    if mode == 'lit': d = N.new('ShaderNodeBsdfDiffuse'); t = N.new('ShaderNodeBsdfTranslucent'); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .33; L.new(a.outputs[0], d.inputs[0]); L.new(a.outputs[0], t.inputs[0]); L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    elif mode == 'white': d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.35, .35, .35, 1); L.new(d.outputs[0], o.inputs[0])
    else:
        e = N.new('ShaderNodeEmission'); L.new(e.outputs[0], o.inputs[0])
        if mode == 'col': i = N.new('ShaderNodeObjectInfo'); h = N.new('ShaderNodeHueSaturation'); mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.25; L.new(i.outputs['Random'], mr.inputs[0]); L.new(mr.outputs[0], h.inputs['Value']); L.new(a.outputs[0], h.inputs['Color']); L.new(h.outputs[0], e.inputs[0])
        elif mode == 'pos': g = N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], e.inputs[0])
        elif mode == 'nrm': g = N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Normal'], e.inputs[0])
    return m
def shoot(sc, W, H, spp, th, path_, film=True, dn=False):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.threads_mode = 'FIXED'; r.threads = th; r.film_transparent = film; c = sc.cycles; c.samples = spp; c.use_denoising = dn; c.max_bounces = 5; c.diffuse_bounces = 4; c.transmission_bounces = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'; r.filepath = path_; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(path_); a = np.empty(W*H*4, f4); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(path_); return a.reshape(H, W, 4)[::-1].copy()
def camera(sc, loc, rot, scale): c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; c.clip_end = 300; o = bpy.data.objects.new('c', c); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); sc.camera = o
def light(sc, elev, azim, power, sky, ang=8.):
    s = bpy.data.lights.new('s', 'SUN'); s.energy = power; s.angle = np.radians(ang); o = bpy.data.objects.new('s', s); o.rotation_euler = (np.radians(90-elev), 0, np.radians(azim)); sc.collection.objects.link(o); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = 1.
soft = lambda c, k=.80, m=.16: (c*(1-m)+c.mean(1, keepdims=True)*m*np.array([1.2, 1., .75]))*k
FAR = [('maple_red_a', 'maple', 'maple_red', 1), ('maple_red_b', 'maple', 'maple_red', 2), ('maple_orange_a', 'maple', 'maple_orange', 3), ('maple_orange_b', 'maple', 'maple_orange', 4), ('beech_gold_a', 'beech', 'beech_gold', 5), ('beech_gold_b', 'beech', 'beech_gold', 6), ('beech_gold_c', 'beech', 'beech_gold', 7), ('oak_rust_a', 'oak', 'oak_rust', 8), ('oak_rust_b', 'oak', 'oak_rust', 9), ('birch_yellow_a', 'birch', 'birch_yellow', 10), ('birch_yellow_b', 'birch', 'birch_yellow', 11), ('larch_gold_a', 'larch', 'larch_gold', 12), ('cedar_green_a', 'cedar', None, 13), ('cedar_green_b', 'cedar', None, 14), ('bare_a', 'beech', None, 15), ('bare_b', 'oak', 'dead', 16)]
def build(n, k, pal, seed):
    bare = n.startswith('bare'); p = soft(P[pal]) if pal else GREEN; return mesh(k, n, p, seed, bare, (.05 if n == 'bare_b' else 1.) if n != 'bare_a' else 1.)
def side(spp, th, only=None):
    from leaves_iroha import write, Sheet, N
    IT = []
    for n, k, pal, seed in FAR:
        f = f'{CACHE}/{n}.npz'
        if only is None or n in only or not os.path.exists(f):
            t0 = time.time(); sc = reset(); me, lo, hi, nf = build(n, k, pal, seed); me.materials.append(material('lit')); sc.collection.objects.link(bpy.data.objects.new(n, me)); w = max(2*max(-lo[0], hi[0], .1), hi[2])*1.03; camera(sc, (0, -60, w/2-w*.004), (np.pi/2, 0, 0), w); light(sc, 38, -66, 5.2, (.66, .68, .71)); a = shoot(sc, N, N, spp, th, f[:-3]+'exr'); np.savez_compressed(f, a=a.astype(np.float16), w=w, h=hi[2]); print(n, nf, 'faces', round(w, 1), 'm', round(time.time()-t0, 1), 's', flush=True)
        q = np.load(f); a = q['a'].astype(f4); al = np.clip(a[..., 3], 0, 1); s = Sheet(N, N); s.c = 1.6*a[..., :3]/np.maximum(al, 1e-3)[..., None]; s.a = np.clip(al*1.25, 0, 1); IT.append((n, s, round(float(q['w']), 2), round(float(q['w']), 2), 'tree'))
    write('tree_far', IT)
MIX = dict(beech_gold=.26, oak_rust=.20, maple_red=.10, maple_orange=.10, birch_yellow=.09, larch_gold=.05, cedar_green=.13, bare=.07)
def top(name, size, count, scale, R, spp, th, seed, mixes=MIX, blur=.10):
    t0 = time.time(); sc = reset(); r = np.random.default_rng(seed); M = {}
    F = {}; [F.setdefault(f[0][:-2], []).append(f) for f in FAR]      # trees are built when first needed (memory)
    def tree(k, j):
        if (k, j) not in M: n, kind, pal, s = F[k][j]; M[k, j] = build(n, kind, pal, s+100)[0]
        return M[k, j]
    ks = list(mixes); pr = np.array([mixes[k] for k in ks]); pr /= pr.sum(); g = int(round(count**.5)); ob = []; top_ = 0
    pts = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2)+.5+r.uniform(-.40, .40, (g*g, 2)))*size/g; wob = np.sin(pts[:, 0]/size*2*np.pi+1)+np.sin(pts[:, 1]/size*4*np.pi+2)
    for i, (x, y) in enumerate(pts):
        k = ks[r.choice(len(ks), p=pr)]; me = tree(k, r.integers(len(F[k]))); s = scale*r.uniform(.72, 1.18)*(.8 if k == 'cedar_green' else 1.); a = r.uniform(0, 6.3); sx = s*(1.25 if k in ('cedar_green', 'larch_gold') else 1.); z = 1.6*wob[i]+r.uniform(-1.5, 1.5)-(16*s if k in ('cedar_green', 'larch_gold') else 13*s if k in ('beech_gold', 'birch_yellow', 'oak_rust', 'bare') else 8.5*s); e = 7.*s
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if -e < x+ox < size+e and -e < y+oy < size+e: o = bpy.data.objects.new(k, me); o.location = (x+ox, y+oy, z); o.rotation_euler = (r.normal(0, .001), 0, a); o.scale = (sx, sx, s); sc.collection.objects.link(o)
    nobj = len(sc.objects); pl = bpy.data.meshes.new('g'); pl.from_pydata([(-20, -20, -11*scale), (size+20, -20, -11*scale), (size+20, size+20, -11*scale), (-20, size+20, -11*scale)], [], [(0, 1, 2, 3)]); pl.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [.075, .048, .026, 1]*4); sc.collection.objects.link(bpy.data.objects.new('g', pl)); camera(sc, (size/2, size/2, 80), (0, 0, 0), size); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); vl = sc.view_layers[0]; O = {}
    for mode, q, sky in (('col', 6, 0.), ('pos', 1, 0.), ('nrm', 6, 0.), ('white', spp, 1.)): bg.inputs[0].default_value = (sky, sky, sky, 1); vl.material_override = material(mode); O[mode] = shoot(sc, R, R, q, th, f'{CACHE}/{name}_{mode}.exr', False, mode == 'white')[..., :3]; print(name, mode, nobj, 'objects', round(time.time()-t0, 1), 's', flush=True)
    np.savez_compressed(f'{CACHE}/{name}.npz', **{k: v.astype(np.float16) for k, v in O.items()}); return O
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k)+1]) if k in a else d; spp, th = opt('--spp', 48), opt('--threads', 1); only = opt('--only', '').split(',') if '--only' in a else None
    if a[0] == 'side': side(spp, th, only)
    if a[0] == 'top':
        if only is None or 'forest_far' in only: top('forest_far', 80., 196, 1., 2048, spp, th, 3)
        if only is None or 'canopy' in only: top('canopy', 12., 9, .52, 2048, spp, th, 8)
