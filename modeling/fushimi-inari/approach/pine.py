"""Japanese black pines, kept by gardeners: leaning trunk with plated bark, limbs in tiers, flat clouds of needles; the bamboo support and the iron ring round the foot -> geo/approach/pine_*"""
from common import *; sys.path.insert(0,os.path.dirname(HERE_)+'/nature')
import veg; from veg import Skel,timber,rods,UP,limb
veg.RELIEF['matsu']=(.075,.15,.019,2)
NEED='hinoki'      # plain needle colour of tex/leaves.json, tinted to the darker, bluer green of a black pine
def tufts(m,R,O,D,num,l,w,tint,out,buds=True):
    """bunches of needles at the ends of shoots: one long thin triangle each, two from every sheath"""
    n=len(O); k=np.repeat(np.arange(n),num); N=len(k); D=unit(D); a=unit(np.cross(D,A(.31,.17,.9))); b=np.cross(D,a); ph=R.uniform(0,2*np.pi,N); ph[1::2]=ph[::2][:len(ph[1::2])]+R.normal(.16,.06,len(ph[1::2])); t=R.random(N)**.8; al=np.radians(22+50*(1-t)+R.normal(0,11,N)); al[1::2]=al[::2][:len(al[1::2])]+R.normal(0,.06,len(al[1::2])); d=unit(D[k]*np.cos(al)[:,None]+(a[k]*np.cos(ph)[:,None]+b[k]*np.sin(ph)[:,None])*np.sin(al)[:,None]+UP*.10)
    o=O[k]-D[k]*((1-t)*.062)[:,None]; L=l*np.exp(R.normal(0,.13,N))*(.80+.25*t)*np.exp(R.normal(0,.10,n))[k]; f=unit(np.cross(d,R.normal(0,1,(N,3)))); nn=unit(np.cross(f,d)); bend=UP*(-.05*L*(1-d[:,2]))[:,None]; P=np.stack([o-f*w/2,o+f*w/2,o+d*L[:,None]+bend],1); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nn=nn*np.sign((g*nn).sum(1,keepdims=True)+1e-30); sh=unit(nn*.55+out[k]*.55*np.sign((nn*out[k]).sum(1,keepdims=True)+1e-9)); flip=(sh*g).sum(1)<0; T=np.arange(3*N).reshape(-1,3); T[flip]=T[flip][:,::-1]; sh=sh
    c=np.repeat(tint[k]*np.exp(R.normal(0,.10,(N,1))),3,0).reshape(N,3,3)*A(1.70,1.30,1.35)[None,:,None]; gg=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); gg[flip]*=-1; bad=(gg*sh).sum(1)<0; sh[bad]*=-1; m.add('leaf',P.reshape(-1,3),T,np.tile([(.4,0),(.6,0),(.5,1)],(N,1)),NEED,nrm=np.repeat(sh,3,0),tint=c.reshape(-1,3))
    if buds: i=R.random(n)<.45; rods(m,[(np.array([p-q*.004,p+q*.008,p+q*.019]),np.array([.0026,.0036,.0007])) for p,q in zip(O[i],D[i])],'wood_hinoki',3,tint=(.95,.82,.66))
def trunk(m,P,Rd,R,q=1.,flare=(.55,.30,6),tint=(1.10,.95,.86)):
    """stem with real bark plates: cells of scattered points, flat on top, deep furrows between them, every plate lies at its own height"""
    from scipy.interpolate import PchipInterpolator as I; from scipy.spatial import cKDTree
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(104 if q>.5 else 24); t=[0.]
    while t[-1]<L[-1]: t.append(t[-1]+(.021 if t[-1]<2.4 else .021+.020*(t[-1]-2.4))*(1 if q>.5 else 7))
    t=np.array(t[:-1]+[L[-1]]); p=I(L,P)(t); r=I(L,Rd)(t); d=unit(np.gradient(p,axis=0)); a=np.zeros_like(d); a[0]=unit(np.cross(d[0],A(.2,1,.01)))
    for i in range(1,len(d)): a[i]=unit(a[i-1]-d[i]*(a[i-1]@d[i]))
    b=np.cross(d,a); th=np.linspace(0,1,n+1)[:-1]; TH,Z=np.meshgrid(th,t); rm=r[:len(r)//2].mean(); C=2*np.pi*rm; w,l=.060,.112; nc=int(C/w*t[-1]/l*1.05); X=np.c_[R.uniform(0,C,nc),R.uniform(-.1,t[-1]+.1,nc)*w/l]; X3=np.r_[X,X+(C,0),X-(C,0)]; hh=np.tile(R.normal(0,1,nc),3); g=np.c_[(TH*C+.016*np.sin(Z*23+TH*31)).ravel(),((Z+.012*np.sin(TH*C*41))*w/l).ravel()]; dd,ii=cKDTree(X3).query(g,k=2); e=(dd[:,1]-dd[:,0])/w; h=np.clip(e/.20,0,1)**.55; h=(h*(1+.28*hh[ii[:,0]])).reshape(TH.shape)
    sc=np.minimum(1,r/.15)[:,None]; gb=veg.noise2(R,5,int(t[-1]/.5)+5); rad=r[:,None]*(1+.05*veg.sample(gb,TH,Z/.5))+(h-.75)*.0165*sc
    F,fh,k=flare; z=p[:,2]; ex=np.exp(-np.maximum(z+.02,-.3)/fh)[:,None]; an=(np.arange(k)+R.uniform(-.3,.3,k))/k; am=R.uniform(.5,1.2,k); lobe=sum(q_*np.exp(-((np.mod(TH-c+.5,1)-.5)/.055)**2) for c,q_ in zip(an,am)); rad=rad*(1+F*np.minimum(ex,1.6)*(.25+.75*lobe)*.6)
    N=a[:,None]*np.cos(2*np.pi*th)[None,:,None]+b[:,None]*np.sin(2*np.pi*th)[None,:,None]; Q=p[:,None]+N*rad[...,None]; nn=unit(np.cross(np.roll(Q,-1,1)-np.roll(Q,1,1),np.gradient(Q,axis=0))); Q=np.concatenate([Q,Q[:,:1]],1); nn=np.concatenate([nn,nn[:,:1]],1); H=np.concatenate([h,h[:,:1]],1); o=n+1; U=np.broadcast_to(np.linspace(0,C,o),(len(t),o)); V=np.broadcast_to(t[:,None],(len(t),o)); col=np.clip(.42+.66*H,.35,1.18)[...,None]*(1+.06*np.concatenate([hh[ii[:,0]].reshape(TH.shape)]*1,1)[:,np.r_[np.arange(n),0]])[...,None]*A(*tint); mo=.25+1.4*np.exp(-np.maximum(Q[...,2],0)/.35)
    m.add('solid',Q.reshape(-1,3),grid_tri(len(t),o),np.stack([U,V],-1).reshape(-1,2),'bark_kusu',nrm=nn.reshape(-1,3),tint=col.reshape(-1,3),size=np.c_[mo.ravel(),np.full(mo.size,.5)])
def limb_path(R,o,az,L,sag=.10,lift=.14,wob=.05,n=14):
    """out from the trunk, sinking a little under its load, the end turned up, with the small corners of a pruned branch"""
    t=np.linspace(0,1,n); h=A(math.cos(az),math.sin(az),0); s=A(-h[1],h[0],0); k=R.normal(0,1,(n,2)); k=np.cumsum(k,0)*.5; k-=t[:,None]*k[-1]; k*=np.minimum(t*4,1)[:,None]*wob*L**.5; return o+h*(t*L)[:,None]+s*k[:,:1]+UP*(-sag*L*np.sin(np.pi*np.minimum(t*1.15,1))+lift*L*t**3+k[:,1]*.5)[:,None]
def pine(seed,H,lean=(.5,.1),bow=.22,r0=.19,tiers=7,first=.24,Lm=(1.75,.75),pad=(.95,.62),crown=.85,az0=.3,dens=330,extra=(),q=1.,needles=92,spread=(145,25),two=.8):
    """H height; lean = how far the top stands from the foot; tiers of limbs from `first`*H upwards, Lm their length from the lowest to the highest, pad = half width of the clouds"""
    R=RNG(seed); s=Skel(); t=np.linspace(0,1,int(H/.16)); w1=R.uniform(0,6.28,4); S=lambda t:np.stack([lean[0]*t**1.15+bow*np.sin(t*np.pi*1.7+w1[0])*t**.5*np.sin(np.pi*np.minimum(t*1.05,1)),lean[1]*t+bow*.8*np.sin(t*np.pi*1.45+w1[1])*t**.5*np.sin(np.pi*np.minimum(t*1.05,1)),t*(H-.30)],-1); Tr=S(t); tr=s.path(np.r_[[[0,0,-.25]],Tr]); tr=tr[1:]; Pads=[]
    def cloud(c,a,az,thick=.26):
        n=R.integers(3,6); Pads.append((c,a*.72,thick))
        for i in range(n): f=az+i*2*np.pi/n+R.normal(0,.3); Pads.append((c+A(math.cos(f),math.sin(f),0)*a*R.uniform(.50,.72)+UP*R.normal(-.05,.07),a*R.uniform(.42,.62),thick*.8))
    az=az0
    for i in range(tiers):
        f=i/max(tiers-1,1); h=first+(.90-first)*(f**.92)+R.normal(0,.012); k=tr[int(np.clip(h,0,.97)*(len(tr)-1))]; o=s.p[k]; L=(Lm[0]*(1-f)+Lm[1]*f)*R.uniform(.72,1.16); a=(pad[0]*(1-f)+pad[1]*f)*R.uniform(.88,1.12)
        for j in range(2 if R.random()<two and i<tiers-1 else 1):
            g=az+j*math.radians(R.uniform(150,205)); Lj=L*(1 if j==0 else R.uniform(.55,.95)); Q=limb_path(R,o,g,Lj,sag=.085*(1-f)+.02,lift=.11); s.path(Q[1:],k); cloud(Q[-1]-A(math.cos(g),math.sin(g),0)*a*.30+UP*.07,a*(1 if j==0 else .85),g)
            if Lj>1.25: cloud(Q[len(Q)//2]+UP*.10+A(-math.sin(g),math.cos(g),0)*R.choice([-1,1])*.30,a*.55,g)
        az+=math.radians(R.normal(*spread))
    prop=None
    for h,g,L,a in extra: k=tr[int(h*(len(tr)-1))]; Q=limb_path(R,s.p[k],g,L,sag=.13,lift=.06,wob=.07,n=22); s.path(Q[1:],k); prop=[*Q[13].round(3).tolist(),g]; cloud(Q[-1]-A(math.cos(g),math.sin(g),0)*a*.3+UP*.07,a,g); cloud(Q[13]+UP*.10+A(-math.sin(g),math.cos(g),0)*.3,a*.7,g); cloud(Q[9]+UP*.10-A(-math.sin(g),math.cos(g),0)*.35,a*.55,g)
    top=Tr[-1]; cloud(top+UP*.04,crown,az,.36); At=[]; Cen=[]
    for c,a,th in Pads:
        n=int(np.pi*a*a*dens*(1 if q>.5 else .5)); r=a*np.sqrt(R.random(n)); f=R.uniform(0,6.28,n); e=1+.16*np.sin(3*f+c[0]*5)+.10*np.sin(5*f+c[1]*7); At.append(c+np.c_[r*e*np.cos(f),r*e*np.sin(f),th*(1-(r/a)**2)*R.uniform(.1,1.05,n)+R.normal(0,.02,n)-.03]); 
    At=np.concatenate(At); n0=s.grow(R,At,.068 if q>.5 else .095,.55,.070 if q>.5 else .100,up=.05,keepdir=.45,wob=.16,iters=90,low=first*H*.62); s.finish(r0,.0030 if q>.5 else .005,smooth=1); m=Mesh(); c0=next(c for c in s.ch if c[0]==0); trunk(m,s.P[c0],s.R[c0],R,q); s.ch=[c for c in s.ch if c[0]!=0]; timber(m,s,'bark_kusu',R,'matsu',tint=(1.0,.86,.78),moss=.3,q=1. if q>.5 else .45,nmax=96,thick=.020,cut=0. if q>.5 else .006)
    term=np.array([i for i in range(n0,len(s.P)) if s.main[i]<0 or (s.R[i]<.0062 and R.random()<.30)]); O=s.P[term]; D=unit(s.dir[term]*.55+UP*.95+R.normal(0,.22,(len(term),3))); PC=np.array([p[0] for p in Pads]); PA=np.array([p[1] for p in Pads]); from scipy.spatial import cKDTree
    di=((O[:,None,:]-PC[None])*A(1,1,1.6)); j=np.argmin(np.linalg.norm(di,axis=2)/PA,1); rel=(O-PC[j])/PA[j][:,None]; out=unit(rel*A(1.,1.,.5)+UP*.75); dep=np.clip((O-PC[j])[:,2]/.24,0,1); v=R.normal(0,.10,len(O)); tn=np.exp(R.normal(0,.14,len(O)))*(.66+.44*dep); tint=np.c_[tn*(.80+1.2*np.maximum(v,0)),tn*(.84+.35*v),tn*(.92-.5*v)]
    num=int(needles) if q>.5 else 12; tufts(m,R,O,D,num,R.uniform(.088,.108,len(O))[np.repeat(np.arange(len(O)),num)] if q>.5 else .125,.0034 if q>.5 else .0150,tint,out,q>.5); print('   tufts',len(O),'needles',len(O)*num,'clouds',len(Pads)); m.prop=prop; return m
def support(h=1.75,w=1.5,seed=1):
    """bamboo frame under a long limb: two poles leaning together, a cross bar, palm rope"""
    m=Mesh(); R=RNG(seed); tn=(1.0,.92,.72)
    def pole(p,q,r):
        p,q=A(*p),A(*q); L=np.linalg.norm(q-p); t=[0.]; 
        while t[-1]<L: t.append(t[-1]+R.uniform(.24,.33))
        S=sorted(set([0.,L]+[x for x in t if x<L]+[x+.006 for x in t if x<L-.01]+[x-.006 for x in t if 0.01<x<L])); rr=[r*(1-.12*x/L)*(1.10 if any(abs(x-a)<1e-6 for a in t[1:]) else 1.) for x in S]; tube(m,[p+(q-p)*x/L for x in S],np.array(rr),'bamboo',n=20,tint=tn)
    def tie(c,d,r,n=7):
        c,d=A(*c),unit(A(*d)); [tube(m,[c+d*(i-n/2)*.0068+A(math.cos(t),math.sin(t),0)*0+r*(unit(np.cross(d,A(.1,.2,.97)))*math.cos(t)+np.cross(d,unit(np.cross(d,A(.1,.2,.97))))*math.sin(t)) for t in np.linspace(0,2*np.pi,13)],.0034,'rope',n=5,ends=False,tint=(.42,.34,.28)) for i in range(n)]
    pole((-w*.34,0,-.25),(w*.10,0,h+.24),.030); pole((w*.34,.05,-.25),(-w*.10,.05,h+.24),.030); pole((-w*.5,.025,h-.02),(w*.5,.025,h+.0),.024); tie((0,.025,h+.02),(1,0,0),.045); tie((-.03,.02,h+.02),(0,.1,1),.052); return m
def ring(r0=.42,r1=.95):
    """cast iron grating round the trunk, lying in its frame"""
    m=Mesh(); P=[]; n=36
    for i in range(n):
        a0,a1=2*np.pi*i/n,2*np.pi*(i+1)/n
        for j,(a,b) in enumerate(((r0+.05,r0+.20),(r0+.235,r0+.385),(r0+.42,r1-.045))): g=.017/((a+b)/2); w=np.linspace(a0+g/2,a1-g/2,4); P.append(Polygon([(b*math.cos(t),b*math.sin(t)) for t in w]+[(a*math.cos(t),a*math.sin(t)) for t in w[::-1]])) if i%1==0 else None
    holes=unary_union([p.buffer(-.0105) for p in P]); disc=Point(0,0).buffer(r1-.012,48).difference(Point(0,0).buffer(r0,48)); plate(m,disc.difference(holes),.022,'iron',.002,1,move(0,0,-.018),tint=(.95,.86,.8),size=(.8,1.4)); plate(m,Point(0,0).buffer(r1+.02,48).difference(Point(0,0).buffer(r1-.008,48)),.05,'iron',.002,1,move(0,0,-.045),tint=(.9,.82,.75)); lathe(m,[(0,-.07),(r1,-.07)],'soil',n=32,tint=(.6,.55,.5)) ; return m
def litter(n=650,r=1.7,seed=5):
    """brown pairs of needles that have dropped under a pine, lying flat"""
    m=Mesh(); R=RNG(seed); d=r*R.random(n)**.75; a=R.uniform(0,6.283,n); c=np.c_[d*np.cos(a),d*np.sin(a),R.uniform(.003,.011,n)]; P=[]
    for k in (-1,1): t=R.uniform(0,6.283,n) if k<0 else t+R.normal(.22,.10,n); e=np.c_[np.cos(t),np.sin(t),R.normal(0,.035,n)]; s_=np.c_[-np.sin(t),np.cos(t),0*t]; L=R.uniform(.06,.10,n)[:,None]; P.append(np.stack([c-s_*.0011,c+s_*.0011,c+e*L],1))
    P=np.concatenate(P); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); P[g[:,2]<0]=P[g[:,2]<0][:,::-1]; m.add('leaf',P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),np.tile([(.4,0),(.6,0),(.5,1)],(len(P),1)),'sugi_dead',nrm=(0,0,1),tint=np.repeat(np.exp(R.normal(0,.25,(len(P),1)))*A(1.2,1.1,.9),3,0)); return m
SHAPES=dict(a=dict(seed=4,H=7.4,lean=(-.35,.15),bow=.16,tiers=8,first=.27,Lm=(1.60,.95),pad=(.98,.74),crown=.98,az0=.2,needles=70),b=dict(seed=8,H=8.3,lean=(.7,-.25),bow=.34,r0=.20,tiers=10,first=.18,Lm=(1.95,.80),pad=(1.12,.72),crown=.86,az0=1.1,needles=60,two=.9,dens=215),c=dict(seed=15,H=5.4,lean=(1.5,.2),bow=.30,r0=.20,tiers=5,first=.34,Lm=(1.6,.8),pad=(.95,.66),crown=.90,az0=2.4,extra=((.27,.10,3.0,.95),),needles=88))
if __name__=='__main__':
    w=sys.argv[1:] or ['a','b','c','mid','support','ring','litter']
    for k,v in SHAPES.items():
        if k in w: m=pine(**v); done('pine_'+k,m,prop=m.prop)
        if 'mid' in w: m=pine(q=.3,**v); done('pine_%s_mid'%k,m,prop=m.prop)
    if 'support' in w: done('pine_support',support())
    if 'litter' in w: done('pine_litter',litter())
    if 'ring' in w: done('pine_ring',ring())
