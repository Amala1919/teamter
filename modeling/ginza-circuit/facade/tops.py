"""real height of the wall along each front (setbacks, stair towers) -> work/facade/tops.json: top (main part), hi, parts [[u0, u1, top], ...]"""
from rect import *
FD = os.environ.get('FACADE', WORK+'/facade'); F = fronts()+(json.load(open(FD+'/extra.json')) if os.path.exists(FD+'/extra.json') else []); objs = {}; w = {f['b'] for f in F}; out = {}
for p in glob.glob(DATA+'/bldg_*.pkl'): objs.update({o['id']: o for o in pickle.load(open(p, 'rb'))['objs'] if o['id'] in w})
for f in F:
    o = objs[f['b']]; p0, p1, n = [np.array(f[k]) for k in ('p0', 'p1', 'n')]; t = (p1-p0)/f['len']; N = max(12, int(f['len']/.25)); U = (np.arange(N)+.5)/N*f['len']; T = np.full(N, np.nan)
    for q in o['polys']:
        r = q[3]; a = area(r); l = np.linalg.norm(a)
        if l < 1 or abs(a[2]) > .5*l or a[:2]@n < .8*l or q[1] == 'BuildingInstallation': continue
        d = (r[:, :2]-p0)@n; u = (r[:, :2]-p0)@t
        if d.max() > 2 or d.min() < -1.2 or u.max() < .3 or u.min() > f['len']-.3: continue
        g = shapely.Polygon(np.c_[u, r[:, 2]]).buffer(0)
        for i, x in enumerate(U):
            c = g.intersection(shapely.LineString([(x, -5), (x, 300)]))
            if not c.is_empty: T[i] = np.nanmax([T[i], c.bounds[3]])
    ok = np.isfinite(T)
    if ok.sum() < N*.3: out[f['id']] = dict(top=f.get('top', f['z1']), hi=f['z1'], parts=[[0, f['len'], f.get('top', f['z1'])]]); continue
    T = np.interp(U, U[ok], T[ok]); R = []         # runs of equal height
    for i in range(N):
        if R and abs(T[i]-np.median(R[-1][2])) < 1.3: R[-1][1] = i+1; R[-1][2].append(T[i])
        else: R.append([i, i+1, [T[i]]])
    R = [[a, b, float(np.median(z))] for a, b, z in R]; st = f['len']/N
    while len(R) > 1:                        # narrow pieces join the neighbour that is nearer in height
        k = min(range(len(R)), key=lambda i: R[i][1]-R[i][0])
        c = [j for j in (k-1, k+1) if 0 <= j < len(R)]; j = min(c, key=lambda j: abs(R[j][2]-R[k][2]))
        if (R[k][1]-R[k][0])*st >= (1.2 if abs(R[j][2]-R[k][2]) > 8 else 2.4): break
        a, b = min(R[j][0], R[k][0]), max(R[j][1], R[k][1]); R[min(j, k)] = [a, b, R[j][2]]; del R[max(j, k)]
        i = 0
        while i < len(R)-1:
            if abs(R[i][2]-R[i+1][2]) < 1.3: big = R[i] if R[i][1]-R[i][0] > R[i+1][1]-R[i+1][0] else R[i+1]; R[i] = [R[i][0], R[i+1][1], big[2]]; del R[i+1]
            else: i += 1
    P = [[round(a*st, 2), round(b*st, 2), round(z, 2)] for a, b, z in R]; P[-1][1] = f['len']; m = max(P, key=lambda p: (p[1]-p[0])*(p[2]-f['z0'])); out[f['id']] = dict(top=m[2], hi=round(float(T.max()), 2), parts=P)
json.dump(out, open(FD+'/tops.json', 'w')); q = {k: v['parts'] for k, v in out.items() if len(v['parts']) > 1}; print(len(q), 'fronts in steps'); [print(k, v) for k, v in q.items()]
