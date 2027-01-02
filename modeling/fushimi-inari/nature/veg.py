"""How things grow: skeletons, wood with bark, leaves in bulk, pictures for the light versions. Used by trees.py, conifers.py, small.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
UP=A(0,0,1.)
RNG=np.random.default_rng
def ball(rs,n): return unit(rs.normal(0,1,(n,3)))
def quant(m):
    """short numbers, so that the files pack well"""
    for B in m.b.values():
        for k,q in (('pos',8192.),('nrm',127.),('uv',1024.),('tint',256.),('size',16.)): B[k]=[(np.round(v*q)/q).astype('f4') for v in B[k]]
    return m
def turn_right(m):
    """the few pinched faces that look away from their normals are turned"""
    for B in m.b.values():
        p=np.concatenate(B['pos']).astype(float); N=np.concatenate(B['nrm']); T=np.concatenate(B['tri']); f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); w=(f*N[T].mean(1)).sum(1)<0; T[w]=T[w][:,::-1]; B['tri']=[T]
    return m
def keep(name,m,**f):
    """swapped in whole, because others may be reading"""
    n='plants/_%d_%s'%(os.getpid(),name); save(n,turn_right(quant(m)),**f); [os.replace(GEO+'/%s.%s'%(n,x),GEO+'/plants/%s.%s'%(name,x)) for x in ('json','npz')]; print('   %.1f MB'%(os.path.getsize(GEO+'/plants/%s.npz'%name)/1e6),flush=True)
# ---------------------------------------------------------------- colours of leaves (linear, light and shadow left out)
def leaves_json(add=None):
    f=TEX+'/leaves.json'; q=json.load(open(f)) if os.path.exists(f) else {}
    P=dict(sugi=((0.048,0.088,0.035),.58,.26,(1.5,1.35,.5)),sugi_bronze=((.120,.090,.030),.62,.28,(1.5,1.2,.5)),sugi_dead=((.170,.088,.036),.8,.15,(1.3,1.1,.7)),
        hinoki=((.100,.190,.098),.56,.40,(1.5,1.45,.65)),hinoki_dead=((.20,.105,.04),.8,.15,(1.3,1.1,.7)),
        ever_new=((0.142,0.225,0.070),.46,.42,(1.5,1.5,.5)),kusu=((0.076,0.150,0.049),.47,.36,(1.65,1.6,.5)),kusu_old=((.42,.10,.022),.4,.42,(1.5,1.3,.6)),
        shii=((0.077,0.130,0.051),.52,.34,(1.65,1.55,.5)),kashi=((0.062,0.122,0.051),.48,.34,(1.65,1.6,.5)),hisa=((.056,.108,.040),.50,.30,(1.6,1.6,.5)),tsubaki=((.038,.086,.034),.40,.24,(1.7,1.7,.5)),shiro=((.066,.124,.060),.54,.36,(1.5,1.5,.6)),kashi_b=((.044,.098,.052),.48,.34,(1.5,1.6,.65)),kashi_w=((.092,.150,.046),.48,.38,(1.6,1.55,.45)),shii_b=((.056,.110,.058),.52,.34,(1.5,1.6,.6)),shii_w=((.102,.148,.049),.52,.38,(1.6,1.5,.45)),ever_old=((.38,.235,.05),.5,.35,(1.4,1.25,.6)),
        momiji_red=((.50,.030,.011),.46,.52,(1.55,1.5,.7)),momiji_orange=((.60,.135,.016),.46,.54,(1.45,1.5,.7)),momiji_gold=((.70,.33,.030),.48,.55,(1.3,1.35,.7)),momiji_green=((.20,.255,.030),.46,.52,(1.5,1.5,.5)),momiji_wine=((.25,.014,.012),.45,.45,(1.9,1.5,.8)),
        under=((0.047,0.100,0.042),.44,.30,(1.7,1.6,.5)),bamboo=((.145,.225,.045),.42,.45,(1.5,1.5,.5)),bamboo_old=((.46,.34,.12),.6,.40,(1.3,1.2,.7)),
        fern=((0.062,0.104,0.032),.78,.20,(1.5,1.5,.5)),fern_mid=((.110,.112,.033),.80,.20,(1.4,1.35,.5)),fern_old=((.150,.092,.042),.88,.10,(1.2,1.1,.7)),sasa=((0.073,0.155,0.041),.38,.38,(1.5,1.5,.45)),ivy=((0.043,0.105,0.033),.30,.28,(1.6,1.55,.45)),grass=((.105,.170,.035),.5,.42,(1.5,1.5,.45)),straw=((.42,.30,.14),.8,.30,(1.2,1.1,.8)),mossy=((.085,.130,.022),.85,.45,(1.5,1.5,.5)),
        lit_brown=((.235,.120,.050),.62,.22,(1.3,1.1,.7)),lit_red=((.205,.070,.028),.50,.22,(1.4,1.1,.7)),lit_grey=((.215,.165,.120),.72,.15,(1.2,1.1,.8)),lit_dark=((.105,.060,.032),.55,.12,(1.3,1.1,.7)),clod=((.050,.050,.050),.95,.0,(1.,1.,1.)),stalk=((.20,.10,.04),.6,.1,(1.2,1.1,.8)),stalk_red=((.34,.035,.018),.5,.15,(1.3,1.1,.8)))
    for k,(c,r,t,th) in P.items(): q[k]=dict({a:b for a,b in q.get(k,{}).items() if a in('file','px','alpha')},color=c,rough=r,trans=t,through=th,vary=.6 if 'momiji' in k else .7 if k in('kashi','shii','kusu','ever_new','hinoki','sugi','kashi_b','kashi_w','shii_b','shii_w','hisa','tsubaki','shiro') else 1.)
    if add: q.update(add)
    t=f+'.%d'%os.getpid(); json.dump(q,open(t,'w'),default=float); os.replace(t,f); return q
# ---------------------------------------------------------------- skeleton
class Skel:
    def __init__(s): s.p=[]; s.par=[]
    def path(s,pts,parent=-1):
        I=[]
        for q in pts: s.p.append(np.array(q,float)); s.par.append(parent); parent=len(s.p)-1; I.append(parent)
        return I
    def link(s,rs,targets,bal=.35,step=.3,wob=.05,lift=.3,low=.0,out=None):
        """joins coarse targets one after another: short way to the tree weighed against the long way to the root, so limbs fork as real ones do"""
        T=[np.array(t,float) for t in targets]
        while T:
            P=np.array(s.p); L=s.len_root(); D=np.array([np.linalg.norm(P-t,axis=1)+bal*L+4.*np.maximum(P[:,2]-t[2]+.1,0)+50*(P[:,2]<low) for t in T]); k,i=np.unravel_index(np.argmin(D),D.shape); t=T.pop(k); a=P[i]; d0=unit(a-P[s.par[i]]) if s.par[i]>=0 else UP; l=np.linalg.norm(t-a); n=max(2,int(l/step)); u=np.linspace(0,1,n+1)[1:,None]
            h=(t-a)*(1,1,0); d1=unit(unit(h+1e-6)*.8+unit(t-a)*.5+UP*.25); b=a+(d0*.55+unit(t-a)*.45)*l*.35; c=t-d1*l*.33+UP*lift*l*.12; Q=a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+t*u**3
            w=np.cumsum(rs.normal(0,wob*step,(n,3)),0)*3; w-=u*w[-1]; s.path(Q+w*np.sin(np.pi*u)**.5,i)
    def len_root(s):
        L=np.zeros(len(s.p))
        for i,q in enumerate(s.par):
            if q>=0: L[i]=L[q]+np.linalg.norm(s.p[i]-s.p[q])
        return L
    def grow(s,rs,att,D,di,dk,up=0.,keepdir=.35,wob=.12,iters=120,low=0.):
        """space colonisation: every free point pulls its nearest node; a point is used up when a branch comes near"""
        At=np.array(att,float); P=np.array(s.p); par=list(s.par); n0=len(P); fr=np.array([UP if q<0 else unit(P[i]-P[q]) for i,q in enumerate(par)]); ok=P[:,2]>=low; deg=np.zeros(len(P),int)
        for it in range(iters):
            if len(At)<3: break
            id_=np.nonzero(ok)[0]; d,i=cKDTree(P[id_]).query(At,distance_upper_bound=di if it>3 else 1e3); h=np.isfinite(d)
            if not h.any(): break
            i=id_[i[h]]; v=np.zeros((len(P),3)); np.add.at(v,i,unit(At[h]-P[i])); a=np.unique(i); a=a[deg[a]<5]
            if not len(a): break
            w=unit(unit(v[a])+fr[a]*keepdir+UP*up+rs.normal(0,wob,(len(a),3))); q=P[a]+w*D; dd,_=cKDTree(P).query(q); g=dd>D*.45; deg[a]+=1; a,w,q=a[g],w[g],q[g]
            if not len(a): continue
            P=np.r_[P,q]; fr=np.r_[fr,w]; par+=list(a); ok=np.r_[ok,np.ones(len(a),bool)]; deg=np.r_[deg,np.zeros(len(a),int)]; d,_=cKDTree(q).query(At); At=At[d>dk]
        s.p=list(P); s.par=par; return n0
    def finish(s,r0,tip,smooth=2):
        P=np.array(s.p); par=np.array(s.par); n=len(P); c=np.zeros(n); kids=[[] for _ in range(n)]
        for i in range(n):
            if par[i]>=0: kids[par[i]].append(i)
        for i in range(n-1,-1,-1):
            if not kids[i]: c[i]=1
            if par[i]>=0: c[par[i]]+=c[i]
        main=np.array([max(k,key=lambda j:c[j]) if k else -1 for k in kids])
        for _ in range(smooth): q=P.copy(); I=np.nonzero((main>=0)&(par>=0))[0]; q[I]=.5*P[I]+.25*(P[par[I]]+P[main[I]]); P=q
        e=np.log(max(c.max(),2))/np.log(r0/tip); R=tip*c**(1/e); l=np.zeros(n)
        for i in range(n):
            if par[i]>=0: l[i]=l[par[i]]+np.linalg.norm(P[i]-P[par[i]])
        R=np.maximum(R*(1.06-.36*l/max(l.max(),.1)),tip*.8); s.P,s.R,s.Par,s.main,s.kids,s.cnt=P,R,par,main,kids,c
        ch=[]
        for i in range(n):
            if par[i]<0 or main[par[i]]!=i:
                k=[par[i]] if par[i]>=0 else []; j=i
                while j>=0: k.append(j); j=main[j]
                ch.append(np.array(k))
        s.ch=ch; s.dir=np.array([unit(P[i]-P[par[i]]) if par[i]>=0 else UP for i in range(n)]); return s
# ---------------------------------------------------------------- wood
def noise2(rs,na,nz): return rs.uniform(-1,1,(max(3,na),max(4,nz)))
def sample(g,a,z): return map_coordinates(g,[np.mod(a,1.)*g.shape[0],z],order=3,mode='grid-wrap')
RELIEF=dict(sugi=(.040,.75,.009,1),hinoki=(.055,1.1,.008,1),kusu=(.055,.17,.015,2),shii=(.06,.45,.007,2),momiji=(.10,.9,.004,0),none=(.1,1.,.002,0))      # width of a strip, its length, depth, kind
def limb(m,P,R,mat,rs,kind='none',n=24,step=.10,flare=None,tint=(1,1,1),moss=.6,seam=0.,fine=None):
    """thick wood: smooth curve, bark that shows in the outline, buttress roots (flare=(strength, height, roots))"""
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from_=L[0]
    if fine: z0,sf=fine; cut=np.interp(z0,P[:,2],L) if P[-1,2]>z0 else L[-1]; t=np.r_[np.linspace(0,cut,max(2,int(cut/sf))),np.linspace(cut,L[-1],max(2,int((L[-1]-cut)/step)+1))[1:]]
    else: t=np.linspace(0,L[-1],max(3,int(L[-1]/step)+1))
    from scipy.interpolate import PchipInterpolator as I
    p=I(L,P)(t); r=I(L,R)(t); d=unit(np.gradient(p,axis=0)); a=np.zeros_like(d); a[0]=unit(np.cross(d[0],A(np.sin(seam),np.cos(seam),.01)))
    for i in range(1,len(d)): a[i]=unit(a[i-1]-d[i]*(a[i-1]@d[i]))
    b=np.cross(d,a); th=np.linspace(0,1,n+1)[:-1]; TH,Z=np.meshgrid(th,t); w,l,dep,knd=RELIEF[kind]; rm=max(r[:len(r)//3+1].mean(),.03); h=np.zeros_like(TH)
    g=noise2(rs,int(2*np.pi*rm/w),int(t[-1]/l)+4); g2=noise2(rs,int(2*np.pi*rm/w*2.1),int(t[-1]/l*2.3)+4); gb=noise2(rs,5,int(t[-1]/.6)+4); tw=.25*sample(noise2(rs,3,int(t[-1]/1.2)+4),TH,Z/1.2)
    s1=sample(g,TH+tw/np.maximum(g.shape[0],6),Z/l); s2=sample(g2,TH,Z/l*2.3)
    h=(s1*.6+s2*.4) if knd==0 else (1-2*np.abs(s1)**.8)*.7+s2*.35 if knd==2 else np.sign(s1)*np.abs(s1)**.6*.6+s2*.4
    sc=np.minimum(1.,r/.16)[:,None]; rad=r[:,None]*(1+.055*sample(gb,TH,Z/.6))+h*dep*sc
    if flare:
        F,fh,k=flare; z=p[:,2]-0.; e=np.exp(-np.maximum(z+.02,-.45)/fh)[:,None]; an=(np.arange(k)+rs.uniform(-.3,.3,k))/k; am=rs.uniform(.55,1.2,k); wd=rs.uniform(.035,.06,k)*1.05; lobe=sum(q*np.exp(-((np.mod(TH-c+.5,1)-.5)/v)**2) for c,q,v in zip(an,am,wd)); rad=rad*(1+F*np.minimum(e,1.7)*(.22+.78*lobe)*.62)
    ang=2*np.pi*th; N=a[:,None]*np.cos(ang)[None,:,None]+b[:,None]*np.sin(ang)[None,:,None]; Q=p[:,None]+N*rad[...,None]
    du=np.roll(Q,-1,1)-np.roll(Q,1,1); dv=np.gradient(Q,axis=0); nn=unit(np.cross(du,dv)); Q=np.concatenate([Q,Q[:,:1]],1); nn=np.concatenate([nn,nn[:,:1]],1); o=n+1; U=np.broadcast_to(np.linspace(0,2*np.pi*rm,o),(len(t),o)); V=np.broadcast_to(t[:,None],(len(t),o))
    ao=np.concatenate([h,h[:,:1]],1).ravel(); col=np.clip(.90+.16*ao,.7,1.1)[:,None]*np.asarray(tint,float); zz=Q[...,2].ravel(); nf=nn.reshape(-1,3); ms=moss*(1+1.6*np.exp(-np.maximum(zz,0)/.7)*(flare is not None))*(1+.5*np.clip(nf[:,1],-1,1)+.8*np.maximum(nf[:,2],0)); m.add('solid',Q.reshape(-1,3),grid_tri(len(t),o),np.stack([U,V],-1).reshape(-1,2),mat,nrm=nf,tint=col,size=np.c_[np.clip(ms,0,3),np.full(len(zz),.6)])
def rods(m,chains,mat,n=3,tint=(1,1,1),bucket='solid',point=True):
    """many thin round things at once: chains = [(points, radii), ...]"""
    if not chains: return
    K=np.array([len(c[0]) for c in chains]); P=np.concatenate([c[0] for c in chains]); R=np.concatenate([c[1] for c in chains]); k0=np.r_[0,np.cumsum(K)]; own=np.repeat(np.arange(len(K)),K); first=np.zeros(len(P),bool); first[k0[:-1]]=1; last=np.zeros(len(P),bool); last[k0[1:]-1]=1
    i=np.arange(len(P)); d=unit(P[np.where(last,i,i+1)]-P[np.where(first,i,i-1)]); ch=unit(P[k0[1:]-1]-P[k0[:-1]]); ref=np.where(np.abs(ch[:,2:])<.8,UP[None],A(1,0,0)[None])[own]; ref=ref+.01; a=unit(np.cross(d,ref)); b=np.cross(d,a); t=np.linspace(0,2*np.pi,n,endpoint=False)
    N=a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None]; Q=P[:,None]+N*R[:,None,None]; l=np.where(first,0,np.linalg.norm(P-P[np.where(first,i,i-1)],axis=1)); l=np.cumsum(l); l=l-l[k0[:-1]][own]; s=i[~last]; T=[]
    for j in range(n): x,y=s*n+j,s*n+(j+1)%n; T+=[np.c_[x,y,y+n],np.c_[x,y+n,x+n]]
    tt=np.asarray(tint,float); tt=np.repeat(tt,n,0) if tt.ndim==2 else tt
    m.add(bucket,Q.reshape(-1,3),np.concatenate(T),np.stack([np.broadcast_to(t*R[:,None]*1.,(len(P),n)),np.broadcast_to(l[:,None],(len(P),n))],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tt,size=(.5,.4))
def timber(m,s,mat,rs,kind,tint=(1,1,1),flare=None,moss=.5,q=1.,nmax=96,thick=.035,cut=0.,even=False):
    """all wood of a skeleton: thick chains with bark, thin ones in bulk; what is thinner than `cut` is left away"""
    thin={3:[],4:[],5:[],6:[]}
    for c in s.ch:
        r=s.R[c].copy(); p=s.P[c]
        if len(c)<2: continue
        if s.Par[c[0]]>=0 or len(c)>1 and c[0]!=0: r[0]=min(r[1]*1.35,r[0])
        if r.max()<cut: continue
        if cut: k=np.nonzero(r>=cut*.6)[0]; p,r=p[:k[-1]+2],r[:k[-1]+2]
        if len(p)<2: continue
        if r[1]>thick:
            j=np.nonzero(r>thick*.45)[0][-1]+1; j=max(j,2); n=int(np.clip(2*np.pi*r[0]/.026,9,nmax)*q); base=c[0]==0
            limb(m,p[:j+1] if j<len(p) else p,r[:j+1] if j<len(p) else r,mat,rs,kind,max(7,n),step=np.clip(r[1]*1.1,.07,.26)/q,flare=flare if base else None,tint=tint,moss=moss if base else moss*.7,fine=(2.6,.035/q) if base and not even else None)
            if j<len(p)-1: thin[6].append((p[j:],r[j:]))
        else:
            if len(p)>2 and p[:,2].min()<4.5 and q>.5:      # low branches: rounded, no corners
                t=np.arange(len(p)); u=np.linspace(0,len(p)-1,2*len(p)-1); from scipy.interpolate import CubicSpline as CS; p=CS(t,p)(u); r=np.interp(u,t,r)
            elif len(p)>3 and r[1]<.012: k=np.unique(np.r_[0,np.arange(1,len(p)-1,2),len(p)-1]); p,r=p[k],r[k]
            thin[5 if r[1]>.016 else 4 if r[1]>.008 else 3].append((p,r))
    for n,c in thin.items(): rods(m,c,mat,n if q>.5 else 3,tint)
# ---------------------------------------------------------------- leaves
def tpl(V,T,UV=None,tint=None):
    """template of one leaf: stalk end at 0, tip towards +y, face up +z, length 1"""
    V=np.array(V,float); T=np.array(T,int); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T[f[:,2]<0]=T[f[:,2]<0][:,::-1]; f[f[:,2]<0]*=-1; N=np.zeros_like(V); [np.add.at(N,T[:,k],f) for k in range(3)]; N=unit(N); UV=V[:,:2]*.5+(.5,0) if UV is None else np.array(UV,float)
    C=np.ones((len(V),3)) if tint is None else np.array(tint,float); u,T=np.unique(T,return_inverse=True); return dict(V=V[u],T=T.reshape(-1,3),N=N[u],UV=UV[u],C=C[u])      # only points that a triangle uses
def bend(V,droop=.15,fold=.1,twist=0.,wave=0.,y0=0.):
    """z added to flat outline points: droops towards the tip, folds along the middle rib, twists"""
    V=np.array(V,float); y=np.maximum(V[:,1]-y0,0); z=-droop*y*y+fold*np.abs(V[:,0])+twist*V[:,0]*y+wave*np.sin(y*9)*np.abs(V[:,0]); return np.c_[V[:,0],V[:,1]-.25*droop*droop*y**3,z]
def blade(w,st,stalk=0.,edge=None,**b):
    """oval leaf: st=[(y, half width share), ...] between foot and tip, rib in the middle; w = width/length of the blade"""
    V=[(0,stalk)]; l=1-stalk; T=[]; C=[1.]
    for y,x in st: V+=[(-x*w/2,stalk+y*l),(0,stalk+y*l),(x*w/2,stalk+y*l)]; C+=[edge or 1.,1.,edge or 1.]
    V.append((0,1.)); C.append(edge or 1.); n=len(st); e=len(V)-1; T+=[(0,2,1),(0,3,2)]
    for i in range(n-1): a=1+3*i; T+=[(a,a+1,a+4),(a,a+4,a+3),(a+1,a+2,a+5),(a+1,a+5,a+4)]
    a=1+3*(n-1); T+=[(a,a+1,e),(a+1,a+2,e)]; V=bend(V,y0=stalk,**b)
    if stalk: k=len(V); V=np.r_[V,[(-.010,0,0),(.010,0,0),(0,stalk+.02,0)]]; T.append((k,k+1,k+2)); C+=[1.2]*3
    return tpl(V,T,UV=np.c_[np.clip(V[:,0]/w*.94+.5,0,1),np.clip(V[:,1],0,1)],tint=np.array(C)[:,None]*np.ones(3))
def maple(lobes=7,fine=0,stalk=.45,rs=None,droop=.25,cup=.0,curl=0.,L=(1.,.92,.70,.36),serr=.0):
    """leaf of Acer palmatum; length 1 = from stalk foot of the blade to the middle tip. fine 0: one triangle a lobe, 1: kite lobes, 2: lance-shaped lobes with teeth"""
    a=np.radians([0,37,76,118])[:(lobes+1)//2]; an=np.r_[-a[:0:-1],a]; ln=np.r_[L[len(a)-1:0:-1],L[:len(a)]]
    if rs is not None: ln=ln*rs.uniform(.86,1.08,len(ln)); an=an+rs.normal(0,.05,len(an))
    V=[(0,0)]; T=[]; nt=[]; e=np.radians(22); edge=[an[0]-e*1.3]+list((an[1:]+an[:-1])/2)+[an[-1]+e*1.3]; nr=[.13]+[.30*min(ln[i],ln[i+1])+.05 for i in range(len(an)-1)]+[.13]
    for t,r in zip(edge,nr): nt.append(len(V)); V.append((np.sin(t)*r,np.cos(t)*r))
    for i,(t,l) in enumerate(zip(an,ln)):
        d=A(np.sin(t),np.cos(t)); s=A(np.cos(t),-np.sin(t)); p,q=nt[i],nt[i+1]
        if fine==-2: V.append(d*l); T+=[(p,len(V)-1,q)]+([(nt[0],nt[len(an)//2],nt[-1])] if i==0 else [])      # one triangle a lobe and one in the middle: for leaves high up
        elif fine<=0: V.append(d*l); T+=[(p,len(V)-1,q)]+([(0,p,q)] if fine==0 or 0<i<len(an)-1 else [])
        elif fine==1: k=len(V); hw=.095*l+.02; V+=[d*l*.55-s*hw,d*l*.55+s*hw,d*l]; T+=[(0,p,k),(0,k,k+1),(0,k+1,q),(k,k+2,k+1)]
        else:
            k=len(V); S=[(.40,.105),(.56,.105),(.72,.072),(.86,.032)]
            for y,w in S: V+=[d*l*y-s*(w*l+.012),d*l*y,d*l*y+s*(w*l+.012)]
            V.append(d*l); T+=[(0,p,k),(0,k,k+1),(0,k+1,k+2),(0,k+2,q)]
            for j in range(3): a0=k+3*j; T+=[(a0,a0+1,a0+4),(a0,a0+4,a0+3),(a0+1,a0+2,a0+5),(a0+1,a0+5,a0+4)]
            a0=k+9; T+=[(a0,k+12,a0+1),(a0+1,k+12,a0+2)]
            if serr:
                for j in range(1,4): b0=k+3*j; V[b0]=V[b0]-s*serr*(j%2); V[b0+2]=V[b0+2]+s*serr*(j%2)
    V=np.array(V,float); r=np.linalg.norm(V,axis=1); ph=rs.uniform(0,6.28) if rs is not None else 0; th=np.arctan2(V[:,0],V[:,1]); z=-droop*r*r+cup*r+curl*r*r*np.sin(2*th+ph); V=np.c_[V*(1-.2*abs(droop)*r[:,None]),z]; V[:,1]+=stalk
    if stalk: k=len(V); V=np.r_[V,[(-.012,0,-.02),(.012,0,-.02),(0,stalk+.02,0)]]; T.append((k,k+1,k+2))
    return tpl(V,T,UV=np.c_[V[:,0]*.5+.5,(V[:,1]-stalk+.40)*.6])
class Foliage:
    """leaves in bulk: every leaf has a place, a direction, a face and a size"""
    def __init__(s): s.L=[]
    def add(s,mat,T,O,d,n,size,tint): s.L.append((mat,T if isinstance(T,list) else [T],np.asarray(O,float),unit(np.asarray(d,float)),np.asarray(n,float),np.broadcast_to(np.asarray(size,float),len(O)),np.broadcast_to(np.asarray(tint,float),(len(O),3))))
    def count(s): return sum(len(l[2]) for l in s.L)
    def build(s,m,rs,bucket='leaf'):
        for mat,Ts,O,d,n,sz,ti in s.L:
            if not len(O): continue
            x=unit(np.cross(d,n)); z=np.cross(x,d); w=rs.integers(0,len(Ts),len(O))
            for k,t in enumerate(Ts):
                i=np.nonzero(w==k)[0]
                if not len(i): continue
                f=lambda Q,u: u[i][:,None]*0+Q[None,:,0:1]*x[i][:,None]+Q[None,:,1:2]*d[i][:,None]+Q[None,:,2:3]*z[i][:,None]
                P=O[i][:,None]+f(t['V'],O)*sz[i][:,None,None]; N=f(t['N'],O); v=len(t['V']); T=(t['T'][None]+np.arange(len(i))[:,None,None]*v).reshape(-1,3); C=(ti[i][:,None]*t['C'][None]).reshape(-1,3); m.add(bucket,P.reshape(-1,3),T,np.tile(t['UV'],(len(i),1)),mat,nrm=N.reshape(-1,3),tint=np.clip(C,.2,1.7))
def tone(rs,n,val=.13,hue=.07):
    """tint per leaf: brightness, and green to yellow"""
    v=np.exp(rs.normal(0,val,n)); h=rs.normal(0,hue,n); return np.clip(np.c_[v*(1+1.3*h),v*(1+.3*h),v*(1-1.2*h)],.6,1.45)
def twigs(rs,O,D,num,length,spread=.9,up=.25,out=None):
    """short shoots from nodes: origin, direction, length, sag"""
    k=np.repeat(np.arange(len(O)),num); n=len(k); d=unit(D[k]+ball(rs,n)*spread+UP*up+(0 if out is None else out[k])); return k,O[k],d,length*rs.uniform(.6,1.25,n)
def along(rs,o,d,l,num,sag=.15,t0=.15,ang=55.,flat=0.,jit=.25):
    """leaves along shoots, turning 137 degrees from one to the next: owner, place, direction, shoot parameter. flat 0..1 = leaves brought into the level plane"""
    n=len(o); k=np.repeat(np.arange(n),num); j=np.tile(np.arange(num),n); t=t0+(1-t0)*np.maximum((j+rs.uniform(-.3,.3,len(j)))/max(num-1,1),0)**.8; t=np.clip(t,0.02,1); ref=np.where(np.abs(d[:,2:])<.9,UP[None],A(1,0,0)[None]); a=unit(np.cross(d,ref)); b=np.cross(a,d); ph=(j*2.4+rs.uniform(0,6.28,n)[k])+rs.normal(0,jit,len(j)); al=np.radians(ang)*(1.15-.55*t)+rs.normal(0,jit*.5,len(j))
    L=l[k]; p=o[k]+d[k]*(t*L)[:,None]-UP*(sag*t*t*L)[:,None]; c,s=np.cos(ph),np.sin(ph)*(1-flat); r=unit(a[k]*c[:,None]+b[k]*s[:,None]+1e-9); q=unit(d[k]*np.cos(al)[:,None]+r*np.sin(al)[:,None]); return k,p,q,t
def ribbons(m,o,d,l,rs,mat,tint,w=.0026,sag=.15,bucket='solid'):
    """thin far shoots: one flat strip each"""
    if not len(o): return
    x=unit(np.cross(d,ball(rs,len(o))))*w; e=o+d*l[:,None]-UP*sag*l[:,None]; P=np.stack([o-x,o+x,e+x*.4,e-x*.4],1); N=unit(np.cross(P[:,1]-P[:,0],P[:,3]-P[:,0])); T=(np.array([(0,1,2),(0,2,3)])[None]+np.arange(len(o))[:,None,None]*4).reshape(-1,3); m.add(bucket,P.reshape(-1,3),T,np.tile([(0,0),(.005,0),(.005,.1),(0,.1)],(len(o),1)),mat,nrm=np.repeat(N,4,0),tint=tint)
def rhomb(w,mid=.42,droop=.2,fold=.12): return tpl(bend([(0,0),(-w/2,mid),(0,1),(w/2,mid)],droop,fold),[(0,2,1),(0,3,2)],UV=[(.5,0),(.03,mid),(.5,1),(.97,mid)])
def shoots(o,d,l,r=.0016,sag=.15): return [(np.array([a,a+b*c*.5-UP*sag*.25*c,a+b*c-UP*sag*c]),np.array([r*1.3,r,r*.5])) for a,b,c in zip(o,d,l)]
# ---------------------------------------------------------------- pictures for the light versions
SRGB=lambda c: np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def paint(m,px,right,up,box,cols,ss=3,rib=None):
    """flat picture of a mesh seen along right x up: colours without light; box=(u0,v0,u1,v1) in metres. returns RGBA"""
    from PIL import Image,ImageDraw
    W,H=px; im=Image.new('RGB',(W*ss,H*ss),(0,0,0)); al=Image.new('L',(W*ss,H*ss),0); D,DA=ImageDraw.Draw(im),ImageDraw.Draw(al); ax=np.cross(right,up); F=[]
    for b,B in m.arrays().items():
        p=B['pos'].astype(float); T=B['tri']; x=(p@right-box[0])/(box[2]-box[0])*W*ss; y=(1-(p@up-box[1])/(box[3]-box[1]))*H*ss; z=p@ax; f=unit(np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]])); sh=.90+.16*np.abs(f@unit(ax*.8+up*.45+right*.3)); nm=[m.names[i] for i in B['mat'][T[:,0],0]]; c=np.array([cols.get(k,(.10,.07,.045)) for k in nm])*B['tint'][T].mean(1)*sh[:,None]; c=(SRGB(np.clip(c,0,1))*255).astype(int); X=np.stack([x[T],y[T]],-1); F+=list(zip(z[T].mean(1),X,c))
    F.sort(key=lambda f:f[0])
    for _,q,c in F: q=[tuple(v) for v in q]; D.polygon(q,fill=tuple(c)); DA.polygon(q,fill=255)
    a=np.asarray(im,float); k=np.asarray(al,float)/255; hh=lambda v: v.reshape(H,ss,W,ss,-1).mean((1,3)); cv=hh(k); col=hh(a*k[...,None]); mean=col.sum((0,1))/max(cv.sum(),1e-6); col=np.where(cv>.02,col/np.maximum(cv,.02),mean); return np.concatenate([col,cv*255],2).clip(0,255).astype('u1')
def sheet(name,tiles,mat):
    """2 x 2 pictures in one sheet: tiles=[(name, RGBA, w, h), ...]; mat = colours of this plain leaf are taken over for shine and translucency"""
    from PIL import Image
    n=len(tiles); c=2 if n>1 else 1; r=(n+1)//c; h,w=tiles[0][1].shape[:2]; I=np.zeros((h*r,w*c,4),'u1'); it={}
    for i,(k,a,ww,hh) in enumerate(tiles): y,x=divmod(i,c); I[y*h:(y+1)*h,x*w:(x+1)*w]=a; it[k]=dict(uv=[x/c+.5/(w*c),1-(y+1)/r+.5/(h*r),(x+1)/c-.5/(w*c),1-y/r-.5/(h*r)],w=ww,h=hh)
    f='leaf_%s.png'%name; Image.fromarray(I).save(TEX+'/'+f,optimize=True); q=leaves_json(); b=q[mat]; leaves_json({'cards_'+name:dict(file=f,px=[w*c,h*r],alpha=True,items=it,rough=max(.60,b['rough']+.2),trans=b['trans'],through=b['through'],vary=b['vary'])}); return it
def cards(m,mat,items,O,d,n,size,tint,rs,flat=False,curve=.18):
    """bent pictures of twigs (2 x 2 triangles... one bend): O foot, d up in the picture, n face"""
    d=unit(d); x=unit(np.cross(d,n)); z=np.cross(x,d); K=list(items); w=rs.integers(0,len(K),len(O)); fl=rs.random(len(O))<.5
    for k,nm in enumerate(K):
        i=np.nonzero(w==k)[0]
        if not len(i): continue
        q=items[nm]; a,b,c,e=q['uv']; s=size[i][:,None]; hw=q['w']/2*s; h=q['h']*s; X,Dr,Z,o=x[i],d[i],z[i],O[i]; f=curve*h; P=np.stack([o-X*hw,o+X*hw,o-X*hw+Dr*h*.55+Z*f*.5,o+X*hw+Dr*h*.55+Z*f*.5,o-X*hw+Dr*h-Z*f*.3,o+X*hw+Dr*h-Z*f*.3],1); g=fl[i][:,None]; u0=np.where(g,c,a); u1=np.where(g,a,c); v=np.array([b,b,b+.55*(e-b),b+.55*(e-b),e,e]); U=np.stack([np.concatenate([u0,u1]*3,1),np.broadcast_to(v,(len(i),6))],-1)
        N=unit(np.repeat(Z[:,None],6,1)+np.stack([-Dr*.25-X*.3,-Dr*.25+X*.3,-X*.3,X*.3,Dr*.45-X*.3,Dr*.45+X*.3],1)); T=(np.array([(0,1,5),(0,5,4)] if flat else [(0,1,3),(0,3,2),(2,3,5),(2,5,4)])[None]+np.arange(len(i))[:,None,None]*6).reshape(-1,3); m.add('leaf',P.reshape(-1,3),T,U.reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=np.repeat(tint[i],6,0))
