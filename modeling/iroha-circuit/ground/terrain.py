"""the slope with the road cut into it: height grid, 2.5 m -> out/ground.npz (z ground, road height, kind 0 slope 1 road 2 shoulder, wall = height that a retaining wall must hold)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.join(H,'..','..','work','iroha-circuit'); sys.path.insert(0,os.path.join(H,'..','..','ginza-circuit'))
from core import *; from scipy.ndimage import map_coordinates,gaussian_filter
C=Course(); d=np.load(DATA+'/dem.npz'); lo=C.c.min(0)-420; hi=C.c.max(0)+420; st=2.5; x=np.arange(lo[0]//st*st,hi[0],st); y=np.arange(lo[1]//st*st,hi[1],st); X,Y=np.meshgrid(x,y)
f=lambda A,ax,ay,X,Y:map_coordinates(A,[np.interp(Y,ay,np.arange(len(ay))),np.interp(X,ax,np.arange(len(ax)))],order=1,mode='nearest')
Z=f(np.where(np.isnan(d['near']),1269.,d['near']),d['nx'],d['ny'],X,Y); Z=gaussian_filter(Z,1.); D0=Z.copy(); 
# walls that hold the slope: how much ground stands above the road two metres beyond the shoulder, on either side
S=np.arange(C.N); at=lambda P:f(D0,x,y,P[:,0],P[:,1]); wl={}
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mf
for k,sd in (('L',1),('R',-1)):
    w=(C.hwL if sd>0 else C.hwR)+1.5; c=np.minimum(at(C.c+C.n*(sd*(w+1.5))[:,None]),at(C.c+C.n*(sd*(w+4.))[:,None])-2.)-C.z; h=np.clip(c,0,4.6); h=np.where(h>.7,h,0); h=gf(mf(h,15,mode='wrap'),7,mode='wrap'); h=np.where(h<.5,0,np.ceil(h/.5)*.5); h[C.tunnel|C.bridge]=0
    a=np.nonzero(np.diff(np.r_[0,(h>0).astype(int),0]))[0].reshape(-1,2); [h.__setitem__(slice(p,q),0) for p,q in a if q-p<14]; wl[k]=h; print('wall',k,'m',int((h>0).sum()),'mean height',h[h>0].mean().round(2))
UB=np.full(Z.shape,1e9); LB=-UB; DN=np.full(Z.shape,1e9); ZN=np.zeros(Z.shape); WN=np.zeros(Z.shape); r=70.
for s in range(0,C.N,2):
    if C.tunnel[s]: continue
    c=C.c[s]; zr=C.z[s]; w=max(C.hwL[s],C.hwR[s])+1.5; i0,i1=[int(np.clip((c[0]+q-x[0])/st,0,len(x))) for q in (-r,r)]; j0,j1=[int(np.clip((c[1]+q-y[0])/st,0,len(y))) for q in (-r,r)]; sl=(slice(j0,j1),slice(i0,i1)); D=np.hypot(X[sl]-c[0],Y[sl]-c[1]); e=np.where(D<r,np.maximum(D-w,0),np.inf)
    dd=(X[sl]-c[0])*C.n[s,0]+(Y[sl]-c[1])*C.n[s,1]; UB[sl]=np.minimum(UB[sl],zr+np.where(e>0,np.where(dd>0,wl['L'][s],wl['R'][s]),0)+1.15*np.maximum(e-.4,0)); 
    if not C.bridge[s]: LB[sl]=np.maximum(LB[sl],zr-.8*e)
    m=D<DN[sl]; DN[sl][m]=D[m]; ZN[sl][m]=zr; WN[sl][m]=w
# bridges: the valley stays open under the deck; tunnels: at least .8 m of ground over the tube
BR=np.zeros(Z.shape,bool); BW=np.zeros(Z.shape); ZB=np.zeros(Z.shape); KB=np.zeros(Z.shape); DB=np.full(Z.shape,1e9); TU=np.full(Z.shape,-1e9); E_=lambda m:[(int(p),int(q)) for p,q in np.nonzero(np.diff(np.r_[0,m.astype(int),0]))[0].reshape(-1,2)]
def box(c,r): i0,i1=[int(np.clip((c[0]+q-x[0])/st,0,len(x))) for q in (-r,r)]; j0,j1=[int(np.clip((c[1]+q-y[0])/st,0,len(y))) for q in (-r,r)]; return slice(j0,j1),slice(i0,i1)
for a,b in E_(C.bridge):
    for s in range(a,b): sl=box(C.c[s],16.); D=np.hypot(X[sl]-C.c[s,0],Y[sl]-C.c[s,1]); m=(D<16)&(D<DB[sl])&(D<DN[sl]+.7); DB[sl][m]=D[m]; BR[sl][m]=True; BW[sl][m]=np.clip((D[m]-9)/7,0,1); ZB[sl][m]=C.z[s]; KB[sl][m]=min(s-a,b-1-s)
for a,b in E_(C.tunnel):
    for s in range(a+4,b-3): sl=box(C.c[s],15.); D=np.hypot(X[sl]-C.c[s,0],Y[sl]-C.c[s,1]); TU[sl]=np.maximum(TU[sl],np.where(D<14,C.z[s]+7.9-.8*np.maximum(D-4.2,0),-1e9))
bad=LB>UB; Z=np.where(bad,(LB+UB)/2,np.clip(Z,LB,UB)); own=(DN<WN)&~BR; ob=np.zeros(Z.shape,bool); Z=np.where(own&(LB>-1e8),np.minimum(ZN,1e9)-.06,Z); Z=np.where(BR,np.minimum(np.maximum(D0,ZB-1.2*KB),ZB-2.2)*(1-BW)+Z*BW,Z); Z=np.where(TU>-1e8,np.maximum(Z,TU),Z); hw=WN-1.5; kind=np.where(DN<hw,1,np.where(own,2,0)); gy,gx=np.gradient(Z,st); g=np.hypot(gx,gy)
np.savez(OUT+'/ground.npz',z=Z.astype('f4'),road=Z.astype('f4'),kind=kind.astype('u1'),x0=x[0],y0=y[0],step=st,dem=D0.astype('f4'),wallL=wl['L'],wallR=wl['R']); b=(DN<30)&~own
print('grid',Z.shape,'changed over 0.5 m %d m2'%(int((np.abs(Z-D0)>.5).sum())*st*st),'cut max',(D0-Z).max().round(1),'fill max',(Z-D0).max().round(1),'conflict cells',int((bad&~own).sum()),'slope beside road: median %.2f, 95%% %.2f, 99%% %.2f'%tuple(np.percentile(g[b],(50,95,99))))
from PIL import Image; l=np.array([-.6,.5,.62]); n=np.dstack([-gx,-gy,np.ones(Z.shape)]); n/=np.linalg.norm(n,axis=2)[:,:,None]; sh=np.clip((n@l),0,1)*.9+.1; im=np.repeat((sh*235)[:,:,None],3,2); im[kind==1]=(225,70,50); Image.fromarray(im[::-1].astype('u1')).save(OUT+'/terrain.png')
