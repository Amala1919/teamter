"""Build the car: python3 make.py [nopaint] -> work/ts010/TOYOTA_TS010/ (FBX, textures), its zip, and a GLB"""
import paths, pickle, sys, time, os, shutil
import parts, paint, livery, scene
from paths import W as WORK, FILE
AXLES = {'F': (parts.FY, parts.TF, parts.RF), 'R': (parts.RY, parts.TR, parts.RR)}
def one(l): p, w, k = parts.build(l); return p, w, k, livery.unwrap(paint, [(n, m) for n, (m, t) in p.items() if t == 'paint'])
if __name__ == '__main__':
    t = time.time(); L = {l: one(l) for l in (0, 1, 2)}; pickle.dump(L, open(WORK+'parts.pkl', 'wb')); print('parts', round(time.time()-t, 1)); scene.textures(); tex = scene.TEX+scene.MAT+'_Paint.png'
    if 'nopaint' not in sys.argv:
        p, w, k, u = L[0]; solids = [m for m, _ in p.values()]+[(m if s > 0 else m.mirror()).shift((s*h, y, r)) for e, (y, h, r) in AXLES.items() for m, _ in w[e].values() for s in (1, -1)]
        ao = livery.occlusion(u, solids) if 'noao' not in sys.argv else None; print('occlusion', round(time.time()-t, 1)); livery.bake(paint, u, tex, ao, [L[1][3], L[2][3]]); print('paint', round(time.time()-t, 1))
    scene.reset(); _, n = scene.car(L, AXLES, parts.COCKPIT, whole=('band_top',)); scene.export(); print('triangles', n, round(time.time()-t, 1)); print({f: os.path.getsize(scene.OUT+f) for f in os.listdir(scene.OUT) if '.' in f})
    if os.path.exists('readme_unity.txt'): shutil.copy('readme_unity.txt', scene.OUT+'README.txt')
    shutil.make_archive(WORK+FILE+'_Unity', 'zip', WORK, FILE)
