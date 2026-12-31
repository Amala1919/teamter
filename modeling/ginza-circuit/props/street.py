"""Street furniture of the closed city streets. Front = +x (towards the track)."""
import numpy as np
from geo import *
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
def plate(g, x, y, z, w, h, sheet, name, back=GREY, r=None, t=.012, glow=0., tint=ONE, round_=False):
    """sign plate facing +x at x, centred on y, lower edge z"""
    if round_ == 'tri': P = [(0.03, .97), (.5, .06), (.97, .97)]; P = [(.5, .04), (.98, .97), (.02, .97)]; g.shape((x+.0005, y-w/2, z), (0, w, 0), (0, 0, h), sheet, name, P); q = [(p[0]*w-w/2+y, p[1]*h+z) for p in P]; g.quad('solid', [(x-t, *q[0]), (x-t, *q[2]), (x-t, *q[1]), (x-t, *q[1])], 'galvanized'); return
    if round_:
        with g(frame((x-t, y, z+h/2), (1, 0, 0), (0, 1, 0))): g.lathe([(0, 0), (w/2, 0), (w/2, t-.001), (0, t-.001)], 'metal_dark', 24, tint=(2, 2, 2)) 
    else: g.rbox((x-t, y-w/2, z), (x-.001, y+w/2, z+h), 'galvanized', .003, tint=(.9, .9, .9))
    if round_: a = np.arange(24)*2*np.pi/24; g.shape((x+.0005, y-w/2, z), (0, w, 0), (0, 0, h), sheet, name, np.c_[.5+.495*np.cos(a), .5+.495*np.sin(a)], glow=glow, tint=tint); return
    g.face((x+.0005, y-w/2, z), (0, w, 0), (0, 0, h), sheet, name, glow=glow, tint=tint)
def lantern(g, z, lod, s=1.):
    """octagonal glass lantern, hangs from z downwards, .62 m high"""
    n = 8; gl = [(.105*s, -.60*s), (.165*s, -.16*s)]
    g.lathe(gl, 'plastic', n, flat=True, tint=(1., .74, .44), glow=26.); g.lathe([(0, -.60*s), (.105*s, -.60*s)], 'plastic', n, flat=True, tint=(1., .74, .44), glow=18.)
    g.lathe([(.12*s, -.63*s), (.125*s, -.595*s), (.108*s, -.585*s)], 'metal_dark', n, flat=True, tint=BRONZE_); g.lathe([(0, -.69*s), (.018*s, -.68*s), (.024*s, -.655*s), (.05*s, -.635*s), (.12*s, -.63*s)], 'brass', 8 if not lod else 5)
    g.lathe([(.165*s, -.165*s), (.20*s, -.16*s), (.205*s, -.13*s), (.15*s, -.08*s), (.07*s, -.03*s), (.045*s, .0), (0, .0)], 'metal_dark', n, flat=True, tint=BRONZE_)
    g.lathe([(.206*s, -.137*s), (.212*s, -.128*s), (.204*s, -.119*s)], 'brass', n, sharp=1)
    if not lod:
        for i in range(8): a = i*np.pi/4; c, q = np.cos(a), np.sin(a); g.tube([(.107*s*c, .107*s*q, -.6*s), (.167*s*c, .167*s*q, -.155*s)], .006*s, 'metal_dark', 4, caps=False, tint=BRONZE_)
        g.lathe([(.139*s, -.372*s), (.144*s, -.365*s), (.140*s, -.358*s)], 'brass', n, sharp=1)
BRONZE_ = (1.35, 1.1, .85)
@prop
def lamp_ginza(g, lod):
    """tall double lantern lamp: granite foot, fluted bronze shaft, two swan-neck arms"""
    n = 16 if not lod else 7; B = 'metal_dark'; T = BRONZE_
    g.rbox((-.24, -.24, -.1), (.24, .24, .20), 'granite_rough', .02, skip='z'); g.lathe([(.19, .20), (.20, .23), (.175, .27), (.15, .30), (.145, .62), (.155, .65), (.155, .69), (.12, .73), (.09, .86), (.082, .95)], B, n, sharp=30, tint=T)
    if lod: g.lathe([(.078, .95), (.052, 4.72)], B, n, tint=T)
    else:       # fluted shaft
        m = 12; pr = []
        for i in range(m): a = i*2*np.pi/m; pr += [(np.cos(a-.17), np.sin(a-.17)), (np.cos(a+.17), np.sin(a+.17)), (.90*np.cos(a+.26), .90*np.sin(a+.26))]
        pr = np.array(pr); z0, z1, r0, r1 = .95, 4.72, .080, .052; V = np.r_[np.c_[pr*r0, np.full(len(pr), z0)], np.c_[pr*r1, np.full(len(pr), z1)]]; k = len(pr); i = np.arange(k); j = (i+1) % k; g.add(B if 0 else 'solid', V, np.r_[np.c_[i, j, j+k], np.c_[i, j+k, i+k]], np.c_[np.tile(np.arange(k)/k*.45, 2), V[:, 2]], B, tint=T)
    for z in (1.02, 2.7, 4.55): g.lathe([(.074 if z < 2 else .064, z-.03), (.094 if z < 2 else .08, z-.012), (.094 if z < 2 else .08, z+.012), (.07 if z < 2 else .06, z+.03)], 'brass' if z != 1.02 else B, n, sharp=20, tint=T if z == 1.02 else ONE)
    g.lathe([(.052, 4.72), (.085, 4.76), (.095, 4.81), (.085, 4.86), (.05, 4.90), (.038, 5.02), (.06, 5.08), (.06, 5.13), (.03, 5.20), (.014, 5.42), (0, 5.52)], B, n, sharp=25, tint=T)
    for s in (-1, 1):
        t = np.linspace(0, 1, 15 if not lod else 7); q = np.c_[t*0, s*(.05+.60*np.sin(t*np.pi/2)**1.2*(1)), 4.42+.62*np.sin(t*np.pi*.62)]; q[:, 2] = 4.40+.72*np.sin(np.clip(t*1.18, 0, 1.0)*np.pi/2)-np.clip(t-.8, 0, 1)**2*1.6; g.tube(q, np.linspace(.026, .018, len(t)), B, 8 if not lod else 5, tint=T)
        e = q[-1]
        if not lod:
            a = np.linspace(.6*np.pi, 2.2*np.pi, 13); g.tube(np.c_[a*0, q[6, 1]+s*(.062+.095*np.cos(a)*(1-a/9)), q[6, 2]-.075+.095*np.sin(a)*(1-a/9)], np.linspace(.013, .008, 13), 'brass', 6)
        g.tube([e, e-(0, 0, .09)], .014, 'brass', 6, caps=False)
        with g(move(*(e-(0, 0, .08)))): lantern(g, 0, lod)
        g.light((0, e[1], e[2]-.46), WARM, 46., .14, 'lamp')
    if not lod:
        g.rbox((.135, -.05, .36), (.152, .05, .58), B, .004, tint=(1.1, .9, .7)); [g.bolt((.152, 0, z), (1, 0, 0), .006, .004, 'brass') for z in (.385, .555)]
    g.caps((0, 0, 0), (0, 0, 4.5), .2)
def pole_banner(name):
  def f(g, lod):
      for z in (2.40, 4.24): g.tube([(-.02, 0, z), (.74, 0, z)], .011, 'chrome', 6); g.lathe([(.068, z-.02), (.075, z-.012), (.075, z+.012), (.068, z+.02)], 'chrome', 10)
      n = 5; x = np.linspace(.11, .70, 2); zz = np.linspace(2.43, 4.23, n+1); w = .018*np.sin(np.linspace(0, 2.6*np.pi, n+1)); u0, v0, u1, v1 = item('race', name)['uv']
      for i in range(n):
          q = np.array([(x[0], w[i], zz[i]), (x[1], w[i]*1.4, zz[i]), (x[1], w[i+1]*1.4, zz[i+1]), (x[0], w[i+1], zz[i+1])]); a, b = v0+(v1-v0)*i/n, v0+(v1-v0)*(i+1)/n
          g.quad('sign', q, 'race', uv=[(u0, a), (u1, a), (u1, b), (u0, b)], nrm=(0, -1, 0)); g.quad('sign', q[[1, 0, 3, 2]]+(0, .008, 0), 'race', uv=[(u0, a), (u1, a), (u1, b), (u0, b)], nrm=(0, 1, 0))
  return f
for q in ('kurogane', 'hinode', 'kizami', 'suzuran', 'amatsu', 'kumonet', 'tsukishiro', 'mitsutsuji'): LIBF['banner_'+q] = pole_banner('flag_'+q)
@prop
def lamp_maru(g, lod):
    """slim avenue lamp: dark post, lit column with fins"""
    n = 14 if not lod else 7; g.lathe([(.16, -.1), (.16, .02), (.15, .03), (.075, .035), (.072, .05), (.055, 3.05), (.055, 3.1), (.082, 3.11), (.082, 3.15), (0, 3.15)], 'steel_paint', n, tint=DARK)
    g.lathe([(.062, 3.15), (.062, 4.05)], 'plastic', n, tint=(1., .78, .5), glow=22.); g.lathe([(0, 4.05), (.10, 4.05), (.10, 4.075), (.02, 4.10), (0, 4.10)], 'steel_paint', n, tint=DARK)
    if not lod:
        for i in range(4): a = np.pi/4+i*np.pi/2; g.rbox((-.004, -.004, 0), (.004, .004, .1), 'steel_paint', .001, tint=DARK) if 0 else g.tube([(.083*np.cos(a), .083*np.sin(a), 3.13), (.083*np.cos(a), .083*np.sin(a), 4.06)], .007, 'steel_paint', 5, caps=False, tint=DARK)
        for z in (3.35, 3.55, 3.75, 3.95): g.lathe([(.0635, z-.004), (.0835, z-.004), (.0835, z+.004), (.0635, z+.004)], 'steel_paint', 14, tint=DARK)
        g.rbox((.058, -.035, .45), (.069, .035, .75), 'steel_paint', .003, tint=DARK); [g.bolt((.13*np.cos(a), .13*np.sin(a), .03), r=.012, h=.014) for a in (.8, 2.4, 3.9, 5.5)]
    g.light((0, 0, 3.6), (1., .76, .48), 42., .12, 'lamp'); g.caps((0, 0, 0), (0, 0, 4), .09)
@prop
def lamp_road(g, lod):
    """10 m road light mast with one curved arm over the road"""
    n = 14 if not lod else 7; C = (.62, .64, .64); g.lathe([(.11, .02), (.108, 1.6), (.10, 1.66), (.085, 1.7), (.055, 9.1)], 'steel_paint', n, tint=C); a = np.linspace(0, np.pi/2*.93, 9 if not lod else 5); q = np.c_[1.0*(1-np.cos(a)), a*0, 9.1+.85*np.sin(a)]; q = np.vstack([q, q[-1]+(1.0, 0, .08)]); g.tube(q, np.linspace(.055, .032, len(q)), 'steel_paint', 9 if not lod else 5, tint=C); e = q[-1]
    g.rbox((e[0]-.12, -.15, e[2]-.05), (e[0]+.62, .15, e[2]+.055), 'steel_paint', .03, tint=(.55, .57, .58)); g.solidquad((e[0]-.02, .12, e[2]-.0505), (0, -.24, 0), (.58, 0, 0), 'plastic', tint=(1., .93, .82), glow=60.)
    if not lod:
        g.rbox((-.2, -.2, 0), (.2, .2, .025), 'galvanized', .004, skip='z'); [g.bolt((x, y, .025), r=.022, h=.03) for x in (-.15, .15) for y in (-.15, .15)]; g.rbox((-.05, -.118, .55), (.05, -.095, 1.0), 'steel_paint', .006, tint=C); [g.rbox((e[0]+.05+i*.09, -.13, e[2]+.055), (e[0]+.07+i*.09, .13, e[2]+.09), 'steel_paint', .004, tint=(.5, .52, .53), skip='z') for i in range(6)]
        g.face((.111, -.05, 1.75), (0, .1, 0), (0, 0, .15), 'prop', 'tag'); 
    g.light((e[0]+.25, 0, e[2]-.12), (1., .92, .8), 420., .2, 'lamp', (0.12, 0, -1), 150); g.caps((0, 0, 0), (0, 0, 9), .12)
def sighead(g, lit, lod):
    """horizontal three-lens signal, faces +x, centre at the origin; order seen from the front: green, amber, red"""
    g.rbox((-.10, -.62, -.21), (.03, .62, .21), 'steel_paint', .035, tint=(.60, .62, .60))
    for k, y in enumerate((-.40, 0, .40)):
        col = [(.03, .42, .30), (.95, .42, .02), (.62, .03, .03)][k]; on = lit == k
        with g(frame((.03, y, 0), (1, 0, 0), (0, 1, 0))):
            g.lathe([(.158, 0), (.15, .012), (.075, .03), (0, .036)], 'plastic', 18 if not lod else 8, sharp=60, tint=col if on else tuple(np.array(col)*.35), glow=9. if on else 0.)
            if not lod:     # short hood
                a = np.linspace(-.35, np.pi+.35, 13)-0; c, s = np.cos(a), np.sin(a); L = .05+.13*np.clip(np.sin(a), 0, 1); r = .172; V0 = np.c_[r*s*0+c*r, s*r, c*0]; V1 = np.c_[c*r, s*r, L]; V = np.r_[V0, V1]; m = len(a); i = np.arange(m-1); N = np.r_[np.c_[c, s, c*0], np.c_[c, s, c*0]]; F = np.r_[np.c_[i, i+1, i+1+m], np.c_[i, i+1+m, i+m]]
                g.add('solid', V, F, np.c_[np.tile(a*r, 2), V[:, 2]], 'steel_paint', nrm=N, tint=(.3, .31, .3)); g.add('solid', V*(.985, .985, 1), F[:, ::-1], np.c_[np.tile(a*r, 2), V[:, 2]], 'steel_paint', nrm=-N, tint=(.1, .1, .1))
def signal(lit, name='name_ginza4'):
    def f(g, lod):
        C = (.62, .64, .62); n = 12 if not lod else 6; g.lathe([(.095, 0), (.09, 6.2), (0, 6.25)], 'steel_paint', n, tint=C); z = 5.45; L = 4.3
        g.tube([(0, .05, z), (0, L, z+.22)], (.052, .034), 'steel_paint', n-3, tint=C); g.tube([(0, .05, z+.5), (0, L-1.2, z+.2)], .022, 'steel_paint', 6, tint=C)
        g.lathe([(.10, z-.12), (.115, z-.11), (.115, z+.11), (.10, z+.12)], 'steel_paint', n, tint=C); y = L-.35; zh = z+.20
        for d in (-.4, .4): g.rbox((-.05, y+d-.03, zh-.06), (.07, y+d+.03, zh+.05), 'galvanized', .006)
        with g(move(.17, y, zh+.0)): sighead(g, lit, lod)
        with g(move(.02, 0, 0)): plate(g, .10, 1.65, z-.12, 1.5, .36, 'road', name)
        if not lod:
            [g.rbox((.02, 1.65+d-.02, z-.05), (.11, 1.65+d+.02, z+.12), 'galvanized', .004) for d in (-.4, .4)]
            g.rbox((.09, -.17, 1.9), (.29, .17, 2.6), 'steel_paint', .015, tint=(.62, .63, .6)); g.tube([(.19, 0, 2.6), (.19, 0, 2.9), (.09, 0, 3.05)], .018, 'rubber', 6, caps=False); g.wire((.0, .1, z+.0), (0.05, y-.2, zh-.05), .10, .008); g.rbox((-.02, -.12, .75), (.10, -.085, 1.1), 'steel_paint', .004, tint=C); g.lathe([(.18, -.05), (.18, .01), (.097, .03)], 'concrete', 12); [g.face((.0915, -.04, zz), (0, .08, 0), (0, 0, .12), 'prop', 'tag') for zz in (1.45,)]
        if lit is not None: g.light((.5, y, zh), [(.1, 1, .6), (1., .55, .08), (1, .06, .04)][lit], 5., .15, 'signal')
        g.caps((0, 0, 0), (0, 0, 6), .11)
    return f
for q in ('ginza4', 'sukiyabashi', 'yurakucho', 'kyobashi', 'kajibashi', 'hibiya', 'chuo', 'harumi', 'nakadori', 'ginza1'): LIBF['signal_'+q] = signal(1, 'name_'+q)
LIBF['signal_dark'] = signal(None, 'name_chuo')
@prop
def signal_ped(g, lod):
    """pedestrian signal, switched off, with push button box"""
    C = (.62, .64, .62); g.lathe([(.06, 0), (.057, 3.3), (0, 3.33)], 'steel_paint', 12, tint=C); g.rbox((.09, -.17, 2.42), (.27, .17, 3.12), 'steel_paint', .02, tint=C)
    for k, z in enumerate((2.80, 2.45)): g.rbox((.27, -.135, z), (.276, .135, z+.29), 'plastic', .003, tint=(.05, .012, .01) if k == 0 else (.008, .04, .03)); g.face((.2765, -.125, z+.01), (0, .25, 0), (0, 0, .27), 'road', 'ped_red' if k == 0 else 'ped_green', tint=(.4, .4, .4)); g.ext([(-.16, 0), (.16, 0), (.16, .012), (-.16, .012)], (.27, 0, z+.292), (.40, 0, z+.292), 'steel_paint', tint=(.2, .2, .2))
    for z in (2.55, 2.98): g.rbox((.03, -.03, z-.03), (.10, .03, z+.03), 'galvanized', .004)
    g.rbox((.05, -.08, .95), (.16, .08, 1.25), 'plastic', .012, tint=YELLOW); g.face((.1605, -.07, 1.06), (0, .14, 0), (0, 0, .17), 'road', 'ped_button'); g.cyl((.16, 0, 1.01), (.18, 0, 1.01), .024, 'plastic', 10, tint=RED); g.lathe([(.14, -.04), (.14, .012), (.062, .03)], 'concrete', 12); g.caps((0, 0, 0), (0, 0, 3.3), .07)
def signpost(items, h=2.9):
    def f(g, lod):
        g.lathe([(.034, 0), (.034, h), (0, h+.012)], 'steel_paint', 10, tint=(.75, .77, .76)); g.lathe([(.10, -.03), (.10, .008), (.036, .02)], 'concrete', 10); z = h-.05
        for sh, nm, w, hh, rd in items:
            z -= hh; plate(g, .058, 0, z, w, hh, sh, nm, round_=rd); [g.rbox((-.04, -.05, z+hh*k-.014), (.046, .05, z+hh*k+.014), 'galvanized', .003) for k in (.25, .75)]; z -= .04
        g.caps((0, 0, 0), (0, 0, h), .05)
    return f
for nm, it in dict(a=[('no_parking', .6, .6, True), ('sub_time', .5, .18, False)], b=[('speed_40', .6, .6, True), ('one_way_left', .8, .27, False)], c=[('crossing', .6, .6, False)], d=[('no_entry', .6, .6, True), ('sub_race', .6, .3, False)], e=[('no_vehicles', .6, .6, True), ('sub_race', .6, .3, False)], f=[('stop', .8, .7, 'tri')], g=[('only_left', .6, .6, True), ('no_stopping', .6, .6, True)], h=[('plate_shelter', .6, .9, False)], i=[('taxi', .5, .9, False)], j=[('metro_exit', .6, .6, False), ('block_ginza', .22, .9, False)]).items(): LIBF['sign_'+nm] = signpost([('road', *q) for q in it])
def direction(nm, w, hh):
  def f(g, lod):
      """large blue direction board on an arm over the road"""
      C = (.62, .64, .62); g.lathe([(.12, 0), (.105, 6.7), (0, 6.75)], 'steel_paint', 14, tint=C); 
      for z in (5.35, 6.35): g.tube([(0, .05, z), (0, 4.4, z)], .045, 'steel_paint', 9, tint=C)
      plate(g, .12, 3.0, 5.85-hh/2, w, hh, 'road', nm, t=.03)
      for y in (2.1, 3.0, 3.9): g.rbox((.045, y-.03, 5.9-hh/2), (.09, y+.03, 5.8+hh/2), 'galvanized', .004)
      for z in (5.35, 6.35): g.lathe([(.125, z-.1), (.135, z-.09), (.135, z+.09), (.125, z+.1)], 'steel_paint', 12, tint=C)
      g.rbox((-.24, -.24, 0), (.24, .24, .03), 'galvanized', .004, skip='z'); [g.bolt((x, y, .03), r=.024, h=.035) for x in (-.18, .18) for y in (-.18, .18)]; g.caps((0, 0, 0), (0, 0, 6.6), .13)
  return f
for nm, w, h in (('dir_chuo', 2.9, 2.2), ('dir_harumi', 2.9, 2.2), ('dir_hibiya', 2.9, 2.2), ('dir_kajibashi', 2.9, 2.2), ('dir_wide', 3.6, 1.06), ('dir_expressway', 2.8, 1.2)): LIBF['sign_'+nm] = direction(nm, w, h)
@prop
def bollard(g, lod): g.lathe([(.075, -.05), (.075, .02), (.058, .035), (.055, .70), (.066, .71), (.066, .745), (.055, .755), (.05, .80), (.03, .835), (0, .845)], 'metal_dark', 14, sharp=30, tint=BRONZE_); g.lathe([(.0565, .56), (.0575, .562), (.0575, .60), (.0565, .602)], 'brass', 14); g.caps((0, 0, 0), (0, 0, .8), .06)
@prop
def rail_pipe(g, lod):
    """pavement guard rail, 3 m: turned posts, two pipes and a bronze ornament"""
    T = BRONZE_
    for y in (-1.46, 1.46):
      with g(move(0, y)): g.lathe([(.06, -.05), (.06, .03), (.038, .05), (.036, .76), (.048, .78), (.048, .81), (.036, .83), (.02, .87), (0, .88)], 'metal_dark', 12, tint=T)
    for z in (.30, .68): g.tube([(0, -1.46, z), (0, 1.46, z)], .021, 'metal_dark', 8, caps=False, tint=T)
    for y in np.linspace(-1.1, 1.1, 7): g.tube([(0, y, .30), (0, y, .68)], .009, 'metal_dark', 5, caps=False, tint=T)
    with g(frame((.0, 0, .49), (1, 0, 0))): g.lathe([(0, -.012), (.10, -.012), (.10, .012), (0, .012)], 'brass', 16)
    g.coll((-.05, -1.5, 0), (.05, 1.5, .88))
@prop
def rail_chain(g, lod):
    """two bollards with a chain, 2 m"""
    for y in (-1, 1): 
        with g(move(0, y)): bollard(g, lod)
    g.solid.clear(); t = np.linspace(0, 1, 23); y = -.95+1.9*t; z = .66-.26*4*t*(1-t)
    for i in range(22):
        c = np.array([0, (y[i]+y[i+1])/2, (z[i]+z[i+1])/2]); d = unit((0, y[i+1]-y[i], z[i+1]-z[i])); w = np.array([1, 0, 0]) if i % 2 else np.cross(d, (1, 0, 0)); a = np.arange(7)*2*np.pi/6; g.tube(c+np.outer(np.cos(a)*.058, d)+np.outer(np.sin(a)*.026, w), .0075, 'metal_dark', 4, caps=False, tint=BRONZE_)
    g.coll((-.05, -1.05, 0), (.05, 1.05, .8))
def flowers(g, lo, hi, z, n, rs, cols, kind='hedge'):
    """leaf cards with small flower heads"""
    S = [(sh, k) for sh, v in sheets().items() for k in v['items'] if k.startswith(kind)] or [('leaves', kind)]
    for i in range(n):
        p = np.array([rs.uniform(lo[0], hi[0]), rs.uniform(lo[1], hi[1]), z+rs.uniform(.0, .07)]); a = rs.uniform(0, np.pi); u = np.array([np.cos(a), np.sin(a), 0])*rs.uniform(.16, .26); w = np.array([-np.sin(a)*.25, np.cos(a)*.25, 1])*rs.uniform(.14, .22); sh, k = S[rs.integers(len(S))]; m = unit((rs.normal(0, .4), rs.normal(0, .4), 1)); g.face(p-u/2-(0, 0, .05), u, w, sh, k, bucket='leaf', tint=tuple(np.array((.9, 1., .85))*rs.uniform(.6, 1.1)))
    for i in range(int(n*1.1)):
        p = np.array([rs.uniform(lo[0], hi[0]), rs.uniform(lo[1], hi[1]), z+rs.uniform(.10, .20)]); c = cols[rs.integers(len(cols))]
        with g(place(p, rs.uniform(0, 6))):
            with g(rot('x', rs.normal(0, .5))): g.lathe([(.036, .006), (.02, .014), (0, .008)], 'fabric', 5, sharp=80, tint=c); g.lathe([(.011, .0145), (0, .018)], 'fabric', 4, tint=YELLOW)
@prop
def planter(g, lod):
    """granite trough with winter flowers"""
    rs = np.random.default_rng(3); L, W = .62, .26
    for s in (-1, 1): g.rbox((s*W-.045, -L, 0), (s*W+.045, L, .46), 'granite_rough', .012, skip='z'); g.rbox((-W+.045, s*(L-.06)-.045, 0), (W-.045, s*(L-.06)+.045, .455), 'granite_rough', .012, skip='zxX')
    g.solidquad((-W, -L, .40), (2*W, 0, 0), (0, 2*L, 0), 'concrete', tint=(.13, .10, .07)); flowers(g, (-W+.09, -L+.13), (W-.09, L-.13), .41, 46 if not lod else 14, rs, [(.75, .06, .10), (.9, .8, .85), (.55, .1, .5), (.9, .55, .08)]); g.coll((-.31, -.62, 0), (.31, .62, .5))
@prop
def hedge(g, lod):
    """clipped azalea hedge in a granite edge, 2 m"""
    rs = np.random.default_rng(8)
    for s in (-1, 1): g.rbox((s*.38-.05, -1, -.05), (s*.38+.05, 1, .16), 'kerb_granite', .012, skip='z')
    g.rbox((-.31, -.99, .10), (.31, .99, .62), 'bark', .06, skip='z', tint=(.10, .13, .07)); S = [(sh, k) for sh, v in sheets().items() for k in v['items'] if k.startswith('hedge')] or [('leaves', 'hedge')]
    for i in range(300 if not lod else 80):
        f = rs.integers(4); y = rs.uniform(-.98, .98); w = rs.uniform(.22, .34)*(1.5 if lod else 1)
        if f < 2: p = np.array([rs.uniform(-.32, .32), y, .635+rs.uniform(-.02, .03)]); n = unit((rs.normal(0, .35), rs.normal(0, .35), 1))
        else: s = 1 if f == 2 else -1; p = np.array([s*(.325+rs.uniform(-.01, .02)), y, rs.uniform(.2, .6)]); n = unit((s, rs.normal(0, .35), .35+rs.normal(0, .25)))
        a = rs.uniform(0, 6.28); M = frame(p, n); u = (M[:3, 0]*np.cos(a)+M[:3, 1]*np.sin(a))*w; v = np.cross(n, u); sh, k = S[rs.integers(len(S))]; g.face(p-u/2-v/2, u, v, sh, k, bucket='leaf', tint=tuple(np.array((1, 1, 1))*rs.uniform(.55, 1.1)))
    g.coll((-.43, -1, 0), (.43, 1, .65))
@prop
def bench_granite(g, lod): g.rbox((-.23, -.9, .33), (.23, .9, .45), 'granite_rough', .015); [g.rbox((-.19, y-.09, -.02), (.19, y+.09, .33), 'granite_rough', .01, skip='zZ') for y in (-.62, .62)]; g.coll((-.23, -.9, 0), (.23, .9, .45))
@prop
def bench_iron(g, lod):
    """cast iron sides, wooden slats"""
    for y in (-.72, .72):
        g.tube([(.24, y, 0), (.22, y, .2), (.2, y, .42), (-.18, y, .40), (-.24, y, .2), (-.27, y, 0)], .02, 'metal_dark', 7); g.tube([(-.18, y, .40), (-.26, y, .62), (-.33, y, .86)], .018, 'metal_dark', 7); g.tube([(.2, y, .42), (.24, y, .56), (.2, y, .64), (-.1, y, .64), (-.25, y, .60)], .015, 'metal_dark', 6); [g.rbox((x-.05, y-.045, 0), (x+.05, y+.045, .012), 'metal_dark', .003) for x in (.24, -.27)]
    for i in range(6): x = .20-i*.075; g.rbox((x-.03, -.8, .43), (x+.03, .8, .458), 'wood', .006, tint=(.75, .6, .45))
    for i in range(4):
        t = .15+i*.24; p = np.array((-.18, 0, .43))*(1-t)+np.array((-.33, 0, .88))*t
        with g(move(p[0]+.02, 0, p[2])@rot('y', -.33)): g.rbox((-.012, -.8, -.035), (.012, .8, .035), 'wood', .005, tint=(.75, .6, .45))
    g.coll((-.35, -.8, 0), (.26, .8, .88))
@prop
def phone_booth(g, lod):
    w = .45; T = (.5, .53, .55)
    for x in (-w, w):
        for y in (-w, w): g.rbox((x-.025, y-.025, 0), (x+.025, y+.025, 2.2), 'steel_paint', .006, tint=T)
    g.rbox((-.52, -.52, 2.18), (.52, .52, 2.36), 'steel_paint', .02, tint=T); g.solidquad((-.42, .42, 2.178), (0, -.84, 0), (.84, 0, 0), 'plastic', tint=(.9, .96, 1.), glow=9.); g.rbox((-.5, -.5, 0), (.5, .5, .05), 'concrete', .01, skip='z')
    for a in range(4):
        with g(rot('z', a*np.pi/2)):
            for z in (.12, .95, 2.12): g.rbox((w-.012, -w, z), (w+.012, w, z+.045), 'steel_paint', .004, tint=T)
            if a in (1, 2, 3): g.rbox((w-.006, -w+.02, .17), (w+.006, w-.02, .9), 'steel_paint', .002, tint=(.62, .66, .68))
    for s, n in ((1, '入'), ): pass
    g.face((.528, -.40, 2.2), (0, .8, 0), (0, 0, .14), 'prop', 'phone', glow=4.); g.rbox((-.40, -.17, .95), (-.18, .17, 1.45), 'plastic', .03, tint=(.10, .33, .19)); g.rbox((-.42, -.3, .86), (-.12, .3, .89), 'chrome', .006); g.tube([(-.16, .13, 1.4), (-.13, .15, 1.36), (-.13, .15, 1.16), (-.16, .13, 1.12)], .02, 'plastic', 7, tint=BLACK); g.rbox((-.18, -.07, 1.08), (-.172, .05, 1.24), 'chrome', .003); g.light((0, 0, 2.05), COOL, 9., .2, 'led'); g.coll((-.5, -.5, 0), (.5, .5, 2.3))
@prop
def post_box(g, lod):
    """red letter box of own shape: rounded body on a foot, two slots"""
    g.rbox((-.14, -.16, 0), (.14, .16, .42), 'steel_paint', .02, tint=(.25, .02, .02)); g.rbox((-.24, -.27, .42), (.24, .27, 1.34), 'steel_paint', .05, tint=RED); g.ext([(-.27, 0), (.27, 0), (.24, .05), (.1, .085), (-.1, .085), (-.24, .05)], (-.26, 0, 1.33), (.28, 0, 1.33), 'steel_paint', tint=RED)
    for y in (-.125, .125): g.rbox((.238, y-.095, 1.13), (.25, y+.095, 1.2), 'chrome', .004); g.rbox((.249, y-.08, 1.15), (.252, y+.08, 1.18), 'steel_paint', .0005, tint=BLACK)
    g.face((.2415, -.17, .62), (0, .34, 0), (0, 0, .36), 'prop', 'post'); g.coll((-.24, -.27, 0), (.24, .27, 1.4))
def vending(k, T):
    def f(g, lod):
        g.rbox((-.36, -.5, .06), (.36, .5, 1.83), 'steel_paint', .018, tint=T); [g.rbox((x-.05, y-.05, 0), (x+.05, y+.05, .07), 'metal_dark', .004) for x in (-.28, .28) for y in (-.42, .42)]
        g.face((.3615, -.47, .10), (0, .94, 0), (0, 0, 1.70), 'prop', k, glow=0.); g.face((.363, -.45, .92), (0, .90, 0), (0, 0, .84), 'prop', k+'_lit', glow=5.5)
        g.rbox((.355, -.47, .885), (.385, .47, .915), 'steel_paint', .006, tint=T); g.rbox((.355, -.47, 1.765), (.395, .47, 1.80), 'steel_paint', .006, tint=T); [g.rbox((.355, y-.012, .89), (.385, y+.012, 1.79), 'steel_paint', .004, tint=T) for y in (-.462, .462)]
        g.rbox((.361, -.30, .20), (.374, .12, .42), 'plastic', .006, tint=BLACK); g.rbox((.372, -.27, .24), (.378, .09, .40), 'plastic', .003, tint=(.12, .12, .12)); g.rbox((.361, .2, .50), (.376, .40, .80), 'chrome', .006); g.light((.55, 0, 1.3), COOL, 13., .4, 'led'); g.coll((-.36, -.5, 0), (.39, .5, 1.83))
    return f
LIBF['vending_a'] = vending('vend_a', (.80, .80, .79)); LIBF['vending_b'] = vending('vend_b', RED); LIBF['vending_c'] = vending('vend_c', BLUE)
def bicycle(g, col, lod=0, basket=True):
    """town bicycle, front wheel towards +x, standing upright"""
    R = .33; n = 18; F = 'steel_paint'
    for x in (-.52, .55):
        with g(move(x, 0, R)):
            a = np.linspace(0, 2*np.pi, n+1); g.tube(np.c_[np.cos(a)*R*.965, a*0, np.sin(a)*R*.965], .017, 'rubber', 5, caps=False); g.tube(np.c_[np.cos(a)*R*.90, a*0, np.sin(a)*R*.90], .010, 'chrome', 4, caps=False)
            for i in range(10): b = i*np.pi/5+.2; g.tube([(.02*np.cos(b+1), .02*(-1)**i, .02*np.sin(b+1)), (R*.9*np.cos(b), 0, R*.9*np.sin(b))], .0014, 'chrome', 3, caps=False)
            g.cyl((0, -.05, 0), (0, .05, 0), .018, 'chrome', 7); a = np.linspace(.3, 2.6, 8); g.tube(np.c_[np.cos(a)*(R+.03), a*0, np.sin(a)*(R+.03)], .014, 'chrome', 4)
    bb = (-.09, 0, .27); st = (-.22, 0, .74); hd = (.36, 0, .80); h2 = (.40, 0, .66); T = lambda p, q, r=.015: g.tube([p, q], r, F, 7, caps=False, tint=col)
    T(bb, (-.255, 0, .84), .015); T(bb, h2, .02); T((-.16, 0, .52), hd, .014); T(hd, h2, .02)
    for s in (-1, 1): T((bb[0], s*.03, .27), (-.52, s*.05, .33), .009); T((-.21, s*.02, .70), (-.52, s*.05, .33), .008); g.tube([(.41, s*.01, .64), (.45, s*.045, .60), (.55, s*.045, .33)], .010, F, 6, tint=col)
    g.tube([(.355, 0, .80), (.33, 0, .98)], .012, 'chrome', 6); g.tube([(.18, -.28, .97), (.28, -.24, 1.0), (.34, -.06, .98), (.34, .06, .98), (.28, .24, 1.0), (.18, .28, .97)], .010, 'chrome', 6); [g.cyl((.10, s*.30, .955), (.22, s*.27, .985), .015, 'rubber', 7) for s in (-1, 1)]
    g.rbox((-.38, -.07, .85), (-.16, .07, .91), 'rubber', .028); g.cyl((-.09, -.05, .27), (-.09, .05, .27), .022, 'chrome', 8)
    with g(frame((-.09, .055, .27), (0, 1, 0))): g.lathe([(.085, 0), (.085, .004), (0, .004)], 'chrome', 12); g.lathe([(0, 0), (.085, 0)], 'chrome', 12)
    for s, q in ((1, .8), (-1, .8+np.pi)): e = np.array((-.09+.17*np.cos(q), s*.07, .27+.17*np.sin(q))); g.tube([(-.09, s*.07, .27), e], .009, 'chrome', 5); g.rbox(e+(-.045, s*.05-.035, -.01), e+(.045, s*.05+.035, .012), 'rubber', .004)
    g.ext([(-.5, .32), (-.1, .22), (-.1, .30), (-.5, .37)], (0, .066, 0), (0, .058, 0), 'plastic', up=(0, 0, 1), tint=BLACK) if 0 else None
    if basket:
        x0, x1, y1, z0, z1 = .46, .74, .17, .70, .94; 
        for z in np.linspace(z0, z1, 4): e = .03*(1-(z-z0)/(z1-z0)); g.tube([(x0, -y1+e, z), (x1-e, -y1+e, z), (x1-e, y1-e, z), (x0, y1-e, z), (x0, -y1+e, z)], .004 if z < z1 else .007, 'chrome', 4, caps=False)
        for y in np.linspace(-y1, y1, 6): g.tube([(x0, y*.85, z0), (x1-.03, y*.85, z0), (x1, y, z1)], .003, 'chrome', 3, caps=False)
        for x in np.linspace(x0, x1-.03, 4): [g.tube([(x, s*(y1-.03), z0), (x, s*y1, z1)], .003, 'chrome', 3, caps=False) for s in (-1, 1)]
    with g(frame((.77 if basket else .5, 0, .62), (1, 0, -.1))): g.lathe([(0, -.05), (.03, -.04), (.036, .0), (.03, .01), (0, .012)], 'plastic', 8, tint=(.6, .6, .6))
def bikes(cols, basket=True):
    def f(g, lod):
        for i, c in enumerate(cols):
            y = (i-(len(cols)-1)/2)*.62
            for u in (-.07, .07): a = np.linspace(0, np.pi, 6); g.tube(np.vstack([[(.35, y+u, 0)], np.c_[.55+.2*np.cos(np.pi-a), a*0+y+u, .28+.14*np.sin(a)], [(.75, y+u, 0)]]), .012, 'galvanized', 5, caps=False)
            if c is not None:
                with g(move(0, y, .0)@rot('x', .05*(-1)**i)): bicycle(g, c, lod, basket)
        for x in (.35, .75): g.rbox((x-.03, -len(cols)*.31-.05, 0), (x+.03, len(cols)*.31+.05, .012), 'galvanized', .003)
        g.coll((-.9, -len(cols)*.31, 0), (.9, len(cols)*.31, 1.))
    return f
LIBF['bikes_a'] = bikes([DARK, (.5, .52, .55)]); LIBF['bikes_b'] = bikes([RED, None, NAVY], False)
@prop
def dist_box(g, lod):
    """power distribution box on the pavement (ground transformer of undergrounded lines)"""
    C = (.50, .47, .40); g.rbox((-.24, -.57, 0), (.24, .57, .10), 'concrete', .01, skip='z'); g.rbox((-.22, -.55, .10), (.22, .55, 1.38), 'steel_paint', .012, tint=C); g.rbox((-.25, -.58, 1.38), (.25, .58, 1.45), 'steel_paint', .015, tint=C)
    for s in (-1, 1):
        g.rbox((.217, min(s*.01, s*.52), .15), (.232, max(s*.01, s*.52), 1.34), 'steel_paint', .004, tint=C); g.rbox((.23, s*.07-.015, .70), (.25, s*.07+.015, .86), 'metal_dark', .004)
        for i in range(6): g.rbox((.231, min(s*.12, s*.44), .22+i*.035), (.238, max(s*.12, s*.44), .24+i*.035), 'steel_paint', .002, tint=(.4, .38, .33))
    g.face((.2325, .16, 1.02), (0, .26, 0), (0, 0, .20), 'prop', 'dist'); g.coll((-.24, -.57, 0), (.24, .57, 1.45))
@prop
def hydrant(g, lod):
    """red hydrant disc on a post with a lamp, and a standpipe cabinet"""
    g.lathe([(.032, 0), (.032, 2.75), (0, 2.76)], 'steel_paint', 9, tint=RED); 
    with g(frame((.045, 0, 2.35), (1, 0, 0), (0, 1, 0))): g.lathe([(.29, -.012), (.29, .0), (0, .0)], 'steel_paint', 24, tint=RED); g.lathe([(0, -.012), (.29, -.012)], 'steel_paint', 24, tint=(.5, .5, .5))
    a = np.arange(24)*2*np.pi/24; g.shape((.046, -.285, 2.065), (0, .57, 0), (0, 0, .57), 'road', 'plate_hydrant', np.c_[.5+.497*np.cos(a), .5+.497*np.sin(a)]); g.lathe([(.05, 2.76), (.055, 2.78), (.05, 2.84), (0, 2.87)], 'plastic', 10, tint=(1., .06, .03), glow=6.); g.rbox((-.12, -.2, 0), (.12, .2, .78), 'steel_paint', .015, tint=RED); g.rbox((.119, -.17, .06), (.126, .17, .72), 'steel_paint', .003, tint=(.5, .03, .025)); g.rbox((.125, .11, .36), (.14, .14, .46), 'chrome', .003); g.light((.0, 0, 2.95), (1, .08, .04), 1.2, .05, 'signal'); g.caps((0, 0, 0), (0, 0, 2.7), .05)
@prop
def bin_pair(g, lod):
    for k, y in enumerate((-.24, .24)):
        g.rbox((-.2, y-.22, .05), (.2, y+.22, .86), 'steel_paint', .02, tint=(.33, .34, .35)); g.rbox((-.21, y-.23, .86), (.21, y+.23, .94), 'steel_paint', .02, tint=DARK)
        with g(frame((.2, y, .72), (1, 0, 0))): g.lathe([(.085, 0), (.085, .012), (.07, .012), (.07, .001), (0, .001)], 'plastic', 16, tint=BLACK if k else (.05, .16, .35))
        g.face((.2008, y-.12, .40), (0, .24, 0), (0, 0, .16), 'prop', 'bin_%d' % k)
    g.coll((-.21, -.47, 0), (.21, .47, .94))
def cover(r, sq=False, nm=''):
    def f(g, lod):
        S = 'road'
        if sq: g.rbox((-r, -r*.7, -.01), (r, r*.7, .006), 'grate', .003, skip='z')
        else: g.lathe([(r+.05, -.01), (r+.05, .004), (r+.008, .005), (r+.004, .001), (r, .005), (0, .005)], 'metal_dark', 24); a = np.arange(24)*2*np.pi/24; g.shape((-r, -r, .0065), (2*r, 0, 0), (0, 2*r, 0), 'road', nm, np.c_[.5+.49*np.cos(a), .5+.49*np.sin(a)])
    return f
@prop
def vent(g, lod):
    """ventilation shaft of the subway, louvred box, 1.2 m high"""
    g.rbox((-.55, -.95, 0), (.55, .95, .18), 'granite_rough', .012, skip='z'); g.rbox((-.5, -.9, .18), (.5, .9, 1.22), 'louver', .01, skip='z'); g.rbox((-.56, -.96, 1.22), (.56, .96, 1.30), 'metal_panel', .015); [g.rbox((x*.5-.03, y*.9-.03, .18), (x*.5+.03, y*.9+.03, 1.22), 'metal_dark', .006) for x in (-1, 1) for y in (-1, 1)]; g.coll((-.55, -.95, 0), (.55, .95, 1.3))
@prop
def cone(g, lod): g.rbox((-.19, -.19, 0), (.19, .19, .035), 'rubber', .012, tint=(1.6, 1.6, 1.6), skip='z'); g.lathe([(.145, .034), (.135, .05), (.028, .69), (.022, .70), (.022, .66)], 'plastic', 14, tint=ORANGE); g.lathe([(.1115, .20), (.0895, .33)], 'plastic', 14, tint=(.95, .95, .95)); g.lathe([(.0745, .42), (.0555, .53)], 'plastic', 14, tint=(.95, .95, .95)); g.caps((0, 0, 0), (0, 0, .6), .12)
@prop
def cone_bar(g, lod):
    """two cones with a yellow and black bar"""
    for y in (-1, 1):
        with g(move(0, y)): cone(g, lod)
    g.solid.clear()
    for i in range(10): g.cyl((0, -1+i*.2, .60), (0, -.8+i*.2, .60), .017, 'plastic', 7, caps=i in (0, 9), tint=YELLOW if i % 2 else BLACK)
    for y in (-1, 1): g.lathe([(0, 0)], 'plastic', 6) if 0 else None; g.tube([(.05*np.cos(a), y+.05*np.sin(a), .60) for a in np.linspace(0, 6.28, 9)], .012, 'plastic', 5, caps=False, tint=BLACK)
    g.coll((-.15, -1.1, 0), (.15, 1.1, .7))
@prop
def fold_sign(g, lod):
    """A-board: detour / closed street notice"""
    for s in (1, -1):
        with g(move(s*.20, 0, .02)@rot('y', -s*.22)@(rot('z', 0) if s > 0 else rot('z', np.pi))):
            g.rbox((-.012, -.30, 0), (.012, .30, .95), 'steel_paint', .004, tint=WHITE); g.face((.0125, -.28, .10), (0, .56, 0), (0, 0, .83), 'shop', 'plate_closed_race')
    g.coll((-.25, -.3, 0), (.25, .3, .95))
def crate(g, c, w=.36, d=.52, h=.29):
    g.rbox((-w/2, -d/2, 0), (w/2, d/2, .012), 'plastic', .003, tint=c)
    for s in (-1, 1):
        for z, e in ((.0, .05), (.11, .03), (.19, .03), (h-.045, .045)): g.rbox((min(s*w/2, s*(w/2-.014)), -d/2, z), (max(s*w/2, s*(w/2-.014)), d/2, z+e), 'plastic', .003, tint=c); g.rbox((-w/2, min(s*d/2, s*(d/2-.014)), z), (w/2, max(s*d/2, s*(d/2-.014)), z+e), 'plastic', .003, tint=c)
        for y in (-d/2+.02, 0, d/2-.02): g.rbox((min(s*w/2, s*(w/2-.012)), y-.018, .02), (max(s*w/2, s*(w/2-.012)), y+.018, h-.02), 'plastic', .002, tint=c, skip='zZ')
@prop
def crates(g, lod):
    for i, (x, y, z, a, c) in enumerate([(0, 0, 0, .05, YELLOW), (0, .01, .29, -.03, YELLOW), (0, .0, .58, .08, (.05, .2, .5)), (.02, .62, 0, .12, (.05, .2, .5)), (.02, .62, .29, .0, YELLOW)]):
        with g(place((x, y, z), a)): crate(g, c)
    g.coll((-.2, -.28, 0), (.24, .9, .87))
@prop
def umbrella_stand(g, lod):
    for z in (.10, .42): g.tube([(-.13, -.3, z), (.13, -.3, z), (.13, .3, z), (-.13, .3, z), (-.13, -.3, z)], .009, 'chrome', 6, caps=False); [g.tube([(-.13, y, z), (.13, y, z)], .005, 'chrome', 4, caps=False) for y in (-.1, .1)]
    [g.tube([(x, y, 0), (x, y, .44)], .010, 'chrome', 6) for x in (-.13, .13) for y in (-.3, .3)]; g.rbox((-.14, -.31, .01), (.14, .31, .03), 'metal_dark', .004)
    for i, (x, y, c) in enumerate([(.03, -.2, (.5, .55, .6)), (-.05, .02, BLACK), (.04, .2, (.6, .65, .7)), (-.04, .24, NAVY)]):
        with g(move(x, y, .04)@rot('x', .1*(-1)**i)@rot('y', .06*(i-1.5))): g.lathe([(.004, 0), (.006, .08), (.026, .16), (.034, .55), (.022, .60), (.007, .62), (.007, .72)], 'plastic', 9, tint=c); a = np.linspace(0, np.pi, 6); g.tube(np.vstack([[(0, 0, .70)], np.c_[.03-.03*np.cos(a), a*0, .79+.03*np.sin(a)], [(.06, 0, .76)]]), .008, 'plastic', 6, tint=(.8, .8, .8) if i % 2 else (.1, .06, .03))
    g.coll((-.15, -.32, 0), (.15, .32, .8))
def litter(kind, n, seed, L=2.4):
    def f(g, lod):
        rs = np.random.default_rng(seed); S = [(sh, k) for sh, v in sheets().items() for k in v['items'] if k.startswith('litter')] or [('leaves', 'litter')]; S2 = [q for q in S if kind in q[1]] or S; k0 = 9 if kind == 'ginkgo' else 7
        for i in range(k0):     # flat cards that carry many leaves, hugging the kerb (x = -.0)
            w = rs.uniform(.45, .75); p = np.array([rs.exponential(.22)-.05, rs.uniform(-L/2, L/2), .007+i*.0025]); a = rs.uniform(0, 6.28); u = np.array([np.cos(a), np.sin(a), 0])*w; v = np.array([-np.sin(a), np.cos(a), 0])*w; sh, k = S2[rs.integers(len(S2))]; g.face(p-u/2-v/2, u, v, sh, k, bucket='leaf', tint=tuple(np.ones(3)*rs.uniform(.7, 1.05)))
        for i in range(n):      # a few curled ones that stand up
            w = rs.uniform(.05, .08); p = np.array([rs.exponential(.25), rs.uniform(-L/2, L/2), .015]); a = rs.uniform(0, 6.28); b = rs.uniform(.1, .6); u = np.array([np.cos(a), np.sin(a), 0])*w; v = np.array([-np.sin(a)*np.cos(b), np.cos(a)*np.cos(b), np.sin(b)])*w; c = (.72, .5, .06) if kind == 'ginkgo' else (.33, .15, .05); c = tuple(np.array(c)*rs.uniform(.6, 1.1)); q = np.array([p-u/2, p+u/2+v*.2, p+v, p-u*.4+v*.7]); g.quad('solid', q, 'fabric', tint=c); g.quad('solid', q[::-1]-(0, 0, .0012), 'fabric', tint=c)
    return f
LIBF['litter_ginkgo'] = litter('ginkgo', 40, 1); LIBF['litter_ginkgo2'] = litter('ginkgo', 26, 2); LIBF['litter_brown'] = litter('mixed', 36, 3)
def scatter(kind, seed, n=26, cards=5, R=1.5):
    def f(g, lod):
        """thin spread of leaves under a tree, all round"""
        rs = np.random.default_rng(seed); S = [(sh, k) for sh, v in sheets().items() for k in v['items'] if k.startswith('litter') and kind in k] or [('leaves', 'litter')]
        S = [q for q in S if q[1].endswith('_b')] or S
        for i in range(cards): w = rs.uniform(.55, .85); r = R*np.sqrt(rs.uniform(.05, 1)); a = i*2.4+rs.uniform(-.4, .4); p = np.array([r*np.cos(a), r*np.sin(a), .0070+i*.0014]); a = rs.uniform(0, 6.28); u = np.array([np.cos(a), np.sin(a), 0])*w; v = np.array([-np.sin(a), np.cos(a), 0])*w; sh, k = S[rs.integers(len(S))]; g.face(p-u/2-v/2, u, v, sh, k, bucket='leaf', tint=tuple(np.ones(3)*rs.uniform(.6, 1.0)))
        for i in range(n):
            w = rs.uniform(.05, .08); r = R*1.25*np.sqrt(rs.uniform(0, 1)); a = rs.uniform(0, 6.28); p = np.array([r*np.cos(a), r*np.sin(a), .012]); a = rs.uniform(0, 6.28); b = rs.uniform(.08, .45); u = np.array([np.cos(a), np.sin(a), 0])*w; v = np.array([-np.sin(a)*np.cos(b), np.cos(a)*np.cos(b), np.sin(b)])*w; c = (.72, .5, .06) if kind == 'ginkgo' else [(.33, .15, .05), (.55, .28, .06), (.42, .20, .05)][rs.integers(3)]; c = tuple(np.array(c)*rs.uniform(.6, 1.1)); q = np.array([p-u/2, p+u/2+v*.2, p+v, p-u*.4+v*.7]); g.quad('solid', q, 'fabric', tint=c); g.quad('solid', q[::-1]-(0, 0, .0012), 'fabric', tint=c)
    return f
LIBF['leaves_ginkgo'] = scatter('ginkgo', 11, 34, 7); LIBF['leaves_brown_a'] = scatter('mixed', 12, 24, 4); LIBF['leaves_brown_b'] = scatter('mixed', 13, 16, 3)
@prop
def bus_shelter(g, lod):
    """glass roofed shelter 3.6 m with bench, lit poster case and time table"""
    C = DARK
    for y in (-1.7, 1.7): g.rbox((-.62, y-.045, 0), (-.53, y+.045, 2.45), 'steel_paint', .008, tint=C); g.ext([(-.05, 0), (.05, 0), (.03, .10), (-.03, .10)], (-.6, y, 2.42), (.75, y, 2.55), 'steel_paint', tint=C)
    g.rbox((-.7, -1.85, 2.52), (.8, 1.85, 2.56), 'glass_dark', .005, tint=(1.5, 1.6, 1.7)); g.rbox((.76, -1.86, 2.48), (.82, 1.86, 2.58), 'steel_paint', .008, tint=C); g.rbox((-.05, -1.6, 2.44), (.05, 1.6, 2.50), 'steel_paint', .008, tint=C); g.solidquad((-.035, 1.55, 2.438), (0, -3.1, 0), (.07, 0, 0), 'plastic', tint=(1, .95, .88), glow=14.)
    for y0, y1 in ((-1.65, -.55), (-.53, .57)): 
        for z in (.35, 2.2): g.tube([(-.575, y0, z), (-.575, y1, z)], .014, 'chrome', 6, caps=False)
        g.face((-.58, y0, .36), (0, y1-y0, 0), (0, 0, 1.83), 'prop', 'glasspane', bucket='sign') if 0 else None
    g.rbox((-.66, .6, .30), (-.50, 1.65, 2.25), 'steel_paint', .012, tint=C); g.face((-.498, .66, .38), (0, .93, 0), (0, 0, 1.78), 'ads', 'race_poster', glow=3.2)
    g.rbox((-.50, -1.5, .42), (-.18, .45, .46), 'wood', .008, tint=(.8, .65, .5)); [g.rbox((-.42, y-.03, 0), (-.26, y+.03, .42), 'steel_paint', .006, tint=C) for y in (-1.2, .15)]; g.light((0, 0, 2.38), (1, .95, .88), 34., .5, 'led'); g.coll((-.68, -1.75, 0), (-.18, 1.75, 2.4))
@prop
def subway(g, lod):
    """stairs down to the underground: granite walls, glass roof on steel frames, lit board; the opening is a deep dark stair"""
    L, W = 5.6, 2.3; C = (.40, .42, .43)      # opening at +y, stairs go down towards -y
    for s in (-1, 1): g.rbox((s*W/2-.11, -L/2, 0), (s*W/2+.11, L/2, 1.0), 'stone_light', .012, skip='z'); g.rbox((s*W/2-.13, -L/2-.02, 1.0), (s*W/2+.13, L/2+.02, 1.05), 'stone_dark', .01)
    g.rbox((-W/2+.11, -L/2, 0), (W/2-.11, -L/2+.2, 1.0), 'stone_light', .012, skip='zxX'); n = 15; h = .165; d = .29; y = L/2-.15
    g.solidquad((-W/2+.1, -L/2+.1, .012), (W-.2, 0, 0), (0, L-.2, 0), 'granite_rough', tint=(.25, .25, .26))
    for y0 in (L/2-.25,): [g.tube([(x0, y0, .03), (x0, y0, 1.75)], .011, 'galvanized', 5, caps=False) for x0 in np.linspace(-W/2+.15, W/2-.15, 15)]; [g.tube([(-W/2+.12, y0, z), (W/2-.12, y0, z)], .013, 'galvanized', 5, caps=False) for z in (.06, .9, 1.75)]
    with g(rot('z', np.pi/2)): g.face((L/2-.225, -.3, .85), (0, .6, 0), (0, 0, .84), 'shop', 'plate_closed_race'); g.solidquad((L/2-.231, .3, .85), (0, -.6, 0), (0, 0, .84), 'plastic', tint=(.6, .6, .6))
    for y in np.linspace(-L/2+.1, L/2-.1, 4):
        for s in (-1, 1): g.rbox((s*W/2-.035, y-.035, 1.05), (s*W/2+.035, y+.035, 2.62), 'steel_paint', .006, tint=C)
        a = np.linspace(0, np.pi, 9); g.tube(np.c_[W/2*np.cos(a), a*0+y, 2.60+.36*np.sin(a)], .032, 'steel_paint', 6, tint=C)
    a = np.linspace(0, np.pi, 9); q = np.c_[(W/2+.12)*np.cos(a), 2.62+.40*np.sin(a)]; n0 = np.c_[np.cos(a)*.6, np.sin(a)]; n0 /= np.linalg.norm(n0, axis=1)[:, None]
    for f, t in ((1, .0), (-1, .012)):
        V = np.r_[np.c_[q[:, 0]*(1-t*.8), np.full(9, -L/2-.2), q[:, 1]-t], np.c_[q[:, 0]*(1-t*.8), np.full(9, L/2+.3), q[:, 1]-t]]; i = np.arange(8); F = np.r_[np.c_[i, i+1+9, i+1], np.c_[i, i+9, i+1+9]]; N = np.r_[np.c_[n0[:, 0], n0[:, 0]*0, n0[:, 1]]]*f; g.add('solid', V, F if f > 0 else F[:, ::-1], np.c_[V[:, 1], np.tile(a*1.2, 2)], 'glass_dark', nrm=np.r_[N, N], tint=(1.6, 1.7, 1.8))
    qi = np.c_[q[:, 0]*(1-.012*.8), q[:, 1]-.012]; y0, y1 = -L/2-.2, L/2+.3      # rim of the roof
    for i in range(8):
        for y, o in ((y0, 1), (y1, -1)): Q = np.array([(q[i, 0], y, q[i, 1]), (q[i+1, 0], y, q[i+1, 1]), (qi[i+1, 0], y, qi[i+1, 1]), (qi[i, 0], y, qi[i, 1])]); m = np.cross(Q[1]-Q[0], Q[2]-Q[0]); g.quad('solid', Q if m[1]*(-o) > 0 else Q[::-1], 'steel_paint', tint=DARK)
    for i in (0, 8): Q = np.array([(q[i, 0], y0, q[i, 1]), (q[i, 0], y1, q[i, 1]), (qi[i, 0], y1, qi[i, 1]), (qi[i, 0], y0, qi[i, 1])]); m = np.cross(Q[1]-Q[0], Q[2]-Q[0]); g.quad('solid', Q if m[2] < 0 else Q[::-1], 'steel_paint', tint=DARK)
    g.rbox((-W/2+.05, L/2-.13, 2.22), (W/2-.05, L/2+.03, 2.60), 'steel_paint', .012, tint=DARK); 
    with g(rot('z', np.pi/2)): g.face((L/2+.032, -W/2+.09, 2.25), (0, W-.18, 0), (0, 0, .32), 'road', 'metro_entrance', glow=4.5)
    g.rbox((W/2-.05, -L/2+.4, 1.12), (W/2+.045, L/2-1.6, 1.12+1.0), 'steel_paint', .008, tint=DARK) if 0 else None
    for y in (-1.6, 0, 1.6): g.solidquad((-.05, y+.55, 2.855), (0, -1.1, 0), (.10, 0, 0), 'plastic', tint=(1, .97, .9), glow=14.); g.light((0, y, 2.75), (1, .95, .86), 22., .3, 'led')
    for s in (-1, 1): g.coll((s*W/2-.12, -L/2, 0), (s*W/2+.12, L/2, 2.6))
    g.coll((-W/2, -L/2, 0), (W/2, L/2, 1.0))
LIBF['manhole_a'] = cover(.30, nm='manhole_fans'); LIBF['manhole_b'] = cover(.30, nm='manhole_rays'); LIBF['manhole_c'] = cover(.32, nm='manhole_studs'); LIBF['drain'] = cover(.30, True)
