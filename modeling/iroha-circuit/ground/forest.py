"""where which tree stands -> out/forest.npz (pos, yaw, scale, kind, tier). Bare places are read from the aerial photo (scree, river bed, lake, town)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import paths; from core import *; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,map_coordinates
Image.MAX_IMAGE_PIXELS=None; C=Course(); G=np.load(OUT+'/ground.npz'); d=pickle.load(open(DATA+'/road.pkl','rb')); im=np.asarray(Image.open(DATA+'/photo.png').convert('RGB')).astype('f4')/255; n=2**d['z']; K=np.pi/180*6371000; KX=K*np.cos(np.radians(36.737))
def px(x,y): lo=139.514+x/KX; la=36.737+y/K; u=(lo+180)/360*n; v=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n; return (u-d['xs'][0])*256,(v-d['ys'][0])*256
lum=gaussian_filter(im.mean(2),3); sat=gaussian_filter(im.max(2)-im.min(2),3); blue=gaussian_filter(im[:,:,2]-im[:,:,0],4); hwm=np.maximum(C.hwL,C.hwR); T=cKDTree(C.c); R=np.random.default_rng(12)
Z=G['z'].astype(float); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step']); gy,gx=np.gradient(gaussian_filter(Z,1),st); sl=np.hypot(gx,gy); X1,Y1=x0+Z.shape[1]*st,y0+Z.shape[0]*st
def cells(size,lo,hi):
    """one point somewhere in every cell, in a ring lo..hi metres from the road's edge"""
    a=np.arange(x0+8,X1-8,size); b=np.arange(y0+8,Y1-8,size); A,B=np.meshgrid(a,b); P=np.c_[A.ravel(),B.ravel()]; D,i=T.query(P,distance_upper_bound=hi+10); P=P[np.isfinite(D)]; P=P+R.uniform(0,size,P.shape)*.92; D,i=T.query(P); D=D-hwm[i]; D=np.where(C.tunnel[i],50.,D); m=(D>=lo)&(D<hi); return P[m],D[m]
def grid(A,P): return map_coordinates(A,[(P[:,1]-y0)/st,(P[:,0]-x0)/st],order=1,mode='nearest')
out=[]
for tier,(size,lo,hi) in enumerate(((3.9,3.1,16.),(4.6,16.,60.),(6.2,60.,260.))):
    P,D=cells(size,lo,hi); u,v=px(P[:,0],P[:,1]); at=lambda A:map_coordinates(A,[v,u],order=1,mode='nearest'); L,Sa,Bl=at(lum),at(sat),at(blue); z=ground(P); s=grid(sl,P); bare=(L>.62)|((L>.5)&(Sa<.07))|(Bl>.03); town=(P[:,0]<-1330)&(z<1290)&(P[:,1]>-250)&(P[:,1]<470); keep=~bare&~(s>1.45)&~(town&(R.random(len(P))<.86)); keep&=R.random(len(P))<np.where(D<5,.62,.93)
    P,z,D,s,L,Sa=P[keep],z[keep],D[keep],s[keep],L[keep],Sa[keep]; g=np.sin(P[:,0]*.021+2*np.sin(P[:,1]*.013))+np.sin(P[:,1]*.027+1.7*np.sin(P[:,0]*.017)); r=R.random(len(P)); dark=(L<.24)&(Sa<.16)
    # 0 maple red 1 maple orange 2 beech 3 oak 4 birch 5 larch 6 cedar 7 bare 8 low bush
    hi_=(z-860)/440; pr=np.c_[.10+.10*(g>.7),.11+.08*(g>.4),.24-.06*hi_,.18-.05*hi_,.03+.12*hi_,.02+.09*(hi_>.6),np.where(dark,.55,.05),.03+.07*hi_,np.where(D<9,.28,.10)]; pr/=pr.sum(1)[:,None]; kind=(pr.cumsum(1)<r[:,None]).sum(1).clip(0,8); sc=np.clip(R.lognormal(0,.2,len(P)),.62,1.5)*np.where(s>1.,.75,1.)*np.where(D<5,.8,1); out.append(np.c_[P,z,R.uniform(0,2*np.pi,len(P)),sc,kind,np.full(len(P),tier),D]); print('tier',tier,len(P),'kinds',np.bincount(kind.astype(int),minlength=9).tolist())
A=np.concatenate(out); np.savez(OUT+'/forest.npz',pos=A[:,:3].astype('f4'),yaw=A[:,3].astype('f4'),scale=A[:,4].astype('f4'),kind=A[:,5].astype('u1'),tier=A[:,6].astype('u1'),dist=A[:,7].astype('f4'))
COL=np.array([[190,40,30],[225,110,35],[200,150,60],[165,85,45],[230,195,80],[220,170,60],[40,70,45],[150,140,130],[170,60,45]]); q=.35; m=Image.new('RGB',(int((X1-x0)*q),int((Y1-y0)*q)),(235,232,222)); a=np.asarray(m).copy(); i=((A[:,0]-x0)*q).astype(int); j=(a.shape[0]-1-(A[:,1]-y0)*q).astype(int); a[j.clip(0,a.shape[0]-1),i.clip(0,a.shape[1]-1)]=COL[A[:,5].astype(int)]; Image.fromarray(a).save(OUT+'/forest.png')
