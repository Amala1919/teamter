"""python3 look.py out.png layer...   proof sheet: each layer 1:1 under raking light, and 4 x 4 tiles from further away"""
import sys, numpy as np
from PIL import Image, ImageDraw
from tx import OUT, lin, srgb
def shade(a, n, L=(.75, .35, .56), sky=.45, wet=0.):
    L = np.array(L)/np.linalg.norm(L); N = n[..., :3]*2-1; N[..., 2] = np.sqrt(np.clip(1-N[..., 0]**2-N[..., 1]**2, 0, 1)); r = np.clip(n[..., 3], .05, 1); H = L+np.array([0, 0, 1.]); H /= np.linalg.norm(H); nl = np.clip(N@L, 0, 1); nh = np.clip(N@H, 0, 1); a2 = r**4; D = a2/(np.pi*(nh*nh*(a2-1)+1)**2); return a*(nl[..., None]*2.2+sky*(.5+.5*N[..., 2:3]))+.04*np.minimum(D*nl*.5, 8)[..., None]
def load(name):
    a = lin(np.asarray(Image.open(f'{OUT}/{name}_a.jpg'))/255.); q = np.asarray(Image.open(f'{OUT}/{name}_n.jpg'))/255.; m = np.asarray(Image.open(f'{OUT}/{name}_m.jpg').resize(a.shape[1::-1]))/255.; return a, np.dstack([q[..., 0], q[..., 1], q[..., 1]*0, q[..., 2]]), m
if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:]; tiles = []
    for n in names:
        a, q, m = load(n); k = 1.0/max(a.mean(), .10)*.28; s = shade(a, q)*(.4+.6*m[..., :1]); near = s[200:712, 200:712]; big = np.asarray(Image.fromarray((np.clip(srgb(s*k), 0, 1)*255).astype(np.uint8)).resize((160, 160), Image.BOX)); big = np.tile(big, (4, 4, 1))[:512, :512]
        im = Image.fromarray(np.hstack([(np.clip(srgb(near*k), 0, 1)*255).astype(np.uint8), big])); ImageDraw.Draw(im).text((8, 6), n, fill=(255, 255, 0)); tiles.append(np.asarray(im))
    if len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
    Image.fromarray(np.vstack([np.hstack(tiles[i:i+2]) for i in range(0, len(tiles), 2)])).save(out)
