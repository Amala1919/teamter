"""Sugi (cedar), hinoki (cypress) and moso bamboo. python3 conifers.py sugi_a hinoki_b bamboo_c ..."""
from veg import *; from trees import clumps,small_wood
def cord(n=4,r=.118,hook=.25,seed=0):
    """shoot of cedar: needles all round a bowed axis, as saw teeth in turning planes; the teeth share the points of the axis"""
    rs=RNG(seed); ax=lambda y:A(0,y,hook*(y*y-.15*y)); V=[ax(i/n) for i in range(n+1)]; T=[]
    for i in range(n):
        a=i*1.25+rs.uniform(-.3,.3)
        for s in (0,np.pi): rr=r*(1.1-.55*(i/n)**2)*rs.uniform(.85,1.2); b=a+s; V.append(ax(min((i+1)/n+.10,1.08))+A(np.cos(b)*rr,0,np.sin(b)*rr)); T.append((max(i-1,0) if i>1 else i,i+1,len(V)-1))
    V=np.array(V); t=tpl(V,T); c=V-np.c_[0*V[:,0],V[:,1],hook*(V[:,1]**2-.15*V[:,1])]; t['N']=unit(unit(c*(1,0,1)+A(0,0,1e-3))*.75+A(0,.15,.75)); f=np.cross(t['V'][t['T'][:,1]]-t['V'][t['T'][:,0]],t['V'][t['T'][:,2]]-t['V'][t['T'][:,0]]); w=(f*t['N'][t['T']].mean(1)).sum(1)<0; t['T'][w]=t['T'][w][:,::-1]; t['C']=np.r_[np.full(n+1,.86),np.full(2*n,1.12)][:,None]*np.ones(3); return t
def fan(seed=0,pairs=8,w=.52):
    """flat spray of cypress: side shoots in one plane, each a scaly strip with notches"""
    rs=RNG(seed); V=[]; T=[]
    def strip(o,d,l,b):
        s=A(-d[1],d[0]); k=len(V); P=[o-s*b*.35,o+s*b*.35,o+d*l*.45+s*b*rs.uniform(.8,1.2),o+d*l*.38-s*b*rs.uniform(.8,1.2),o+d*l]; V.extend(P); T.extend([(k,k+1,k+2),(k,k+2,k+3),(k+3,k+2,k+4)])
    for i in range(pairs):
        y=.10+.80*i/pairs; l=w*(1-.62*(i/pairs)**1.3)*(.75 if i==0 else 1)
        for sd in (-1,1): a=np.radians(rs.uniform(38,56)); strip(A(0,y+sd*.02),A(sd*np.sin(a),np.cos(a)),l*rs.uniform(.72,1.1),.050)
        if i%2: sd=rs.choice([-1,1]); strip(A(sd*w*.30*(1-.5*i/pairs),y+.20*w),A(sd*.35,.94),l*.5,.036)
    strip(A(0,0),A(0,1.),.55,.018); strip(A(0,.5),A(0,1.),.5,.032); V=np.array(V); r=np.linalg.norm(V,axis=1); z=-.22*r*r-.16*np.abs(V[:,0])+.02*np.sin(V[:,0]*30+seed); return tpl(np.c_[V,z],T,UV=V*.5+(.5,0))
CORD=[cord(4,.118,h,i) for i,h in enumerate((.25,.4,.1,-.12))]; FAN=[fan(i,6) for i in range(4)]
SP=dict(sugi=dict(H=(23.,20.6,25.),r0=(.34,.27,.46),h0=(.53,.48,.58),W=(2.5,2.1,2.9),n=(110,96,128),bark='bark_sugi',rel='sugi',flare=(.55,.45,6)),
        hinoki=dict(H=(18.4,16.2,20.),r0=(.22,.18,.28),h0=(.44,.36,.50),W=(2.2,2.0,2.5),n=(105,95,120),bark='bark_hinoki',rel='hinoki',flare=(.5,.4,5)))
def conifer(k,v):
    """trunk and boughs; returns skeleton and the places of sprays: point, direction, face, how far out (0..1), height share"""
    q=SP[k]; rs=RNG((500 if k=='sugi' else 560)+v); H=q['H'][v]; h0=q['h0'][v]; s=Skel(); z=np.r_[np.linspace(-.45,2,9),np.linspace(2.5,H,int(H/.55))]; wob=np.cumsum(rs.normal(0,.010,(len(z),2)),0); wob-=np.linspace(0,1,len(z))[:,None]*wob[-1]; X=np.c_[wob*2,z]; tr=s.path(X); S=[]; n=q['n'][v]; holes=rs.uniform(0,6.28,5),rs.uniform(.05,.85,5)
    for i in range(n):
        t=((i+rs.uniform(-1.6,1.6))/n); t=np.clip(t,0,1)**.92; h=H*(h0+(1-h0)*.985*t); a=i*2.39996+rs.uniform(-.7,.7); prof=(np.sin(np.pi*np.clip(.20+.80*t,0,1))**.62*(1-.30*t)+.05) if k=='sugi' else (.28+.90*(1-t)**.75)*min(1,.55+2.2*t); L=q['W'][v]*prof*rs.uniform(.68,1.18)
        if min(abs(np.angle(np.exp(1j*(a-b))))+abs(t-c)*4 for b,c in zip(*holes))<.35: L*=.45      # gaps
        L=max(L,.22); e=A(np.cos(a),np.sin(a),0); el=(-.10+.75*t**1.3 if k=='sugi' else .05+.55*t**1.2)+rs.normal(0,.16); m=max(4,int(L/.28)); u=np.linspace(0,1,m+1)[1:]; sag=(.34 if k=='sugi' else .30)*(1-t*.8)*rs.uniform(.6,1.3); up=(.30 if k=='sugi' else .05); zz=L*(np.sin(el)*u-sag*u**1.6+up*u**3.2); j=tr[int(np.argmin(np.abs(z-h)))]; b0=X[j]; w=np.cumsum(rs.normal(0,.03,m))*L*.5; sd=np.cross(UP,e); B=b0+e*(L*np.cos(el)*u)[:,None]+sd*w[:,None]+UP*zz[:,None]; I=s.path(B,j)
        BR=[(B,L,m,dd_) for dd_ in (1.,)]      # the bough itself, then its forks
        for _ in range((2 if k=='sugi' else 2) if L>.9 else 0):
            c=rs.integers(max(0,m//3-1),max(1,m-2)); l2=L*rs.uniform(.38,.62); m2=max(3,int(l2/.24)); sg=rs.choice([-1,1]); w2=np.linspace(0,1,m2+1)[1:]; h2=unit(unit((B[c+1]-B[c])*(1,1,0))*1.+sd*sg*rs.uniform(.6,1.3)); B2=B[c]+h2*(l2*w2)[:,None]+UP*(l2*(rs.uniform(-.12,.30)*w2+(.30 if k=='sugi' else -.22)*w2**2.5-.10*w2))[:,None]; s.path(B2,I[c]); BR.append((B2,l2,m2,.8))
        for B_,L_,m_,_q in BR:
            ns=int((30 if k=='sugi' else 34)*(L_/2.)**1.15)+3
            for _ in range(ns):
                f=rs.uniform(.20 if t>.45 or _q<1 else .40,1)**.70; x=f*m_-1; c=int(np.clip(np.floor(x),0,m_-2)); g=np.clip(x-c,0,1); p=B_[c]*(1-g)+B_[c+1]*g; dd=unit(B_[c+1]-B_[c]); side=rs.choice([-1,1]); ln=(.40 if k=='sugi' else .46)*min(L_,1.7)*(1-f*.80)*rs.uniform(.15,1.)*.62+.02
                if k=='sugi': d=unit(dd*rs.uniform(.3,1.1)+np.cross(UP,dd)*side*rs.uniform(.0,1.)+UP*rs.uniform(-.55,.95))      # all round: tufts, not combs
                else: d=unit(dd*rs.uniform(.5,1.2)+np.cross(UP,dd)*side*rs.uniform(.4,1.1)+UP*rs.normal(-.06,.22))
                S.append((p,p+d*ln,unit(d+dd*.5+UP*(.35 if k=='sugi' else -.34)),f,t))
    for i in range(int(n*.24)):      # dead stubs under the crown
        h=H*rs.uniform(h0*.50,h0*1.06); a=rs.uniform(0,6.28); j=tr[int(np.argmin(np.abs(z-h)))]; L=rs.uniform(.15,1.1)*(.4 if h<h0*.8*H else 1); e=A(np.cos(a),np.sin(a),rs.uniform(-.35,.1)); s.path([X[j]+e*L*.5,X[j]+e*L-UP*.12*L],j)
    s.finish(q['r0'][v],.006,smooth=1); top=np.array([x[2] for x in X]); R=q['r0'][v]*np.clip((H-z)/H,0,1)**.82*(.86)+.012
    for a,b in zip(tr,R): s.R[a]=b
    for c in s.ch[1:]: l=np.linalg.norm(s.P[c[-1]]-s.P[c[0]]); r=.0065+.0125*l; s.R[c[1:]]=r*np.linspace(1,.28,len(c)-1); s.R[c[0]]=s.R[c[0]]
    s.ctr=A(0,0,H*(h0+1)/2); return s,rs,H,[np.array(x) for x in zip(*S)]
def spray_leaves(k,rs,F,S,N,twig):
    """shoots on every spray: cords all round (sugi), flat fans like roof tiles (hinoki)"""
    b,o,d,f,t=S; per=max(1,int(N/len(o))); J=np.repeat(np.arange(len(o)),per); n=len(J); l=np.linalg.norm(o-b,axis=1)
    if k=='sugi':
        ax=d[J]; u=rs.uniform(-.15,1,n); LN=rs.uniform(.18,.32,len(o))[J]; ref=unit(np.cross(ax,UP+.01)); bb=np.cross(ref,ax); ph=rs.uniform(0,6.28,n); al=np.radians(rs.uniform(25,62,n))*(1.15-.6*np.clip(u,0,1)); r=ref*np.cos(ph)[:,None]+bb*np.sin(ph)[:,None]; q=unit(ax*np.cos(al)[:,None]+r*np.sin(al)[:,None]+UP*.18); p=o[J]-ax*.06+ax*(u*LN)[:,None]+UP*(.10*u*u*LN)[:,None]; sz=rs.uniform(.12,.215,n)*(1.1-.3*u); nn=unit(UP+r*.4); ti=tone(rs,n,.12,.06)*np.exp(rs.normal(0,.12,len(o)))[J][:,None]; c=rs.random(len(o))[J]; w=rs.random(n); dead=(t[J]<.25)&(c<.07)|(w<.012); br=~dead&(c>.84)&(w<.75); g=~dead&~br
        for mt,z in (('sugi',g),('sugi_bronze',br),('sugi_dead',dead)): F.add(mt,CORD,p[z],q[z],nn[z],sz[z],ti[z])
        twig+=[(np.array([x,y+e*.10]),A(.0052,.0018)) for x,y,e in zip(b,o,d)]
    else:
        ax=d[J]; sd=unit(np.cross(ax,UP+.01)); s_=rs.uniform(-1,1,n); u=rs.uniform(-.2,1,n); LN=rs.uniform(.16,.30,len(o))[J]; p=o[J]+ax*(u*LN)[:,None]+sd*(s_*.10)[:,None]; q=unit(ax+sd*(s_*.75)[:,None]-UP*rs.uniform(.0,.35,n)[:,None]); nn=unit(UP+ax*.25+ball(rs,n)*.26); sz=rs.uniform(.18,.33,n)*(1.05-.25*np.abs(s_)); ti=tone(rs,n,.12,.05)*np.exp(rs.normal(0,.12,len(o)))[J][:,None]; w=rs.random(len(o))[J]; dead=(t[J]<.3)&(w<.06)
        for mt,z in (('hinoki',~dead),('hinoki_dead',dead)): F.add(mt,FAN,p[z],q[z],nn[z],sz[z],ti[z])
        twig+=[(np.array([x,y+e*.10]),A(.0048,.0016)) for x,y,e in zip(b,o,d)]
_pic={}
def conifer_pictures(k):
    """s0 s1: one spray; b0 b1: a whole bough"""
    if k in _pic: return _pic[k]
    q=leaves_json(); col={a:np.array(b['color']) for a,b in q.items() if 'color' in b}; Ts=[]
    for i,(n,w,l) in enumerate(((3,.16,.34),(4,.2,.36),(46,.95,1.9),(54,.85,1.9))):
        rs=RNG(600+i); m=Mesh(); F=Foliage(); tw=[]
        if n<9: b=np.zeros((n,3)); o=np.c_[rs.uniform(-.5,.5,n)*w,rs.uniform(.05,.5,n)*l,np.zeros(n)]; d=unit(np.c_[rs.uniform(-.6,.6,n),np.ones(n),np.zeros(n)])
        else: y=rs.uniform(.12,1,n); sd=rs.choice([-1,1],n); b=np.c_[0*y,y*l*.8,0*y]; o=np.c_[sd*w*.55*rs.uniform(.1,1,n)*np.sin(np.pi*np.clip(y*.72+.22,0,1)),y*l*.8+.12,0*y]; d=unit(np.c_[sd*rs.uniform(.2,.9,n),np.ones(n),0*y]); tw.append((np.array([(0,0,0),(0,l*.5,0),(0,l*.85,0)]),A(.014,.010,.005)))
        if k=='hinoki': F2=Foliage(); spray_leaves(k,rs,F2,(b,o,d,0*o[:,0],0*o[:,0]+1),n*7,tw); F.L=[(a,T,O,unit(D*(1,1,.1)),A(0,0,1.)+0*O,s,c) for a,T,O,D,N,s,c in F2.L]
        else: F2=Foliage(); spray_leaves(k,rs,F2,(b,o,d,0*o[:,0],0*o[:,0]+1),n*22,tw); F.L=[(a,T,O*(1,1,.5),unit(D*(1,1,.5)),N,s,c) for a,T,O,D,N,s,c in F2.L]
        F.build(m,rs); rods(m,tw,'twig',3); P=np.concatenate([B['pos'] for B in m.arrays().values()]); h=P[:,1].max()*1.02; W=np.abs(P[:,0]).max()*2.04; y0=min(P[:,1].min(),0)*1.02; Ts.append((('s%d' if n<9 else 'b%d')%i,paint(m,(512,512),A(1,0,0),A(0,1,0),(-W/2,y0,W/2,h),col),W,h-y0))
    _pic[k]=sheet(k,Ts,k); return _pic[k]
def make_conifer(k,v):
    s,rs,H,S=conifer(k,v); q=SP[k]; it=conifer_pictures(k); name='%s_%s'%(k,'abc'[v]); b,o,d,f,t=S; out=unit((o-s.ctr)*(1,1,.25)+1e-6)
    for lv in ('near','mid','far'):
        m=Mesh(); rs=RNG(3)
        if lv=='near': timber(m,s,q['bark'],RNG(77),q['rel'],(1,1,1),q['flare'],nmax=110); F=Foliage(); tw=[]; spray_leaves(k,rs,F,S,(44000,40000,47000)[v] if k=='sugi' else (8600,7800,9200)[v],tw); F.build(m,rs); small_wood(m,tw,q['bark'],(.55,.5,.42))
        elif lv=='mid':
            timber(m,s,q['bark'],RNG(77),q['rel'],(1,1,1),q['flare'],nmax=110,q=.4,cut=.010); r=max(1,int(np.ceil(5200/len(o)))); J=np.repeat(np.arange(len(o)),r)[:]; n=len(J); J=J[rs.permutation(n)[:min(n,8200)]]; n=len(J); D=unit(d[J]+ball(rs,n)*.35); nn=unit(UP*(.6 if k=='sugi' else 1.2)+out[J]*.5+ball(rs,n)*.35); cards(m,'cards_'+k,{a:c for a,c in it.items() if a[0]=='s'},o[J]-D*.08+ball(rs,n)*.05,D,nn,rs.uniform(.85,1.35,n)*1.1,tone(rs,n,.14,.04),rs)
        else:
            timber(m,s,q['bark'],RNG(77),q['rel'],(1,1,1),q['flare'],nmax=60,q=.2,cut=.045); P=[];D=[];L=[]
            for c in s.ch[1:]:
                l=np.linalg.norm(s.P[c[-1]]-s.P[c[0]])
                if l>.3 and s.P[c[0]][2]>H*SP[k]['h0'][v]-.1: P.append(s.P[c[0]]); D.append(unit(s.P[c[-1]]-s.P[c[0]])); L.append(l)
            P=np.repeat(np.array(P),2,0); D=np.repeat(np.array(D),2,0); L=np.repeat(np.array(L),2); n=len(P); nn=unit(UP*np.tile([1.,.35],n//2)[:,None]+np.cross(D,UP)*np.tile([.25,1.],n//2)[:,None]+ball(rs,n)*.2); cards(m,'cards_'+k,{a:c for a,c in it.items() if a[0]=='b'},P,D,nn,np.clip(L/1.55,.35,2.),tone(rs,n,.16,.06),rs)
        keep(name+'_'+lv,m,height=H,crown=q['W'][v],kind=k)
# ---------------------------------------------------------------- bamboo
BL=[rhomb(.135,m,d,f) for m,d,f in ((.35,.25,.10),(.40,.6,.08),(.30,.1,.14))]; BN=[blade(.14,[(.25,.95),(.6,.8)],droop=d,fold=f) for d,f in ((.3,.1),(.7,.08))]
def bamboo(v,lv):
    rs=RNG(700+v); m=Mesh(); n=(9,8,10)[v]; P=[]; 
    while len(P)<n:
        p=rs.uniform(-1.7,1.7,2)
        if all(np.hypot(*(p-q))>.62 for q in P) and np.hypot(*p)<1.9: P.append(p)
    F=Foliage(); tw=[]; lean=rs.uniform(0,6.28); q=dict(near=1.,mid=.45,far=.2)[lv]; cd=[]
    for i,p in enumerate(P):
        H=rs.uniform(13.6,17.2); r0=rs.uniform(.046,.060); old=rs.random()<.28; a=lean+rs.normal(0,.9); e=A(np.cos(a),np.sin(a),0); sw=rs.uniform(1.8,3.8); zs=[-.25,0.]; 
        while zs[-1]<H: u=zs[-1]/H; zs.append(zs[-1]+(.13+.27*np.clip(u/.22,0,1) if u<.3 else .40-.20*(u-.3)/.7)*rs.uniform(.92,1.08))
        Z=np.array(zs); u=np.clip(Z/H,0,1); ctr=np.c_[p[0]+0*Z,p[1]+0*Z,0*Z]+e*(sw*(.12*u+.88*u**3.8))[:,None]; ctr[:,2]=Z-sw*.50*u**5; rad=r0*np.clip(1-u,0,1)**.62*(1-.12*u)+.003; C=[];R=[];TI=[]; g=A(.86,1.,.62)*rs.uniform(.85,1.1) if not old else A(1.25,1.08,.62)*rs.uniform(.8,1.)
        for j in range(len(Z)-1):
            x,y=ctr[j],ctr[j+1]
            for f,rr,c in (((.0,1.055,.72),(.045,.985,1.0),(.5,.985,1.),(.93,.99,1.10),(.985,1.05,1.30)) if lv=='near' else ((.0,1.03,.85),(.96,1.,1.15)) if lv=='mid' else ((0.,1.,1.),)): C.append(x+(y-x)*f); R.append((rad[j]*(1-f)+rad[j+1]*f)*rr); TI.append(np.clip(g*c,0,1.7) if c<1.25 else np.array([1.25,1.3,1.15]))
        C,R,TI=np.array(C),np.array(R),np.array(TI); rods(m,[(C,R)],'bamboo',dict(near=14,mid=8,far=4)[lv],TI); first=int(np.searchsorted(Z,H*rs.uniform(.38,.50)))
        for j in range(first,len(Z)-1):
            az=(j%2)*np.pi+a+1.2+rs.normal(0,.25); uu=u[j]
            for b in (0,1):
                L=(2.1*(1-uu)**.60+.35)*rs.uniform(.6,1.05)*(1 if b==0 else .7); ee=A(np.cos(az+b*.7-.35),np.sin(az+b*.7-.35),0); k=6; w=np.linspace(0,1,k); el=rs.uniform(.5,.85); B=ctr[j]+ee*(L*np.cos(el)*w)[:,None]+UP*(L*(np.sin(el)*w-.75*w**2.1))[:,None]; tw.append((B,np.linspace(.0055,.0012,k))); ns=int((15 if lv=='near' else 3)*L/1.2)+2; t=rs.uniform(.18,1,ns)**.8; i0=np.clip((t*(k-1)).astype(int),0,k-2); o=B[i0]+(B[i0+1]-B[i0])*(t*(k-1)-i0)[:,None]; dd=unit(unit(B[i0+1]-B[i0])+ball(rs,ns)*.75-UP*.25); cd.append((o,dd,old))
    O=np.concatenate([c[0] for c in cd]); D=np.concatenate([c[1] for c in cd]); OL=np.concatenate([np.full(len(c[0]),c[2]) for c in cd]); 
    if lv=='near':
        nl=(108000,96000,118000)[v]; num=5; per=max(1,int(round(nl/num/len(O)))); J=np.repeat(np.arange(len(O)),per); N=len(J); d=unit(D[J]+ball(rs,N)*.6-UP*.1); l=rs.uniform(.08,.24,N); E=O[J]+d*l[:,None]-UP*(l*.2)[:,None]; ribbons(m,O[J],d,l,rs,'bamboo',(.8,.9,.5),w=.0011,sag=.2); K=np.repeat(np.arange(N),num); a=np.tile(np.linspace(-1,1,num),N)+rs.normal(0,.2,N*num); sd=unit(np.cross(d,UP+.01))[K]; q_=unit(d[K]*.8+sd*a[:,None]*.9-UP*rs.uniform(.15,.9,N*num)[:,None]); nn=unit(UP+ball(rs,N*num)*.5); sz=rs.uniform(.070,.125,N*num); ti=tone(rs,N*num,.12,.07); oldl=OL[J][K]&(rs.random(N*num)<.18)|(rs.random(N*num)<.03); F.add('bamboo',BL,E[K][~oldl],q_[~oldl],nn[~oldl],sz[~oldl],ti[~oldl]); F.add('bamboo_old',BL,E[K][oldl],q_[oldl],nn[oldl],sz[oldl],ti[oldl]); F.build(m,rs); rods(m,tw,'bamboo',3,(.85,.95,.5))
    else:
        it=bamboo_pictures(); nc=dict(mid=8500,far=480)[lv]; J=rs.permutation(np.tile(np.arange(len(O)),nc//len(O)+1))[:nc]; d=unit(D[J]+ball(rs,nc)*.5-UP*.35); nn=unit(UP+ball(rs,nc)*.6); cards(m,'cards_bamboo',{a:c for a,c in it.items() if a[0]==('s' if lv=='mid' else 'b')},O[J]-d*.05,d,nn,rs.uniform(.8,1.3,nc),tone(rs,nc,.13,.05),rs); rods(m,tw[::1 if lv=='mid' else 4],'bamboo',3,(.85,.95,.5))
    keep('bamboo_%s_%s'%('abc'[v],lv),m,height=16.,crown=3.,kind='bamboo',tile=3.4)
def bamboo_pictures():
    if 'bamboo' in _pic: return _pic['bamboo']
    q=leaves_json(); col={a:np.array(b['color']) for a,b in q.items() if 'color' in b}; Ts=[]
    for i,(n,l) in enumerate(((7,.34),(9,.38),(70,1.25),(84,1.25))):
        rs=RNG(740+i); m=Mesh(); F=Foliage(); y=rs.uniform(.05,1,n)*l*.8; x=rs.normal(0,.16 if n<9 else .22,n)*l; num=6; K=np.repeat(np.arange(n),num); a=np.tile(np.linspace(-1.1,1.1,num),n)+rs.normal(0,.2,n*num); O=np.c_[x,y,0*x][K]; F.add('bamboo',BN,O,np.c_[np.sin(a),np.cos(a),0*a],unit(A(0,0,1.)+ball(rs,len(a))*.5),rs.uniform(.07,.125,len(a)),tone(rs,len(a),.15,.08)); F.build(m,rs); rods(m,[(np.array([(0,0,0),(xx*.5,yy*.6,0),(xx,yy,0)]),A(.002,.0015,.001)) for xx,yy in zip(x,y)],'twig',3); P=np.concatenate([B['pos'] for B in m.arrays().values()]); h=P[:,1].max()*1.02; W=np.abs(P[:,0]).max()*2.04; y0=min(P[:,1].min(),0)*1.02; col['twig']=A(.20,.22,.07); Ts.append((('s%d' if i<2 else 'b%d')%i,paint(m,(512,512),A(1,0,0),A(0,1,0),(-W/2,y0,W/2,h),col),W,h-y0))
    _pic['bamboo']=sheet('bamboo',Ts,'bamboo'); return _pic['bamboo']
if __name__=='__main__':
    leaves_json(); import time
    for n in sys.argv[1:]:
        t=time.time(); k,v=n.split('_'); v='abc'.index(v)
        if k=='bamboo': [bamboo(v,lv) for lv in('near','mid','far')]
        else: make_conifer(k,v)
        print('   %.0f s'%(time.time()-t),flush=True)
