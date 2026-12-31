"""the lap from eight points on the map: centre line every 5 m, width class, tunnels and bridges, aerial photo -> data/road.pkl, photo.png"""
import sys,os,pickle,math; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H0,'..','..','road-map')); import route,numpy as np
from PIL import Image
D=os.path.join(H0,'..','..','work','iroha-circuit','data'); os.makedirs(D,exist_ok=True)
C={'iroha':((36.722,139.488,36.752,139.540),16,[(36.7390,139.5270),(36.7350,139.5312),(36.7306,139.5265),(36.7325,139.5185),(36.7343,139.5050),(36.7394,139.4985),(36.7445,139.5070),(36.7438,139.5200),(36.7390,139.5270)])}
def smooth(v,k):
    n=len(v); q=np.r_[v[-k:],v,v[:k]]; return np.convolve(q,np.hanning(2*k+3)[1:-1]/np.hanning(2*k+3).sum(),'same')[k:k+n]
for k,(b,z,P) in C.items():
    n=route.Net(b); R=n.path(P); k0=math.pi/180*6371000; o=(b[1]+b[3])/2,(b[0]+b[2])/2; xy=lambda c:((c[0]-o[0])*k0*math.cos(math.radians(o[1])),(c[1]-o[1])*k0)
    A=np.array([R[0][0]]+[r[1] for r in R]); X=np.array([xy(c) for c in A]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; L=s[-1]; closed=np.linalg.norm(X[0]-X[-1])<1; u=np.arange(0,L,5.); G=np.c_[np.interp(u,s,A[:,0]),np.interp(u,s,A[:,1])]; H=np.array([n.height(*g) for g in G]); st=np.array([r[4]['state'] for r in R])[np.clip(np.searchsorted(s,u,'right')-1,0,len(R)-1)]; w=np.array([r[3] for r in R])[np.clip(np.searchsorted(s,u,'right')-1,0,len(R)-1)]
    bad=np.isnan(H)|np.isin(st,['トンネル','橋・高架','雪覆い']); H=np.interp(u,u[~bad],H[~bad],period=L); H=smooth(H,8); Y=np.array([xy(g) for g in G]); gr=np.abs(np.diff(smooth(H,4)))/5
    e=np.unique(np.round(A,6),axis=0); print(k,'closed',closed,'length m',round(L),'height',round(H.min(),1),round(H.max(),1),'steepest % (99)',round(np.percentile(gr,99)*100,1),'tunnel/bridge m',{q:int((st==q).sum()*5) for q in set(st)},'width classes',{q:int((w==q).sum()*5) for q in set(w)},'visited twice',len(A)-1-len(e))
    T=route.tiles('seamlessphoto','jpg',z,b); xs=sorted({q[0] for q in T}); ys=sorted({q[1] for q in T}); im=Image.new('RGB',(256*len(xs),256*len(ys))); [im.paste(Image.open(f),((q[0]-xs[0])*256,(q[1]-ys[0])*256)) for q,f in T.items()]; im.save(D+'/photo.png')
    # ground heights on a 10 m grid
    gx=np.arange(-xy((b[3],0))[0]*0+xy((b[1],0))[0],xy((b[3],0))[0],10.); gy=np.arange(xy((0,b[0]))[1],xy((0,b[2]))[1],10.); lo=o[0]+gx/(k0*math.cos(math.radians(o[1]))); la=o[1]+gy/k0; Z=np.array([[n.height(x,y) for x in lo] for y in la])
    pickle.dump(dict(road=np.c_[Y,H],width=w,state=st,gx=gx,gy=gy,lo=lo,la=la,Z=Z,xs=(xs[0],xs[-1]+1),ys=(ys[0],ys[-1]+1),z=z),open(D+'/road.pkl','wb'))
