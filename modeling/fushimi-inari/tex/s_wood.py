"""Bare wood, cypress bark roofing, living bark, bamboo. v = along the grain / the trunk / up the roof."""
from tx import *
from s_stone import lichen
def rings(t,pitch=.0045,wave=2.2,knots=0,stretch=9.,sharp=3.):
    """year rings on a cut plank. Returns late wood 0..1, a number per ring, knot core 0..1, fine fibre, rays"""
    N=max(int(round(t.w/pitch)),1); ph=N*t.X/t.w+wave*t.noise(.22,.03,1.4,1,stretch)+.14*t.noise(.03,.004,.6,1,12); core=np.zeros((t.R,t.R),f4); halo=core.copy()
    for _ in range(knots):
        x,y,r=t.rng.uniform(0,t.w),t.rng.uniform(0,t.h),t.rng.uniform(.006,.015); dx=(t.X-x+t.w/2)%t.w-t.w/2; dy=(t.Y-y+t.h/2)%t.h-t.h/2; d=np.hypot(dx,dy*.72)/r; ph=ph+np.exp(-(np.hypot(dx,dy*.38)/(r*2.6))**2)*t.rng.uniform(5,9)*r/.010; an=np.arctan2(dy,dx); d=d+.07*np.sin(an*3+1)+.04*np.sin(an*5); core=np.maximum(core,smooth(1.06,.96,d)*(.55+.30*smooth(.80,1.,d)+.25*np.cos(d*16+.8*np.sin(an*2))*(d<.95)+.5*np.exp(-(np.abs(np.sin(an*1.5+.4))*d/.045)**2)*(d<.8))); halo=np.maximum(halo,np.exp(-(d/1.9)**2))
    f=ph-np.floor(ph); late=np.where(f<.86,(f/.86)**sharp,1-smooth(.86,1.,f)); num=t.rng.uniform(-1,1,4096).astype(f4)[np.floor(ph).astype(int)%N]; fib=t.noise(.0026,.0005,.2,1,40); ray=smooth(1.3,2.4,t.noise(.0016,.0005,0,1,14)); return late.astype(f4),num,np.maximum(core,0),halo,fib,ray
def checks(t,n,length,width,gate=None):
    """drying cracks: long single dark lines along the grain that taper, break off and go on, with short ones beside them"""
    l=t.lines(n,length,width,.010,.01,np.pi/2,.012,up=2 if t.R<3000 else 1,taper=True); l=t.warp(l,.0008*t.noise(.03,.004,.7,1,3),0*l); l=l*smooth(-1.3,-.3,t.noise(.10,.01,.6,1,7)); s=smooth(2.15,2.75,t.noise(.0026,.0007,.5,1,75)+.55*(t.noise(.22,.03,.8,1,2) if gate is None else gate)); return np.clip(np.maximum(np.clip(l*1.5,0,1),s),0,1)
@layer('wood_hinoki',1.2,1.2,2048,porous=.8,moss=.2,dirt=.35,micro=.05,macro=.6,vary=.8,note='v = grain')
def wood_hinoki(t):
    l,n,k,hl,f,ry=rings(t,.0040,2.4,0); c=mix(A(.665,.480,.290),A(.560,.345,.170),l*.62); c=rgb(c,1+.030*n+.022*f+.035*t.noise(.5,.05,.9,1,3)); pink=smooth(0,1.8,t.noise(.16,.04,1.,1,6)); c=mix(c,A(.56,.33,.19),pink*.35); c=mix(c,c*A(.84,.74,.62),ry*.4); c=mix(c,A(.33,.165,.075),np.clip(.85*k+.35*hl,0,.9)); return dict(col=c,h=.05*l+.016*f+.03*t.noise(.12,.02,1,1,3)-.02*ry,rough=np.clip(.58-.08*l+.03*f+.04*t.noise(.1,.01,.5,1,3)-.10*k,.32,.85))
@layer('wood_old',1.2,1.2,2048,porous=.9,moss=.8,dirt=.5,micro=.15,macro=1.,vary=1.,note='v = grain')
def wood_old(t):
    l,n,k,hl,f,ry=rings(t,.0046,2.6,1,9,2.); line=checks(t,26,.35,.0013,.5*t.noise(.25,.03,.8,1,3)); cr2=smooth(1.5,2.4,t.noise(.0022,.0006,.3,1,45)+.4*t.noise(.10,.01,.6,1,3)); c=mix(A(.175,.158,.132),A(.285,.268,.235),smooth(-1.4,1.4,.55*n+.6*f+.5*t.noise(.10,.01,.5,1,6))); c=mix(c,A(.145,.118,.088),l*.50); br=smooth(-.3,2.,t.crumb(.35,4.)); c=mix(c,A(.190,.130,.082),br*.5); gr=smooth(.5,2.4,t.crumb(.28,2.5)); c=mix(c,A(.115,.124,.074),gr*.45); c=mix(c,A(.055,.042,.032),np.clip(line+.6*cr2+.7*k,0,1)); return dict(col=c,h=.30*l+.05*f-1.3*line-.14*cr2+.25*t.noise(.15,.02,1,1,3)+.2*k,rough=np.clip(.88-.05*l+.03*f,.6,.97))
@layer('wood_dark',1.2,1.2,2048,porous=.6,moss=.3,dirt=.4,micro=.06,macro=.7,vary=.7,note='v = grain')
def wood_dark(t):
    l,n,k,hl,f,ry=rings(t,.0044,2.4,0); c=mix(A(.108,.066,.040),A(.060,.036,.022),l*.7); c=rgb(c,1+.08*n+.05*f+.08*t.noise(.35,.04,.8,1,3)); fade=smooth(-.4,2.2,t.crumb(.30,6.)); c=mix(c,A(.165,.125,.090),fade*.42); cr=checks(t,10,.35,.0009,.5*t.noise(.25,.03,.8,1,3)-.35); c=mix(c,A(.034,.024,.018),np.clip(cr+.5*k,0,1)); return dict(col=c,h=.13*l+.03*f-.5*cr+.08*t.noise(.14,.02,1,1,3),rough=np.clip(.50+.16*fade-.07*l+.04*t.noise(.1,.006,.5,1,2),.28,.9))
@layer('wood_floor',1.2,1.2,2048,porous=.5,moss=.0,dirt=.0,micro=.04,macro=.8,vary=1.,note='v = grain, one board: joints are geometry')
def wood_floor(t):
    l,n,k,hl,f,ry=rings(t,.0050,2.8,1); pol=smooth(-1,1.2,t.noise(.4,.06,.9,1,2)); c=mix(A(.265,.165,.092),A(.165,.090,.046),l*.62); c=rgb(c,1+.06*n+.04*f+.05*t.noise(.4,.05)); c=mix(c,c*A(.72,.66,.58),smooth(-.6,2.6,t.crumb(.22,5.))*.35); scr=t.lines(60,.05,.0004,.05,.01,np.pi/2,.5); c=mix(c,A(.10,.05,.027),.7*k); return dict(col=c,h=.10*l+.02*f-.03*scr,rough=np.clip(.46-.16*pol+.05*l+.03*t.noise(.05,.003,.4)+.1*scr,.2,.8))
# ---------------------------------------------------------------- cypress bark roof
def fibre(t,s=.0016): return t.noise(s*1.6,s*.35,.15,1,26)
@layer('hiwada',1.3,1.3,2048,porous=.9,moss=.9,dirt=.0,micro=.2,macro=1.,vary=.4,note='v = up the slope, courses 12 mm')
def hiwada(t):
    N=int(round(t.h/.012)); r=t.rng; hs=.012*(1+.10*r.normal(0,1,N)); rag=.0008*t.noise(.010,.0012,.45)+.0015*t.noise(.10,.01,.7); i,y,hh=t.bands(hs,0.,rag); x=t.X/t.w; cnt=r.integers(12,20,N); off=r.random(N); u=(x+off[i])%1*cnt[i]; u=u+.18*np.sin(2*np.pi*(u+r.random(N)[i])); q=np.floor(u).astype(int)%cnt[i]; idn=(i*31+q)%4096; fu=u-np.floor(u); gap=np.exp(-(np.minimum(fu,1-fu)*t.w/cnt[i]/.0005)**2); tone=r.uniform(-1,1,4096).astype(f4)[idn]; lift=r.uniform(.6,1.35,4096).astype(f4)[idn]; fb=fibre(t,.0013); s=(y/hh).astype(f4)
    edge=smooth(0,.0010,y); h=1.55*lift*(1-s)*edge+.10*fb-.5*gap; old=smooth(-1.2,1.3,t.noise(.22,.012,.6)+.35*tone); c=mix(A(.086,.057,.039),A(.158,.124,.095),smooth(.15,1.,1-s)*(.45+.55*old)); c=rgb(c,(1+.14*tone)*(1+.10*fb)); c=mix(c,A(.205,.190,.160),.45*smooth(-.1,2.1,t.crumb(.30,1.,2.))*(1-s)); c=mix(c,A(.036,.026,.019),np.clip(.75*(1-edge)+.55*smooth(.80,1,s)+.55*gap,0,1))
    mf=t.crumb(.16,1.,2.2)+.45*t.noise(.9,.2)+.5*(1-s)-.3; mo=smooth(1.25,2.9,mf); tuft=t.noise(.004,.0012,.2); c=mix(c,rgb(mix(A(.060,.066,.024),A(.118,.118,.045),smooth(-1,1.5,tuft)),1),mo*.85); return dict(even=.6,reach=.12,col=c,h=h+mo*(1.1+.45*tuft),rough=np.clip(.90+.03*fb-.05*old+.05*mo,.7,.97))
@layer('hiwada_cut',1.8,.6,4096,porous=.85,moss=.5,dirt=.3,micro=.1,macro=.8,vary=.4,note='v = up through the thickness (60 cm), layers run along u')
def hiwada_cut(t):
    r=t.rng; hs=[]; lay=[]
    while sum(hs)<.6: hs.append(r.uniform(.0011,.0030)); lay.append(0)
    N=len(hs); mid=np.cumsum(hs); dark=np.zeros(N)
    for z,w in ((.135,.010),(.33,.008),(.47,.014)): dark[(mid>z)&(mid<z+w)]=1
    wob=.0022*t.noise(.30,.03,1.,3,1)+.0005*t.noise(.03,.003,.6,2.5,1); i,y,hh=t.bands(hs,0.,wob); cnt=r.integers(5,13,N); u=((t.X/t.w+r.random(N)[i])%1)*cnt[i]; u=u+.2*np.sin(2*np.pi*(u+r.random(N)[i])); q=np.floor(u).astype(int)%cnt[i]; fu=u-np.floor(u); idn=(i*17+q)%8192; tone=r.uniform(-1,1,8192).astype(f4)[idn]; out=r.normal(0,1,8192).astype(f4)[idn]; e=np.minimum(y,hh-y); gp=np.exp(-(e/.00016)**2); but=np.exp(-(np.minimum(fu,1-fu)*t.w/cnt[i]/.0006)**2)
    g=t.noise(.0022,.0003,.25,9,1); cut=t.noise(.05,.004,.7,1,2.5); c=mix(A(.118,.066,.038),A(.232,.148,.090),smooth(-1.1,1.1,.75*tone+.35*g)); c=rgb(c,1+.08*g+.05*cut); c=mix(c,A(.215,.190,.158),.42*smooth(-.8,1.9,t.crumb(.22,1.,2.))); c=mix(c,A(.046,.032,.024),dark[i].astype(f4)*.72); run=smooth(.4,2.4,t.crumb(.04,7.)); c=mix(c,A(.070,.055,.042),run*.45); c=mix(c,A(.034,.023,.017),np.clip(.80*gp+.5*but,0,1)); return dict(col=c,h=.16*out-.34*gp+.05*g-.25*but+.10*cut-.25*dark[i].astype(f4),rough=np.clip(.84+.05*g+.06*gp-.05*tone,.6,.97))
# ---------------------------------------------------------------- living bark
def strips(t,size,asp,amp,groove,wob=.010,wave=.20):
    """long plates of bark. Returns height mm, groove 0..1, number per plate"""
    w=(wob*t.noise(wave,.02,.9,1,3)+.0016*t.noise(.02,.002,.5,1,3),.03*t.noise(wave,.03)); F1,F2,I,n,Lo=t.cells(size,.48,asp,w,local=True); d=F2-F1; gr=np.exp(-d/groove); return amp*(1-gr)*t.per(I,n,.6,1.3)+Lo[...,0]*1000*t.per(I,n,-.14,.14),gr,t.per(I,n,-1,1),n
@layer('bark_sugi',1.2,1.8,2048,porous=.9,moss=1.,dirt=.2,micro=.3,macro=1.,vary=1.,note='v = up the trunk')
def bark_sugi(t):
    a,ga,ia,_=strips(t,.030,11,3.2,.0032); b,gb,ib,_=strips(t,.009,16,1.0,.0012,.006); f=t.noise(.0030,.0006,.2,1,26); g2=t.noise(.25,.02,.7,1,2); h=a+b+.22*f; tip=smooth(-.8,1.2,.5*ia+.5*ib+.4*g2); c=mix(A(.100,.060,.040),A(.215,.155,.112),tip); c=rgb(c,1+.10*f); c=mix(c,A(.245,.225,.195),.40*smooth(.3,1.8,t.noise(.2,.008,.5,1,2.5))); lo=np.clip(.85*ga+.5*gb,0,1); c=mix(c,A(.036,.022,.016),lo); gr=smooth(.7,2.2,t.noise(.4,.008,.5,1,1.5)); return dict(col=mix(c,A(.095,.108,.050),gr*.35),h=h,rough=np.clip(.90+.03*f,.75,.97))
@layer('bark_hinoki',1.2,1.8,2048,porous=.9,moss=.8,dirt=.2,micro=.3,macro=1.,vary=1.,note='v = up the trunk')
def bark_hinoki(t):
    a,ga,ia,_=strips(t,.055,8,4.2,.0040,.016); b,gb,ib,_=strips(t,.013,14,.9,.0011,.007); f=t.noise(.0035,.0007,.2,1,30); h=a+b+.20*f; tip=smooth(-.9,1.1,.6*ia+.4*ib+.4*t.noise(.2,.02,.7,1,2)); c=mix(A(.140,.072,.046),A(.235,.185,.145),tip); c=rgb(c,1+.09*f); c=mix(c,A(.28,.26,.23),.35*smooth(.4,1.8,t.noise(.25,.008,.5,1,2.5))); c=mix(c,A(.042,.024,.017),np.clip(.9*ga+.45*gb,0,1)); return dict(col=c,h=h,rough=np.clip(.89+.03*f,.7,.97))
@layer('bark_kusu',1.3,1.3,2048,porous=.85,moss=1.,dirt=.2,micro=.3,macro=1.,vary=1.,note='v = up the trunk: short deep furrows')
def bark_kusu(t):
    a,ga,ia,_=strips(t,.021,5.0,6.0,.0036,.005,.12); b,gb,ib,_=strips(t,.011,1.7,1.0,.0010,.003,.06); f=t.noise(.006,.001,.4,1,3); h=a*(1-.2*gb)+b+.35*f; c=mix(A(.125,.098,.074),A(.235,.200,.160),smooth(-1,1.1,.6*ia+.4*ib+.3*f)); c=mix(c,A(.16,.15,.125),.5*smooth(0,1.6,t.noise(.3,.02,.7))); c=mix(c,A(.040,.030,.022),np.clip(.95*ga+.35*gb,0,1)); cov,rim,v=lichen(t,420,.002,.024,smooth(-.3,.9,t.noise(.35,.05))); c=mix(c,A(.33,.35,.28),.5*cov*(1-ga)); return dict(col=c,h=h+.2*cov,rough=np.clip(.91+.03*f,.75,.97))
@layer('bark_shii',1.3,1.3,2048,porous=.8,moss=1.,dirt=.25,micro=.2,macro=1.,vary=1.,note='v = up the trunk: grey, shallow cracks')
def bark_shii(t):
    n=t.noise(.030,.0018,.6,1,7); cr=t.level(n); w=.0016*smooth(-.6,1.2,t.noise(.2,.03,.7,1,2))+.0002; g=np.exp(-(cr/w)**2); f=t.noise(.010,.0015,.45); dots,_=t.spots(900,.0008,.0022,1.4); h=.8*t.noise(.08,.01,.9,1,2)-2.2*g+.28*f+.45*dots; c=mix(A(.150,.135,.112),A(.255,.240,.205),smooth(-1.2,1.3,t.noise(.18,.006,.5,1,1.6))); c=rgb(c,1+.05*f); c=mix(c,A(.050,.040,.030),g*.85); cov,rim,v=lichen(t,420,.003,.050,smooth(-.3,.9,t.noise(.35,.05))); c=mix(c,mix(A(.34,.355,.30),A(.25,.285,.20),(v>.6).astype(f4)),np.clip(.55*cov+.25*rim,0,1)); return dict(col=c,h=h+.15*cov,rough=np.clip(.86+.03*f,.7,.97))
@layer('bark_momiji',1.3,1.3,2048,porous=.75,moss=.9,dirt=.25,micro=.15,macro=1.,vary=1.,note='v = up the trunk: smooth, pale streaks')
def bark_momiji(t):
    st=t.noise(.010,.0012,.4,1,9); big=t.noise(.20,.02,.8,1,2.5); f=t.noise(.006,.001,.3); cr=np.exp(-(t.level(t.noise(.02,.0015,.5,1,10))/.0006)**2)*smooth(.5,1.4,t.noise(.15,.02,.7,1,3)); c=mix(A(.135,.120,.088),A(.220,.210,.165),smooth(-1.3,1.3,.6*big+.55*st)); c=mix(c,A(.120,.135,.070),.45*smooth(0,1.7,t.noise(.3,.02,.6))); c=mix(c,A(.30,.295,.245),.5*smooth(1.,2.,st)); c=mix(c,A(.055,.045,.032),cr*.7); cov,rim,v=lichen(t,420,.0025,.045,smooth(-.2,1.,t.noise(.35,.05))); c=mix(c,A(.36,.385,.315),np.clip(.55*cov+.3*rim,0,1)); return dict(col=c,h=.7*big+.12*st+.08*f-.7*cr+.15*cov,rough=np.clip(.80+.04*f+.05*cov,.6,.96))
@layer('bamboo',.8,1.6,2048,coat=.15,coat_rough=.25,porous=.1,moss=.35,dirt=.5,micro=.0,macro=1.,vary=1.6,note='v = up the stalk, rings are geometry')
def bamboo(t):
    f=t.noise(.0022,.0006,.2,1,60); big=t.noise(.25,.03,.9,1,3); wax=smooth(-.5,2.,t.crumb(.14,3.)); c=mix(A(.082,.118,.034),A(.145,.168,.052),smooth(-1.4,1.4,big+.3*f)); c=rgb(c,1+.035*f); c=mix(c,A(.235,.280,.195),wax*.38); mil=smooth(1.3,2.8,t.crumb(.05,2.)+.5*t.noise(.3,.05)); c=mix(c,A(.052,.056,.034),mil*.50); scr=t.lines(50,.05,.0004,.08,.01,None); c=mix(c,A(.34,.33,.18),scr*.4); return dict(col=c,h=.018*f+.10*t.noise(.1,.02,1,1,3)-.02*scr,rough=np.clip(.34+.18*wax+.20*mil+.03*f,.2,.85))
