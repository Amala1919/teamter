"""The strips in a test tunnel set up like photograph 10 or 32, beside that photograph at the same scale.
side.py <p10|p32> <out.png> [box=x0,y0,x1,y1 in the photo] [l=full r=full (kind left, right)] [spp=] [fine=1.5] [zoom=2] [old=1 without strips]"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_+'/render',H_+'/match',H_]
from seat import seat; seat(2.5)
from rk import *; import importlib; from PIL import Image; from kit import plate,skin,block; from shapely.geometry import Polygon
q=importlib.import_module(sys.argv[1]); from fit import solve; NAME=dict(p10='10_lantern_fp',p32='32_peternel_2016')[sys.argv[1]]
k=dict(spp=24,fine=1.5,zoom=2,l='full',r='full',box=dict(p10=(300,540,960,853),p32=(200,420,900,853))[sys.argv[1]],threads=1,seed=1)
for x in sys.argv[3:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a in 'lr' else float(b)
f=WORK+'/tex/.nat_%s.npy'%sys.argv[1]; import pickle
if os.path.exists(f): C,Y=pickle.load(open(f,'rb'))
else: C,Y=solve(q.OBS,q.SIZE,q.F35,q.KN,q.G,verbose=0,**q.KW); pickle.dump((C,Y),open(f,'wb'))
W0,H0=q.SIZE; S=start(int(k['spp']),.03,int(k['threads']),int(W0*k['fine']),int(H0*k['fine'])); S.cycles.diffuse_bounces=6; S.render.use_simplify=True; S.cycles.texture_limit_render='2048'; sky(0,40,cloud=14000.); R=np.random.default_rng(int(k['seed']))
def fr(s,d=0.,back=False):
    p=Y.at([s],d)[0]; e=Y.at([s+.05],0)[0]-Y.at([s-.05],0)[0]; x=unit(e)*(-1 if back else 1); y=unit(np.cross(A(0,0,1),x)); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,y,np.cross(x,y),p; return M
L_=float(Y.S[-1])-.6; s=-1.4; i=0
while s<L_: M=fr(s); M[:3,2]=(0,0,1); M[:3,0]=unit(np.cross(M[:3,1],M[:3,2])); put('torii/s%d'%(i*7%16),M@turnz if 0 else M@place((0,0,-.01),-np.pi/2+R.normal(0,.02)),ins=int(R.integers(30))); s+=.155+R.uniform(.035,.07); i+=1
m=Mesh()
for d0,d1,lo,hi in ((-.383,.383,.25,.48),(.395,.555,.55,.9),(-.555,-.395,.55,.9)):
    s=-1.
    while s<L_:
        l=R.uniform(lo,hi); M=fr(s+l/2); t=np.linspace(s+.005,s+l-.005,5); P=np.r_[Y.at(t,d0),Y.at(t[::-1],d1)]; Q=(np.linalg.inv(M)@np.c_[P,np.ones(len(P))].T)[:2].T; Q=Q if Polygon(Q).exterior.is_ccw else Q[::-1]; M=M.copy(); M[:3,3]-=M[:3,2]*(.10+R.normal(0,.0015)); plate(m,Polygon(Q),.10,'granite_pave',.005,2,M=M,uv0=tuple(R.uniform(0,20,2)),back=False); s+=l
put(m,name='pave')
def ribbon(d,dz,mat): t=np.arange(-1.4,L_,.15); P=np.stack([Y.at(t,e)+(0,0,dz) for e in d],1); g=Mesh(); skin(g,P,mat,uv=np.stack(np.broadcast_arrays(np.array(d)[None,:],t[:,None]),-1),flip=True); put(g,name='r')
ribbon(np.linspace(-.6,.6,5),-.02,'soil'); [ribbon(d,-.10,'soil') for d in (np.linspace(.54,1.12,4),np.linspace(-1.12,-.54,4))]; [ribbon(d,-.03,'litter') for d in (np.linspace(1.10,4,8),np.linspace(-4,-1.10,8))]
for sd,kd in ((1,k['l']),(-1,k['r'])):
    t=np.arange(-1.3,min(L_,11),.01); o=Y.at(t,sd*.785); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; k_=0
    for j,s in enumerate(np.interp(np.arange(.25,u[-1],.5),u,t)):
        if kd!='none': k_=(k_+1+int(R.integers(5)))%6; put('plants/strip_%s_%s'%(kd,'abcdef'[k_]),fr(s,sd*.785,sd<0))
for j,s in enumerate(np.arange(-.2,min(L_,11),1.)): put('plants/crumbs_'+'abc'[j%3],fr(s,0,bool(j%2)))
g=Mesh(); c=Y.at([4.],0)[0]
for a in np.arange(0,2*np.pi,np.pi/8): p=[c+(9*np.cos(b),9*np.sin(b),z) for b,z in ((a,-2),(a+np.pi/8,-2),(a+np.pi/8,7),(a,7))]; g.add('solid',p,[(0,2,1),(0,3,2)],[(0,0),(3,0),(3,9),(0,9)],'moss',tint=(.45,)*3,nrm=unit(c-np.mean(p,0)))
put(g,name='wood'); camera(tuple(C.p),tuple(C.p+C.f),C.F/W0*36); cam=S.camera; X=np.eye(4); X[:3,0],X[:3,1],X[:3,2],X[:3,3]=C.r,C.u,-C.f,C.p; cam.matrix_world=Matrix(X.tolist()); cam.data.shift_y=(C.c[1]-H0/2)/W0
b=tuple(map(int,k['box'])); S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=b[0]/W0,b[2]/W0; S.render.border_min_y,S.render.border_max_y=1-b[3]/H0,1-b[1]/H0
o=sys.argv[2]; shoot(o+'.exr'); im=bpy.data.images.load(o+'.exr'); w,h=im.size; u=np.empty(w*h*4,'f4'); im.pixels.foreach_get(u); u=u.reshape(h,w,4)[::-1,:,:3]; os.remove(o+'.exr'); np.savez_compressed(o[:-4]+'.npz',u=u.astype('f2'),b=b,W=W0,name=NAME); print('saved raw',flush=True)
