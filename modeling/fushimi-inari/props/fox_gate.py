"""The fox with the key as it really sits at the gate: measured from photographs (front quarter and side), in metres. Looks to -y, its right side (-x) to those who arrive. z=0 is the top of its stand."""
import fox as FX
from fox import *
XM=-.003      # the middle line of the body
_m={}
def li(n,pts,sq=None):
    if n not in _m: _m[n]=Limb(pts,sq)
    return _m[n]
HEAD=dict(pos=(-.145,-.305,1.034),yaw=-52.,pitch=28.4,roll=-7.9)
def hframe(o=None): h=dict(HEAD,**(o or {}).get('head',{})); return rot('z',h['yaw'])@rot('x',h['pitch'])@rot('y',h['roll']),A(*h['pos'])
def ear2(q):
    """broad ear, thick behind; the cup lies behind a rim that comes up from the cheek"""
    b0=A(.073,.050,.022); ax=unit(A(.13,.15,1.)); op=unit(A(.20,-.98,.0)); op=unit(op-ax*(op@ax)); wd=np.cross(ax,op); r=q-b0; a=r@ax/.185; b=r@wd; c=r@op; t=np.clip(a,0,1)
    w=.074*np.sin(np.pi*np.clip(.26+.74*t,0,1))**.80*(1-.22*t*t)+.0015; th=.042*(1-t)**.5+.003; lo_=sst(-.55,.03,a); w=w*(.50+.50*lo_); th=th*(.10+.90*lo_); c=c+.020*t*t+1.8*b*b; k=np.sqrt((b/w)**2+(c/th)**2); d=(k-1)*np.minimum(w,th)*.9; d=np.maximum(d,(a-1)*.2); d=np.maximum(d,(-a-.35)*.2)
    lim=sst(.10,.26,a)*sst(.97,.72,a); wi=w*.80+1e-4; ti=th*1.25; k2=np.sqrt((b/wi)**2+((c-th*(1.9-.95*lim))/ti)**2); h=np.maximum((k2-1)*np.minimum(wi,ti)*.9,(.10-a-.13*b/.07)*.19); fur=.0034*np.sin(b/w*9+2.*np.sin(a*4))*sst(1.,.6,a)*sst(.14,.30,a); return d,h+fur*lim
E1=unit(A(.57,.76,.25)); EN=unit(A(.62,-.76,.16)); E1=unit(E1-EN*(E1@EN)); E2=np.cross(EN,E1); E2=E2 if E2[2]>0 else -E2
_PK=(A(-.01,0.,.018,.032,.042,.052,.066,.080,.095,.13),A(.0175,.0170,.0125,.0095,.0150,.0230,.0305,.0408,.0530,.0870))
def peak(x):      # lower edge of the brow: height over the distance from the middle; low beside the bridge, then a hook up over the eye
    from scipy.interpolate import PchipInterpolator as PI
    return PI(*_PK)(np.clip(x,-.01,.13))
def boxy(q,a,b,w0,w1):
    """blunt box with soft edges along a line; half width and half height at both ends"""
    e=b-a; l=L(e); e=e/l; r=q-a; t=r@e; up=unit(A(0,0,1.)-e*e[2]); u=np.abs(r[:,0]); v=np.abs(r@up); k=np.clip(t/l,0,1); w=w0[0]+(w1[0]-w0[0])*k; g=w0[1]+(w1[1]-w0[1])*k; d=((u/w)**3.1+(v/g)**3.1+1e-9)**(1/3.1); return np.maximum((d-1)*np.minimum(w,g)*.92,np.maximum(-t-.05,t-l-.03))
def skull2(q):
    """big round brain case; the forehead hangs over the eyes like the peak of a cap; blunt box of a muzzle"""
    f,h,ax=-q[:,1],q[:,2],q[:,0]; d=ell(q,U(-.010,0,.012),(.097,.108,.100)); d=smin(d,ell(q,U(.004,.064,-.026),(.053,.076,.070),rot('z',-14)),.045)      # brain case, cheeks
    mu=smax(boxy(q,A(*U(.045,0,-.008)),A(*U(.190,0,-.104)),(.0580,.0530),(.0430,.0350)),(f-.2110-.85*(h+.078))*.74,.015); mu=smax(mu,(h+.66*(f-.10)-.0135)*.83,.015); d=smin(d,mu,.030)
    d=smin(d,path(q,[U(.095,.033,-.060),U(.145,.031,-.086),U(.178,.021,-.096)],[.027,.025,.022],.004),.016); d=smin(d,cap(q,U(.090,.054,-.022),U(.010,.092,.004),.019,.022),.03)
    d=cut(d,ell(q,U(.126,.062,.000),(.036,.046,.030),rot('z',-20)),.016)      # socket
    top=smax(ell(q,U(.006,0,.020),(.108,.112,.094)),(peak(ax)-h)*.72,.012); return smin(d,top,.007)
_e={}
def eye2():
    if not _e: t=np.linspace(-.06,.08,600)[:,None]; p=A(*U(.074,.060,.010))+EN*t; d=skull2(p); _e['c']=p[np.flatnonzero(d>0)[0]]
    return _e['c']
def head2(p,o):
    x=p[:,0]+.0075*sst(.07,.20,-p[:,1]); q=np.c_[soft(x*(1+.15*sst(-.01,.03,x))*(1-.09*sst(-.01,-.05,x)*sst(-.05,0.,p[:,2])),.004),p[:,1:]]; f=-p[:,1]; h=p[:,2]; ax=q[:,0]; d=skull2(q); C=eye2()
    ph_=peak(ax); d=groove(d,(h-ph_-.016-.10*np.clip(ax-.03,0,1))*.8+9*((ax<.022)|(f<.0)),.0018*sst(.030,.050,ax),.0040)      # second line over the brow
    d=smin(d,ell(q,U(.1990,0,-.0840),(.0250,.0135,.0150)),.006)      # nose
    gp=np.radians(o.get('gape',3.)); c,s=np.cos(gp),np.sin(gp); j0=A(*U(.045,0,-.060)); r=q-j0; r=np.c_[r[:,0],r[:,1]*c+r[:,2]*s,-r[:,1]*s+r[:,2]*c]+j0; fr=-r[:,1]; hr=r[:,2]
    jaw=li('jw',[(*U(-.01,0,-.066),.050),(*U(.050,0,-.088),.043),(*U(.100,0,-.103),.036),(*U(.136,0,-.115),.029),(*U(.150,0,-.119),.021)],((0,0,1),.9))(r); jaw=smin(jaw,li('jw2',[(*U(-.01,.052,-.054),.036),(*U(.045,.042,-.078),.032),(*U(.095,.031,-.095),.028),(*U(.134,.016,-.111),.021)])(r),.016); jaw=smax(jaw,(hr+.062+.34*(fr-.05))*.92-.006*sst(.10,.055,fr),.006)
    cn_=sst(.110,.075,f); u_=smax(d,-(h+.0670+.32*(f-.05))*.94,.008); d=np.where(f>.065,d*(1-sst(.065,.095,f))+u_*sst(.065,.095,f),d); d=smin(d,jaw,.003+.026*cn_)
    for fx,xx,l,r0 in ((.152,.021,.026,.0062),(.134,.026,.011,.0060),(.118,.029,.011,.0060)): d=smin(d,cap(q,U(fx,xx*.8,-.064-.32*(fx-.05)),U(fx-.012*l/.026,xx*.8,-.065-.32*(fx-.05)-l),r0,.0014),.002)
    d=smin(d,path(q,[U(.082,.056,-.040),U(.100,.053,-.060),U(.103,.048,-.084),U(.090,.044,-.104)],[.008,.0095,.0095,.007],.004),.009)      # folds of the lip at the corner of the mouth
    d=groove(d,np.maximum(path(q,[U(.088,.066,-.034),U(.114,.062,-.054),U(.117,.055,-.082)],[.0006]*3),0),.0035,.0035)
    # combed rim of the jaw, strokes over the forehead
    st=sst(.088,.055,f)*sst(-.085,-.055,f)*sst(.050,.066,ax)*sst(.020,-.010,h)*sst(-.130,-.105,h); d=d+.0023*st*np.clip(.75+.5*vn(p,77,.022),.2,1.3)*(np.abs(np.sin((ax*.3+f)*300+2.6*np.sin(h*42)+1.1*vn(p,78,.03)))**.7-.5)
    for i in range(5): d=groove(d,np.maximum(path(q,[U(-.030-.010*i,.100-.004*i,-.030+.006*i),U(-.055-.012*i,.108-.006*i,-.052+.004*i),U(-.070-.010*i,.104-.008*i,-.082+.002*i)],[.0006]*3),0),.0040,.0036)
    fan=np.arctan2(x,.150-f); ft=sst(.030,.050,h)*sst(.105,.080,f)*sst(-.060,-.010,f); bt=sst(.004,.016,h-ph_)*sst(.075,.050,h)*sst(.020,.045,f); d=groove(d,path(q,[U(.074,.058,.031),U(.045,.078,.046),U(.006,.083,.060),U(-.040,.072,.070)],[.0005]*4),.0026,.0032); mm=sst(.008,-.014,f)*sst(-.078,-.060,f)*sst(-.020,-.030,h)*sst(-.092,-.078,h)*sst(.070,.085,ax); d=d+.0042*mm*(np.abs(np.sin(np.pi*(h-26*(f+.040)**2)/.0095))**.8-.5); ft=ft*sst(.085,.062,ax); d=d-.0019*ft*(np.abs(np.sin(fan*13))**.6-.5)-.0012*bt*(np.abs(np.sin(ax*190+14*(h-ph_)))**.6-.5)
    v=q-C; B=np.stack([E1,E2,EN],1); near=(np.abs(v@E1)<.062)&(np.abs(v@E2)<.040)&(np.abs(v@EN)<.045)
    d=np.where(near,cut(d,ell(q,C+EN*.002+E2*.001,(.0390,.0150,.0190),B),.0025),d); d=np.where(near,smin(d,path(q,[C-E1*.034+E2*.001+EN*.000,C-E1*.014+E2*.0125+EN*.0005,C+E1*.012+E2*.0140-EN*.0015,C+E1*.034+E2*.006-EN*.006],[.0022,.0030,.0030,.0020]),.002),d)
    bl=ell(q,C-EN*.0145-E1*.001,(.0200,.0135,.0140),B); ir=np.hypot(v@E1+.004,v@E2+.001); bl=bl-.0007*sst(.0092,.0078,ir)+.0016*sst(.0044,.0026,ir); d=np.where(near,np.minimum(d,bl),d)
    d=cut(d,path(q,[U(.2275,.0085,-.0870),U(.221,.0165,-.0850),U(.211,.0235,-.0850)],[.0024,.0030,.0018],.002),.003); d=groove(d,np.hypot(x,np.maximum(np.abs(h+.114)-.012,0))+9*(f<.180),.0030,.0024)
    e,hol=ear2(np.c_[soft(x-.009+.014*(x<0),.004),p[:,1],h+.016*(x<0)]); d=smin(d,e,.022); d=smin(d,path(q,[U(.170,.040,-.078),U(.176,.040,-.094),U(.164,.031,-.110),U(.148,.022,-.117)],[.0035,.0045,.0045,.0030],.003),.003); return smax(d,-hol,.005)
LEGS={1:[(.146,-.196,.392,.0560),(.140,-.205,.345,.0560),(.130,-.226,.270,.0500),(.122,-.262,.190,.0385),(.119,-.300,.095,.0320),(.119,-.313,.040,.0365)],-1:[(-.157,-.190,.392,.0550),(-.153,-.198,.345,.0550),(-.145,-.215,.270,.0495),(-.136,-.245,.190,.0390),(-.125,-.279,.095,.0325),(-.122,-.290,.040,.0370)]}
PAW={1:(.337,.124),-1:(.314,-.112)}
TAILG=[(XM,.245,.070,.045),(XM,.330,.035,.046),(XM,.395,.090,.048),(XM,.408,.190,.056),(XM,.385,.320,.074),(XM,.345,.450,.104),(XM,.330,.560,.118),(XM,.345,.680,.100),(XM,.362,.790,.052),(XM,.352,.875,.004)]
def body2(p,o):
    d=li('tr',[(XM,.205,.085,.120),(XM,.190,.190,.168),(XM-.007,.134,.330,.191),(XM-.022,.056,.460,.200),(XM-.002,-.034,.570,.200),(XM+.032,-.116,.670,.178),(XM+.036,-.185,.770,.1420),(XM-.008,-.232,.870,.1180),(XM-.080,-.275,.970,.100)],((0,1,0),.84))(p)
    d=smin(d,ell(p,(XM,-.090,.520),(.150,.118,.165),rot('x',12)),.06); k=.018
    for s in (1,-1):
        X=XM+s*.158; m=ell(p,(X-s*(.016 if s<0 else .004),-.110,.560),(.072,.095,.150),rot('x',-14)); m=smin(m,ell(p,(X+s*.009,-.128,.474),(.073,.083,.092)),.05); l=li('lg%d'%s,LEGS[s])(p); a,b=LEGS[s][4],PAW[s]; l=smin(l,ell(p,(a[0],a[1]+.006,a[2]+.030),(.0375,.0400,.055)),.05); m=smin(m,l,.006); m=smin(m,li('eb%d'%s,[(X,-.120,.430,.034),(X-s*.004,-.098,.385,.031),(X-s*.006,-.098,.345,.020)])(p),.03)
        pw=paw(p,b,1.62,.05*s); e0,e1,e2,e3=[A(*q_[:3]) for q_ in (LEGS[s][1],LEGS[s][2],LEGS[s][3],LEGS[s][4])]; fr=A(s*.30,-1.,.0); fr=fr/L(fr); m=smin(m,path(p,[e0+fr*.048,e1+fr*.044,e2+fr*.0335,e3+fr*.0270],[.0085,.0095,.0085,.0070]),.013); m=smin(m,ell(p,e3+A(0,.004,.008),(.0325,.0335,.024)),.016); m=groove(m,path(p,[e1+A(s*.047,-.020,-.01),e2+A(s*.034,-.018,0),e3+A(s*.028,-.014,.01)],[.0005]*3),.0045,.0045); d=smin(d,smin(m,pw,.014),.020)
        for z0 in (.33,.355,.38): d=groove(d,np.maximum(cap(p,(X+s*.055,-.095,z0),(X+s*.062,-.125,z0+.012),.0006),0),.003,.0034)
    for s in (1,-1):
        X=XM+s*.150; t=ell(p,(X-s*.004,.140,.195),(.053,.092,.135),rot('x',14)); up=.125 if s>0 else 0.; ox=.000 if s>0 else .016; t=smin(t,li('kn%d'%s,[(X+s*(.068+ox),.002-up*.3,.292+up,.0300),(X+s*(.064+ox),.035,.240+up*.8,.0430),(X+s*.034,.110,.140,.0420),(X-s*.006,.195,.055,.0340)])(p),.030); t=smin(t,ell(p,(X+s*(.066+ox),-.006-up*.3,.298+up),(.027,.030,.032)),.010); t=groove(t,np.maximum(path(p,[(X+s*(.040+ox),.000-up*.3,.315+up),(X+s*(.046+ox),.012-up*.3,.270+up),(X+s*(.064+ox),.022-up*.3,.245+up)],[.0006]*3),0),.0060,.0065)
        _,tt,e,v=_m['kn%d'%s](p,True); side=e[:,1]*v[:,2]-e[:,2]*v[:,1]; w=sst(.02,.2,tt)*sst(1.,.8,tt)*(e[:,0]*s>-.01); t=t+.0036*w*sum(np.exp(-((side-c0-.014*np.sin(tt*3.))/.0036)**2) for c0 in (-.030,-.012,.006,.024)); d=smin(d,t,.016)
        f=path(p,[(X-s*.014,.205,.045),(X-s*.010,.080,.042),(X-s*.006,-.005,.043)],[.040,.038,.037],.008); f=smin(f,paw(p,(.040,X-s*.006),1.45,.08*s),.015); d=smin(d,f,.010)
    return d
def tail2(p):
    d,s,e,v=li('tl',TAILG,((1,0,0),.80))(p,True); rr=_m['tl'].r(s); side=e[:,1]*v[:,2]-e[:,2]*v[:,1]; ang=np.arctan2(e[:,0],side); w=ang*2.5+2.2*(s-.5); return d+.005*sst(.4,.7,s)*np.exp(-(np.abs(np.sin(w))/.22)**2)
def field2(p,o):
    d=smin(body2(p,o),tail2(p),.016); R_,H=hframe(o); near=L(p-H)<.40
    if near.any():
        d[near]=smin(d[near],head2((p[near]-H)@R_,o),.045)
        if not o: a,b=A(*KEY['a']),A(*KEY['b']); D=unit(b-a); r=p[near]-a; s=r@D; rr=L(r-s[:,None]*D); d[near]=smax(d[near],np.where((s>.02)&(s<.215),np.interp(s,[.05,.11,.125,.172,.186,.215],[.0236,.0242,.0318,.0318,.0262,.0250])-rr,-.05),.0015)
    return np.maximum(d,-p[:,2]-.004)
LO2,HI2=(-.44,-.60,-.008),(.28,.50,1.30)
def sculpt2(o,cell=.009,head_cell=None,targets=(None,None)):
    f=lambda p:field2(p,o)
    if head_cell is None: return mesh(f,LO2,HI2,cell,targets[0])
    zc=.840; a=mesh(f,LO2,HI2,cell,targets[0],mask=lambda y,z:~((z>zc+.5*cell)&(y<.06))); b=mesh(f,(-.44,-.60,zc),(.20,.06,1.30),head_cell,targets[1]); return np.r_[a[0],b[0]],np.r_[a[1],b[1]+len(a[0])],np.r_[a[2],b[2]]
KEY=dict(a=(-.2651,-.2553,.9008),b=(0.0072, -0.5651, 0.9131),turn=148.,wide=.0300,foot=.0125)      # knob end and bit end of the key
def key2(m,o=None,mat='bronze',tint=(1,1,1),S=1.):
    """store-house key as thick as a wrist: knob, drum, collar; then a flat bit with a long sunk slot. A cord with a tassel hangs from the knob"""
    a,b=A(*KEY['a']),A(*KEY['b']); D=unit(b-a); Ln=np.linalg.norm(b-a); up=A(0,0,1.); V=unit(up-D*(up@D)); N=np.cross(D,V); th=np.radians(KEY.get('turn',176.)); V,N=V*np.cos(th)+N*np.sin(th),N*np.cos(th)-V*np.sin(th); q=Mesh(); K=dict(mat=mat,tint=tint); MF=lambda s_:frame(a+D*s_,N,np.cross(D,N),D)
    lathe(q,[(0,0),(.017,.0008),(.0215,.004),(.0228,.009),(.0222,.040),(.0240,.043),(.0240,.050),(.0205,.053),(.0200,.085),(.0215,.120),(.0266,.1255),(.0298,.1300),(.0300,.1480),(.0276,.1500),(.0276,.1525),(.0300,.1545),(.0300,.1650),(.0262,.1700),(.0225,.172),(.0225,.186),(.0240,.189),(.0240,.200),(.0230,.206),(.014,.207),(0,.207)],mat,M=MF(0),n=40,tint=tint)
    l0,wd,w0,sw=.200,KEY.get('wide',.0285),KEY.get('foot',.0150),KEY.get('slot',.0130); e_=Ln-l0; ws=((.078,.138),(.149,e_-.019)); h=lambda y:w0+(wd-w0)*sst(.035,.105,y)      # bit: a flat broad frame with two windows; seen from the steps almost edge-on, by the sun from its flat side
    yy=np.r_[0,np.linspace(.035,.105,8),e_]; bar=shapely.Polygon([(h(y),y) for y in yy]+[(-h(y),y) for y in yy[::-1]]); win=[shapely.Polygon([(-h(a_)+.0105,a_),(h(a_)-.0105,a_),(h(b_)-.0115,b_),(-h(b_)+.0115,b_)]).buffer(-.002).buffer(.002) for a_,b_ in ws]; M0=frame(a+D*l0,V,D,np.cross(V,D))      # plate coordinates: across, along, thickness
    plate(q,bar.difference(unary_union(win)),.0165,mat,bev=.0025,M=M0@move(0,0,-.00825),tint=tint); plate(q,box(-wd-.0015,e_-.0150,wd+.0015,e_+.001),.0230,mat,bev=.003,M=M0@move(0,0,-.0115),tint=tint)
    tassel2(q,a+D*.003-A(0,0,.0270)); m.join(q)
def tassel2(q,e,cord=(.10,.085,.07),hair=(.41,.42,.45)):
    """cord, a flat bow of loops, a long thin tassel whose threads have come apart a little"""
    dn=A(0,0,-1.); R=np.random.default_rng(11); side=unit(A(.94,-.34,0)); deep=np.cross(dn,side); k=dict(mat='rope',tint=cord); c=lambda a,b,d=0.:e+side*a+dn*b+deep*d
    t=np.linspace(0,2*np.pi,17); tube(q,np.array([c(.0075*np.sin(x),.010+.012*(1-np.cos(x))-.012) for x in t]),.0016,n=8,ends=False,**k); tube(q,curve([c(0,.012),c(.001,.045),c(0,.076)],8),.0024,n=8,**k); tube(q,curve([c(.002,.012),c(.0035,.04),c(.002,.076)],8),.0017,n=7,**k)
    for s in (-1,1):      # two loops each side, tight little knots between them
        for h,l,d in (((.080,.034,.004),(.085,.027,-.003)) if s>0 else ((.088,.027,.003),(.092,.021,-.004))): up_=-.016*s; tube(q,curve([c(0,.082),c(s*l*.45,h-.008+up_*.55,d),c(s*l*.95,h-.007+up_*1.25,d),c(s*l*1.08,h+.002+up_*1.25,d),c(s*l*.55,h+.005+up_*.45,d),c(0,.087)],22),.0016,n=7,**k)
        tube(q,curve([c(0,.086),c(s*.006,.100),c(s*.010,.118)],8),.0017,n=6,**k)
    lathe(q,[(.006*np.cos(x),.008*np.sin(x)) for x in np.linspace(-np.pi/2,np.pi/2,9)],'rope',at=c(0,.084),n=12,crease=90,tint=cord)
    for h in (.112,.118,.124): tube(q,np.array([c(.0085*np.cos(x),h,.0085*np.sin(x)) for x in t]),.0024,n=7,ends=False,**k)
    for i in range(440):      # a hank of thread laid over the cord: flat top, falls apart in two
        g=1 if i%5<3 else -1; w0=(.0088 if g>0 else -.0095)+R.normal(0,.0046); dp=R.normal(0,.0050); top_=.1265+(.000 if g>0 else .004)+R.normal(0,.0008); l=R.uniform(.128,.165) if R.random()>.12 else R.uniform(.08,.12); tone=R.choice([.35,.7,1.1,1.5,1.9])*R.uniform(.85,1.15); fan=(w0/.014)*.0065+R.normal(0,.0035)-.004; wind=(R.uniform(.018,.060) if (g>0 and i%17==0) else 0.); wv=R.normal(0,.0016,2)
        tube(q,curve([c(w0*.35,top_-.004,dp*.5),c(w0*.95,top_,dp),c(w0+fan*.12,top_+l*.22,dp),c(w0+fan*.45+wv[0]+wind*.35,top_+l*.55,dp*1.3),c(w0+fan+wv[0]*2+wind,top_+l*(1-.10*(wind>0)),dp*1.7+wv[1])],9),.00062,n=4,mat='rope',tint=np.array(hair)*tone,ends=False)
# ---- bib: stiff cotton, a wide white band, few folds
COL=dict(c=(-.026,-.240,.895),tilt=.34,roll=.41,w=.053,turn=-20.)
def ring2(f,th,off,z=0.):
    k=COL; c=A(*k['c']); e1=unit(A(0,-1,-k['tilt'])); e2=unit(A(1,0,k['roll'])); ax=unit(np.cross(e1,e2)*-1); ax=ax if ax[2]>0 else -ax; th=np.asarray(th)+np.radians(k['turn']); d=np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2; r=np.full(len(th),.03)
    for _ in range(80): r=r+np.maximum(-f(c+ax*z+d*r[:,None]),-.012)*.7
    return c+ax*z+d*(r+off)[:,None],d,ax
def bib2(o,half=(-1.14,1.36),drop=.222,nu=170,nv=60,seed=4,flare=((-1.3,.102),(-1.1,.094),(-.8,.086),(0.,.078),(.8,.064),(1.5,.062)),gather=.0070):
    """stiff cotton skirt: hangs from the band, stands off the chest, soft box pleats that open towards the hem. Returns points (rows from the band down) and the distance to the figure"""
    from scipy.ndimage import map_coordinates; f=lambda p:field2(p,o); lo,hi=A(-.34,-.60,.40),A(.32,.14,1.06); h=.008; n=np.ceil((hi-lo)/h).astype(int); ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); V=run(f,G).reshape(n); gr=np.stack(np.gradient(V,h),0)
    smp=lambda q:map_coordinates(V,((q-lo)/h).T,order=1,mode='nearest'); nor=lambda q:unit(np.stack([map_coordinates(gr[i],((q-lo)/h).T,order=1,mode='nearest') for i in range(3)],-1)); R=np.random.default_rng(seed); w=COL['w']
    th=np.linspace(half[0],half[1],nu); top,out,axn=ring2(smp,th,.0050,-w*.36); fl=np.interp(th,*np.array(flare).T); u=np.linspace(0,1,nu); t=np.linspace(0,1,nv)[:,None]; oh=unit(out*A(1,1,0)+A(0,0,1e-6)); tg=unit(np.gradient(top,axis=0))
    pl=np.zeros(nu)      # pleats: a flat crown, a quick fold, a flat crown again; between them long lazy waves
    for c,s_,a in ((.13,.018,1.),(.305,.020,-.8),(.47,.016,1.),(.655,.022,-.9),(.80,.017,.9),(.92,.015,-.6)): pl+=a*np.tanh((u-c)/s_)*np.exp(-((u-c)/.085)**2)
    lazy=sum(a*np.sin(2*np.pi*(k_*u+q)) for a,k_,q in zip((.55,.45,.25),(2.2,3.7,6.1),R.uniform(0,1,3))); hem=.0055*np.sin(2*np.pi*(2.6*u+.15))+.0025*np.sin(2*np.pi*(5.3*u+.6))
    sw=np.sin(t*np.pi*.5); P=top[None]+oh[None]*(fl*(t**1.12))[...,None]+oh[None]*(gather*(.25+.9*t**1.1)*pl*sst(0,.10,t)+.011*t**1.3*lazy)[...,None]+tg[None]*(.006*t*np.gradient(pl)[None]*8)[...,None]-A(0,0,1.)*(t*(np.sqrt(np.maximum((drop+.018*(1-u))**2-(fl*.9)**2,1e-4))+hem*t+.018*t*np.exp(-((u-.45)/.25)**2)))[...,None]; P+=.0018*np.stack([vn(P.reshape(-1,3),300+i,.045) for i in range(3)],-1).reshape(P.shape)*t[...,None]
    for _ in range(3): q=P[1:].reshape(-1,3); d=smp(q); m=d<.006; q[m]+=nor(q[m])*(.006-d[m])[:,None]; P[1:]=q.reshape(nv-1,nu,3)
    return P,smp
def neckband(m,smp,mat='cloth_white',tint=(1,1,1)):
    """wide band of white cotton, sewn double, with the two signs; its ends hang down behind"""
    w=COL['w']; n=121; tb=np.linspace(0,2*np.pi,n); a=np.linspace(0,2*np.pi,29); rows=[]
    for u in a:
        cu,su=np.cos(u),np.sin(u); y=np.sign(su)*np.abs(su)**.75*w/2; z=np.sign(cu)*np.abs(cu)**.4*.0026; c,o,ax=ring2(smp,tb,.0080+z,y*.0); c0,o0,ax=ring2(smp,tb,.0080+z,y); rows.append(c0+ax*(.0016*np.sin(tb*3+1)+.0010*np.sin(tb*7))[:,None]+o0*(.0011*np.sin(tb*5+y*60)+.0008*np.sin(tb*13))[:,None])
    P=np.array(rows); N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); s=np.sign((N[0]*o0).sum()); N=N*s; N[:,0]=N[:,-1]=unit(N[:,0]+N[:,-1]); N[0]=N[-1]=unit(N[0]+N[-1]); T=grid_tri(*P.shape[:2]); T=T if s>0 else T[:,::-1]; Ls=np.r_[0,np.cumsum(L(np.diff(P[0],axis=0)))]; m.add('solid',P.reshape(-1,3),T,np.stack([np.broadcast_to(Ls,P.shape[:2]),np.broadcast_to(a[:,None]*.012,P.shape[:2])],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tint)
    k=np.radians(KEYB['sign']); t=np.linspace(-.60,.58,33)+k; it=sheet_items()['bib']['uv']; rows=[ring2(smp,t,.0128,w*y) for y in np.linspace(-.47,.40,9)]; Q=np.stack([r[0] for r in rows]); O=np.stack([r[1] for r in rows]); s=np.linspace(0,1,33); dv=it[3]-it[1]; uv=np.stack([np.stack([it[0]+(it[2]-it[0])*s,np.full(33,v)],-1) for v in np.linspace(it[1]+dv*.10,it[3],9)]); m.add('sign',Q.reshape(-1,3),grid_tri(9,33),uv.reshape(-1,2),'props',nrm=O.reshape(-1,3))
KEYB=dict(sign=-10.)
