"""Numbers of the movements: sliding feet, soles under the floor, limbs that do not reach, jumps between pictures, cargo that cuts into the body. python3 motioncheck.py"""
import numpy as np, motions as M, rig, paths, crew
from motions import CLIPS, SPEED, FPS
from scipy.spatial import ConvexHull
def moves(kind):
    r = rig.RIGS[kind]; first = {}; say = []
    for n, (T, loop, _) in CLIPS.items():
        note = []; Q = M.clip(r, n, note); P = np.array([q[1] for q in Q]); R = np.array([q[0] for q in Q]); arm = [x for x in note if x[0] == 'arm']; leg = [x for x in note if x[0] == 'leg']; f = lambda L, i: max([x[i] for x in L] or [0]); low = 1e9; slide = []; sp = SPEED.get(n, {}).get(kind)
        for k in 'RL':
            i = r.ix['Foot_'+k]; a = r.at[i]; pts = np.array([[a[0], a[1]+y, 0] for y in r.sole])-a; W = np.einsum('tij,pj->tpi', R[:, i], pts)+P[:, i][:, None]; low = min(low, W[:, :, 2].min())
            if sp and n in ('Walk', 'Run', 'Carry_Walk', 'Carry_Run'): on = (W[:-1, :, 2] < 3) & (W[1:, :, 2] < 3); v = (W[1:, :, 1]-W[:-1, :, 1])*FPS; slide += (v[on]+sp*1000).tolist()
        ang = np.degrees(np.arccos(np.clip((np.einsum('tbij,tbij->tb', R[1:], R[:-1])-1)/2, -1, 1))); j = np.unravel_index(ang.argmax(), ang.shape); end = np.abs(P[-1]-P[0]).max() if loop else 0
        first[n] = (Q[0], Q[-1]); say.append('%-7s%-12s pictures %3d  arm stretch %.2f misses %3.0f mm | leg %.2f misses %3.0f | lowest sole %4.0f | foot slides %s | biggest turn %3.0f deg %s | loop gap %.2f' % (kind, n, len(Q)-1, f(arm, 2), f(arm, 3), f(leg, 2), f(leg, 3), low, '%3.0f mm/s' % np.abs(slide).max() if slide else '-', ang.max(), r.names[j[1]], end))
    keep = [i for i, n in enumerate(r.names) if n != 'Hold']; gap = lambda a, b: np.abs(a[1][keep]-b[1][keep]).max(); say.append('  PickUp starts as Idle: %.1f mm, ends as Carry_Idle: %.1f | PutDown starts as Carry_Idle: %.1f, ends as Idle: %.1f | Use %.1f %.1f | Cheer %.1f %.1f' % tuple(gap(a, b) for a, b in ((first['PickUp'][0], first['Idle'][0]), (first['PickUp'][1], first['Carry_Idle'][0]), (first['PutDown'][0], first['Carry_Idle'][0]), (first['PutDown'][1], first['Idle'][0]), (first['Use'][0], first['Idle'][0]), (first['Use'][1], first['Idle'][0]), (first['Cheer'][0], first['Idle'][0]), (first['Cheer'][1], first['Idle'][0])))); return '\n'.join(say)
C = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0.]]); BIG = ('Firewood', 'FlourSack', 'Steamer', 'MailBag', 'Parcel'); USE = {'Mame': ('Firewood', 'FlourSack', 'Steamer', 'Pail'), 'Hotaru': ('Parcel', 'Letters', 'MailBag', 'GlowJar')}
def cargo(name):
    """how deep the things cut into the body, and how far the middle of a hand (55 to 62 mm thick) is from them"""
    r = rig.rig_of(name); k = r.kind; hull = {h.name: [ConvexHull(p['m'].V*(.8 if h.name in BIG else 1)).equations for p in h.P if np.ptp(p['m'].V, axis=0).min() > 12] for h in crew.cargo() if h.name in USE[k]}; d = np.load(paths.W+'crew/'+name+'.npz'); V, W = d['V']*1000@C, d['W']; skip = [i for i, n in enumerate(r.names) if n.split('_')[0] in ('UpperArm', 'LowerArm', 'Hand', 'Wing')]; keep = np.flatnonzero(W[:, skip].sum(1) < .01)[::4]; V, W = V[keep], W[keep]; say = []
    for n in ('PickUp', 'PutDown', 'Carry_Idle', 'Carry_Run', 'Carry_Climb', 'Carry_Slide', 'Climb', 'Slide'):
        Q = M.clip(r, n); out = []; hd = r.ix['Hold']; T = sorted({0, len(Q)-1, *range(0, len(Q), max(1, len(Q)//12))})
        if n in ('PickUp', 'PutDown') or n.startswith('Carry'):
            S_ = [(i, (rig.skin(r, *Q[i], V, W)-Q[i][1][hd])@Q[i][0][hd]) for i in T]
            for it in USE[k]:
                deep = 0; at = ''; near = []
                for i, q in S_:
                    s = np.max([-(q@e[:, :3].T+e[:, 3]).max(1) for e in hull[it]], 0); j = s.argmax()
                    if s[j] > deep: deep, at = s[j], r.names[W[j].argmax()]+' picture %d' % i
                    if {'PickUp': i >= M.GRAB*60, 'PutDown': i <= M.DROP*60}.get(n, True):
                        for a in 'RL':
                            if n in ('Carry_Climb', 'Carry_Slide') and (a == 'R') == (k == 'Mame'): continue
                            c = Q[i][0][r.ix['Hand_'+a]]@np.array([0, 8, -18.])+Q[i][1][r.ix['Hand_'+a]]; near.append(min((e[:, :3]@((c-Q[i][1][hd])@Q[i][0][hd])+e[:, 3]).max() for e in hull[it]))
                out.append('%s cut %.0f %s, hands %.0f..%.0f' % (it, deep, at, min(near), max(near)))
        if 'Climb' in n or 'Slide' in n:
            body = W[:, [r.ix[b] for b in r.names if b.split('_')[0] in ('UpperLeg', 'LowerLeg', 'Foot', 'Antenna')]].sum(1) < .01; Y = [rig.skin(r, *q, V[body], W[body]) for q in Q[::3]]; out.append('body reaches y %.0f (%s from %.0f)' % ((max(q[:, 1].max() for q in Y), 'rung', M.REACH-32) if 'Climb' in n else (max(q[np.abs(q[:, 0]) < 60, 1].max() for q in Y), 'pole', M.REACH-46)))
        say.append('%-11s%-12s' % (name, n)+' | '.join(out))
    return '\n'.join(say)
def room(name):
    """free space, in mm, between a figure with its thing and the edge of the openings it climbs or slides through"""
    import kettle, lantern
    r = rig.rig_of(name); k = r.kind; d = np.load(paths.W+'crew/'+name+'.npz'); V, W = d['V']*1000@C, d['W']; hd = r.ix['Hold']; things = {h.name: np.concatenate([p['m'].V for p in h.P])*(.8 if h.name in BIG else 1) for h in crew.cargo() if h.name in USE[k]}; say = []
    for n in ('Climb', 'Carry_Climb', *(('Slide', 'Carry_Slide') if k == 'Hotaru' else ())):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9); O = kettle.WAY if k == 'Mame' else lantern.WAY if 'Climb' in n else lantern.CHUTE
        for q in M.clip(r, n)[::2]:
            for a in [rig.skin(r, *q, V, W)]+([t@q[0][hd].T+q[1][hd] for t in things.values()] if n.startswith('Carry') else []): lo = np.minimum(lo, a.min(0)); hi = np.maximum(hi, a.max(0))
        free = (290-hi[1]-O[0], lo[0]-O[1], O[2]-290+lo[1], O[3]-hi[0]); say.append('%-13s%-12s room in the opening: beyond the rungs %.0f, left %.0f, behind %.0f, right %.0f%s' % (name, n, *free, '' if min(free) > 15 else '   TOO SMALL'))
    return '\n'.join(say)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: J = [ex.submit(moves, k) for k in rig.RIGS]+[ex.submit(cargo, n) for n in ('Mame_Azuki', 'Mame_Daizu', 'Hotaru_Yoi')]+[ex.submit(room, n) for n in ('Mame_Azuki', 'Mame_Edamame', 'Mame_Daizu', 'Hotaru_Yoi', 'Hotaru_Ake')]; print('\n'.join(j.result() for j in J))
