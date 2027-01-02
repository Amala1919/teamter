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
def cracks(t,n,length,width,warp,wander=.010):
    """single cracks along the grain: every one begins and ends thin and keeps its own way; all follow the same slow sway of the grain"""
    l=t.lines(n,length,width,wander,.008,np.pi/2,.02,up=2,taper=True); return np.clip(t.warp(l,*warp)*1.25,0,1)
def knocks(t,n,cluster):
    """scratches of passing bags and poles: short, in flocks, mostly level; some cut through to the dark, some only whiten the coat. Returns dark, pale"""
    m=smooth(.6,1.6,t.noise(.22,.03,.8)+cluster); r=t.rng; a=t.lines(n,.022,.0007,.05,.003,.15,.55,up=2 if t.R<3000 else 1); b=t.lines(int(n*.22),.045,.0005,.05,.004,.3,.7,up=2 if t.R<3000 else 1); c=t.lines(n//3,.014,.0011,.05,.003,np.pi/2,.25,up=2 if t.R<3000 else 1); return np.clip(np.maximum(a,c*1.2)*m,0,1),b*(.25+.75*m)
def rings_off(t,lim=.35,wide=.0024,turns=1.7,k=1.):
    """where thick paint has let go along the year rings of the trunk: loops and long hooks, here hair thin, there a finger wide, never closed; k = size of the figure (photograph 15: hooks of 3 to 8 cm, a dozen on half a metre = .42). Returns bare 0..1, rim 0..1"""
    ph=turns*t.noise(.30*k,.10*k,1.5,1,4.2)+.05*t.noise(.05,.014,1.,1,3.); gx,gy=t.slope(ph); d=np.abs(ph-np.round(ph))/np.maximum(np.hypot(gx,gy),5.); w=wide*np.clip(.45+.95*t.noise(.090,.014,1.,1,3.),.16,3.0); on=smooth(lim,lim+.16,.95*t.noise(.34*k,.08*k,1.1,1,2.4)+.30*t.noise(.050,.010,.9,1,3.)); e=d/w+.25*t.noise(.006,.0014,.5,1,3); return smooth(1.05,.80,e)*on,smooth(1.9,1.1,e)*on
def crackle(t,n,length=.26,width=.0009):
    """cracks of old lacquer: thin, they wander, fork and end, no two alike, none over the whole height. Returns the dark line, and the grey that frays beside it"""
    if n<1: return 0*t.X,0*t.X
    r=t.rng; L=[]
    def walk(x,y,a,l,w):
        p=[(x,y)]; n_=max(int(l/.006),4); k=0
        while k<n_:
            a+=r.normal(0,.13)+.10*(np.pi/2-a); x+=np.cos(a)*.006; y+=np.sin(a)*.006; p.append((x,y)); k+=1
            if r.random()<.022 and n_-k>6 and w>.0004: walk(x,y,a+r.choice([-1,1])*r.uniform(.22,.60),(n_-k)*.006*r.uniform(.3,.9),w*.65)
        L.append((p,w,int(r.uniform(140,255))))
    for q in range(n*3): walk(r.uniform(0,t.w),r.uniform(0,t.h),np.pi/2+r.normal(0,.10),length*(r.uniform(.6,2.0) if q<n else r.uniform(.10,.45)),width*(r.uniform(.7,1.5) if q<n else r.uniform(.4,.8)))
    def fn(d,ox,oy,sx,sy):
        for p,w,g in L:
            m=len(p)-1
            for i in range(m): z=min(1.,2.2*np.sqrt(np.sin(np.pi*(i+.5)/m))*.5+.1); d.line([(ox+p[i][0]*sx,oy-p[i][1]*sy),(ox+p[i+1][0]*sx,oy-p[i+1][1]*sy)],fill=int(g*z),width=max(int(round(w*z*(sx+sy)/2)),1))
    l=np.clip(t.warp(t.draw(fn,2),.0022*t.noise(.05,.008,.8),.0*t.X)*1.3,0,1); return l,np.clip(t.blur(l,.0016)*2.4,0,1)*smooth(-.4,1.,t.noise(.030,.004,.6))*(1-l)
def filler(t,n):
    """places that were filled and painted over: lobed patches of a slightly other tone with a broken grey outline (photograph 15). Returns patch 0..1, outline 0..1"""
    if n<1: return 0*t.X,0*t.X
    b,_=t.spots(n*3,.016,.050,1.,.62); b=t.warp(b,.011*t.noise(.045,.010,.8),.030*t.noise(.085,.018,.9)); p=smooth(.14,.20,b); e=np.exp(-(t.level(b,.17)/(.0021*np.clip(1+.8*t.noise(.03,.004,.6),.2,3.)))**2)*(b>.02)*smooth(-.5,.1,t.noise(.040,.006,.7)); return p,e
def coat(t,c0,c1,hair,slit,knock,ticks,dirt,chalk,rough,knock_=-.3,crack=2,fill=1,glass=1.):
    """thick lacquer on a planed round post: one even colour that hides the wood; runs, scratches, dull grime and the gloss tell its age. What happened to it sits on top, thinly sown: hair = fine dark checks, slit = opened cracks, knock = scratches, ticks = tiny chips (numbers per picture); crack = wandering cracks, fill = filled places, glass 0..1 = how much the skin of the lacquer is drawn into narrow ridges along the post: this is what splits the shine into many thin broken glints (photograph 08)"""
    facet=t.noise(.055,.022,1.6,1,30); long=t.noise(.50,.10,1.6,1,2); g=t.noise(.010,.0016,.4,1,40); soft=t.band(.0055,.45); b=t.noise(.0030,.0008,.25,1,60); cloud=t.noise(.45,.07,.9,1,1.8); fleck=t.crumb(.22,2.4); up=2
    bb,lap,num=bristles(t,.060,.75); wob=t.noise(.034,.012,1.1,1,5); runs=t.blur(np.clip(t.lines(16,.34,.0050,.04,.012,np.pi/2,.02,up=1,taper=True)*1.6,0,1),.0009); dull=smooth(-.3,1.5,t.crumb(.30,2.4)+.6*t.noise(.7,.2,1.,1,1.6))
    c=mix(A(*c0),A(*c1),smooth(-2.4,2.4,.12*fleck+.45*t.noise(.9,.3,1.,1,2)+.75*t.noise(.030,.004,.7,1,26))); c=rgb(c,1+.004*b+.002*g+.008*num-.018*lap); c=mix(c,rgb(c*A(.97,1.10,1.22),1.05),chalk*smooth(-.4,2.2,fleck+.25*b)); lav=smooth(.2,2.2,t.crumb(.30,2.5)); c=mix(c,c*A(.94,1.18,2.4),lav*chalk*.5)
    scuff=smooth(-.3,1.9,.55*t.crumb(.15,3.4)+.75*t.noise(.34,.012,.85,1,5)); wash=smooth(.8,2.3,t.noise(.011,.0013,.5,1,70)+.6*t.noise(.30,.05,1.,1,3)); am=.12+min(dirt*1.6,.20); c=mix(c,rgb(c*A(.72,.57,.60),1.),scuff*am); c=mix(c,rgb(c*A(.74,.60,.62),1.),wash*am*.55)      # dull patches and rain streaks: no coat stays even for long
    wa=(.0016*t.noise(.30,.05,1.1,1,4)+.0005*t.noise(.010,.002,.6,1,2.),.0*b); h1=np.maximum.reduce([cracks(t,hair//3,.045,.00065,wa,.003),cracks(t,hair//14,.16,.00070,wa,.002),cracks(t,max(hair//42,2),.85,.0010,wa,.0015)]); op=np.maximum.reduce([cracks(t,slit//3,.045,.0015,wa,.003),cracks(t,slit//12,.16,.0020,wa,.002),cracks(t,max(slit//22,1),.60,.0024,wa,.0015)]); q=max(int(.0007/t.px),1); dark=op*(1-np.roll(op,q,1)); e=smooth(.35,.65,op)
    dk,pl=knocks(t,knock,knock_); drip=smooth(1.3,2.8,t.noise(.018,.002,.6,1,26)+.3*cloud); c=mix(c,rgb(c*A(.96,.84,.74),.82),drip*.35*min(1.,chalk*2)); grime=smooth(.7,2.8,t.crumb(.30,2.)+.3*t.noise(.9,.2)); c=mix(c,A(.125,.110,.050),grime*dirt*.7); amb=smooth(.55,1.7,t.noise(.022,.0030,.5,1,20)+.50*t.noise(.35,.06,1.,1,3)); c=mix(c,c*A(1.05,1.62,1.35),amb*.42*glass); rn=smooth(.9,2.2,t.noise(.013,.0022,.5,1,34)+.5*t.noise(.45,.07,1.,1,3)); c=mix(c,c*A(.66,.50,.55),rn*(.08+.5*dirt))      # amber runs where the coat lies thicker
    sp,_=t.spots(2600,.0002,.0009,1.5); c=mix(c,A(.085,.040,.020),sp*.55); tk=np.clip(t.lines(ticks,.013,.0009,.03,.002,np.pi/2,.10,up=up,taper=True)*1.2,0,1); ch,_=t.spots(ticks//3,.0006,.0020,1.6,.6); ch=smooth(.15,.4,ch); ps=t.lines(max(ticks//9,8),.035,.00045,.05,.003,.2,.8,up=up); c=mix(c,A(.74,.27,.085),ps*.45)
    fi=t.noise(.0026,.0005,.2,1,40); wood=rgb(mix(A(.170,.136,.088),A(.290,.240,.165),smooth(-1.1,1.1,fi)),1+.08*fi); c=mix(c,A(.72,.29,.13),pl*.35); c=mix(c,A(.065,.032,.016),dk*.78); c=mix(c,A(.060,.030,.016),tk*.78); c=mix(c,rgb(wood,.8),ch*.85); c=mix(c,A(.045,.022,.012),h1*.86); c=mix(c,wood,e*.92); c=mix(c,A(.030,.018,.010),np.clip(dark*1.1,0,1)*.80)
    if chalk>.6 and dirt>.1:      # old coats let go in small grey flakes, long with the grain
        fl=np.maximum(t.lines(20,.040,.0055,.05,.003,np.pi/2,.10,up=1,taper=True),t.lines(46,.018,.0030,.05,.002,np.pi/2,.10,up=1,taper=True)); fl=smooth(.30,.55,t.blur(t.warp(np.minimum(fl*3,1),.0012*t.noise(.012,.0035,.9),.0030*t.noise(.010,.0035,.9)),.0003)); c=mix(c,rgb(mix(A(.215,.200,.175),A(.345,.325,.290),smooth(-1.1,1.1,fi)),1+.06*fi),fl*.95); ch=np.maximum(ch,fl)
    fp,fe=filler(t,fill); c=mix(c,rgb(c*A(.93,1.10,1.25),1.),fp*.55); c=mix(c,rgb(A(.245,.182,.130),1+.10*fi),fe*.85); ck,ce=crackle(t,crack); c=mix(c,A(.240,.185,.140),ce*.42); c=mix(c,A(.044,.030,.022),ck*.94); rg=t.band(.0068,.42,1,8)*np.clip(.55+.60*t.noise(.045,.012,.7,1,2.2),0,2)+.45*t.band(.0031,.45,1,10); wd_=t.band(.0135,.38,1,7)*np.clip(.6+.55*t.noise(.10,.02,.7,1,2.),0,2); brk=t.band(.016,.5,1.6,1); fs=t.lines(420,.050,.00030,.03,.004,np.pi/2,.05,up=2,taper=True); h=-.30*ck-.05*fe+.05*fp+glass*(.125*rg+.060*brk+.230*wd_)-.020*fs+.030*t.noise(.0105,.0036,.8,1,70)+.13*facet+.030*wob+.08*long+.11*runs+.002*g+.0035*soft+.0010*b+.011*t.noise(.0022,.0007,.3,1,90)+.004*lap-.20*h1-.34*e-.06*dk-.02*pl-.10*tk-.12*ch; ro=rough+.11*scuff+.02*t.noise(.13,.008,.6,1,2)+.05*smooth(-.5,1.8,fleck)*chalk+.26*dull*(.12+min(dirt*5,.9))+.02*smooth(.2,1.5,t.noise(.03,.004,.5))-.05*drip+.10*grime; s2,_=t.spots(900,.0010,.0055,1.7,.35); s2=smooth(.10,.45,s2)*smooth(-.4,.9,t.noise(.40,.06,.9)); ro=ro+.20*s2+.11*smooth(.3,2.2,t.crumb(.11,1.8)); ro=ro+.16*fs+.14*fp+.10*ce; c=mix(c,A(.430,.190,.095),s2*.10); ro=np.maximum.reduce([ro,.84*ch,.80*e,.55*(pl>.3)]); return dict(col=c,h=h,rough=np.clip(ro,.16,.95))
@layer('shu_new',1.2,2.4,4096,coat=.0,coat_rough=.10,porous=.05,moss=.10,dirt=.0,micro=.0,macro=.10,vary=.5,note='v = along the post; fresh lacquer, wet gloss')
def shu_new(t): return coat(t,(.700,.112,.0190),(.735,.131,.0240),26,3,60,110,.00,.05,.135,-.3,2,1,1.)
def flakes(t,lim,size=.0130,asp=1.9):
    """paint that has come off in sharp-edged pieces: whole cells of an uneven net let go together, long with the grain, in few clusters. Returns bare 0..1, rim of pale primer 0..1"""
    from s_stone import grained
    wa=(.0042*t.noise(.022,.0025,.6),.0110*t.noise(.030,.0035,.6)); f=t.crumb(.15,2.8)+.45*t.noise(.9,.2,1.,1,2); F1,F2,I,n=t.cells(size,.5,asp,wa); G1,G2,J,k=t.cells(size*.40,.5,asp*.75,wa); b=((grained(t,f,I,n)>lim)|(grained(t,f,J,k)>lim+.22)).astype(f4); b=t.blur(b,t.px*.5); return b,smooth(.04,.40,t.blur(b,.0011))*(1-b)
def aged(t,d,lim,grey):
    """flakes on a coat d: lim = how rare they are, grey 0..1 = how weathered the bare wood is"""
    f=t.noise(.0026,.0005,.2,1,40); b,r=flakes(t,lim); hz=smooth(.02,.45,t.blur(b,.0065)); c=mix(d['col'],d['col']*A(1.05,1.30,1.65),hz*.34); c=mix(c,A(.740,.380,.235),r*.75); wd=rgb(mix(mix(A(.150,.098,.058),A(.255,.180,.115),smooth(-1.1,1.1,f)),mix(A(.130,.120,.105),A(.235,.215,.190),smooth(-1.1,1.1,f)),grey),1+.06*f); c=mix(c,wd,b*.96)
    d.update(col=c,h=d['h']-.46*b+.12*r,rough=np.clip(mix(d['rough']+.20*hz,.80,b),.12,.95)); return d
@layer('shu_mid',1.2,2.4,4096,coat=.0,coat_rough=.25,porous=.15,moss=.20,dirt=.05,micro=.0,macro=.16,vary=.8,note='v = along the post; some years old, half its gloss')
def shu_mid(t): return aged(t,coat(t,(.625,.088,.0200),(.670,.106,.0250),90,12,260,420,.06,.20,.21,.0,8,3,.9),3.0,.2)
@layer('shu_old',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.45,dirt=.10,micro=.0,macro=.26,vary=1.,note='v = along the post; chalky, paler, long cracks, few flakes')
def shu_old(t): return aged(t,coat(t,(.630,.126,.044),(.680,.158,.066),120,20,240,420,.14,.60,.42,.1,30,7,.6),2.45,.45)
def islands(t,lim,size=.020,ay=5.):
    """places where thick paint has let go, long with the grain, with a torn rim; every one a shape of its own. Returns bare 0..1, rim 0..1"""
    f=.95*t.noise(size*3.2,.0018,.95,1,ay)+.45*t.noise(size,.0016,.6,1,ay*.8)+.70*t.noise(.55,.10,1.,1,2.)-lim; return smooth(0,.045,f),smooth(-.20,-.02,f)*(1-smooth(0,.045,f))
def chipped(t,n,r0=.0015,r1=.0075):
    """few hard-edged chips, each with an outline of its own, and the paler rim of the coat below"""
    a,_=t.spots(n,r0,r1,1.6,.55); a=t.warp(a,.0022*t.noise(.007,.0014,.5),.0050*t.noise(.012,.0020,.6)); return smooth(.14,.20,a),smooth(.01,.10,a)*(1-smooth(.14,.20,a))
def drips(t,n): l=t.lines(n,.42,.0042,.03,.012,np.pi/2,.015,up=1,taper=True); return np.clip(t.blur(l,.0006,.003)*1.3,0,1)
@layer('shu_pink',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.35,dirt=.10,micro=.0,macro=.26,vary=1.,note='v = along the post; faded to a chalky pink, flaked down to the wood in places, drip marks')
def shu_pink(t):
    d=aged(t,coat(t,(.605,.150,.064),(.660,.196,.098),110,14,160,240,.14,.55,.50,.1,26,6,.5),2.0,.65); dr=drips(t,7); d.update(col=mix(d['col'],rgb(d['col']*A(.72,.62,.55),1.),dr*.6)); return d
@layer('shu_ring',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.3,moss=.3,dirt=.08,micro=.0,macro=.22,vary=.8,note='v = along the post; salmon orange, half glossy; the lacquer has let go along the year rings in long grey hooks and loops, two seams')
def shu_ring(t):
    d=coat(t,(.650,.146,.062),(.700,.180,.088),60,10,120,160,.10,.35,.26,.0,12,4,.8); f=t.noise(.0026,.0005,.2,1,40); b,r=rings_off(t,-1.25,.0033,1.45,.42); c=mix(d['col'],A(.730,.300,.170),r*.55); g=rgb(mix(A(.082,.074,.060),A(.185,.170,.142),smooth(-1.1,1.1,.6*f+.7*t.noise(.03,.004,.7,1,4))),1+.05*f); c=mix(c,g,b*.95); kn,_=t.spots(5,.006,.012,1.,.6); k_=smooth(.10,.35,kn); c=mix(c,A(.150,.130,.110),k_*.9); d.update(col=c,h=d['h']-.12*b+.02*r+.05*k_,rough=np.clip(mix(d['rough'],.80,np.maximum(b,k_)),.12,.95)); return d
@layer('shu_rose',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.2,moss=.2,dirt=.05,micro=.0,macro=.18,vary=.6,note='v = along the post; faded to salmon red, still glossy, whole')
def shu_rose(t): return aged(t,coat(t,(.665,.118,.038),(.705,.138,.052),40,8,70,140,.05,.30,.17,-.3,7,3,.9),2.7,.3)
@layer('shu_worn',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.55,dirt=.15,micro=.0,macro=.26,vary=1.,note='v = along the post; old paint under brown grime: hairline cracks, scratches, runs of dirt, hardly a chip')
def shu_worn(t):
    d=coat(t,(.600,.112,.022),(.650,.138,.032),220,22,420,420,.14,.30,.36,.1,20,6,.6); film=smooth(-1.9,2.3,.45*t.crumb(.34,2.8)+.75*t.noise(.16,.004,.8,1,7)+.8*t.noise(.8,.2,1.,1,1.6)); c=mix(d['col'],A(.200,.074,.030),.12+film*.60); dr=drips(t,15); c=mix(c,A(.125,.058,.022),dr*.50); sc=t.lines(34,.075,.0007,.22,.004,None,up=2); c=mix(c,A(.690,.215,.060),sc*.55); b,r=chipped(t,20,.0012,.0060); c=mix(c,A(.560,.190,.090),r*.5); c=mix(c,A(.120,.092,.062),b*.9); d.update(col=c,h=d['h']-.09*b-.01*sc,rough=np.clip(mix(d['rough']+.14*film+.10*dr,.84,b),.2,.95)); return d
def beam_h(t):
    """0 at the lower edge of a beam .. 1 at the upper one, for both beams of the layout"""
    u=t.X; return u,np.interp(u.ravel(),[0,.118,.131,.145,.218,.345,.445,.47,.61,.63,.78,.90,1.05,1.08,1.2],[0,.80,.62,.35,1,1,0,0,1,1,0,0,1,1,0]).reshape(u.shape).astype(f4)
def board(t,c0,c1,rough,fade,film,drip,knots=7):
    """a painted board of a beam (photographs 06, 10, 31, 32): dull even paint, hair cracks and a few open ones along the grain, clouds of fading, a brown film, drip marks across it that hang from the upper edge, dark knots, nail heads, a dark line along the lower edge. fade, film, drip = (colour, strength)"""
    d=coat(t,c0,c1,200,20,110,170,.07,.45,rough,-.1,12,1,.45); c=d['col']; h=d['h']; u,hb=beam_h(t); g=t.noise(.0095,.0014,.4,1,40); cl=t.noise(.90,.14,1.1,1,2.2)+.45*t.crumb(.30,2.6)
    c=rgb(c,1+.014*g); c=mix(c,A(*fade[0]),smooth(-.5,1.7,cl+.9*(hb-.45))*fade[1]); fi=smooth(-.9,1.6,.75*t.noise(1.0,.13,1.1,1,2.)+.55*t.crumb(.24,2.2)-.5*(hb-.5)); c=mix(c,rgb(A(*film[0]),1+.06*g),fi*film[1])
    w=t.noise(.055,.0045,.7,26,1)+.55*t.noise(.60,.09,1.,2,1); dr=smooth(.55,2.1,w)*(.35+.65*smooth(.95,.05,hb)); c=mix(c,A(*drip[0]),dr*drip[1]); pal=smooth(1.2,2.3,-w)*.5; c=mix(c,A(*fade[0]),pal*fade[1])
    fl=t.noise(.16,.03,.9,1,5); lines=np.exp(-(t.level(3.2*fl-np.round(3.2*fl))/.0010)**2)*smooth(.3,1.5,t.noise(.55,.08,.9,1,2.5)); c=mix(c,A(.085,.036,.018),lines*.34)      # year rings that have come through, in places
    k,_=t.spots(knots,.008,.021,1.,.45); k=t.warp(k,.003*t.noise(.02,.004,.7),.003*t.noise(.02,.004,.7)); c=mix(c,A(.075,.034,.018),smooth(.55,.90,k)*.72); c=mix(c,A(.080,.036,.018),np.exp(-((k-.22)/.07)**2)*.60*(k>.02)); n_,_=t.spots(6,.0034,.0048,1.,.1); n_=smooth(.1,.3,n_); c=mix(c,A(.045,.026,.016),n_*.9); p_,_=t.spots(1100,.0004,.0016,1.5,.3); c=mix(c,A(.640,.270,.130),smooth(.2,.5,p_)*.35)
    lo=smooth(.075,.0,hb+.015*t.noise(.10,.008,.7,1,2)); c=mix(c,A(.060,.032,.018),lo*.62); d.update(col=c,h=h+.25*n_-.05*lines-.10*smooth(.55,.9,k),rough=np.clip(d['rough']+.13*fi+.08*dr+.10*lo,.2,.95)); return d
@layer('shu_beam',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.30,moss=.45,dirt=.0,micro=.0,macro=.10,vary=1.4,note='lintels and tie beams of the small torii: v = along the beam (may be shifted), u = as torii.py lays it round the beam (do not shift): tie beam 0 below to .145 above; lintel underside 0 to .118, front .118 to .218 upwards, top to .345, back .345 to .445 downwards')
def shu_beam(t):
    """the common beam: red, here and there faded, brown film"""
    return board(t,(.600,.104,.028),(.660,.130,.042),.36,((.640,.205,.098),.36),((.190,.074,.030),.52),((.180,.078,.030),.40))
@layer('shu_faded',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.45,dirt=.0,micro=.0,macro=.10,vary=1.2,note='a beam the light has faded to salmon, with ochre drip marks (photograph 10); layout of shu_beam')
def shu_faded(t): return board(t,(.610,.158,.072),(.670,.205,.112),.48,((.660,.290,.190),.50),((.300,.130,.056),.34),((.330,.165,.052),.62),9)
@layer('shu_dark',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.55,dirt=.0,micro=.0,macro=.10,vary=1.2,note='a beam under decades of soot and rain: dark red-brown (photographs 04, 31); layout of shu_beam')
def shu_dark(t): return board(t,(.450,.072,.024),(.530,.092,.032),.42,((.520,.130,.055),.25),((.105,.046,.022),.74),((.070,.036,.020),.45),8)
@layer('shu_brown',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.35,moss=.6,dirt=.0,micro=.0,macro=.12,vary=1.,note='a plank under decades of grime: olive brown, the red shows through in clouds, greenish towards the upper edge; layout of shu_beam')
def shu_brown(t):
    d=coat(t,(.560,.118,.032),(.620,.150,.044),90,26,200,160,.06,.40,.50,.0,8,0,.4); c=d['col']; u,hb=beam_h(t); g=t.noise(.0085,.0013,.4,1,45); f=t.noise(.0026,.0005,.2,1,45); cl=.35*t.crumb(.30,3.2)+.75*t.noise(.20,.006,.85,1,8)+.9*t.noise(.75,.12,1.1,1,3); along_=t.noise(1.1,.16,1.2,1,2.2); film=.16+.80*smooth(-2.3,.55,.55*cl+1.0*along_+.5*(hb-.3)+.45); br=rgb(mix(A(.160,.103,.042),A(.240,.160,.068),smooth(-1.4,1.4,t.noise(.16,.006,.7,1,6))),1+.06*g+.03*f); c=mix(c,br,film*.90)
    c=mix(c,rgb(A(.098,.096,.038),1+.06*g),.55*smooth(.50,1.02,hb+.10*t.noise(.20,.02,.8,1,2))*smooth(-1.,1.2,t.noise(.5,.06,.8,1,3))); sc=t.lines(26,.060,.0006,.05,.005,None,up=2); c=mix(c,A(.330,.190,.085),sc*.45); ble=smooth(.5,2.0,t.noise(.016,.0016,.6,1,55)+.8*t.noise(.45,.06,.9,1,4)); c=mix(c,A(.430,.240,.110),ble*.50); spl=smooth(1.2,2.3,t.crumb(.20,1.3)+.4*hb); c=mix(c,A(.070,.050,.024),spl*.22);  lo=smooth(.10,.0,hb); c=mix(c,A(.300,.110,.036),lo*.35); d.update(col=c,h=d['h']+.016*g*film,rough=np.clip(d['rough']+.14*film,.3,.95)); return d
@layer('shu_flame',1.2,2.4,4096,coat=.0,coat_rough=.3,porous=.30,moss=.2,dirt=.0,micro=.0,macro=.10,vary=1.2,note='an old tie beam: the year rings of the flat-sawn board have come through the thin paint as dark lines; same layout as shu_beam')
def shu_flame(t):
    d=coat(t,(.520,.108,.032),(.590,.140,.046),40,3,40,80,.06,.45,.50,-.5,6,0,.4); c=d['col']; u=t.X; x=np.where(u<.145,(u-.078)/.060,np.where(u<.345,(u-.245)/.085,(u-.60)/.22)); sway=t.noise(.50,.10,1.,1,3.2); ph=3.1*x*x+2.3*sway+.30*t.noise(.09,.018,1.1,1,5)+.02*t.noise(.012,.003,.8,1,4)
    gx,gy=t.slope(ph); g=np.maximum(np.hypot(gx,gy),6.); dist=np.abs(ph-np.round(ph))/g; w=.00085*(1+.5*t.noise(.06,.01,.7,1,4)).clip(.3,2.); ln=smooth(1.35,.55,dist/w); f=ph-np.floor(ph); late=smooth(.35,.98,f)*(1-smooth(.985,1.,f)); hb=np.clip(u/.145,0,1); fib=t.noise(.0026,.0005,.2,1,40)
    c=mix(c,rgb(A(.330,.095,.042),1+.08*fib),late*.34); c=mix(c,A(.060,.040,.020),ln*(.25+.60*smooth(-.9,1.2,t.noise(.22,.03,.8,1,3)))*smooth(-1.3,-.2,t.noise(.14,.02,.7,1,3))); c=mix(c,A(.300,.125,.045),.40*smooth(-.6,1.8,t.noise(.55,.12,1.,1,5)+hb-.5)); d.update(col=c,h=d['h']-.10*ln,rough=np.clip(d['rough']+.10*ln+.05*late,.2,.95)); return d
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
@layer('sumi_foot',.48,1.2,2048,coat=.0,ior=1.30,porous=.15,moss=.0,dirt=.0,micro=.0,macro=.4,vary=.3,note='v = height above the soil in metres; what hangs over the top of the picture lies below the soil')
def sumi_foot(t):
    """foot of the small torii: satin black paint straight on the round post, faint strokes of the brush, grey scratches, dust and splashed earth low down"""
    z=np.where(t.Y<.9,t.Y,t.Y-t.h); facet=t.noise(.05,.02,1.6,1,30); g=t.noise(.010,.0016,.4,1,40); b,lap,st=bristles(t,.045,.45,.0030); wa=(.0025*t.noise(.09,.02,1.1,1,3),0*b); op=cracks(t,26,.16,.0005,wa); s1=t.lines(34,.040,.0003,.05,.004,None); s2=t.lines(26,.060,.0003,.03,.005,np.pi/2,.25); m=smooth(.3,1.5,t.noise(.13,.02,.8)); scr=np.clip((s1+s2)*(.25+.75*m),0,1); scuff=smooth(1.7,3.,t.crumb(.07,2.)+.5*t.noise(.3,.05)); dust=smooth(-.5,2.6,t.crumb(.16,3.))
    c=rgb(A(.0036,.0039,.0050),1+.14*st+.12*b); c=mix(c,A(.024,.023,.022),.34*dust+.34*scuff); c=mix(c,A(.105,.103,.100),scr*.42); c=mix(c,A(.0030,.0026,.0024),op*.8)
    low=smooth(.16,-.01,z+.012*t.noise(.05,.006,.6)); film=smooth(.55,1.55,1.45*low+.34*t.crumb(.04)); lim=np.clip(smooth(.40,.0,z)**1.7,0,1); d1,v1=t.spots(36000,.0004,.0020,1.6,.3,lim); d2,v2=t.spots(420,.0012,.0045,1.5,.5,lim**2); dots=smooth(.15,.55,np.maximum(d1,d2)); soil_=np.clip(np.maximum(film*.80,dots*.62),0,1); sand=t.noise(.0016,.0005,.15); mud=rgb(mix(A(.034,.027,.021),A(.064,.052,.040),np.clip(.5+.35*sand+.3*(v1-.5)*dots,0,1)),1+.10*sand); c=mix(c,mud,soil_); c=mix(c,A(.050,.046,.040),.34*low*(1-soil_)); gr=smooth(.5,1.9,t.crumb(.05)+.9)*np.exp(-((z-.055)/.030)**2)*smooth(-.3,1.2,t.noise(.10,.02,.7)); c=mix(c,rgb(A(.036,.046,.020),1+.2*sand),gr*.35)
    h=.16*facet+.035*t.noise(.016,.004,.8,1,9)+.010*b+.012*lap+.010*g-.25*op-.02*scr+.14*film*(1+.35*sand)+.13*np.maximum(d1,d2*1.4); tar=smooth(-.5,1.5,t.crumb(.11,2.6)+.5*st); ro=.235+.05*t.noise(.10,.006,.5,1,3)+.03*b+.05*st+.10*dust+.14*scuff+.10*scr+.20*tar; return dict(col=c,h=h,rough=np.clip(mix(ro,.90+.04*sand,np.maximum(soil_,gr*.5)),.26,.97))
