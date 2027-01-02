"""The thick torii of the hill way (HILL from the first bend to the fork): 32 shapes, no shape twice within twenty, 30 inscriptions of their own (sheet donor_big), uneven distances. Measured by eye on refs/torii 08, 11, 43: posts 24 to 33 cm, black can with a lid of 4.5 cm, rivets under its edge, a hoop with bolts below the lid, feet of old mortar, no two alike, sunk in and with earth and leaves against them. Called by tunnels.py; the twelve of photograph 18 are put in afterwards by match/night_stretch.py"""
from torii import *; from plan import *; import wear
def wood_heal(m): sys.path.insert(0,HERE+'/halls'); import wood; wood.heal(m)
PAINT=(('shu_new',.34),('shu_mid',.28),('shu_rose',.12),('shu_pink',.03),('shu_old',.16),('shu_worn',.07)); N=32
def wave(R,n,amp,k0=2,k1=9):
    """a closed uneven line: n+1 values round the circle"""
    t=np.linspace(0,2*np.pi,n+1); return amp*sum(R.normal()/k**.6*np.sin(k*t+R.uniform(0,6.28)) for k in range(k0,k1))/1.6
def foot(m,x,rc,r,R):
    """the foot of one post: mortar put round the sleeve by hand long ago. Every one has its own form (round like a tyre, flared like a bell, low and lumpy), stands askew, is sunk in, and earth and leaves have been washed against it"""
    n=52; h=R.uniform(.090,.190); ro=max(r*R.uniform(1.50,2.05),rc+.045); q=R.random(); t=np.linspace(0,2*np.pi,n+1); sink=R.uniform(.0,.24)*h
    pr=[(ro*1.01,-.20),(ro*1.03,h*.12),(ro*1.02,h*.42),(ro*.97,h*.70),(ro*.89,h*.92),(ro*.80,h),(rc+.004,h*.985)] if q<.42 else [(ro*1.16,-.20),(ro*1.10,h*.06),(ro*1.00,h*.28),(ro*.90,h*.52),(ro*.82,h*.74),(rc+.018,h*.93),(rc+.002,h)] if q<.76 else [(ro*1.06,-.20),(ro*1.07,h*.28),(ro*1.06,h*.58),(ro*1.02,h*.80),(ro*.95,h*.93),(ro*.84,h*.99),(rc+.003,h*1.02)]
    pr=np.array([(max(a,rc+.002),b) for a,b in pr]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; u=np.linspace(0,l[-1],17); from scipy.interpolate import PchipInterpolator as Pc; rr,zz_=Pc(l,pr[:,0])(u),Pc(l,pr[:,1])(u); w1,w2=wave(R,n,.045),wave(R,n,.030,4,15); P=[]
    for i,(a,b) in enumerate(zip(rr,zz_)): f=np.clip((a-rc)/(ro-rc),0,1); k=a*(1+(w1+w2*np.sin(i*.7+w1*40))*f)+wave(R,n,.0016,5,20)*f; P.append(np.stack([x+k*np.cos(t),k*np.sin(t),np.full(n+1,b-sink)+wave(R,n,.0026,2,12)*(b>0)+h*.10*np.sin(t+w1[0]*90)*f*(b>0)],-1))
    P=np.stack(P); P[:,-1]=P[:,0]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,0],axis=0),axis=1))]; g=R.uniform(.34,.82)*A(1,R.uniform(.95,1.03),R.uniform(.80,.95)); sh=(.46+.54*np.clip((P[...,2]+sink)/h,0,1)**.7)[...,None]*g; o=R.uniform(0,1.2,2); skin(m,P,'foot_mortar',uv=np.stack([np.broadcast_to(t*ro+o[0],P.shape[:2]),np.broadcast_to(L[:,None]+o[1],P.shape[:2])],-1),tint=sh.reshape(-1,3),size=(R.uniform(.6,2.8),1.2))
    mh=R.uniform(.010,.042); ws=np.clip(.55+wave(R,n,.55,1,6),0,1.3); M=[]      # the earth against it, higher on one side
    for k,z in ((.93,1.),(1.08,.92),(1.26,.60),(1.52,.24),(1.95,-.55)): e=ro*k*(1+wave(R,n,.05,2,9)); M.append(np.stack([x+e*np.cos(t),e*np.sin(t),mh*ws*max(z,0)+np.minimum(z,0)*.045+wave(R,n,.0030,3,16)*(z<1)-.004],-1))
    M=np.stack(M); M[:,-1]=M[:,0]; skin(m,M,'soil',uv=M[...,:2]+R.uniform(0,2,2),tint=(R.uniform(.80,1.1),)*3,size=(1.2,1)); k=int(R.integers(8,34))
    for _ in range(k):      # leaves that stopped there
        a=R.uniform(0,6.28); d=R.uniform(1.0,1.75); i=int(a/6.2832*n)%n; f=np.interp(d,(.93,1.08,1.26,1.52,1.95),range(5)); c=M[int(f),i]*(1-f%1)+M[min(int(f)+1,4),i]*(f%1)+A(0,0,.004+R.uniform(0,.006)); s_=R.uniform(.022,.062); v=np.linspace(0,1,5); hw=np.interp(v,[0,.3,.7,1],[.05,1,.85,.04])*s_*R.uniform(.20,.30); cu=R.uniform(-.5,.9); X=np.stack([-hw,0*hw,hw],1); Y=np.repeat(((v-.5)*s_)[:,None],3,1); Z=cu*np.abs(X)+R.uniform(0,1.1)*((v[:,None]-.5)**2)*s_; ca,sa=np.cos(a*7),np.sin(a*7); V=np.stack([c[0]+X*ca-Y*sa,c[1]+X*sa+Y*ca,c[2]+Z],-1).reshape(-1,3); m.add('leaf',V,grid_tri(5,3),np.stack([np.repeat([[0,.5,1]],5,0),np.repeat(v[:,None],3,1)],-1).reshape(-1,2),str(R.choice(('dry_brown','dry_dark','dry_tan','dry_grey','dry_pale'),p=(.34,.26,.18,.14,.08))),nrm=(0,0,1),tint=(R.uniform(.5,1.05),)*3)
    return h-sink
def paper(m,s,px,rad,R):
    """a small sticker of a pilgrim or what is left of it: plain paper, no words, torn and dirty"""
    w,h=R.uniform(.030,.065),R.uniform(.040,.085); z0=R.uniform(.95,1.75); a0=(np.pi if s>0 else 0.)+R.normal(0,.75); nx,ny=9,11; torn=R.random()<.85; X,Y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(0,h,ny)); ti=R.normal(0,.05); z=z0+Y+X*ti; c=rad(z)+.0008; a=a0+X/c; P=np.stack([s*px(z)+c*np.cos(a),c*np.sin(a),z],-1).reshape(-1,3); N=np.stack([np.cos(a),np.sin(a),0*a],-1).reshape(-1,3); T=grid_tri(ny,nx); ct=np.stack([X,Y],-1).reshape(-1,2)[T].mean(1)
    if torn: f=R.uniform(0,6.28,3); v=np.sin(ct[:,0]*150+f[0])+np.sin(ct[:,1]*110+f[1])+.9*np.sin(ct[:,0]*330+ct[:,1]*270+f[2]); T=T[v>np.quantile(v,R.uniform(.35,.75))]
    col=np.tile(A(.46,.41,.32)*R.uniform(.55,1.1),(len(P),1)); k=Y.ravel()>h*R.uniform(.55,.8); col[k]*=A(*[(1,1,1),(1.,.42,.34),(.42,.55,.85),(.50,.70,.45)][int(R.integers(4))]); m.add('solid',P,T,np.stack([X,Y],-1).reshape(-1,2),'paper',nrm=N,tint=col)
def feet(r,sl,H,R):
    """sleeve, lid, hoop and bolts of both posts, and the feet they stand on"""
    rad=lambda z:r*(1-.07*np.maximum(z,0)/H)
    def f(m,s,px,z0):
        n=44; a=r*R.uniform(1.19,1.28); t=np.linspace(0,2*np.pi,n+1); hf=foot(m,s*px(0),a*1.01,r,R); zs=np.r_[hf-.03,np.linspace(hf+.02,sl-.088,8)]; u=wave(R,n,.0030,2,6); dn=[(R.uniform(0,6.28),R.uniform(hf+.05,sl-.12),R.uniform(.002,.009),R.uniform(.18,.4)) for _ in range(int(R.integers(0,4)))]; o=R.uniform(0,1.2); mk=R.uniform(.6,2.2); g=tuple(R.uniform(.8,1.5)*A(1,R.uniform(.96,1.06),R.uniform(.86,1.0)))
        def rr(z,k=1.): q=a+u*k; return q-sum(d*np.exp(-(np.angle(np.exp(1j*(t-p)))/w)**2-((z-h)/.060)**2) for p,h,d,w in dn)
        def tube_(rows,v,**k): P=np.stack([np.stack([s*px(z)+q*np.cos(t),q*np.sin(t),np.full(n+1,z)],-1) for q,z in rows]); P[:,-1]=P[:,0]; skin(m,P,'can_black',uv=np.stack([np.broadcast_to(t*a+o,P.shape[:2]),np.broadcast_to(np.asarray(v)[:,None],P.shape[:2])],-1),size=(mk,1.2),tint=g,**k)
        tube_([(rr(z),z) for z in zs],zs); b=rr(sl-.086)+.0016      # the hoop that holds the sheet, with its bolts, then the lid
        tube_([(b-.0012,sl-.090),(b,sl-.0885),(b,sl-.0530),(b-.0012,sl-.0515)],(sl-.09,sl-.088,sl-.053,sl-.051)); c=b+.0045; tube_([(b-.001,sl-.0505),(c-.001,sl-.0500),(c,sl-.0480),(c,sl-.0060),(c-.0022,sl-.0018),(c-.0060,sl-.0002)],(sl-.05,sl-.0495,sl-.048,sl-.006,sl-.002,sl)); up=R.uniform(.010,.024); tube_([(c-.0060,sl-.0002),(c*.5+r*.5,sl+up*.55),(r*.985,sl+up)],(.67,.70,.735)); k=int(R.integers(4,8)); w0=R.uniform(0,6.28)
        for v in range(k): w=w0+v*2*np.pi/k+R.normal(0,.04); q=float(np.interp(w%(2*np.pi),t,b)); lathe(m,[(.0105,0),(.0100,.0030),(.0078,.0062),(.0040,.0082),(0,.0088)],'can_black',M=move(s*px(sl-.07)+q*np.cos(w),q*np.sin(w),sl-.070)@frame((0,0,0),(-np.sin(w),np.cos(w),0),(0,0,1),(np.cos(w),np.sin(w),0)),n=10,tint=g)
        if R.random()<.20: paper(m,s,px,rad,R)
    return f
def shapes():
    cum=np.cumsum([w for _,w in PAINT]); L=[]
    for i in range(N):
        R=np.random.default_rng(3100+i); p=PAINT[int(np.searchsorted(cum,((i*13)%N+.5)/N))][0]; r=float(R.choice((.120,.135,.135,.150,.165),p=(.18,.30,.22,.20,.10)))*R.uniform(.98,1.03); W=2.56+R.normal(0,.06)+(r-.135)*1.2; H=3.10+R.normal(0,.07)+(r-.135)*4; sl=float(np.clip(R.normal(.52,.060),.41,.66)); t=1+R.normal(0,.05); bm=wear.some_beam(R,p)
        m=torii(r=r,W=W,H=H,lean=.020,sleeve=sl,nuki=.48+R.normal(0,.03),ring=0.,over=.55+R.normal(0,.05),rise=.085,paint=p,beam=bm,ho=i,seed=3100+i,plaque=True,tint=(t*R.uniform(.97,1.03),t*R.uniform(.92,1.06),t),moss=R.uniform(.7,2.0),big=True,nz=20,feet=feet(r,sl,H,R),sheet='donor_big',wide=3.5,pq=(R.uniform(.46,.78),R.uniform(.26,.42),str(R.choice((p,bm,'shu_old'),p=(.60,.25,.15))))); wear.wear(m,p,R,1.1,.62,tall=1.45); wear.shift_beams(m,(bm,),R); wear.lean(m,W,(R.normal(0,.011),R.normal(0,.007)),(R.normal(0,.011),R.normal(0,.007)))
        wood_heal(m); check(m,'b%d'%i) if i<2 else None; save('torii/b%d'%i,m); L.append(r)
    return L
def rows(O_,s0,s1):
    L=shapes(); R=np.random.default_rng(3300); used=[]; ins=[int(x) for _ in range(4) for x in R.permutation(30)]; s=s0; d=0.; k=0
    while s<s1:
        while True:
            j=int(R.integers(N))
            if j not in used[-20:]: break
        used.append(j); d=.72*d+R.normal(0,.030); p,t=HILL.at(s,d+R.normal(0,.018)); z=float(ground(p)[0]); M=place((*p[0],z-.035-R.uniform(0,.045)),math.atan2(t[0,1],t[0,0])-math.pi/2+R.normal(0,.024))@turn('x',R.normal(0,.55))@turn('y',R.normal(0,.40)); O_.append(dict(geo='torii/b%d'%j,m=M[:3].round(5).ravel().tolist(),ins=ins[k],line='b',s=round(s,2))); k+=1; s+=2*L[j]+float(np.clip(R.gamma(5.5,.145),.34,1.55))
    print('thick torii',k,'over %.1f m'%(s1-s0),flush=True)
