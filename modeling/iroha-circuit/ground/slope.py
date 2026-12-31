"""the slope as meshes: strips that join road and hillside, terrain in squares of 160 m (finer near the road), mountains around -> work/iroha-circuit/ground/{bank,terr,far}_*.npz"""
import sys,os,glob; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.join(H,'..','..','work','iroha-circuit'); sys.path.insert(0,os.path.join(H,'..','..','ginza-circuit'))
from core import *; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
C=Course(); G=np.load(OUT+'/ground.npz'); W=OUT+'/../ground'; [os.remove(f) for k in ('bank','terr','far') for f in glob.glob(W+'/%s_*.npz'%k)]
Z=G['z'].astype(float); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step']); hw=np.maximum(C.hwL,C.hwR); op=~(C.tunnel|C.bridge); T=cKDTree(C.c[op]); hwo=hw[op]; rng=np.random.default_rng(3); cnt={}; PR=[0]
def noise(x,y,f): return np.sin(x*f*1.7+1.3*np.sin(y*f*2.3))*np.sin(y*f*1.9+1.1*np.sin(x*f*1.3))
def look(p,n):      # leaf litter with quiet changes of tone
    v=noise(p[:,0],p[:,1],.11)*.12+noise(p[:,0],p[:,1],.031)*.14+1.; return np.clip(np.c_[v,v*.97,v*.92],.4,1.6)
def save(m,name): m.save('%s/%s.npz'%(W,name)); k=name.split('_')[0]; cnt[k]=cnt.get(k,0)+sum(m.count().values())
def normals(V,F): f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,j],f) for j in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def mat(V,F,N): s=N[F].mean(1)[:,2]; return np.where(s<.60,1,0)      # steep: rock
def put(m,V,F):
    N=normals(V,F); k=mat(V,F,N); 
    for q,n in enumerate(('leaf_litter','rock')):
        f=F[k==q]
        if len(f): u,i=np.unique(f,return_inverse=True); steep=n=='rock'; ax=np.argmax(np.abs(N[u][:,:2]).mean(0)); uv=np.c_[V[u][:,1-ax],V[u][:,2]] if steep else V[u][:,:2]; m.add('solid',V[u],i.reshape(-1,3),uv,n,nrm=N[u],tint=look(V[u],N[u]))
# strips along the road
S=np.r_[np.arange(0,C.N,2.),float(C.N)]; kk=C.at('curv',S)
for key,sd in (('L',1),('R',-1)):
    h=C.at('hwL' if sd>0 else 'hwR',S); wa=np.interp(S,np.arange(C.N+1),np.r_[G['wall'+key],G['wall'+key][:1]]); on=wa>.3; lim=np.where(kk*sd>1/60.,1/np.maximum(kk*sd,1e-6)-.6,99.); D=[]; U=[]; hh=np.maximum(wa,.6); a=np.where(on,h+1.42+hh*.22+.3,h+2.15); ua=np.where(on,hh-.05,-.30); out=np.minimum(h+8.2,lim); a=np.minimum(a,np.maximum(out-.3,h+.3)); go=ground(C.pos(S,sd*out)[:,:2])-C.at('z',S)-.12
    for t in (0,.12,.3,.55,.8,1.): D.append(a+(out-a)*t); e=ua+(go-ua)*(t**.85); e=e+(.16*noise(S,sd*D[-1]*3,.35) if 0<t<1 else 0); g=ground(C.pos(S,sd*D[-1])[:,:2])-C.at('z',S)+.05; w=np.clip((D[-1]-h-2.3)/1.,0,1); U.append(np.where(~on&(g>e)&(0<t<1),e+(g-e)*w,e))      # flat land: strip on top of the terrain, not under its edge
    for p in range(int(np.ceil(C.N/120))):
        j=np.arange(p*60,min(p*60+61,len(S))); j=j[op[(S[j]%C.N).astype(int)]]; m=Mesh()
        for i in np.split(j,np.nonzero(np.diff(j)>1)[0]+1):
            if len(i)<2: continue
            V=np.concatenate([C.pos(S[i],sd*d[i])+np.c_[0*i,0*i,u[i]] for d,u in zip(D,U)]); n=len(i); F=[]; s_,d_=C.sd(V); s_=s_%C.N; ap=np.abs((np.tile(S[i],len(D))-s_+C.N/2)%C.N-C.N/2); other=(ap>30)&(np.abs(d_)<np.where(d_>0,C.at('hwL',s_),C.at('hwR',s_))+1.7)&(V[:,2]>C.at('z',s_)-.4)&(V[:,2]<C.at('z',s_)+12)&~C.tunnel[np.round(s_).astype(int)%C.N]; V[other,2]=C.at('z',s_)[other]-.4; PR[0]+=int(other.sum())      # another arm of the road: stay under it
            for c in range(len(D)-1): q=np.arange(n-1)+c*n; F+=[np.c_[q,q+1,q+1+n],np.c_[q,q+1+n,q+n]]
            F=np.concatenate(F); F=F if sd>0 else F[:,::-1]; put(m,V,F)
        if m.b: save(m,'bank_%s_%03d'%(key,p))
# squares
SQ=160.; nx,ny=int((Z.shape[1]-1)*st//SQ),int((Z.shape[0]-1)*st//SQ)
for j in range(ny):
    for i in range(nx):
        cx,cy=x0+(i+.5)*SQ,y0+(j+.5)*SQ; dist=T.query([cx,cy])[0]-SQ*.7; q=1 if dist<45 else 2 if dist<150 else 4 if dist<420 else 8; a=np.arange(0,int(SQ/st)+1,q); I,J=np.meshgrid(a+int(i*SQ/st),a+int(j*SQ/st)); X,Y=x0+I*st,y0+J*st; V=np.c_[X.ravel(),Y.ravel(),Z[J,I].ravel()]; n=len(a); k=np.arange(n*n).reshape(n,n); F=np.concatenate([np.c_[k[:-1,:-1].ravel(),k[:-1,1:].ravel(),k[1:,1:].ravel()],np.c_[k[:-1,:-1].ravel(),k[1:,1:].ravel(),k[1:,:-1].ravel()]])
        if q==1: d,o=T.query(V[:,:2]); F=F[~(d<hwo[o]+3.2)[F].any(1)]
        # skirt against cracks between squares of different fineness
        rim=np.r_[k[0,:],k[1:,-1],k[-1,-2::-1],k[-2:0:-1,0]]; b=len(V); V2=np.r_[V,V[rim]-[0,0,3.]]; r=np.arange(len(rim)); s=(r+1)%len(rim); K=np.r_[np.c_[rim[r],b+r,b+s],np.c_[rim[r],b+s,rim[s]]]
        if not len(F): continue
        m=Mesh(); put(m,V,F); used=np.isin(rim,F); K=K[np.r_[used&used[s],used&used[s]]]
        if q>1 or dist>0: m.add('solid',V2,K,V2[:,:2],'leaf_litter',nrm=np.r_[normals(V,F),normals(V,F)[rim]],tint=look(V2,None)); 
        save(m,'terr_%02d_%02d'%(i,j))
# mountains all round, from the 10 m data; the middle is left out
d=np.load(DATA+'/dem.npz'); fx,fy,A=d['fx'],d['fy'],d['far']; q=3; X,Y=np.meshgrid(fx[::q],fy[::q]); V=np.c_[X.ravel(),Y.ravel(),A[::q,::q].ravel()]; n1,n0=X.shape; k=np.arange(n0*n1).reshape(n1,n0); F=np.concatenate([np.c_[k[:-1,:-1].ravel(),k[:-1,1:].ravel(),k[1:,1:].ravel()],np.c_[k[:-1,:-1].ravel(),k[1:,1:].ravel(),k[1:,:-1].ravel()]]); lo=np.array([x0,y0])+60; hi=np.array([x0+nx*SQ,y0+ny*SQ])-60; ins=((V[:,:2]>lo)&(V[:,:2]<hi)).all(1); F=F[~ins[F].all(1)]; V[ins,2]-=25; r=np.hypot(V[:,0],V[:,1]); F=F[(r[F]<14500).all(1)]; ang=np.arctan2(V[:,1],V[:,0]); sec=((ang[F[:,0]]+np.pi)/(2*np.pi)*12).astype(int)%12
for g in range(12): m=Mesh(); f=F[sec==g]; u,i=np.unique(f,return_inverse=True); N=normals(V,F); m.add('solid',V[u],i.reshape(-1,3),V[u][:,:2],'forest_far',nrm=N[u],tint=look(V[u],None)); save(m,'far_%02d'%g)
print('triangles',cnt,sum(cnt.values()))
print('strip points kept under another arm of the road:',PR[0])
