"""Surfaces of the front of the tower gate (stone, paint, bark, copper, cloth) as a camera sees them from 5 to 40 m: contrast lies in the grain of one to four centimetres. s_front.py [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tx import *; import tx
S_=lambda a,b,x:smooth(a,b,x)
@layer('q_stone',2.,2.,2048,porous=.6,moss=.9,dirt=.25,micro=.5,macro=.7,vary=.5,note='split granite seen from afar: pale and black crumbs')
def q_stone(t):
    g1=t.band(.017,.55); g2=t.band(.036,.5); f=t.noise(.006,.002,.3); big=t.noise(.45,.06,.8); k=.62*g1+.50*g2+.25*f; v=.285*np.exp(.36*np.clip(k,-2.6,1.9)+.07*big); pit=S_(1.0,1.9,-k); c=rgb(A(1.02,1.,.945),v); c=mix(c,A(.055,.052,.047),.55*pit); w=S_(.2,1.8,t.noise(.30,.03,.6)); c=mix(c,c*A(1.07,1.,.86),w)
    return dict(even=.6,reach=.3,col=c,h=1.6*(.6*g1+.5*g2)-2.*pit,rough=np.clip(.86+.04*f,.6,.97))
@layer('q_step',2.,2.,2048,porous=.6,moss=.5,dirt=.2,micro=.5,macro=.6,vary=.4,note='hammered granite of steps: fine pale and dark crumbs')
def q_step(t):
    g1=t.band(.0085,.5); g2=t.band(.019,.5); f=t.noise(.004,.0015,.3); big=t.noise(.45,.06,.8); k=.72*g1+.44*g2+.2*f; v=.268*np.exp(.36*np.clip(k,-2.3,1.7)+.06*big); c=rgb(A(1.07,1.,.88),v); c=mix(c,A(.060,.055,.050),.40*S_(1.0,1.9,-k)); return dict(even=.6,reach=.3,col=c,h=1.0*(.6*g1+.5*g2),rough=np.clip(.86+.04*f,.6,.97))
@layer('q_green',1.2,1.2,1024,porous=.3,moss=.05,dirt=.15,micro=.03,macro=.5,vary=.3,note='mineral green, years old')
def q_green(t): f=t.noise(.05,.004,.5,1,5.); return dict(col=rgb(A(.060,.250,.195),1+.06*f),h=.1*f,rough=.62)
@layer('q_fox',1.,1.,2048,porous=.2,moss=.05,dirt=.2,micro=.1,macro=.6,vary=.2,note='bronze with pale blue patina')
def q_fox(t):
    b=t.noise(.12,.006,.6,1,1.6); c=mix(A(.115,.170,.185),A(.215,.295,.325),S_(-1.2,1.2,b)); c=mix(c,A(.33,.40,.42),.45*S_(.8,2.2,t.crumb(.05,2.))); c=mix(c,A(.045,.050,.048),.6*S_(1.1,2.2,t.crumb(.06,1.5))); return dict(even=.4,reach=.3,col=c,h=.2*b,rough=.52)
def _crust(t,share):
    g1=t.band(.011,.5); g2=t.band(.026,.5); f=t.noise(.005,.0015,.3); big=t.noise(.45,.05,.8); k=.62*g1+.50*g2+.2*f; c=rgb(A(1.05,1.,.89),.40*np.exp(.24*np.clip(k,-2.2,1.8)+.06*big)); m=.62*t.crumb(.30,1.)+1.05*k+share; c=mix(c,rgb(A(1.04,1.,.97),.045*np.exp(.35*f)),.92*S_(.15,1.25,m)); return dict(col=c,h=1.2*(.6*g1+.5*g2),rough=np.clip(.86+.04*f,.6,.97))
@layer('q_kerb',2.,2.,2048,porous=.6,moss=.5,dirt=.1,micro=.4,macro=.4,vary=.3,note='pale granite with patches of black lichen')
def q_kerb(t): return _crust(t,-.45)
@layer('q_crust',2.,2.,2048,porous=.6,moss=.5,dirt=.1,micro=.4,macro=.4,vary=.3,note='granite nearly covered by black lichen')
def q_crust(t): return _crust(t,1.15)
@layer('q_smooth',2.,2.,2048,porous=.5,moss=.4,dirt=.12,micro=.15,macro=.6,vary=.3,note='dressed pale granite')
def q_smooth(t):
    g1=t.band(.014,.6); f=t.noise(.005,.0015,.3); big=t.noise(.6,.05,.9); run=S_(.6,2.4,t.crumb(.12,5.)); v=.455*np.exp(.11*g1+.08*f+.05*big); c=rgb(A(1.065,1.,.85),v); c=mix(c,c*A(.74,.72,.69),run*.6); return dict(even=.6,reach=.3,col=c,h=.35*g1+.2*f,rough=np.clip(.80+.04*f,.5,.95))
@layer('q_wall',2.,2.,2048,porous=.6,moss=.8,dirt=.0,micro=.5,macro=.5,vary=.3,note='garden wall where it stays damp: black violet crust, grey lichen in crisp flecks and drips')
def q_wall(t):
    g1=t.band(.008,.5); g2=t.band(.022,.5,1.,1.7); f=t.noise(.005,.0015,.3); dr=t.crumb(.075,7.); cl=t.crumb(.55,1.6); v=.070*np.exp(.34*g1+.24*g2+.14*cl); c=rgb(A(1.14,1.,1.0),v); m=S_(.55,1.25,.62*dr+.36*g1+.50*cl-.15); c=mix(c,rgb(A(1.04,1.,.92),.30*np.exp(.22*g1+.16*g2)),.85*m); m2=S_(1.0,1.5,t.crumb(.09,1.4)+.35*g1); c=mix(c,A(.40,.41,.36),.7*m2); return dict(even=.5,reach=.3,col=c,h=1.2*(.6*g1+.5*g2)+1.2*m,rough=np.clip(.88+.04*f,.6,.97))
@layer('q_pave',2.,2.,2048,iso=True,porous=.5,moss=.1,dirt=.0,micro=.15,macro=.7,vary=.3,note='flat paving slabs, fine and pale')
def q_pave(t):
    g1=t.band(.012,.6); f=t.noise(.005,.0015,.3); big=t.noise(.7,.05,.9); foot=S_(.3,2.2,t.crumb(.35)); v=.368*np.exp(.07*g1+.06*f+.02*big); c=rgb(A(1.0,1.,.985),v); c=mix(c,c*A(.87,.86,.84),foot*.3); return dict(even=.6,reach=.35,col=c,h=.3*g1+.2*f,rough=np.clip(.78+.04*f,.5,.95))
@layer('q_rough',2.,2.,2048,iso=True,porous=.5,moss=.1,dirt=.0,micro=.3,macro=.3,vary=.2,note='old grey asphalt, fine grit')
def q_rough(t): g1=t.band(.010,.5); g2=t.band(.035,.5); f=t.noise(.004,.0015,.3); v=.265*np.exp(.17*g1+.08*g2+.10*f); return dict(col=rgb(A(.99,1.,1.02),v),h=.8*g1+.5*g2,rough=.9)
@layer('q_plain',1.2,1.2,1024,porous=.1,moss=.0,dirt=.0,micro=.0,macro=.1,vary=.1,note='white lime wash, kept clean')
def q_plain(t): f=t.noise(.02,.003,.4); b=t.noise(.5,.08,.8); return dict(col=rgb(A(1.,.985,.965),.76*np.exp(.012*f+.012*b)),h=.03*f,rough=.85)
@layer('q_pine',1.2,1.8,2048,porous=.9,moss=.6,dirt=.1,micro=.3,macro=.8,vary=.4,note='old black pine: thick scales, pale on the face, black furrows between; v = up the trunk')
def q_pine(t):
    w=t.noise(.09,.01,.6); F1,F2,I,n=t.cells(.060,.5,1.7,warp=None); u=t.per(I,n,-1,1); e=F2-F1+.004*w; g=t.band(.012,.5,1.,2.2); p=S_(.003,.018,e); v=np.exp(.30*u+.22*g); c=mix(A(.018,.014,.013),rgb(A(1.12,.95,.90),.115*v),p); c=mix(c,rgb(A(1.,1.,.96),.20*np.exp(.2*g)),.45*S_(.8,2.,t.crumb(.10,1.5)+.3*u)*p); return dict(even=.5,reach=.3,col=c,h=9.*p+1.5*g*p,rough=.92)
@layer('q_gravel',1.5,1.5,2048,iso=True,porous=.6,moss=.1,dirt=.0,micro=.4,macro=.7,vary=.3)
def q_gravel(t):
    F1,F2,I,n=t.cells(.016,.5); u=t.per(I,n,-1,1); e=S_(0,.005,F2-F1); v=.26*np.exp(.55*u)*(.25+.75*e); c=rgb(A(1.,1.,.99),v); return dict(col=c,h=5*e,rough=.85)
@layer('q_bark',1.5,1.5,2048,porous=.9,moss=.5,dirt=.0,micro=.3,macro=.9,vary=.3,note='cypress bark roof, years old: dark, crumbs of pale shingle ends; v = up the slope')
def q_bark(t):
    f=t.band(.017,.5,1.,1.7); g=t.band(.034,.5,1.5,1.5); cr=t.band(.060,.5,6.,1.); h=t.noise(.006,.002,.3); big=t.noise(.6,.05,.8,1.6,1.); k=.66*f+.42*g+.20*cr+.2*h; v=.035*np.exp(.44*np.clip(k,-2.4,2.3)+.07*big); rust=S_(.3,1.9,t.noise(.55,.02,.7,1.5,1.)+.3*f); c=mix(rgb(A(1.16,1.,.88),v),rgb(A(1.45,1.,.72),v*1.1),.45*rust); c=mix(c,c*A(.50,.50,.53),.55*S_(.9,2.2,t.crumb(.35,1.6))); c=mix(c,A(.215,.200,.172),.55*S_(1.0,2.0,k)); return dict(even=.6,reach=.3,col=c,h=3.2*(.6*f+.5*g),rough=.93)
@layer('q_cut',1.8,.6,2048,porous=.8,moss=.3,dirt=.2,micro=.2,macro=.8,vary=.3,note='edge of the bark roof, nearly black, fine layers')
def q_cut(t):
    f=t.band(.012,.6,9.,1.); g=t.noise(.05,.006,.5,3.,1.); v=.032*np.exp(.14*f+.15*g); c=mix(rgb(A(1.25,1.,.86),v),rgb(A(1.6,1.,.66),v*1.5),.5*S_(.2,1.9,t.crumb(.2,1.,3.))); return dict(col=c,h=.8*f,rough=.9)
def shu(t,a,b,fade,run_,wear,g=.02,peel=0.):
    """vermilion, years in the weather: bleached clouds, darker runs, rubbed places with a pink ground"""
    br=t.noise(.03,.0025,.5,1,7.); cl=t.noise(.55,.05,.8); f=t.noise(.006,.002,.3,1,3.); c=mix(A(*a),A(*b),S_(-1.2,1.4,.14*cl+.42*br)); c=rgb(c,1+g*br+.02*f); pale=S_(.4,2.4,t.crumb(.40,1.6)+.15*br); c=mix(c,A(.66,.22,.15),pale*fade); r=S_(.9,2.6,t.crumb(.06,9.)+.5*t.noise(.5,.06)); c=mix(c,A(.20,.030,.014),r*run_); w=S_(2.0,2.9,t.noise(.05,.004,.5)+.5*t.noise(.5,.1)); c=mix(c,A(.55,.33,.25),w*wear)
    if peel: k=S_(.95,1.45,t.crumb(.10,5.)+.30*br); c=mix(c,A(.80,.50,.43),k*peel); k=S_(1.5,1.9,t.crumb(.05,1.)); c=mix(c,A(.45,.06,.03),k*.5)      # crisp flakes where the white ground shows
    return dict(even=.5,reach=.4,col=c,h=.15*br+.2*cl-.4*w,rough=np.clip(.50+.08*pale-.05*r+.04*f,.3,.9))
@layer('q_shu',1.5,3.,2048,coat=.0,porous=.2,moss=.1,dirt=.18,micro=.03,macro=.15,vary=.6,note='paint of the gate ten years after: still deep below the eaves; v = along the wood')
def q_shu(t): return shu(t,(.520,.039,.0070),(.590,.054,.0105),.02,.10,.0,.03)
@layer('q_shu_low',1.5,3.,2048,coat=.0,porous=.25,moss=.15,dirt=.28,micro=.04,macro=.15,vary=.8,note='posts and low beams in the rain and sun: paler, towards salmon')
def q_shu_low(t): return shu(t,(.540,.058,.0215),(.600,.085,.034),.06,.08,.0,.022)
@layer('q_shu_rot',1.5,3.,2048,coat=.0,porous=.3,moss=.2,dirt=.25,micro=.05,macro=.2,vary=.8,note='lantern posts: bleached to orange-pink')
def q_shu_rot(t): return shu(t,(.670,.112,.060),(.730,.155,.090),.22,.08,.0,.022,.26)
@layer('q_copper',1.3,1.3,2048,porous=.4,moss=.05,dirt=.3,micro=.1,macro=1.,vary=.4,note='copper sheets of a roof, pale yellow green; v = up the slope')
def q_copper(t):
    b=t.noise(.45,.03,.7,1,1.4); f=t.noise(.02,.003,.4); r=S_(.3,2.3,t.crumb(.06,8.)); c=mix(A(.36,.43,.31),A(.50,.56,.41),S_(-1.2,1.3,b+.3*f)); c=mix(c,A(.55,.55,.38),.5*S_(.2,1.8,t.noise(.6,.05))); c=mix(c,A(.20,.28,.22),r*.45); return dict(even=.4,reach=.3,col=c,h=.3*f+.3*b,rough=.72)
@layer('q_patina',1.3,1.3,2048,porous=.4,moss=.05,dirt=.45,micro=.1,macro=1.,vary=.4,note='copper edges: blue green over black')
def q_patina(t):
    b=t.noise(.20,.008,.6,1,1.6); f=t.noise(.02,.003,.4); k=.55*b+.30*f+.25*t.crumb(.05,3.); c=mix(A(.060,.090,.080),A(.125,.235,.190),S_(-.9,.5,k)); c=mix(c,A(.300,.420,.350),.75*S_(.5,1.9,k)); return dict(even=.4,reach=.3,col=c,h=.4*f,rough=.70)
GOLDEN=True
@layer('q_gold',1.2,1.2,1024,metal=1.,porous=.0,moss=.0,dirt=.08,micro=.0,macro=.15,vary=.1,note='old gilding: even, soft shine, no speckle')
def q_gold(t): b=t.noise(.30,.03,.8); c=rgb(A(.93,.69,.33),1+.05*b); c=mix(c,A(.50,.33,.14),.35*S_(.9,2.4,t.crumb(.08,2.))); return dict(col=c,h=.02*b,rough=.46)
def curtain_sheet():
    sys.path[:0]=[os.path.dirname(HERE)]
    import halls.gate_sheet as GS; N=2048; S=np.zeros((N,N,3)); it={}
    for name,a,x in (('plain',GS.cloth(.62,1.12,1500,False,.075,dye=(.075,.022,.018),r=.205),0),('crest',GS.cloth(.62,1.12,1500,True,.075,dye=(.075,.022,.018),r=.205),1000)): h,w=a.shape[:2]; S[:h,x:x+w]=a; it[name]=dict(uv=[(x+2)/N,1-(h-2)/N,(x+w-2)/N,1-2/N],w=.62,h=1.12)
    GS.write('q_cloth',S,it,.85)
if __name__=='__main__':
    import json
    if len(sys.argv)<2 or 'q_cloth' in sys.argv: curtain_sheet()
    for n in ([a for a in sys.argv[1:] if a!='q_cloth'] or [] if len(sys.argv)>1 else [k for k in tx.L if k.startswith('q_')]): print(n,make(n) or '')
