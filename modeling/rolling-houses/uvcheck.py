"""Do the saved unwraps still fit the shapes? A changed shape needs its zone baked again."""
import bake, numpy as np
for m, z in (('kettle', 'ext'), ('kettle', 'int'), ('lantern', 'ext'), ('lantern', 'int'), ('crew', 'ext')):
    P = bake.pieces(m); I, same = bake.plan(P, z); d = np.load(bake.UV+'%s_%s.npz' % (m, z)); own = d['own']; a = {i for i in I if i not in same}; b = set(np.unique(own[:, 0]).tolist()); n = [i for i in a & b if own[own[:, 0] == i, 1].max() >= len(P[i]['m'].F)]; print(m, z, 'fits' if a == b and not n else 'BAKE AGAIN: %d pieces differ' % (len(a ^ b)+len(n)))
