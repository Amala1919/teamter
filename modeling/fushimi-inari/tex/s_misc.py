"""Metals, rope, paper, cloth."""
from tx import *
@layer('copper_green',1.3,1.3,2048,iso=False,metal=0.,porous=.4,moss=.3,dirt=.35,micro=.05,macro=.9,vary=.5,note='v = up: runs hang down; sheet seams are geometry')
def copper_green(t):
    b=t.noise(.35,.02,.6,1,1.6); f=t.noise(.006,.001,.3); sp=t.noise(.03,.002,.4); c=mix(A(.108,.196,.155),A(.235,.370,.300),smooth(-1.3,1.4,.6*b+.5*sp+.25*f)); run=smooth(.1,2.4,t.crumb(.05,9.)+.4*t.noise(.4,.05)); c=mix(c,A(.060,.072,.058),run*.55); br=smooth(.8,2.5,t.crumb(.09)+.4*t.noise(.4,.05)); c=mix(c,A(.088,.062,.043),br*.5); wh=smooth(1.3,2.3,t.noise(.02,.0015,.3,1,3)); c=mix(c,A(.30,.42,.36),wh*.5); return dict(col=c,h=.5*t.noise(.20,.05,1.2)+.035*f+.04*sp,rough=np.clip(.74+.05*sp-.08*run+.03*f,.45,.95))
@layer('copper_brown',1.3,1.3,2048,metal=1.,porous=.0,moss=.1,dirt=.4,micro=.03,macro=.9,vary=.6,note='v = up')
def copper_brown(t):
    b=t.crumb(.28,1.5); f=t.noise(.005,.001,.3); run=smooth(.1,2.3,t.crumb(.04,8.)); c=mix(A(.165,.100,.064),A(.300,.190,.122),smooth(-1.4,1.4,b+.3*f)); c=mix(c,A(.085,.052,.038),run*.55); c=mix(c,A(.125,.150,.105),.6*smooth(.3,2.3,t.crumb(.12,2.))); return dict(even=.5,reach=.14,col=c,h=.45*t.noise(.2,.05,1.2)+.012*f,rough=np.clip(.44+.06*b+.14*run+.03*f,.25,.85))
@layer('gold',1.2,1.2,2048,metal=1.,porous=.0,moss=.0,dirt=.15,micro=.0,macro=.3,vary=.2)
def gold(t):
    n=11; wa=.0025*t.noise(.05,.004,.5); x,y=(t.X+wa)*n/t.w,(t.Y+.0025*t.noise(.05,.004,.5))*n/t.h; ix,iy=np.floor(x).astype(int)%n,np.floor(y).astype(int)%n; fx,fy=x-np.floor(x),y-np.floor(y); e=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))*t.w/n; tone=t.rng.uniform(-1,1,(n,n)).astype(f4)[iy,ix]; lap=np.exp(-(e/.0012)**2); cl=t.noise(.12,.006,.6); f=t.noise(.006,.0012,.4); tar=smooth(.9,2.8,t.crumb(.10)); c=rgb(A(.98,.665,.262),1+.018*tone+.02*cl); c=mix(c,A(.60,.33,.105),tar*.45); return dict(col=c.clip(0,1),h=.20*t.noise(.12,.03,1.2)+.012*f+.012*lap,rough=np.clip(.20+.035*tone+.05*cl+.06*lap+.02*f+.25*tar,.10,.65))
@layer('bronze',1.2,1.2,2048,metal=0.,ior=1.9,porous=.0,moss=.1,dirt=.3,micro=.05,macro=.8,vary=.4,note='old statue bronze under a blue-green skin, v = up: pale green runs hang down')
def bronze(t):
    b=t.crumb(.24,1.6); f=t.noise(.005,.001,.3); c=mix(A(.050,.082,.078),A(.098,.165,.155),smooth(-1.5,1.6,b+.25*f)); dk=smooth(.1,2.,t.crumb(.16,2.5)+.35*t.noise(.4,.06)); c=mix(c,A(.0135,.0225,.0240),dk*.72); run=smooth(.8,2.5,t.crumb(.035,9.)+.5*t.noise(.4,.06)); c=mix(c,A(.190,.330,.265),run*.62); br=smooth(1.1,2.6,t.crumb(.10)); c=mix(c,A(.085,.058,.034),br*.55); pit,_=t.spots(400,.0006,.0018,1.6); return dict(even=.4,reach=.14,col=c,h=.25*t.noise(.1,.02,1.1)+.03*f-.15*pit+.02*run,rough=np.clip(.46+.05*b+.16*run-.06*dk+.03*f,.28,.9))
@layer('iron',1.2,1.2,2048,iso=True,metal=0.,porous=.3,moss=.1,dirt=.4,micro=.1,macro=.8,vary=.5)
def iron(t):
    f=t.noise(.004,.001,.3); rf=t.crumb(.11)+.45*t.noise(.4,.05); ru=smooth(1.35,1.9,rf); ed=smooth(.7,1.4,rf)*(1-ru); c=rgb(A(.034,.032,.031),1+.10*t.noise(.1,.01)+.06*f); c=mix(c,A(.085,.040,.022),ed*.7); rc=mix(A(.115,.040,.016),A(.235,.088,.030),smooth(-1.2,1.2,t.noise(.012,.0015,.3))); return dict(even=.5,reach=.14,col=mix(c,rc,ru),h=.06*t.noise(.008,.002,.5)+ru*(.25+.10*f)+.10*ed,rough=np.clip(.46+.05*t.noise(.06,.004)+.42*ru+.2*ed,.3,.97))
@layer('rope',.8,.8,2048,porous=.9,moss=.2,dirt=.3,micro=.0,macro=.8,vary=.8,note='v = along the strand, the twist is geometry')
def rope(t):
    w=(.0022*t.noise(.16,.02,1.,1,2),.03*t.noise(.15,.03)); F1,F2,I,n,Lo=t.cells(.0030,.45,42,w,local=True); tone=t.per(I,n,-1,1); d=F2-F1; dome=np.sqrt(np.clip(d/.0030,0,1)); f=t.noise(.0012,.0004,.1,1,50); nod=np.exp(-(Lo[...,1]/.0016)**2)*t.per(I,n,0,1); c=mix(A(.315,.215,.105),A(.535,.415,.235),smooth(-1,1,tone)); c=rgb(c,1+.08*f); c=mix(c,A(.30,.29,.235),.45*smooth(-.4,2.4,t.crumb(.2,2.))); c=mix(c,A(.085,.055,.028),np.clip(.85*np.exp(-d/.00035)+.25*nod,0,1)); return dict(col=c,h=1.0*dome+.55*tone+.05*f+.15*nod,rough=np.clip(.66+.08*tone+.06*f,.45,.92))
@layer('paper',.8,.8,2048,porous=.9,moss=.0,dirt=.1,micro=.0,macro=.2,vary=.2)
def paper(t):
    """hand-made paper: long soft fibres in every direction, cloudy thickness"""
    fb=t.lines(1600,.014,.0004,.30,.002,None); f2=t.noise(.0022,.0006,.15); cl=t.noise(.030,.004,.8); c=rgb(A(.785,.770,.725),1+.012*cl+.008*f2+.012*t.noise(.3,.05)); c=mix(c,A(.85,.84,.80),fb*.30); return dict(col=c,h=.006*cl+.004*f2+.022*fb+.30*t.noise(.15,.04,1.4),rough=np.clip(.84-.05*fb+.02*cl,.6,.95))
def cloth(t,col,slub=.10,fade=.0):
    p=.00125; n=round(t.w/p); a=2*np.pi*(n*t.X/t.w+.35*t.noise(.05,.006,.8,1,3)); b=2*np.pi*(n*t.Y/t.h+.35*t.noise(.05,.006,.8,3,1)); wa,we=.5+.5*np.cos(a),.5+.5*np.cos(b); ov=.5+.5*np.sign(np.cos(a/2)*np.cos(b/2)); hh=np.maximum(wa*(.5+.5*ov),we*(1-.5*ov)); ya,yb=t.noise(.0022,.0006,.1,1,40),t.noise(.0022,.0006,.1,40,1); th=ov*ya+(1-ov)*yb; wr=t.noise(.16,.02,1.3)
    c=rgb(A(*col),1+slub*th+.03*t.noise(.3,.03)-.16*(1-hh)); st=smooth(.2,2.6,t.crumb(.25)); c=mix(c,c*.75+.25*A(.30,.26,.20),st*.35*(.4+fade)); return dict(col=c,h=.10*hh+.03*th+1.6*wr,rough=np.clip(.88+.03*th+.02*st,.7,.97))
@layer('cloth_red',.8,.8,2048,porous=.9,moss=.0,dirt=.1,micro=.0,macro=.5,vary=.5)
def cloth_red(t): return cloth(t,(.560,.021,.029),.10,.3)
@layer('cloth_white',.8,.8,2048,porous=.9,moss=.0,dirt=.15,micro=.0,macro=.3,vary=.2)
def cloth_white(t): return cloth(t,(.680,.665,.625),.035,.2)
@layer('cloth_purple',.8,.8,2048,porous=.9,moss=.0,dirt=.1,micro=.0,macro=.5,vary=.5)
def cloth_purple(t): return cloth(t,(.115,.032,.165),.09,.2)
