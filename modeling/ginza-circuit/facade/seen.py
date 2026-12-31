"""which walls behind the fronts does a driver see: rays from the lap (needs embreex) -> work/facade/seen.json [[x y z  nx ny nz  hits  distance] ..], one row per triangle of back/near_*"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
FD = os.environ.get('FACADE', WORK+'/facade'); C = Course(); V, T, S, n = [], [], [], 0
for f in glob.glob(FD+'/fronts/*.npz')+glob.glob(FD+'/back/near*.npz')+glob.glob(WORK+'/landmark/*.npz'):
    for b, A in Mesh.load(f).arrays().items(): V.append(A['pos']); T.append(A['tri']+n); n += len(A['pos']); S.append(np.full(len(A['tri']), '/back/' in f and b == 'solid'))
V = np.concatenate(V).astype(float); T = np.concatenate(T); S = np.concatenate(S); E = V[T]; N = np.cross(E[:, 1]-E[:, 0], E[:, 2]-E[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
sc = rtcs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32), T.astype(np.int32)); H = np.zeros(len(T)); Z = np.full(len(T), 1e9)
for s in np.arange(0, C.N, 9.):
    p = C.pos(s, 0, 1.15); y = float(C.yaw(s)); a, b = np.meshgrid(np.radians(np.linspace(-62, 62, 200)), np.radians(np.linspace(-4, 40, 76))); D = np.c_[(np.cos(y+a)*np.cos(b)).ravel(), (np.sin(y+a)*np.cos(b)).ravel(), np.sin(b).ravel()].astype(np.float32)
    r = sc.run(np.repeat(p[None], len(D), 0).astype(np.float32), D, output=1); i = r['primID']; h = i >= 0; np.add.at(H, i[h], 1); np.minimum.at(Z, i[h], r['tfar'][h])
k = (H > 0)&S&(np.abs(N[:, 2]) < .3); json.dump(np.c_[E[k].mean(1), N[k], H[k], Z[k]].round(3).tolist(), open(FD+'/seen.json', 'w')); print(int(k.sum()), 'triangles', int(H[k].sum()), 'hits of', len(np.arange(0, C.N, 9.))*15200)
