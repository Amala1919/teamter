"""Light versions of everything that stands in many places -> game/mesh/t_<name>.npz, game/models.json   python3 models.py [torii pebbles trees under litter common]
A model: per bucket (solid, leaf, sign) one list of points and several triangle lists, finest first. Light reaches it in one of two ways:
  pts  : K places on its skin get light of their own in every copy; a point blends the three nearest (li, lw)
  cube : for plants: six directions on `levels` heights; lvl = height step of a point (0..levels-1)"""
from flat import *; from kit import grid_tri
LEAFK=js(GAME+'/leaf.json').get('kinds',{}); REG=js(GAME+'/models.json')
def simple(pos,nrm,uv,tint,tri,errs,caps=(),wn=.25,wu=.1,**k): return dict(pos=pos,tri=tri,att=np.c_[nrm,uv,tint],w=[wn]*3+[wu]*2+[.1]*3,err=errs,cap=list(caps),**k)
def weld(a):
    """points that are the same in everything become one: a third fewer, and the thinning sees connected surfaces"""
    k=np.ascontiguousarray(np.c_[np.round(a['pos']*8192),np.round(a['nrm']*40),np.round(a['uv']*512),np.round(a['tint']*64),np.round(a['size']*16),np.round(a['glow']*32),a['mat']].astype('i4')); _,i,inv=np.unique(k.view(np.dtype((np.void,k.shape[1]*4))).ravel(),return_index=True,return_inverse=True); o=np.argsort(i); r=np.empty(len(o),int); r[o]=np.arange(len(o)); i=i[o]; t=r[inv.reshape(-1)][a['tri']]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; return dict({q:a[q][i] for q in a if q!='tri'},tri=t)
def rows(m,join=True):
    """Mesh -> {bucket: dict(pos,nrm,uv,tint,glow,size,mat = name per point,tri)}"""
    R={}
    for b,a in m.arrays().items(): a=weld(a) if join else a; R[b]=dict({k:a[k].astype('f4') for k in('pos','nrm','uv','tint','glow','size')},mat=np.array(m.names,object)[a['mat'][:,0]],tri=a['tri'])
    return R
def levels(B,errs,caps=(),name='m',wn=.25,wu=.1,scale=None):
    """adds lod = [triangles, ...]; every material on its own; caps = most triangles per level for the whole bucket"""
    M=np.unique(B['mat']); jobs=[]; I=[]; tot=len(B['tri'])
    for q in M:
        T=B['tri'][B['mat'][B['tri'][:,0]]==q]; u,inv=np.unique(T,return_inverse=True); share=len(T)/tot; s=(scale or {}).get(q,1.); jobs.append(simple(B['pos'][u],B['nrm'][u],B['uv'][u],B['tint'][u],inv.reshape(-1,3),[e*s for e in errs],[max(8,int(c*share)) for c in caps],wn,wu)); I.append(u)
    R=thin(jobs,name); B['lod']=[np.concatenate([u[r[i]] for u,r in zip(I,R)]) if len(R) else np.zeros((0,3),int) for i in range(len(errs))]; return B
def joinb(L):
    """several bucket dicts -> one"""
    o=0; T=[]; 
    for B in L: T.append([t+o for t in B['lod']]); o+=len(B['pos'])
    R={k:np.concatenate([B[k] for B in L]) for k in L[0] if k not in('lod','tri')}; R['lod']=[np.concatenate([t[i] for t in T]) for i in range(len(T[0]))]; return R
def spots(P,N,K,size=None):
    """K well spread places on a skin and for every point its three nearest with weights"""
    size=size or np.ptp(P,0).max(); F=np.c_[P/size,N*.30]; u=np.unique(np.round(F,3),axis=0,return_index=True)[1]; G=F[u]; K=min(K,len(G)); i=[int(np.argmin(G[:,2]))]; d=np.linalg.norm(G-G[i[0]],axis=1)
    while len(i)<K: j=int(np.argmax(d)); i.append(j); d=np.minimum(d,np.linalg.norm(G-G[j],axis=1))
    s=u[i]; dd,ii=cKDTree(F[s]).query(F,k=min(3,K)); dd=dd.reshape(len(F),-1); ii=ii.reshape(len(F),-1)
    while ii.shape[1]<3: ii=np.c_[ii,ii[:,-1]]; dd=np.c_[dd,dd[:,-1]+9]
    w=1/(dd+.02)**3; w/=w.sum(1,keepdims=True); return P[s],N[s],ii.astype('u1'),w.astype('f4')
def store(name,B,mode,**f):
    """B = {bucket: dict with lod}"""
    q={}
    for b,a in B.items():
        used=np.unique(np.concatenate([t.ravel() for t in a['lod']])); re=np.full(len(a['pos']),-1); re[used]=np.arange(len(used))
        for k in a:
            if k in('lod','tri'): continue
            v=a[k][used]; q[b+'.'+k]=v.astype('U40') if k=='mat' else v
        for i,t in enumerate(a['lod']): q['%s.t%d'%(b,i)]=re[t].astype('i4')
    for k in ('lp','ln','shape'): 
        if k in f: q[k]=np.asarray(f.pop(k),'f4')
    np.savez_compressed(GAME+'/mesh/t_%s.npz'%name,**q); REG[name]=dict(mode=mode,lods=len(next(iter(B.values()))['lod']),tri=[sum(len(a['lod'][i]) for a in B.values()) for i in range(len(next(iter(B.values()))['lod']))],points=sum(int(len(np.unique(np.concatenate([t.ravel() for t in a['lod']])))) for a in B.values()),**f); print(name,REG[name]['tri'],REG[name]['points'],flush=True)
# ---------------------------------------------------------------- torii: one mesh for all shapes of a class
def torii_(c,n,caps):
    S=[Mesh.load(GEO+'/torii/%s%d.npz'%(c,i)) for i in range(n)]; assert len({tuple(x.arrays()['solid']['tri'].shape) for x in S})==1,'torii shapes of class '+c+' differ in their triangles'; A0=S[0].arrays()['solid']; nm=np.array(S[0].names,object)[A0['mat'][:,0]]; B=rows(S[0],False)['solid']; z=B['pos'][:,2]
    keep=(B['pos'][B['tri']][:,:,2].min(1)>-.20)&(nm[B['tri'][:,0]]!='none'); low=B['pos'][:,2]<-.06; B['pos'][low,2]=np.maximum(B['pos'][low,2],-.12); B['tri']=B['tri']; levels(B,[.0007,.005,.022],caps,'torii_'+c,wn=.12,wu=.03); u=np.unique(np.concatenate([t.ravel() for t in B['lod']]))
    P,N,U,L,Q=[],[],[],[],[]
    for m in S:      # every shape: places, normals, uv, paints; and where its four strips of letters run
        a=m.arrays()['solid']; p=a['pos'].astype(float).copy(); p[p[:,2]<-.06,2]=np.maximum(p[p[:,2]<-.06,2],-.12); P.append(p); N.append(a['nrm']); U.append(a['uv']); L.append(np.array(m.names,object)[a['mat'][:,0]]); g=m.arrays()['sign']; gn=np.array(m.names,object)[g['mat'][:,0]]; w=a['mat'][:,0]==[i for i,x in enumerate(m.names) if x.startswith('shu')][0]; f=[]
        post=p[w&(np.abs(a['nrm'][:,2])<.2)&(p[:,2]>.55)]
        for s in (1,-1): 
            q=post[(post[:,0]*s>0)]; zz=q[:,2]; h0=zz<np.percentile(zz,30); lo,hi=q[h0&(zz<.8)],q[(zz>1.5)&(zz<1.8)] if c=='s' else q[(zz>1.5)&(zz<2.6)]; f+=[(lo[:,0].min()+lo[:,0].max())/2,lo[:,2].mean(),(hi[:,0].min()+hi[:,0].max())/2,hi[:,2].mean()]
        for s,nme in ((1,'honou'),(-1,'honou'),(-1,'donor'),(1,'donor')):      # height from, to, half width as an angle; then which part of the sheet lies there (left, low, right, high as seen from the post's outside angle)
            k=(gn==nme)&(g['pos'][:,0]*s>0)
            if not k.any(): f+=[0.,0.,0.,0.]*2; continue
            q=g['pos'][k]; nn_=g['nrm'][k]; uv=g['uv'][k]; an=np.arctan2(nn_[:,0],np.abs(nn_[:,1])); f+=[q[:,2].min(),q[:,2].max(),float(np.abs(an).max()),0.,uv[an.argmin(),0],uv[q[:,2].argmin(),1],uv[an.argmax(),0],uv[q[:,2].argmax(),1]]
        Q.append(f)
    sh=np.stack([np.c_[P[i][u],N[i][u],U[i][u]] for i in range(n)]); names=[[str(x) for x in l[u]] for l in L]; B={k:(v[u] if k not in('lod','tri') else v) for k,v in B.items()}; re=np.full(len(nm),-1); re[u]=np.arange(len(u)); B['lod']=[re[t] for t in B['lod']]; tint=np.stack([m.arrays()['solid']['tint'][u] for m in S])
    lp,ln,li,lw=spots(B['pos'],B['nrm'],120); B['li']=li; B['lw']=lw; np.savez_compressed(GAME+'/mesh/shapes_%s.npz'%c,pos=sh[...,:3].astype('f4'),nrm=sh[...,3:6].astype('f4'),uv=sh[...,6:].astype('f4'),tint=tint.astype('f4'),mat=np.array(names),strips=np.array(Q,'f4')); store('torii_'+c,{'solid':B},'pts',lp=lp,ln=ln,shapes=n,kind='torii',near=[7.,24.],r=2.2 if c=='s' else 2.9,mid=1.2 if c=='s' else 1.8)
def torii():
    import re,collections; C=collections.defaultdict(set)
    for e in places(['torii']):
        m=re.fullmatch(r'torii/([a-z]+)(\d+)',e[1])
        if m: C[m[1]].add(int(m[2]))
    for c in sorted(C): torii_(c,max(C[c])+1,(1750,560,150) if c=='s' else (2300,640,170))
# ---------------------------------------------------------------- pebbles and setts: real stones near the eye, a picture of them beyond (surfaces.py: layers top_peb0 ..)
def tile(name,half,z,n=3):
    x=np.linspace(-half,half,n); X,Y=np.meshgrid(x,x); m=n*n; return dict(pos=np.c_[X.ravel(),Y.ravel(),np.full(m,z)].astype('f4'),nrm=np.tile([0,0,1.],(m,1)).astype('f4'),uv=np.c_[X.ravel()+half,Y.ravel()+half].astype('f4'),tint=np.ones((m,3),'f4'),glow=np.zeros((m,1),'f4'),size=np.ones((m,2),'f4'),mat=np.full(m,'top_'+name,object),lod=[grid_tri(n,n)])
def bed(name,B,half,z,caps,errs,near,**k):
    levels(B,errs,caps,'bed',wn=.1,wu=0.); Q=tile(name,half,z); e=np.zeros((0,3),int); n=len(caps); q=Q['lod'][0]; Q['lod']=[e]*n+[q]; B['lod']=B['lod']+[e]; B=joinb([B,Q]); lp=A([-half,-half,.01],[half,-half,.01],[-half,half,.01],[half,half,.01],[0,0,.02])*(.9,.9,1); ln=np.tile([[0,0,1.]],(5,1)); d,ii=cKDTree(lp[:,:2]).query(B['pos'][:,:2],k=3); w=1/(d+.03)**2; B['li']=ii.astype('u1'); B['lw']=(w/w.sum(1,keepdims=True)).astype('f4'); store(name,{'solid':B},'pts',lp=lp,ln=ln,near=near,r=half*1.42,mid=0.,**k)
def pebbles():
    for i in range(2):
        B=rows(Mesh.load(GEO+'/stone/peb%d.npz'%i))['solid']; L=pieces(B['pos'],B['tri']); top=np.zeros(L.max()+1); np.maximum.at(top,np.repeat(L,3),B['pos'][B['tri'].ravel()][:,2]); up=B['nrm'][B['tri']][:,:,2].max(1)>-.35; B['tri']=B['tri'][up&(top[L]>-.012)]; bed('peb%d'%i,B,.30,.006,(3600,1300),[.0022,.006],[2.6,5.5],kind='bed',cast=0)
    for i in range(3): B=rows(Mesh.load(GEO+'/stone/sett%d.npz'%i))['solid']; B['tri']=B['tri'][B['pos'][B['tri']][:,:,2].max(1)>-.02]; bed('sett%d'%i,B,.60,-.003,(2000,),[.003],[4.2],kind='bed',cast=0)
# ---------------------------------------------------------------- trees
def sprays(a,name):
    """twig pictures of a tree: foot, direction, width vector, normal, which picture, tint"""
    T=a['tri']; first=np.unique(T.min(1)//6*6); P=a['pos'].astype(float); i=first[:,None]+np.arange(6); i=i[(i.max(1)<len(P))]; return P[i],a['uv'][i],a['nrm'][i].astype(float),a['tint'][i[:,0]].astype(float),np.array(a['mat'],object)[i[:,0]]
def crown(p,nrm,H,R,lo):
    """normals lean outwards, so that a crown is shaded as one body; the inside is darker"""
    c=A(0,0,lo+(H-lo)*.45); d=(p-c)/A(R,R,(H-lo)*.55); t=np.linalg.norm(d,axis=-1); out=unit(d/A(R,R,(H-lo)*.55)); return unit(nrm*.55+out*.75+A(0,0,.15)),np.clip(.42+.66*t**1.6,.35,1.08)
def tree(sp,v):
    base='%s_%s'%(sp,v); f=lambda l:GEO+'/plants/%s_%s.npz'%(base,l); near,mid,far=[Mesh.load(f(l)) if os.path.exists(f(l)) else None for l in('near','mid','far')]; k=sp.split('_')[0]; q_=mid.arrays()['leaf']['pos']; H,R=float(q_[:,2].max()),float(np.percentile(np.linalg.norm(q_[:,:2],axis=1),88)); rs=np.random.default_rng(len(base)*7+ord(v))
    W=rows(near or mid)['solid']; p=W['pos']; w=np.linalg.norm(p[:,:2],axis=1); z=p[:,2]; W['pos'][z<-.3,2]=-.3; caps={'kusu':(5200,1500,260,60),'momiji':(4200,1100,200,50),'bamboo':(3000,900,300,90)}.get(k,(3400,900,170,44)); levels(W,[.006,.02,.07,.16],caps,'tree',wn=.06,wu=.03); W['lvl']=np.zeros(len(p),'f4')
    leaf=lambda m_:(lambda q:dict(q,mat=np.array(m_.names,object)[q['mat'][:,0]]))(m_.arrays()['leaf']); Pm,Um,Nm,Tm,Km=sprays(leaf(mid),base); Pf,Uf,Nf,Tf,Kf=sprays(leaf(far or mid),base); Tm,Tf=1+(Tm-1)*.5,1+(Tf-1)*.42; lo=min(Pm[...,2].min(),Pf[...,2].min());      # a whole card in one shade reads as one giant leaf
    pk=rs.permutation(len(Pm)); pf=rs.permutation(len(Pf)); big=(Uf[...,1].min(1)<.45); pf=np.r_[pf[big[pf]],pf[~big[pf]]]; L=[]; o=0
    def add(P,U,N,T,Q_,s,bent):
        """cards, grown about their foot by s"""
        nonlocal o; foot=(P[:,0]+P[:,1])/2; P=foot[:,None]+(P-foot[:,None])*s; n,ao=crown(P,N,H,R,lo); t=(np.array([(0,1,3),(0,3,2),(2,3,5),(2,5,4)] if bent else [(0,1,5),(0,5,4)])[None]+np.arange(len(P))[:,None,None]*6).reshape(-1,3); m=len(P)*6; L.append(dict(pos=P.reshape(-1,3),nrm=n.reshape(-1,3),uv=U.reshape(-1,2),tint=(T[:,None]*ao[...,None]).reshape(-1,3),glow=np.zeros((m,1)),size=np.zeros((m,2)),mat=np.repeat(Q_,6),t=t+o)); o+=m; return L[-1]['t']
    small_=1. if far else 1.75      # no version for far away: its small twigs, grown
    n={'sugi':(1500,560),'hinoki':(1500,560),'kusu':(2500,1000),'bamboo':(1700,420),'momiji':(2200,700)}.get(k,(1900,860)); t0=[add(Pm[pk[:n[0]]],Um[pk[:n[0]]],Nm[pk[:n[0]]],Tm[pk[:n[0]]],Km[pk[:n[0]]],1.22,k in('momiji','kusu')),add(Pf[pf[:n[1]]],Uf[pf[:n[1]]],Nf[pf[:n[1]]],Tf[pf[:n[1]]],Kf[pf[:n[1]]],.92*small_,True)]; t1=[add(Pf[pf[:n[1]]],Uf[pf[:n[1]]],Nf[pf[:n[1]]],Tf[pf[:n[1]]],Kf[pf[:n[1]]],.98*small_,False)]; n2=int(n[1]*.36); t2=[add(Pf[pf[:n2]],Uf[pf[:n2]],Nf[pf[:n2]],Tf[pf[:n2]],Kf[pf[:n2]],1.58*small_,False)]; n3=int(n[1]*.11); t3=[add(Pf[pf[:n3]],Uf[pf[:n3]],Nf[pf[:n3]],Tf[pf[:n3]],Kf[pf[:n3]],2.6*small_,False)]
    C={q:np.concatenate([x[q] for x in L]) for q in L[0] if q!='t'}; C['lod']=[np.concatenate(t) for t in (t0,t1,t2,t3)]; zl=[1.0,max(lo*.72,2.2),lo+(H-lo)*.33,lo+(H-lo)*.80]; rl=[.34 if k in('sugi','hinoki','shii','kashi') else .6 if k=='kusu' else .18,.3 if k!='kusu' else .5,R*.96,R*.80]
    for B in (W,C): B['lvl']=np.interp(B['pos'][:,2],zl,[0,1,2,3]).astype('f4')
    store(base,{'solid':W,'leaf':C},'cube',levels=4,z=zl,rad=rl,near=[15.,38.,85.],r=max(R*1.25,H*.55),mid=H*.5,H=H,kind='tree',sway=1)
def trees():
    from scene import model_of
    for s in sorted({model_of(e[1]) for e in places(['trees'])}): tree(*s.rsplit('_',1))
# ---------------------------------------------------------------- ferns, bamboo grass, shrubs, herbs, moss
def fern(v):
    """the same plant as nature/small.py fern(v): every frond a bent strip with the picture of a frond"""
    import small; got=[]; old=small.frond,small.keep,small.rods,small.Foliage.build; small.frond=lambda rs,F,tw,o,az,L,rise,arch,pairs,near=True,wide=.34,mat='fern',ti=(1,1,1),roll=0.:(got.append((o,az,L,rise,arch,mat,np.array(ti),roll,wide)),rs.uniform(0,1,pairs))[0]; small.keep=lambda *a,**k:0; small.rods=lambda *a,**k:0; small.Foliage.build=lambda *a,**k:0
    try: small.fern(v)
    finally: small.frond,small.keep,small.rods,small.Foliage.build=old
    rs=np.random.default_rng(v); Ls=[]; off=0; lod=[[],[],[]]
    for lv,(seg,half) in enumerate(((9,2),(5,1),(3,1))):
        for j,(o,az,L,rise,arch,mat,ti,roll,wide) in enumerate(got):
            k=14; u=np.linspace(0,1,k); e=A(np.cos(az),np.sin(az),0); sd=np.cross((0,0,1.),e); a=rise-arch*u**1.25; st=L/(k-1); P=np.cumsum(np.r_[[np.zeros(3)],(e*np.cos(a[:-1])[:,None]+A(0,0,1.)*np.sin(a[:-1])[:,None]+sd*(roll*u[:-1]**1.5)[:,None])*st],0)+o; d=unit(np.gradient(P,axis=0)); x=unit(np.cross(d,A(0,0,1.)+.001*e)); n=np.cross(x,d); nm='frond_2' if mat=='fern_old' else 'frond_%d'%(0,1,3)[j%3]; ti=ti*np.array(LEAF[mat]['color'])/np.array(LEAF['fern_old' if mat=='fern_old' else 'fern']['color']); q=LEAFK[nm]; w=q['w']*L/2*wide/.37; t=np.linspace(0,1,seg+1); I=lambda Y:np.stack([np.interp(t,u,Y[:,c]) for c in range(3)],-1); p,x,n=I(P),unit(I(x)),unit(I(n)); c=np.linspace(-1,1,2*half+1); drop=-.30*np.abs(c)**1.3*w
            V=p[:,None]+x[:,None]*(c*w)[None,:,None]+n[:,None]*drop[None,:,None]+A(0,0,-.10)*np.abs(c)[None,:,None]*w; N=unit(n[:,None]+x[:,None]*(c*.45)[None,:,None]+A(0,0,.25)); UV=np.stack(np.broadcast_arrays((c+1)/2,t[:,None]),-1); m=V.shape[0]*V.shape[1]; ao=np.clip(.55+.5*t,0,1)[:,None]*np.ones(len(c)); Ls.append(dict(pos=V.reshape(-1,3),nrm=N.reshape(-1,3),uv=UV.reshape(-1,2),tint=(ti*ao[...,None]).reshape(-1,3),glow=np.zeros((m,1)),size=np.zeros((m,2)),mat=np.full(m,nm,object))); lod[lv].append(grid_tri(seg+1,2*half+1)+off); off+=m
    C={q:np.concatenate([x[q] for x in Ls]) for q in Ls[0]}; C['lod']=[np.concatenate(t) for t in lod]; C['lvl']=np.zeros(off,'f4'); return C
def fewer(a,shares,seed=3):
    """coarser levels of loose leaves: a part of them, grown so that they cover as much"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    T=a['lod'][0]; n=len(a['pos']); e=np.r_[T[:,:2],T[:,1:]]; _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); u=np.unique(lab[T[:,0]]); o=np.random.default_rng(seed).permutation(u); rank=np.full(lab.max()+1,1<<30); rank[o]=np.arange(len(o)); cnt=np.bincount(lab); cen=np.stack([np.bincount(lab,a['pos'][:,i])/cnt for i in range(3)],-1); new=[a]; at=n; lod=[T]
    for s in shares: t=T[rank[lab[T[:,0]]]<max(6,int(len(o)*s))]; v,inv=np.unique(t,return_inverse=True); c=cen[lab[v]]; b={k:a[k][v].copy() for k in a if k not in('lod','tri')}; b['pos']=(c+(a['pos'][v]-c)*min(s**-.5*.95,3.2)).astype('f4'); new.append(b); lod.append(inv.reshape(-1,3)+at); at+=len(v)
    R={k:np.concatenate([b[k] for b in new]) for k in a if k not in('lod','tri')}; R['lod']=lod; return R
def small_plant(name,caps,near,errs=(.002,.006,.02),**k):
    m=Mesh.load(GEO+'/plants/%s.npz'%name); R=rows(m); B={}
    for b,a in R.items(): s=len(a['tri'])/sum(len(x['tri']) for x in R.values()); levels(a,list(errs)[:len(caps)],[int(c*s) for c in caps],'small',wn=.05,wu=.05); z=a['pos'][:,2]; h=max(z.max(),.05); a['tint']=a['tint']*np.clip(.55+.5*z/h,.5,1.05)[:,None]; a['lvl']=np.zeros(len(z),'f4'); B[b]=fewer(a,(.34,.10)[:len(caps)-1]) if b=='leaf' and len(caps)>1 else a
    P=np.concatenate([a['pos'] for a in B.values()]); store(k.pop('to',name),B,'cube',levels=1,z=[float(P[:,2].max()*.55)],rad=[float(np.percentile(np.linalg.norm(P[:,:2],axis=1),90)*.8)],near=near,r=float(np.linalg.norm(P,axis=1).max()),mid=float(P[:,2].max()*.5),H=float(P[:,2].max()),**k)
def under():
    sys.path.insert(0,HF+'/nature'); from scene import model_of; names=sorted({model_of(e[1]) for e in places(['under'])}|{'moss_a','moss_b','moss_c','moss_d'})
    CAP=dict(sasa=((1100,340,110),[4.,10.],dict(far=30.,sway=.5)),grass=((300,),[],dict(far=9.,sway=.6)),weed=((420,),[],dict(far=7.)),seedling=((240,),[],dict(far=9.,sway=.4)),under_a=((4200,1050,350),[6.,16.],dict(errs=(.004,.02,.05),far=60.,sway=.8)),under_b=((1500,375,125),[6.,16.],dict(errs=(.004,.02,.05),far=60.,sway=.8)),under_c=((2600,650,216),[6.,16.],dict(errs=(.004,.02,.05),far=60.,sway=.8)),shrub=((4200,1400,500),[6.,16.],dict(errs=(.003,.01,.03),far=50.,sway=.8)))
    for n in names:
        k,_,v=n.rpartition('_')
        if k=='fern': C=fern('abcd'.index(v)); P=C['pos']; store(n,{'leaf':C},'cube',levels=1,z=[.22],rad=[.35],near=[4.5,11.],far=34.,r=float(np.linalg.norm(P,axis=1).max()),mid=.2,H=.45,kind='under',sway=.4)
        elif k=='moss': R={'solid':rows(Mesh.load(GEO+'/plants/%s.npz'%n))['solid']}; B=R['solid']; levels(B,[.0025,.01],(260,60),'moss',wn=.08,wu=0.); B['lvl']=np.zeros(len(B['pos']),'f4'); B['size']=B['size']*0; r=float(np.linalg.norm(B['pos'],axis=1).max()); store(n,R,'cube',levels=1,z=[.05],rad=[r*.7],near=[4.],far=14.,r=r,mid=0.,H=.06,kind='under')
        else:
            caps,near,f=CAP.get(n) or CAP.get(k) or ((1500,400,120),[4.,10.],dict(far=30.,sway=.5)); f=dict(f); src=next(n+e for e in ('_mid','_near','') if os.path.exists(GEO+'/plants/%s%s.npz'%(n,e))); small_plant(src,caps,near,f.pop('errs',(.002,.006,.02)),kind='under',to=n,**f)
# ---------------------------------------------------------------- what lies on the ground
def flatcard(name,box,z,n=3,lift=.010):
    """one picture of a patch, a few folds so that it follows bent ground"""
    x=np.linspace(box[0],box[2],n); y=np.linspace(box[1],box[3],n); X,Y=np.meshgrid(x,y); m=n*n; return dict(pos=np.c_[X.ravel(),Y.ravel(),np.full(m,lift)],nrm=np.tile([0,0,1.],(m,1)),uv=np.c_[(X.ravel()-box[0])/(box[2]-box[0]),(Y.ravel()-box[1])/(box[3]-box[1])],tint=np.ones((m,3)),glow=np.zeros((m,1)),size=np.zeros((m,2)),mat=np.full(m,'top_'+name,object),lod=[grid_tri(n,n)])
def litter():
    for n in sorted({e[1].split('/')[1] for e in places(['leaves']) if '/fallen_' not in e[1]}):
        L=rows(Mesh.load(GEO+'/plants/%s.npz'%n))['leaf']; tot=len(L['tri']); cap=int(np.clip(tot*.16,120,3200)); levels(L,[.0025],(cap,),'litter',wn=.02,wu=.12); c=flatcard(n,LEAFK['top_'+n]['box'],0) if 'top_'+n in LEAFK else None
        if c is not None: c['lod']=[np.zeros((0,3),int),c['lod'][0]]; L['lod']=[L['lod'][0],np.zeros((0,3),int)]; L=joinb([L,c])
        else: levels(L,[.0025,.008],(cap,cap//4),'litter',wn=.02,wu=.12)
        L['lvl']=np.zeros(len(L['pos']),'f4'); store(n,{'leaf':L},'cube',levels=1,z=[.04],rad=[.2],near=[4.2],far=26.,r=.85,mid=0.,H=.05,kind='litter',cast=0)
    for n in sorted({e[1].split('/')[1] for e in places(['leaves']) if '/fallen_' in e[1]}): L=rows(Mesh.load(GEO+'/plants/%s.npz'%n))['leaf']; levels(L,[.0008],(50 if 'maple' in n else 10,),'fall',wn=.02,wu=.1); L['lvl']=np.zeros(len(L['pos']),'f4'); store(n,{'leaf':L},'cube',levels=1,z=[.03],rad=[.03],near=[],far=12.,r=.1,mid=0.,H=.02,kind='litter',cast=0)
# ---------------------------------------------------------------- clipped bushes, hedges, garden pines: a body with the picture of its leaves (surfaces.py: top_hedge), twigs of cards standing out of it
def twigs(P,N,col,n,size,card,rs,small=True):
    """n cards in the cloud of leaf places P with outward directions N; returns points and one triangle list"""
    k=LEAFK['cards_'+card]['items']; names=sorted(k)[-2:] if small else sorted(k)[:2]; i=rs.choice(len(P),n,replace=n>len(P)); p=P[i]; z=unit(N[i]+rs.normal(0,.42,(n,3))); up=unit(A(0,0,1)+z*.5+rs.normal(0,.35,(n,3))); x=unit(np.cross(up,z)); y=np.cross(z,x); s=size*rs.uniform(.75,1.3,n)[:,None]; w=rs.integers(0,2,n); R=np.array([k[names[q]]['uv'] for q in w]); asp=np.array([k[names[q]]['w']/k[names[q]]['h'] for q in w])[:,None]; o=p-y*s*.45; X=x*s*asp/2
    V=np.stack([o-X,o+X,o+X+y*s+z*s*.12,o-X+y*s+z*s*.12],1); U=np.stack([R[:,[0,1]],R[:,[2,1]],R[:,[2,3]],R[:,[0,3]]],1); m=4*n; nn=unit(z*.6+N[i]*.9); t=(np.array([(0,1,2),(0,2,3)])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3); return dict(pos=V.reshape(-1,3),nrm=np.repeat(nn,4,0),uv=U.reshape(-1,2),tint=np.repeat(col[i],4,0),glow=np.zeros((m,1)),size=np.zeros((m,2)),mat=np.full(m,'cards_'+card,object)),t
def bush(g):
    R=rows(Mesh.load(GEO+'/%s.npz'%g)); L=R['leaf']; T=L['tri']; rs=np.random.default_rng(len(g)); q=T[::max(1,len(T)//30000)]; P=L['pos'][q].mean(1).astype(float); lo,hi=np.percentile(P,2,0),np.percentile(P,98,0); hedge='hedge' in g; pine='pine' in g; card='hinoki' if pine else 'shii'; from bake import avg; own=LEAF.get(str(L['mat'][q[0,0]]),{}).get('color',(.1,.16,.04)); col=np.clip(L['tint'][q].mean(1)*np.array(own)/avg('leaf','cards_'+card),.3,2.); B={}
    if pine:      # needles in flat clouds
        v=np.floor(P/.34).astype(int); _,inv=np.unique(v,axis=0,return_inverse=True); inv=inv.reshape(-1); c=np.stack([np.bincount(inv,P[:,i])/np.bincount(inv) for i in range(3)],-1)[inv]; N=unit((P-c)*(1,1,1.6)+A(0,0,.13)); S=R['solid']; levels(S,[.005,.02,.07],(3600,900,200),'pine',wn=.06,wu=.03); S['lod'].append(S['lod'][2]); B['solid']=S; sets=((1900,.50),(620,.84),(170,1.5),(60,2.3))
    else:
        cen=(lo+hi)/2; cen[2]=lo[2]+(hi[2]-lo[2])*.35; rel=(P-cen)/np.maximum(hi-cen,.05)
        if hedge:      # a clipped box: how far out on which side
            a=np.abs(rel)*(1,1,1); ax=a.argmax(1); N=np.zeros_like(P); N[np.arange(len(P)),ax]=np.sign(rel[np.arange(len(P)),ax]); N=unit(N+rel*.12); C=Mesh(); from kit import block; e=.05; block(C,lo+(-.055 if hi[0]-lo[0]>1.2 else 0,e*.5,0),hi-(-.055 if hi[0]-lo[0]>1.2 else 0,e*.5,e*.5),'top_hedge',bev=.06,seg=2)
        else: N=unit(rel*(1,1,1.1)+A(0,0,.15)); C=Mesh(); from kit import skin; th=np.linspace(0,2*np.pi,21); ph=np.linspace(-.25,np.pi/2,8); r=np.stack([np.stack([cen[0]+(hi[0]-lo[0])/2*.95*np.cos(p_)*np.cos(th)*(1+.05*np.sin(3*th+p_*4)),cen[1]+(hi[1]-lo[1])/2*.95*np.cos(p_)*np.sin(th)*(1+.05*np.sin(2*th)),cen[2]+(hi[2]-cen[2])*.97*np.sin(p_)*np.ones(21)],-1) for p_ in ph]); skin(C,r,'top_hedge')
        S=rows(C)['solid']; an=np.abs(S['nrm']); S['uv']=np.where(an[:,2:3]>.7,S['pos'][:,:2],np.where(an[:,:1]>an[:,1:2],S['pos'][:,[1,2]],S['pos'][:,[0,2]])).astype('f4'); S['tint']=np.tile(col.mean(0)/np.maximum(col.mean(0).mean(),1e-6),(len(S['pos']),1)).astype('f4'); S['size']=S['size']*0; from solid import finer; S['lod']=[S.pop('tri')]; finer(S,lambda p:np.full(len(p),.55)); S['lod']=[S['lod'][0]]*4; B['solid']=S; out=np.abs(rel).max(1)>.72 if hedge else np.linalg.norm(rel,axis=1)>.72; P,N,col=P[out],N[out],col[out]; area=(hi-lo)[0]*(hi-lo)[2]*2+(hi-lo)[1]*(hi-lo)[2]*2+(hi-lo)[0]*(hi-lo)[1]; n=int(np.clip(area*75,70,900)); sets=((n,.17),(n//3,.27),(n//9,.44),(0,1.))
    W=[]; lod=[[],[],[],[]]; o=0
    for i,(n,s) in enumerate(sets):
        if n: a,t=twigs(P,N,col,n,s,card,rs,small=not pine or i==0); W.append(a); lod[i]=t+o; o+=len(a['pos'])
        else: lod[i]=np.zeros((0,3),int)
    B['leaf']=dict({k:np.concatenate([w[k] for w in W]) for k in W[0]},lod=lod); al=np.concatenate([a['pos'] for a in B.values()]); nl=np.concatenate([a['nrm'] for a in B.values()]); lp,ln,li,lw=spots(al,nl,72); o=0
    for a in B.values(): q=len(a['pos']); a['li']=li[o:o+q]; a['lw']=lw[o:o+q]; o+=q
    store(g.replace('/','__'),B,'pts',lp=lp,ln=ln,near=[7.,18.,42.] if not pine else [14.,34.,70.],r=float(np.linalg.norm(al,axis=1).max()),mid=0.,kind='common',far=250.)
def bushes():
    import re
    for g in sorted({e[1] for e in places(['approach'])}):
        if re.search(r'/(hedge|azalea|pine)_[a-z]+',g) and not re.search(r'litter|ring|support',g): bush(g)
# ---------------------------------------------------------------- any other thing that occurs often
def common(names=None):
    """everything placed four times or more that is not named above; level errors belong to the distance at which a level begins"""
    import collections; C=collections.Counter(e[1] for e in places(['props','approach','halls','stone']))
    for g,n in sorted(C.items()):
        if n<4 or any(k in g for k in('/peb','/sett','plants/','torii/','/hedge','/azalea','/pine_a','/pine_b','/pine_c')) or (names and not any(k in g for k in names)): continue
        R=rows(Mesh.load(GEO+'/%s.npz'%g)); tot=sum(len(a['tri']) for a in R.values()); P=np.concatenate([a['pos'] for a in R.values()]); r=float(np.linalg.norm(P,axis=1).max()); big=r>.9; caps=(min(tot,4600 if 'lantern' in g or 'lamp' in g else 5200 if big else 2600),1300 if big else 700,360 if big else 150); B={}
        for b,a in R.items(): s=len(a['tri'])/tot; levels(a,[.0022,.008,.03],[max(12,int(c*s)) for c in caps],'common',wn=.1,wu=.05); B[b]=a
        N=np.concatenate([a['nrm'] for a in B.values()]); K=72 if big else 40; lp,ln,li,lw=spots(P,N,K); o=0
        for a in B.values(): q=len(a['pos']); a['li']=li[o:o+q]; a['lw']=lw[o:o+q]; o+=q
        store(g.replace('/','__'),B,'pts',lp=lp,ln=ln,near=[5. if big else 4.,18. if big else 11.],r=r,mid=0.,kind='common',far=200. if big else 90.)
if __name__=='__main__':
    if len(sys.argv)<2: REG.clear()
    for k in sys.argv[1:] or ('torii','pebbles','trees','under','litter','bushes','common'): {'torii':torii,'bushes':bushes,'pebbles':pebbles,'trees':trees,'under':under,'litter':litter,'common':common}[k](); json.dump(REG,open(GAME+'/models.json','w'))
    print('all levels together %.2f M triangles'%(sum(sum(v['tri']) for v in REG.values())/1e6))
