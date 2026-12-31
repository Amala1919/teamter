"""build.py [name ...]: write the library (all, or the names given; * and ? match as in the shell, in quotes)"""
import sys, time, fnmatch
from geo import *
import circuit, importlib
MODS = ['circuit', 'street', 'trees', 'pit', 'big', 'extra']
def table():
    T = {}
    for m in MODS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m+'.py')): T.update(importlib.import_module(m).LIBF)
    return T
if __name__ == '__main__':
    T = table(); a = sys.argv[1:]; tot = 0; t0 = time.time()
    for n, f in T.items():
        if a and not any(fnmatch.fnmatchcase(n, x) for x in a): continue
        g = G(); f(g, 0); k = g.done(n, getattr(f, 'note', '')); tot += k; one = f'{LIB}/{n}@1.npz'
        k1 = 0
        if k > 280 or n.startswith('barrier'): g = G(True); f(g, 1); k1 = sum(g.count().values())
        if k > 1500 or n.startswith('barrier') or 0 < k1 < .7*k: g.done(n+'@1')
        elif os.path.exists(one): os.remove(one)
    print('total', tot, 'tris', round(time.time()-t0), 's'); print('missing sheet items:', sorted(MISSING)[:60])
