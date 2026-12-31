"""Quick check without light: probe.py out.png cams targets lens WxH name ...  (places as in view.py). Colours = kind of surface, reversed faces of these names magenta, reversed ground faces violet; prints which pieces show their back. PICK="3,5 4,5": what lies in these cells of an 8 x 8 grid. PAL=1: one colour for each piece and material, with a list."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import paths; import glob, bpy; from core import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from PIL import Image
C = Course(); GND = os.environ.get('GND', WORK+'/ground'); OUTD = WORK+'/structures'
NAMED = dict(red=(230, 40, 40), green=(40, 190, 60), blue=(60, 90, 240), yellow=(240, 220, 40), cyan=(40, 220, 230), pink=(250, 130, 200), orange=(250, 140, 30), purple=(150, 60, 210), white=(245, 245, 245), brown=(140, 90, 50), lime=(170, 250, 90), grey=(130, 130, 130), navy=(30, 40, 120), olive=(120, 130, 30)); COLS = list(NAMED); PAL_ = {}
def pt(t): v = [float(x) for x in t.lstrip('@').split(',')]; return np.array(v) if t[0] == '@' else C.pos(v[0], v[1], v[2])
def main(out, cams, tars, lens, size, names):
    P, T = [[np.asarray(pt(t), float).ravel() for t in x.split('|')] for x in (cams, tars)]; Q = np.array(P+T)[:, :2]; W_, H_ = [int(x) for x in size.split('x')]; G = np.load(OUT+'/ground.npz'); x0, y0 = float(G['x0']), float(G['y0']); pcs = {int(C.sd(np.array([p[:2]]))[0][0]//120)+k for p in P+T for k in (-1, 0, 1, 2)}; F = []
    for f in sorted(glob.glob(GND+'/*.npz')):
        k = os.path.basename(f)[:-4].split('_')
        if k[0] == 'terr': ok = np.abs(Q-np.array([x0+(int(k[1])+.5)*160, y0+(int(k[2])+.5)*160])).max(1).min() < 260
        else: ok = k[0] != 'far' and int(k[-1])%132 in pcs
        if ok: F.append((f, 0))
    F += [(OUTD+'/'+n+'.npz', 1) for n in names]; V, I, own, lab = [], [], [], []; o = 0
    for f, w in F:
        m = Mesh.load(f)
        for b, B in m.arrays().items():
            if b == 'leaf' and not w: continue
            p = B['pos']; V.append(p); I.append(B['tri']+o); o += len(p); own.append(np.full(len(B['tri']), w)); mt = np.ravel(B['mat'][B['tri'][:, 0]]); lab += [os.path.basename(f)[:-4]+':'+b+':'+m.names[k] for k in mt]
    V, I, own = np.concatenate(V).astype(float), np.concatenate(I), np.concatenate(own); t = BVHTree.FromPolygons(V.tolist(), I.tolist(), all_triangles=True); fn = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; ims = []
    for a, b in zip(P, T):
        d = (b-a)/np.linalg.norm(b-a); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); k = 18./float(lens); im = np.zeros((H_, W_, 3), 'u1'); bad = {}; pick = []
        for y in range(H_):
            for x in range(W_):
                v = d+r*k*(2*(x+.5)/W_-1)+u*k*(H_/W_)*(1-2*(y+.5)/H_); v /= np.linalg.norm(v); h = t.ray_cast(Vector(a), Vector(v), 900.)
                if h[2] is None: im[y, x] = (150, 190, 230); continue
                i = h[2]; pick.append((x, y, lab[i], [round(v, 1) for v in h[0]])) if os.environ.get('PICK') and (x*8//W_, y*8//H_) in [tuple(int(v) for v in p.split(',')) for p in os.environ['PICK'].split()] else 0; c = float(fn[i] @ v); s = .35+.65*abs(c)
                if os.environ.get('PAL'): PAL_.setdefault(lab[i], COLS[len(PAL_) % len(COLS)]); im[y, x] = np.array(NAMED[PAL_[lab[i]]])*s; continue
                if c > 1e-3: im[y, x] = np.array((255, 0, 255) if own[i] else (130, 60, 220))*s; bad[lab[i]] = bad.get(lab[i], 0)+1
                else: im[y, x] = (np.array((230, 200, 150)) if own[i] else np.array((120, 140, 100)) if ':leaf' in lab[i] or 'terr' in lab[i] or 'bank' in lab[i] else np.array((150, 150, 150)))*s
        if os.environ.get('PAL'): print({k: PAL_[k] for k in sorted(PAL_)})
        if pick: q = {}; [q.setdefault(l, []).append(p) for _, _, l, p in pick]; print({k: (len(v), v[len(v)//2], C.sd(np.array([v[len(v)//2][:2]]))) for k, v in q.items()})
        ims.append(im); print({k: n for k, n in sorted(bad.items(), key=lambda q: -q[1])[:9]}, flush=True)
    c = 2 if len(ims) > 1 else 1; R_ = Image.new('RGB', (W_*c, H_*((len(ims)+c-1)//c))); [R_.paste(Image.fromarray(x), (i%c*W_, i//c*H_)) for i, x in enumerate(ims)]; R_.save(out)
if __name__ == '__main__': main(*sys.argv[1:6], sys.argv[6:])
