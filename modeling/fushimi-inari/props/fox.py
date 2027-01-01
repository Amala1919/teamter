"""The guardian foxes. Sculpted as a distance field in units of the height to the ear tips (=1): u forwards, x to the side, z up.
Order of work: side view (spine, legs, tail), front view (shoulders, haunches), then the head in its own frame, then the chisel: eyes, lids, nostrils, lips, ears, toes, tail grooves."""
from sdf import *
U=lambda u,x,z:(x,-u,z)      # sculptor's measures -> space (the fox looks to -y)
def rot(ax,deg): return turn(ax,deg)[:3,:3]
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def soft(x,e=.004): return np.sqrt(x*x+e*e)
# ------------------------------------------------------------------ head: f forwards, x side, h up; origin = middle of the brain case
def ear(q,o):
    """broad leaf-shaped ear with a deep cup. q folded to the positive side; returns the ear and its hollow"""
    b0=A(.0440,.016,.024); ax=unit(A(.40,.04,1.)); op=unit(A(.46,-.89,.0)); op=unit(op-ax*(op@ax)); wd=np.cross(ax,op); r=q-b0; a=r@ax/.134; b=r@wd; c=r@op      # axis, direction of the opening (forwards, a little out), width
    t=np.clip(a,0,1); w=.0455*np.sin(np.pi*np.clip(.20+.80*t,0,1))**.72*(1-.30*t*t)+.0010; th=.0200*(1-t)**.55+.0014; c=c+.014*t*t+3.2*b*b
    k=np.sqrt((b/w)**2+(c/th)**2); d=(k-1)*np.minimum(w,th)*.9; d=np.maximum(d,(a-1)*.13); d=np.maximum(d,(-a-.14)*.13)
    lim=sst(.02,.14,a)*sst(.97,.68,a); wi=w*.78+1e-4; ti=th*1.10; k2=np.sqrt((b/wi)**2+((c-th*(1.9-1.0*lim))/ti)**2); h=np.maximum((k2-1)*np.minimum(wi,ti)*.9,(.035-a)*.13)
    fold=.0034*np.exp(-((b/w+.34-.30*t)/.15)**2)*sst(.62,.12,a); fur=.0010*np.sin(b/w*7+2.0*np.sin(a*4)); return d,h+(fur+fold)*lim
def skull(q,f,h):
    """head without mouth, eyes and ears"""
    d=ell(q,U(-.006,0,.002),(.0640,.076,.0540))                                   # brain case
    d=smin(d,ell(q,U(.032,0,.0105),(.0430,.048,.0345),rot('x',17)),.026)          # forehead running down to the nose
    d=smin(d,ell(q,U(.006,.043,-.016),(.0330,.048,.0360),rot('z',-16)),.030)      # cheeks
    d=smin(d,cap(q,U(.050,0,-.014),U(.1430,0,-.0255),.0350,.0188,((0,0,1),.92)),.030)      # upper jaw
    d=smin(d,cap(q,U(.060,0,.0070),U(.1380,0,-.0115),.0135,.0088),.014)           # bridge of the nose
    d=smin(d,path(q,[U(.078,.0180,-.0325),U(.112,.0118,-.0330),U(.1360,.0072,-.0335)],[.0130,.0125,.0115],.004),.012)     # lips with the whisker pads
    d=smin(d,cap(q,U(.062,.034,-.020),U(.008,.060,-.002),.0110,.0120),.018)       # cheek bone
    return cut(d,ell(q,U(.086,.0430,.0060),(.0170,.0320,.0130),rot('z',-20)),.018)      # hollow before the eye
E_N=unit(A(.66,-.70,.20)); E_1=unit(A(.62,.52,.44)); E_1=unit(E_1-E_N*(E_1@E_N)); E_2=np.cross(E_N,E_1); E_2=E_2 if E_2[2]>0 else -E_2; _ec={}
def eye():
    """middle of the eye slit on the surface"""
    if not _ec:
        t=np.linspace(-.03,.05,400)[:,None]; p=A(*U(.0500,.0355,.0080))+E_N*t; d=skull(p,-p[:,1],p[:,2]); i=np.flatnonzero(d>0)[0]; _ec['c']=p[i]
    return _ec['c']
def head(p,o):
    """distance of the head; p in the head frame (x, -f, h)"""
    x=p[:,0]; q=np.c_[soft(x,.003),p[:,1:]]; f=-p[:,1]; h=p[:,2]; ax=q[:,0]; gape=np.radians(o.get('gape',0.)); d=skull(q,f,h)
    # brow: one strong line over the eye, from the bridge of the nose up to the ear
    C=eye(); up=E_2; d=smin(d,path(q,[C-E_1*.0310+up*.0050+E_N*.0020,C-E_1*.012+up*.0125+E_N*.0045,C+E_1*.0120+up*.0150+E_N*.0002,C+E_1*.0320+up*.0190-E_N*.0190],[.0048,.0068,.0070,.0045],.006),.0140)
    nose=ell(q,U(.1520,0,-.0165),(.0135,.0115,.0102)); d=smin(d,nose,.0035)
    # lower jaw, turning about its joint; upper and lower only meet behind the corner of the mouth
    c,s=np.cos(gape),np.sin(gape); j0=A(*U(.030,0,-.040)); r=q-j0; r=np.c_[r[:,0],r[:,1]*c+r[:,2]*s,-r[:,1]*s+r[:,2]*c]+j0; fr=-r[:,1]; hr=r[:,2]
    jaw=limb('jaw',[(-.010,0,-.0440,.0260),(.040,0,-.0510,.0200),(.085,0,-.0525,.0145),(.112,0,-.0517,.0112),(.1240,0,-.0500,.0082)],((0,0,1),.90))(r); jaw=smin(jaw,limb('jaw2',[(-.010,.032,-.040,.0210),(.030,.0240,-.0480,.0165),(.070,.0145,-.0510,.0125),(.112,.0060,-.0500,.0092)])(r),.010); jaw=smax(jaw,(hr+.0425-.0035*sst(.075,.045,fr)),.0030)
    corner=sst(.072,.050,f); k=.0012+.014*corner; u_=smax(d,-(h+.0438+.0010*np.sin((f-.06)*60)),.004)*1.; d=np.where(f>.045,d*(1-sst(.045,.060,f))+u_*sst(.045,.060,f),d); d=smin(d,jaw,k)
    if gape>.03:
        for fx,xx,l,r0 in ((.1330,.0100,.0160,.0036),(.1165,.0125,.0062,.0034),(.1050,.0145,.0062,.0036),(.0930,.0165,.0062,.0038)): d=smin(d,cap(q,U(fx,xx,-.0420),U(fx-.002,xx-.0002,-.0425-l),r0,.0007),.0012)
        for fx,xx,l,r0 in ((.1200,.0078,.0130,.0032),(.1060,.0098,.0050,.0032),(.0940,.0115,.0050,.0034)): d=smin(d,cap(r,U(fx,xx,-.0450),U(fx,xx+.0006,-.0430+l),r0,.0007),.0012)
        d=smin(d,path(r,[U(.045,0,-.0450),U(.090,0,-.0415),U(.1200,0,-.0430)],[.0090,.0085,.0060],.01,((0,0,1),.5)),.002); d=groove(d,np.hypot(x,np.maximum(np.abs(hr+.039)-.006,0))+9*((fr<.05)|(fr>.118)|(h<hr-.03)),.0008,.0015)
    else: on=sst(.046,.060,f)*(1-sst(.158,.163,f)); d=groove(d,np.abs(h+.0432),.0022*on,.0014)
    d=groove(d,np.hypot(f-.0555,h+.0425-.0020),.0028*(1 if gape<.03 else .0),.0030)
    # ruff: a raised rim from below the ear round the corner of the jaw, combed with strokes; a fan of strokes over the forehead
    d=smin(d,limb('ruff',[(-.012,.0600,.016,.0060),(-.022,.0590,-.012,.0110),(-.014,.0560,-.044,.0125),(.006,.0450,-.062,.0075),(.024,.0320,-.064,.0015)],((1,.25,0),.62))(q),.011)
    st=sst(.030,.008,f)*sst(-.052,-.030,f)*sst(.030,.040,ax)*sst(.024,.008,h)*sst(-.090,-.070,h); ph=np.arctan2(h-.000,f-.070); d=d+.0019*st*(np.abs(np.sin(ph*30+1.0*np.sin(f*70)))**.6-.55)
    fan=np.arctan2(x,.098-f); ft=sst(.026,.036,h)*sst(.066,.050,f)*sst(-.030,.000,f)*sst(.95,.70,np.abs(fan)); d=d-.0019*ft*(np.abs(np.sin(fan*17))**.6-.5)
    if gape>.03: w_=sst(.030,.018,ax)*sst(-.034,-.020,h); d=d+.0011*w_*sum(np.exp(-((f-c0+.35*ax+.25*(h+.012))/.0020)**2)*a_ for c0,a_ in ((.1220,.7),(.1120,1.),(.1010,1.)))*sst(.002,.008,ax)
    # eyes: ball, two lids cut to a long slanting slit, iris and pupil drilled
    v=q-C; t=v@E_1/.0258; b=v@E_2; cn=v@E_N; B=np.stack([E_1,E_2,E_N],1); near=(np.abs(t)<2)&(np.abs(b)<.03)&(np.abs(cn)<.03); m2=np.clip(1-t*t,0,1); bow=.0030*t; hi_=.0060*m2**.62*(1+.25*t)+bow; lo_=-.0056*m2**.9+bow
    lid=ell(q,C-E_N*.0118,(.0305,.0175,.0178),B); ball=ell(q,C-E_N*.0125,(.0272,.0150,.0128),B); slit=np.maximum(np.maximum(b-hi_,lo_-b),(np.abs(t)-1)*.0258); slit=np.maximum(slit,-cn-.015)
    lid=groove(lid,b-hi_-.0052,.0016*(b>0)*sst(1.15,.8,np.abs(t)),.0015); d=np.where(near,smin(d,lid,.0065),d); d=np.where(near,smax(d,-slit*.9,.0024),d); ir=np.hypot(v@E_1+.0015,b-.0004); ball=ball-.0000+.0012*np.exp(-((ir-.0064)/.0013)**2)+.0030*sst(.0036,.0018,ir); d=np.where(near,np.minimum(d,ball),d)
    tear=cap(q,C-E_1*.0245-E_2*.0031,C-E_1*.0420-E_2*.0035-E_N*.006,.0004); d=groove(d,np.maximum(tear,0),.0016*(cn>-.02),.0013)
    # nostrils, line under the nose, whisker pits
    d=cut(d,path(q,[U(.1640,.0050,-.0172),U(.1590,.0088,-.0168),U(.1530,.0112,-.0188)],[.0031,.0030,.0018],.002),.0030); d=groove(d,np.hypot(x,np.maximum(np.abs(h+.033)-.008,0))+9*(f<.135),.0024,.0016)
    for i in range(3):
        for j in range(4): d=groove(d,L(q-A(*U(.140-j*.0085-.002*i,.0150+.0022*j,-.0265-.0040*i))),.0010,.0009)
    e,hol=ear(q,o); d=smin(d,e,.014); d=smax(d,-hol,.0035); return d
# ------------------------------------------------------------------ body
def paw(p,c,s=1.,out=0.,claw=True):
    """four toes before a flat ball, claws; c = middle of the paw on the ground (u, x)"""
    u=-p[:,1]-c[0]; x=p[:,0]-c[1]; ca,sa=np.cos(out),np.sin(out); u,x=u*ca+x*sa,x*ca-u*sa; q=np.c_[x,-u,p[:,2]]/s; d=ell(q,U(-.004,0,.021),(.0335,.046,.0235)); d=np.maximum(d,-q[:,2]-.002); toes=None
    for i,(tx,tu) in enumerate(((-.0265,.020),(-.0092,.035),(.0092,.035),(.0265,.020))):
        t=smin(cap(q,U(tu-.030,tx*.86,.024),U(tu,tx,.0165),.0112,.0118),ell(q,U(tu+.003,tx,.0150),(.0100,.0120,.0130)),.006)
        if claw: t=smin(t,path(q,[U(tu+.010,tx*1.03,.0165),U(tu+.0185,tx*1.06,.0125),U(tu+.0225,tx*1.08,.0050)],[.0046,.0038,.0024],.002),.0025)
        toes=t if toes is None else np.minimum(toes,t)
    return smin(d,toes,.007)*s
_l={}
def limb(name,pts,sq=None):
    if name not in _l: _l[name]=Limb([(*U(u,x,z),r) for u,x,z,r in pts],sq)
    return _l[name]
def foreleg(p,s,du=0.):
    """shoulder and upper arm in one mass; the leg comes out from under it like an arm from a sleeve"""
    X=.080*s; d=ell(p,U(.112,.078*s,.480),(.046,.070,.112),rot('x',-20)); d=smin(d,ell(p,U(.140,.088*s,.440),(.044,.052,.072)),.040)
    l=limb('fore%d'%s,[(.136,.086*s,.470,.0470),(.130,.0920*s,.395,.0470),(.139,.0915*s,.310,.0430),(.160+du*.5,.088*s,.215,.0350),(.181+du*.9,.084*s,.125,.0305),(.194+du,.0815*s,.072,.0285),(.204+du,.0805*s,.035,.0300)],((1,0,0),.94))(p); l=smin(l,ell(p,U(.180+du*.9,.084*s,.120),(.0320,.0330,.0340)),.026); d=smin(d,l,.013)
    d=smin(d,limb('elb%d'%s,[(.118,.092*s,.400,.0250),(.100,.0930*s,.365,.0225),(.101,.0930*s,.335,.0150)])(p),.022)      # elbow
    for z0 in (.300,.318,.336,.354): d=groove(d,np.maximum(cap(p,U(.094,.128*s,z0),U(.112,.136*s,z0+.010),.0004),0),.0022,.0024)
    d=smin(d,paw(p,(.222+du,X),1.28,.06*s),.014); d=smin(d,cap(p,U(.170+du,.066*s,.090),U(.182+du,.0605*s,.070),.0078,.0036),.006)      # dew claw
    return d
def hindleg(p,s):
    k=ell(p,U(-.108,.104*s,.180),(.0480,.082,.1340),rot('x',15)); k=smin(k,ell(p,U(-.056,.1120*s,.225),(.0420,.052,.0740),rot('x',22)),.050)      # thigh and knee
    b,t,e,v=limb('shin%d'%s,[(-.026,.1160*s,.225,.0330),(-.070,.1200*s,.160,.0380),(-.130,.1190*s,.095,.0350),(-.184,.1160*s,.050,.0280)])(p,True); k=smin(k,b,.026)
    side=e[:,1]*v[:,2]-e[:,2]*v[:,1]; w=sst(.06,.28,t)*sst(1.0,.80,t)*(e[:,0]*s>-.005); k=k+.0026*w*sum(np.exp(-((side-c0-.010*np.sin(t*3.0))/.0026)**2) for c0 in (-.022,-.006,.010))      # long strokes along the shank
    f=path(p,[U(-.190,.1150*s,.038),U(-.070,.1230*s,.0330),U(.010,.1270*s,.0340)],[.0320,.0300,.0300],.006); f=smin(f,ell(p,U(-.200,.1140*s,.050),(.0250,.0250,.0350)),.012); f=smin(f,paw(p,(.030,.1290*s),1.22,.10*s),.012); return k,f
TAILP=np.array([(-.200,0,.072,.044),(-.268,0,.040,.044),(-.324,0,.084,.048),(-.342,0,.170,.060),(-.328,0,.275,.082),(-.304,0,.385,.100),(-.292,0,.485,.102),(-.298,0,.580,.080),(-.310,0,.665,.042),(-.300,0,.735,.003)])
def tail(p,o):
    d,s,e,v=limb('tail',TAILP,((1,0,0),.78))(p,True); rr=_l['tail'].r(s); side=e[:,1]*v[:,2]-e[:,2]*v[:,1]; ang=np.arctan2(e[:,0],side)      # 0 = towards the back of the fox
    g=np.sin(3.14*(s-.30)/.70); w=ang*2.5+2.6*(s-.5)+.55*np.sin(ang*2+1.0)+.35*np.sin(s*8+ang); k=np.abs(np.sin(w)); amp=(1. if o.get('flame') else .55)*sst(.30,.62,s)*np.clip(rr/.06,0,1); d=d+.0085*amp*np.exp(-(k/.24)**2)-.0025*amp*k**.7
    w2=ang*9+8*s+1.2*np.sin(s*7+ang*2); d=d+.0011*amp*np.sin(w2)*sst(.25,.5,k)
    if not o.get('flame'): return d
    for P,sq in (([(-.318,.018,.432,.022),(-.345,.030,.515,.043),(-.378,.034,.603,.030),(-.386,.030,.662,.012),(-.374,.026,.708,.0015)],.8),([(-.290,-.014,.460,.022),(-.252,-.026,.543,.040),(-.232,-.030,.626,.025),(-.236,-.028,.676,.011),(-.250,-.024,.722,.0015)],.8),([(-.322,-.018,.331,.020),(-.360,-.032,.414,.036),(-.390,-.036,.488,.024),(-.396,-.034,.538,.010),(-.386,-.030,.580,.0015)],.8)):
        l=limb('lick%.3f'%P[0][0],P,((1,0,0),sq))(p); d=smin(d,l,.007)
    return d
def body(p,o):
    q=np.c_[soft(p[:,0]),p[:,1:]]; x=p[:,0]
    d=limb('trunk',[(-.150,0,.090,.1000),(-.140,0,.170,.1160),(-.094,0,.280,.1180),(-.008,0,.400,.1120),(.078,0,.500,.1100),(.118,0,.590,.0940),(.142,0,.680,.0735),(.160,0,.770,.0630)],((1,0,0),.95))(q)      # from the seat to the nape in one line
    d=smin(d,ell(q,U(.138,0,.490),(.080,.072,.112),rot('x',12)),.040)                                # breast bone, proud
    k=.016
    for s in (1,-1): d=smin(d,foreleg(p,s,.016 if s>0 else -.004),.020)
    fx=None
    for s in (1,-1): a,b=hindleg(p,s); d=smin(d,a,k); fx=np.minimum(a*0+9,b) if fx is None else np.minimum(fx,b)
    d=smin(d,fx,.008)
    # the chisel line that frames the haunch, tendons, ribs hinted
    return d
def pose(o): R_=rot('z',o.get('yaw',0))@rot('y',o.get('roll',0))@rot('x',o.get('pitch',-8)); return R_,A(*U(.160,0,.738))+R_@A(*U(.026,0,.066)),o.get('hs',1.20)
def field(p,o):
    R_,H,hs=pose(o); d=body(p,o); d=smin(d,tail(p,o),.012); near=L(p-H)<.36
    if near.any(): d[near]=smin(d[near],head((p[near]-H)@R_/hs,o)*hs,.030)
    if 'extra' in o: d=smin(d,o['extra'](p),.0025)
    return d
LO,HI=(-.215,-.42,-.008),(.215,.46,1.05); CUT=(.668,.03)      # the head above this height is carved on a finer grid; the joint lies under the collar
def sculpt(o,cells=200,head_cells=None,targets=(None,None),part='both'):
    f=lambda p:field(p,o); out=[]
    if part!='head': out.append(mesh(f,LO,HI,1/cells,targets[0],mask=(lambda y,z:~((z>CUT[0]+.5/cells)&(y<CUT[1]))) if part=='both' else None))
    if part!='body': out.append(mesh(f,(-.20,-.47,CUT[0]),(.20,CUT[1],1.05),1/(head_cells or cells),targets[1]))
    if len(out)==1: return out[0]
    (a,b,c),(d,e,g)=out; return np.r_[a,d],np.r_[b,e+len(a)],np.r_[c,g]
# ------------------------------------------------------------------ the bib: cloth gathered into a band, let down over the chest until it lies still
def bib(o,Wf=1.75,drop=.185,seed=1,nu=150,nv=44,steps=420,length_slope=.25):
    """returns cloth points (rows from the band downwards, columns round the neck), the band line and its outward directions, all in fox units"""
    from scipy.ndimage import map_coordinates; f=lambda p:field(p,o); lo,hi=A(-.20,-.34,.40),A(.20,.10,.74); h=.006; n=np.ceil((hi-lo)/h).astype(int); ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); V=run(f,G).reshape(n); gr=np.stack(np.gradient(V,h),0)
    smp=lambda q:map_coordinates(V,((q-lo)/h).T,order=1,mode='nearest'); nor=lambda q:unit(np.stack([map_coordinates(gr[i],((q-lo)/h).T,order=1,mode='nearest') for i in range(3)],-1))
    c=A(*U(.139,0,.668)); axn=unit(A(*U(.16,0,1.))); e1=unit(A(*U(1,0,-.16))); e2=A(1,0,0)      # plane of the collar, a little lower in front
    t0=math.radians(o.get('yaw',0.))*.62      # the bib follows the turn of the head
    def ringp(th,off,z=0.):
        th=np.asarray(th)+t0
        d=np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2; r=np.full(len(th),.02)
        for _ in range(60): r=r+np.clip(smp(c+axn*z+d*r[:,None])*-1,-.01,.01)*-1*-.8 if 0 else r+np.maximum(-smp(c+axn*z+d*r[:,None]),-.01)*.7
        return c+axn*z+d*(r+off)[:,None],d
    th=np.linspace(-2.05,2.05,nu); top,out=ringp(th,.0042,-.007); arc=np.r_[0,np.cumsum(L(np.diff(top,axis=0)))]; R=np.random.default_rng(seed); dx=arc[-1]*Wf/(nu-1); t=np.linspace(0,1,nv); ln=drop*(1+length_slope*np.cos(th*.75)); dz=ln/(nv-1)
    ph=np.cumsum(R.uniform(.55,1.45,nu))*2*np.pi/9.5; zig=np.sin(ph)*(.5+.5*R.uniform(0,1,nu)); g_=sst(0,.16,t); P=top[None]+out[None]*(.003+.0065*(1+zig))[None,:,None]*g_[:,None,None]+out[None]*(g_[:,None,None]*t[:,None,None]*.05)-axn[None,None]*(t[:,None]*ln[None,:])[...,None]*.96; np_=3; Q=P.copy(); pin=P[:np_].copy()
    hor,ver=dx,dz
    def con(a,b,rest,ka=.5):
        d=P[b]-P[a]; l=L(d)[...,None]; c_=d*(l-rest)/np.maximum(l,1e-9)*ka; P[a]+=c_; P[b]-=c_
    s_=slice
    for it in range(steps):
        v=(P-Q)*.965; Q=P.copy(); P+=v; P[...,2]-=2.2e-5*(1 if it<steps-60 else .6)
        for _ in range(7):
            for k in (0,1):
                con((s_(None),s_(k,nu-1,2)),(s_(None),s_(k+1,nu,2)),hor); con((s_(k,nv-1,2),s_(None)),(s_(k+1,nv,2),s_(None)),ver[None,:,None])
            con((s_(0,nv-1,2),s_(0,nu-1)),(s_(1,nv,2),s_(1,nu)),np.hypot(hor,ver[None,:-1,None]),.12); con((s_(1,nv-1,2),s_(0,nu-1)),(s_(2,nv,2),s_(1,nu)),np.hypot(hor,ver[None,:-1,None]),.12)
            for k in (0,1,2,3): con((s_(None),s_(k,nu-2,4)),(s_(None),s_(k+2,nu,4)),hor*2,.10); con((s_(k,nv-2,4),s_(None)),(s_(k+2,nv,4),s_(None)),ver[None,:,None]*2,.06)
            P[:np_]=pin
        if it%2==0:
            q=P[1:].reshape(-1,3); d=smp(q); m=d<.0042; q[m]+=nor(q[m])*(.0042-d[m])[:,None]; Q1=Q[1:].reshape(-1,3); Q1[m]+=(q[m]-Q1[m])*.5; P[1:]=q.reshape(nv-1,nu,3); Q[1:]=Q1.reshape(nv-1,nu,3)
    tb=np.linspace(0,2*np.pi,97); bd,bo=ringp(tb,.0035); return P,(bd,bo,axn),(top,out)
def up2(P,k=2):
    """finer grid through the same points"""
    from scipy.interpolate import CubicSpline as C; a=np.linspace(0,1,P.shape[0]); b=np.linspace(0,1,P.shape[1]); Q=C(a,P,axis=0)(np.linspace(0,1,(len(a)-1)*k+1)); return C(b,Q,axis=1)(np.linspace(0,1,(len(b)-1)*k+1))
def cloth(m,P,mat,th,W,Hh,tint=(1,1,1),hem=None):
    """cloth of two sides with closed edges; rows from top to bottom. hem = (share of the height, tint)"""
    N=unit(np.cross(np.gradient(P,axis=1),-np.gradient(P,axis=0))); r,c=P.shape[:2]; g=np.linspace(0,1,r); u=np.linspace(0,W,c); uv=np.stack([np.broadcast_to(u,(r,c)),np.broadcast_to((1-g)[:,None]*Hh,(r,c))],-1); T=grid_tri(r,c)[:,::-1]; tt=np.broadcast_to(A(*tint),(r,c,3)).copy(); t2=np.full((r,c),th/2)
    if hem: k=g>1-hem[0]; tt[k]=hem[1]; t2[k]*=1.9; st=np.abs(g-(1-hem[0])-.012)<.008; t2[st]*=.35
    a,b=P+N*t2[...,None],P-N*t2[...,None]; fl=-1 if (np.cross(a[0,1]-a[0,0],a[1,0]-a[0,0])@N[0,0])>0 else 1; T=T if fl>0 else T[:,::-1]
    m.add('solid',a.reshape(-1,3),T,uv.reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tt.reshape(-1,3)); m.add('solid',b.reshape(-1,3),T[:,::-1],uv.reshape(-1,2),mat,nrm=-N.reshape(-1,3),tint=tt.reshape(-1,3)*.9)
    for ea,eb,ec,uu in ((a[-1],b[-1],tt[-1],u),(a[::-1,0],b[::-1,0],tt[::-1,0],g*Hh),(a[:,-1],b[:,-1],tt[:,-1],g*Hh)): e=np.stack([ea,eb]); n=unit(np.cross(np.gradient(e,axis=1),(eb-ea)[None])); o_=np.broadcast_to(n,e.shape); k=len(ea); q=e.reshape(-1,3); t=grid_tri(2,k); w=(np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]])*o_.reshape(-1,3)[t[:,0]]).sum()<0; ctr=P.mean((0,1)); sg=np.sign(((ea-P[len(P)//2,P.shape[1]//2])*n[0]).sum()); o_=o_*sg; w=w if sg>0 else not w; m.add('solid',q,t[:,::-1] if w else t,np.stack([np.broadcast_to(uu,(2,k)),np.repeat([[0.],[th]],k,1)],-1).reshape(-1,2),mat,nrm=o_.reshape(-1,3),tint=np.r_[ec,ec])
# ------------------------------------------------------------------ the finished figures
def shade(f,v,n,e=(.012,.035)):
    """how much sky a point sees between its neighbours: below 1 in hollows, above on ridges (from the field itself)"""
    a=np.clip(run(f,v+n*e[0])/e[0],0,1.2); b=np.clip(run(f,v+n*e[1])/e[1],0,1.2); ed=np.clip(-run(f,v-n*.010)/.010,0,1.2); return .45*a+.55*b,ed
def band(m,B,w,mat,S,M,th=.0026,tint=(1,1,1),seed=0,knot=True):
    """collar: a flat tube of cloth drawn tight round the neck, tied behind"""
    c,o,ax=B; R=np.random.default_rng(seed); n=len(c); t=np.linspace(0,1,n); wr=.0006*np.sin(t*2*np.pi*23)+.0005*np.sin(t*2*np.pi*37+1); a=np.linspace(0,2*np.pi,25); q=Mesh(); rows=[]
    for u in a: cu,su=np.cos(u),np.sin(u); y=np.sign(su)*np.abs(su)**.8*w/2; z=np.sign(cu)*np.abs(cu)**.5*(th+wr); rows.append(c+o*(.0042+z)[:,None]+ax*(y*(1+.08*np.sin(t*2*np.pi*5+1)))[:,None])
    P=np.array(rows); N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); s=np.sign((N[0]*o).sum()); N=N*s; N[:,0]=N[:,-1]=unit(N[:,0]+N[:,-1]); N[0]=N[-1]=unit(N[0]+N[-1]); T=grid_tri(*P.shape[:2]); T=T if s>0 else T[:,::-1]; q.add('solid',P.reshape(-1,3),T,np.stack([np.broadcast_to(t*.35*S,P.shape[:2]),np.broadcast_to(a[:,None]*.006*S,P.shape[:2])],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tint); m.join(q,M)
def writing(m,B,w,S,M,item='bib',th=.0026,wide=.060):
    """the two signs in front of the white band"""
    c,o,ax=B; n=len(c)-1; L_=np.linalg.norm(np.diff(c,axis=0),axis=1); k=1+int(np.searchsorted(np.cumsum(L_),wide/2)); ix=np.r_[np.arange(n-k,n),np.arange(0,k+1)]; C=c[ix]+o[ix]*(.0042+th+.0012); s=np.r_[0,np.cumsum(L(np.diff(C,axis=0)))]; s/=s[-1]; a,b,c_,d=sheet_items()[item]['uv']; P=np.stack([C+ax*h for h in (-w*.40,w*.40)]); q=Mesh(); N=np.stack([o[ix]]*2); uv=np.stack([np.stack([a+(c_-a)*s,np.full(len(s),v)],-1) for v in (b,d)]); q.add('sign',P.reshape(-1,3),grid_tri(2,len(ix)),uv.reshape(-1,2),'props',nrm=N.reshape(-1,3)); m.join(q,M)
def knot(m,B,mat,M,tint,S):
    """bow at the nape: two loops, two ends, the knot"""
    c,o,ax=B; k=len(c)//2; p0=c[k]+o[k]*.007; u,z=A(1.,0,0),unit(ax); y=o[k]; q=Mesh()
    def ribbon(pts,w,th=.0016): pts=np.array([p0+u*a+y*b+z*c_ for a,b,c_ in pts]); pts=curve(pts,22); f=[(-w/2,-th),(w/2,-th),(w/2,th),(-w/2,th)]; f=[(w/2*np.sign(np.cos(t))*np.abs(np.cos(t))**.5,th*np.sin(t)) for t in np.linspace(0,2*np.pi,13)[:-1]]; d=unit(np.gradient(pts,axis=0)); up=unit(y[None]*1.+z[None]*.35-d*((y+z*.35)@d.T)[:,None]); sc=np.linspace(.55,1.,22)[:,None]*A(1,1); sweep(q,f,pts,up,mat,scale=sc,tint=tint)
    for s in (-1,1): ribbon([(0,0,0),(.016*s,.006,.008),(.034*s,.009,.006),(.038*s,.008,-.006),(.024*s,.005,-.010),(.004*s,.001,-.004)],.015); ribbon([(0,.001,0),(.010*s,.006,-.014),(.016*s,.006,-.034),(.022*s+.002,.006,-.058)],.016)
    e=np.linspace(-np.pi/2,np.pi/2,9); lathe(q,[(.0075*np.cos(t),.0085*np.sin(t)) for t in e],mat,M=frame(p0+y*.003,u,np.cross(z,u),z),n=16,crease=90,tint=tint); m.join(q,M)
def grip(o): R_,H,hs=pose(o); return lambda f,x,h:H+(R_@A(*U(f,x,h)))*hs,R_,hs
def key(m,o,M,mat='bronze',tint=(1,1,1)):
    """store-house key: round handle with a tassel on one side, a long forked bit on the other, held crosswise and rising"""
    G,R_,hs=grip(o); q=Mesh(); K=dict(mat=mat,tint=tint); C=G(.101,0,-.0560); D=unit(R_@A(*U(-.34,.90,.17))); N=unit(np.cross(D,R_@A(0,0,1))); V=np.cross(N,D); P=lambda a,n=0.,v=0.:C+D*a+N*n+V*v
    MF=lambda a:frame(P(a),N,np.cross(D,N),D)
    lathe(q,[(0,-.104),(.0085,-.1035),(.0120,-.101),(.0128,-.097),(.0125,-.066),(.0150,-.0645),(.0155,-.061),(.0150,-.0575),(.0105,-.056),(.0098,-.040),(.0092,.030),(.0098,.047),(.0135,.0485),(.0140,.052),(.0135,.0555),(.0100,.057),(.0092,.066),(0,.0665)],mat,M=MF(0),n=32,tint=tint)
    for n in (-.0115,.0115): block(q,(-.0040,-.0062,0),(.0040,.0062,.142),mat,bev=.0012,M=MF(.064)@move(n*1.,0,0),tint=tint)
    block(q,(-.0155,-.0062,0),(.0155,.0062,.0085),mat,bev=.0012,M=MF(.060),tint=tint); block(q,(-.0155,-.0066,0),(.0155,.0066,.0090),mat,bev=.0012,M=MF(.200),tint=tint); block(q,(-.0100,-.0050,0),(.0100,.0050,.0060),mat,bev=.0010,M=MF(.165),tint=tint)
    e=P(-.100); dn=A(0,0,-1.); cord=dict(mat='rope',tint=(.35,.28,.22)); top=e+dn*.013; tube(q,[e+dn*.008,e+dn*.030,e+dn*.046],.0019,n=10,**cord); t=np.linspace(0,2*np.pi,25); tube(q,np.array([e+N*.0132*np.sin(a)+V*.0132*np.cos(a) for a in t]),.0019,n=10,ends=False,**cord)
    for s_ in (-1,1): tube(q,curve([e+dn*.032,e+dn*.027+D*.010*s_,e+dn*.030+D*.017*s_,e+dn*.037+D*.011*s_,e+dn*.033],16),.0017,n=8,**cord); tube(q,curve([e+dn*.033,e+dn*.043+D*.006*s_,e+dn*.056+D*.008*s_],9),.0015,n=8,**cord)
    lathe(q,[(0,0),(.0045,.001),(.0062,.005),(.0055,.010),(.0060,.0125),(.0050,.0135),(0,.014)],'rope',at=e+dn*.060,n=18,tint=(.35,.28,.22)); R=np.random.default_rng(8)
    for i in range(64): a=i*2.399; r0=.0052*np.sqrt((i+.5)/64); w=D*np.cos(a)+np.cross(dn,D)*np.sin(a); b=e+dn*.059; l=R.uniform(.052,.060); tube(q,curve([b+w*r0,b+w*r0*1.5+dn*l*.45,b+w*r0*(1.7+R.uniform(-.2,.3))+dn*l],6),.0008,n=5,mat='rope',tint=(.30,.24,.19),ends=True)
    m.join(q,M)
def jewel(m,o,M,mat='gold',tint=(1,1,1),r=.0205,f0=.0985,z0=-.0580):
    """wish-granting jewel: a ball drawn out to a point, one line winding up to it"""
    G,R_,hs=grip(o); c=G(f0,0,z0); B=R_@rot('x',-62)      # the point looks forwards and up
    def f(p): q=(p-c)@B; z=q[:,2]; rr=np.hypot(q[:,0],q[:,1]); l=L(q); pol=np.arctan2(rr,z); a=np.arctan2(q[:,1],q[:,0]); R1=r*(1+.20*np.exp(-(pol/.30)**2)-.03*np.sin(pol)**2); g=np.abs((a+pol*6.2)/(2*np.pi)%1-.5); return l-R1+.0016*np.exp(-((.5-g)*2*np.pi*np.sin(pol)*r/.0022)**2)*sst(.10,.35,pol)*sst(2.4,1.8,pol)
    v,t,n=mesh(f,c-r*1.4,c+r*1.4,r/40,16000,top=4); q=Mesh(); boxuv(q,v,t,n,mat,tint=tint); m.join(q,M)
def rice(m,o,M,mat='granite_smooth',tint=(1,1,1)):
    """a bent ear of rice: stalks across the mouth, heavy grains hanging at one end"""
    G,R_,hs=grip(o); q=Mesh(); R=np.random.default_rng(6); z0=-.0560; f0=.100; P=lambda x,f,h:G(f,x,h); e=np.linspace(-np.pi/2,np.pi/2,9)
    for j in range(5): a,b=(j-2)*.0042,((j*3)%5-2)*.0030; line=curve([P(-.105,f0+a*1.4,z0+b*2.2-.006),P(-.03,f0+a,z0+b),P(.045,f0+a,z0+b+.002),P(.105,f0+a*1.3,z0+b-.006),P(.140,f0+a*2,z0-.040-.010*j)],20); tube(q,line,.0036,mat,n=10,tint=tint)
    for j in range(5):
        L0=curve([P(.070,f0+(j-2)*.005,z0+.004),P(.112,f0+(j-2)*.008,z0-.004),P(.138,f0+(j-2)*.011,z0-.034),P(.144,f0+(j-2)*.013,z0-.074-.008*(j%2))],15)
        for i in range(1,15):
            d=unit(L0[i]-L0[i-1]); s_=unit(np.cross(d,A(.3,.5,.8))); a=i*2.4+j; w=unit(s_*np.cos(a)+np.cross(d,s_)*np.sin(a)); ax=unit(d+.45*w); u=unit(np.cross(ax,d+A(.01,.02,.03))); lathe(q,[(.0040*np.cos(t)*(1-.25*np.sin(t)),.0088*np.sin(t)) for t in e],mat,M=frame(L0[i]+w*.0042,u,np.cross(ax,u),ax),n=10,crease=90,tint=tint)
    m.join(q,M)
def scroll_sdf(o):
    """scroll across the mouth, cut from the same stone: rolled paper with a rod, tied with a flat cord"""
    G,R_,hs=grip(o); c=G(.099,0,-.0600); ax=R_@A(1,0,0)
    def f(p): q=p-c; x=q@ax; e=q-x[:,None]*ax; r=L(e); b=np.arctan2(e@(R_@A(0,0,1)),e@(R_@A(0,1,0))); R0=.0215-.0011*((b/(2*np.pi))%1)-.0018*np.exp(-((np.abs(x)-.086)/.0016)**2); d=np.maximum(r-R0,np.abs(x)-.108); d=smax(r-R0,np.abs(x)-.108,.004); d=groove(d,np.abs(r-.0135),.0035*(np.abs(x)>.10),.0016); d=np.minimum(d,smax(r-.0095,np.abs(x)-.120,.004)); return np.minimum(d,smax(r-.0232,np.abs(np.abs(x)-.048)-.0045,.0015))
    return f
