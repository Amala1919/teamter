"""Vermilion and black paint on wood. v = along the grain."""
from tx import *
from s_wood import rings,checks
def bristles(t,w=.055,l=.55,size=.0032):
    """marks of a flat brush along v: strokes w wide and l long, each with its own bristles, a fine ridge where two strokes meet. Returns ridges (sd 1), lap edges 0..1, a number per stroke"""
    b=t.noise(size,.0007,.25,1,55); wa=(.010*t.noise(.2,.04,1,1,2),.06*t.noise(.15,.02)); F1,F2,I,n,Lo=t.cells(w,.42,l/w,wa,local=True); b=t.warp(b,t.per(I,n,-.5,.5)*t.w+Lo[...,1]*t.per(I,n,-.03,.03),t.per(I,n,-.5,.5)*t.h); press=t.per(I,n,.5,1.4); lap=np.exp(-((F2-F1)/.0022)**2); return b*press,lap*t.per(I,n,.2,1),t.per(I,n,-1,1)
def under(t):
    """planed wood below the paint (mm): long waves, a soft trace of the grain"""
    g=t.noise(.011,.0016,.35,1,40); return .16*t.noise(.35,.06,1.3,1,3)+.018*t.noise(.03,.006,.6,1,3)+.012*g,g
def split(t,size,ay=24,small=.0011): return t.level(t.noise(size,small,.35,1,ay))      # distance to long closed cracks along the grain
def chips(t,lim,near,size=.022,ay=4.,patch=None):
    """where paint has come off: field > 0 inside, grows outwards. near = distance to cracks (m)"""
    return t.noise(size,.0011,.45,1,ay)+1.1*np.exp(-near/.0016)+(.75*t.noise(.35,.05,.8,1,1.6) if patch is None else patch)-lim
PRIMER=A(.60,.40,.29)
def grey_wood(t):
    """bare wood that has seen some weather: grey over yellow"""
    g=t.noise(.0035,.0005,.35,1,45); return rgb(mix(A(.165,.117,.073),A(.355,.265,.172),smooth(-1.3,1.3,g+.5*t.noise(.05,.01,.5,1,6))),1+.06*t.noise(.002,.0006,0,1,10)),.055*g
def worn(t,k=0.): return smooth(1.25,2.5,t.noise(.0085,.0009,.45,1,30)+.75*t.noise(.20,.03,.8,1,3)+k)      # streaks where the last coat is rubbed thin and the yellow one below shows
YELLOW=A(.700,.235,.030)
@layer('shu_new',1.2,2.4,4096,coat=.45,coat_rough=.09,porous=.05,moss=.15,dirt=.25,micro=.0,macro=.35,vary=.5,note='v = along the post')
def shu_new(t):
    u,g=under(t); b,lap,st=bristles(t); peel=t.band(.0042,.38); peel2=t.band(.010,.4); thick=t.noise(.16,.02,.9,1,2.5); k=.75+.35*smooth(-1,1.3,t.noise(.3,.05,.9))      # some parts smoother than others
    nib,_=t.spots(260,.0003,.0008,1.5); sag=smooth(1.9,2.6,t.noise(.03,.004,.9,1,5)); ys=worn(t,-.55); h=u+(.036*peel+.068*peel2)*k+.0085*b+.02*lap+.07*nib+.05*sag
    c=mix(A(.600,.062,.0085),A(.668,.090,.0150),smooth(-1.6,1.6,.60*thick+.14*b+.45*st)); c=mix(c,A(.52,.045,.008),.22*smooth(.2,1.8,-.5*b-.4*peel2+.4*g)); c=mix(c,YELLOW*A(.97,.70,.75),ys*.34); c=rgb(c,1+.022*t.noise(.9,.15)+.010*b)
    film=smooth(.1,1.9,t.noise(.22,.015,.7,1,3)); ro=.25+.035*t.noise(.10,.006,.5,1,3)+.016*b+.11*film*smooth(-.5,1,t.noise(.02,.002,.4))+.05*nib+.06*ys; return dict(col=c,h=h,rough=np.clip(ro,.16,.5))
@layer('shu_mid',1.2,2.4,4096,coat=.0,coat_rough=.25,porous=.25,moss=.35,dirt=.45,micro=.05,macro=.6,vary=.8,note='v = along the post')
def shu_mid(t):
    u,g=under(t); b,lap,st=bristles(t); peel=t.band(.0045,.4); old=t.noise(.28,.02,.7,1,3.5); cr=checks(t,20,.55,.0007,old-.35); f=chips(t,3.9,np.where(cr>.3,0,1).astype(f4),.016,7.); off=smooth(0,.10,f); ring=smooth(-.30,-.20,f)*(1-off); gw,gh=grey_wood(t); ys=worn(t); l,n_,kn,hl,fi,ry=rings(t,.0125,2.6,0,7.,1.6); flame=smooth(1.28,1.72,l*1.15+.30*t.noise(.05,.0015,.35,1,9)+.60*np.clip(t.noise(.34,.05,.9,1,2.2)-.6,-2,1))
    bloom=smooth(-.7,2.5,.75*old+.55*t.noise(.05,.0015,.45,1,9)+.2*b); rub=smooth(.3,1.7,t.noise(.20,.02,.7,1,5)); c=mix(A(.540,.076,.0150),A(.612,.136,.046),bloom*.80); c=mix(c,YELLOW,ys*.62); c=rgb(c,1+.030*t.noise(.6,.10)+.014*b+.025*st); c=mix(c,A(.430,.050,.012),.38*smooth(.3,2,-b-.4*peel+.3*g)); run=smooth(1.,2.5,t.noise(.030,.003,.55,1,18)); c=mix(c,rgb(c*A(1,.86,.8),.66),run*.62); sp,_=t.spots(700,.0004,.0013,1.5); c=mix(c,A(.10,.045,.022),sp*.6); c=mix(c,rgb(A(.150,.088,.050),1+.15*fi),flame*.70); c=mix(c,PRIMER,ring*.6); c=mix(c,gw,off); c=mix(c,A(.060,.027,.015),cr*.88)
    lift=.06*np.exp(-np.maximum(-f,0)/.20)*(1-off); h=u+(.022*peel+.009*b+.016*lap-.02*ys)*(1-off)+lift-.38*cr-.16*off+gh*off-.05*ring-.07*flame; ro=.385+.16*flame+.13*bloom-.07*rub+.03*t.noise(.03,.002,.4,1,3)+.018*b+.08*ys; return dict(col=c,h=h,rough=np.clip(mix(ro,.85+.05*gh,np.maximum(off,ring*.7))+.3*cr,.24,.95))
@layer('shu_old',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.55,moss=.6,dirt=.7,micro=.10,macro=1.,vary=1.,note='v = along the post')
def shu_old(t):
    u,g=under(t); b,lap,st=bristles(t); old=t.noise(.30,.02,.7,1,3); cr=checks(t,26,.5,.0009,old-.1); zone=smooth(.05,.9,t.noise(.55,.20,1.,1,2.5)); spl=checks(t,260,.26,.0032,zone*2-1.1)*zone; cr2=split(t,.0055,15); fine=np.exp(-(cr2/.00014)**2)*smooth(-.4,1.1,old+.5*t.noise(.05,.01,.5,1,5)); f=chips(t,3.2,np.where(np.maximum(cr,spl)>.3,0,cr2*2.2).astype(f4),.020,6.); off=smooth(0,.10,f); ring=smooth(-.40,-.28,f)*(1-off); thin=smooth(.3,1.8,t.noise(.010,.0011,.4,1,24)+.8*t.noise(.2,.03,.8,1,2)); ys=worn(t,-.1)
    l,n_,kn,hl,fi,ry=rings(t,.0125,2.6,0,7.,1.6); flame=smooth(1.36,1.86,l*1.15+.30*t.noise(.05,.0015,.35,1,9)+.55*np.clip(t.noise(.34,.05,.9,1,2.2)+.2,-2,1))
    gw,gh=grey_wood(t); bloom=smooth(-1.3,1.5,.75*old+.45*t.noise(.05,.0015,.4,1,7)+.2*b); c=mix(A(.495,.118,.055),A(.510,.190,.128),bloom); c=mix(c,A(.584,.356,.296),.62*smooth(.3,2.5,t.crumb(.26,4.,small=.002)+.35*b)); c=mix(c,YELLOW*A(.85,.85,1.5),ys*.40); c=rgb(c,1+.04*t.noise(.6,.08)+.022*b+.035*st); c=mix(c,A(.40,.225,.150),.30*thin); mil=smooth(.6,2.4,t.noise(.026,.0015,.35,1,12)+.5*t.noise(.4,.06)); c=mix(c,A(.170,.095,.062),mil*.34); c=mix(c,A(.16,.075,.045),fine*.60); c=mix(c,rgb(A(.165,.112,.075),1+.15*fi),flame*.72); c=mix(c,PRIMER*.95,ring*.6); c=mix(c,gw,off); c=mix(c,A(.058,.032,.021),cr*.88); c=mix(c,rgb(A(.147,.102,.065),1+.22*fi),smooth(.25,.6,spl)); c=mix(c,A(.040,.026,.018),.75*smooth(.75,1.,spl)*smooth(-.2,.6,t.noise(.0016,.0005,.2,1,60)))
    lift=.11*np.exp(-np.maximum(-f,0)/.25)*(1-off); h=u+(.010*b+.02*lap+.05*g)*(1-off)+lift-.5*cr-.55*smooth(.2,.9,spl)-.05*fine-.22*off+gh*1.6*off-.05*ring-.10*flame; ro=.63+.08*flame+.10*bloom+.04*t.noise(.04,.002,.4,1,3)-.14*smooth(.5,2,t.noise(.2,.03,.7,1,4)); return dict(even=.5,reach=.14,col=c,h=h,rough=np.clip(mix(ro,.90,np.maximum(off,ring*.7))+.15*cr+.12*spl,.42,.97))
@layer('green',1.2,1.2,2048,porous=.45,moss=.25,dirt=.45,micro=.06,macro=.7,vary=.6,note='mineral green on carved and turned wood, v = grain')
def green(t):
    u,g=under(t); b,lap,st=bristles(t,.035,.30,.0026); cr=split(t,.007,14); fine=np.exp(-(cr/.0002)**2)*smooth(.4,1.4,t.noise(.16,.02,.7,1,2)); f=chips(t,3.9,np.where(fine>.4,0,1).astype(f4),.010,3.); off=smooth(0,.10,f); ring=smooth(-.45,-.30,f)*(1-off); gw,gh=grey_wood(t); grit=t.noise(.0026,.0008,.15); chalk=smooth(-1.1,1.9,.7*t.noise(.20,.008,.55,1,1.6)+.4*t.noise(.02,.0015,.3)+.25*b)
    c=mix(A(.034,.172,.108),A(.092,.292,.205),chalk); c=rgb(c,1+.05*t.noise(.5,.06)+.03*b+.05*grit+.05*st); c=mix(c,A(.040,.110,.085),.45*smooth(.5,2.1,-b+.4*g)); run=smooth(.9,2.3,t.noise(.03,.003,.5,1,10)); c=mix(c,A(.045,.085,.062),run*.45); c=mix(c,A(.50,.50,.43),ring*.7+.10*smooth(1.2,2.2,t.noise(.015,.0012,.3))); c=mix(c,gw,off); c=mix(c,A(.030,.050,.040),fine*.7); return dict(even=.5,reach=.14,col=c,h=u+(.014*b+.02*lap+.022*grit)*(1-off)-.12*fine-.15*off+gh*off,rough=np.clip(.80+.09*chalk+.03*grit-.05*run,.55,.97))
@layer('sumi',1.2,1.2,2048,coat=.35,coat_rough=.10,porous=.05,moss=.25,dirt=.5,micro=.0,macro=.5,vary=.3,note='v = along the post')
def sumi(t):
    b=t.noise(.0035,.0009,.25,1,40); peel=t.band(.006,.4); u=.12*t.noise(.25,.05,1.3,1,2); dust=smooth(-.5,2.4,t.crumb(.16,3.,small=.0015)); run=smooth(.9,2.5,t.crumb(.03,14.,small=.0015)); scr=np.maximum(t.lines(60,.05,.0003,.05,.01,np.pi/2,.6),t.lines(26,.03,.0006,.08,.01,None)); nib,_=t.spots(160,.0006,.0012,1.5)
    c=rgb(A(.0110,.0115,.0130),1+.06*t.noise(.4,.05)+.05*b); c=mix(c,A(.078,.071,.058),.15*dust+.14*run+.26*scr+.10*nib); h=u+.016*peel+.006*b+.06*nib-.03*scr; return dict(col=c,h=h,rough=np.clip(.20+.035*t.noise(.08,.005,.5)+.02*b+.14*dust+.12*run+.28*scr,.12,.72))
@layer('sumi_old',1.2,1.2,2048,coat=.0,coat_rough=.2,porous=.35,moss=.5,dirt=.35,micro=.0,macro=.9,vary=.5,note='v = along the beam')
def sumi_old(t):
    """tar brushed over coarse cloth: the weave shows where the tar is thin, grains and brush ridges elsewhere"""
    p=.0026; n=round(t.w/p); wx,wy=.0018*t.noise(.08,.01),.0018*t.noise(.08,.01); a,b=2*np.pi*n*(t.X+wx)/t.w,2*np.pi*n*(t.Y+wy)/t.h; wa,wb=.5+.5*np.cos(a),.5+.5*np.cos(b); thr=t.noise(.004,.001,.2); weave=np.maximum(wa**.7*(.62+.38*np.cos(b/1.)),wb**.7*(.62-.38*np.cos(b/1.)))*(1+.25*thr); thin=smooth(-.9,1.5,t.crumb(.16,1.6)); gr,_=t.spots(5200,.0006,.0022,1.5); u=.35*t.noise(.20,.03,1.2,1,2); rid=t.noise(.012,.0015,.4,1,9); wr=smooth(1.8,2.6,t.noise(.03,.004,.7,1,7)); grey=smooth(-.6,2.3,t.crumb(.22,2.2))
    c=rgb(A(.0150,.0148,.0150),1+.10*t.noise(.3,.03)+.06*rid); c=mix(c,A(.080,.077,.070),grey*(.22+.40*weave*thin+.10*gr)); li=smooth(1.9,2.8,t.crumb(.06)); c=mix(c,A(.15,.155,.125),li*.55); h=u+.12*weave*(.25+.75*thin)+.20*gr+.28*wr+.06*rid+.015*thr; return dict(even=.5,reach=.14,col=c,h=h,rough=np.clip(.40+.20*grey+.12*thin+.05*t.noise(.05,.003,.4)-.05*gr,.28,.9))
@layer('sumi_foot',.48,1.2,2048,coat=.0,porous=.15,moss=.0,dirt=.0,micro=.0,macro=.4,vary=.3,note='v = height above the soil in metres; what hangs over the top of the picture lies below the soil')
def sumi_foot(t):
    """foot of the small torii: black paint straight on the round post, earth splashed up by the rain"""
    z=np.where(t.Y<.9,t.Y,t.Y-t.h); u,g=under(t); b,lap,st=bristles(t,.040,.35,.0026); peel=t.band(.0042,.4); cr=checks(t,16,.28,.0006,t.noise(.2,.03,.8,1,2)-.3); l,n_,kn,hl,fi,ry=rings(t,.0048,1.5,0,10.,2.); scr=t.lines(14,.03,.0004,.06,.005,None); dust=smooth(-.2,2.4,t.crumb(.10,3.))
    c=rgb(A(.0060,.0064,.0078),1+.10*st+.08*b); c=mix(c,A(.0135,.0130,.0125),.55*smooth(-1,1.6,b+.8*st)); c=mix(c,A(.046,.044,.040),.34*dust+.20*scr); wear=smooth(1.5,2.6,t.noise(.006,.0008,.4,1,22)+.6*t.noise(.15,.03,.8,1,3)); c=mix(c,A(.060,.044,.032),wear*.5); c=mix(c,A(.0030,.0028,.0028),cr*.8)
    hi=smooth(.100,-.01,z+.016*t.noise(.05,.006,.6)); film=smooth(.55,1.45,1.5*hi+.36*t.crumb(.03)); lim=np.clip(smooth(.30,.0,z)**1.7,0,1); d1,v1=t.spots(26000,.0005,.0024,1.5,.3,lim,lambda d:np.sqrt(np.maximum(1-d*d,0))); d2,v2=t.spots(700,.0015,.0060,1.4,.5,lim**2); dots=smooth(.15,.55,np.maximum(d1,d2)); soil=np.clip(np.maximum(film*.88,dots*.85),0,1); sand=t.noise(.0016,.0005,.15); mud=rgb(mix(A(.030,.0215,.0145),A(.056,.042,.030),np.clip(.5+.35*sand+.3*(v1-.5)*dots,0,1)),1+.10*sand); c=mix(c,mud,soil); gr=smooth(.5,1.9,t.crumb(.05)+.9)*np.exp(-((z-.055)/.030)**2)*smooth(-.3,1.2,t.noise(.10,.02,.7)); c=mix(c,rgb(A(.040,.052,.019),1+.2*sand),gr*.55)
    h=u+.012*peel+.010*b+.016*lap+.05*l+.02*fi-.22*cr-.05*wear+.22*film*(1+.35*sand)+.20*np.maximum(d1,d2*1.4); ro=.43+.045*t.noise(.08,.005,.5,1,3)+.025*b+.05*st+.10*dust+.15*scr; return dict(col=c,h=h,rough=np.clip(mix(ro,.90+.04*sand,np.maximum(soil,gr*.6)),.30,.97))
