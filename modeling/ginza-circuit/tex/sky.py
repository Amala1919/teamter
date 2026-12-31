"""Blue hour sky, 20 minutes after rain: sky.npy (1024 x 2048 x 3, float32, linear, 1 = 100 cd/m2) and sky.jpg + sky.json.
Row 0 = zenith, last row = nadir; column 0 looks to +x (east), columns run counter-clockwise (north = 1/4, west = 1/2)."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image
from tx import OUT, srgb, smooth, T
H, W = 1024, 2048; f4 = np.float32
el = (np.pi/2-(np.arange(H)+.5)/H*np.pi)[:, None]; az = ((np.arange(W)+.5)/W*2*np.pi)[None]; dx, dy, dz = np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.broadcast_to(np.sin(el), (H, W))
SUN = np.radians(202.); se = np.radians(-7.5); sv = np.array([np.cos(se)*np.cos(SUN), np.cos(se)*np.sin(SUN), np.sin(se)]); cosg = dx*sv[0]+dy*sv[1]+dz*sv[2]; daz = np.abs((az-SUN+np.pi) % (2*np.pi)-np.pi); e = np.degrees(np.maximum(el, 0)); E = np.broadcast_to(e, (H, W)); D = np.broadcast_to(np.degrees(daz), (H, W))
c = lambda *v: np.array(v, f4)
t = np.power(np.clip(E/90, 0, 1), .42)[..., None]; sky = c(.17, .245, .44)*(1-t)+c(.062, .138, .400)*t                        # horizon grey blue to zenith blue
w = np.exp(-(D/62)**2)[..., None]; sky = sky*(1+.55*w*np.exp(-E/40)[..., None])
glow = np.exp(-(D/40)**2)*np.exp(-(E/5.0)**1.15); mid = np.exp(-(D/52)**2)*np.exp(-((E-7)/7.5)**2); up = np.exp(-(D/60)**2)*np.exp(-((E-17)/11)**2); sky = sky+glow[..., None]*c(1.55, .66, .22)+mid[..., None]*c(.62, .42, .24)+up[..., None]*c(.10, .17, .20)
belt = np.exp(-((180-D)/70)**2)*np.exp(-((E-11)/7)**2); sky = sky+belt[..., None]*c(.055, .022, .045)                       # faint rose band opposite the sun
city = np.exp(-E/7.5)*(.75+.25*np.cos(az-np.radians(60))); sky = sky+city[..., None]*c(.115, .072, .042)
# broken clouds: a slab of low cloud marched through tileable 3D noise, and a thin high sheet that still catches red light
def vol(n, m, beta, seed):
    r = np.random.default_rng(seed); kx, ky, kz = np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n, np.fft.rfftfreq(m)*m; k = np.sqrt(kx[:, None, None]**2+ky[None, :, None]**2+(kz[None, None]*1.3)**2).astype(f4); a = np.where(k > 1.5, np.maximum(k, 1)**(-beta), 0)*np.exp(-(k/(n*.42))**4); q = np.fft.irfftn((r.standard_normal(k.shape)+1j*r.standard_normal(k.shape))*a, (n, n, m), axes=(0, 1, 2)).astype(f4); return q/q.std()
N1 = vol(192, 192, 3.15, 5); n1 = N1.shape[0]
def smp(x, y, z, s): return nd.map_coordinates(N1, [(x/s % 1)*n1, (y/s % 1)*n1, (z/s % 1)*n1], order=1, mode='grid-wrap')
def dens(x, y, z, lod=1.):
    h = (z-Z0)/(Z1-Z0); prof = np.clip(h/.18, 0, 1)*np.clip((1.02-h)/.55, 0, 1); b = smp(x, y, z, 9.5)+.50*smp(x+3, y-2, z*1.5, 3.1); d = smp(x, y, z, .95)+.5*lod*smp(x, y, z, .31); c = b*.92+.24*d*lod-.42+(prof-1)*1.55; return np.clip(c*1.7, 0, 1)
Z0, Z1, RE = 1.15, 2.05, 6371.; up = H//2; es = np.sin(np.maximum(el[:up], np.radians(.25))); ds = lambda h: np.sqrt((RE*es)**2+2*RE*h)-RE*es; t0, t1 = ds(Z0), ds(Z1); K = 44; LOD = np.clip(1.15-np.maximum(t1-t0, 0)/K/.42, .12, 1); T = np.ones((up, W), f4); acc = np.zeros((up, W, 3), f4); q = nd.gaussian_filter(np.random.default_rng(1).random((up, W)), 0).astype(f4); ux, uy, uz = dx[:up], dy[:up], np.broadcast_to(np.sin(el[:up]), (up, W)); EU, DU = E[:up], D[:up]
sx, sy = np.cos(SUN), np.sin(SUN); west = np.exp(-(DU/75)**2); fl = sky[:up]
for i in range(K):
    f = (i+q)/K; tt_ = t0+(t1-t0)*f; x, y = ux*tt_, uy*tt_; z = Z0+(Z1-Z0)*f; rho = dens(x, y, z, LOD); step = (t1-t0)/K; step = np.minimum(step, 1.2); a = 1-np.exp(-rho*step*9.)
    if i % 3 == 0: su = dens(x+sx*.16, y+sy*.16, z+.03)*.16+dens(x+sx*.45, y+sy*.45, z+.06)*.40; ab = dens(x, y, z+.22)*.22+dens(x, y, np.minimum(z+.5, Z1))*.25
    ls = np.exp(-su*6.)[..., None]; la = np.exp(-ab*5.)[..., None]; h = f[..., None]
    c_ = c(.040, .056, .100)+la*c(.062, .100, .205)+ls*(c(.030, .036, .058)+west[..., None]*c(.36, .20, .125))+(1-h)*c(.030, .019, .011)
    far_ = np.exp(-tt_/26.)[..., None]; c_ = c_*far_+fl*(1-far_)*.93; acc += (T*a)[..., None]*c_; T *= 1-a
ts = ds(8.); X8, Y8 = ux*ts, uy*ts; wx = .7*smp(X8, Y8, 0*X8, 21.); n8 = smp((X8+wx)*.35, Y8+wx, 0*X8+3, 26.)+.42*smp(X8*.4, Y8, 0*X8+1, 6.)+.22*smp(X8*.5, Y8, 0*X8+2, 1.7); ci = np.clip((n8-.15)/2.6, 0, 1)*.62; hc = c(.030, .034, .055)+fl*.95+(np.exp(-(DU/70)**2)*np.exp(-EU/30))[..., None]*c(.60, .24, .16)+np.exp(-EU/60)[..., None]*c(.05, .025, .04)
hi = fl*(1-ci[..., None])+hc*ci[..., None]; res = hi*T[..., None]+acc; res = nd.gaussian_filter(res, (.7, .7, 0), mode=('nearest', 'wrap', 'nearest')); sf = nd.gaussian_filter(res, (2.3, 1.1, 0), mode=('nearest', 'wrap', 'nearest')); w_ = (np.clip((50-EU)/25, 0, 1)*np.clip((1-nd.gaussian_filter(T, 2))*3, 0, 1))[..., None]; res = res*(1-w_)+sf*w_; out = sky.copy(); out[:up] = res
below = np.clip(-el/np.radians(4), 0, 1)[..., None]; hor = nd.gaussian_filter1d(out[H//2-14:H//2].mean(0, keepdims=True), 24, axis=1, mode='wrap'); out = np.where((el < 0)[..., None], hor*(1-below)**2+c(.030, .027, .026)*(1-(1-below)**2), out).astype(f4)
np.save(OUT+'/sky.npy', out); lum = out@c(.2126, .7152, .0722); gain = float(np.quantile(out, .9995)); a = srgb(out/gain); a = a+np.random.default_rng(0).uniform(-.5, .5, a.shape)/255
Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(OUT+'/sky.jpg', quality=92, subsampling=0)
json.dump(dict(file='sky.jpg', npy='sky.npy', px=[W, H], gain=round(gain, 4), encoding='linear radiance = srgb_to_linear(pixel) * gain; 1 = 100 cd/m2', layout='equirectangular, row 0 zenith, column 0 = +x east, columns counter-clockwise (north at 1/4)', sun_azimuth_deg=202, zenith=[round(float(v), 4) for v in out[:60].mean((0, 1))], mean_upper=[round(float(v), 4) for v in (out[:512]*np.cos(el[:512])[..., None]).sum((0, 1))/(np.cos(el[:512]).sum()*W)]), open(OUT+'/sky.json', 'w'), indent=1)
print('zenith', out[:40].mean((0, 1)), lum[:40].mean(), 'west horizon', lum[480:510, 1100:1200].mean(), 'east', lum[480:510, :50].mean(), 'gain', gain, os.path.getsize(OUT+'/sky.jpg')//1024, 'KB')
