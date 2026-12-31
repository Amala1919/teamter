"""Mountain, trees and light field of the Iroha course as small files for the page -> web/data/land/ + land.json (format: README.md here)"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import paths; from core import *; import gzip,shutil; from PIL import Image; from scipy.ndimage import gaussian_filter,zoom; from scipy.spatial import cKDTree
W=OUT+'/../web/data/land'; os.makedirs(W,exist_ok=True); J={}; C=Course(); G=np.load(OUT+'/ground.npz'); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step'])
def put(n,raw): b=gzip.compress(raw,9,mtime=0); open(W+'/'+n,'wb').write(b); return dict(file='land/'+n,bytes=len(b),raw=len(raw))
def grid(n,z,x0,y0,st):
    """heights as 16 bit numbers; stored: difference to left + below - below left (wraps round), low bytes first, then high bytes"""
    a,b=float(z.min()),float(z.max()); u=np.round((z-a)/(b-a)*65535).astype(np.uint16); p=np.zeros((u.shape[0]+1,u.shape[1]+1),np.uint16); p[1:,1:]=u; r=(p[1:,1:].astype(int)-p[1:,:-1]-p[:-1,1:]+p[:-1,:-1])%65536; J[n]=dict(put(n+'.bin',(r&255).astype('u1').tobytes()+(r>>8).astype('u1').tobytes()),w=z.shape[1],h=z.shape[0],x0=float(x0),y0=float(y0),step=float(st),zmin=a,zmax=b)
Z=G['z'].astype(float); H_,W_=Z.shape; X,Y=np.meshgrid(x0+np.arange(W_)*st,y0+np.arange(H_)*st); D=cKDTree(C.c[::3]).query(np.c_[X.ravel(),Y.ravel()])[0].reshape(Z.shape)
k=(H_-1)//2*2+1,(W_-1)//2*2+1; c=gaussian_filter(Z,.7)[::2,::2]; b=np.zeros_like(Z); i=np.arange(H_)/2; j=np.arange(W_)/2; i0=np.minimum(i.astype(int),c.shape[0]-1); j0=np.minimum(j.astype(int),c.shape[1]-1); i1=np.minimum(i0+1,c.shape[0]-1); j1=np.minimum(j0+1,c.shape[1]-1); u=(i-i0)[:,None]; v=(j-j0)[None]; b=(c[np.ix_(i0,j0)]*(1-v)+c[np.ix_(i0,j1)]*v)*(1-u)+(c[np.ix_(i1,j0)]*(1-v)+c[np.ix_(i1,j1)]*v)*u
t=np.clip((D-110)/50,0,1); Zq=Z*(1-t)+b*t; J['error_far']=round(float(np.abs(Zq-Z).max()),2); grid('terrain',Zq,x0,y0,st); q=np.clip(np.round(D/2),0,255).astype('u1'); J['near']=dict(put('near.bin',q[::4,::4].tobytes()),w=q[::4,::4].shape[1],h=q[::4,::4].shape[0],step=st*4,unit=2.)
d=np.load(OUT+'/../data/dem.npz'); fx,fy,A=d['fx'],d['fy'],d['far']; m=(np.abs(fx)<15000); n=(np.abs(fy)<15000); grid('far',A[np.ix_(n,m)].astype(float),fx[m][0],fy[n][0],fx[1]-fx[0])
def free(p):
    """plants outside the places that must stay clear (props/clear.json, structures/clear.json: list of corner lists)"""
    m=np.ones(len(p),bool)
    for c in [c for d in ('props','structures') if os.path.exists(f:=OUT+'/../%s/clear.json'%d) for c in json.load(open(f))]:
        if len(c)<3: continue
        c=np.asarray(c,float)[:,:2]; i=np.nonzero(m&(p[:,0]>=c[:,0].min())&(p[:,0]<=c[:,0].max())&(p[:,1]>=c[:,1].min())&(p[:,1]<=c[:,1].max()))[0]
        if len(i):
            x,y=p[i,0],p[i,1]; o=np.zeros(len(i),bool)
            for a,b in zip(c,np.roll(c,-1,0)):
                if a[1]!=b[1]: o^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
            m[i[o]]=False
    print('left out inside the clear places:',int((~m).sum()),'of',len(p)); return m
def plants(f,n,kinds):
    """10 bytes each: x, y (u16 over the box), z (u16, zmin..zmax of the box), yaw (u8), size (u8/100), kind (u8), tier (u8); sorted by squares of 80 m, start and number of every square in cells"""
    F=np.load(f); keep=free(F['pos']); F={k:F[k][keep] if len(F[k])==len(keep) else F[k] for k in F.files}; p=F['pos'].astype(float); lo,hi=p.min(0),p.max(0); q=80.; cx=((p[:,0]-lo[0])//q).astype(int); cy=((p[:,1]-lo[1])//q).astype(int); tier=F['tier'] if 'tier' in F else np.zeros(len(p),int); nx=cx.max()+1; o=np.lexsort((F['kind'],tier,cy*nx+cx)); key=(cy*nx+cx)[o]*8+tier[o]; w=np.clip(np.round((p[o]-lo)/(hi-lo)*65535),0,65535).astype('<u2'); r=np.zeros(len(p),dtype=[('p','<u2',3),('y','u1'),('s','u1'),('k','u1'),('t','u1')]); r['p']=w; r['y']=np.round(F['yaw'][o]%(2*np.pi)/(2*np.pi)*256).astype(int)%256; r['s']=np.clip(np.round(F['scale'][o]*100),1,255); r['k']=F['kind'][o]; r['t']=tier[o]
    u,s,c=np.unique(key,return_index=True,return_counts=True); cells=[[int(a//8%nx),int(a//8//nx),int(a%8),int(b),int(e)] for a,b,e in zip(u,s,c)]; B=r.view('u1').reshape(len(r),-1); J[n]=dict(put(n+'.bin',B.T.tobytes()),n=len(r),lo=lo.round(2).tolist(),hi=hi.round(2).tolist(),square=q,cells=cells,stride=B.shape[1],kinds=kinds)      # bytes stored column by column
P=OUT+'/../props'; K=json.load(open(P+'/kinds.json')) if os.path.exists(P+'/kinds.json') else {}
if os.path.exists(OUT+'/forest.npz'): plants(OUT+'/forest.npz','forest',K.get('forest',{}))
if os.path.exists(P+'/undergrowth.npz'): plants(P+'/undergrowth.npz','undergrowth',K.get('undergrowth',{}))
L=OUT+'/../light'
if os.path.exists(L+'/field.json'): im=Image.open(L+'/field.png'); a=np.asarray(im); J['field']=dict(json.load(open(L+'/field.json')),**put('field.bin',np.concatenate([a[:,:,i].ravel() for i in range(4)]).tobytes()))      # four planes one after the other, row 0 = north
json.dump(J,open(W+'/land.json','w'),separators=(',',':')); print({k:(v['bytes']//1000 if isinstance(v,dict) else v) for k,v in J.items()},'kB; land.json',os.path.getsize(W+'/land.json')//1000)
if '--check' in sys.argv:      # read the heights back
    for n,z in (('terrain',Zq),): q=J[n]; b=np.frombuffer(gzip.decompress(open(W+'/'+n+'.bin','rb').read()),'u1'); k=q['w']*q['h']; r=(b[:k].astype(np.int64)+256*b[k:].astype(np.int64)).reshape(q['h'],q['w']); u=np.cumsum(np.cumsum(r,0),1)%65536; print('largest height error after reading back %.4f m'%np.abs(q['zmin']+u/65535*(q['zmax']-q['zmin'])-z).max())
