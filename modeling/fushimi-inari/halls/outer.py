"""The outer worship hall (gehaiden, 1840): five by three bays, open on all sides, hip-and-gable roof of cypress bark. outer.py [q]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *; from fittings import ridge_end
Q=float(sys.argv[1]) if len(sys.argv)>1 else 1.
X,Y=6.425,3.675; XS=[-6.425,-3.975,-1.525,1.525,3.975,6.425]; YS=[-3.675,-1.225,1.225,3.675]; AP=.27      # posts
ZF,ZN,ZP,HA,HK=1.10,3.86,4.93,.22,.21; ZK=ZP+HA+HK      # floor, underside of the tie beam, top of the posts, bracket, purlin
VE=1.05; FE=1.90      # veranda edge and fence, distance out from the posts
OV=2.475; R=Roof(X+OV,Y+OV,[(0,5.13),(.5,5.35),(1,5.62),(1.5,5.97),(2,6.37),(2.8,7.02),(3.75,7.78),(4.55,8.44),(5.,8.80),(5.35,9.16),(5.7,9.55),(6.15,9.98)],lift=.58,run=4.4,xv=7.25,xg=6.72,thick=(.30,.44),fade=3.)
E1,E2=1.32,2.17; SL=(.50,.34); ST=.35
m=Mesh()
# ---- ground floor
SD=SIDE(X,Y)
for i_,(M,H) in enumerate(SD):
    M=M@move(0,0,.004*(i_%2)); beam_box(m,-H-.02,H+.02,-.02,.0,.14,.24,M,'granite_old',b=.012); panel(m,-H,H,.13,ZF-.20,-.06,M,WHITE,size=(1.3,1.))
    x=dense(-H-.2,H+.2,.3); z=np.linspace(0,1,6); P=np.stack([np.c_[x,np.full(len(x),-.06-.10*(1-q)**2),np.full(len(x),.14+.10*q)] for q in z]); g=Mesh(); skin(g,P,WHITE); m.join(g,M)
    o=VE-.16; L=H+VE-.16; n=int(round(2*L/1.5)); xs=np.linspace(-L+.06,L-.06,n+1)      # veranda: short posts on stones, edge beam, boards
    for xx in xs: sqpost(m,xx,-o,.12,ZF-.22,.14,.012,M=M)
    st=Mesh(); block(st,(-.17,-.17,-.03),(.17,.17,.125),'granite_rough',.02); many(m,st,[M@move(xx,-o,0)@turn('z',3*(i%5)-6) for i,xx in enumerate(xs)])
    beam_box(m,-L-.08,L+.08,-o,ZF-.24,ZF-.055,.15,M); beam_box(m,-L-.08,L+.08,-o+.02,.50,.60,.045,M)
    k=int(round(2*(H+VE)/.215)); w=2*(H+VE)/k; bo=Mesh(); block(bo,(-w/2+.0015,-VE,ZF-.052),(w/2-.0015,.10,ZF),'wood_floor',.004,tint=(1.25,1.0,.9)); en=Mesh(); block(en,(-w/2+.006,-VE-.0085,ZF-.050),(w/2-.006,-VE+.04,ZF-.004),GILT,.003,tint=(.9,.8,.6)); xb=-H-VE+w*(np.arange(k)+.5)
    for a in xb:
        out=abs(a)-H
        if out<=.0: m.join(part(block,(-w/2+.0015,-VE,ZF-.052),(w/2-.0015,.10,ZF),'wood_floor',.004,tint=np.array((1.25,1.0,.9))*np.array(tone())),M@move(a,0,0))
        elif out<VE-.02:      # mitred corner boards
            g=rect(a-w/2+.0015,-VE,a+w/2-.0015,.10).intersection(Polygon([(-H-VE-.002,-VE),(-H,0),(H,0),(H+VE+.002,-VE)])); plate(m,g,.052,'wood_floor',.003,1,M@move(0,0,ZF-.052),tint=np.array((1.25,1.0,.9))*np.array(tone()))
    many(m,en,[M@move(a,0,0) for a in xb],tint=(1,1,1))
# inner floor, a little higher, and its rim
for M,H in SD: beam_box(m,-H-.135,H+.135,0,ZF+.004,ZF+.10,.24,M)
k=int(2*(X-.1)/.24)
for i in range(k): a=-X+.1+(i+.5)*(2*X-.2)/k; w=(2*X-.2)/k; block(m,(a-w/2+.001,-Y+.1,ZF+.03),(a+w/2-.001,Y-.1,ZF+.075),'wood_floor',.003,tint=np.array((1.15,.95,.88))*np.array(tone()))
# ---- posts, tie beams, white panels
for i,x in enumerate(XS):
    for j,y in enumerate(YS):
        edge=i in(0,5) or j in(0,3); sqpost(m,x,y,ZF+.02,ZP if edge else 4.62,AP if edge else .24,.022,tint=(1,1,1) if edge else (.9,.88,.88))
nc=nail_cover(.072)
for i_,((M,H),c) in enumerate(zip(SD,(XS,YS,XS,YS))):
    M=M@move(0,0,.005*(i_%2))
    for s in (-1,1): bar(m,(-H-.19,s*(AP/2+.018),ZN),(H+.19,s*(AP/2+.018),ZN),.055,.20,M=M)
    many(m,nc,[M@move(x+(0 if abs(x)<H-.1 else -np.sign(x)*.02),-AP/2-.045,ZN+.10) for x in c],tint=(1,1,1))
    for a,b in zip(c[:-1],c[1:]):
        a,b=a+AP/2-.01,b-AP/2+.01
        for s in (0,1): N=M if not s else M@place((0,0,0),math.pi); u,v=(a,b) if not s else (-b,-a); panel(m,u,v,ZN+.19,ZP+HA+.02,-.035,N)
        beam_box(m,a,b,0,4.545,4.66,.16,M); beam_box(m,a,b,0,ZN-.06,ZN+.19,.12,M)
        w=b-a; B=blind(w-.03,1.12,5 if w<2.3 else 6,seed=int(a*10)%7,q=Q); m.join(B,M@move((a+b)/2,.045,ZN-.065))
    # boat-shaped brackets, purlin
    g=affinity.affine_transform(boat(.60,HA),(0,1,1,0,0,0))
    for x in c: plate(m,g,.186,RED,.006,1,M@stand(move(x,-.093,ZP)),tint=tone())
    for s in (-1,1): bar(m,(s*(H+.575),0,ZP+HA*.42),(s*(H+.604),0,ZP+HA*.42),.216,HA*.58+.008,GILT,b=.003,M=M,tint=(.95,.85,.7)); cap(m,(s*(H+.78),0,ZP+HA),(s,0,0),.20,HK,.05,M=M,tint=None) if False else bar(m,(s*(H+.74),0,ZP+HA-.003),(s*(H+.765),0,ZP+HA-.003),.216,HK+.016,GILT,b=.003,M=M,tint=(.95,.85,.7))
    bar(m,(-H-.76,0,ZP+HA),(H+.76,0,ZP+HA),.20,HK,M=M)
# ceiling: coffers
zc=4.62
for i in range(29): x=-X+.1+i*(2*X-.2)/28; bar(m,(x,-Y+.1,zc),(x,Y-.1,zc),.05,.06,tint=(.85,.82,.82))
for i in range(17): y=-Y+.1+i*(2*Y-.2)/16; bar(m,(-X+.1,y,zc+.004),(X-.1,y,zc+.004),.05,.05,tint=(.85,.82,.82))
q=Mesh(); q.add('solid',[(-X,-Y,zc+.055),(-X,Y,zc+.055),(X,Y,zc+.055),(X,-Y,zc+.055)],[(0,1,2),(0,2,3)],[(0,0),(0,7.3),(12.8,7.3),(12.8,0)],'wood_hinoki',nrm=(0,0,-1),tint=(.8,.7,.6)); m.join(q)
for y in YS[1:3]: beam_box(m,-X,X,y,zc-.24,zc,.16); 
for x in XS[1:5]: beam_box(m,x,x+1e-3,0,0,0,0) if False else bar(m,(x,-Y,zc-.22),(x,Y,zc-.22),.15,.21)
# ---- eaves and roof
import wood; cap_=wood.cap; wood.cap=lambda m,p,d,w,h,l,*a,**k:cap_(m,p,d,w,h,l*2.7,*a,**k)      # long gilt shoes on the rafters of this hall
fn=eave_frame(m,R,X,Y,0.,ZK,step=ST,ji=(.10,.125),hi=(.088,.105),slope=SL,ends=(E1,E2),up=(.15,.40))
wood.cap=cap_; hip_rafters(m,R,X,Y,fn,0.,(E1,E2),w=.17,h=(.22,.17))
bark_roof(m,R,step=.10/Q**.5,drop=.16)
pl=scroll_plate(.56,.13,res=.007)
for (M,H),xs in zip(SD,((-4.6,0,4.6),(-1.77,1.77),(-4.6,0,4.6),(-1.77,1.77))):
    for x in xs: c=H+OV-abs(x); z0=float(fn[1](E2,c))+.165; zt=float(R.F(0,max(c-.2,0))-.012-R.th(c)+.045); m.join(pl,M@move(x,-(E2+.085),(z0+zt)/2)@turn('x',-14))
# gilt angle plates under the bark at the four corners
for M,H in SD:
    for e in (-1,1):
        cp=mouth_plate(.62,.16,1 if e<0 else 0,1 if e>0 else 0,crest=False,res=.007); x=dense(-(H+OV),H+OV,.1); c=H+OV-np.abs(x); z=np.maximum(R.F(0*c,np.maximum(c-.2,0))-.012-R.th(c)+.045,0)-.075; AC=Along(np.c_[x,z]); AC.put(m,cp,e*(H+OV-.56),0.,M,-(E2+.112))
# ---- gables
Yc=R.Yc; tv=R.Xc-R.xv
def verge(n=70):
    y=np.linspace(-(Yc-tv),Yc-tv,2*n+1); t=Yc-np.abs(y); return np.c_[y,R.F(t,np.full(len(t),tv))-.16*sd((t-tv)/1.2)]
for s in (-1,1):
    M=place((0,0,0),s*math.pi/2); c=verge(); zs=float(R.F(R.Xc-R.xg,9.))      # height of the side slope at the gable wall
    above=rect(-9,zs-.25,9,20); hb=board(c,.40,.70,rect(-9,zs-.30,9,20)); plate(m,hb,.075,RED,.006,2,M@upright((0,-(R.xg+.02),0))); wb=board(c,.345,.44,rect(-9,zs-.30,9,20)); plate(m,wb,.05,'sumi',.005,1,M@upright((0,-(R.xg+.16),0)))
    cu=board(c,.30,.33,rect(-9,zs-.3,9,20)); plate(m,cu,.02,'copper_brown',.004,1,M@upright((0,-(R.xg+.34),0)))
    dk=board(c,.28,.62,rect(-9,zs-.35,9,20)); plate(m,dk,.02,'sumi_old',0,1,M@upright((0,-(R.xg-.05),0)),back=False,tint=(1.2,1.1,1.))
    inn=Polygon(np.r_[c[:,:],[[c[-1,0],0],[c[0,0],0]]]).buffer(0).difference(board(c,-.1,.62)).intersection(rect(-9,zs+.16,9,20)); lattice(m,inn,M=M@move(0,-(R.xg-.05),0))
    w0=inn.bounds; L=w0[2]+.30; beam_box(m,-L,L,-(R.xg+.02),zs-.10,zs+.19,.16,M)
    for x,l,e in ((-L+.45,.8,(1,0)),(L-.45,.8,(0,1)),(0,.70,(1,1))): m.join(mouth_plate(l,.20,*e,crest=False,res=.007),M@move(x,-(R.xg+.105),zs+.045))
    # gilt on the barge boards
    AG=Along(c); y0=-(R.xg+.098); m.join(apex_plate(c,.40,.71,1.15,M,y0,r=.13)); za=AG.at(0,.70)[1]; m.join(gegyo(.78,RED,neck=.30),M@move(0,-(R.xg+.040),za-.40))
    for sg in (-1,1):
        AG.put(m,foliage_plate(.74,.30,res=.007),sg*1.95,.55,M,y0); AG.put(m,mouth_plate(.95,.30,1 if sg<0 else 0,1 if sg>0 else 0,crest=False,res=.007),sg*(abs(w0[0])-.02),.55,M,y0)
# ---- ridge
zr=9.80; RL=6.95; ridge_box(m,-RL,RL,zr-.02,lift=.17,w=.46,h=(.10,.26,.15),bosses=(-5.6,-2.8,0,2.8,5.6),r=.13)
for s in (-1,1): m.join(ridge_end(1.24,.42),place((s*(RL+.10),0,9.22),s*math.pi/2))
# ---- railing, stairs
GX=1.525+.05
o=VE-.10; xs_=[x for x in XS if abs(x)>1.6]
for (M,H),c in zip(SD[1::2],(YS,YS)): railing(m,H+o,o,ZF,list(c),M@move(0,0,.004),hh=.40)      # the corner struts belong to the long sides
GP=1.50; l0=X+o; a0=GP+.30      # posts of the stairs; the railing stops left and right of them
def stairs(m):
    """steps in the middle of a long side, with gilt-headed posts, sloping rails and a low offering box"""
    M=SD[0][0]
    for s in (-1,1): L=(l0-a0)/2; c=(l0+a0)/2; railing(m,L,o,ZF,sorted([s*l0-s*c,s*a0-s*c,*[s*abs(x)-s*c for x in (3.975,6.425)]]),M@move(s*c,0,0),hh=.40)
    n=6; y0,y1=-(Y+VE+.01),-(Y+FE-.02)
    for i in range(n-1):
        z=ZF-(i+1)*ZF/n; y=y0+(y1-y0)*(i/(n-1)); w=(y1-y0)/(n-1); block(m,(-GP+.10,y+w-.03,z-.075),(GP-.10,y+.02,z),'wood_floor',.008,tint=(1.2,1.,.9),size=(.5,1.6)); block(m,(-GP+.12,y+w+.02,z-ZF/n-.01),(GP-.12,y+w+.045,z-.07),RED,.004)
    block(m,(-GP-.45,-(Y+FE)-.42,-.04),(GP+.45,-(Y+FE)+.30,.13),'granite_pave',.015)
    for s in (-1,1):
        yp=-(Y+FE); sqpost(m,s*GP,yp,.10,1.18,.19,.022); block(m,(s*GP-.105,yp-.105,1.155),(s*GP+.105,yp+.105,1.195),GILT,.006); giboshi(m,(s*GP,yp,1.193),r=.080)
        plate(m,Polygon([(-y0,ZF-.02),(-y0,ZF-.36),(-y1-.05,.10),(-y1,.10),(-y1,.24)]),.07,RED,.006,2,frame((s*GP-.035,0,0),(0,-1,0),(0,0,1),(-1,0,0))@move(0,0,-.07))
        for z,(w_,t_) in ((.06,(.085,.075)),(.255,(.075,.05))): bar(m,(s*GP,y0+.14,ZF+z),(s*GP,yp+.09,.34+z+.25),w_,t_)
        t=np.linspace(0,1,24); P=np.c_[np.full(24,s*GP),(y0+.22)+(yp+.09-y0-.22)*t,ZF+.40-(ZF+.40-1.02)*t+.05*np.sin(np.pi*t)*(1-t)]; tube(m,P,.033,RED,16)
    bx=Mesh(); block(bx,(-.62,-.20,0),(.62,.20,.34),RED,.01); block(bx,(-.66,-.24,.33),(.66,.24,.37),RED,.008)
    for i in range(13): a=-.58+i*1.16/12; block(bx,(a-.018,-.19,.371),(a+.018,.19,.395),'sumi',.003)
    bx.join(flower(.075,12,GILT,.02),move(0,-.205,.17)); [bx.join(scroll_plate(.16,.09,res=.008,crest=False),move(s*.5,-.205,.17)) for s in (-1,1)]; m.join(bx,move(0,-(Y+VE-.32),ZF))
ST_=part(stairs)
for M in (I4,place((0,0,0),math.pi)): m.join(ST_,M)
# copper gutter over the steps, as long as the middle bays
gutter(m,4.05,Y+OV+.02,4.78,I4,r=.07,stays=1.0,drop=.06)
# ---- low red fence round the hall
for i,(M,H) in enumerate(SD):
    L=H+FE; N=M@move(0,-FE,0)
    if i in (0,2): P=[GP+ (L-GP)*k/6 for k in range(7)]; fence(m,L,N,posts=sorted([-p for p in P]+P),h=1.10); 
    else: fence(m,L,N,h=1.10)
# ---- inside: straw mats with a dark border, two plain tables with eight legs, a stand with a folded cloth
for s in (-1,1):
    for j in range(3): a=-3.3+j*2.25; y=s*1.9; block(m,(a+.01,y-.46,ZF+.076),(a+2.20,y+.46,ZF+.088),'rope',.002,tint=(1.5,1.45,1.05)); [block(m,(a+.01,y+e*.46-.02,ZF+.080),(a+2.20,y+e*.46+.02,ZF+.0925),'cloth_purple',.002,tint=(.25,.35,.3)) for e in (-1,1)]
tb=Mesh(); block(tb,(-.55,-.19,.50),(.55,.19,.53),'wood_hinoki',.004)
for s in (-1,1):
    block(tb,(s*.42-.03,-.17,.0),(s*.42+.03,.17,.03),'wood_hinoki',.003); bar(tb,(s*.42,-.17,.47),(s*.42,.17,.47),.05,.03,'wood_hinoki')
    for y in np.linspace(-.14,.14,4): bar(tb,(s*.42,y,.03),(s*.42,y,.47),.024,.024,'wood_hinoki',b=.002,up=(0,1,0),mid=True)
for x in (-.72,.72): m.join(tb,move(x,2.55,ZF+.076))
# ---- rope with paper round the tie beams
sh=[shide(.34,.085,4,seed=i) for i in range(3)]; st=Mesh()
for i in range(4): tube(st,[(.006*i-.01,0,0),(.010*i-.016,-.004,-.13),(.016*i-.02+.004*(i%2),0,-.27+.02*(i%3))],.0016,'rope',5,tint=(1.5,1.35,1.1))
R0=np.random.default_rng(5)
for (M,H),c in zip(SD,(XS,YS,XS,YS)):
    c=[c[0]-.12,*c[1:-1],c[-1]+.12]; yy=-AP/2-.072
    for a,b in zip(c[:-1],c[1:]):
        t=np.linspace(0,1,15); P=np.c_[a+(b-a)*t,np.full(15,yy),ZN+.155-.05*4*t*(1-t)]; rope(m,P,.0065,2,14,n=4,M=M,ends=False,seg=8)
        zz=lambda u:ZN+.155-.05*4*u*(1-u)
        for k,u in enumerate((.25,.75)): m.join(sh[(k+int(H))%3],M@move(a+(b-a)*u,yy-.008,zz(u)-.01)@turn('z',R0.normal(0,10))@turn('y',R0.normal(0,2)))
        for u in (.09,.42,.58,.91): m.join(st,M@move(a+(b-a)*u,yy-.008,zz(u))@turn('z',R0.normal(0,40)))
# ---- rods of the twelve lanterns (the lanterns are files of their own, see zodiac.py and place.py: PLACES_OUTER)
for x,y,a in PLACES_OUTER:
    M=place((x,y,0),a); z1=5.02; tube(m,[(0,0,3.56),(0,0,z1)],.006,'iron',8,M=M); lathe(m,[(0,-.018),(.012,-.010),(.012,.010),(0,.018)],'iron',at=(0,0,4.25),M=M,n=10); tube(m,[(.022*np.cos(t),0,3.535+.022*np.sin(t)) for t in np.linspace(0,2*np.pi,13)],.005,'iron',6,M=M)
print('healed',coat(m)); check(m,'outer'); save('halls/outer',m,size=[2*R.Xc,2*R.Yc],floor=ZF,ridge=10.4)
