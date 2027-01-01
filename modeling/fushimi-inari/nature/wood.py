"""The real scene under an overcast sky from about the place of a photograph: wood.py <p07|between|slope> <out.npz> [w=640] [spp=16]; then pair.py-like: wood.py show <npz> <out.png> [ev=]"""
import sys,os,numpy as np; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_+'/render',H_+'/tex',H_]
PH=dict(p07='07_double_path',between='07_double_path',slope='16_entrance_crossroads')
if sys.argv[1]=='show':
    from PIL import Image; from beside import srgb,curve,lin
    z=np.load(sys.argv[2]); a=z['u'].astype(float); n=str(z['name']); k=dict(x.split('=') for x in sys.argv[4:]); ph=Image.open(H_+'/../work/fushimi-inari/refs/torii/%s.jpg'%PH[n]).convert('RGB'); h,w=a.shape[:2]; c=a[int(h*.90):,int(w*.3):int(w*.6)].reshape(-1,3); t=lin(np.array([158,157,160])/255.); g=np.geomspace(1e-5,60,6000); E=np.interp(t,curve(g),g)/np.median(c,0); E=E*float(k.get('ev',1)); print('gain',E.round(2)); im=Image.fromarray((srgb(curve(a*E)).clip(0,1)*255+.5).astype('u1')); q=ph.resize((w,int(ph.height*w/ph.width)),Image.LANCZOS) if n!='slope' else ph.crop((0,500,1280,1353)).resize((w,h),Image.LANCZOS); I=Image.new('RGB',(w*2+8,max(h,q.height))); I.paste(q,(0,0)); I.paste(im,(w+8,0)); I.save(sys.argv[3]); sys.exit()
from seat import seat; seat(6.5); import shots; from shots import *
k=dict(w=640,spp=16,threads=1); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); d=unit(A(.852,-.522,0)); c=A(190.1,-13.05); g=lambda x,y,z:A(x,y,float(ground([(x,y)])[0])+z)
V=dict(p07=dict(cam=g(*c,1.5),look=g(*c,1.5)+(d+A(0,0,.090))*5,mm=24,size=(1280,853)),between=dict(cam=g(195.2,-16.4,1.5),look=g(200.5,-21.4,1.0),mm=32,size=(1280,853)),slope=dict(cam=g(193.,-16.,1.6),look=g(203,-31.,1.9),mm=26,size=(1280,853)))[sys.argv[1]]
w=int(k['w']); h=int(w*V['size'][1]/V['size'][0]); WET['v']=.0; S=start(int(k['spp']),.05,int(k['threads']),w,h); S.render.use_simplify=True; S.cycles.texture_limit_render='1024'; S.cycles.diffuse_bounces=4; cam=V['cam']; near=cam[:2]; view(cam,V['look'],V['mm'],w); sky(0,40,cloud=14000.)
import glob
for n in ('land/near','land/far')+tuple('stone/'+os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/*.npz') if not any(q in f for q in ('/peb','/sett','lane','podium','court','upper','stairs_gate','stairs_inner'))): put(n)
LIT['v']='_off'; LIT['near']=45.; LIT['skip']=None; LIT['sun']=None
for n,r in (('torii',90),('strip',30),('props',60),('extra',60),('trees',140),('under',45),('leaves',20)): layout([n],near,r)
camera(cam,V['look'],V['mm']); o=sys.argv[2]; shoot(o+'.exr'); im=bpy.data.images.load(o+'.exr'); W,H2=im.size; u=np.empty(W*H2*4,'f4'); im.pixels.foreach_get(u); np.savez_compressed(o,u=u.reshape(H2,W,4)[::-1,:,:3].astype('f2'),name=sys.argv[1]); os.remove(o+'.exr'); print('saved raw')
