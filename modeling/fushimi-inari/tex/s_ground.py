"""Forest floor: earth, fallen leaves, moss."""
from tx import *
from s_stone import stones
Q=168      # pixels of one drawn leaf
def _shape(y,wl,wr=None,cx=.5,bend=0.):
    """outline of a leaf from half widths along its length"""
    wr=wl if wr is None else wr; c=cx+bend*np.sin(np.pi*y)**1.; return np.r_[np.c_[c-wl,y],np.c_[c+wr,y][::-1]]
def _ras(polys,strokes=(),q=Q,up=4):
    im=Image.new('L',(q*up,q*up)); d=ImageDraw.Draw(im); k=q*up; f=lambda P:[(float(x)*k,(1-float(y))*k) for x,y in P]
    for P,g in polys: d.polygon(f(P),fill=g)
    for P,w,g in strokes: d.line(f(P),fill=g,width=max(1,int(w*k)),joint='curve')
    return np.asarray(im.resize((q,q),Image.BOX),f4)/255
def _leaf(r,kind):
    """(alpha, veins) of one leaf: stalk below, tip above, length 1"""
    y=np.linspace(.13,.985,90); s=(y-.13)/.855; bend=r.normal(0,.03); wob=lambda:1+.03*np.sin(s*r.uniform(8,20)+r.uniform(0,6)); stalk=[([(.5,.0),(.5+r.normal(0,.01),.07),(.5,.14)],.014,255)]
    if kind=='kusu': w=r.uniform(.17,.215)*np.sin(np.pi*s**.86)**.85*(1-.60*smooth(.80,1,s)); nv=5
    elif kind=='kashi': w=r.uniform(.135,.175)*np.sin(np.pi*s**1.02)**.72*(1-.45*smooth(.86,1,s)); w=w*(1-.10*((s*13)%1)*(s>.45)*(s<.95)); nv=10
    elif kind=='shii': w=r.uniform(.12,.155)*np.sin(np.pi*s**.92)**.75*(1-.55*smooth(.80,1,s)); nv=8
    elif kind=='take': w=r.uniform(.045,.06)*np.sin(np.pi*s**.6)**.6; nv=0
    else: w=r.uniform(.25,.30)*np.sin(np.pi*s**1.25)**.8*(1-.16*np.abs(((s*10)%1)-.6)*(s>.1)); nv=10      # nara, deciduous oak
    o=_shape(y,w*wob(),w*wob(),.5,bend); a=_ras([(o,255)],stalk); c=lambda q:.5+bend*np.sin(np.pi*q); mid=[([(c(q),q) for q in np.linspace(.02,.96,24)],.013,255)]; L=[]
    for k in range(nv):
        u=(k+.4)/nv*.92; 
        for e in (-1,1): W=float(np.interp(u+.10,s,w)); L.append(([(c(.13+.855*u),.13+.855*u),(c(.13+.855*u)+e*W*.5,.13+.855*(u+.055)),(c(.13+.855*u)+e*W*.93,.13+.855*(u+.125))],.0065,150))
    if kind=='kusu':
        for e in (-1,1): L.append(([(.5,.20)]+[(c(q)+e*float(np.interp((q-.13)/.855,s,w))*.55*smooth(.2,.42,np.array(q)),q) for q in np.linspace(.26,.75,14)],.009,210))
    if kind=='take': L=[([(c(q)+e*.5*float(np.interp((q-.13)/.855,s,w)),q) for q in np.linspace(.2,.9,12)],.004,120) for e in (-1,1)]
    return a,_ras([],mid+L)
def _maple(r):
    c=np.array([.5,.36]); an=np.radians(np.array([-42,-4,42,90,138,184,222])+r.normal(0,4,7)); R=np.array([.24,.41,.52,.60,.52,.41,.24])*(1+r.normal(0,.05,7)); P=[]; V=[]
    for k,(a,l) in enumerate(zip(an,R)):
        d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); t=np.linspace(.36,1,18); w=.105*l/.55*np.sin(np.pi*np.minimum((1.03-t)/.80,1))**.9*(1+.14*((t*11)%1)); P+=[c+d*l*q-n*x for q,x in zip(t,w)]+[c+d*l*q+n*x for q,x in zip(t[::-1],w[::-1])]; V.append(([c,c+d*l*.93],.009,255)); V+=[([c+d*l*q,c+d*l*(q+.16)+n*e*.045],.005,140) for q in (.4,.55,.7) for e in (-1,1)]
        if k<6: m=(a+an[k+1])/2; P.append(c+min(l,R[k+1])*r.uniform(.30,.38)*np.array([np.cos(m),np.sin(m)]))
    P.append(c-[0,.05]); return _ras([(P,255)],[([c,(.5+r.normal(0,.03),.2),(.5+r.normal(0,.05),.03)],.011,255)]),_ras([],V)
def _spray(r,kind):
    """dead twig of cedar (curved needles) or cypress (flat scales)"""
    S=[]; ax=[(.5+.05*np.sin(2.2*q+r.uniform(0,1)),q) for q in np.linspace(.02,.96,26)]; S.append((ax,.020,255))
    if kind=='sugi':
        for i in range(3,26):
            x,y=ax[i]
            for e in (-1,1): l=.105*(1-.5*(i/26)**3)*r.uniform(.8,1.15); S.append(([(x,y),(x+e*l*.55,y+l*.35),(x+e*l*.72,y+l*.95)],.012,int(r.uniform(190,255))))
    else:
        for i in range(4,26,2):
            x,y=ax[i]; e=1 if i%4 else -1; l=.30*(1-.65*i/26); S.append(([(x,y),(x+e*l*.5,y+l*.42),(x+e*l*.8,y+l*.85)],.022,230)); S+=[([(x+e*l*q,y+l*.85*q),(x+e*l*q+e*f*l*.24,y+l*.85*q+.24*l)],.017,220) for q in (.35,.6,.8) for f in (-.2,1.)]
    a=_ras([],S); return a,a*.5
def library(seed=5):
    r=np.random.default_rng(seed); return {**{k:[_leaf(r,k) for _ in range(5)] for k in ('kusu','kashi','shii','nara','take')},'momiji':[_maple(r) for _ in range(6)],'sugi':[_spray(r,'sugi') for _ in range(4)],'hinoki':[_spray(r,'hinoki') for _ in range(3)]}
PAL=dict(kusu=H('#8a4d2e','#a5643a','#7a3f28','#6b4a30','#b57a44','#96583a','#5f4128','#7b6a38'),kashi=H('#7d5e40','#8f7454','#6a4d34','#9c8766','#5b4430','#a48a62','#75593c'),kashi_back=H('#98866a','#a69474','#87755a'),shii=H('#8b6a45','#a27a4c','#6f5234','#b08a5a','#5e4630'),nara=H('#8a5a32','#9f6c3a','#74482a','#6a4628','#b07f48'),take=H('#b5a06c','#c4b07c','#a08a58','#cdbb8c'),momiji=H('#a8241b','#c03a1c','#8c1c1a','#cf5a20','#b0301e','#d88a2c','#7a2a1c'),sugi=H('#7a4a2a','#8b5832','#643a22','#96683c'),hinoki=H('#6d5130','#80623a','#5a4328'),green=H('#4d6a2c','#5d7a34','#3f5a28'))
SIZE=dict(kusu=.088,kashi=.100,shii=.085,nara=.125,take=.125,momiji=.060,sugi=.115,hinoki=.10)
def strew(t,h,col,mix_,count,lib,cover=None,bright=1.,curl=1.,decay=.3,thick=.35,r=None):
    """lay leaves one on another. mix_ = {kind or 'kind:palette': share}. Returns height, colour, 1 where a leaf lies, gloss per leaf"""
    r=r or t.rng; keys=list(mix_); sh=np.array([mix_[k] for k in keys],float); sh/=sh.sum(); M=np.zeros_like(h); G=np.zeros_like(h); R=t.R
    blot=t.noise(.014,.0018,.8)
    for _ in range(count):
        k=keys[r.choice(len(keys),p=sh)]; kind,pal=(k.split(':')+[k])[:2]; pal=PAL[pal if ':' in k else kind]; al,ve=lib[kind][r.integers(len(lib[kind]))]; size=SIZE[kind]*r.uniform(.72,1.18); x,y=r.uniform(0,t.w),r.uniform(0,t.h); cx,cy=int(x/t.px),int((1-y/t.h)*R)%R
        if cover is not None and r.random()>cover[cy,cx%R]: continue
        n=int(size/t.px*.62)+2; g=np.arange(-n,n+1)*t.px/size; X,Y=np.meshgrid(g,-g); a=r.uniform(0,2*np.pi); ca,sa=np.cos(a),np.sin(a); fore=r.uniform(.72,1.); wi=r.uniform(.72,1.) if kind not in('sugi','hinoki','momiji') else 1.; u=(X*ca+Y*sa)/wi; v=(-X*sa+Y*ca)/fore
        u=u+r.normal(0,.10)*(v*v-.1)          # bent along its length
        co=[(.5-v)*Q-.5,(u+.5)*Q-.5]; sc=Q*t.px/size; m=nd.map_coordinates(al if sc<1.2 else nd.gaussian_filter(al,sc*.4),co,order=1,cval=0).astype(f4); vn=nd.map_coordinates(ve,co,order=1,cval=0).astype(f4); I=np.ix_((cy+np.arange(-n,n+1))%R,(cx+np.arange(-n,n+1))%R); bl=blot[I]
        if kind in('kusu','kashi','shii','nara') and r.random()<decay: m=m*(1-smooth(1.7,1.85,bl*.8+1.5*np.hypot(u,v)+r.uniform(-.5,.55)))      # eaten or broken
        on=m>.5
        if on.sum()<12: continue
        hh=h[I]; flat=kind in('sugi','hinoki','take'); c=size*1000*curl*(.25 if flat else 1.); z=c*(.9*r.normal(0,.16)*(u*u)*4*wi*wi+r.normal(.03,.07)*(v*v)*4+r.normal(0,.10)*u+r.normal(0,.10)*v+r.normal(0,.05)*np.sin(v*9+r.uniform(0,6))*u*2); z=z-z[on].min()*.55; z=z+.30*hh+.70*np.quantile(hh[on],.55)+thick-(.45*vn if not flat else -.8*m); up=on&(z>hh-.6); z=np.maximum(z,hh+.12)
        base=pal[r.integers(len(pal))]*bright*np.clip(r.normal(1,.16),.55,1.5); back=r.random()<.3; tone=1+.10*bl+.16*r.normal()*u*2+(.30 if back else -.22)*vn*(not flat); cc=base*tone[...,None]; e=smooth(.25,.55,np.hypot(u*1.2,v)); cc=mix(cc,A(.040,.024,.014)*1.,e*r.uniform(0,.55)); sp=smooth(1.1,1.7,bl*r.choice([-1,1])); cc=mix(cc,A(.030,.019,.012),sp*r.uniform(0,.7)); w=(m*up)[...,None]; col[I]=col[I]*(1-w)+np.maximum(cc,.006)*w; h[I]=np.where(up,z,hh); M[I]=np.where(up,1,M[I]); gl=r.random()*(0 if back else 1); G[I]=np.where(up,gl,G[I])
    return h,col,M,G
def earth(t,dark=A(.052,.035,.022),pale=A(.100,.070,.045)):
    b=t.noise(.35,.03,.8); f=t.noise(.02,.0015,.35); g=t.noise(.004,.001,.2); return 2.2*b+1.5*f+.35*g,rgb(mix(dark,pale,smooth(-1.4,1.5,.6*b+.5*f)),1+.10*g),f,g
@layer('soil',1.3,1.3,2048,porous=.9,moss=.5,dirt=.0,micro=.3,macro=1.,vary=.5)
def soil(t):
    b=t.noise(.45,.05,.9); f=t.noise(.03,.0015,.35); g=t.noise(.0042,.001,.2); hard=smooth(-1.1,1.2,t.crumb(.30)); c=mix(A(.096,.066,.043),A(.158,.113,.076),smooth(-1.6,1.7,.25*b+.55*f+.35*t.crumb(.14)+.4*(hard-.5))); c=rgb(c,1+.09*g); h=3.*b+(1.25-.75*hard)*f+(.34-.2*hard)*g
    s,pc,i,mid=stones(t,[(.011,.20),(.007,.30),(.018,.06)],H('#8a7d6c','#6f665a','#a0917b','#5c554c','#7e6a55','#948b80'),flat=.75); k=s>-900; top=np.where(k,s*.42+h-1.0,-1e3); m=smooth(-.10,.45,top-h); c=mix(c,pc*.80,m*.92); h=np.maximum(h,np.where(k,top,h)); crumb,_=t.spots(3800,.0012,.0042,1.4); h=h+1.0*crumb*(1-m); nd_=t.lines(240,.022,.0008,.05,.004); h=h+.5*nd_; c=mix(c,A(.145,.085,.045),nd_*.8); tw=t.lines(14,.10,.0022,.10,.008,branch=.03); h=h+1.6*tw; c=mix(c,A(.115,.085,.060),np.clip(tw*1.2,0,1)*.9); lo=np.clip(t.low(h,.006)/1.6,0,1); c=mix(c,A(.040,.027,.018),lo*.55); return dict(col=c,h=h,rough=np.clip(.90-.06*hard-.16*m+.03*g,.55,.97))
@layer('litter',2.4,2.4,4096,porous=.55,moss=.35,dirt=.0,micro=.1,macro=1.,vary=.6)
def litter(t):
    lib=library(); K=t.w*t.h/1.82; h,c,f,g=earth(t,A(.034,.023,.015),A(.066,.045,.029)); old=dict(kusu=3,kashi=3,shii=3,nara=1,sugi=1.2,hinoki=.5); h,c,m,gl=strew(t,h,c,old,int(2600*K),lib,None,.36,.55,.55); tw=t.lines(int(60*K),.16,.0028,.10,.010,branch=.05); z=t.blur(h,.02)+5.5*np.clip(tw*1.3,0,1); on=(tw>.3)&(z>h-2); c=np.where(on[...,None],rgb(A(.120,.090,.066),.7+.6*tw+.08*f),c); h=np.where(on,np.maximum(z,h),h)
    h,c,m2,g2=strew(t,h,c,dict(kusu=3,kashi=3,shii=3,nara=1.2,take=.5,sugi=1.3,hinoki=.6,**{'kashi:kashi_back':1.}),int(1700*K),lib,None,.66,.85,.35); pat=.45+.55*smooth(-1.,1.2,t.noise(.6,.1)); h,c,m3,g3=strew(t,h,c,dict(kusu=3.4,kashi=2.4,shii=2.6,nara=1.,take=.6,momiji=.45,sugi=1.,**{'kashi:kashi_back':1.,'kusu:green':.2}),int(1350*K),lib,pat,.98,1.15,.2); m=np.maximum(np.maximum(m,m2),m3); gg=np.where(m3>0,g3,np.where(m2>0,g2*.6,gl*.3)); lo=np.clip(t.low(h,.010)/7,0,1); c=c*(1-.45*lo)[...,None]; return dict(even=.75,col=c,h=h,rough=np.clip(.84-.30*gg*m+.03*f+.08*lo,.38,.97))
@layer('moss',1.3,1.3,2048,porous=.7,moss=.0,dirt=.0,micro=.3,macro=1.,vary=.8)
def moss(t):
    wob=(.006*t.noise(.03,.003,.6),.006*t.noise(.03,.003,.6)); h=np.zeros((t.R,t.R),f4); num=h.copy()
    for s,top in ((.075,20.),(.045,15.),(.026,9.)):
        F1,F2,I,n,Lo=t.cells(s,.5,1.,wob,local=True); r=s*.66*t.per(I,n,.6,1.15); d=F1/r; z=top*np.sqrt(np.clip(1-d*d,0,1))*t.per(I,n,.45,1.1); m=z>h; num=np.where(m,t.per(I,n),num); h=np.where(m,z,h)
    big=t.noise(.35,.05,.9); h=t.blur(h,.0016)+4.*big; gap=np.clip(t.low(h,.018)/6.5,0,1); F1,F2,I,n=t.cells(.0021,.5); sh=np.clip(1-F1/.0015,0,1)*t.per(I,n,.5,1.3); f=t.noise(.010,.0012,.35); hh=h+1.10*sh+.7*f; lo=np.clip(t.low(hh,.012)/5,0,1); hi=np.clip(-(t.blur(hh,.012)-hh)/4,0,1)
    dk,md,lt=A(.024,.033,.0085),A(.062,.083,.018),A(.135,.160,.036); k=np.clip(.45+.55*hi-.45*lo-.55*gap+.14*f+.35*(sh-.3),0,1.3); c=mix(dk,md,np.clip(k*2,0,1)); c=mix(c,lt,np.clip(k*2-1,0,1)); c=mix(c,c*A(1.28,1.02,.75),smooth(.45,.95,t.blur(num,.006))); c=mix(c,rgb(A(.110,.085,.040),.6+.8*sh),smooth(1.,2.,t.noise(.12,.004,.5))*.60); nd_=t.lines(110,.02,.0009,.05,.004); c=mix(c,A(.19,.11,.055),nd_*.85); return dict(col=rgb(c,1+.05*big),h=hh+.9*nd_,rough=np.clip(.93-.06*sh,.7,.97))
