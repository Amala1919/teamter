"""What one sees past the edge of the made ground: the wooded mountain behind the shrine, the town of Fushimi with its houses, the plain and the hills round the basin -> geo/land/hills, geo/land/town
Heights: GSI elevation tiles (data/dem.npz); houses within 400 m from the city model (PLATEAU), further out drawn by lot. Materials `far:wood`, `far:town`, `far:field` fade into the sky with distance (render/mats.py)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from plan import *; from kit import grid_tri; import pickle,shapely; from scipy.ndimage import map_coordinates,gaussian_filter,zoom; from scipy.spatial import cKDTree
D=np.load(DATA+'/dem.npz'); R=np.random.default_rng(77); BOX=(-200.,440.,-150.,150.)
def height(q):
    """fine survey where there is one, the coarse one outside"""
    q=np.atleast_2d(q); z=np.full(len(q),np.nan)
    for n in ('dem5a_png','far'):
        x,y,Z=D[n+'_x'],D[n+'_y'],D[n]; o=np.argsort(x),np.argsort(y); x,y,Z=x[o[0]],y[o[1]],Z[o[1]][:,o[0]]; u=(q[:,0]-x[0])/(x[1]-x[0]); v=(q[:,1]-y[0])/(y[1]-y[0]); k=np.isnan(z)&(u>=0)&(v>=0)&(u<=len(x)-1)&(v<=len(y)-1); z[k]=map_coordinates(np.where(np.isnan(Z),-999,Z),[v[k],u[k]],order=1); z[z<-50]=np.nan
    return np.where(np.isnan(z),20.,z)
def inside(x,y,m=0.): return (x>BOX[0]+m)&(x<BOX[1]-m)&(y>BOX[2]+m)&(y<BOX[3]-m)
def wooded(q):
    """wood where the land is steep or high, houses and fields on the plain"""
    e=25.; sl=np.hypot(height(q+A(e,0))-height(q-A(e,0)),height(q+A(0,e))-height(q-A(0,e)))/(2*e); return (sl>.085)|(height(q)>72)
def grid(m,x,y,mat,f,skip):
    X,Y=np.meshgrid(x,y); q=np.c_[X.ravel(),Y.ravel()]; z,c=f(q); r,n=X.shape; T=grid_tri(r,n); cx=q[T].mean(1); T=T[~skip(cx)]
    if not len(T): return
    P=np.c_[q,z]; zg=z.reshape(r,n); gy,gx=np.gradient(zg,y,x); N=unit(np.c_[-gx.ravel(),-gy.ravel(),np.ones(len(q))]); u=np.unique(T); re=np.zeros(len(q),int); re[u]=np.arange(len(u)); m.add('solid',P[u],re[T],P[u][:,:2],mat,nrm=N[u],tint=c[u])
def crowns(q,z,cell=8.5,seed=1):
    """the roof of a wood: one dome per tree, each with its own green"""
    g=np.random.default_rng(seed); i=np.floor(q/cell).astype(int); best=np.full(len(q),-9.); col=np.zeros((len(q),3)); S=g.uniform(0,1,(256,256,5))
    for a in (-1,0,1):
        for b in (-1,0,1):
            k=i+A(a,b).astype(int); s=S[k[:,0]%256,k[:,1]%256]; c=(k+.15+.7*s[:,:2])*cell; r=cell*(.52+.28*s[:,2]); d=np.linalg.norm(q-c,axis=1)/r; h=r*.9*np.sqrt(np.clip(1-d*d,0,1))+6*s[:,3]; h=np.where(d<1,h,-5+3*s[:,3]); w=h>best; best=np.where(w,h,best); t=s[:,4:5]; green=np.where(t<.62,A(.030,.045,.018)*(.7+.9*s[:,2:3]),np.where(t<.86,A(.050,.066,.022),np.where(t<.95,A(.095,.080,.026),A(.115,.052,.022)))); col=np.where(w[:,None],green,col)
    return z+10.+best,col
def hills():
    m=Mesh()
    def near_wood(q): z=height(q); w=wooded(q); zc,c=crowns(q,z); return np.where(w,zc,z-.3),np.where(w[:,None],c,A(.10,.10,.085))
    grid(m,np.arange(-200,1000,4.),np.arange(-700,700,4.),'far:wood',near_wood,lambda c:inside(c[:,0],c[:,1],4.)|~wooded(c))      # the mountain itself, crowns one by one
    def mid(q):
        z=height(q); w=wooded(q); n=map_coordinates(NS,[q[:,1]/60%511,q[:,0]/60%511],order=1); zw=z+13+5*n; c=A(.036,.050,.021)*(1+.35*n[:,None])+A(.02,.008,0)*np.clip(n[:,None]-1,0,1); return np.where(w,zw,z-.4),np.where(w[:,None],c,A(.17,.165,.15)*(1+.15*n[:,None]))
    NS=gaussian_filter(np.random.default_rng(3).normal(0,1,(512,512)),1.2,mode='wrap'); NS/=NS.std()
    grid(m,np.arange(-1320,1660,16.),np.arange(-1000,976,16.),'far:wood',mid,lambda c:((c[:,0]>-200)&(c[:,0]<996)&(c[:,1]>-700)&(c[:,1]<696)&(wooded(c)|inside(c[:,0],c[:,1],16.)))|inside(c[:,0],c[:,1],16.))
    def out(q):
        d=np.linalg.norm(q,axis=1); z,c=mid(q); return z-d*d/(2*6371000*1.15),c
    grid(m,np.arange(-10340,9680,62.5),np.arange(-8980,10940,62.5),'far:wood',out,lambda c:(c[:,0]>-1290)&(c[:,0]<1630)&(c[:,1]>-970)&(c[:,1]<945))
    save('land/hills',m); return m
WALL=[(.62,.60,.55),(.52,.48,.42),(.70,.69,.66),(.42,.38,.33),(.58,.55,.52),(.30,.27,.25),(.66,.62,.54)]; TILE=[(.105,.11,.115),(.085,.09,.10),(.13,.125,.12),(.16,.12,.10),(.19,.19,.19),(.075,.08,.095)]
def house(m,P,z0,h,pitched,seed):
    """walls with rows of windows (drawn by the material from the metres in uv) and a hipped or a flat roof"""
    g=np.random.default_rng(seed); P=np.array(P); n=len(P); wc=A(*WALL[g.integers(len(WALL))])*g.uniform(.75,1.1); rc=A(*TILE[g.integers(len(TILE))])*g.uniform(.8,1.3); nx=np.roll(P,-1,0); l=np.linalg.norm(nx-P,axis=1); off=g.uniform(0,9); s=np.r_[0,np.cumsum(l)]+off
    V=[];U=[];N=[]
    for i in range(n): a,b=P[i],nx[i]; V+=[[*a,z0-2],[*b,z0-2],[*b,z0+h],[*a,z0+h]]; U+=[[s[i],-2],[s[i+1],-2],[s[i+1],h],[s[i],h]]; N+=[[(b-a)[1]/max(l[i],1e-6),-(b-a)[0]/max(l[i],1e-6),0]]*4
    k=4*np.arange(n); m.add('solid',np.array(V),np.r_[np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],np.array(U),'far:town',nrm=np.array(N),tint=wc)
    if pitched:
        r=np.array(shapely.Polygon(P).minimum_rotated_rectangle.exterior.coords)[:4]; e=np.linalg.norm(r[1]-r[0]),np.linalg.norm(r[2]-r[1]); r=r if e[0]>=e[1] else np.roll(r,-1,0); L,W=max(e),min(e); t,w=unit(r[1]-r[0]),unit(r[2]-r[1]); c=r.mean(0); o=.5; gable=g.random()<.6; rr=(L/2+o)*t if gable else (L/2-W/2*.9)*t; zt=z0+h+W/2*.42; q=np.array([c-t*(L/2+o)-w*(W/2+o),c+t*(L/2+o)-w*(W/2+o),c+t*(L/2+o)+w*(W/2+o),c-t*(L/2+o)+w*(W/2+o)]); za=z0+h-.15
        a,b,c_,d=[A(*p,za) for p in q]; e1,e2=A(*(c-rr),zt),A(*(c+rr),zt)
        for f in ((a,b,e2,e1),(c_,d,e1,e2),(b,c_,e2),(d,a,e1)):
            f=np.array(f); nn=unit(np.cross(f[1]-f[0],f[2]-f[0])); nn=nn if nn[2]>=-.01 else -nn; wall_=gable and len(f)==3; m.add('solid',f,np.array([[0,1,2],[0,2,3]] if len(f)==4 else [[0,1,2]]),f[:,:2]+500,'far:roof' if not wall_ else 'far:town',nrm=nn,tint=rc if not wall_ else wc)
    else:
        for t_ in shapely.constrained_delaunay_triangles(shapely.Polygon(P).buffer(0)).geoms: f=np.array(t_.exterior.coords)[:3]; m.add('solid',np.c_[f,np.full(3,z0+h-.4)],np.array([[0,1,2]]),f+500,'far:roof',nrm=(0,0,1),tint=A(.30,.30,.29)*g.uniform(.7,1.2))
def town():
    m=Mesh(); n=0; spots=[]
    for f in ('52353661','52353662','52353651'):
        for o in pickle.load(open(DATA+'/%s.pkl'%f,'rb'))['objs']:
            P=[p[3] for p in o['polys'] if p[0]==1 or p[0]==2]
            if o['kind']!='Building' or not P: continue
            V=np.concatenate(P); lo,hi=V[:,2].min(),V[:,2].max(); flat=[p for p in P if np.ptp(p[:,2])<.05 and p[:,2].max()<lo+.05]
            if not flat: continue
            p=max(flat,key=lambda p:shapely.Polygon(p[:,:2]).area); g=shapely.geometry.polygon.orient(shapely.Polygon(p[:,:2]).buffer(0) if shapely.Polygon(p[:,:2]).buffer(0).geom_type=='Polygon' else shapely.Polygon(p[:,:2]).convex_hull,1.).simplify(.15); c=np.array(g.centroid.coords[0]); u,v=[float(k[0]) for k in uv(c)]
            if g.area<12 or c[0]>42 and -130<c[1]<130 or -62<u<80 and abs(v)<40: continue      # the shrine itself is made by hand
            if c[0]>42 and wooded(c[None])[0]: continue
            h=float(hi-lo); st=int(o['attr'].get('storeysAboveGround') or 2); house(m,np.array(g.exterior.coords)[:-1],lo,min(h,45.),g.area<260 and h<12,n); n+=1; spots.append(c)
    print('houses of the city model',n); K=cKDTree(np.array(spots)); lim=(-420,720,-420,420)
    # outside: houses in blocks along the streets of the plain, larger and fewer with distance
    k=0
    for x0,x1,cell,keep in ((-1500,1100,13.,.62),(-4200,-1500,34.,.5)):
        X,Y=np.meshgrid(np.arange(x0,x1,cell),np.arange(-2600 if cell>20 else -1000,3400 if cell>20 else 1000,cell)); q=np.c_[X.ravel(),Y.ravel()]; q=q[(np.abs(np.mod(q[:,0],78)-39)<33)&(np.abs(np.mod(q[:,1],52)-26)<21)|(cell>20)]; q=q+R.normal(0,cell*.06,q.shape); ok=(R.random(len(q))<keep)&~wooded(q)&~((q[:,0]>lim[0])&(q[:,0]<lim[1])&(q[:,1]>lim[2])&(q[:,1]<lim[3]));  q=q[ok]; z=height(q)
        for p,z0 in zip(q,z):
            big=R.random()<.05; w,d=(R.uniform(.5,.85,2)*cell if not big else R.uniform(.9,1.9,2)*cell*(1 if cell>20 else 1.6)); h=R.uniform(5,8.5) if not big else R.uniform(10,31); a=.03+R.normal(0,.03); t=A(math.cos(a),math.sin(a)); s=A(-t[1],t[0]); dd=float(p@p)/(2*6371000*1.15); house(m,[p-t*w/2-s*d/2,p+t*w/2-s*d/2,p+t*w/2+s*d/2,p-t*w/2+s*d/2],z0-dd,h,not big and cell<20,100000+k); k+=1
    print('houses by lot',k); save('land/town',m)
if __name__=='__main__': hills(); town()
