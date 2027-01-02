"""Shapes of the stretch of the left row that photograph 33 shows (LEFT, s 16.2 to 36.5): torii one by one (place, turn, leans, feet, beams from night33.json), paving with its own joints and worn relief, beds of pebbles, litter, lettering, surfaces. Who stands where and which shared pieces give way: match/night_stretch.py, called by the shared generators.
By hand, when a shape or surface is to change: night_own.py stone sheet strips litter materials   (torii and paving are made by torii/tunnels.py and stone/joints.py)"""
from night_rows import *; sys.path[:0]=[H+'/../torii',H+'/../stone',H+'/../halls',H+'/../nature']; from kit import *
import wood
def feet(m,W,sl,r,R_,seed,dust,near=0.):
    """the black feet with what the rain throws up: pale grey dirt in the lower part, ragged upper border, runs. dust 0..1"""
    B=m.b['solid']; ib=m.names.index('sumi_foot'); k=[j for j in range(len(B['pos'])) if int(np.asarray(B['mat'][j]).ravel()[0])==ib]
    for j in k: q=np.asarray(B['pos'][j],float).copy(); sd=np.sign(q[:,0].mean()); ax=sd*(W/2-LEAN*q[:,2]); q[:,0]=ax+(q[:,0]-ax)*.8; q[:,1]*=.8; q[:,2]=np.minimum(q[:,2],.3); B['pos'][j]=q.astype('f4')      # the plain sleeve goes inside the new one
    for sd in (-1,1):
        h=sl[sd]; n=40; zs=np.r_[-.25,np.linspace(-.03,h,46)]; t=np.linspace(0,2*np.pi,n+1); T,Z=np.meshgrid(t,zs); rr=(r+.0012)*(1-.07*np.maximum(Z,0)/2.1); P=np.stack([sd*(W/2-LEAN*Z)+rr*np.cos(T),rr*np.sin(T),Z+(Z==h)*(.0010*np.sin(2*T+seed)+.0006*np.sin(5*T))],-1); P[:,-1]=P[:,0]
        g=wear._net(R_,13,22,1.); f=wear._net(R_,40,7,1.); q=wear._net(R_,24,60,1.); d=dust*np.exp(R_.normal(0,.35)); top=h*(.74+.13*g(T,Z)+.10*f(T,Z*0+.3)); u=np.clip((top-Z)/.20+.14*q(T,Z),0,1); u=u*u*(3-2*u)*np.clip(d*(1+.35*f(T,Z)+.22*q(T,Z)),0,1.3); c=(1+.9*min(dust,1.)+near*(1+.13*g(T,Z)+.09*q(T,Z))[...,None])*(1+u[...,None]*np.array([3.3,3.1,2.8])); c*=np.exp(.10*g(T,Z)+.06*q(T,Z))[...,None]
        skin(m,P,'sumi_foot',uv=np.stack([T*r+R_.uniform(0,1),Z],-1),tint=c.reshape(-1,3),size=(0,0))
import wear
def rounded(m,W,zn,hn,bm,bt,r=.0755,R=.0080,thick=1.,roll=0.):
    """the tie beam with edges rounded by plane and paint: the varnish on them draws one thin line of light from post to post"""
    tn=(r*.33+.0007)*max(thick,1.02); xn=W/2-LEAN*zn+.36*.98+.0006; z0,z1=zn-.0007,zn+hn+.0007; S=[];N_=[];U=[]; a=np.linspace(0,np.pi/2,8)
    for cy,cz,t0 in ((-tn+R,z0+R,np.pi),(tn-R,z0+R,1.5*np.pi),(tn-R,z1-R,0.),(-tn+R,z1-R,.5*np.pi)):
        for v in a: S.append((cy+R*np.cos(t0+v),cz+R*np.sin(t0+v))); N_.append((np.cos(t0+v),np.sin(t0+v)))
    S.append(S[0]); N_.append(N_[0]); S,N_=np.array(S),np.array(N_); u=np.clip(S[:,1]-zn,0,.145); S[:,0]+=roll*(S[:,1]-zn); X=np.linspace(-xn,xn,25); P=np.stack([np.broadcast_to(X[None],(len(S),25)),np.broadcast_to(S[:,:1],(len(S),25)),np.broadcast_to(S[:,1:],(len(S),25))],-1); nn=np.stack([0*P[...,0],np.broadcast_to(N_[:,:1],(len(S),25)),np.broadcast_to(N_[:,1:],(len(S),25))],-1); T=grid_tri(len(S),25); V=P.reshape(-1,3); q=np.cross(V[T[40,1]]-V[T[40,0]],V[T[40,2]]-V[T[40,0]])@nn.reshape(-1,3)[T[40,0]]; m.add('solid',V,T if q>0 else T[:,::-1],np.stack([np.broadcast_to(u[:,None],P.shape[:2]),P[...,0]],-1).reshape(-1,2),bm,nrm=nn.reshape(-1,3),tint=np.tile(bt,(len(V),1)),size=(1.,1.))
def tilt(m,dz):
    for B in m.b.values():
        for j,p in enumerate(B['pos']): q=np.asarray(p,float).copy(); k=np.clip((q[:,2]-1.25)/.4,0,1); q[:,2]+=k*dz*q[:,0]/1.6; B['pos'][j]=q.astype('f4')
MATS=dict(shu_new='shu_t_new',shu_mid='shu_t_mid',shu_old='shu_t_old',sumi_foot='sumi_t_foot',donor='donor_33')      # the same paints under a clear varnish, feet with a little shine, own lettering
def build_torii(c,T):
    from torii import torii; O=[]; R_=np.random.default_rng(3303); R2=np.random.default_rng(3304); ins=list(R_.permutation(60)); P0=c.C.p
    for i,(r,l,zR,zL,k) in enumerate(T):
        a,b=c.at(r['s'],r['d'])[0],c.at(l['s'],l['d'])[0]; v=b-a; half=np.hypot(*v[:2]); W=half+2*LEAN*.62; zm=(zR+zL)/2; D=np.hypot(*((a+b)/2-P0)[:2])
        u=R_.random(); p='shu_new' if u<.45 else 'shu_mid' if u<.88 else 'shu_old'; c_=np.ones(3)*np.exp(R_.normal(0,.085))*np.array([1,R_.uniform(.95,1.06),1]); bm=('shu_beam','shu_mid','shu_new','shu_mid')[int(R_.integers(4))]; bm='shu_beam' if bm==p else bm; bt=np.ones(3)*np.exp(R_.normal(0,.26)); g='t33_%d'%i; dull=k is not None and (k in (0,1,3,6,9,10,11,12,13,14,16,18,20,23,25) or k>26); bt=bt*(1.25 if k in (2,17) else 1.)
        m=torii(r=.0755,W=W,H=zm+.335,sleeve=.52,nuki=.335,ring=0.,lean=LEAN,over=.36,rise=.06,paint=p,ho=i,seed=3300+i,plaque=True,tint=tuple(c_),beam=bm,moss=0.,nz=36); ib=m.names.index(bm); B=m.b['solid']
        for j in range(len(B['tint'])): B['tint'][j]=np.where(np.asarray(B['mat'][j]).reshape(-1,1)==ib,np.asarray(B['tint'][j])*bt,B['tint'][j])
        ip=m.names.index(p)      # the paint starts where the black ends, on each post for itself
        for j in range(len(B['pos'])):
            q=B['pos'][j]
            if int(np.asarray(B['mat'][j]).ravel()[0])==ip and np.ptp(q[:,2])>1.2: sd=np.sign(q[:,0].mean()); lo=q[:,2]<.56; q=np.asarray(q,float).copy(); z0=(r if sd<0 else l)['foot']-.004; q[lo,0]+=sd*LEAN*(q[lo,2]-z0); q[lo,2]=z0; B['pos'][j]=q.astype('f4')
        hb=.0755*1.92*float(np.clip(R2.normal(1.,.085),.82,1.18)); rounded(m,W,zm,hb,'n33_dull' if dull else 'n33_gloss',bt*c_,R=float(R2.uniform(.0035,.0125)),thick=float(np.clip(R2.normal(1.,.14),.75,1.35)),roll=float(R2.normal(0,.030))); feet(m,W,{-1:r['foot'],1:l['foot']},.0755,R_,i,float(np.clip(R_.normal(.85,.3),.15,1.2))*float(np.interp(D,[7.,9.5,10.5],[.12,.45,1.])),near=3.5*math.exp(-((D-11.9)/1.25)**2)*math.exp(R_.normal(0,.25))); wear.wear(m,p,R_,.13,.6); wear.shift_beams(m,(bm,),R_); tilt(m,zL-zR); wear.lean(m,W,(r['a'],-r['b']),(-l['a'],-l['b'])); m.names=[MATS.get(n,n) for n in m.names]; save('torii/'+g,m)
        mid=(a+b)/2; O.append(dict(geo='torii/'+g,m=place((*mid[:2],mid[2]),math.atan2(v[1],v[0]))[:3].round(5).ravel().tolist(),ins=int(ins[i%60])))
    return O
# ---- paving
def s_row(c,x,y,d): S=np.arange(.5,18,.005); P=c.see(c.at(S,d))[0]; return float(S[np.argmin(np.hypot((P[:,0]-x)*.2,P[:,1]-y))])
def s_px(c,x,y):
    """place on the paving under a pixel"""
    S,D=np.meshgrid(np.arange(.5,18,.01),np.arange(-.56,.561,.01),indexing='ij'); P,w=c.see(c.at(S.ravel(),D.ravel())); i=np.hypot(P[:,0]-x,P[:,1]-y).argmin(); return float(S.ravel()[i])
ENDS={}      # where the paving of the neighbours begins on each of the three columns: (near end, far end) in metres before the camera
def cuts(c,key,rows,seed):
    ends=ENDS[key]; R=np.random.default_rng(seed); K=sorted(s_px(c,x,y) for x,y in q33.CROSS[key]); K=[k for k in K if ends[0]+.1<k<ends[1]-.1]; out=[ends[0]]
    for e in K+[ends[1]]:
        while e-out[-1]>rows[1]*1.3: out.append(min(out[-1]+R.uniform(*rows),e-rows[0]*.8))
        if e-out[-1]>.06: out.append(e)
    return np.array(out)
def relief(c):
    """the same paving as one real relief: every pit of the hammer, the worn edges, joints with sand and dirt; points as close as this camera can see -> geo/stone/left33"""
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc; h=np.load(DATA+'/n33_stone_h.npy'); px=TILE/2048; e=c.e; m=Mesh(); R=np.random.default_rng(3377); q=[2.55]; qa,qb=min(v[0] for v in ENDS.values()),max(v[1] for v in ENDS.values())
    while q[-1]<qb: q.append(q[-1]+.0021*max(q[-1],2.9)/3.2*np.interp(q[-1],[3,9,14],[1.,1.25,1.8]))
    q=np.r_[np.arange(qa,2.55,.012),np.array(q)[np.array(q)<qb],qb]; lim=(.555+e[0],.3855+e[1],-.3855+e[2],-.555+e[3])
    def soft(n,w,sd): r=np.random.default_rng(sd); x=gf(r.normal(0,1,n),w); return x/x.std()
    def h_at(x,y): return mc(h,[np.mod(y/px,2048),np.mod(x/px,2048)],order=1,mode='wrap')*.64
    bl=np.r_[np.arange(0,len(q)-1,160),len(q)-1]; J=dict(l=(lim[0],lim[1],(.60,.92),71),c=(lim[1],lim[2],(.27,.48),70),r=(lim[2],lim[3],(.60,.92),72)); CU={k:cuts(c,k,v[2],v[3]) for k,v in J.items()}; RN={k:(np.random.default_rng(v[3]+50).normal(0,1,(len(CU[k])+2,8)),np.random.default_rng(v[3]+60).uniform(0,9,(len(CU[k])+2,3))) for k,v in J.items()}
    fine=np.arange(-1.5,20,.004); wob={k:np.interp for k in J}; WJ={j:(soft(len(fine),18,300+j)*.0011+soft(len(fine),4,310+j)*.0005) for j in range(4)}; chip={j:np.clip(soft(len(fine),5,320+j)+.5*soft(len(fine),2,330+j)-1.2,0,2.4)*.0046 for j in range(4)}
    WN=[soft(len(fine),w_,350+j_) for j_,w_ in enumerate((140,60,200))]
    NT=[soft(6000,g_,360+j_) for j_,g_ in enumerate((9.,3.,14.,5.,8.,11.,4.))]; NF=(lambda x:x/x.std())(gf(np.random.default_rng(378).normal(0,1,(1024,1024)),9,mode='wrap')); RW={k:np.random.default_rng(v[3]+80).normal(0,1,(len(CU[k])+3,4)) for k,v in J.items()}
    def tab(n_,x,j): u=(x/.002+j*311.)%5999; i_=u.astype(int); return NT[n_][i_]*(1-u+i_)+NT[n_][i_+1]*(u-i_)      # one-dimensional noise along a joint, another piece of it for every joint j
    for b0,b1 in zip(bl[:-1],bl[1:]):
        S=q[b0:b1+1]; D_=max(S.mean(),2.9); st=.0026*D_/3.2*np.interp(D_,[3,9,14],[1.,1.1,1.5]) if S[-1]>2.55 else .02; nd=int((lim[0]-lim[3]+.01)/st); d=np.linspace(lim[0]+.004,lim[3]-.004,nd); SS,DD=np.meshgrid(S,d,indexing='ij'); Z=np.zeros(SS.shape); T_=np.ones(SS.shape); E=np.full(SS.shape,9.); U=np.zeros(SS.shape); V=np.zeros(SS.shape); RG=np.ones(SS.shape); MM=np.zeros(SS.shape,bool); GP=np.full(SS.shape,.0044); JN=np.zeros(SS.shape,int); RE=np.full(SS.shape,.0085); DE=np.full(SS.shape,.0056); UN=np.zeros(SS.shape)
        for k,(a,b,_,sd) in J.items():
            C=CU[k]; i=np.clip(np.searchsorted(C,SS.ravel())-1,0,len(C)-2).reshape(SS.shape); g,o=RN[k]; M=(DD<=a+1e-9)&(DD>=b-1e-9) if k=='c' else (DD>a-.17-.05)&(DD>lim[1]) if k=='l' else DD<lim[2]
            o_=dict(l=0,c=40,r=90)[k]; X_=DD+1.; wob=lambda j:tab(0,X_,j+o_)*.0021+tab(1,X_,j+o_)*.0007; wid=lambda j,sd_:np.clip(np.exp(-5.75+.40*RW[k][j,0])*(.62+.62*tab(2,X_,j+o_)),.0005,.0085)+np.clip(tab(3,X_,j*2+sd_+o_)+.45*tab(6,X_,j*2+sd_+o_)-1.25,0,2.2)*.0062      # some joints close up for a stretch, others have lost a splinter
            x=SS-C[i]+wob(i)-(wid(i,0)-.0044); y=C[i+1]-SS-wob(i+1)-(wid(i+1,1)-.0044); mid=(C[i]+C[i+1])/2; JN=np.where(M,np.where(x<y,i,i+1)+o_,JN); ed=np.minimum(x,y); ed=np.minimum(ed,np.where(k!='r',a-DD,9.) if k!='l' else a-DD); ed=np.minimum(ed,DD-b)
            j0,j1=dict(l=(0,1),c=(1,2),r=(2,3))[k]; ed=np.minimum(ed,np.minimum(a-DD-np.interp(SS,fine,WJ[j0]+chip[j0]),DD-b-np.interp(SS,fine,WJ[j1]+chip[j1]))+.0)
            nf=NF[(np.abs(SS+i*1.7)/.004).astype(int)%1024,(np.abs(DD+2.+i*.9)/.004).astype(int)%1024]; zz=np.clip(g[i,0],-1.5,1.5)*.0007+g[i,1]*.0008*(SS-mid)/.2+g[i,2]*.0009*(DD-(a+b)/2)/.2+nf*.0013; RE=np.where(M,.0095*np.exp(.38*np.clip(RW[k][i,1],-1.6,1.6)),RE); DE=np.where(M,.0060*np.exp(.34*np.clip(RW[k][i,2],-1.6,1.6)),DE); t=.86*np.exp(.10*np.clip(g[i,3],-1.9,1.9)); M&=(SS>=CU[k][0]-1e-9)&(SS<=CU[k][-1]+1e-9); MM|=M; Z=np.where(M,zz,Z); T_=np.where(M,t,T_); E=np.where(M,ed,E); f_=np.where(g[i,4]>0,1,-1); sc_=np.exp(.24*np.clip(g[i,6],-1.6,1.6)); U=np.where(M,f_*DD*sc_+o[i,0],U); V=np.where(M,f_*SS*sc_+o[i,1],V); RG=np.where(M,np.exp(np.clip(.26*g[i,5],-.45,.40)),RG)
        gap=GP; tread=np.clip(.55+.5*np.interp(SS,fine,WN[0])+.45*np.interp(SS,fine,WN[1])*np.sin(DD*9+1)-3.2*np.abs(DD+.03*np.interp(SS,fine,WN[2])),0,1); RG=2.05*RG*(1-.24*tread); T_=T_*(1+.10*tread); r_=np.clip((E-gap)/RE,0,1); edge=-(1-np.sqrt(np.clip(1-(1-r_)**2,0,1)))*DE; stone=Z+RG*h_at(U,V)*np.clip((E-gap)/.004,.25,1)+edge
        lng=np.minimum(abs(DD-lim[1]),abs(DD-lim[2])); n1=np.interp(SS,fine,soft(len(fine),40,340)); n2=np.interp(SS,fine,soft(len(fine),6,341)); fill=np.where(lng<.016,-.0030+.0010*n1+.0006*n2,-.0105+.0078*np.clip(.30+.62*tab(5,DD+1.,JN),0,1))+R.normal(0,.00022,SS.shape); wide=np.where(lng<.016,.0062,gap); J_=(E<wide); low=np.where(E<wide,np.minimum(fill,stone),stone); low=np.where((lng<.016)&J_,fill,low); low=np.where((E<gap)&(lng>=.016),fill,low)
        P=c.at(SS.ravel(),DD.ravel()).reshape(SS.shape+(3,)); P[...,2]+=low; du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(dv,du); N*=np.sign(N[...,2:]); N=unit(N)
        for mat,sel in (('n33_stone',~J_),('soil',J_)):
            f=sel[:-1,:-1]&sel[1:,1:]|(sel[:-1,1:]&sel[1:,:-1]) if mat=='soil' else ~(J_[:-1,:-1]&J_[1:,1:]|(J_[:-1,1:]&J_[1:,:-1])); a=np.arange(SS.size).reshape(SS.shape); i,j=np.nonzero(f)
            if not len(i): continue
            A_,B_,C_,D2=a[i,j],a[i,j+1],a[i+1,j+1],a[i+1,j]; T=np.concatenate([np.stack([A_,B_,C_],-1),np.stack([A_,C_,D2],-1)]); us,inv=np.unique(T,return_inverse=True); T=inv.reshape(T.shape); Q=P.reshape(-1,3)[us]; n=N.reshape(-1,3)[us]; w=np.cross(Q[T[0,1]]-Q[T[0,0]],Q[T[0,2]]-Q[T[0,0]])[2]; tn=(T_*(1-.5*np.clip(1-(E-gap)/.010,0,1))).ravel()[us] if mat!='soil' else np.where(lng.ravel()[us]<.016,1.35+.25*n1.ravel()[us]+.15*n2.ravel()[us],.35); m.add('solid',Q,T if w>0 else T[:,::-1],np.c_[U.ravel()[us],V.ravel()[us]],mat,nrm=n,tint=np.repeat(np.clip(tn,.2,2.2)[:,None],3,1),size=(0,0))
        # the outer sides of the kerbs
        for dd,sg in ((d[0],1),(d[-1],-1)): a0=c.at(S,dd); k_=0 if sg>0 else -1; a0[:,2]=P[:,k_,2]; a1=a0-(0,0,.09); pq=np.stack([a0,a1],1); w=np.cross(pq[0,1]-pq[0,0],pq[1,0]-pq[0,0])@np.r_[(c.at(S[0],dd+sg*.01)[0]-c.at(S[0],dd)[0])[:2],0]; skin(m,pq if w>0 else pq[:,::-1],'n33_stone',uv=np.stack([np.broadcast_to(np.array([0.,.09] if w>0 else [.09,0.]),(len(S),2)),np.broadcast_to(S[:,None],(len(S),2))],-1),tint=(.7,.7,.7),size=(0,0))
    check(m,'left33'); save('stone/left33',m)
# ---- pebbles
def strips():
    import strips as S,inspect,textwrap; from strips import RNG,leaf_kinds,EX,PAVE; import own_strips as OS
    q=textwrap.dedent(inspect.getsource(S.Bed.pebbles)); a,b='h=r*rs.uniform(.46,.74)','+rs.normal(0,.10,2)'; assert a in q and b in q; ns=dict(vars(S)); exec(q.replace(a,'h=r*rs.uniform(.20,.44)').replace(b,'+rs.normal(0,.17,2)').replace('q=rs.uniform(-.10,.10,4)','q=rs.uniform(-.17,.17,4)').replace('rs.normal(0,.33,n)),.011,.050)','rs.normal(0,.40,n)),.008,.056)'),ns); assert 'rs.normal(0,.33,n)),.011,.050)' in q      # flat broken river stones: their tops catch the low light
    class Bed(S.Bed): pebbles=ns['pebbles']
    for v in range(6):      # a b c: right side, heaped up to the edge; d e f: left side, a hollow along the kerb
        rs=RNG(3350+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); lo=v>2; b.soil(-.040 if lo else -.030)
        b.pebbles((1,0,2,0,1,0)[v],PAVE+.03,.15,mean=.046,level=.0); b.pebbles(700,PAVE+(.026 if lo else .012),.16,mean=.027,level=-.010 if lo else .002); b.pebbles((860,660,1000,740,940,600)[v],PAVE+(.020 if lo else .010),.17,mean=.0195,level=-.014 if lo else -.002); b.pebbles((430,300,520,340,480,260)[v],PAVE+.010,.17,mean=.0125,level=-.022 if lo else -.010)
        U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(PAVE,.14,k)]; b.crumbs(30,U); n=(5,2,8,3,6,2)[v]; b.leaves(n,U,LF,size=(.030,.060),press=.72,share=[('dry_pale',.25),('dry_tan',.4),('dry_grey',.35)]); b.twig((1,0,2,1,0,2)[v],U); nm=b.m.names.index('pebble'); OS.tone(b.m,nm,rs,(.47,.47,.49)); shiny(b.m,nm,rs); b.m.names=['pebble_dull' if n_=='pebble' else n_ for n_ in b.m.names]; wood.heal(b.m); b.done('strip_t33_'+'abcdef'[v],damp=2.8,leaves=n)
def shiny(m,nm,rs,share=.07):
    """a few stones are polished: they answer the lamp with a point of light"""
    if 'pebble_smooth' not in m.names: m.names.append('pebble_smooth')
    k=m.names.index('pebble_smooth'); B=m.b['solid']
    for j in range(len(B['tint'])):
        M_=np.asarray(B['mat'][j]).copy(); _,g=np.unique(np.asarray(B['tint'][j]).round(5),axis=0,return_inverse=True); g=g.ravel(); w=rs.random(g.max()+1)<share; h=(M_.reshape(len(g),-1)[:,0]==nm)&w[g]; M_.reshape(len(g),-1)[h]=k; B['mat'][j]=M_
def litter(c):
    """the few small leaves that lie on the stone"""
    from strips import leaf_kinds,RNG; rs=RNG(3371); LK=leaf_kinds(True); m=Mesh(); at=[(508,716,.022),(561,752,.03),(700,758,.02),(624,878,.018),(790,1052,.034),(688,1031,.022),(962,1040,.046),(733,912,.02),(572,922,.03),(838,1121,.016),(655,1168,.02),(905,1172,.018),(540,1003,.016),(1012,1094,.02),(770,1232,.022)]
    for x,y,l in at:
        S,D=np.meshgrid(np.arange(.5,17,.02),np.arange(-.5,.51,.02),indexing='ij'); P,_=c.see(c.at(S.ravel(),D.ravel())); i=np.hypot(P[:,0]-x,P[:,1]-y).argmin(); s,d=S.ravel()[i],D.ravel()[i]; t=LK[rs.integers(len(LK))]; V,N=t['V']*l*1.75,t['N']; V=V*np.array([1,1,1.9]); a=rs.uniform(0,6.28); ca,sa=np.cos(a),np.sin(a); rot=lambda q:np.c_[q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca,q[:,2]]; V,N=rot(V),rot(N); p=c.at(s,d)[0]; h=c.head(s); sl=(c.at(s+.1,d)[0][2]-c.at(s-.1,d)[0][2])/.2; V=V+p+np.c_[0*V[:,0],0*V[:,0],sl*(V[:,0]*np.cos(h)+V[:,1]*np.sin(h))-V[:,2].min()+.0015]; m.add('leaf',V,t['T'],t['UV'],str(rs.choice(['dry_brown','dry_tan','dry_dark'])),nrm=N,tint=np.asarray(t['C'])*.45)
    for _ in range(46):      # pebbles and crumbs carried onto the stone by feet, most along the joints and the kerb
        s=float(rs.uniform(4.0,9.5)); e_=c.e; d=float(rs.choice([.387+e_[1],-.387+e_[2],.47,-.47,rs.uniform(-.5,.5)])+rs.normal(0,.03)); r_=float(rs.uniform(.0025,.0085)); u,v=np.meshgrid(np.linspace(0,2*np.pi,9),np.linspace(-np.pi/2,np.pi/2,6)); q=np.stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)],-1); ax=rs.uniform(.6,1.3,3)*(1,1,.55); P=q*ax*r_+c.at(s,d)[0]+(0,0,r_*.3); nn=unit(q/ax); w=np.cross(P[2,1]-P[2,0],P[3,0]-P[2,0])@nn[2,0]; skin(m,P if w>0 else P[:,::-1],'pebble',tint=(float(rs.uniform(.5,1.9)),)*3,size=(0,0))
    o=c.at(8.,0.)[0].round(3); [B.__setitem__('pos',[(np.asarray(p,float)-o).astype('f4') for p in B['pos']]) for B in m.b.values()]; m.b={b:B for b,B in m.b.items() if B['pos']}; save('plants/litter_t33',m); return o
def beds(c,qa,qb):
    """pieces of half a metre on both sides, from qa to qb metres before the camera"""
    O=[]; rs=np.random.default_rng(3360)
    for sd,V in ((-1,'abc'),(1,'def')):
        S=np.arange(qa,qb,.02); p=c.at(S,sd*.785); u=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; last=''
        for s in np.interp(np.arange(.1,u[-1]-.1,.49),u,S):
            v=rs.choice([x for x in V if x!=last]); last=v; q=c.at(np.array([s-.25,s,s+.25]),0.); h=c.head(s); e=(q[2,2]-q[0,2])/.5; out=c.at(s,sd*.785+sd*.01)[0]-c.at(s,sd*.785)[0]; y=unit(np.r_[out[:2],0]); x=np.r_[y[1],-y[0],0]; w=np.r_[math.cos(h),math.sin(h)]; x[2]=e*(x[:2]@w); x=unit(x); z=np.cross(x,y); pos=c.at(s,sd*.785+(-.008 if sd<0 else .008))[0]; pos[2]=q[1,2]; O.append(dict(geo='plants/strip_t33_'+v,m=np.c_[x,y,z,pos].round(5).ravel().tolist()))
        last=''
    return O
# ---- the lantern
def lantern(c,q=11.105,x=757.5,y=325.5,yaw=25.5):
    """place of the shared lantern (props/lantern_black) in photograph 33: its feet on pixel (x, y), q metres before the camera, turned by yaw against the line of sight"""
    D=np.arange(-.8,.1,.002); d=float(np.interp(x,c.see(c.at(np.full(len(D),q),D)+(0,0,1.5))[0][:,0][::-1],D[::-1])); z=np.linspace(1.,1.9,181); P=np.repeat(c.at(q,d),181,0); P[:,2]+=z; h=float(np.interp(-y,-c.see(P)[0][:,1],z)); p=c.at(q,d)[0]+(0,0,h+.352); to=c.C.p[:2]-p[:2]; M=place(tuple(p),math.atan2(to[1],to[0])+math.radians(45-yaw)); u=c.see((np.array([(0,0,-.086,1),(0,0,-.352,1),(.151,.151,-.135,1),(-.151,-.151,-.135,1),(.151,-.151,-.135,1),(-.151,.151,-.135,1)])@M.T)[:,:3])[0]; print('lantern at s %.2f d %.2f, feet %.2f m above the way; pixels roof %.0f feet %.0f, roof from %.0f to %.0f'%(c.sc-q,d,h,u[0,1],u[1,1],u[2:,0].min(),u[2:,0].max())); return M
def stone():
    """granite dressed with the bush hammer, as raking light shows it: pits of 4 to 14 mm side by side, 0.5 to 2 mm deep, worn ridges between them, mica and quartz -> tex/n33_stone_(a|n|r|h).png, 1.2 m square"""
    from PIL import Image; from scipy.ndimage import gaussian_filter as gf; n=2048; px=1.2/n; R=np.random.default_rng(3390); N=lambda s:(lambda q:q/q.std())(gf(R.normal(0,1,(n,n)).astype('f4'),s/px,mode='wrap')); h=np.zeros((n,n),'f4'); dens=np.clip(1+.45*N(.05),.25,1.8)
    for i in range(7000):
        x,y=R.integers(0,n,2)
        if R.random()*1.8>dens[y,x]: continue
        a=np.clip(.0023*np.exp(R.normal(0,.42)),.0011,.0062); b=a*R.uniform(.55,1.); t=R.uniform(0,np.pi); d=(a/.0023)**.8*.00075*np.exp(R.normal(0,.45)); k=int(a*3/px)+1; u=np.arange(-k,k+1); U,V=np.meshgrid(u*px,u*px); p,q=(U*np.cos(t)+V*np.sin(t))/a,(-U*np.sin(t)+V*np.cos(t))/b; g=np.exp(-.5*(p*p+q*q)**1.25); iy,ix=np.ix_((y+u)%n,(x+u)%n); h[iy,ix]=np.minimum(h[iy,ix]-.25*d*g,-d*g+.25*h[iy,ix])
    pit=np.clip(-h/.0016,0,1); b=N(.0042)*.75+N(.0021)*.48+N(.0095)*.85; k=1.5; b=-np.log1p(np.exp(-k*(b-.25)))/k; h=h+b*.00092+N(.0010)*.00009+N(.03)*.0003; pit=np.clip(pit+np.clip((-b-1.1)/1.6,0,1),0,1); z=gf(h,.8,mode='wrap'); gy,gx=np.gradient(np.pad(z,1,mode='wrap'),px); gx,gy=gx[1:-1,1:-1],gy[1:-1,1:-1]; nn=np.dstack([-gx,gy,np.ones_like(gx)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    f1=N(.0011); f2=N(.0016); c=.36*(1+.05*N(.10)+.06*N(.02))*(1-.55*pit**1.3); c=c*np.where(f1>1.75,.62,1)*np.where(f2>1.6,1.25,1)*(1+.10*N(.0007)); c=np.dstack([c*1.02,c,c*.97]); s=np.clip(c,0,1); s=np.where(s<=.0031308,s*12.92,1.055*s**(1/2.4)-.055); ro=np.clip(.78+.05*N(.004)+.12*pit,.5,1); ro=np.where(N(.0014)>2.30,.17,ro); u8=lambda x:(np.clip(x,0,1)*255+.5).astype('u1')
    np.save(DATA+'/n33_stone_h.npy',z.astype('f4'))
    for m,a in (('a',u8(s)),('n',u8(nn*.5+.5)),('r',u8(ro)),('h',u8((z-z.min())/np.ptp(z)))): Image.fromarray(a).save(TEX+'/n33_stone_%s.png'%m)
    print('stone: slope %.2f, pits %.2f'%(np.hypot(gx,gy).mean(),(pit>.3).mean()))
TILE=.95      # metres on the ground for one picture of the stone
STONE=dict(tile=[TILE,TILE],a='n33_stone_a.png',n='n33_stone_n.png',r='n33_stone_r.png',h='n33_stone_h.png',porous=.6,moss=0.,dirt=0.,micro=0.,macro=.5,vary=.4,n_gain=1.35,ior=1.45)      # dry, dusty: at a grazing angle hardly any light is thrown forward, only single crystals shine
def sheet():
    """own sheet with lettering: dates of the years 11 to 25, invented givers, no line in common with the other sheets"""
    import letters as L; from PIL import Image; nc,nr=12,5; w,h=192,1344; U1,U2=set(),set(); [L.dates(60,90+a,b,U1) for a,b in L.SHEETS.values()]; [L.givers(60,500+a,U2) for a,b in L.SHEETS.values()]; r=np.random.default_rng(3333); Y='五 六 八 十 十二 十四 十一 十三 十五 十六 十八 二十 二十二 二十四 二十五'.split(); D_=[]; free={'平成'+y+'年'+m.replace('初午','二月初午') for y in Y for m in L.MON if '平成'+y+'年'+m not in U1}; assert len(free)>=60,'no dates left that the other sheets do not use'      # the first six years stand on no other sheet
    while len(D_)<60:
        q='平成'+str(r.choice(Y))+'年'+str(r.choice(L.MON,p=[.075]*12+[.10])).replace('初午','二月初午'); 
        if q not in D_ and q in free: D_.append(q)
    G=L.givers(60,3333,U2); S,NM,RO=np.zeros((nr*h,nc*2*w,4),'u1'),np.full((nr*h,nc*2*w,3),(128,128,255),'u1'),np.full((nr*h,nc*2*w),50,'u1')
    for k in range(60):
        cc,rw=k%nc,k//nc; y=(nr-1-rw)*h; L.FONT=L.FONTS[int(r.choice(3,p=(.45,.40,.15)))]; a,pa=L.column(D_[k]+('吉日' if '初午' not in D_[k] else '')+'|'*int(r.random()<.3)+'建之',w,h,float(r.uniform(0,150)),w*float(r.choice([r.uniform(.42,.47),r.uniform(.47,.53),r.uniform(.53,.60)],p=(.22,.38,.40))),seed=33000+k); b,pb=L.column(G[k],w,h,12,w*r.uniform(.56,.92),seed=34000+k); age=float(r.beta(.7,4.)) if r.random()<.86 else float(r.uniform(.40,.95)); fade=0. if r.random()<.76 else float(r.uniform(.08,.42)); gr=float(r.choice([r.uniform(.001,.006),r.uniform(.007,.016),r.uniform(.015,.020)],p=(.30,.40,.30)))
        for x,(im,p) in enumerate(((a,pa),(b,pb))): C,M_,Q=L.carve(im,.14/w,33100+2*k+x,p*.14/w,gr,age); C=C.copy(); C[...,:3]=np.clip(C[...,:3]+fade*np.array([105,62,44]),0,255).astype('u1'); v=np.s_[y:y+C.shape[0],(2*cc+x)*w:(2*cc+x+1)*w]; S[v],NM[v],RO[v]=C,M_,Q
    for n,a in (('',S),('_n',NM),('_r',RO)): Image.fromarray(a).save(TEX+'/sign_donor_33%s.png'%n,compress_level=4)
    print(D_[:5],G[:5])
SIGN=dict(file='sign_donor_33.png',n='sign_donor_33_n.png',r='sign_donor_33_r.png',sdf=1,px=[4608,6720],alpha=True,strips=[12,5],rough=.2,items={'date':dict(uv=[0,0,.5,1],w=.14,h=.98),'giver':dict(uv=[.5,0,1,1],w=.14,h=.98)})
def entries(f,new):
    """adds entries to one of the shared lists in tex/ and leaves the others alone"""
    p=TEX+'/'+f; J=json.load(open(p)); J.update(new); t=p+'.tmp33'; open(t,'w').write('{\n'+',\n'.join('%s: %s'%(json.dumps(k),json.dumps(v,ensure_ascii=False)) for k,v in J.items())+'\n}'); os.replace(t,p)
def materials():
    """surfaces of this stretch: made from the shared paints, with a clear varnish over them (render/mats.py varnish())"""
    J=json.load(open(TEX+'/materials.json')); new={'n33_stone':dict(STONE,note='paving of the left row, s 17 to 35: dressed with the bush hammer, dry')}; cut=lambda q,*k:{a:b for a,b in q.items() if a not in k}
    for a in ('new','mid','old'): new['shu_t_'+a]=dict(J['shu_'+a],varnish=dict(ripple=.42,gloss=[.018,.048],base=.15,rough=.42),note='shu_%s under clear varnish'%a)
    new['n33_dull']=dict(cut(J['shu_mid'],'n','r','note'),coat=0.,rough=.5,macro=0.,dirt=0.,moss=0.); new['n33_gloss']=dict(new['n33_dull'],varnish=dict(ripple=.35,rough=.20,base=.9,ior=2.,relief=0.)); new['sumi_t_foot']=dict(cut(J['sumi_foot'],'note'),coat=.5,coat_rough=.05); new['pebble_smooth']=dict(cut(J['pebble'],'r','note'),rough=.42,coat=.15,coat_rough=.2); new['pebble_dull']=dict(cut(J['pebble'],'r','note'),rough=.76,coat=0.,ior=1.40,note='river stones in the dust beside the left row'); new['lamp_glass']=dict(tile=[.3,.3],rough=.085,ior=1.52,porous=.3,moss=0.,dirt=0.,micro=0.,macro=.3,vary=.2,note='panes of the black lantern, unlit: dusty glass before yellowed paper; the shine mirrors what stands opposite'); entries('materials.json',new); entries('signs.json',dict(donor_33=SIGN)); print('surfaces',list(new))
if __name__=='__main__':
    w=sys.argv[1:] or ['stone','sheet','strips','materials']; c=load()
    if 'sheet' in w: sheet()
    if 'stone' in w: stone()
    if 'materials' in w: materials()
    if 'strips' in w: strips()
