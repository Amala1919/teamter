"""What photograph 33 shows, built: 90 torii one by one (place, turn, leans, feet, beams from night33.json), the paving with its own joints, beds of pebbles, one lantern -> geo/torii/n33_*, geo/stone/n33, geo/plants/strip_n33_*, out/place_night33.json. Used by match/night_shot.py only: the stretch s 16 to 26 of LEFT belongs to photograph 04 in the shared model.
night_own.py [torii] [paving] [strips] [sheet] [list]"""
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
def rounded(m,W,zn,hn,bm,bt,r=.0755,R=.0080):
    """the tie beam with edges rounded by plane and paint: the varnish on them draws one thin line of light from post to post"""
    tn=r*.33+.0007; xn=W/2-LEAN*zn+.36*.98+.0006; z0,z1=zn-.0007,zn+hn+.0007; S=[];N_=[];U=[]; a=np.linspace(0,np.pi/2,8)
    for cy,cz,t0 in ((-tn+R,z0+R,np.pi),(tn-R,z0+R,1.5*np.pi),(tn-R,z1-R,0.),(-tn+R,z1-R,.5*np.pi)):
        for v in a: S.append((cy+R*np.cos(t0+v),cz+R*np.sin(t0+v))); N_.append((np.cos(t0+v),np.sin(t0+v)))
    S.append(S[0]); N_.append(N_[0]); S,N_=np.array(S),np.array(N_); u=np.clip(S[:,1]-zn,0,.145); X=np.linspace(-xn,xn,25); P=np.stack([np.broadcast_to(X[None],(len(S),25)),np.broadcast_to(S[:,:1],(len(S),25)),np.broadcast_to(S[:,1:],(len(S),25))],-1); nn=np.stack([0*P[...,0],np.broadcast_to(N_[:,:1],(len(S),25)),np.broadcast_to(N_[:,1:],(len(S),25))],-1); T=grid_tri(len(S),25); V=P.reshape(-1,3); q=np.cross(V[T[40,1]]-V[T[40,0]],V[T[40,2]]-V[T[40,0]])@nn.reshape(-1,3)[T[40,0]]; m.add('solid',V,T if q>0 else T[:,::-1],np.stack([np.broadcast_to(u[:,None],P.shape[:2]),P[...,0]],-1).reshape(-1,2),bm,nrm=nn.reshape(-1,3),tint=np.tile(bt,(len(V),1)),size=(1.,1.))
def tilt(m,dz):
    for B in m.b.values():
        for j,p in enumerate(B['pos']): q=np.asarray(p,float).copy(); k=np.clip((q[:,2]-1.25)/.4,0,1); q[:,2]+=k*dz*q[:,0]/1.6; B['pos'][j]=q.astype('f4')
def build_torii(c,T):
    from torii import torii; O=[]; R_=np.random.default_rng(3303); ins=list(R_.permutation(60)); P0=c.C.p
    for i,(r,l,zR,zL,k) in enumerate(T):
        a,b=c.at(r['s'],r['d'])[0],c.at(l['s'],l['d'])[0]; v=b-a; half=np.hypot(*v[:2]); W=half+2*LEAN*.62; zm=(zR+zL)/2; D=np.hypot(*((a+b)/2-P0)[:2])
        u=R_.random(); p='shu_new' if u<.45 else 'shu_mid' if u<.88 else 'shu_old'; c_=np.ones(3)*np.exp(R_.normal(0,.085))*np.array([1,R_.uniform(.95,1.06),1]); bm=('shu_beam','shu_mid','shu_new','shu_mid')[int(R_.integers(4))]; bm='shu_beam' if bm==p else bm; bt=np.ones(3)*np.exp(R_.normal(0,.26)); g='n33_%d'%i; dull=k is not None and (k in (0,1,3,6,9,10,11,12,13,14,16,18,20,23,25) or k>26); bt=bt*(1.25 if k in (2,17) else 1.)
        m=torii(r=.0755,W=W,H=zm+.335,sleeve=.52,nuki=.335,ring=0.,lean=LEAN,over=.36,rise=.06,paint=p,ho=i,seed=3300+i,plaque=True,tint=tuple(c_),beam=bm,moss=0.,nz=36); ib=m.names.index(bm); B=m.b['solid']
        for j in range(len(B['tint'])): B['tint'][j]=np.where(np.asarray(B['mat'][j]).reshape(-1,1)==ib,np.asarray(B['tint'][j])*bt,B['tint'][j])
        ip=m.names.index(p)      # the paint starts where the black ends, on each post for itself
        for j in range(len(B['pos'])):
            q=B['pos'][j]
            if int(np.asarray(B['mat'][j]).ravel()[0])==ip and np.ptp(q[:,2])>1.2: sd=np.sign(q[:,0].mean()); lo=q[:,2]<.56; q=np.asarray(q,float).copy(); z0=(r if sd<0 else l)['foot']-.004; q[lo,0]+=sd*LEAN*(q[lo,2]-z0); q[lo,2]=z0; B['pos'][j]=q.astype('f4')
        rounded(m,W,zm,.0755*1.92,'n33_dull' if dull else 'n33_gloss',bt*c_); feet(m,W,{-1:r['foot'],1:l['foot']},.0755,R_,i,float(np.clip(R_.normal(.85,.3),.15,1.2))*float(np.interp(D,[7.,9.5,10.5],[.12,.45,1.])),near=3.5*math.exp(-((D-11.9)/1.25)**2)*math.exp(R_.normal(0,.25))); wear.wear(m,p,R_,.13,.6); wear.shift_beams(m,(bm,),R_); tilt(m,zL-zR); wear.lean(m,W,(r['a'],-r['b']),(-l['a'],-l['b'])); save('torii/'+g,m)
        mid=(a+b)/2; O.append(dict(geo='torii/'+g,m=place((*mid[:2],mid[2]),math.atan2(v[1],v[0]))[:3].round(5).ravel().tolist(),ins=int(ins[i%60])))
    return O
# ---- paving
def s_row(c,x,y,d): S=np.arange(.5,18,.005); P=c.see(c.at(S,d))[0]; return float(S[np.argmin(np.hypot((P[:,0]-x)*.2,P[:,1]-y))])
def s_px(c,x,y):
    """place on the paving under a pixel"""
    S,D=np.meshgrid(np.arange(.5,18,.01),np.arange(-.56,.561,.01),indexing='ij'); P,w=c.see(c.at(S.ravel(),D.ravel())); i=np.hypot(P[:,0]-x,P[:,1]-y).argmin(); return float(S.ravel()[i])
def cuts(c,key,rows,seed,ends=(-1.45,19.6)):
    R=np.random.default_rng(seed); K=sorted(s_px(c,x,y) for x,y in q33.CROSS[key]); out=[ends[0]]
    for e in K+[ends[1]]:
        while e-out[-1]>rows[1]*1.3: out.append(min(out[-1]+R.uniform(*rows),e-rows[0]*.8))
        if e-out[-1]>.06: out.append(e)
    return np.array(out)
def paving(c):
    from slabs import slabs; from scipy.ndimage import gaussian_filter1d as gf; m=Mesh(); e=c.e; k=dict(joint=.0046,round_=.0045,bump=.0011,step=.0009,tilt=.0011,corner=0.,tint=(.91,1.08),hue=.01,inner=7,mat='n33_stone'); J=dict(c=(.385+e[1]-.0022,-.385+e[2]+.0022,(.27,.48),70),l=(.555+e[0],.385+e[1]+.0042,(.60,.92),71),r=(-.385+e[2]-.0042,-.555+e[3],(.60,.92),72))
    for key,(d0,d1,rows,seed) in J.items():
        s=cuts(c,key,rows,seed); R_=np.random.default_rng(seed+9); w0=gf(R_.normal(0,1,len(s)),.01)*.004; f=lambda x,d:c.at(x,d); Q=np.array([[f(a,d0+(u if key!='c' else 0))[0],f(a,d1+(u if key=='r' else 0))[0],f(b,d1+(u if key=='r' else 0))[0],f(b,d0+(u if key=='l' else 0))[0]] for a,b,u in zip(s[:-1],s[1:],w0)]); g,h=Q[:,1]-Q[:,0],Q[:,3]-Q[:,0]; Q=np.where((g[:,0]*h[:,1]-g[:,1]*h[:,0]>0)[:,None,None],Q,Q[:,::-1]); slabs(m,Q[...,:2],Q[...,2],seed=seed,**k)
        for x in s[1:-1]:      # dirt deep in the cross joints, a broken edge here and there
            d=np.linspace(d0,d1,60); w=.0055+.0030*np.abs(R_.normal(0,1,60))*(R_.random(60)<.35); P=np.stack([f(x+q*w,d)-(0,0,.0052) for q in (-1,1)],1); P=P if np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[2]>0 else P[:,::-1]; skin(m,P,'soil',tint=(.42,.42,.44),size=(0,0))
    S=np.arange(-1.45,19.6,.012)
    for sd,dj in ((1,.3895+e[1]),(-1,-.3895+e[2])):      # sand in the long joints, light and worn, a dark crack at one side
        R_=np.random.default_rng(90+sd); n=lambda w:(lambda q:q/q.std())(gf(R_.normal(0,1,len(S)),w/.012)); wd=.0070+.0016*np.clip(.7*n(.3)+.5*n(.05),-1.6,2.); z=-.0019+.0013*np.clip(.6*n(.25)+.6*n(.05),-1.8,1.5); ds=-sd*.0015+.0015*n(.2); P=np.stack([c.at(S,dj+ds+q*wd)+np.c_[0*S,0*S,z-.004*(abs(q)>.9)] for q in (-1.,-.6,0,.6,1.)],1); P=P if np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[2]>0 else P[:,::-1]; t=np.clip(1.9+.25*n(.3)+.25*n(.04)+.15*n(.015),.6,2.4); skin(m,P,'soil',tint=np.repeat(np.c_[t,t,t],5,0),size=(0,0))
    wood.heal(m); check(m,'n33'); save('stone/n33',m)
def relief(c):
    """the same paving as one real relief: every pit of the hammer, the worn edges, joints with sand and dirt; points as close as this camera can see -> geo/stone/n33"""
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc; h=np.load(DATA+'/n33_stone_h.npy'); px=TILE/2048; e=c.e; m=Mesh(); R=np.random.default_rng(3377); q=[2.55]
    while q[-1]<17.4: q.append(q[-1]+.0017*max(q[-1],2.9)/3.2*np.interp(q[-1],[3,9,14],[1.,1.25,1.8]))
    q=np.r_[np.arange(-1.4,2.55,.012),q]; lim=(.555+e[0],.3855+e[1],-.3855+e[2],-.555+e[3])
    def soft(n,w,sd): r=np.random.default_rng(sd); x=gf(r.normal(0,1,n),w); return x/x.std()
    def h_at(x,y): return mc(h,[np.mod(y/px,2048),np.mod(x/px,2048)],order=1,mode='wrap')*.64
    bl=np.r_[np.arange(0,len(q)-1,160),len(q)-1]; J=dict(l=(lim[0],lim[1],(.60,.92),71),c=(lim[1],lim[2],(.27,.48),70),r=(lim[2],lim[3],(.60,.92),72)); CU={k:cuts(c,k,v[2],v[3]) for k,v in J.items()}; RN={k:(np.random.default_rng(v[3]+50).normal(0,1,(len(CU[k])+2,8)),np.random.default_rng(v[3]+60).uniform(0,9,(len(CU[k])+2,3))) for k,v in J.items()}
    fine=np.arange(-1.5,20,.004); wob={k:np.interp for k in J}; WJ={j:(soft(len(fine),18,300+j)*.0011+soft(len(fine),4,310+j)*.0005) for j in range(4)}; chip={j:np.clip(soft(len(fine),5,320+j)+.5*soft(len(fine),2,330+j)-1.2,0,2.4)*.0046 for j in range(4)}
    for b0,b1 in zip(bl[:-1],bl[1:]):
        S=q[b0:b1+1]; D_=max(S.mean(),2.9); st=.0021*D_/3.2*np.interp(D_,[3,9,14],[1.,1.1,1.5]) if S[-1]>2.55 else .02; nd=int((lim[0]-lim[3]+.01)/st); d=np.linspace(lim[0]+.004,lim[3]-.004,nd); SS,DD=np.meshgrid(S,d,indexing='ij'); Z=np.zeros(SS.shape); T_=np.ones(SS.shape); E=np.full(SS.shape,9.); U=np.zeros(SS.shape); V=np.zeros(SS.shape); RG=np.ones(SS.shape)
        for k,(a,b,_,sd) in J.items():
            C=CU[k]; i=np.clip(np.searchsorted(C,SS.ravel())-1,0,len(C)-2).reshape(SS.shape); g,o=RN[k]; M=(DD<=a+1e-9)&(DD>=b-1e-9) if k=='c' else (DD>a-.17-.05)&(DD>lim[1]) if k=='l' else DD<lim[2]
            n0=np.interp(DD,np.linspace(b-.01,a+.01,200),soft(200,9,sd+5))*.0024; x=SS-C[i]+n0; y=C[i+1]-SS-n0; mid=(C[i]+C[i+1])/2; ed=np.minimum(x,y); ed=np.minimum(ed,np.where(k!='r',a-DD,9.) if k!='l' else a-DD); ed=np.minimum(ed,DD-b)
            j0,j1=dict(l=(0,1),c=(1,2),r=(2,3))[k]; ed=np.minimum(ed,np.minimum(a-DD-np.interp(SS,fine,WJ[j0]+chip[j0]),DD-b-np.interp(SS,fine,WJ[j1]+chip[j1]))+.0)
            zz=np.clip(g[i,0],-1.5,1.5)*.00045+g[i,1]*.0004*(SS-mid)/.2+g[i,2]*.0005*(DD-(a+b)/2)/.2; t=.86+.10*np.clip(g[i,3],-1.8,1.8); Z=np.where(M,zz,Z); T_=np.where(M,t,T_); E=np.where(M,ed,E); f_=np.where(g[i,4]>0,1,-1); U=np.where(M,f_*DD+o[i,0],U); V=np.where(M,f_*SS+o[i,1],V); RG=np.where(M,np.exp(np.clip(.26*g[i,5],-.45,.40)),RG)
        gap=.0044; r_=np.clip((E-gap)/.0085,0,1); edge=-(1-np.sqrt(np.clip(1-(1-r_)**2,0,1)))*.0056; stone=Z+RG*h_at(U,V)*np.clip((E-gap)/.004,.25,1)+edge
        lng=np.minimum(abs(DD-lim[1]),abs(DD-lim[2])); n1=np.interp(SS,fine,soft(len(fine),40,340)); n2=np.interp(SS,fine,soft(len(fine),6,341)); fill=np.where(lng<.016,-.0030+.0010*n1+.0006*n2,-.0100)+R.normal(0,.00022,SS.shape); wide=np.where(lng<.016,.0062,gap); J_=(E<wide); low=np.where(E<wide,np.minimum(fill,stone),stone); low=np.where((lng<.016)&J_,fill,low); low=np.where((E<gap)&(lng>=.016),fill,low)
        P=c.at(SS.ravel(),DD.ravel()).reshape(SS.shape+(3,)); P[...,2]+=low; du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(dv,du); N*=np.sign(N[...,2:]); N=unit(N)
        for mat,sel in (('n33_stone',~J_),('soil',J_)):
            f=sel[:-1,:-1]&sel[1:,1:]|(sel[:-1,1:]&sel[1:,:-1]) if mat=='soil' else ~(J_[:-1,:-1]&J_[1:,1:]|(J_[:-1,1:]&J_[1:,:-1])); a=np.arange(SS.size).reshape(SS.shape); i,j=np.nonzero(f)
            if not len(i): continue
            A_,B_,C_,D2=a[i,j],a[i,j+1],a[i+1,j+1],a[i+1,j]; T=np.concatenate([np.stack([A_,B_,C_],-1),np.stack([A_,C_,D2],-1)]); us,inv=np.unique(T,return_inverse=True); T=inv.reshape(T.shape); Q=P.reshape(-1,3)[us]; n=N.reshape(-1,3)[us]; w=np.cross(Q[T[0,1]]-Q[T[0,0]],Q[T[0,2]]-Q[T[0,0]])[2]; tn=(T_*(1-.5*np.clip(1-(E-gap)/.010,0,1))).ravel()[us] if mat!='soil' else np.where(lng.ravel()[us]<.016,1.35+.25*n1.ravel()[us]+.15*n2.ravel()[us],.35); m.add('solid',Q,T if w>0 else T[:,::-1],np.c_[U.ravel()[us],V.ravel()[us]],mat,nrm=n,tint=np.repeat(np.clip(tn,.2,2.2)[:,None],3,1),size=(0,0))
        # the outer sides of the kerbs
        for dd,sg in ((d[0],1),(d[-1],-1)): a0=c.at(S,dd); k_=0 if sg>0 else -1; a0[:,2]=P[:,k_,2]; a1=a0-(0,0,.09); pq=np.stack([a0,a1],1); w=np.cross(pq[0,1]-pq[0,0],pq[1,0]-pq[0,0])@np.r_[(c.at(S[0],dd+sg*.01)[0]-c.at(S[0],dd)[0])[:2],0]; skin(m,pq if w>0 else pq[:,::-1],'n33_stone',uv=np.stack([np.broadcast_to(np.array([0.,.09] if w>0 else [.09,0.]),(len(S),2)),np.broadcast_to(S[:,None],(len(S),2))],-1),tint=(.7,.7,.7),size=(0,0))
    check(m,'n33'); save('stone/n33',m)
# ---- pebbles
def strips():
    import strips as S,inspect,textwrap; from strips import RNG,leaf_kinds,EX,PAVE; import own_strips as OS
    q=textwrap.dedent(inspect.getsource(S.Bed.pebbles)); a,b='h=r*rs.uniform(.46,.74)','+rs.normal(0,.10,2)'; assert a in q and b in q; ns=dict(vars(S)); exec(q.replace(a,'h=r*rs.uniform(.20,.44)').replace(b,'+rs.normal(0,.17,2)').replace('q=rs.uniform(-.10,.10,4)','q=rs.uniform(-.17,.17,4)'),ns)      # flat broken river stones: their tops catch the low light
    class Bed(S.Bed): pebbles=ns['pebbles']
    for v in range(6):      # a b c: right side, heaped up to the edge; d e f: left side, a hollow along the kerb
        rs=RNG(3350+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); lo=v>2; b.soil(-.040 if lo else -.030)
        b.pebbles(520,PAVE+(.026 if lo else .012),.16,mean=.040,level=-.010 if lo else .002); b.pebbles(620,PAVE+(.020 if lo else .010),.17,mean=.027,level=-.014 if lo else -.002); b.pebbles(260,PAVE+.010,.17,mean=.016,level=-.022 if lo else -.010)
        U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(PAVE,.14,k)]; b.crumbs(30,U); n=(5,2,8,3,6,2)[v]; b.leaves(n,U,LF,size=(.030,.060),press=.72,share=[('dry_pale',.25),('dry_tan',.4),('dry_grey',.35)]); b.twig((1,0,2,1,0,2)[v],U); nm=b.m.names.index('pebble'); OS.tone(b.m,nm,rs,(.9,.9,.9)); wood.heal(b.m); b.done('strip_n33_'+'abcdef'[v],damp=2.8,leaves=n)
def litter(c):
    """the few small leaves that lie on the stone"""
    from strips import leaf_kinds,RNG; rs=RNG(3371); LK=leaf_kinds(True); m=Mesh(); at=[(508,716,.022),(561,752,.03),(700,758,.02),(624,878,.018),(790,1052,.034),(688,1031,.022),(962,1040,.046),(733,912,.02),(572,922,.03),(838,1121,.016),(655,1168,.02),(905,1172,.018),(540,1003,.016),(1012,1094,.02),(770,1232,.022)]
    for x,y,l in at:
        S,D=np.meshgrid(np.arange(.5,17,.02),np.arange(-.5,.51,.02),indexing='ij'); P,_=c.see(c.at(S.ravel(),D.ravel())); i=np.hypot(P[:,0]-x,P[:,1]-y).argmin(); s,d=S.ravel()[i],D.ravel()[i]; t=LK[rs.integers(len(LK))]; V,N=t['V']*l*1.75,t['N']; V=V*np.array([1,1,1.9]); a=rs.uniform(0,6.28); ca,sa=np.cos(a),np.sin(a); rot=lambda q:np.c_[q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca,q[:,2]]; V,N=rot(V),rot(N); p=c.at(s,d)[0]; h=c.head(s); sl=(c.at(s+.1,d)[0][2]-c.at(s-.1,d)[0][2])/.2; V=V+p+np.c_[0*V[:,0],0*V[:,0],sl*(V[:,0]*np.cos(h)+V[:,1]*np.sin(h))-V[:,2].min()+.0015]; m.add('leaf',V,t['T'],t['UV'],str(rs.choice(['dry_brown','dry_tan','dry_dark'])),nrm=N,tint=np.asarray(t['C'])*.45)
    for _ in range(46):      # pebbles and crumbs carried onto the stone by feet, most along the joints and the kerb
        s=float(rs.uniform(4.0,9.5)); e_=c.e; d=float(rs.choice([.387+e_[1],-.387+e_[2],.47,-.47,rs.uniform(-.5,.5)])+rs.normal(0,.03)); r_=float(rs.uniform(.0025,.0085)); u,v=np.meshgrid(np.linspace(0,2*np.pi,9),np.linspace(-np.pi/2,np.pi/2,6)); q=np.stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)],-1); ax=rs.uniform(.6,1.3,3)*(1,1,.55); P=q*ax*r_+c.at(s,d)[0]+(0,0,r_*.3); nn=unit(q/ax); w=np.cross(P[2,1]-P[2,0],P[3,0]-P[2,0])@nn[2,0]; skin(m,P if w>0 else P[:,::-1],'pebble',tint=(float(rs.uniform(.5,1.9)),)*3,size=(0,0))
    save('plants/n33_litter',m)
def beds(c):
    O=[]; rs=np.random.default_rng(3360)
    for sd,V in ((-1,'abc'),(1,'def')):
        S=np.arange(-1.44,19.5,.02); p=c.at(S,sd*.785); u=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; last=''
        for s in np.interp(np.arange(.1,u[-1]-.1,.49),u,S):
            v=rs.choice([x for x in V if x!=last]); last=v; q=c.at(np.array([s-.25,s,s+.25]),0.); h=c.head(s); e=(q[2,2]-q[0,2])/.5; out=c.at(s,sd*.785+sd*.01)[0]-c.at(s,sd*.785)[0]; y=unit(np.r_[out[:2],0]); x=np.r_[y[1],-y[0],0]; w=np.r_[math.cos(h),math.sin(h)]; x[2]=e*(x[:2]@w); x=unit(x); z=np.cross(x,y); pos=c.at(s,sd*.785+(-.008 if sd<0 else .008))[0]; pos[2]=q[1,2]; O.append(dict(geo='plants/strip_n33_'+v,m=np.c_[x,y,z,pos].round(5).ravel().tolist()))
        last=''
    return O
# ---- the lantern
def lantern(c,T,x=757.5,yfeet=325.5,scale=.885,tall=.82,yaw=25.5,k=29):
    b=next(t for t in T if t[4]==k); s=(b[0]['s']+b[1]['s'])/2; D=np.arange(-.75,.1,.002); d=float(np.interp(x,c.see(c.at(np.full(len(D),s),D)+(0,0,1.5))[0][:,0][::-1],D[::-1])); z=np.linspace(1.,1.7,141); scz=tall; P=np.repeat(c.at(s,d),141,0); P[:,2]+=z; h=float(np.interp(-yfeet,-c.see(P)[0][:,1],z)); p=c.at(s,d)[0]+(0,0,h+.352*scz); to=c.C.p[:2]-p[:2]; M=place(tuple(p),math.atan2(to[1],to[0])+math.radians(45-yaw+0.)); M[:3,:2]*=scale; M[:3,2]*=scz; v_=np.r_[to/np.linalg.norm(to),0.]; a_=math.radians(-.7); Kx=np.array([[0,-v_[2],v_[1]],[v_[2],0,-v_[0]],[-v_[1],v_[0],0]]); M[:3,:3]=(np.eye(3)+math.sin(a_)*Kx+(1-math.cos(a_))*Kx@Kx)@M[:3,:3]; print('lantern s %.2f d %.2f, feet %.2f m above the way, hook %.2f, beam %.2f'%(s,d,h,h+.352*scz,b[2])); return M
def stone():
    """granite dressed with the bush hammer, as raking light shows it: pits of 4 to 14 mm side by side, 0.5 to 2 mm deep, worn ridges between them, mica and quartz -> tex/n33_stone_(a|n|r|h).png, 1.2 m square"""
    from PIL import Image; from scipy.ndimage import gaussian_filter as gf; n=2048; px=1.2/n; R=np.random.default_rng(3390); N=lambda s:(lambda q:q/q.std())(gf(R.normal(0,1,(n,n)).astype('f4'),s/px,mode='wrap')); h=np.zeros((n,n),'f4'); dens=np.clip(1+.45*N(.05),.25,1.8)
    for i in range(7000):
        x,y=R.integers(0,n,2)
        if R.random()*1.8>dens[y,x]: continue
        a=np.clip(.0023*np.exp(R.normal(0,.42)),.0011,.0062); b=a*R.uniform(.55,1.); t=R.uniform(0,np.pi); d=(a/.0023)**.8*.00075*np.exp(R.normal(0,.45)); k=int(a*3/px)+1; u=np.arange(-k,k+1); U,V=np.meshgrid(u*px,u*px); p,q=(U*np.cos(t)+V*np.sin(t))/a,(-U*np.sin(t)+V*np.cos(t))/b; g=np.exp(-.5*(p*p+q*q)**1.25); iy,ix=np.ix_((y+u)%n,(x+u)%n); h[iy,ix]=np.minimum(h[iy,ix]-.25*d*g,-d*g+.25*h[iy,ix])
    pit=np.clip(-h/.0016,0,1); b=N(.0042)*.75+N(.0021)*.48+N(.0095)*.85; k=1.5; b=-np.log1p(np.exp(-k*(b-.25)))/k; h=h+b*.00092+N(.0010)*.00009+N(.03)*.0003; pit=np.clip(pit+np.clip((-b-1.1)/1.6,0,1),0,1); z=gf(h,.8,mode='wrap'); gy,gx=np.gradient(np.pad(z,1,mode='wrap'),px); gx,gy=gx[1:-1,1:-1],gy[1:-1,1:-1]; nn=np.dstack([-gx,gy,np.ones_like(gx)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    f1=N(.0011); f2=N(.0016); c=.235*(1+.05*N(.10)+.06*N(.02))*(1-.55*pit**1.3); c=c*np.where(f1>1.75,.62,1)*np.where(f2>1.6,1.25,1)*(1+.10*N(.0007)); c=np.dstack([c*1.02,c,c*.97]); s=np.clip(c,0,1); s=np.where(s<=.0031308,s*12.92,1.055*s**(1/2.4)-.055); ro=np.clip(.60+.08*N(.004)+.16*pit,.3,1); ro=np.where(N(.0012)>2.9,.3,ro); u8=lambda x:(np.clip(x,0,1)*255+.5).astype('u1')
    np.save(DATA+'/n33_stone_h.npy',z.astype('f4'))
    for m,a in (('a',u8(s)),('n',u8(nn*.5+.5)),('r',u8(ro)),('h',u8((z-z.min())/np.ptp(z)))): Image.fromarray(a).save(TEX+'/n33_stone_%s.png'%m)
    print('stone: slope %.2f, pits %.2f'%(np.hypot(gx,gy).mean(),(pit>.3).mean()))
TILE=.95      # metres on the ground for one picture of the stone
STONE=dict(tile=[TILE,TILE],a='n33_stone_a.png',n='n33_stone_n.png',r='n33_stone_r.png',h='n33_stone_h.png',porous=.6,moss=0.,dirt=0.,micro=0.,macro=.5,vary=.4,n_gain=1.)
def lamp33(c,x=757.,y=249.):
    """the lantern of this picture: low four-sided roof, black frame, curved feet, a cable laid over the roof. Origin = tip of the roof"""
    from kit import tube; m=Mesh(); k='sumi'; n=17; t=np.linspace(0,1,n)[:,None]; H_=.142
    for i in range(4):      # roof, hollow line, corners a little up
        a=i*np.pi/2; e=np.linspace(-1,1,13)[None]; rr=.010+(H_-.010)*t; z=-.018-.064*t**.78+.010*t**3*np.abs(e)**4; P=np.stack([rr*e,-rr*np.ones_like(e),z*np.ones_like(e)],-1); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])
        for dz,up in ((0.,1),(-.006,-1)):
            Q=(P+(0,0,dz))@R.T; w=np.cross(Q[5,1]-Q[5,0],Q[6,0]-Q[5,0])[2]; skin(m,Q if w*up>0 else Q[:,::-1],k,size=(0,0))
        E=np.stack([P[-1],P[-1]+(0,0,-.006)],0)@R.T; o=R@np.array([0,-1.,0]); w=np.cross(E[0,1]-E[0,0],E[1,0]-E[0,0])@o; skin(m,E if w>0 else E[:,::-1],k,size=(0,0))
    for a in range(4): a_=np.pi/4+a*np.pi/2; u=np.linspace(0,1,9); tube(m,np.c_[np.cos(a_)*1.414*(.010+(H_-.010)*u),np.sin(a_)*1.414*(.010+(H_-.010)*u),-.016-.064*u**.78+.011*u**3],.0032,k,6)
    tube(m,[(0,0,-.022),(0,0,-.010),(0,0,.004)],np.array([.011,.012,.004]),k,10); b=.0785
    th=np.linspace(0,2*np.pi,13); tube(m,np.c_[.009*np.cos(th),0*th,.012+.009*np.sin(th)],.0022,k,6); tube(m,[(0,0,.020),(0,0,.075)],.0024,k,6)
    for z0,z1,h in ((-.099,-.088,b+.004),(-.203,-.192,b+.003),(-.222,-.203,b+.009)): block(m,(-h,-h,z0),(h,h,z1),k,bev=.002)
    for sx in (-1,1):
        for sy in (-1,1):
            block(m,(sx*b-.0042,sy*b-.0042,-.205),(sx*b+.0042,sy*b+.0042,-.09),k,bev=.001); u=np.linspace(0,1,8); tube(m,np.c_[sx*(b+.006+.016*u**2),sy*(b+.006+.016*u**2),-.214-.036*u],.0058-.0022*u,k,8)
    for i in range(4):      # panes
        a=i*np.pi/2; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]); g=b-.001; Q=np.array([(-g,-g,-.193),(g,-g,-.193),(g,-g,-.098),(-g,-g,-.098)])@R.T; m.add('solid',Q,np.array([(0,1,2),(0,2,3)]),np.array([(0,0),(.1,0),(.1,.1),(0,.1)]),'paper',nrm=np.tile(R@np.array([0,-1.,0]),(4,1)),glow=9.)
        block(m,*[np.sort(np.array([p_,q_])@R.T,0)[j] for j,(p_,q_) in ((0,((-.0022,-g-.003,-.195),(.0022,-g+.001,-.095))),(1,((-.0022,-g-.003,-.195),(.0022,-g+.001,-.095))))],k,bev=.0006)
    u=np.linspace(0,1,24); tube(m,np.c_[.008+.150*u,-.02-.03*np.sin(u*3.1),.006-.072*u**.8+.030*np.sin(np.pi*u)*(1-.35*u)],.0021,k,6)      # the cable
    s_=10.87; D=np.arange(-.8,.1,.002); d=float(np.interp(x,c.see(c.at(np.full(len(D),s_),D)+(0,0,1.7))[0][:,0][::-1],D[::-1])); z=np.linspace(1.3,2.1,161); P=np.repeat(c.at(s_,d),161,0); P[:,2]+=z; h=float(np.interp(-y,-c.see(P)[0][:,1],z)); p=c.at(s_,d)[0]+(0,0,h); to=c.C.p[:2]-p[:2]; M=place(tuple(p),math.atan2(to[1],to[0])+math.pi/2-math.radians(21.)); wood.heal(m); check(m,'n33_lamp'); save('props/n33_lamp',m); q=c.see((np.c_[[(H_,0,-.08),(-H_,0,-.08),(0,0,-.25),(0,0,0)],np.ones(4)]@M.T)[:,:3])[0]; print('lamp at %.2f m above the way, pixels'%h,q.round().tolist()); return M
def sheet():
    """own sheet with lettering: dates of the years 11 to 25, invented givers, no line in common with the other sheets"""
    import letters as L; from PIL import Image; nc,nr=12,5; w,h=192,1344; U1,U2=set(),set(); [L.dates(60,90+a,b,U1) for a,b in L.SHEETS.values()]; [L.givers(60,500+a,U2) for a,b in L.SHEETS.values()]; r=np.random.default_rng(3333); Y='十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五'.split(); D_=[]
    while len(D_)<60:
        q='平成'+str(r.choice(Y))+'年'+str(r.choice(L.MON,p=[.075]*12+[.10])).replace('初午','二月初午'); 
        if q not in D_ and q not in U1: D_.append(q)
    G=L.givers(60,3333,U2); S,NM,RO=np.zeros((nr*h,nc*2*w,4),'u1'),np.full((nr*h,nc*2*w,3),(128,128,255),'u1'),np.full((nr*h,nc*2*w),50,'u1')
    for k in range(60):
        cc,rw=k%nc,k//nc; y=(nr-1-rw)*h; L.FONT=L.FONTS[int(r.choice(3,p=(.45,.40,.15)))]; a,pa=L.column(D_[k]+('吉日' if '初午' not in D_[k] else '')+'|'*int(r.random()<.3)+'建之',w,h,float(r.uniform(0,105)),w*float(r.choice([r.uniform(.50,.60),r.uniform(.60,.74),r.uniform(.72,.84)])),seed=33000+k); b,pb=L.column(G[k],w,h,12,w*r.uniform(.56,.92),seed=34000+k); age=float(r.beta(.6,3.)) if r.random()<.72 else float(r.uniform(.45,.95)); fade=0. if r.random()<.55 else float(r.uniform(.05,.55)); gr=float(r.uniform(.002,.019))
        for x,(im,p) in enumerate(((a,pa),(b,pb))): C,M_,Q=L.carve(im,.14/w,33100+2*k+x,p*.14/w,gr,age); C=C.copy(); C[...,:3]=np.clip(C[...,:3]+fade*np.array([105,62,44]),0,255).astype('u1'); v=np.s_[y:y+C.shape[0],(2*cc+x)*w:(2*cc+x+1)*w]; S[v],NM[v],RO[v]=C,M_,Q
    for n,a in (('',S),('_n',NM),('_r',RO)): Image.fromarray(a).save(TEX+'/sign_donor_33%s.png'%n,compress_level=4)
    print(D_[:5],G[:5])
SIGN=dict(file='sign_donor_33.png',n='sign_donor_33_n.png',r='sign_donor_33_r.png',sdf=1,px=[4608,6720],alpha=True,strips=[12,5],rough=.2)
if __name__=='__main__':
    w=sys.argv[1:] or ['sheet','stone','strips','paving','torii','list']; c,T=table(); f=OUT+'/place_night33.json'
    if 'sheet' in w: sheet()
    if 'stone' in w: stone()
    if 'strips' in w: strips()
    if 'strips' in w or 'litter' in w: litter(c)
    if 'paving' in w: relief(c)
    if 'torii' in w: json.dump(build_torii(c,T),open(OUT+'/place_night33_torii.json','w'))
    if 'list' in w: M=lamp33(c); O=json.load(open(OUT+'/place_night33_torii.json')); json.dump(dict(torii=O,strip=beds(c),lantern=M.round(5).ravel().tolist(),cam=record(c.C,(1280,1280))),open(f,'w')); print('torii',len(O))
