"""look-up pictures of the walls (aerial photos, only to read colours and window patterns): python3 fetch.py fronts|walls"""
import sys, os, glob, pickle, json, collections, numpy as np, urllib.request, ssl
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
DIR = WORK+'/facade/img'; os.makedirs(DIR, exist_ok=True)
url = {}
for l in open(DATA+'/urls.txt'):
    n, u = l.split()
    if n.startswith('bldg'): url.setdefault(n[5:13], []).append(os.path.dirname(u))
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def get(a):
    sq, path = a; f = DIR+'/'+os.path.basename(path)
    if os.path.exists(f): return 1
    for u in sorted(url[sq], key=lambda u: path[-9:-4] not in u):
        try:
            b = urllib.request.urlopen(u+'/'+path, timeout=40, context=ctx).read()
            if len(b) > 200: open(f, 'wb').write(b); return 1
        except Exception as e: err = e
    print('missing', sq, path, err); return 0
def area(r): return np.cross(r[1:-1]-r[0], r[2:]-r[0]).sum(0)/2
if __name__ == '__main__':
    F = fronts(); C = Course(); im = set(); want = {f['b'] for f in F}
    for p in glob.glob(DATA+'/bldg_*.pkl'):
        d = pickle.load(open(p, 'rb')); sq = os.path.basename(p)[5:13]
        for o in d['objs']:
            if sys.argv[1] == 'fronts' and o['id'] not in want: continue
            m = np.concatenate([q[3] for q in o['polys']]).mean(0)
            if sys.argv[1] == 'walls' and np.hypot(*(C.c-m[:2]).T).min() > 170: continue
            for q in o['polys']:
                if q[1] == 'WallSurface' and q[6] in d['tex'] and np.linalg.norm(area(q[3])) > 60: im.add((sq, d['tex'][q[6]][0]))
    print(len(im), 'pictures', flush=True)
    with ThreadPoolExecutor(6) as ex: print(sum(ex.map(get, sorted(im))), 'there')
