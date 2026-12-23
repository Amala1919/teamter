"""Build the car: python3 make.py -> work/crz-gt300/CRZ_GT300/ (FBX, textures) and CRZ_GT300.glb"""
import pickle, sys, time, os
import parts2, paint, scene
from paths import W as WORK
def one(l): p, w, k = parts2.build(l); return p, w, k, paint.unwrap([(n, m) for n, (m, t) in p.items() if t == 'paint'])
if __name__ == '__main__':
    t = time.time(); L = {l: one(l) for l in (0, 1, 2)}; pickle.dump(L, open(WORK+'parts.pkl', 'wb')); print('parts', round(time.time()-t, 1)); scene.textures()
    if 'nopaint' not in sys.argv:
        p, w, k, u = L[0]; from views import FY, RY
        solids = [m for m, _ in p.values()]+[(m if s > 0 else m.mirror()).shift((s*788, y, 355)) for m, _ in w.values() for s in (1, -1) for y in (FY, RY)]; ao = paint.occlusion(u, solids); print('occlusion', round(time.time()-t, 1)); paint.bake(u, scene.TEX+'CRZ_Paint.png', ao, [L[1][3], L[2][3]]); print('paint', round(time.time()-t, 1))
    scene.reset(); _, n = scene.car(L); scene.export(); print('triangles', n, round(time.time()-t, 1)); print({f: os.path.getsize(scene.OUT+f) for f in os.listdir(scene.OUT) if '.' in f})
    import shutil; shutil.copy('readme_unity.txt', scene.OUT+'README.txt'); shutil.make_archive(WORK+'CRZ_GT300_Unity', 'zip', WORK, 'CRZ_GT300')
