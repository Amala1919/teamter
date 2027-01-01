"""Broad-leaved trees with leaves of real shape: kusu (camphor), shii (chinquapin), kashi (evergreen oak), momiji (maple, 4 colours), under (sakaki, aucuba).
python3 trees.py [kind_a ...]"""
from veg import *
def dome(rs,n,c,ext,lo=-15.,jit=.25,inner=.0):
    """middles of the leaf clouds on a dome: golden angle from the top down to `lo` degrees"""
    z=np.linspace(1,np.sin(np.radians(lo)),n+1)[:-1]+rs.uniform(-.05,.05,n); z=np.clip(z,-1,1); a=np.arange(n)*2.39996+rs.uniform(0,6.28); r=np.sqrt(1-z*z); return A(*c)+np.c_[r*np.cos(a),r*np.sin(a),z]*A(*ext)*(1-rs.uniform(0,jit,(n,1)))
def cloud(rs,c,r,dens,squash=.72,skin=.45,under=-.25):
    """free points of one leaf cloud: in the outer layer, open below"""
    n=int(dens*4*np.pi*r*r); u=ball(rs,n*2); u=u[u[:,2]>under][:n]; lump=1+.16*np.sin(u[:,0]*5+c[0])*np.sin(u[:,1]*5+c[1])+.10*np.sin(u[:,2]*9+c[2]); return c+u*(r*lump*rs.uniform(1-skin,1,len(u))**.6)[:,None]*(1,1,squash)
def disc(rs,c,r,dens,th=.16,sink=.22):
    """free points of a level spray of maple: a shallow dish upside down with a ragged edge"""
    n=int(dens*np.pi*r*r); a=rs.uniform(0,6.28,n); q=np.sqrt(rs.uniform(0,1,n)); e=r*(1+.22*np.sin(a*3+c[0]*7)+.12*np.sin(a*7+c[1]*5)); return c+np.c_[q*e*np.cos(a),q*e*np.sin(a),-sink*r*q*q+rs.normal(0,th,n)*.6]
def parted(s,top=3): I=np.nonzero(s.cnt<=top)[0]; return I[s.Par[I]>=0]
KUSU=[blade(.44,[(.16,.62),(.42,1.),(.70,.72)],stalk=.20,droop=d,fold=f,twist=t,wave=w) for d,f,t,w in ((.18,.16,.2,.10),(.42,.10,-.3,.12),(.05,.22,.1,-.10),(.65,.14,.3,.08))]
KUSU3=[rhomb(.52,m,d,f) for m,d,f in ((.42,.2,.16),(.48,.5,.10),(.40,.05,.22))]
KUSU2=[blade(.46,[(.38,1.)],stalk=.0,droop=d,fold=f) for d,f in ((.2,.16),(.5,.1))]
SHII=[blade(.34,[(.20,.66),(.50,1.),(.78,.62)],stalk=.10,droop=d,fold=f,twist=t,wave=w) for d,f,t,w in ((.20,.14,.2,.05),(.45,.10,-.3,.08),(.10,.20,.1,-.06),(.70,.12,.3,.05))]
SHII3=[rhomb(.42,m,d,f) for m,d,f in ((.48,.2,.14),(.52,.5,.10),(.45,.05,.2))]
SHII2=[blade(.36,[(.42,1.)],droop=d,fold=f) for d,f in ((.25,.14),(.55,.1))]
KASHI=[blade(.36,[(.22,.55),(.55,1.),(.82,.66)],stalk=.14,droop=d,fold=f,twist=t) for d,f,t in ((.15,.16,.2),(.35,.12,-.3),(.05,.22,.1),(.6,.12,.2))]
KASHI3=[rhomb(.43,m,d,f) for m,d,f in ((.54,.2,.14),(.58,.5,.10),(.50,.05,.2))]
KASHI2=[blade(.38,[(.50,1.)],droop=d,fold=f) for d,f in ((.25,.16),(.5,.1))]
MOM=[maple(7,1,.38,RNG(i),droop=d,cup=c,curl=u) for i,(d,c,u) in enumerate(((.20,.05,.1),(.38,.10,.18),(.10,-.02,-.15),(.55,.18,.1),(.30,.0,.25)))]
MOM3=[maple(5,-2,.0,RNG(20+i),droop=d,cup=c,L=(1.,.95,.74,.42)) for i,(d,c) in enumerate(((.25,.05),(.45,.1),(.1,-.03)))]
MOM2=[maple(k,-1,.0,RNG(9+i),droop=d,cup=c,L=(1.,.95,.74,.42)) for i,(k,d,c) in enumerate(((5,.25,.05),(7,.45,.1),(5,.5,.16),(5,.08,-.04)))]
SAKAKI=[blade(.38,[(.20,.62),(.50,1.),(.78,.70)],stalk=.08,droop=d,fold=f,twist=t) for d,f,t in ((.10,.10,.1),(.28,.14,-.2),(.02,.18,.1))]
AUCUBA=[blade(.40,[(.20,.60),(.45,1.),(.66,.92),(.84,.50)],stalk=.08,droop=d,fold=f,twist=t,wave=.06) for d,f,t in ((.30,.14,.1),(.6,.10,-.2),(.15,.2,.1))]
def leafing(rs,F,s,I,mats,shapes,NL,num,ln,size,sag,flat,ang,up,spread,face,wood,m=None,wm=None,dead=0.):
    """shoots on the nodes I, leaves along them. mats=[(material, share or function of (position, random))], shapes=[(up to this height, leaf shapes), ...] from fine to simple"""
    per=max(1,int(round(NL/num/len(I)))); nT=int(NL/num); J=rs.permutation(np.tile(I,per+1))[:nT]; out=s.P[J]-s.ctr; out=unit(out); k,o,d,l=twigs(rs,s.P[J],s.dir[J],1,ln,spread,up,out=out*.35); d=unit(d*(1,1,1-.75*flat)); lo=o[:,2]<shapes[0][0]; wood+=shoots(o[lo],d[lo],l[lo],sag=sag); (ribbons(m,o[~lo],d[~lo],l[~lo],rs,*wm,sag=sag) if m is not None else None); o2,p,q,t=along(rs,o,d,l,num,sag,ang=ang,flat=flat)
    n=face(rs,p,q,out[o2]); q=unit(q-UP*rs.uniform(0,.35,len(q))[:,None]*(1-.5*flat)); sz=size*np.clip(rs.normal(1,.17,len(p)),.5,1.45)*(1.05-.25*t); fld=np.sin(o[:,0]*1.9+1)*np.sin(o[:,1]*2.3+2)*np.sin(o[:,2]*2.1)+rs.normal(0,.35,len(o)); hue=.06*fld; ti=tone(rs,len(p),.17,.07)*(np.exp(rs.normal(0,.16,len(l))+.13*fld)[:,None]*np.c_[1+hue,1+.2*hue,1-hue])[o2]
    ch=rs.random(len(p)); cum=0.; who=np.full(len(p),-1); clump=rs.random(len(l))[o2]
    for i,(mt,sh) in enumerate(mats): v=sh(p,clump) if callable(sh) else np.full(len(p),sh); z=(who<0)&(ch<cum+v); who[z]=i; cum=cum+v
    who[who<0]=0
    bare=rs.random(len(l))<dead; who[bare[o2]&(rs.random(len(p))<.86)]=-9      # twigs that have died: bare, a few dry leaves left
    dl=bare[o2]&(who>=0); F.add('dry_brown',shapes[-1][1],p[dl],unit(q[dl]-UP*.8),n[dl],sz[dl]*.8,ti[dl]); who[dl]=-9
    for i,(mt,_) in enumerate(mats):
        zl=-9
        for zh,T in shapes: z=(who==i)&(p[:,2]>=zl)&(p[:,2]<zh); zl=zh; F.add(mt,T,p[z],q[z],n[z],sz[z],ti[z])
def up_face(tilt): return lambda rs,p,q,out: unit(UP*1.+out*.45+ball(rs,len(p))*tilt)
def small_wood(m,w,mat,tint=(1,1,1)): 
    if w: rods(m,w,mat,3,tint)
def finish_all(name,kind,s,mk,rs,bark,rel,tint,flare,mid,far):
    """near, mid and far of one tree"""
    for lv in ('near','mid','far'):
        m=Mesh(); R=RNG(77); timber(m,s,bark,R,rel,tint,flare,**dict(near=dict(q=1.),mid=dict(q=.45,cut=.012),far=dict(q=.22,cut=.05))[lv]); mk(m,lv); keep('%s_%s'%(name,lv),m,height=float(s.P[:,2].max()),crown=float(np.quantile(np.hypot(s.P[:,0]-s.ctr[0],s.P[:,1]-s.ctr[1]),.97)),kind=kind)
def clumps(rs,P,n):
    """n spread places among P and the size of the patch each stands for"""
    from scipy.cluster.vq import kmeans2
    c,l=kmeans2(P,P[rs.choice(len(P),n,replace=False)],iter=4,minit='matrix',rng=rs) if False else kmeans2(P,P[rs.choice(len(P),n,replace=False)],iter=4,minit='matrix'); z=np.bincount(l,minlength=n)>0; return c[z]
# ---------------------------------------------------------------- the kinds
def kusu(v):
    rs=RNG(100+v); H=(18.,16.4,19.4)[v]; W=(7.4,6.6,8.2)[v]; r0=(.50,.42,.60)[v]; s=Skel(); a=rs.uniform(0,6.28); lean=A(np.cos(a),np.sin(a),0)*(.9,.5,1.3)[v]; f=(3.9,5.6,4.6)[v]; z=np.linspace(-.45,f,18); u=np.clip(z/f,0,1)[:,None]; b=A(-np.sin(a),np.cos(a),0); s.path(np.c_[0*z,0*z,z]+lean*u**1.4+b*.22*np.sin(u*4.2))
    c=(lean[0]*1.3,lean[1]*1.3,H*.56); n=(24,20,29)[v]; C=dome(rs,n,c,(W*.78,W*.78,H*.34),-30.,jit=.35); r=rs.uniform(1.6,2.7,n)*(1+.12*(C[:,2]>c[2])); s.link(rs,C-UP*r[:,None]*.35,bal=.28,low=f*.72,step=.35,wob=.06); att=np.concatenate([cloud(rs,q,w,14.) for q,w in zip(C,r)]); s.grow(rs,att,.22,1.5,.31,up=.06,low=f); s.finish(r0,.0032); s.ctr=A(c[0],c[1],H*.45); s.v=v; return s,rs,H
def kusu_leaves(s,rs,m,lv,K):
    I=parted(s,2); F=Foliage(); w=[]
    if lv=='near': leafing(rs,F,s,I,[('ever_new',lambda p,c:np.where(c>.84,.75,.02)),('kusu_old',.018),('ever_old',.012),('kusu',1.)],[(6.2,KUSU),(8.5,KUSU2),(99,KUSU3)],(150000,130000,175000)[s.v],12,.21,.112,.12,.15,58,.25,.75,up_face(.55),w,m,('bark_kusu',(.55,.62,.35)),dead=.04); F.build(m,rs); small_wood(m,w,'bark_kusu',(.55,.62,.35))
    else: light(m,lv,s,I,rs,K)
def light(m,lv,s,I,rs,K):
    """leaf cards: a card for every shoot (mid) or for every bough (far)"""
    it,mat,nm,ss,nf,sf,flat=K; P=s.P[I]; out=unit(P-s.ctr)
    if lv=='mid': J=rs.permutation(np.tile(I,nm//len(I)+1))[:nm]; P=s.P[J]; out=unit(P-s.ctr); d=unit(s.dir[J]+out*.3+ball(rs,len(J))*.6)*(1,1,1-.7*flat); n=unit(UP*(.8+flat)+out*.5+ball(rs,len(J))*.5*(1-.5*flat)); cards(m,mat,{k:q for k,q in it.items() if k[0]=='s'},P-unit(d)*ss*.25,d,n,rs.uniform(.8,1.3,len(J))*1.,tone(rs,len(J),.12,.05),rs)
    else: c=clumps(rs,P,nf); out=unit(c-s.ctr); d=unit(out*.8+UP*.3*(1-flat)+ball(rs,len(c))*.5)*(1,1,1-.8*flat); n=unit(out*(.9-.5*flat)+UP*(.5+flat)+ball(rs,len(c))*.35); q={k:q for k,q in it.items() if k[0]=='b'}; h=list(q.values())[0]['h']; cards(m,mat,q,c-unit(d)*h*.5*sf,d,n,rs.uniform(.8,1.25,len(c))*sf,tone(rs,len(c),.14,.05),rs,flat=True)
def shii(v,kind='shii'):
    """grown in a wood: clear stems to 6 or 8 m, crown in the light at 8 to 17 m, a few shoots lower down"""
    sh=kind=='shii'; rs=RNG((200 if sh else 260)+v); H=((15.6,13.8,17.2) if sh else (14.8,13.2,16.2))[v]; W=((4.3,3.7,4.9) if sh else (4.0,3.6,4.4))[v]; ns=((2,1,3),(1,1,2))[not sh][v]; r0=((.19,.20,.18),(.17,.15,.18))[not sh][v]; s=Skel(); a0=rs.uniform(0,6.28); F=[]
    for i in range(ns):
        a=a0+6.28*i/ns+rs.uniform(-.4,.4); e=A(np.cos(a),np.sin(a),0); f=H*rs.uniform(.38,.50); F.append(f); z=np.r_[np.linspace(-.45,1.6,9),np.linspace(1.9,f,int(f/.45))]; u=np.clip(z/f,0,1)[:,None]; g=rs.uniform(.9,1.6) if ns>1 else rs.uniform(.3,.8); w=np.cumsum(rs.normal(0,.016,(len(z),2)),0); w-=np.linspace(0,1,len(z))[:,None]*w[-1]; s.path(np.c_[w,z]+e*(.15*(ns>1)+g*u**1.25)+np.cross(UP,e)*rs.uniform(-.3,.3)*np.sin(u*rs.uniform(3,5.5)))
    f=min(F); n=(24,19,29)[v]; C=dome(rs,n,(0,0,H*.72),(W*.76,W*.76,H*.235),-40.,jit=.4); r=rs.uniform(1.0,1.75,n); s.link(rs,C-UP*r[:,None]*.35,bal=.30,low=f*.8,step=.3,wob=.07); att=[cloud(rs,q,w,22.) for q,w in zip(C,r)]
    s.grow(rs,np.concatenate(att),.18,1.2,.26,up=.10,low=f*.9)
    for _ in range(3): j=rs.integers(8,14); p=s.p[j]; s.grow(rs,p+A(rs.uniform(-.5,.5),rs.uniform(-.5,.5),.35)+rs.normal(0,.20,(26,3)),.10,.9,.14,up=.2,low=1.2)      # shoots from the stem
    s.finish(r0,.0028); s.ctr=A(0,0,H*.60); s.v=v; return s,rs,H
def young(v):
    """young oak or sakaki in the shade: leaves from 1.5 m up to 5 or 8 m, loose, in level tiers"""
    rs=RNG(290+v); H=(9.2,6.2)[v]; W=(2.7,2.0)[v]; r0=(.060,.042)[v]; s=Skel(); e=A(np.cos(v*2.1),np.sin(v*2.1),0); f=H*.80; z=np.r_[np.linspace(-.3,1,6),np.linspace(1.3,f,int(f/.4))]; u=np.clip(z/f,0,1)[:,None]; s.path(np.c_[0*z,0*z,z]+e*.55*u**1.5+np.cross(UP,e)*.18*np.sin(u*5)); n=(38,22)[v]; C=[]; R=[]
    for i in range(n): t=(i+.5)/n; a=i*2.39996+rs.uniform(-.5,.5); q=W*(1.05-.75*t**1.6)*rs.uniform(.30,.95); C.append((q*np.cos(a)+e[0]*.5*t,q*np.sin(a)+e[1]*.5*t,H*(.24+.74*t**.95))); R.append(rs.uniform(.50,.90)*(1.1-.3*t))
    C=np.array(C); s.link(rs,C-UP*.08,bal=.5,low=H*.14,step=.2,wob=.09,lift=.5); s.grow(rs,np.concatenate([disc(rs,q,w,70.,th=.34) for q,w in zip(C,R)]),.13,1.,.20,up=.06,low=H*.16,keepdir=.45); s.finish(r0,.0018); s.ctr=A(0,0,H*.5); s.v=min(v,1); return s,rs,H
def shii_leaves(s,rs,m,lv,K,kind='shii',young_=False):
    I=parted(s,2); F=Foliage(); w=[]; T=[(4.,SHII),(7.5,SHII2),(99,SHII3)] if kind=='shii' else [(4.,KASHI),(7.5,KASHI2),(99,KASHI3)]
    if lv=='near': leafing(rs,F,s,I,[('ever_new',lambda p,c:np.where(c>.80,.80,.03)),(kind,1.) if 0 else ('ever_old',.022),(kind,1.)],T,((46000,27000) if young_ else (125000,100000,150000))[s.v],(8 if young_ else 12),.19,.100 if kind=='shii' else .104,.14,(.55 if young_ else .25),56,.2,.7,up_face(.5),w,m,('bark_shii',(.7,.7,.5)),dead=.05); F.build(m,rs); small_wood(m,w,'bark_shii',(.7,.7,.5))
    else: light(m,lv,s,I,rs,K)
def momiji(v):
    rs=RNG(300+v); H=(7.2,5.8,8.6)[v]; W=(3.9,3.3,4.5)[v]; r0=(.15,.12,.19)[v]; s=Skel(); a=rs.uniform(0,6.28); e=A(np.cos(a),np.sin(a),0); f=(1.35,1.0,1.7)[v]; z=np.linspace(-.35,f,12); u=np.clip(z/f,0,1)[:,None]; s.path(np.c_[0*z,0*z,z]+e*.28*u**1.3+np.cross(UP,e)*.08*np.sin(u*5))
    n=(36,28,46)[v]; C=[]; R=[]
    for i in range(n): t=(i+.5)/n; a=i*2.39996+rs.uniform(-.35,.35); h=f+1.0+(H-f-1.1)*t**.85; q=W*(1.-.72*t**2.2)*rs.uniform(.25,.90); C.append((q*np.cos(a)+e[0]*.4,q*np.sin(a)+e[1]*.4,h-.10*q)); R.append(rs.uniform(.80,1.35)*(1.1-.30*t))
    C=np.array(C); s.link(rs,C-UP*.10,bal=.42,low=f*.8,step=.2,wob=.09,lift=.8); att=np.concatenate([disc(rs,q,w,60.) for q,w in zip(C,R)]); s.grow(rs,att,.12,1.,.16,up=.0,low=f+.3,keepdir=.5,wob=.16); s.finish(r0,.0016); s.ctr=A(e[0]*.3,e[1]*.3,H*.5); s.v=v; return s,rs,H
def leaf_mix(col,s,H):
    W=s.P[:,:2].max()
    def sun(p): return np.clip((p[:,2]-.35*H)/(.5*H),0,1)*.6+np.clip(np.hypot(p[:,0]-s.ctr[0],p[:,1]-s.ctr[1])/W,0,1)*.4
    if col=='red': return [('momiji_red',lambda p,c:.80*np.clip(.55+.7*sun(p),0,1)*(c<.9)),('momiji_wine',lambda p,c:.10*(c>.55)),('momiji_orange',lambda p,c:.05+.45*np.clip(.8-sun(p),0,1)),('momiji_gold',lambda p,c:.02+.25*np.clip(.5-sun(p),0,1)),('momiji_red',1.)]
    if col=='orange': return [('momiji_orange',lambda p,c:np.where(c<.8,.72,.35)),('momiji_red',lambda p,c:.05+.40*sun(p)*(c>.5)),('momiji_gold',lambda p,c:.08+.5*np.clip(.7-sun(p),0,1)),('momiji_orange',1.)]
    if col=='gold': return [('momiji_gold',lambda p,c:np.where(c<.8,.74,.4)),('momiji_orange',lambda p,c:.06+.34*sun(p)*(c>.45)),('momiji_green',lambda p,c:.03+.30*np.clip(.55-sun(p),0,1)),('momiji_gold',1.)]
    return [('momiji_green',lambda p,c:np.clip(1.05-.95*sun(p),.1,.95)),('momiji_gold',lambda p,c:.12+.25*sun(p)),('momiji_orange',lambda p,c:.05+.40*sun(p)*(c>.4)),('momiji_red',lambda p,c:.5*(c>.8)),('momiji_green',1.)]
def momiji_leaves(s,rs,m,lv,K,col='red',H=7.):
    I=parted(s,4); F=Foliage(); w=[]
    if lv=='near': leafing(rs,F,s,I,leaf_mix(col,s,H),[(2.1,MOM[:4]),(3.4,MOM2),(99,MOM3)],(50000,41000,52000)[s.v],8,.20,.078,.12,.80,66,.0,.75,up_face(.42),w,m,('bark_momiji',(.75,.45,.38))); F.build(m,rs); small_wood(m,w,'bark_momiji',(.75,.45,.38))
    else: light(m,lv,s,I,rs,K)
def sample_spray(mats,T,num,ln,size,flat,ang,n,wid,seed,bark,tint=(1,1,1)):
    """a flat bunch of shoots to take the picture of: lies in the x-y plane, foot at 0, towards +y"""
    rs=RNG(seed); m=Mesh(); F=Foliage(); w=[]
    if n==1: o=np.zeros((1,3)); d=A(0,1,0)[None]; l=A(ln)
    else: t=rs.uniform(.05,1,n); sd=rs.choice([-1,1],n); o=np.c_[sd*rs.uniform(0,1,n)*wid*.42*np.sin(np.pi*np.clip(t*.85+.1,0,1)),t*ln*.86,rs.normal(0,.06*ln,n)]; d=unit(np.c_[sd*rs.uniform(.2,1.,n),rs.uniform(.4,1.,n),rs.normal(0,.3,n)]); l=rs.uniform(.6,1.2,n)*.16; w+=[(np.array([(0,y*.55,0),(x*.55,y*.75,z*.5),(x,y,z)]),A(.004,.003,.0015)*max(1,ln)) for x,y,z in o[::3]]+[(np.array([(0,0,0),(0,ln*.5,0),(.02,ln*.9,0)]),A(.006,.005,.002)*max(1,ln))]
    w+=shoots(o,d,l,sag=0.); k,p,q,t=along(rs,o,d,l,num,0.,ang=ang,flat=0.); q=unit(q*(1,1,.35)); nn=unit(A(0,0,1)+ball(rs,len(p))*.45); sz=size*np.clip(rs.normal(1,.16,len(p)),.6,1.4); ti=tone(rs,len(p),.15,.08); ch=rs.random(len(p)); cum=0
    for mt,sh in mats: z=(ch>=cum)&(ch<cum+sh); cum+=sh; F.add(mt,T,p[z],q[z],nn[z],sz[z],ti[z])
    F.build(m,rs); rods(m,w,bark,3,tint); return m
def pictures(kind,mats,T,num,ln,size,ang,bark,tint=(1,1,1),bough=1.5,nb=95,px=512):
    q=leaves_json(); col={k:np.array(v['color']) for k,v in q.items() if 'color' in v}; Ts=[]
    for i,(n,l) in enumerate(((3,ln),(4,ln),(nb,bough),(int(nb*1.15),bough))):
        m=sample_spray(mats,T,num,l if n>9 else ln*1.5,size,0,ang,n,l if n>9 else ln*.9,40+i,bark,tint); P=np.concatenate([B['pos'] for B in m.arrays().values()]); h=P[:,1].max()*1.02; y0=min(P[:,1].min(),0)*1.02; w=max(np.abs(P[:,0]).max()*2.04,.01); Ts.append((('s%d'%i if n<9 else 'b%d'%i),paint(m,(px,px),A(1,0,0),A(0,1,0),(-w/2,y0,w/2,h),col),w,h-y0))
    return sheet(kind,Ts,mats[0][0])
CARD=dict(kusu=([('kusu',.83),('ever_new',.13),('kusu_old',.025),('ever_old',.015)],KUSU,11,.20,.098,58,'bark_kusu',(.55,.62,.35)),shii=([('shii',.80),('ever_new',.17),('ever_old',.03)],SHII,11,.20,.094,56,'bark_shii'),kashi=([('kashi',.80),('ever_new',.17),('ever_old',.03)],KASHI,11,.20,.102,56,'bark_shii'),
    momiji_red=([('momiji_red',.64),('momiji_wine',.07),('momiji_orange',.23),('momiji_gold',.06)],MOM,8,.15,.072,62,'bark_momiji'),momiji_orange=([('momiji_orange',.72),('momiji_red',.12),('momiji_gold',.16)],MOM,8,.15,.072,62,'bark_momiji'),momiji_gold=([('momiji_gold',.80),('momiji_orange',.14),('momiji_green',.06)],MOM,8,.15,.072,62,'bark_momiji'),momiji_green=([('momiji_green',.62),('momiji_gold',.20),('momiji_orange',.18)],MOM,8,.15,.072,62,'bark_momiji'))
_it={}
def items(k):
    if k not in _it: _it[k]=pictures(k,*CARD[k],bough=1.1 if 'momiji' in k else 1.7,nb=80 if 'momiji' in k else 130)
    return _it[k],'cards_'+k
# understorey: sakaki (a), aucuba (b), young oak (c)
def under(v):
    rs=RNG(400+v); H=(2.9,1.6,2.2)[v]; s=Skel(); n=(2,7,2)[v]; W=(.85,.75,.70)[v]
    for i in range(n): a=6.28*i/n+rs.uniform(-.4,.4); z=np.linspace(-.12,H*(.24 if v!=1 else .25)*rs.uniform(.8,1.2),8); u=np.clip(z/z[-1],0,1)[:,None]; s.path(np.c_[0*z,0*z,z]+A(np.cos(a),np.sin(a),0)*(.04+.20*u**1.3)+np.r_[[np.zeros(3)],np.cumsum(rs.normal(0,.008,(7,3)),0)]*(1,1,0))
    k=int((520,210,300)[v]); z=rs.uniform((.20,.20,.30)[v],1,k)**.8; a=rs.uniform(0,6.28,k); q=np.sqrt(rs.uniform(.02,1,k))*W*np.sin(np.pi*np.clip(z*.80+.16,0,1))**.7; s.grow(rs,np.c_[q*np.cos(a),q*np.sin(a),z*H],.09,3.,.13,up=.25,wob=.12,low=H*.12); s.finish((.021,.010,.017)[v],.0016); s.ctr=A(0,0,H*.35); return s,rs,H
def under_mesh(v,lv):
    s,rs,H=under(v); m=Mesh(); timber(m,s,'bark_shii',RNG(5),'none',(.75,.78,.6),None,thick=.018,q=1. if lv=='near' else .5); I=parted(s,2); F=Foliage(); w=[]; T=(SAKAKI,AUCUBA,KASHI)[v]; N=(4600,640,2000)[v]; sz=(.082,.150,.095)[v]
    if lv!='near': N=int(N*(.45 if lv=='mid' else .12)); sz=sz*(1.4 if lv=='mid' else 2.4); T=[blade(.42,[(.45,1.)],droop=.3,fold=.14)]
    leafing(rs,F,s,I,[('under',.97),('ever_old',.03)],[(9,T)],N,(9,6,8)[v],(.16,.10,.14)[v],sz,.1,(.55,.1,.2)[v],(62,70,58)[v],.3,.6,up_face(.4),w); F.build(m,rs); small_wood(m,w,'bark_shii',(.5,.75,.35)); keep('under_%s_%s'%('abc'[v],lv),m,height=H,crown=(.75,.75,.65)[v],kind='under')
def make(name):
    k,v=name.rsplit('_',1); v='abc'.index(v); K0=lambda c:(*items(c),)
    if k=='kusu': s,rs,H=kusu(v); K=(*items('kusu'),9500,.30,720,.98,0.); finish_all(name,k,s,lambda m,lv:kusu_leaves(s,RNG(7),m,lv,K),rs,'bark_kusu','kusu',(.46,.41,.33),(1.35,.40,6),0,0)
    elif k in('shii','kashi'): s,rs,H=shii(v,k); K=(*items(k),8000,.28,600,.80,.1); finish_all(name,k,s,lambda m,lv:shii_leaves(s,RNG(8),m,lv,K,k),rs,'bark_shii','shii',(.32,.285,.225) if k=='shii' else (.28,.255,.205),(.6,.35,5),0,0)
    elif k=='young': s,rs,H=young(v); K=(*items('kashi'),3000,.28,160,.62,.5); finish_all(name,k,s,lambda m,lv:shii_leaves(s,RNG(8),m,lv,K,'kashi',True),rs,'bark_shii','shii',(.30,.27,.215),(.4,.2,4),0,0)
    elif k.startswith('momiji'): s,rs,H=momiji(v); K=(*items(k),6500,.20,560,.78,.75); finish_all(name,k,s,lambda m,lv:momiji_leaves(s,RNG(9),m,lv,K,k.split('_')[1],H),rs,'bark_momiji','momiji',(.50,.45,.39),(.55,.22,5),0,0)
    elif k=='under': [under_mesh(v,lv) for lv in('near','mid','far')]
if __name__=='__main__':
    leaves_json(); import time
    for n in sys.argv[1:]: t=time.time(); make(n); print('   %.0f s'%(time.time()-t),flush=True)
