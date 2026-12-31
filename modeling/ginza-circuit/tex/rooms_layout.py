"""Cells of the sheet rooms.jpg (4096 x 4096): 4 x 4 large (1024 x 768) and 2 rows of 7 small (585 x 512). Writes rooms.json; never change the order."""
import os, json, numpy as np
from PIL import Image
from tx import OUT, srgb, smooth
BIG = [('jeweller', 'shop', 5.), ('bags', 'shop', 5.), ('shoes', 'shop', 5.), ('kimono', 'shop', 5.), ('stationery', 'shop', 5.), ('watches', 'shop', 5.), ('patisserie', 'cafe', 5.), ('books', 'shop', 5.), ('flowers', 'shop', 5.), ('dresses', 'shop', 5.), ('pianos', 'shop', 6.), ('coffee', 'cafe', 6.), ('depart', 'shop_big', 9.), ('gallery', 'shop_big', 6.), ('lobby', 'lobby', 8.), ('tailor', 'shop', 5.)]
SMALL = [('office_a', 'office', 6.), ('office_b', 'office', 6.), ('office_c', 'office', 8.), ('office_dark', 'office_dark', 6.), ('meeting', 'office', 5.), ('blinds', 'office', 5.), ('restaurant', 'cafe', 6.), ('bar', 'cafe', 5.), ('salon', 'shop', 5.), ('storage', 'store', 4.), ('home', 'home', 4.), ('tatami', 'cafe', 4.5), ('clinic', 'office', 5.), ('studio', 'office', 6.)]
PX = 4096; BW, BH = (4.8, 3.6), (3.2, 2.8)
def cells():
    out = {}
    for i, (n, k, d) in enumerate(BIG): out[n] = dict(x=(i % 4)*1024+2, y=(i//4)*768+2, W=1020, H=764, w=BW[0], h=BW[1], depth=d, kind=k)
    for i, (n, k, d) in enumerate(SMALL): out[n] = dict(x=(i % 7)*585+2, y=3072+(i//7)*512+2, W=581, H=508, w=BH[0], h=BH[1], depth=d, kind=k)
    return out
PROJ = 'pinhole camera on the axis of the opening, at distance = depth in front of the window plane, frustum through the four corners of the opening. A point at x, y (from the middle of the opening) and z metres behind the window is found at u = .5 + x/w * depth/(depth+z), v = .5 + y/h * depth/(depth+z)'
def write(info):
    """info: {name: dict(gain, light, ...)} is merged into what is there"""
    f = OUT+'/rooms.json'; old = json.load(open(f)) if os.path.exists(f) else {}; J = {}
    for n, c in cells().items():
        e = dict(sheet='rooms', file='rooms.jpg', zfile='rooms_z.jpg', uv=[round(c['x']/PX, 6), round(1-(c['y']+c['H'])/PX, 6), round((c['x']+c['W'])/PX, 6), round(1-c['y']/PX, 6)], w=c['w'], h=c['h'], depth=c['depth'], kind=c['kind'], light=[1., .85, .65], gain=4., proj='camera at distance = depth'); e.update({k: v for k, v in old.get(n, {}).items() if k in ('light', 'gain', 'mean')}); e.update(info.get(n, {})); J[n] = e
    J = {'_info': dict(px=[PX, PX], encoding='linear radiance = srgb_to_linear(pixel) * gain (1 = 100 cd/m2)', proj=PROJ, zfile='rooms_z.jpg, same layout, linear grey: 0 = window plane, 1 = depth (back wall); for relief parallax', light='mean colour of the light that leaves the window, same units')} | J if False else J
    json.dump(J, open(f+'.tmp', 'w'), indent=1); os.replace(f+'.tmp', f); json.dump(dict(px=[PX, PX], file='rooms.jpg', encoding='linear radiance = srgb_to_linear(pixel) * gain (1 = 100 cd/m2)', proj=PROJ, zfile='rooms_z.jpg: same layout at half size, linear grey, 0 = window plane, 1 = depth (back wall); for relief parallax', light='mean colour of the light that leaves the window, same units'), open(OUT+'/rooms_info.json', 'w'), indent=1)
def placeholder():
    at = np.zeros((PX, PX, 3), np.float32); az = np.ones((PX, PX), np.float32); info = {}
    for i, (n, c) in enumerate(cells().items()):
        W, H, w, h, D = c['W'], c['H'], c['w'], c['h'], c['depth']; X, Y = np.meshgrid(((np.arange(W)+.5)/W-.5)*w, (.5-(np.arange(H)+.5)/H)*h); s = np.minimum(np.minimum((w/2)/np.maximum(np.abs(X), 1e-6), (h/2)/np.maximum(np.abs(Y), 1e-6)), 2.); z = (s-1)*D; px, py = X*s, Y*s; back = s >= 1.999; flo = ~back & (py < -h/2+.01); cei = ~back & (py > h/2-.01)
        col = np.where(back[..., None], [.62, .55, .45], np.where(flo[..., None], [.22, .14, .08], np.where(cei[..., None], [.75, .73, .70], [.55, .48, .40]))); l = 1.2+1.2*np.exp(-((z-D*.6)/2)**2); strip = cei & (np.abs((np.abs(px)-w*.25)) < .12); warm = np.array([1., .80, .58]) if c['kind'] not in ('office', 'office_dark', 'store') else np.array([.95, 1., .95]); k = .15 if c['kind'] == 'office_dark' else 1.; L = col*l[..., None]*warm*k; L[strip] = np.array(warm)*6*k; shelf = back & (np.abs((py*2.2) % 1-.5) < .06); L[shelf] *= .4; g = 6.*k; at[c['y']-2:c['y']+H+2, c['x']-2:c['x']+W+2] = np.pad(L/g, ((2, 2), (2, 2), (0, 0)), 'edge'); az[c['y']-2:c['y']+H+2, c['x']-2:c['x']+W+2] = np.pad(z/D, 2, 'edge'); info[n] = dict(gain=g, light=[round(float(v), 3) for v in L.mean((0, 1))])
    Image.fromarray((np.clip(srgb(at), 0, 1)*255+.5).astype(np.uint8)).save(OUT+'/rooms.jpg', quality=85); Image.fromarray((np.clip(az, 0, 1)*255+.5).astype(np.uint8)).resize((PX//2, PX//2), Image.BOX).save(OUT+'/rooms_z.jpg', quality=88); write(info)
if __name__ == '__main__': placeholder()
