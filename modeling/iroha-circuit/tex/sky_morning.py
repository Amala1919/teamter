"""Clear autumn morning, sun 13 deg high at compass 112: sky.npy, sky.jpg, sky.json (layout as in Ginza). Air by single + multiple scattering, thin ice clouds at 9 km. The sun's disc is not in the picture."""
import env, os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image
from tx import OUT, srgb, T
H, W = 1024, 2048; f4 = np.float32; EL, AZ = 13., 112.; RG, RT = 6360., 6460.; OBS = 1.0
se = np.radians(EL); sun = np.array([np.sin(np.radians(AZ))*np.cos(se), np.cos(np.radians(AZ))*np.cos(se), np.sin(se)])
bR = np.array([5.802, 13.558, 33.1])*1e-3; bO = np.array([.650, 1.881, .085])*1e-3; bM = 3.996e-3*1.55*np.array([.96, 1., 1.05]); aM = 4.4e-4*2.4*np.array([.8, 1., 1.3]); E0 = 1280*np.array([1.045, .985, .945])          # per km; sun outside the air, 1 = 100 cd/m2 sr
bH = np.array([1., 1., 1.])*.0105                                                                     # thin ground haze, 0.55 km thick
def med(h): r, m, o = np.exp(-h/8.), np.exp(-h/1.2), np.maximum(0, 1-np.abs(h-25)/15); z = np.exp(-np.maximum(h, 0)/.55); return r[..., None]*bR, m[..., None]*bM+z[..., None]*bH, m[..., None]*(bM+aM)+z[..., None]*bH*1.05+r[..., None]*bR+o[..., None]*bO
def far(h, mu, R): r = RG+h; d = r*r*(mu*mu-1)+R*R; return -r*mu+np.sqrt(np.maximum(d, 0))
def hits(h, mu): r = RG+h; return (mu < 0) & (r*r*(mu*mu-1)+RG*RG > 0)
hs, ms = 100*np.linspace(0, 1, 64)**2, np.linspace(-1, 1, 256)**3*.5+np.linspace(-1, 1, 256)*.5
def trans_lut():
    h, m = np.meshgrid(hs, ms, indexing='ij'); d = far(h, m, RT); n = 80; od = np.zeros((*h.shape, 3))
    for i in range(n): t = d*(i+.5)/n; q = np.sqrt((RG+h)**2+t*t+2*(RG+h)*m*t)-RG; od += med(np.maximum(q, 0))[2]*(d/n)[..., None]
    a = np.exp(-od); a[hits(h, m)] = 0; return a
TL = trans_lut()
def look(L, h, m): i = np.interp(h, hs, np.arange(64)); j = np.interp(m, ms, np.arange(256)); return np.stack([nd.map_coordinates(L[..., k], [i, j], order=1, mode='nearest') for k in range(3)], -1)
def ms_lut():
    hh, mm = 100*np.linspace(0, 1, 16)**2, np.linspace(-.3, 1, 28); r = np.random.default_rng(1); k = np.arange(96)+.5; ct = 1-2*k/96; ph = k*2.39996; D = np.stack([np.sqrt(1-ct*ct)*np.cos(ph), np.sqrt(1-ct*ct)*np.sin(ph), ct], -1); out = np.zeros((16, 28, 3))
    for a, h in enumerate(hh):
        for b, m in enumerate(mm):
            s = np.array([np.sqrt(1-m*m), 0, m]); g = hits(h, D[:, 2]); d = np.where(g, -(RG+h)*D[:, 2]-np.sqrt(np.maximum((RG+h)**2*(D[:, 2]**2-1)+RG**2, 0)), far(h, D[:, 2], RT)); th = np.ones((96, 3)); L2 = np.zeros((96, 3)); f = np.zeros((96, 3)); n = 24; dt = d/n
            for i in range(n): t = d*(i+.5)/n; p = D*t[:, None]+[0, 0, RG+h]; rr = np.linalg.norm(p, axis=1); q = np.maximum(rr-RG, 0); sR, sM, ex = med(q); ts = look(TL, q, p@s/rr); sc = sR+sM; st = np.exp(-ex*dt[:, None]); w = th*(1-st)/np.maximum(ex, 1e-9); L2 += w*sc*ts/(4*np.pi); f += w*sc/(4*np.pi)*1.; th = th*st
            p = D*d[:, None]+[0, 0, RG+h]; L2 += np.where(g[:, None], th*.10/np.pi*np.maximum(p@s/RG, 0)[:, None]*look(TL, np.zeros(96), p@s/RG), 0); L = L2.mean(0); F = (f*4*np.pi).mean(0); out[a, b] = L/(1-np.minimum(F, .95))
    return hh, mm, out
hh, mm, ML = ms_lut()
def msl(h, m): i = np.interp(h, hh, np.arange(16)); j = np.interp(m, mm, np.arange(28)); return np.stack([nd.map_coordinates(ML[..., k], [i, j], order=1, mode='nearest') for k in range(3)], -1)
hg = lambda c, g: (1-g*g)/(4*np.pi*(1+g*g-2*g*c)**1.5)
def air(dirs, dist=None, h0=OBS, n=64):
    """light scattered in along dirs (...,3) and what is left of the light from behind"""
    mu = dirs[..., 2]; d = far(h0, mu, RT) if dist is None else dist; c = dirs@sun; pR = 3/(16*np.pi)*(1+c*c); pM = .82*hg(c, .78)+.18*hg(c, .20); th = np.ones(dirs.shape); L = np.zeros(dirs.shape); u = (np.arange(n+1)/n)**2.2
    for i in range(n):
        a, b = d*u[i], d*u[i+1]; t = (a+b)/2; p = dirs*t[..., None]+[0, 0, RG+h0]; rr = np.linalg.norm(p, axis=-1); q = np.maximum(rr-RG, 0); sR, sM, ex = med(q); ts = look(TL, q, p@sun/rr); S_ = (sR*pR[..., None]+sM*pM[..., None])*ts+(sR+sM)*msl(q, p@sun/rr); st = np.exp(-ex*(b-a)[..., None]); L += th*S_*(1-st)/np.maximum(ex, 1e-9); th *= st
    return L*E0, th
el = np.pi/2-(np.arange(H)+.5)/H*np.pi; az = (np.arange(W)+.5)/W*2*np.pi; sa = np.arctan2(sun[1], sun[0])
ge = np.radians(np.r_[np.linspace(.05, 6, 28), np.linspace(6.6, 90, 84)]); da = np.radians(np.r_[np.linspace(0, 40, 60), np.linspace(41.5, 180, 70)]); A_, E_ = np.meshgrid(sa+da, ge); dg = np.stack([np.cos(E_)*np.cos(A_), np.cos(E_)*np.sin(A_), np.sin(E_)], -1); LG, _ = air(dg)
E, A = np.meshgrid(el[:H//2], az, indexing='ij'); D = np.abs((A-sa+np.pi) % (2*np.pi)-np.pi); ei, ai = np.interp(E, ge, np.arange(len(ge))), np.interp(D, da, np.arange(len(da))); sky = np.stack([np.exp(nd.map_coordinates(np.log(LG[..., k]), [ei, ai], order=1, mode='nearest')) for k in range(3)], -1); sky = nd.gaussian_filter(sky, (1.2, 1.2, 0), mode=('nearest', 'wrap', 'nearest'))
# ---- cirrus: fibres combed by the wind, in patches
d = np.stack([np.cos(E)*np.cos(A), np.cos(E)*np.sin(A), np.sin(E)], -1); hc = 8.2; r0 = RG+OBS; t = -r0*d[..., 2]+np.sqrt((r0*d[..., 2])**2+(RG+OBS+hc)**2-r0**2); wa = np.radians(28.); X, Y = d[..., 0]*t, d[..., 1]*t; X, Y = X*np.cos(wa)+Y*np.sin(wa), -X*np.sin(wa)+Y*np.cos(wa)
t1, t2 = T(64., 64., 2048, 5), T(180., 180., 1024, 9); fib = t1.noise(9., .30, 1.0, .10, 1.); fib2 = t1.noise(2.6, .16, .7, .10, 1.); pat = t2.noise(60., 1.5, .75, .45, 1.); wv = t2.blur(t2.noise(60., 9., 1.6), 5.); wv = wv/wv.std(); fB = t1.blur(fib, .55); fC = t1.blur(fib, 1.6); f2B = t1.blur(fib2, .4); rip = t1.noise(2.2, .10, .5, 1.6, .6)
def at(a, tl, x, y): return nd.map_coordinates(a, [((-y/tl.h) % 1)*tl.R, ((x/tl.w) % 1)*tl.R], order=1, mode='grid-wrap')
W1 = at(wv, t2, X, Y); W2 = at(wv, t2, X+61, Y+23); hook = Y+2.2*W1; xs = X+2*W2; ph = at(pat, t2, X+30, Y-52); k1, k2 = np.clip((t-11)/9, 0, 1), np.clip((t-24)/26, 0, 1); F1 = at(fib, t1, xs, hook)*(1-k1)+at(fB, t1, xs, hook)*k1; F1 = F1*(1-k2)+at(fC, t1, xs, hook)*k2; F2 = at(fib2, t1, xs*1.1, hook*1.2+7)*(1-k1)+at(f2B, t1, xs*1.1, hook*1.2+7)*k1; R1 = at(rip, t1, xs, hook)
lod = np.exp(-np.maximum(t-22, 0)/16); lof = np.exp(-np.maximum(t-55, 0)/40); body = np.clip((ph-.62+.42*F1*lof)/2.1, 0, 1)**1.6; tau = body*np.clip(.85+.30*F1*lof+.17*F2*lod, .1, 1.8)*.25; veil = np.clip((at(pat, t2, X*.5-70, Y*.5+20)+.3)/2.4, 0, 1)*.030; tau = tau+veil; slant = np.minimum(t/hc, 9.)
op = 1-np.exp(-tau*np.minimum(slant, 4.5)); c = d@sun; Ts = look(TL, np.full(1, OBS+hc), np.full(1, sun[2]+.012))[0]; pC = .62*hg(c, .86)+.38*hg(c, .32)+.012; amb = np.array([26., 34., 46.])*.50; cl = E0*Ts*(pC[..., None]*1.15)+amb+E0*Ts*.018
_, tv = air(np.stack([np.cos(ge), 0*ge, np.sin(ge)], -1), -r0*np.sin(ge)+np.sqrt((r0*np.sin(ge))**2+(r0+hc)**2-r0**2)); tv = np.stack([np.interp(E, ge, tv[:, k]) for k in range(3)], -1); up = sky+op[..., None]*tv*cl*.8-op[..., None]*sky*.18
# ---- below the horizon: valley haze going over to the mean colour of the autumn hills
out = np.zeros((H, W, 3), f4); out[:H//2] = up; hor = nd.gaussian_filter1d(up[H//2-10:].mean(0, keepdims=True), 20, axis=1, mode='wrap'); skyE = (up*(np.sin(E)*np.cos(E))[..., None]).sum((0, 1))*(np.pi/H)*(2*np.pi/W); sunE = E0*look(TL, np.full(1, OBS), np.full(1, sun[2]))[0]; hill = np.array([.070, .055, .040])*(skyE+sunE*sun[2]*.6)/np.pi; b = np.clip(-el[H//2:]/np.radians(22), 0, 1)[:, None, None]; out[H//2:] = hor*(1-b)**2+hill*(1-(1-b)**2)
np.save(OUT+'/sky.npy', out); lw = np.array([.2126, .7152, .0722]); lum = out@lw; gain = min(float(np.quantile(out, .9992)), 130.); a = srgb(out/gain)+np.random.default_rng(0).uniform(-.5, .5, out.shape)/255; Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(OUT+'/sky.jpg', quality=93, subsampling=0)
rd = lambda v, n=4: [round(float(x), n) for x in v]; L_ = float(sunE@lw)
json.dump(dict(file='sky.jpg', npy='sky.npy', px=[W, H], gain=round(gain, 4), encoding='linear radiance = srgb_to_linear(pixel) * gain; 1 = 100 cd/m2', layout='equirectangular, row 0 zenith, column 0 = +x east, columns counter-clockwise (north at 1/4)', sun=dict(compass_deg=AZ, elevation_deg=EL, dir=rd(sun, 5), dir_note='unit vector towards the sun, x east y north z up', irradiance=rd(sunE, 1), color=rd(sunE/sunE.max()), strength=round(float(sunE.max()), 1), strength_note='Blender sun light: colour = color, strength = strength; a white matt surface facing the sun then has the radiance irradiance/pi', angle_deg=.53, sky_irradiance_up=rd(skyE, 1)), sun_azimuth_deg=round(float(np.degrees(sa)) % 360, 2), zenith=rd(out[:60].mean((0, 1)), 3), mean_upper=rd((out[:512]*np.cos(el[:512])[:, None, None]).sum((0, 1))/(np.cos(el[:512]).sum()*W), 3), exposure_hint=dict(sunlit=round(.18*np.pi/(L_*.35+float(skyE@lw)*.8)/.18*.22, 5), note='factor on radiance before the film curve: mid grey in low sun; shade needs about 3 times as much')), open(OUT+'/sky.json', 'w'), indent=1)
print('sun E', sunE, 'sky E', skyE, 'zenith', out[:60].mean((0, 1)), 'horizon at sun', lum[470:505, int(sa % (2*np.pi)/2/np.pi*W)].mean(), 'opposite', lum[470:505, int((sa+np.pi) % (2*np.pi)/2/np.pi*W)].mean(), 'gain', gain, 'max', out.max(), os.path.getsize(OUT+'/sky.jpg')//1024, 'KB')
