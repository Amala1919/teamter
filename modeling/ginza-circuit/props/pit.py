"""Pit lane: wall, stands on the wall, tent garages, tools; marshal posts, light panels, boards, cameras, masts"""
import numpy as np
from geo import *
from circuit import truss, mesh_cards, block
LIBF = {}
def prop(f): LIBF[f.__name__] = f; return f
def screen(g, p, yaw, name, w=.60, tilt=0., lod=0, glow=3.6, stand=True):
    """flat monitor, centre p, picture towards +x turned by yaw"""
    h = w*.58
    with g(place(p, yaw)@rot('y', tilt)):
        g.rbox((-.045, -w/2-.012, -h/2-.012), (0, w/2+.012, h/2+.012), 'plastic', .008, tint=BLACK); g.face((.0008, -w/2, -h/2), (0, w, 0), (0, 0, h), 'prop', name, glow=glow)
@prop
def pitwall(g, lod):
    """4 m of pit wall: low concrete wall, steel rail on top, wire mesh towards the track, step on the pit side (-x)"""
    g.ext([(-.36, -.14), (0, -.14), (0, .95), (-.02, .98), (-.34, .98), (-.36, .95)], (0, -1.995, 0), (0, 1.995, 0), 'concrete', sharp=50); g.solidquad((.003, -1.99, .10), (0, 3.98, 0), (0, 0, .22), 'kerb_paint', tint=RED); g.solidquad((-.363, 1.99, .66), (0, -3.98, 0), (0, 0, .22), 'kerb_paint', tint=(.86, .86, .84))
    for y in (-1.9, 0, 1.9): g.rbox((-.07, y-.03, .98), (-.01, y+.03, 1.98), 'galvanized', .005, skip='z'); 
    if not lod:
        for y in (-1.9, 0, 1.9): g.rbox((-.10, y-.08, .981), (.0, y+.08, .993), 'galvanized', .003, skip='z'); [g.bolt((-.04-.045, y+a, .993), r=.012, h=.014) for a in (-.055, .055)]
    for z in (1.04, 1.96): g.tube([(-.04, -2, z), (-.04, 2, z)], .022, 'galvanized', 7 if not lod else 3, caps=False)
    mesh_cards(g, -2, 2, [(-.085, 0, 1.04), (-.085, 0, 1.96)])
    if not lod:
        g.rbox((-.86, -1.99, .20), (-.37, 1.99, .235), 'metal_perf', .004); [g.rbox((-.84+a, y-.02, 0), (-.80+a, y+.02, .20), 'galvanized', .003, skip='zZ') for a in (0, .40) for y in (-1.9, 0, 1.9)]; g.tube([(-.40, -2, 1.02), (-.40, 2, 1.02)], .018, 'rubber', 5, caps=False); g.tube([(-.42, -2, .60), (-.42, 2, .60)], .011, 'plastic', 5, caps=False, tint=BLUE)
    g.coll((-.36, -2, 0), (0, 2, 2.))
def pitstand(k, C):
    """team command post: desk with four screens, stools, roof; looks to the track (+x), sits behind the pit wall"""
    def f(g, lod):
        for y in (-1.35, 1.35):
            g.rbox((-1.55, y-.04, .20), (-1.47, y+.04, 2.75), 'steel_paint', .01, tint=DARK); g.rbox((-.62, y-.04, .20), (-.54, y+.04, 2.62), 'steel_paint', .01, tint=DARK)
        g.rbox((-1.75, -1.5, .0), (-.42, 1.5, .20), 'steel_paint', .012, tint=DARK, skip='z'); g.solidquad((-1.74, -1.49, .203), (1.31, 0, 0), (0, 2.98, 0), 'metal_perf', tint=(.6, .6, .6)) if 0 else g.quad('solid', [(-1.74, -1.49, .203), (-.43, -1.49, .203), (-.43, 1.49, .203), (-1.74, 1.49, .203)], 'metal_perf', tint=(.6, .6, .6))
        g.ext([(-1.0, 0), (1.0, .17), (1.0, .24), (-1.0, .07)][::1], (-.95, -1.75, 2.68), (-.95, 1.75, 2.68), 'steel_paint', tint=C); g.face((.055, -1.7, 2.51+.0), (0, 3.4, 0), (0, 0, .001), 'prop', 'head_%d' % k) if 0 else None
        g.rbox((-.02, -1.7, 2.46), (.03, 1.7, 2.84), 'steel_paint', .01, tint=C); g.face((.031, -1.66, 2.47), (0, 3.32, 0), (0, 0, .36), 'prop', 'head_%d' % k, glow=.8)
        with g(rot('z', np.pi)@move(1.93, 0, 0)): g.rbox((-.02, -1.7, 2.62), (.03, 1.7, 2.84), 'steel_paint', .01, tint=C); g.face((.031, -1.66, 2.63), (0, 3.32, 0), (0, 0, .20), 'prop', 'head_%d' % k, glow=.5, uv=(lambda u: (u[0], u[1]+(u[3]-u[1])*.15, u[2], u[3]-(u[3]-u[1])*.05))(item('prop', 'head_%d' % k)['uv']))
        g.rbox((-.98, -1.32, 1.14), (-.50, 1.32, 1.18), 'plastic', .008, tint=DARK); g.rbox((-.62, -1.32, .7), (-.58, 1.32, 1.14), 'steel_paint', .004, tint=DARK)
        for i, n in enumerate(('screen_times', 'screen_trace', 'screen_map', 'screen_cam')): screen(g, (-.60, -.99+i*.66, 1.46), np.pi, n, .60, -.10)
        if not lod:
            for i in range(4):
                y = -.99+i*.66; g.rbox((-.90, y-.2, 1.181), (-.76, y+.2, 1.20), 'plastic', .005, tint=(.12, .12, .13)); [g.rbox((-.89+a*.032, y-.19, 1.2), (-.865+a*.032, y+.19, 1.205), 'plastic', .002, tint=(.2, .2, .21), skip='z') for a in range(4)]; g.rbox((-.60, y-.03, 1.18), (-.57, y+.03, 1.32), 'steel_paint', .004, tint=BLACK)
                with g(move(-1.25, y, .2)): g.lathe([(.2, 0), (.2, .02), (.03, .035), (.025, .6)], 'chrome', 10); g.lathe([(.0, .60), (.14, .60), (.165, .62), (.165, .66), (.14, .68), (0, .685)], 'rubber', 12, tint=(1.5, 1.5, 1.5))
            [g.tube([(-.63, y, 1.3), (-.64, y+.05, 1.15), (-.60, y+.1, .3)], .006, 'rubber', 4, caps=False) for y in (-1.1, -.4, .3, .9)]
            g.tube([(-1.5, 1.3, 2.75), (-1.5, 1.3, 4.3)], .012, 'galvanized', 6); g.tube([(-1.5, 1.05, 2.75), (-1.5, 1.05, 3.7)], .008, 'galvanized', 5)
            with g(move(-1.2, -1.1, 2.76)): g.lathe([(.05, 0), (.05, .05), (.02, .08), (.02, .18)], 'galvanized', 8); 
            with g(frame((-1.2, -1.1, 3.0), (.6, .3, .7))): g.lathe([(0, 0), (.14, .02), (.24, .07), (.24, .075)], 'steel_paint', 14, tint=WHITE); g.lathe([(.24, .075), (.14, .03), (0, .01)], 'steel_paint', 14, tint=(.8, .8, .8))
        for y in (-.8, .8): g.solidquad((-1.0, y+.45, 2.655), (0, -.9, 0), (.05, 0, .004), 'plastic', tint=(1, .96, .9), glow=14.)
        g.light((-1.0, 0, 2.5), (1, .95, .88), 24., .4, 'led'); g.coll((-1.75, -1.5, 0), (-.42, 1.5, 2.8))
    return f
CT = [(.68, .10, .03), (.03, .18, .45), (.035, .038, .045), (.02, .22, .14), (.08, .035, .24), (.42, .02, .05)]
for i in range(6): LIBF['pitstand_%d' % (i+1)] = pitstand(i+1, CT[i])
def wheel(g, p, n, hubs=(-1, 1), rim=(.1, .1, .1), lod=0, R=.33, W=.29):
    """race wheel, axis along n"""
    with g(frame(p, n)):
        k = 16 if not lod else 9; g.lathe([(.235, -W/2), (.30, -W/2-.004), (R-.012, -W/2+.02), (R, -W/2+.05), (R, W/2-.05), (R-.012, W/2-.02), (.30, W/2+.004), (.235, W/2)], 'rubber', k, tint=(.9, .9, .9))
        for s in (-1, 1):
            if s not in hubs:
                with g(np.diag([1., s, s, 1.])): g.lathe([(.235, W/2), (0, W/2-.03)], 'rubber', k, tint=(.4, .4, .4))
        for s in hubs:
            with g(np.diag([1., s, s, 1.])):
                g.lathe([(.235, W/2), (.225, W/2-.01), (.215, W/2-.07), (.0, W/2-.085)][::-1], 'steel_paint', k, tint=rim) if 0 else g.lathe([(.235, W/2), (.225, W/2-.012), (.212, W/2-.09), (0, W/2-.10)], 'metal_dark', k, tint=(.8, .8, .8))
                if not lod:
                    for i in range(5):
                        with g(rot('z', i*2*np.pi/5)): g.ext([(-.022, 0), (.022, 0), (.014, .035), (-.014, .035)], (.04, 0, W/2-.075), (.222, 0, W/2-.045), 'steel_paint', tint=rim, caps=False)
                    g.lathe([(.05, W/2-.08), (.045, W/2-.03), (.02, W/2-.02), (0, W/2-.02)], 'chrome', 8); g.lathe([(.291, W/2+.0045), (.262, W/2+.0052)], 'plastic', k, tint=YELLOW)
@prop
def tyre_rack(g, lod):
    """trolley with two rows of wheels in warmers"""
    for y in (-.95, .95): g.tube([(-.35, y, .12), (-.35, y, 1.25), (.35, y, 1.25), (.35, y, .12)], .02, 'steel_paint', 6, tint=DARK)
    for z in (.22, .85):
        for x in (-.17, .17): g.tube([(x, -.95, z), (x, .95, z)], .018, 'steel_paint', 6, tint=DARK)
        for i in range(5):
            y = -.70+i*.35; wheel(g, (0, y, z+.29), (0, 1, 0), (-1,) if i == 0 else (1,) if i == 4 else (), rim=(.55, .42, .12), lod=lod, W=.26)
    for x in (-.35, .35):
        for y in (-.9, .9): g.cyl((x-.02, y, .06), (x+.02, y, .06), .06, 'rubber', 10)
    g.coll((-.4, -1, 0), (.4, 1, 1.5))
@prop
def tyre_stack(g, lod):
    for i in range(4): wheel(g, (0, 0, .148+i*.292), (0, 0, 1), (1,) if i == 3 else (), rim=(.08, .08, .085))
    wheel(g, (.05, .72, .148), (0, 0, 1), (), rim=(.08, .08, .085)); wheel(g, (.05, .72, .44), (0, 0, 1), (1,), rim=(.08, .08, .085)); g.coll((-.33, -.33, 0), (.33, 1.05, 1.17))
def chest(C):
    def f(g, lod):
        g.rbox((-.27, -.55, .12), (.27, .55, .98), 'steel_paint', .012, tint=C); g.rbox((-.29, -.57, .98), (.29, .57, 1.02), 'rubber', .01, tint=(1.3, 1.3, 1.3))
        for c in (-1, 1):
            for i in range(6): z = .15+i*.137; y0, y1 = sorted((c*.015, c*.53)); g.rbox((.27, y0, z), (.284, y1, z+.125), 'steel_paint', .004, tint=C); g.rbox((.284, y0+.03, z+.098), (.298, y1-.03, z+.112), 'chrome', .003)
        [g.cyl((x, y-.02, .055), (x, y+.02, .055), .055, 'rubber', 10) for x in (-.2, .2) for y in (-.45, .45)]; g.tube([(-.2, .58, .85), (-.2, .66, .9), (.2, .66, .9), (.2, .58, .85)], .012, 'chrome', 6)
        g.rbox((-.12, -.4, 1.021), (.1, -.1, 1.12), 'plastic', .01, tint=ORANGE); g.cyl((.05, .1, 1.045), (.05, .42, 1.045), .02, 'chrome', 7); g.rbox((-.2, .12, 1.021), (-.05, .35, 1.03), 'fabric', .003, tint=(.6, .62, .6)); g.coll((-.29, -.57, 0), (.29, .66, 1.05))
    return f
LIBF['tool_chest_red'] = chest((.55, .03, .03)); LIBF['tool_chest_grey'] = chest((.16, .17, .18))
@prop
def jack(g, lod):
    """quick lift jack lying on the floor"""
    for y in (-.2, .2): g.tube([(-.55, y*.4, .75), (-.2, y, .10), (.35, y, .09), (.55, y*.8, .13)], .02, 'steel_paint', 7, tint=RED); g.cyl((-.2, y-.03, .07), (-.2, y+.03, .07), .07, 'rubber', 12); g.cyl((.35, y-.02, .04), (.35, y+.02, .04), .04, 'rubber', 10)
    g.tube([(-.55, -.25, .75), (-.55, .25, .75)], .018, 'rubber', 7); g.rbox((.45, -.2, .1), (.6, .2, .16), 'steel_paint', .01, tint=RED); g.coll((-.6, -.25, 0), (.6, .25, .78))
@prop
def trolley(g, lod):
    """flat trolley with air bottles and hoses (no fuel)"""
    g.rbox((-.35, -.6, .18), (.35, .6, .22), 'steel_paint', .008, tint=GREY); [g.cyl((x-.02, y, .08), (x+.02, y, .08), .08, 'rubber', 12) for x in (-.28, .28) for y in (-.45, .45)]
    for i, y in enumerate((-.35, 0.0)):
        with g(move(-.05, y, .22)): g.lathe([(0, 0), (.115, .0), (.12, .02), (.12, 1.15), (.10, 1.25), (.04, 1.32), (.04, 1.4), (0, 1.4)], 'steel_paint', 14, sharp=50, tint=(.1, .12, .14) if i else (.45, .47, .48)); g.rbox((-.03, -.06, 1.4), (.03, .06, 1.46), 'brass', .008)
    a = np.linspace(0, 6*np.pi, 40); g.tube(np.c_[.0+.18*np.cos(a), .38+.0*a+.02*np.sin(a*3), .46+.18*np.sin(a)], .013, 'plastic', 5, tint=BLUE); g.tube([(-.33, -.6, .22), (-.33, -.6, 1.05), (-.33, .6, 1.05), (-.33, .6, .22)], .015, 'chrome', 6); g.coll((-.36, -.62, 0), (.36, .62, 1.6))
def garage(k, C, W=5.0, D=5.0):
    """tent garage 5 x 5.4 m, open to the pit lane (+x at x=0), depth towards -x: aluminium frame, tarp roof, awning, floor, team wall, lamps"""
    def f(g, lod):
        H, A = 2.95, 3.75; T = (.86, .86, .85); n = 'metal_panel'; al = (.8, .82, .84)
        for x in (-.08, -D/2, -D+.08):
            for y in (-W/2+.06, W/2-.06): g.rbox((x-.055, y-.045, 0), (x+.055, y+.045, H), 'galvanized', .008, skip='z')
            g.tube([(x, -W/2+.06, H), (x, 0, A), (x, W/2-.06, H)], .045, 'galvanized', 6 if not lod else 4)
            if not lod: [g.rbox((x-.14, y-.12, 0), (x+.14, y+.12, .012), 'galvanized', .003, skip='z') for y in (-W/2+.06, W/2-.06)]; g.tube([(x, -W/2+.06, H-.02), (x, W/2-.06, H-.02)], .02, 'galvanized', 5, caps=False)
        for z, y in ((H, -W/2+.06), (H, W/2-.06), (A, 0)): g.tube([(0, y, z), (-D, y, z)], .035, 'galvanized', 5, caps=False)
        # roof, outside and inside, slightly sagging between the frames
        m = 9 if not lod else 3; xs = np.linspace(.05, -D-.05, m)
        for s in (-1, 1):
            for i in range(m-1):
                sg = lambda x: -.035*abs(np.sin(np.pi*(x+.08)/(D/2-.08)))
                a, b = xs[i], xs[i+1]; P = lambda x, t, o: (x, s*(t*(W/2+.03)), A+.05-(A-H)*t+sg(x)*np.sin(np.pi*t)*1.+o); h = 3
                for j in range(h):
                    q = [P(a, j/h, 0), P(b, j/h, 0), P(b, (j+1)/h, 0), P(a, (j+1)/h, 0)]; q = q if s < 0 else q[::-1]; g.quad('solid', q[::-1] if 0 else q, 'tarp', tint=T); g.quad('solid', (np.array(q[::-1])-(0, 0, .012)), 'tarp', tint=T, glow=.10)
                Q = np.array([P(a, 1, .004), P(b, 1, .004), P(b, 1, -.05), P(a, 1, -.05)]); g.quad('solid', Q if np.cross(Q[1]-Q[0], Q[2]-Q[0])[1]*s > 0 else Q[::-1], 'tarp', tint=T)
        # sides and back
        for s in (-1, 1):
            y0, y1 = sorted((s*(W/2+.004), s*(W/2+.02))); g.rbox((-D-.032, y0, .02), (.0, y1, H+.03), 'tarp', .002, tint=T, skip='yz' if s > 0 else 'Yz'); y = s*(W/2+.003); g.solidquad((0, y, .02), (-D, 0, 0), (0, 0, H), 'tarp', tint=C) if s < 0 else g.solidquad((-D, y, .02), (D, 0, 0), (0, 0, H), 'tarp', tint=C)
            g.face((-.55 if s > 0 else -4.25, s*(W/2+.0225), .72), (-3.7*s, 0, 0), (0, 0, 1.85), 'prop', 'team_%d' % k)      # seen on the last ones of a row
            g.tube([(.012, s*(W/2-.0), H+.02), (1.35, s*(W/2-.0), H-.305), (1.35, s*(W/2), H-.83)], .012, 'galvanized', 4, caps=False)
        g.solidquad((-D-.03, W/2, .02), (0, -W, 0), (0, 0, H+.02), 'tarp', tint=T); g.solidquad((-D+.0, -W/2, .02), (0, W, 0), (0, 0, H+.02), 'tarp', tint=C); g.face((-D+.09+.05, -2.3, .35), (0, 4.6, 0), (0, 0, 2.3), 'prop', 'team_%d' % k); g.rbox((-D+.09, -2.34, .31), (-D+.135, 2.34, 2.69), 'steel_paint', .008, tint=BLACK)
        for x, nx in ((.05, 1), (-D-.05, -1)):     # gable
            for u in (0, .012): q = np.array([(x-nx*u, -W/2, H+.03), (x-nx*u, W/2, H+.03), (x-nx*u, 0, A+.05)]); fl = (nx > 0) != (u > 0); g.add('solid', q if fl else q[::-1], [(0, 1, 2)], q[:, 1:], 'tarp', tint=T)
        # awning with fascia
        for s in (-1, 1): g.tube([(0, s*(W/2-.15), H-.05), (1.25, s*(W/2-.15), H-.33)], .02, 'galvanized', 6)
        aw = [(0, -W/2, H+.02), (1.35, -W/2, H-.30), (1.35, W/2, H-.30), (0, W/2, H+.02)]; g.quad('solid', aw, 'tarp', tint=C); g.quad('solid', np.array(aw[::-1])-(0, 0, .012), 'tarp', tint=T); g.solidquad((1.35, -W/2, H-.30-.52), (0, W, 0), (0, 0, .52), 'tarp', tint=C); g.solidquad((1.34, W/2, H-.30-.52), (0, -W, 0), (0, 0, .52), 'tarp', tint=T); g.face((1.358, -2.3, H-.30-.51), (0, 4.6, 0), (0, 0, .50), 'prop', 'head_%d' % k, glow=.35)
        # floor of click tiles
        nx, ny = (10, 10); g.rbox((-D+.05, -W/2+.1, 0), (.1, W/2-.1, .018), 'plastic', .006, tint=(.17, .175, .18), skip='z'); 
        if not lod:
            for i in range(1, 10): x = -D+.05+i*(D+.05)/10; g.solidquad((x-.004, -W/2+.1, .0215), (.008, 0, 0), (0, W-.2, 0), 'plastic', tint=(.08, .08, .08))
            for y in (-1.15, 1.15): g.solidquad((-D+.7, y-.03, .0235), (D-.9, 0, 0), (0, .06, 0), 'kerb_paint', tint=(.85, .85, .83))
        for y in (-1.3, 1.3):
            for x in (-1.6, -3.9): g.rbox((x-.65, y-.05, H-.14), (x+.65, y+.05, H-.07), 'steel_paint', .01, tint=WHITE); g.solidquad((x-.62, y+.04, H-.142), (0, -.08, 0) if 0 else (1.24, 0, 0), (0, -.08, 0), 'plastic', tint=(1, .98, .94), glow=60.)
        for x in (-1.5, -3.8): g.light((x, 0, H-.25), (1, .97, .92), 130., .7, 'led')
        for s in (-1, 1): g.coll((-D, s*W/2-.06, 0), (0, s*W/2+.06, H))
        g.coll((-D-.05, -W/2, 0), (-D+.14, W/2, H))
        if not lod: g.tube([(-.2, W/2-.2, H-.1), (-.2, W/2-.2, .1), (.3, W/2-.25, .02)], .012, 'rubber', 5, caps=False); g.tube([(-1.6, 1.3, H-.07), (-1.6, W/2-.1, H-.05), (-.2, W/2-.2, H-.1)], .008, 'rubber', 4, caps=False)
    return f
for i in range(6): LIBF['garage_%d' % (i+1)] = garage(i+1, CT[i])
@prop
def garage_kit(g, lod):
    """what stands along the walls of a garage: bench, shelves, screens, blowers, bins (origin = middle of the garage opening)"""
    for s in (-1,):
        g.rbox((-4.6, s*2.35, .02), (-2.0, s*1.75, .86) if s > 0 else (-2.0, s*1.75, .86), 'steel_paint', .01, tint=(.20, .21, .22)); g.rbox((-4.65, -2.4, .86), (-1.95, -1.70, .90), 'wood', .008, tint=(.8, .7, .55)); [g.rbox((-4.5+i*.86, -1.748, .12+j*.24), (-3.72+i*.86, -1.735, .33+j*.24), 'steel_paint', .004, tint=(.3, .31, .32)) for i in range(3) for j in range(3)]; screen(g, (-3.0, -2.22, 1.30), np.pi/2, 'screen_trace', .6); screen(g, (-3.75, -2.22, 1.30), np.pi/2, 'screen_times', .6)
        g.rbox((-2.6, -2.2, .9), (-2.3, -1.9, 1.05), 'plastic', .02, tint=YELLOW); g.rbox((-4.4, -2.2, .9), (-4.1, -1.95, 1.2), 'plastic', .02, tint=BLUE)
    for x in (-4.4, -3.9): 
        with g(move(x, 2.05, 0)): g.lathe([(0, .02), (.21, .02), (.235, .55), (.245, .57), (.245, .6), (.22, .6), (.21, .1), (0, .1)], 'plastic', 14, tint=(.12, .13, .14) if x < -4 else RED)
    g.rbox((-3.4, 1.8, .02), (-2.4, 2.35, 1.9), 'steel_paint', .012, tint=(.55, .57, .58)); [g.rbox((-3.38, 1.785, .1+i*.45), (-2.42, 1.80, .5+i*.45), 'steel_paint', .004, tint=(.5, .52, .53)) for i in range(4)]
    with g(place((-1.2, 1.9, 0), -.5)): g.rbox((-.2, -.25, .15), (.2, .25, .85), 'steel_paint', .03, tint=ORANGE); [g.cyl((-.05, y-.03, .12), (-.05, y+.03, .12), .12, 'rubber', 12) for y in (-.24, .24)]; g.tube([(-.2, -.2, .8), (-.4, -.2, 1.0), (-.4, .2, 1.0), (-.2, .2, .8)], .014, 'chrome', 6)
@prop
def marshal_post(g, lod):
    """marshal shelter: platform, half roof, number board, flags, two extinguishers, radio box"""
    g.rbox((-.75, -1.1, 0), (.55, 1.1, .16), 'wood', .008, skip='z', tint=(.7, .6, .5)); 
    for x, h in ((-.68, 2.35), (.45, 2.55)):
        for y in (-1.02, 1.02): g.rbox((x-.03, y-.03, .16), (x+.03, y+.03, h), 'galvanized', .005)
    g.ext([(-.80, 0), (.62, .22), (.62, .26), (-.80, .04)], (0, -1.2, 2.34), (0, 1.2, 2.34), 'corrugated'); g.rbox((-.74, -1.04, .16), (-.71, 1.04, 1.25), 'tarp', .005, tint=ORANGE); [g.rbox((-.68, min(s*1.02, s*1.05), .16), (.45, max(s*1.02, s*1.05), 1.25), 'tarp', .005, tint=ORANGE) for s in (-1, 1)]
    g.tube([(.47, -1.02, 1.1), (.47, 1.02, 1.1)], .02, 'galvanized', 6)
    for i, c in enumerate((YELLOW, (.02, .10, .45), (.75, .76, .74), (.03, .35, .1), RED)):      # rolled flags in a tube
        with g(move(-.5+i*.05, .75, .16)@rot('x', .08*(i-2))): g.cyl((0, 0, 0), (0, 0, 1.35), .011, 'wood', 6); g.lathe([(.013, .55), (.045, .62), (.03, 1.0), (.04, 1.25), (.013, 1.32)], 'fabric', 7, tint=c)
    with g(move(-.42, .75, .16)): g.lathe([(.16, 0), (.17, .5), (.155, .5), (.15, .02), (0, .02)], 'plastic', 12, tint=DARK)
    for y in (-.8, -.6):
        with g(move(.3, y, .16)): g.lathe([(0, .0), (.075, .0), (.08, .02), (.08, .42), (.05, .5), (.025, .52), (.025, .56), (0, .56)], 'steel_paint', 12, sharp=45, tint=RED); g.rbox((-.02, -.05, .55), (.06, .05, .60), 'metal_dark', .008); g.tube([(.03, .02, .55), (.09, .05, .4), (.09, .03, .12)], .009, 'rubber', 5)
    g.rbox((-.6, -.3, .16), (-.3, .15, .6), 'plastic', .02, tint=(.1, .2, .12)); g.solidquad((-.3, .25, 2.38), (0, -.5, 0), (.08, 0, .012), 'plastic', tint=(1, .95, .86), glow=10.); g.light((-.1, 0, 2.2), (1, .95, .86), 10., .3, 'led'); g.coll((-.75, -1.1, 0), (.55, 1.1, 2.5))
def marshal_board(k):
    def f(g, lod):
        g.lathe([(.022, 0), (.022, 1.15), (0, 1.16)], 'galvanized', 7); g.rbox((-.012, -.31, 1.1), (.0, .31, 1.92), 'steel_paint', .003, tint=(.4, .4, .4)); g.face((.0008, -.3, 1.11), (0, .6, 0), (0, 0, .8), 'race', 'marshal_%d' % k)
    return f
for i in range(1, 13): LIBF['marshal_no_%d' % i] = marshal_board(i)
def grid_plate(k):
    def f(g, lod):
        """starting position on a short post, clamped to the top of the barrier"""
        g.rbox((-.05, -.05, -.10), (.05, .05, .02), 'galvanized', .004); g.tube([(0, 0, 0), (0, 0, .62)], .016, 'galvanized', 6); g.rbox((.012, -.23, .18), (.024, .23, .64), 'plastic', .004, tint=(.9, .9, .9)); g.face((.0252, -.215, .195), (0, .43, 0), (0, 0, .43), 'race', 'num_%d' % k)
    return f
for i in range(1, 17): LIBF['grid_%d' % i] = grid_plate(i)
def dist_board(nm):
    def f(g, lod):
        for y in (-.3, .3): g.rbox((-.05, y-.02, 0), (-.02, y+.02, 2.1), 'galvanized', .004)
        g.rbox((-.02, -.4, 1.05), (.0, .4, 2.15), 'steel_paint', .004, tint=(.5, .5, .5)); g.face((.0008, -.4, 1.05), (0, .8, 0), (0, 0, 1.1), 'race', nm)
    return f
for d in (150, 100, 50): LIBF['dist_%d' % d] = dist_board('dist_%d' % d)
def corner_board(k):
    def f(g, lod):
        for y in (-.95, .95): g.rbox((-.05, y-.025, 0), (-.02, y+.025, .84), 'galvanized', .004)
        g.rbox((-.02, -1.2, .05), (.0, 1.2, .85), 'steel_paint', .004, tint=BLACK); g.face((.0008, -1.19, .055), (0, 2.38, 0), (0, 0, .79), 'race', 'corner_%d' % k)
    return f
for k in range(1, 7): LIBF['corner_%d' % k] = corner_board(k)       # stands on the fence top of a barrier
def light_panel(col):
    """FIA type light panel on a bracket; col = red yellow green blue off"""
    def f(g, lod):
        g.rbox((-.14, -.50, -.50), (.0, .50, .50), 'steel_paint', .02, tint=BLACK); g.face((.002, -.45, -.45), (0, .9, 0), (0, 0, .9), 'race', 'light_'+col, glow=6. if col != 'off' else 0.); g.ext([(-.52, 0), (.52, 0), (.52, .015), (-.52, .015)], (0, 0, .50), (.16, 0, .47), 'steel_paint', tint=BLACK) if not lod else None
        for y in (-.3, .3): g.rbox((-.20, y-.03, -.75), (-.14, y+.03, .45), 'galvanized', .005)
        g.rbox((-.22, -.18, -.45), (-.14, .18, -.05), 'steel_paint', .01, tint=GREY); g.tube([(-.2, .1, -.45), (-.21, .12, -.9), (-.2, .3, -1.6)], .010, 'rubber', 5, caps=False)
        if col != 'off': g.light((.4, 0, 0), dict(red=(1, .05, .03), yellow=(1, .62, .06), green=(.1, 1, .35), blue=(.1, .25, 1))[col], 14., .4, 'signal')
    return f
for c in ('red', 'yellow', 'green', 'blue', 'off'): LIBF['light_'+c] = light_panel(c)
@prop
def flood_mast(g, lod):
    """14 m lattice mast on a ballasted base with eight floodlights towards +x"""
    n = 6 if not lod else 3; g.rbox((-1.05, -1.05, 0), (1.05, 1.05, .16), 'steel_paint', .012, skip='z', tint=DARK); [g.rbox((sx*.62-.36, sy*.62-.36, .16), (sx*.62+.36, sy*.62+.36, .68), 'concrete', .015, skip='z') for sx in (-1, 1) for sy in (-1, 1)]
    truss(g, (0, 0, .16), (0, 0, 13.6), .42, 'galvanized', .6 if not lod else 1.6, .024, .011, n=n, lace=True)
    for z in (12.4, 13.4): g.tube([(.28, -1.55, z), (.28, 1.55, z)], .03, 'galvanized', n)
    for z in (12.4, 13.4):
        for y in (-1.2, -.42, .42, 1.2):
            with g(move(.36, y, z)@rot('y', .62)):
                g.rbox((-.10, -.30, -.24), (.05, .30, .24), 'steel_paint', .015, tint=(.12, .12, .125)); g.solidquad((.052, -.27, -.21), (0, .54, 0), (0, 0, .42), 'plastic', tint=(.93, .97, 1.), glow=70.)
                if not lod: [g.rbox((-.16, -.28+i*.08, -.2), (-.10, -.27+i*.08, .2), 'steel_paint', .001, tint=(.12, .12, .125)) for i in range(8)]
    g.light((.7, 0, 12.7), (.93, .97, 1.), 5200., .6, 'flood', (.80, 0, -.60), 105)
    if not lod:
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): g.tube([(sx*.95, sy*.95, .16), (sx*.21, sy*.21, 4.2)], .02, 'galvanized', 5)
        g.tube([(-.23, .1, 13), (-.25, .1, 1.2), (-.6, .1, .75)], .02, 'rubber', 5, caps=False); g.rbox((-.55, -.25, .68), (-.25, .25, 1.35), 'steel_paint', .012, tint=GREY)
        for z in np.arange(1., 13, .32): g.tube([(-.21, -.14, z), (-.21, .14, z)], .009, 'galvanized', 4, caps=False)
    g.coll((-1.05, -1.05, 0), (1.05, 1.05, .7)); g.coll((-.25, -.25, 0), (.25, .25, 13.5))
@prop
def generator(g, lod):
    """silenced generator on a skid, 2.6 m, with cable outlets"""
    C = (.60, .45, .08); g.rbox((-.55, -1.35, .0), (.55, 1.35, .16), 'steel_paint', .01, tint=BLACK, skip='z'); g.rbox((-.52, -1.3, .16), (.52, 1.3, 1.45), 'steel_paint', .03, tint=C); g.rbox((-.50, -1.28, 1.45), (.50, 1.28, 1.50), 'steel_paint', .01, tint=C)
    for y0, y1 in ((-1.2, -.45), (-.38, .38)): g.rbox((.518, y0, .28), (.53, y1, 1.32), 'steel_paint', .006, tint=C); g.rbox((.53, y1-.09, .78), (.545, y1-.04, .92), 'metal_dark', .004)
    g.rbox((.50, .48, .35), (.524, 1.2, 1.3), 'louver', .005); g.solidquad((-.523, .9, .4), (0, -1.8, 0), (0, 0, .8), 'louver'); g.rbox((.518, -.30, .9), (.534, .1, 1.2), 'plastic', .004, tint=BLACK); g.solidquad((.5345, -.26, 1.08), (0, .1, 0), (0, 0, .05), 'plastic', tint=(.1, 1, .2), glow=2.)
    for y0, y1 in ((-1.25, -.95), (.95, 1.25)): g.rbox((-.532, y0, .24), (-.519, y1, 1.36), 'steel_paint', .004, tint=C)      # back: panels beside the louvres, handles, labels
    for y in (-1.02, 1.02): g.rbox((-.545, y-.02, .74), (-.532, y+.02, .90), 'metal_dark', .004)
    g.solidquad((-.5335, 1.22, 1.10), (0, -.2, 0), (0, 0, .2), 'plastic', tint=(.9, .9, .88)); g.face((-.534, 1.21, 1.11), (0, -.18, 0), (0, 0, .18), 'prop', 'dist')
    for s in (-1, 1): g.rbox((-.44, s*1.302-.008, .30), (.44, s*1.302+.008, 1.30), 'steel_paint', .004, tint=C); g.rbox((.20, s*1.315-.008, .72), (.25, s*1.315+.008, .88), 'metal_dark', .003)
    for x in (-.40, .40):
        for y in (-1.12, 1.12): g.tube([(x, y-.05, 1.49), (x, y-.045, 1.55), (x, y+.045, 1.55), (x, y+.05, 1.49)], .010, 'galvanized', 5, caps=False)
    for x in (-.52, .52): g.rbox((x-.006, -1.29, 1.405), (x+.006, 1.29, 1.425), 'rubber', .002)
    with g(move(-.25, .95, 1.5)): g.lathe([(.05, 0), (.05, .22), (.045, .22), (.045, .02)], 'steel_rust', 10)
    for i, y in enumerate((-1.0, -.85, -.7)): g.tube([(.53, y, .35), (.62, y, .3), (.7, y-.05, .03), (1.2, y-.3+i*.2, .025), (1.9, -.9+i*.05, .025)], .022, 'rubber', 6, tint=(1., .3, .2) if i == 1 else (1, 1, 1))
    g.coll((-.55, -1.35, 0), (.55, 1.35, 1.6))
@prop
def cable_ramp(g, lod):
    """rubber cable bridge, 0.9 m piece, yellow lids"""
    g.ext([(-.30, 0), (.30, 0), (.13, .055), (-.13, .055)], (0, -.45, 0), (0, .45, 0), 'rubber', tint=(1.4, 1.4, 1.4)); g.rbox((-.125, -.445, .05), (.125, .445, .064), 'plastic', .005, tint=YELLOW, skip='z')
    if not lod: [g.rbox((-.10, y-.02, .063), (.10, y+.02, .068), 'plastic', .002, tint=YELLOW, skip='z') for y in np.linspace(-.38, .38, 7)]
@prop
def tv_tower(g, lod):
    """scaffold camera tower: 3.6 m deck, camera under a rain cover"""
    P = [(x, y) for x in (-.9, .9) for y in (-.9, .9)]
    for x, y in P: g.tube([(x, y, .02), (x, y, 4.75)], .024, 'galvanized', 6 if not lod else 3); g.rbox((x-.08, y-.08, 0), (x+.08, y+.08, .02), 'galvanized', .003)
    for z in (.4, 1.9, 3.55, 4.15, 4.7):
        g.tube([(-.9, -.9, z), (.9, -.9, z), (.9, .9, z), (-.9, .9, z), (-.9, -.9, z)], .02, 'galvanized', 5 if not lod else 3, caps=False)
    for (a, b), z0 in ((((-.9, -.9), (.9, -.9)), .4), (((.9, .9), (-.9, .9)), .4), (((-.9, .9), (-.9, -.9)), 1.9), (((.9, -.9), (.9, .9)), 1.9)): g.tube([(*a, z0), (*b, z0+1.5)], .018, 'galvanized', 5 if not lod else 3, caps=False)
    g.rbox((-.95, -.95, 3.56), (.95, .95, 3.61), 'wood', .006, tint=(.8, .7, .6)); g.rbox((.93, -.9, 3.62), (.95, .9, 4.68), 'tarp', .006, tint=NAVY); g.face((.9515, -.88, 3.7), (0, 1.76, 0), (0, 0, .44), 'race', 'board_optika8')
    for a in (0, 2.1, 4.2): g.tube([(.1+.35*np.cos(a), .35*np.sin(a), 3.61), (.1, 0, 4.75)], .02, 'metal_dark', 6)
    with g(place((.1, 0, 4.9), .25)): g.rbox((-.35, -.12, -.12), (.25, .12, .16), 'plastic', .03, tint=(.12, .12, .13)); g.cyl((.25, 0, .02), (.62, 0, .02), .095, 'plastic', 14, tint=BLACK); g.lathe([(0, 0)], 'plastic', 3) if 0 else None; g.rbox((-.42, -.14, .0), (.4, .14, .19), 'tarp', .05, tint=(.35, .37, .40), skip='z'); g.tube([(-.3, .1, -.1), (-.65, .2, -.25)], .012, 'metal_dark', 5)
    for z in np.arange(.4, 3.6, .3): g.tube([(-.9, -.2, z), (-.9, .2, z)], .012, 'galvanized', 4, caps=False)
    g.coll((-.95, -.95, 0), (.95, .95, 4.7))
@prop
def tv_crane(g, lod):
    """camera crane on a pedestal, arm 6 m towards +x, counterweights"""
    g.rbox((-.7, -.7, .16), (.7, .7, .26), 'steel_paint', .012, tint=BLACK); [g.cyl((x, y-.06, .16), (x, y+.06, .16), .16, 'rubber', 14) for x in (-.62, .62) for y in (-.72, .72)]; g.lathe([(.14, .26), (.12, 1.25), (.17, 1.3), (.17, 1.42), (0, 1.42)], 'steel_paint', 14, tint=BLACK)
    with g(move(0, 0, 1.6)@rot('y', -.38)):
        truss(g, (-1.9, 0, 0), (6.2, 0, 0), .24, 'steel_paint', .5 if not lod else 1.6, .016, .008, n=5 if not lod else 3, tint=DARK); g.rbox((-2.3, -.22, -.22), (-1.85, .22, .22), 'steel_paint', .015, tint=GREY); g.cyl((0, -.2, 0), (0, .2, 0), .06, 'chrome', 10)
        g.tube([(-1.8, 0, .12), (0, 0, .62), (6.1, 0, .12)], .006, 'galvanized', 4, caps=False); g.tube([(0, 0, .1), (0, 0, .62)], .015, 'steel_paint', 5, tint=DARK)
    with g(move(6.2*np.cos(.38)+.02, 0, 1.6+6.2*np.sin(.38)-.35)@rot('y', .35)): g.cyl((0, 0, .1), (0, 0, .38), .03, 'steel_paint', 8, tint=BLACK); g.rbox((-.16, -.13, -.15), (.2, .13, .12), 'plastic', .03, tint=BLACK); g.cyl((.2, 0, -.02), (.40, 0, -.02), .07, 'plastic', 12, tint=(.05, .05, .055))
    g.coll((-.8, -.8, 0), (.8, .8, 1.8))
@prop
def water_barrier(g, lod):
    """water-filled plastic barrier, 1.5 m, red or white by tint"""
    pr = [(-.24, 0), (.24, 0), (.24, .12), (.14, .34), (.10, .80), (-.10, .80), (-.14, .34), (-.24, .12)]; g.ext(pr, (0, -.74, .04), (0, .74, .04), 'plastic', tint=RED, sharp=20)
    if not lod: [g.rbox((-.2, y-.12, 0), (.2, y+.12, .05), 'plastic', .008, tint=RED) for y in (-.5, .5)]; g.lathe([(.05, .84), (.05, .87), (0, .875)], 'plastic', 10, tint=WHITE); g.rbox((-.105, -.45, .52), (.139, .45, .66), 'plastic', .01, tint=(.9, .9, .88)); g.cyl((0, .74, .3), (0, .80, .3), .05, 'plastic', 8, tint=RED)
    g.coll((-.24, -.75, 0), (.24, .75, .85))
@prop
def podium(g, lod):
    """winners' steps in front of a sponsor wall, side stairs"""
    g.rbox((-2.6, -3.6, 0), (1.4, 3.6, .9), 'steel_paint', .012, tint=(.05, .05, .055), skip='z'); g.quad('solid', [(-2.58, -3.58, .903), (1.38, -3.58, .903), (1.38, 3.58, .903), (-2.58, 3.58, .903)], 'fabric', tint=(.30, .02, .025)); g.face((1.403, -3.5, .06), (0, 3.4, 0), (0, 0, .80), 'race', 'board_kizami'); g.face((1.403, .1, .06), (0, 3.4, 0), (0, 0, .80), 'race', 'board_hinode')
    for i, (y, h) in enumerate(((0, .75), (-1.4, .5), (1.4, .32))): g.rbox((-.7, y-.69, .9), (.5, y+.69, .9+h), 'steel_paint', .012, tint=WHITE, skip='z'); g.face((.5012, y-.6, .9+h/2-.14), (0, 1.2, 0), (0, 0, .28), 'prop', 'step_%d' % (i+1))
    g.rbox((-2.1, -3.6, .9), (-2.0, 3.6, 4.0), 'steel_paint', .01, tint=BLACK); g.face((-1.998, -3.5, .97), (0, 7., 0), (0, 0, 3.), 'prop', 'podium_wall', glow=.25)
    for y in (-3.3, 3.3):
        truss(g, (-2.3, y, 0), (-2.3, y, 4.6), .3, 'galvanized', .5 if not lod else 1.5, .02, .01, n=5 if not lod else 3)
    truss(g, (-1.2, -3.6, 4.6), (-1.2, 3.6, 4.6), .3, 'galvanized', .5 if not lod else 1.5, .02, .01, n=5 if not lod else 3)
    for y in (-3.3, 3.3): g.tube([(-2.3, y, 4.6), (-1.2, y, 4.6)], .025, 'galvanized', 6)
    for y in (-2.4, -.8, .8, 2.4): 
        with g(frame((-1.0, y, 4.35), (.25, 0, -1))): g.lathe([(0, -.18), (.07, -.18), (.10, .10), (.09, .10), (.085, .04), (0, .04)], 'steel_paint', 12, tint=BLACK) ; g.lathe([(0, .055), (.08, .055)][::-1], 'plastic', 12, tint=(1, .9, .75), glow=40.); g.light((0, 0, .15), (1, .9, .75), 220., .1, 'led', (0, 0, 1), 70)
    if not lod:
        for s in (-1, 1): [g.rbox((-1.6, min(s*(3.6+i*.28), s*(3.88+i*.28)), 0), (-.4, max(s*(3.6+i*.28), s*(3.88+i*.28)), .72-i*.18), 'steel_paint', .006, tint=(.08, .08, .085), skip='z') for i in range(4)]; [g.tube([(x, s*3.62, 1.9), (x, s*4.75, 1.05), (x, s*4.75, 0)], .018, 'galvanized', 6) for x in (-1.6, -.4)]
    g.coll((-2.6, -3.6, 0), (1.4, 3.6, .9)); g.coll((-2.1, -3.6, .9), (-2., 3.6, 4.))
