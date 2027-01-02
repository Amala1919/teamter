"""The wood, put together from boughs: a few dozen boughs with real leaves (plants/<kind>_bough<n>, bare ones twig_bough<n>) and the wood of trunks and limbs (plants/<kind>_wood<n>) with the places where boughs grow (forest.json).
place.py builds every tree out of them (assemble), so no two trees are alike, leaves keep their true size, crowns have holes and twigs cross them. python3 forest.py [kind ...]"""
from veg import *; import zlib
from trees import KUSU2,SHII2,KASHI2,SAKAKI,MOM2
from conifers import CORD,FAN
LX=[blade(w,[(y,1.)],stalk=.06,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.36,.52,.25,.16,.2),(.33,.55,.6,.10,-.3),(.38,.48,.08,.22,.1),(.34,.56,.9,.12,.3))]
SX=[blade(w,[(y,1.)],stalk=.06,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.33,.42,.3,.14,.2),(.30,.46,.7,.10,-.3),(.35,.40,.1,.2,.1))]
KX=[blade(w,[(y,1.)],stalk=.16,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.48,.40,.3,.16,.2),(.44,.44,.6,.10,-.3),(.50,.38,.1,.22,.1))]
FULL=lambda y:[(.10,.42),(y*.55,.84),(y,1.),(y+(1-y)*.42,.80),(y+(1-y)*.74,.36)]
def near_(L): return [blade(w,FULL(y),stalk=s,droop=d*1.15,fold=f*1.2,twist=t) for w,y,d,f,t,s in L]
NEAR=dict(kashi=near_([(.36,.52,.25,.16,.2,.06),(.33,.55,.6,.10,-.3,.06),(.38,.48,.08,.22,.1,.06),(.34,.56,.9,.12,.3,.06)]),shii=near_([(.33,.42,.3,.14,.2,.06),(.30,.46,.7,.10,-.3,.06),(.35,.40,.1,.2,.1,.06)]),kusu=near_([(.48,.40,.3,.16,.2,.16),(.44,.44,.6,.10,-.3,.16),(.50,.38,.1,.22,.1,.16)])); NEAR['hisa']=near_([(.42,.56,.2,.10,.2,.05),(.38,.60,.4,.08,-.3,.05),(.44,.52,.1,.16,.1,.05)]); NEAR['tsubaki']=near_([(.56,.46,.25,.20,.2,.08),(.52,.50,.5,.14,-.2,.08),(.58,.44,.1,.26,.1,.08)]); NEAR['shiro']=near_([(.36,.50,.5,.14,.2,.12),(.33,.54,.9,.10,-.3,.12),(.38,.46,.3,.20,.1,.12)])
def bitten(t,j,k):
    """a leaf that a caterpillar has been at: a bay in one side, or the tip gone"""
    t={a:np.array(b) for a,b in t.items()}; V=t['V']; e=max(i for i in range(len(V)) if V[i,1]>.97) if (V[:,1]>.97).any() else len(V)-1
    if k=='side': V[1+3*j+(0 if j%2 else 2)]=V[2+3*j]+.16*(V[1+3*j+(0 if j%2 else 2)]-V[2+3*j])
    else: V[e]=V[e]*.0+(V[e-3]+V[e-1])/2+(V[e-2]-(V[e-3]+V[e-1])/2)*.4
    return t
for k_ in NEAR: NEAR[k_]=NEAR[k_]*2+[bitten(NEAR[k_][0],2,'side'),bitten(NEAR[k_][1],3,'side'),bitten(NEAR[k_][2],0,'tip')]
NEAR['young']=NEAR['fresh']=NEAR['kashi']
HX=[blade(w,[(y,1.)],stalk=.05,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.42,.56,.2,.10,.2),(.38,.60,.4,.08,-.3),(.44,.52,.1,.16,.1))]
CX=[blade(w,[(y,1.)],stalk=.08,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.56,.46,.25,.20,.2),(.52,.50,.5,.14,-.2),(.58,.44,.1,.26,.1))]
OX=[blade(w,[(y,1.)],stalk=.12,droop=d,fold=f,twist=t) for w,y,d,f,t in ((.36,.50,.5,.14,.2),(.33,.54,.9,.10,-.3),(.38,.46,.3,.20,.1))]
BOUGH=dict(      # shapes, length, laterals, leaves a shoot, leaf shapes and size, sag, how level, materials (share: shoots that are young, leaves that are old)
 kashi=dict(n=12,L=(1.5,2.3),lat=13,num=8,T=LX,size=.092,sag=.16,flat=.35,mat='kashi',new=.16,old=.005,bark='bark_shii',tint=(.42,.38,.30)),
 fresh=dict(n=6,L=(1.0,1.7),lat=12,num=7,T=LX,size=.074,sag=.12,flat=.5,mat='ever_new',new=.0,old=.01,bark='bark_shii',tint=(.44,.44,.32)),
 hisa=dict(n=6,L=(.8,1.4),lat=13,num=11,T=HX,size=.046,sag=.10,flat=.80,mat='hisa',new=.10,old=.006,bark='bark_shii',tint=(.42,.36,.28)),
 tsubaki=dict(n=6,L=(.8,1.4),lat=9,num=7,T=CX,size=.086,sag=.12,flat=.45,mat='tsubaki',new=.07,old=.008,bark='bark_shii',tint=(.55,.52,.44)),
 shiro=dict(n=6,L=(1.0,1.7),lat=9,num=7,T=OX,size=.128,sag=.16,flat=.30,mat='shiro',new=.10,old=.010,bark='bark_shii',tint=(.46,.48,.34)),
 shii=dict(n=12,L=(1.4,2.2),lat=14,num=9,T=SX,size=.078,sag=.12,flat=.25,mat='shii',new=.13,old=.008,bark='bark_shii',tint=(.46,.42,.34)),
 young=dict(n=10,L=(.8,1.4),lat=9,num=7,T=LX,size=.096,sag=.14,flat=.60,mat='kashi',new=.20,old=.005,bark='bark_shii',tint=(.42,.44,.30)),
 kusu=dict(n=10,L=(1.5,2.4),lat=14,num=8,T=KX,size=.082,sag=.18,flat=.15,mat='kusu',new=.14,old=.02,bark='bark_kusu',tint=(.46,.48,.32)),
 **{'momiji'+c:dict(n=8,L=(1.0,1.8),lat=13,num=7,T=MOM2,size=.070,sag=.10,flat=.92,mat='momiji_'+c,new=.0,old=.0,bark='bark_momiji',tint=(.50,.44,.38),mix=x) for c,x in dict(red=(('momiji_red',.70),('momiji_wine',.08),('momiji_orange',.17),('momiji_gold',.05)),orange=(('momiji_orange',.66),('momiji_red',.14),('momiji_gold',.20)),gold=(('momiji_gold',.74),('momiji_orange',.16),('momiji_green',.10)),green=(('momiji_green',.62),('momiji_gold',.20),('momiji_orange',.18))).items()})
SORT={('kashi',v):'kashi_b' for v in (6,7,8)}|{('kashi',v):'kashi_w' for v in (9,10,11)}|{('shii',v):'shii_b' for v in (6,7,8)}|{('shii',v):'shii_w' for v in (9,10,11)}|{('young',v):'kashi_b' for v in (6,7)}|{('young',v):'kashi_w' for v in (8,9)}      # leaves of a cooler and a warmer green, so that no two trees have one colour
def spine(rs,o,d,L,n,sag,wob):
    """a twig that wanders and sags"""
    P=[np.array(o,float)]; d=unit(np.array(d,float)); s=L/(n-1)
    for i in range(n-1): d=unit(d+rs.normal(0,wob,3)-UP*sag*(.6+.8*i/n)*s/max(L,.3)); P.append(P[-1]+d*s)
    P=np.array(P); P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]; P[2:-1]=.25*P[1:-2]+.5*P[2:-1]+.25*P[3:] if len(P)>4 else P[2:-1]; return P      # wood bends, it has no kinks
def at(P,t): x=np.clip(t,0,.999)*(len(P)-1); i=int(x); return P[i]*(1-x+i)+P[i+1]*(x-i),unit(P[i+1]-P[i])
def twiggy(rs,q,L,bare=.10):
    """stalk, laterals and shoots of a bough along +y; returns chains of wood and the shoots (place, direction, length, dead)"""
    ax=spine(rs,(0,0,0),(rs.normal(0,.08),1,rs.uniform(-.05,.28)),L,13,q['sag']*1.5,.07); r0=.0062*L+.0025; W=[(ax,np.linspace(r0,.0022,13))]; S=[]; sd=rs.choice([-1,1])
    for i,t in enumerate(np.sort(np.clip(np.linspace(.12,.98,q['lat'])+rs.normal(0,.035,q['lat']),.06,.99))):
        o,d=at(ax,t); sd=-sd if rs.random()<.85 else sd; x=unit(np.cross(d,UP)); a=np.radians(rs.normal(52,13)); e=rs.normal(.10,.36*(1-q['flat'])); l=L*(.44*(1-t)**.75+.12)*rs.uniform(.50,1.25); dd=unit(d*np.cos(a)+x*sd*np.sin(a)+UP*e); n=max(4,int(l/.09)+2); P=spine(rs,o,dd,l,n,q['sag'],.13); W.append((P,np.linspace(.0030+.0035*l,.0014,n))); dead=rs.random()<bare
        for k in range(max(2,int(l/.062))): u=rs.uniform(.22,1)**.8; p,v=at(P,u); y=unit(np.cross(v,UP)); S.append((p,unit(v*rs.uniform(.4,1.2)+y*rs.choice([-1,1])*rs.uniform(.3,1.1)+UP*rs.normal(.16,.42*(1-.6*q['flat']))),rs.uniform(.06,.20),dead))
        S.append((P[-1],unit(P[-1]-P[-2]),rs.uniform(.06,.14),dead))
    for k in range(5): p,v=at(ax,rs.uniform(.6,1)); S.append((p,unit(v+ball(rs,1)[0]*.7),rs.uniform(.07,.18),False))
    return W,S
def bough(kind,v,close=False):
    q=BOUGH[kind]; q=dict(q,T=NEAR[kind]) if close else q; rs=RNG(5000+zlib.crc32(kind.encode())%1000*10+v); L=rs.uniform(*q['L']); W,S=twiggy(rs,q,L); m=Mesh(); o=np.array([s[0] for s in S]); d=np.array([s[1] for s in S]); l=np.array([s[2] for s in S]); dead=np.array([s[3] for s in S]); g=~dead|(rs.random(len(S))<.05); k,p,a,t=along(rs,o[g],d[g],l[g],q['num'],sag=.25,t0=.30,ang=54,flat=q['flat']*.5,jit=.45); n=len(p); lost=rs.random(n)<.16; gr=np.nonzero(g)[0][k]
    nn=unit(UP*.95+d[gr]*.35+ball(rs,n)*.62); a=unit(a-UP*(rs.uniform(0,.75,n)*(1-.5*q['flat']))[:,None]); sz=q['size']*np.clip(np.exp(rs.normal(-.03,.20,n)+RNG(4200+v).normal(0,.24,len(S))[gr])*(1.16-.42*t),.35,1.7)      # leaves of one bush differ: shoot by shoot, smaller towards the tip
    sh=np.exp(rs.normal(0,.17,len(S)))[gr]; out_=np.clip(o[:,1]/L,0,1); new=(rs.random(len(S))<q['new']*2.2*(out_>.62))[gr]&(t>.55)      # fresh leaves only at the tips
    c=rs.random(n); who=np.where(dead[gr],3,np.where(new,1,np.where(c<q['old'],2,0))); ti=tone(rs,n,.13,.035)*(sh**.7*(.70+.42*out_[gr]))[:,None]; F=Foliage()      # one colour to a bough, darker towards the trunk
    if 'mix' in q:      # maple: colours by shoot and by leaf
        u=(.6*rs.random(len(S))[gr]+.4*rs.random(n)); u=np.argsort(np.argsort(u))/n; cm=0.
        for mt,w_ in q['mix']: z=(u>=cm)&(u<cm+w_)&~lost&(who!=3); cm+=w_; F.add(mt,q['T'],p[z],a[z],nn[z],sz[z],ti[z])
        who[:]=-1
    for i,mt in enumerate((SORT.get((kind,v),q['mat']),'ever_new','ever_old','dry_brown')): z=(who==i)&~lost; F.add(mt,q['T'],p[z],a[z],nn[z],sz[z]*(.9 if i==1 else 1.),ti[z])
    F.build(m,rs); rods(m,W,q['bark'],4,q['tint']); rods(m,[(np.array([x,x+y*z]),A(.0016,.0007)) for x,y,z in zip(o,d,l)],q['bark'],3,tuple(.9*c_ for c_ in q['tint'])); keep('%s_bough%d%s'%(kind,v,'_close' if close else ''),m,L=float(L))
def bare(v):
    """dead or leafless twigs that cross the holes"""
    rs=RNG(5900+v); q=dict(sag=.10,lat=11,flat=.2); L=rs.uniform(1.2,2.3); W,S=twiggy(rs,q,L); m=Mesh(); k=rs.random(len(S))<.55; rods(m,W,'bark_shii',4,(.50,.44,.38)); rods(m,[(np.array([s[0],s[0]+s[1]*s[2]*.5+rs.normal(0,.006,3),s[0]+s[1]*s[2]]),A(.0018,.0013,.0007)) for s,z in zip(S,k) if z],'bark_shii',3,(.52,.45,.38)); keep('twig_bough%d'%v,m,L=float(L))
def cone_bough(kind,v):
    """cedar: stiff, drooping, its tufts turned up at the ends; cypress: level, sprays like hanging fans"""
    rs=RNG((6000 if kind=='sugi' else 6100)+v); sg=kind=='sugi'; L=rs.uniform(1.5,2.4); q=dict(sag=.55 if sg else .34,lat=15 if sg else 17,flat=.55 if sg else .85); W,S=twiggy(rs,q,L,.07); m=Mesh(); F=Foliage(); P=[];D=[];TT=[]
    for o,d,l,dead in S:
        if dead and rs.random()<.8: continue
        k=7 if sg else rs.integers(1,4); u=rs.uniform(0,1,k); P.append(o+d*(l*u)[:,None]); D.append(unit(d*(.9 if sg else 1.)+ball(rs,k)*(.75 if sg else .30)+UP*(.34 if sg else -.32))); TT.append(np.full(k,np.exp(rs.normal(0,.16))))
    P,D,TT=np.concatenate(P),np.concatenate(D),np.concatenate(TT); n=len(P); c=rs.random(n); ti=tone(rs,n,.15,.06)*TT[:,None]; nn=unit(UP+ball(rs,n)*(.5 if sg else .28)); sz=rs.uniform(.11,.20,n) if sg else rs.uniform(.11,.22,n)
    for mt,z in ((kind,c>=.12),(kind+('_bronze' if sg else '_dead'),(c<.12)&(c>=(.03 if sg else .09)))): F.add(mt,CORD if sg else FAN,P[z],D[z],nn[z],sz[z],ti[z])
    F.build(m,rs); b='bark_'+kind; rods(m,W,b,4,(.50,.42,.36)); keep('%s_bough%d'%(kind,v),m,L=float(L))
def join(m,g,M):
    """lays a finished part into another mesh"""
    a=Mesh.load(GEO+'/plants/%s.npz'%g); N=np.linalg.inv(M[:3,:3])
    for b,B in a.arrays().items():
        for i in np.unique(B['mat'][:,0]):
            k=B['mat'][:,0]==i; re=np.cumsum(k)-1; T=B['tri'][k[B['tri'][:,0]]]; m.add(b,B['pos'][k]@M[:3,:3].T+M[:3,3],re[T],B['uv'][k],a.names[int(i)],nrm=unit(B['nrm'][k]@N),tint=B['tint'][k],size=B['size'][k])
def stand(p,d,s,roll=0.):
    """frame of a bough that starts at p and runs along d"""
    d=unit(np.array(d,float)); u=unit(np.cross(d,UP)+1e-6); n=np.cross(u,d); c,z=np.cos(roll),np.sin(roll); u,n=u*c+n*z,n*c-u*z; M=np.eye(4); M[:3,:3]=np.stack([u*s,d*s,n*s],1); M[:3,3]=p; return M
def bunch(kind,v,only=False):
    """several boughs in one part, so that fewer things have to be placed. youngbush: a bush from one foot; kashiclump: a short limb with five to seven boughs; returns what it was made from, for the light version"""
    rs=RNG((8300 if kind=='youngbush' else 8400)+v); E=[]
    if kind=='youngbush':
        for k in range(int(rs.integers(6,11))): a=k*2.39996+rs.uniform(-.5,.5); e=rs.uniform(.30,1.25); t=(0,1,2)[v%3]; oth={9:'hisa',10:'hisa',11:'tsubaki',12:'tsubaki',13:'shiro'}.get(v); j=int(rs.integers(6)) if t==0 else int(rs.integers(6,8)) if t==1 else int(rs.integers(8,10)); E.append(('%s_bough%d'%((oth,rs.integers(6)) if oth else ('young',j)),stand(A(math.cos(a)*.06,math.sin(a)*.06,0),(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)),rs.uniform(.75,1.15),rs.normal(0,.3))))
    else:
        sp='shii' if v in(2,5,7) else 'kashi' if v<8 else ('hisa','tsubaki','shiro')[(v-8)//2]; t=(0,6) if v>7 else {0:(0,6),1:(6,9),2:(0,6),3:(9,12),4:(0,6),5:(6,9),6:(6,9),7:(9,12)}[v]; L=1.3; P=spine(rs,(0,0,0),(0,1,rs.uniform(-.02,.15)),L,7,.12,.10); E.append((None,P))
        for k in range(int(rs.integers(5,8))): u=1. if k==0 else rs.uniform(.15,.95); p,d=at(P,u); x=unit(np.cross(d,UP)); E.append(('%s_bough%d'%(sp,rs.integers(*t)),stand(p,d*(1. if k==0 else .7)+(0 if k==0 else x*rs.choice([-1,1])*rs.uniform(.4,1.2))+UP*rs.normal(-.05,.28),rs.uniform(.62,.95),rs.normal(0,.35))))
    if only: return E
    m=Mesh()
    for g,M in E:
        if g is None: rods(m,[(M,np.linspace(.024,.010,len(M)))],'bark_shii',5,(.55,.56,.43))
        else: join(m,g,M)
    keep('%s_bough%d'%(kind,v),m); return E
def roots(v):
    """roots that run over the ground from the foot of a tree, dive and come up again"""
    rs=RNG(8600+v); m=Mesh(); a0=rs.uniform(0,6.28); W=[]
    for k in range(int(rs.integers(4,7))):
        a=a0+k*6.28/5+rs.normal(0,.35); L=rs.uniform(.55,1.6); n=int(L/.07)+2; d=A(math.cos(a),math.sin(a),0); P=[d*.16]; 
        for _ in range(n): d=unit(d+A(*rs.normal(0,.17,2),0)); P.append(P[-1]+d*.07)
        P=np.array(P); t=np.linspace(0,1,len(P)); r=.040*rs.uniform(.45,1.25)*(1-t)**1.35+.0035; wave=np.cumsum(rs.normal(0,1,len(P))); wave=np.interp(t,np.linspace(0,1,7),rs.normal(0,1,7)); P[:,2]=r*(.10-.85*t+.55*wave)-.010*t+.05*(1-t)**5      # most of it lies in the earth, only the back shows, and it dives again and again; W.append((P,r))
        if rs.random()<.7: j=rs.integers(3,max(4,len(P)//2)); d=unit(P[j+1]-P[j]); x=A(-d[1],d[0],0)*rs.choice([-1,1]); Q=[P[j]]; e=unit(d+x*.7); [Q.append(Q[-1]+(unit(e+A(*rs.normal(0,.2,2),0)))*.09) for _ in range(int(rs.integers(5,12)))]; Q=np.array(Q); u=np.linspace(0,1,len(Q)); q=r[j]*.7*(1-u)+.005; Q[:,2]=q*(.0-1.1*u)-.006*u; W.append((Q,q))
    rods(m,W,'bark_shii',7,(.60,.57,.47)); keep('root_%s'%'abcdef'[v],m)
BUNCH=dict(youngbush=14,kashiclump=14)
# ---------------------------------------------------------------- trees
TREE=dict(      # height, first limb, reach of the crown, limbs, radius of the trunk (as the older trees had it, so places can stay), sway
 kashi=dict(H=(14.6,12.6,16.2,13.6),h0=(.36,.42,.33,.46),W=(3.5,3.0,4.0,3.2),n=(11,9,13,9),r=.20,sway=.5,bark='bark_kashi',rel='shii',tint=(.58,.58,.56),flare=(.6,.35,5)),
 shii=dict(H=(15.4,13.4,17.0,14.2),h0=(.34,.40,.30,.44),W=(3.9,3.3,4.4,3.5),n=(12,10,14,10),r=.24,sway=.7,bark='bark_shii',rel='shii',tint=(.58,.57,.55),flare=(.6,.35,5)),
 young=dict(H=(8.4,6.0,7.2,5.0),h0=(.26,.22,.34,.20),W=(1.9,1.5,1.7,1.3),n=(10,8,8,7),r=.055,sway=.35,bark='bark_kashi',rel='shii',tint=(.52,.50,.47),flare=(.9,.14,5)),
 dead=dict(H=(11.0,9.0,12.5,7.5),h0=(.42,.50,.38,.45),W=(2.0,1.6,2.3,1.4),n=(7,6,8,5),r=.13,sway=.5,bark='bark_shii',rel='shii',tint=(1.30,1.34,1.24),flare=(.5,.3,5)),
 youngrim=dict(H=(8.5,6.6,10.,5.4),h0=(.07,.06,.10,.05),W=(2.5,2.1,2.9,1.9),n=(15,13,17,12),r=.095,sway=.5,bark='bark_kashi',rel='shii',tint=(.55,.54,.51),flare=(.8,.16,5)),
 kusu=dict(H=(18.0,16.0,19.5,17.0),h0=(.26,.34,.24,.30),W=(6.4,5.4,7.2,5.8),n=(13,11,15,12),r=.48,sway=.9,bark='bark_kusu',rel='kusu',tint=(.62,.60,.57),flare=(1.2,.45,6)),
 momiji=dict(H=(7.0,5.8,8.4,6.4),h0=(.20,.18,.22,.16),W=(3.6,3.1,4.2,3.3),n=(9,8,11,9),r=.14,sway=.45,bark='bark_momiji',rel='momiji',tint=(.52,.47,.40),flare=(.55,.22,5)))
CONE=dict(sugi=dict(H=(23.,20.5,25.,21.5),h0=(.50,.44,.56,.40),W=(2.4,2.0,2.7,2.2),n=(74,64,82,70),r=.30,bark='bark_sugi',rel='sugi',flare=(.55,.45,6)),hinoki=dict(H=(18.,16.,20.,17.),h0=(.56,.50,.60,.52),W=(2.2,1.9,2.4,2.0),n=(66,58,74,62),r=.20,bark='bark_hinoki',rel='hinoki',flare=(.5,.4,5)))
def weathered(m,seed,rel):
    """trunks are not one colour: pale lichen in blotches, dark upright furrows, green moss low down on one side"""
    from scipy.ndimage import map_coordinates as mc; rs=RNG(seed); g=[rs.normal(0,1,(32,32,32)) for _ in range(4)]; nz=lambda i,q:mc(g[i],np.mod(q,32).T,order=1,mode='grid-wrap')
    for k,P in enumerate(m.b['solid']['pos']):
        P=np.asarray(P,float); a=nz(0,P/A(.35,.35,.8)+5)+.6*nz(1,P/A(.12,.12,.2)); gr=np.clip(1-P[:,2]/2.2,0,1)*np.clip(.5+.9*nz(1,P/A(.5,.5,.9)+3),0,1)*.45; T=np.asarray(m.b['solid']['tint'][k],float)*np.exp(.12*a)[:,None]; T=T*(1-gr[:,None])+T*A(.80,1.18,.55)*gr[:,None]; m.b['solid']['tint'][k]=np.clip(T,.03,1.9).astype('f4')
FOOT=dict(      # width of a mesh column (m), share of moss, how far the roots run out (times the radius), swellings where branches have been, flutes
 shii=(.0105,.55,.78,5,.030),kusu=(.0165,.50,.80,6,.040),sugi=(.0100,.40,.62,2,.035),hinoki=(.0100,.35,.58,2,.030),momiji=(.0100,.60,.65,4,.030),kashi=(.0100,.50,.68,7,.045),young=(.0080,.45,.95,4,.040))
_hp={}
def barkheight(bark,u,v):
    """height 0..1 and depth in metres of the bark picture at places u, v (metres), softened to what the mesh can show"""
    from PIL import Image; from scipy.ndimage import map_coordinates,gaussian_filter as gf
    if bark not in _hp: q=json.load(open(TEX+'/materials.json'))[bark]; _hp[bark]=(gf(np.asarray(Image.open(TEX+'/'+q['h']).convert('L').resize((512,512),Image.LANCZOS),float)/255,1.1,mode='wrap'),q['tile'],q['height_mm']/1000)
    h,t,d=_hp[bark]; return map_coordinates(h,[(1-v/t[1]%1.)*512-.5,(u/t[0]%1.)*512-.5],order=1,mode='grid-wrap'),d
def foot(nm,m,P,R,bark,rel,tint,seed,top=6.):
    """the stem of a tree once more in fine mesh, put over the plain one for trees near the ways: the relief of the bark picture stands out in the outline, root flare that runs out into the ground, scars, flutes, moss low down"""
    from scipy.ndimage import gaussian_filter as gf,maximum_filter; w,mo,out,nk,fl=FOOT[rel]; rs=RNG(seed); top=min(top,P[-1,2]-.05); ax=lambda z:np.stack([np.interp(z,P[:,2],P[:,0]),np.interp(z,P[:,2],P[:,1])],-1); z=np.r_[np.arange(-.42,.45,.022),np.arange(.45,3.,.042),np.arange(3.,7.,.085),np.arange(7.,99.,.20)]; z=np.r_[z[z<top-.03],top]; nz_=len(z); rm=float(R[:max(2,len(R)//3+1)].mean()); nc=int(np.clip(2*np.pi*rm/w,30,250)); th=np.linspace(0,2*np.pi,nc,endpoint=False)
    V=np.concatenate([np.asarray(p,float) for p in m.b['solid']['pos']]); V=V[(V[:,2]>-.5)&(V[:,2]<top+.3)]; d=V[:,:2]-ax(V[:,2]); r=np.hypot(*d.T); k=r<np.interp(V[:,2],[.3,.9],[1.9,1.10])*np.interp(V[:,2],P[:,2],R)+.05*(V[:,2]<.5)+.004; V,d,r=V[k],d[k],r[k]; B=np.zeros((nz_,48)); i=np.clip(np.searchsorted(z,V[:,2]),0,nz_-1); j=((np.arctan2(d[:,1],d[:,0])/(2*np.pi)*48)%48).astype(int); np.maximum.at(B,(i,j),r); B=np.maximum(maximum_filter(B,(13,3),mode=('nearest','wrap'))*(z<1.)[:,None],np.interp(z,P[:,2],R)[:,None]*1.03); B=gf(B,(2.5,1),mode=('nearest','wrap')); T=np.arange(nc)/nc*48; a=np.floor(T).astype(int)%48; u=T-np.floor(T); B=B[:,a]*(1-u)+B[:,(a+1)%48]*u
    n=lambda sx,sz:(lambda q:q/q.std())(gf(rs.normal(0,1,(nz_,nc)),(max(sz/.05,.6),max(sx/max(w,2*np.pi*rm/nc),.6)),mode=('nearest','wrap'))); TH,Z=np.meshgrid(th,z); Rz=np.interp(z,P[:,2],R)[:,None]; hp,dp=barkheight(bark,TH*rm,Z); dp=dp*np.clip(Rz/.12,.25,1.); kn=np.zeros((nz_,nc)); pit=kn.copy()
    for _ in range(nk):      # scars of fallen branches: a swollen ring with a hollow
        z0=rs.uniform(.5,min(top,7.)); t0=rs.uniform(0,2*np.pi); s_=np.clip(rs.uniform(.035,.085)*(rm/.2)**.6,.012,.13); dx=(np.angle(np.exp(1j*(TH-t0))))*Rz; dy=(Z-z0)*.72; q=np.hypot(dx,dy)/s_; kn+=s_*rs.uniform(.22,.48)*np.exp(-(np.maximum(q-.35,0)/.75)**2); pit=np.maximum(pit,np.exp(-(q/.34)**2)*(rs.random()<.75))
    flute=sum(np.sin(c*TH+rs.uniform(0,6.28)+np.interp(z,np.linspace(-.5,top,7),np.cumsum(rs.normal(0,.55,7)))[:,None])*rs.uniform(.4,1.) for c in (2,3,5)); nb=int(rs.integers(5,8)); lob=sum(np.clip(np.cos(th-c),0,1)**rs.uniform(12,30)*rs.uniform(.6,1.9) for c in np.arange(nb)*2*np.pi/nb+rs.uniform(-.3,.3,nb)+rs.uniform(0,6)); low=np.exp(-np.clip(z,0,None)/(.16+.35*rm) if rm>.1 else -np.clip(z,0,None)/.085); sink=np.clip(-z/.25,0,1); flare=rm*out*(lob[None]*.95+.12)*(low**1.15)[:,None]*(1+.45*sink[:,None])
    moss=np.clip(n(.10,.16)*.5+.75*np.cos(TH-rs.uniform(0,6.28))+1.1*np.exp(-np.clip(z,0,None)/.45)[:,None]-.55-.10*np.clip(Z,0,6),0,1)*mo*np.clip(1.25-hp*.6,0,1); X=B+.0015+dp*(hp-.15)+flare+Rz*fl*flute*.5+kn-.55*pit*np.clip(Rz*.25,.004,.035)+.004*moss; c=ax(z); Q=np.stack([c[:,:1]+X*np.cos(th),c[:,1:]+X*np.sin(th),np.broadcast_to(z[:,None],X.shape)],-1); Q=np.concatenate([Q,Q[:,:1]],1)
    t=np.exp(.10*n(.20,.5)+.05*n(.04,.1))*(.80+.36*hp)*(1-.72*pit); t=t[...,None]*np.array(tint); t=t*(1-moss[...,None])+moss[...,None]*A(.42,.62,.17)*(.75+.4*hp)[...,None]*np.mean(tint)/.55; t=t*(1-.45*np.exp(-np.clip(z,0,None)/.05))[:,None,None]; t=np.concatenate([t,t[:,:1]],1); g=Mesh(); skin(g,Q,bark,uv=np.stack([np.broadcast_to(np.r_[th,2*np.pi]*rm,Q.shape[:2]),np.broadcast_to(z[:,None],Q.shape[:2])],-1),tint=np.clip(t,.02,1.9).reshape(-1,3),size=(rm,1.)); keep(nm,g)
def thin_wood(nm,s,bark,tint,least=.016):
    """light version of the wood of a tree: tubes of three to six sides along the same trunk and limbs, every second or third point"""
    m=Mesh(); by={}
    for i,c in enumerate(s.ch):
        r,p=s.R[c],s.P[c]; k=np.nonzero(r>=least)[0]
        if len(c)<2 or len(k)<2 or r.max()<least: continue
        r=r.copy()
        if c[0]!=0: r[0]=min(r[1]*1.35,r[0])      # a limb does not begin as thick as the trunk
        c_=c[:k[-1]+2]; st=3 if c[0]==0 else 3; j=np.unique(np.r_[0:len(c_):st,len(c_)-1]); by.setdefault(6 if c[0]==0 and s.R[c].max()>.12 else 4 if s.R[c].max()>.05 else 3,[]).append((s.P[c_][j],r[:len(c_)][j]))
    for n,W in by.items(): rods(m,W,bark,n,tint)
    keep(nm+'_far',m)
def grow(kind,v):
    """trunk that leans and wanders, limbs that rise and fork; boughs stand on the outer two thirds of limbs and forks, in groups"""
    q=TREE[kind]; rs=RNG(7000+zlib.crc32(kind.encode())%1000*10+v); H,h0,W=q['H'][v],q['h0'][v],q['W'][v]; yg=kind in('young','momiji'); s=Skel(); st=.30 if yg else .45; n=int(H*.94/st)+2; z=np.linspace(-.35,H*.94,n); w=np.cumsum(np.cumsum(rs.normal(0,1,(n,2)),0),0); w-=w[2]; u=np.linspace(0,1,n)[:,None]; w=w-u*w[-1]*.7; w*=q['sway']/np.abs(w).max(); w[:3]*=.3; STUB=set()
    for i in range(q['n'][v]):      # the stem too gives way to the other side above every limb
        t=np.clip((i+.5)/q['n'][v],0,1)**.85; h=H*(h0+(.93-h0)*t); a=i*2.39996; g_=np.tan(np.radians(rs.uniform(1.5,5.) if yg else rs.uniform(.8,2.6))); w=w-A(np.cos(a),np.sin(a))*(np.clip(z-h,0,None)*g_)[:,None]
    w=w-np.clip(u*1.0,0,1)*w[-1]*.6; tr=s.path(np.c_[w,z]); X=np.array(s.p); B=[]
    for _ in range(int(rs.integers(3,8))):      # dead stubs on the stem
        h=rs.uniform(.10*H,max(h0*1.15,.3)*H); j=int(np.argmin(np.abs(z-h))); a=rs.uniform(0,6.28); l=rs.uniform(.05,.38)*(.5 if yg else 1.); e=unit(A(np.cos(a),np.sin(a),rs.uniform(-.1,.6))); q0=len(s.p); s.path([X[j]+e*(l*.5+q['r']*.6),X[j]+e*(l+q['r']*.6)+ball(rs,1)[0]*.03],tr[j]); STUB.update(range(q0,len(s.p)))
    for i in range(q['n'][v]):
        t=((i+rs.uniform(-.35,.35))/q['n'][v]); t=np.clip(t,0,1)**.85; h=H*(h0+(.93-h0)*t); j=int(np.argmin(np.abs(z-h))); a=i*2.39996+rs.uniform(-.6,.6); L=W*(.95-.55*t**1.6)*rs.uniform(.55,1.20); el=np.radians(rs.uniform(18,48)+24*t); d=A(np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)); k=max(5,int(L/.17)+1); P=spine(rs,X[j],d,L,k,.50,.07); nf=int(rs.integers(1,3) if yg else rs.integers(2,5)); CS=np.sort(rs.integers(max(1,int(k*.3)),k-1,nf)); SD=[]
        for c in CS:      # the limb turns away a little where a branch leaves it
            dd=unit(P[c+1]-P[c]); x=unit(np.cross(dd,UP)); sg=rs.choice([-1,1]); SD.append((c,sg)); an=-sg*np.radians(rs.uniform(7,19)); ud=UP*np.radians(rs.normal(0,7)); tail=P[c+1:]-P[c]; P[c+1:]=P[c]+tail*np.cos(an)+x*(tail@dd)[:,None]*np.sin(an)+ud*(tail@dd)[:,None]
        I=s.path(P[1:],tr[j]); E=[(P,1.)]
        for c,sg in SD: dd=unit(P[c+1]-P[c]); x=unit(np.cross(dd,UP)); l=L*rs.uniform(.30,.58); kk=max(4,int(l/.16)+1); Q=spine(rs,P[c],dd*.8+x*sg*rs.uniform(.6,1.2)+UP*rs.normal(.12,.28),l,kk,.3,.08); s.path(Q[1:],I[c-1]); E.append((Q,.85))
        for _ in range(int(rs.integers(0,3))): c=int(rs.integers(1,max(2,int(k*.6)))); e=unit(ball(rs,1)[0]+UP*.2); l=rs.uniform(.05,.30)*(.6 if yg else 1.); q0=len(s.p); s.path([P[c]+e*l*.5,P[c]+e*l+ball(rs,1)[0]*.02],I[c-1]); STUB.update(range(q0,len(s.p)))
        for P_,sc in E:
            lp=np.linalg.norm(np.diff(P_,axis=0),axis=1).sum(); m=max(1,int(round(lp/(.62 if yg else .78)))) if kind!='youngrim' else int(rs.random()<.45)
            for b in range(m+1): u_=1. if b==0 else rs.uniform(.38,.95); p,dd=at(P_,u_); x=unit(np.cross(dd,UP)); dv=unit(dd*(1. if b==0 else .6)+(0 if b==0 else x*rs.choice([-1,1])*rs.uniform(.4,1.1))+UP*rs.normal(.02,.22)); B.append((p,dv,sc*rs.uniform(.75,1.12),h/H))
    for b in range(2 if yg else 4): h=rs.uniform(.90,1.)*z[-1]; j=int(np.argmin(np.abs(z-h))); a=rs.uniform(0,6.28); B.append((X[j],unit(A(np.cos(a)*.6,np.sin(a)*.6,rs.uniform(.5,1.1))),rs.uniform(.7,1.),1.))
    for b in range(rs.integers(1,4) if not yg else 1): h=H*(rs.uniform(.12,h0) if h0>.13 else rs.uniform(.03,h0)); j=int(np.argmin(np.abs(z-h))); a=rs.uniform(0,6.28); B.append((X[j],unit(A(np.cos(a),np.sin(a),rs.uniform(.1,.6))),rs.uniform(.45,.7),h/H))      # shoots from the stem
    s.finish(q['r'],.010 if not yg else .006,smooth=1); R=q['r']*np.interp(z/H,[-.05,.0,.10,.5,.94],[1.15,1.1,1.,.66,.16]); s.R[tr]=R
    for c in s.ch[1:]: l=np.linalg.norm(np.diff(s.P[c],axis=0),axis=1).sum(); rb=min(.016+.0165*l,.55*np.interp(s.P[c[0]][2],z,R)) if not yg else min(.005+.011*l,.6*np.interp(s.P[c[0]][2],z,R)); u_=np.linspace(0,1,len(c)-1); s.R[c[1:]]=np.maximum(rb*(.14+.86*(1-u_)**.85)*(1+.22*np.exp(-u_*len(c)/1.5)),.004)
    for i_ in STUB: s.R[i_]=(.010 if yg else .019)*(.75 if i_+1 in STUB else .6)
    m=Mesh(); timber(m,s,q['bark'],RNG(77+v),q['rel'],q['tint'],q['flare'],q=.8,nmax=72,even=True); weathered(m,8800+v+zlib.crc32(kind.encode())%900,q['rel']); nm='%s_wood%d'%(kind,v); foot('%s_foot%d'%(kind,v),m,s.P[tr],s.R[tr],q['bark'],kind if kind in FOOT else 'young' if kind[:5]=='young' else 'shii',q['tint'],9100+v+zlib.crc32(kind.encode())%700,top=99.); keep(nm,m); thin_wood(nm,s,q['bark'],q['tint']); return [(p,d,sc,h) for p,d,sc,h in B],H
def cone(kind,v):
    q=CONE[kind]; rs=RNG(7600+(0 if kind=='sugi' else 20)+v); H,h0,W=q['H'][v],q['h0'][v],q['W'][v]; n=int(H/.55); z=np.linspace(-.4,H,n); w=np.cumsum(rs.normal(0,.012,(n,2)),0); w-=np.linspace(0,1,n)[:,None]*w[-1]; s=Skel(); tr=s.path(np.c_[w*1.6,z]); X=np.array(s.p); B=[]; holes=rs.uniform(0,6.28,6),rs.uniform(.05,.85,6); N=q['n'][v]
    for i in range(N):
        t=np.clip((i+rs.uniform(-1.3,1.3))/N,0,1)**.95; h=H*(h0+(1-h0)*.985*t); a=i*2.39996+rs.uniform(-.7,.7); pr=np.sin(np.pi*np.clip(.20+.80*t,0,1))**.62*(1-.30*t)+.05 if kind=='sugi' else (.28+.90*(1-t)**.75)*min(1,.55+2.2*t); L=W*pr*rs.uniform(.68,1.18)
        if min(abs(np.angle(np.exp(1j*(a-b))))+abs(t-c)*4 for b,c in zip(*holes))<.42: continue      # gaps
        j=int(np.argmin(np.abs(z-h))); el=(-.10+.75*t**1.3 if kind=='sugi' else .05+.55*t**1.2)+rs.normal(0,.14); B.append((X[j]+A(0,0,h-z[j]),A(np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)),max(L,.35)/1.95,h/H))
    for i in range(int(N*.22)): h=H*rs.uniform(h0*.45,h0*1.05); a=rs.uniform(0,6.28); j=tr[int(np.argmin(np.abs(z-h)))]; L=rs.uniform(.2,1.2); e=A(np.cos(a),np.sin(a),rs.uniform(-.35,.1)); s.path([X[j]+e*L*.5,X[j]+e*L-UP*.12*L],j)      # dead stubs
    s.finish(q['r'],.006,smooth=1); R=q['r']*np.clip((H-z)/H,0,1)**.82*.86+.012; s.R[tr]=R
    for c in s.ch[1:]: l=np.linalg.norm(s.P[c[-1]]-s.P[c[0]]); s.R[c[1:]]=(.0065+.0125*l)*np.linspace(1,.28,len(c)-1)
    m=Mesh(); timber(m,s,q['bark'],RNG(77+v),q['rel'],(.72,.68,.62),q['flare'],q=.8,nmax=72,even=True); weathered(m,8900+v,q['rel']); foot('%s_foot%d'%(kind,v),m,s.P[tr],s.R[tr],q['bark'],q['rel'],(.80,.74,.66),9300+v+(0 if kind=='sugi' else 40),top=14.); keep('%s_wood%d'%(kind,v),m); thin_wood('%s_wood%d'%(kind,v),s,q['bark'],(.72,.68,.62),.010); return B,H
def bent_tree(k):
    """the old crooked trunks of bent.py with boughs on their limbs"""
    import bent; J={}; L_=[]; lim=bent.limb
    def spy(m,P,r,R,*a,**b): L_.append((P,r)); lim(m,P,r,R,*a,**b)
    class M2(Mesh): pass
    src=Mesh.load(GEO+'/plants/bent_%s_near.npz'%k); m=Mesh(); B=src.arrays()['solid']
    for i,n in enumerate(src.names):
        g=B['mat'][:,0]==i
        if g.any(): re=np.cumsum(g)-1; T=B['tri'][g[B['tri'][:,0]]]; m.add('solid',B['pos'][g],re[T],B['uv'][g],n,nrm=B['nrm'][g],tint=B['tint'][g]*A(2.9,3.35,2.45),size=B['size'][g])
    bent.limb=spy; sv=bent.save; bent.save=lambda *a,**b:None
    try: bent.bent(k)
    finally: bent.limb,bent.save=lim,sv
    rs=RNG(7900+ord(k)); F=[]
    for P,r in L_[1:]:
        n=max(3,int(len(P)*.06/.45))
        for b in range(n): p,d=at(P,1. if b==0 else rs.uniform(.25,.95)); x=unit(np.cross(d,UP)); F.append((p,unit(d+(0 if b==0 else x*rs.choice([-1,1])*rs.uniform(.4,1.2))+UP*rs.normal(.0,.25)),rs.uniform(.75,1.12),p[2]/12))
    P=L_[0][0]
    for b in range(8): p,d=at(P,rs.uniform(.72,1.)); a=rs.uniform(0,6.28); F.append((p,unit(A(np.cos(a),np.sin(a),rs.uniform(.1,.9))),rs.uniform(.7,1.1),p[2]/12))
    keep('bent_wood_%s'%k,m); return F,12.
def nearer(e):
    """the same piece with leaves of real outline: list of entries"""
    n=e['geo'].split('/')[1]; k=n.split('_')[0]
    if k in NEAR and '_bough' in n: return [dict(e,geo=e['geo']+'_close')]
    if k in BUNCH and not n.endswith('_far'):
        if n not in _b: _b[n]=bunch(k,int(n.split('bough')[1]),True)
        M=np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; return [dict({k_:v_ for k_,v_ in e.items() if k_=='id'},geo='plants/%s_close'%g,m=[round(float(x),4) for x in (M@Q)[:3].ravel()]) for g,Q in _b[n] if g]
    return [e]
_b={}
FJ=GEO+'/plants/forest.json'; _f={}
def frames(): _f or _f.update(json.load(open(FJ))); return _f
def assemble(geo,M,seed,thin=0.,bare_=.08,leafy=1.):
    """list of entries for one tree: wood and boughs. geo = old name (kind_variant_level); M = 4x4 of the tree; thin = share of boughs that are missing, bare_ = share of leafless ones"""
    n=geo.split('/')[1]; kind=n.split('_')[0]; rs=RNG(seed%(2**31)); J=frames(); M=np.asarray(M,float); q=J[kind]; v=n.split('_')[1] if kind=='bent' else str(int(rs.integers(len(q)))); F=q[v]; r6=lambda a:[round(float(x),4) for x in a]; L=[dict(geo='plants/bent_wood_%s'%v if kind=='bent' else 'plants/%s_wood%s'%(kind,v),m=r6(M[:3].ravel()))]; R=M[:3,:3]; sc=np.linalg.norm(R[:,0]); ks=np.clip(sc**.5,.80,1.15); kb='twig' if kind=='dead' else 'kashiclump' if kind=='youngrim' else 'shii' if kind=='bent' else kind+n.split('_')[1] if kind=='momiji' else kind; N=len([k for k in J['boughs'] if k.startswith(kb+'_')]) or 8; g0=rs.uniform(0,6.28,3); pw=np.ones(N)
    if kind=='young' and rs.random()<.42: kb=('hisa','tsubaki','shiro')[int(rs.integers(3))]; N=6; pw=np.ones(N)
    if kb=='kashiclump': pw=np.zeros(N); pw[list(((0,4),(1,6),(3,),(2,),(5,),(7,),(8,9),(10,11),(12,13))[rs.choice(9,p=(.17,.15,.08,.11,.10,.06,.11,.11,.11))])]=1.      # one tree, one green
    if kb in('kashi','shii','young'): t_=rs.choice(3,p=(.40,.38,.22)); pw=np.where(np.arange(N)<6,0,np.where(np.arange(N)<(9 if kb!='young' else 8),1,2)); pw=np.where(pw==t_,1.,.02)
    pw=pw/pw.sum(); fr=(.40 if rs.random()<.12 else .0) if kb in('kashi','shii','young') else 0.
    for p,d,s,h in F['b']:
        w=M[:3,:3]@np.array(p)+M[:3,3]; hole=np.sin(w[0]*1.15+g0[0])*np.sin(w[1]*1.3+g0[1])+.8*np.sin(w[2]*1.5+g0[2])      # holes come in groups
        if rs.random()<thin*(1.9 if hole>.45 else .55)*(1-.8*min(1,max(0,(h-.68)/.17))): continue      # the top keeps its leaves, or bare ends stand against the sky
        y=unit(R@np.array(d)); x=unit(np.cross(y,UP)+1e-6); z=np.cross(x,y); a=rs.normal(0,.35); x,z=x*np.cos(a)+z*np.sin(a),z*np.cos(a)-x*np.sin(a); k=s*ks*rs.uniform(.88,1.12)*leafy; b=rs.random()<bare_ or kind=='dead'; nm='plants/twig_bough%d'%rs.integers(J['bare']) if b else 'plants/fresh_bough%d'%rs.integers(6) if rs.random()<fr and h>.3 else 'plants/%s_bough%d'%(kb,rs.choice(N,p=pw)); Q=np.stack([x*(k if rs.random()<.5 else k),y*k,z*k,w],1); L.append(dict(geo=nm,m=r6(Q.ravel())))
    return L
# ---------------------------------------------------------------- the light far version, made from the same boughs and trunks
DIM=dict(hisa=(.74,.78,.88),tsubaki=(.72,.76,.88),shiro=(.72,.76,.88),kashi=(.74,.87,.95),shii=(.64,.68,.83),young=(.75,.74,.89),kusu=(.78,.74,.86),sugi=(.54,.48,.49),hinoki=(.63,.56,.62),fresh=(.75,.75,.90),**{'momiji'+c:(.80,.80,.90) for c in ('red','orange','gold','green')})      # measured with farcheck.py: real leaves against their picture, 40 m away
PX=320      # pixels of a picture of one bough; a bough is about 2 m long, so 6 mm a pixel
def views(kind,names):
    """pictures of every bough from above and from the side, in one sheet; returns where they are and the bent cards: (points, triangles, uv, normals)"""
    from PIL import Image
    q=leaves_json(); col={k:np.array(v['color']) for k,v in q.items() if 'color' in v}; col.update({b:A(.15,.13,.095) for b in ('bark_shii','bark_kusu','bark_sugi','bark_hinoki')}); R=[]; n=len(names); c=6; r=-(-2*n//c); I=np.zeros((r*PX,c*PX,4),'u1'); C={}
    for i,nm in enumerate(names):
        m=Mesh.load(GEO+'/plants/%s.npz'%nm); m.b={b:B for b,B in m.b.items() if B['n'][0]}; P=np.concatenate([B['pos'][0] for B in m.b.values()]).astype(float); lo,hi=P.min(0),P.max(0); y0,y1=min(lo[1],0.),hi[1]; X=max(abs(lo[0]),abs(hi[0])); cut=[]
        for j,(right,w0,w1) in enumerate((((1.,0,0),-X,X),((0,0,1.),lo[2],hi[2]))):
            a=paint(m,(PX,PX),A(*right),A(0,1.,0),(w0,y0,w1,y1),col,ss=2); k=2*i+j; yy,xx=divmod(k,c); I[yy*PX:(yy+1)*PX,xx*PX:(xx+1)*PX]=a; e=1.5/PX; cut.append(((xx+e)/c,1-(yy+1-e)/r,(xx+1-e)/c,1-(yy+e)/r,w0,w1))
        ys=np.linspace(y0,y1,4); zs=[np.median(P[np.abs(P[:,1]-y)<(y1-y0)/5,2]) for y in ys]; zs[0]=0.; C[nm]=dict(cut=cut,ys=ys,zs=np.array(zs),L=y1)
    f='leaf_far_%s.png'%kind; Image.fromarray(I).save(TEX+'/'+f,optimize=True); b=q[dict(young='kashi',fresh='ever_new').get(kind,'momiji_'+kind[6:] if kind[:6]=='momiji' else kind) if kind!='twig' else 'dry_grey']; leaves_json({'far_'+kind:dict(file=f,px=[c*PX,r*PX],alpha=True,items={},rough=.66,trans=b['trans'] if kind!='twig' else .05,through=b['through'],vary=b.get('vary',1.))}); return C
def card(q,light):
    """one bough as two crossed pictures: the one from above follows its bow; light = as few triangles as possible (6, else 14)"""
    (a,b,c,d,x0,x1),(a2,b2,c2,d2,z0,z1)=q['cut']; k=[0,2,3] if light else [0,1,2,3]; ys,zs=q['ys'][k],q['zs'][k]; f=(ys-ys[0])/(ys[-1]-ys[0]); xs=[0,1] if light else [0,.5,1]; P=[];U=[];T=[]; n=len(xs)
    for y,z,v in zip(ys,zs,f):
        for u in xs: P.append((x0+(x1-x0)*u,y,z-(0 if light else .10*abs(2*u-1)*(x1-x0)*.5))); U.append((a+(c-a)*u,b+(d-b)*v))
    for j in range(len(ys)-1):
        for i in range(n-1): o=j*n+i; T+=[(o,o+1,o+n+1),(o,o+n+1,o+n)]
    o=len(P); P+=[(0,ys[0],z0),(0,ys[0],z1),(0,ys[-1],z1),(0,ys[-1],z0)]; U+=[(a2,b2),(c2,b2),(c2,d2),(a2,d2)]; T+=[(o,o+1,o+2),(o,o+2,o+3)]; P,T=np.array(P,float),np.array(T); N=np.tile(A(0,.15,1.),(len(P),1)); N[:o]+=np.c_[P[:o,0]/max(x1-x0,.1)*.9,0*P[:o,0],0*P[:o,0]]; N[o:]=unit(A(1.,.1,.7)); return P,T,np.array(U),unit(N)
CL={}
def far(kinds):
    kinds=[k for k in kinds]
    """<kind>_bough<n>_far (14 triangles) for every bough, <kind>_wood<v>_far, and whole trees in one piece <kind>_tree<v>_far"""
    J=frames(); CA={}
    col_=['momiji'+c for c in ('red','orange','gold','green')] if 'momiji' in kinds else []
    for k in [k for k in kinds if k not in('momiji','bent','dead','youngrim')]+col_+['fresh','hisa','tsubaki','shiro','twig']:
        nm=['twig_bough%d'%i for i in range(J['bare'])] if k=='twig' else sorted((b for b in J['boughs'] if b.startswith((k if k!='momiji' else 'momijired')+'_')),key=lambda b:int(b.split('bough')[1])); CA[k]=views(k,nm)
        for b in nm: P,T,U,N=card(CA[k][b],False); m=Mesh(); m.add('leaf',P,T,U,'far_'+k,nrm=N,tint=DIM.get(k,(1,1,1))); keep(b+'_far',m)
    for kd,n_ in BUNCH.items():
        for v in range(n_):
            m=Mesh(); E=bunch(kd,v)
            for g,M in E:
                if g is None: rods(m,[(M[[0,3,6]],A(.024,.017,.010))],'bark_shii',3,(.55,.56,.43)); continue
                kb=g.split('_')[0]; P,T,U,N=card(CA[kb][g],True); m.add('leaf',P@M[:3,:3].T+M[:3,3],T,U,'far_'+kb,nrm=unit(N@np.linalg.inv(M[:3,:3])),tint=DIM.get(kb,(1,1,1)))
            keep('%s_bough%d_far'%(kd,v),m); CL[(kd+'_bough%d'%v)]=m
    if 'bent' in kinds:
        for v in 'abc': wf=Mesh(); light_wood(wf,Mesh.load(GEO+'/plants/bent_wood_%s.npz'%v)); keep('bent_wood_%s_far'%v,wf)
    for k in [k for k in kinds if k not in('bent',)]:
        for v in range(4):
            E=None
            for sd in range(99):      # the tree as it comes out of assemble() with its own shape v
                E=assemble('plants/%s_a_near'%(k if k!='momiji' else 'momiji_red'),np.eye(4),1000*v+sd+7,thin=.42 if k in('kashi','shii','kusu') else .25 if k=='young' else .05)
                if E[0]['geo'].endswith('_wood%d'%v): break
            w=Mesh.load(GEO+'/plants/%s_wood%d_far.npz'%(k,v)); m=Mesh(); [m.add(b_,B['pos'],B['tri'],B['uv'],w.names[int(B['mat'][0,0])],nrm=B['nrm'],tint=B['tint'],size=B['size']) for b_,B in w.arrays().items()]; rs=RNG(8100+v)
            for e in E[1:]:
                b=e['geo'].split('/')[1]; kb=b.split('_')[0]
                if kb in BUNCH: M=np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]]; join(m,b+'_far',M); continue
                P,T,U,N=card(CA[kb][b],True); M=np.array(e['m']).reshape(3,4); m.add('leaf',P@M[:,:3].T+M[:,3],T,U,'far_'+kb,nrm=unit(N@np.linalg.inv(M[:,:3])),tint=np.clip(tone(rs,1,.12,.05),.6,1.5)*A(*DIM.get(kb,(1,1,1))))
            keep('%s_tree%d_far'%(k,v),m,H=J[k][str(v)]['H'])
def light_wood(m,w,cell=.16):
    """trunk and limbs thinned by joining points of one cell; what is thinner than a few centimetres falls away"""
    for b,B in w.arrays().items():
        p=B['pos'].astype(float); T=B['tri']; z=np.floor(p/A(cell,cell,cell*4)).astype(int); _,i,c=np.unique(z,axis=0,return_index=True,return_inverse=True); c=c.ravel(); n=np.bincount(c); g=lambda a:np.stack([np.bincount(c,a[:,j])/n for j in range(a.shape[1])],-1); t=c[T]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; t=t[np.unique(np.sort(t,1),axis=0,return_index=True)[1]]; m.add(b,g(p),t,B['uv'][i],w.names[int(B['mat'][0,0])],nrm=unit(g(B['nrm'])+1e-9),tint=g(B['tint']),size=B['size'][i])
def parts():
    """what a browser or Unity needs -> out/forest_parts.json: every shape that the plant lists place, with triangles, its light and its close version, materials, size, and how often each list places it"""
    import collections; LI=('trees','under','leaves','maple'); n={l:collections.Counter(e['geo'] for e in json.load(open(OUT+'/place_%s.json'%l))) for l in LI}; X=lambda g:os.path.exists(GEO+'/%s.npz'%g); R={}; names=set().union(*n.values())
    def info(g): m=Mesh.load(GEO+'/%s.npz'%g); P=np.concatenate([B['pos'] for B in m.arrays().values()]); return dict(triangles=int(sum(m.count().values())),size=[round(float(v),2) for v in np.ptp(P,0)],materials=sorted(m.names))
    LOW=lambda g:next((t for t in (g+'_far',g+'_mid',*(g[:-5]+x for x in('_mid','_far') if g.endswith('_near')),*((g[:-4]+'_far',) if g.endswith('_mid') else ())) if X(t)),None)
    for g in sorted(names):
        if g.endswith('_close') or g[-4:] in('_far','_mid') and (g[:-4] in names or X(g[:-4])) or g.endswith('_mid') and g[:-4]+'_near' in names or g.endswith('_far') and {g[:-4]+'_near',g[:-4]+'_mid'}&names: continue
        s=g.split('/')[1]; lo=LOW(g); e=dict(kind='far tree in one piece' if '_tree' in s else 'trunk and limbs' if '_wood' in s else 'foot of a trunk' if '_foot' in s else 'bough, bush or clump' if '_bough' in s else 'floor' if s.split('_')[0] in('floor','heap','drift','litter','footmoss') else 'other plant',**info(g),placed={l:n[l][g] for l in LI if n[l][g]})
        if e['kind']=='foot of a trunk': e['hide_beyond_m']=25
        if e['kind'] in('floor','other plant') and not lo: e['hide_beyond_m']=int(np.clip(max(e['size'])*40,18,45))
        if lo: i=info(lo); e['far']=dict(shape=lo,triangles=i['triangles'],materials=i['materials'],placed={l:n[l][lo] for l in LI if n[l][lo]})
        if X(g+'_close'): i=info(g+'_close'); e['close']=dict(shape=g+'_close',triangles=i['triangles'],placed={l:n[l][g+'_close'] for l in LI if n[l][g+'_close']})
        R[g]=e
    for g in sorted(names):      # light or close shapes whose middle version is not placed itself
        b=g[:-4] if g.endswith('_far') else g[:-6] if g.endswith('_close') else g
        if b!=g and b not in R and X(b): R[b]=dict(kind='bough, bush or clump',**info(b),placed={},**({'far':dict(shape=b+'_far',**info(b+'_far'),placed={l:n[l][b+'_far'] for l in LI if n[l][b+'_far']})} if X(b+'_far') else {}),**({'close':dict(shape=b+'_close',triangles=info(b+'_close')['triangles'],placed={l:n[l][b+'_close'] for l in LI if n[l][b+'_close']})} if X(b+'_close') else {}))
    S_={}
    for g,e in R.items():
        q=S_.setdefault(e['kind'],dict(shapes=0,triangles=0,far_shapes=0,far_triangles=0,close_shapes=0,close_triangles=0,placed=0)); q['shapes']+=1; q['triangles']+=e['triangles']; q['placed']+=sum(e['placed'].values())
        for v in('far','close'):
            if v in e: q[v+'_shapes']+=1; q[v+'_triangles']+=e[v]['triangles']; q['placed']+=sum(e[v]['placed'].values())
    LV=json.load(open(TEX+'/leaves.json')); used=sorted({m for e in R.values() for m in e['materials']+e.get('far',{}).get('materials',[])}); J=dict(note='shape = geo/<name>.npz (points in metres, z up); entries of out/place_<list>.json are {geo, m = first three rows of the 4x4}. far: for more than about 35 m, same frame, so it can be exchanged in place. close: leaves with a real outline, for less than about 4 m, same frame. hide_beyond_m: small things without a light version can simply be left out from there on. Trees in one piece (_tree<n>_far) in the list `trees` have no near version: they stand where nobody can walk. Trees near the ways stand in `trees` as pieces with a common id, and once more in one piece in out/place_trees_lod.json {id, geo, m}: beyond about 32 m show that one and hide all pieces with its id. Feet of trunks (_foot) are sleeves round the lowest 6 m, for less than about 25 m.',summary=S_,total_placed={l:sum(n[l].values()) for l in LI},leaf_materials={m:{k:v for k,v in LV[m].items() if k in('file','color','rough','trans','through','alpha')} for m in used if m in LV},solid_materials=[m for m in used if m not in LV],parts=R)
    t=OUT+'/forest_parts.json'; json.dump(J,open(t+'.t','w'),indent=1); os.replace(t+'.t',t); [print(k,v) for k,v in S_.items()]; print('placed',J['total_placed'],'| without a light version:',[g[7:] for g,e in R.items() if 'far' not in e and e['kind'] in('bough, bush or clump','trunk and limbs')],'| other plants without one:',sum('far' not in e for e in R.values() if e['kind']=='other plant')); return J
def main(W):
    global TREE; J=json.load(open(FJ)) if os.path.exists(FJ) else {}; B=set(J.get('boughs',[]))
    for k in W:
        if k=='momiji': main(['momiji'+c for c in ('red','orange','gold','green')]); B|=set(json.load(open(FJ))['boughs'])
        if k in BOUGH: [bough(k,v) for v in range(BOUGH[k]['n'])]; k in NEAR and [bough(k,v,True) for v in range(BOUGH[k]['n'])]; B|={'%s_bough%d'%(k,v) for v in range(BOUGH[k]['n'])}
        if k in CONE: [cone_bough(k,v) for v in range(9)]; B|={'%s_bough%d'%(k,v) for v in range(9)}
        if k in BUNCH: [bunch(k,v) for v in range(BUNCH[k])]; B|={'%s_bough%d'%(k,v) for v in range(BUNCH[k])}
        if k=='root': [roots(v) for v in range(6)]
        if k=='twig': [bare(v) for v in range(8)]; J['bare']=8
        for v in range(4):
            if k in TREE or k in CONE: b,H=(grow if k in TREE else cone)(k,v); J.setdefault(k,{})[str(v)]=dict(H=H,b=[[np.round(p,3).tolist(),np.round(d,3).tolist(),round(float(s),3),round(float(h),3)] for p,d,s,h in b]); print(k,v,'boughs',len(b))
        if k=='bent':
            for v in 'abc': b,H=bent_tree(v); J.setdefault(k,{})[v]=dict(H=H,b=[[np.round(p,3).tolist(),np.round(d,3).tolist(),round(float(s),3),round(float(h),3)] for p,d,s,h in b]); print(k,v,'boughs',len(b))
    J['boughs']=sorted(B); json.dump(J,open(FJ+'.t','w')); os.replace(FJ+'.t',FJ)
if __name__=='__main__' and sys.argv[1:2]==['parts']: parts()
elif __name__=='__main__' and sys.argv[1:2]==['far']: far(sys.argv[2:] or ['kashi','shii','young','kusu','sugi','hinoki','momiji','bent','dead','youngrim'])
elif __name__=='__main__': main(sys.argv[1:] or ['kashi','shii','young','fresh','hisa','tsubaki','shiro','youngbush','kashiclump','youngrim','root','kusu','sugi','hinoki','twig','bent','momiji','dead'])
