"""An ordinary picture from where a visitor stands: see.py <out.jpg> x y yaw [up=1.5 pitch=2 mm=26 light=hiru|kumori w=800 spp=16 gb=7.5 far=70 trees=90 tall=0]   x, y in world metres; yaw 0 = east, counter-clockwise"""
import sys,os,math; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H+'/render',H+'/match',H+'/site',H]
k=dict(far=70.,up=1.5,pitch=2.,mm=26.,light='hiru',w=800.,spp=16.,gb=6.,thr=.05,tl=1024.,threads=3.,tall=0.,az=205.,el=38.,near=22.,trees=30.); out=sys.argv[1]; x,y,yaw=map(float,sys.argv[2:5]); k.update({a:(b if a=='light' else float(b)) for a,b in (q.split('=') for q in sys.argv[5:])})
from seat import seat; seat(k['gb'],'see '+os.path.basename(out)); import time; T=time.time()
from shots import *; import shots,survey,dev,glob
g=float(ground([(x,y)])[0]); c=A(x,y,g+k['up']); a,p=math.radians(yaw),math.radians(k['pitch']); look=c+10*A(math.cos(a)*math.cos(p),math.sin(a)*math.cos(p),math.sin(p)); W=int(k['w']); w,h=(round(W/1.5),W) if k['tall'] else (W,round(W/1.5))
s=dict(cam=lambda:c,look=lambda:look,mm=k['mm'],size=(w,h),f=5.6,focus=8.,light=k['light'],sky={} if k['light']=='kumori' else dict(az=k['az'],el=k['el']),near=k['near'],stone=34,strip=24); WET['v']=0.
S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=6; view(c,look,k['mm'],k['w'],.5); L_=dict(LIGHT[s['light']]); L_.update(s['sky']); sky(**L_); near=c[:2]
for n in ('land/near','land/far'): put(n)
for f in glob.glob(GEO+'/stone/*.npz'):      # only the floors round about
    n='stone/'+os.path.basename(f)[:-4]
    if any(q in n for q in('/peb','/sett')): continue
    z=np.load(f); p=[z[q] for q in z.files if q.endswith('.pos')]; p=np.concatenate(p)[:,:2] if p else np.zeros((1,2)); d=np.hypot(*(p[::max(1,len(p)//4000)]-near).T).min()
    if d<30: put(n)
LIT['v']='_off'; LIT['near']=18.; LIT['skip']=None; LIT['sun']=None
import rk; _g=rk.geo
for n,r in (('torii',32),('stone',20),('strip',14),('props',50),('extra',40),('approach',60),('halls',60),('precinct',60),('under',16),('leaves',12),('trees',k['trees'])):
    if os.path.exists(OUT+'/place_%s.json'%n): layout([n],near,r)
for h in HALLS:
    if os.path.exists(GEO+'/halls/%s.npz'%h) and np.hypot(*(HALLS[h]['at']-near))<k['far']: put('halls/'+h,at(h))
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(c,look,k['mm'],None,None,0)
try: small(int(k['tl']))
except Exception as e: print('small',e)
shoot(out+'.exr'); survey.write(dev.load(out+'.exr').astype(float),out); os.remove(out+'.exr'); print('picture %.0f s'%(time.time()-T))
