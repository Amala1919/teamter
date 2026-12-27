"""Surfaces as shader nodes, only used while the textures are baked. tc: metres along the piece (x = the way wood runs), rnd: one number per piece."""
import bpy, numpy as np
from looks import L, rgb, lin
class G:
    def __init__(s, m): m.use_nodes = True; s.T = m.node_tree; s.T.nodes.clear()
    def new(s, t, **k):
        n = s.T.nodes.new('ShaderNode'+t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def put(s, sock, v):
        if v is None: return
        if hasattr(v, 'links'): s.T.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def attr(s, n, out='Vector'): return s.new('Attribute', attribute_name=n).outputs[out]
    def m(s, op, a, b=None, c=None):
        n = s.new('Math', operation=op); [s.put(n.inputs[i], v) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def v(s, op, a, b=None): n = s.new('VectorMath', operation=op); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return n.outputs[1 if op in ('LENGTH', 'DOT_PRODUCT') else 0]
    def noise(s, v, k, d=3, r=.55, w=0): n = s.new('TexNoise'); [s.put(n.inputs[a], b) for a, b in (('Vector', v), ('Scale', k), ('Detail', d), ('Roughness', r), ('Distortion', w))]; return n.outputs[0]
    def cell(s, v, k, f='F1', out='Distance'): n = s.new('TexVoronoi', feature=f); s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], k); return n.outputs[out]
    def ramp(s, x, a, b, lo=0., hi=1.): n = s.new('MapRange', interpolation_type='SMOOTHSTEP'); [s.put(n.inputs[i], q) for i, q in enumerate((x, a, b, lo, hi))]; return n.outputs[0]
    def mix(s, a, b, f): n = s.new('Mix', data_type='RGBA'); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def gain(s, c, k): x = s.new('Combine'+'XYZ'); [s.put(i, k) for i in x.inputs]; n = s.new('Mix', data_type='RGBA', blend_type='MULTIPLY'); s.put(n.inputs[0], 1.); s.put(n.inputs[6], c); s.put(n.inputs[7], x.outputs[0]); return n.outputs[2]
    def split(s, v): return s.new('SeparateXYZ'), v
    def xyz(s, v): n = s.new('SeparateXYZ'); s.put(n.inputs[0], v); return n.outputs
def surface(g, look):
    """-> colour, smoothness, height in metres"""
    k, a, b, me, sm, gl = L[look]; a = lin(rgb(a)); b = lin(rgb(b)) if b else a; tc = g.attr('tc'); rnd = g.attr('rnd', 'Fac'); M = g.m; mul = lambda x, y: g.v('MULTIPLY', x, y); soft = g.noise(tc, 1.1, 3); hue = M('MULTIPLY_ADD', rnd, .2, .9)
    if k == 'wood':
        w = g.noise(mul(tc, (.9, 3., 3.)), 1., 2); n = g.noise(g.v('ADD', mul(tc, (.32, 4.2, 4.2)), mul(g.attr('tc'), (0, 0, 0))), 1., 2, .5, .6); ring = M('SINE', M('MULTIPLY', n, 46.)); ring = g.ramp(ring, -.2, 1.); fine = g.noise(mul(tc, (2.2, 60., 60.)), 1., 3, .6)
        knot = g.ramp(g.cell(mul(tc, (.55, 2.4, 2.4)), 1.), .05, .17, 1., 0.); f = M('ADD', M('MULTIPLY', ring, .5), M('MULTIPLY', g.ramp(fine, .4, .72), .42)); f = M('MAXIMUM', M('MULTIPLY', f, M('MULTIPLY_ADD', w, .9, .45)), M('MULTIPLY', knot, .9))
        return g.gain(g.mix(a, b, f), M('MULTIPLY_ADD', rnd, .34, .84)), M('SUBTRACT', sm, M('MULTIPLY', f, .16)), M('MULTIPLY', M('ADD', M('MULTIPLY', ring, .5), fine), -.0022)
    if k == 'metal':
        p = g.noise(tc, 2.6, 5, .62, .5); st = g.noise(mul(tc, (3., 34., 34.)), 1., 2); f = M('ADD', M('MULTIPLY', g.ramp(p, .42, .74), .62), M('MULTIPLY', g.ramp(st, .5, .8), .2)); return g.gain(g.mix(a, b, f), hue), M('SUBTRACT', sm, M('MULTIPLY', f, .26)), M('MULTIPLY', p, .0025)
    if k == 'hammer':
        d = g.cell(tc, 6.5, 'SMOOTH_F1'); p = g.noise(tc, 1.7, 5, .6, .6); f = M('ADD', M('MULTIPLY', g.ramp(p, .42, .72), .66), M('MULTIPLY', g.ramp(d, .2, .8), .28)); return g.gain(g.mix(a, b, f), hue), M('SUBTRACT', sm, M('MULTIPLY', f, .2)), M('MULTIPLY', M('MULTIPLY', d, d), .022)
    if k == 'enamel':
        f = M('MULTIPLY', g.ramp(soft, .3, .74), .6); sp = g.ramp(g.noise(tc, 38., 2), .74, .78); drip = g.ramp(g.noise(mul(tc, (4., 4., 4.)), 1., 4, .6), .5, .85); return g.mix(g.gain(g.mix(a, b, f), hue), b, M('MULTIPLY', sp, .7)), M('SUBTRACT', sm, M('ADD', M('MULTIPLY', drip, .12), M('MULTIPLY', sp, .25))), M('MULTIPLY', g.noise(tc, 5., 2), .002)
    if k in ('stone', 'skin'):
        n = g.noise(tc, 5. if k == 'stone' else 2., 5, .62); s_ = g.ramp(g.noise(tc, 46., 2), .64, .74); q = (.7, .3, .009) if k == 'stone' else (.7, .22, .002); f = M('ADD', M('MULTIPLY', g.ramp(n, .36, .72), q[0]), M('MULTIPLY', s_, q[1])); return g.gain(g.mix(a, b, f), hue), M('SUBTRACT', sm, M('MULTIPLY', f, .08)), M('MULTIPLY', n, q[2])
    if k == 'brick':
        v = mul(tc, (2.5, 2.5, 5.)); e = g.cell(v, 1., 'DISTANCE_TO_EDGE'); j = g.ramp(e, .035, .1); c = g.cell(v, 1., 'F1', 'Color'); r = g.xyz(c)[0]; n = g.noise(tc, 14., 3); return g.mix(b, g.gain(a, M('MULTIPLY_ADD', M('ADD', r, n), .42, .58)), j), sm, M('ADD', M('MULTIPLY', j, .02), M('MULTIPLY', n, .006))
    if k == 'cloth':
        u = g.noise(mul(tc, (5., 90., 90.)), 1., 2); w = g.noise(mul(tc, (90., 5., 90.)), 1., 2); f = g.ramp(M('ADD', u, w), .8, 1.24); return g.gain(g.mix(a, b, M('ADD', M('MULTIPLY', f, .6), M('MULTIPLY', soft, .3))), hue), sm, M('MULTIPLY', M('ADD', u, w), .003)
    if k == 'washi':
        c = g.ramp(g.noise(tc, 1.6, 4, .6), .32, .72); fb = g.ramp(g.noise(mul(tc, (4., 30., 9.)), 1., 3, .6, 1.2), .6, .7); fc = g.ramp(g.noise(mul(tc, (26., 5., 12.)), 1., 3, .6, 1.4), .6, .7); f = M('ADD', M('MULTIPLY', c, .5), M('MULTIPLY', M('MAXIMUM', fb, fc), .32)); return g.mix(a, b, f), sm, M('MULTIPLY', M('MAXIMUM', fb, fc), .003)
    if k == 'tile':
        p = g.xyz(g.attr('p0')); r = M('SQRT', M('ADD', M('MULTIPLY', p[0], p[0]), M('MULTIPLY', p[1], p[1]))); t = M('DIVIDE', M('SUBTRACT', M('MULTIPLY', p[2], .72), M('MULTIPLY', r, .72)), .30); row = M('FLOOR', t); v = M('FRACT', t); n = 42.; u = M('MULTIPLY_ADD', M('ARCTAN2', p[1], p[0]), n/(2*np.pi), M('MULTIPLY', M('PINGPONG', row, 1.), .5)); fu = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD', u, 100.)), .5)); lip = M('MULTIPLY', M('MULTIPLY', fu, fu), 1.5); d = M('SUBTRACT', v, lip); d = M('FRACT', M('ADD', d, 1.)); co = g.new('CombineXYZ'); g.put(co.inputs[0], M('FLOOR', M('ADD', u, 100.))); g.put(co.inputs[1], row); wn = g.new('TexWhiteNoise'); g.put(wn.inputs[0], co.outputs[0]); sh = M('MULTIPLY_ADD', wn.outputs[0], .5, .72); edge = g.ramp(d, 0., .13); return g.gain(g.mix(b, a, edge), sh), sm, M('MULTIPLY', M('SUBTRACT', 1., d), .03)
    if k == 'map':
        n = g.noise(tc, 2.4, 3); l = g.ramp(M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('MULTIPLY', n, 9.)), .5)), .05, .1, 1., 0.); return g.mix(a, b, M('MULTIPLY', l, .8)), sm, 0.
    return g.mix(a, b, g.ramp(soft, .3, .75)), sm, 0.      # light
def material(look, image, what):
    """what: colour, value (metal, smooth, light), normal, or shade (large and small shadow, edges)"""
    m = bpy.data.materials.new(look or 'shade'); g = G(m); o = g.new('OutputMaterial'); t = g.new('TexImage'); t.image = image; g.T.nodes.active = t; t.select = True
    def emit(c): e = g.new('Emission'); g.put(e.inputs[0], c); g.put(o.inputs[0], e.outputs[0])
    def pack(*v): c = g.new('CombineColor'); [g.put(i, q) for i, q in zip(c.inputs, v)]; return c.outputs[0]
    if what == 'shade':
        q = []
        for d, n in ((1.1, 24), (.16, 12)): a = g.new('AmbientOcclusion', samples=n); a.inputs['Distance'].default_value = d; q.append(a.outputs['AO'])
        b = g.new('Bevel', samples=8); b.inputs[0].default_value = .022; q.append(g.m('SUBTRACT', 1., g.v('DOT_PRODUCT', b.outputs[0], g.new('NewGeometry').outputs['Normal']))); emit(pack(*q)); return m
    c, s, h = surface(g, look); k = L[look]
    if what == 'colour': emit(c)
    if what == 'value': emit(pack(k[3], s, k[5]/3.4))
    if what == 'normal':
        p = g.new('BsdfPrincipled'); b = g.new('Bump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; g.put(b.inputs['Height'], h); g.put(p.inputs['Normal'], b.outputs[0]); g.put(o.inputs[0], p.outputs[0])
    return m
