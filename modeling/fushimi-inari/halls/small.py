"""The smaller halls: gon (1635, a smaller main hall), kagura (stage of dark bare wood), okusha (worship hall at the end of the torii path). small.py gon|kagura|okusha"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *; from fittings import ridge_end; import main as H_
who=sys.argv[1:] or ['gon','kagura','okusha']
def kaeru(w,h):
    """frog-leg strut with a green carving in it"""
    q=Mesh(); o=Polygon([(-w/2,0),(-w*.46,h*.13),(-w*.36,h*.20),(-w*.27,h*.55),(-w*.20,h*.80),(-w*.13,h),(w*.13,h),(w*.20,h*.80),(w*.27,h*.55),(w*.36,h*.20),(w*.46,h*.13),(w/2,0),(w*.33,0),(w*.24,h*.10),(w*.18,h*.46),(w*.09,h*.66),(-w*.09,h*.66),(-w*.18,h*.46),(-w*.24,h*.10),(-w*.33,0)]).buffer(-.008).buffer(.016).buffer(-.008); plate(q,o,.11,RED,.008,1,upright((0,.055,0)))
    S=[volute((s*w*.10,h*.24),h*.17,90,s*1.3,h*.045,h*.035) for s in (-1,1)]+[leaf((0,h*.10),90+k,h*.42,h*.06) for k in (-38,0,38)]+[leaf((s*w*.18,h*.06),90-s*60,h*.28,h*.05) for s in (-1,1)]; g=shape(S,.012); relief(q,g,Bump(S,.9),GREEN,move(0,-.01,.0),res=.007,rim=.010,tint=(1.1,1.1,1.1)); block(q,(-w*.20,.0,.01),(w*.20,.03,h*.62),'sumi',.004,tint=(1.5,2.2,1.9)); return q
def gon():
    m=Mesh(); ky,kz,k0=.75,.69,.82; sc=lambda L:[(y*ky,z*kz+k0) for y,z in L]; F=Flow(sc(H_.SIDE_LINE),6.30,2.75*ky,mid=sc(H_.MID_LINE),th=.28,roll=1.25)
    xs=[-4.5,-2.8,-1.05,1.05,2.8,4.5]; C=dict(name='gon',moss=.9,F=F,xs=xs,ys=[3.65,2.08,.50,-1.05],yp=-3.84,r=.135,zf=1.60,zn=3.70,ve=(.95,1.15,.70),steps=6,fit=dict(flowers=(.50,-1.04,-2.75,3.43),hang=(.50,-1.02,-3.68,3.52),s=.76))
    I=H_.nagare(m,C); H_.veranda(m,C); zr=7.52; ridge_box(m,-5.05,5.05,zr-.02,lift=.08,w=.36,h=(.08,.22,.12),bosses=(-3.6,-1.8,0,1.8,3.6),r=.095,y=F.yr)
    for s in (-1,1): m.join(ridge_end(1.08,.34),place((s*5.13,F.yr,6.88),s*math.pi/2)@np.diag([1.05,1,1,1.]))
    yp=C['yp']; zc=I['zc'](yp); zt=zc-.40; bar(m,(-4.9,yp,zt-.30),(4.9,yp,zt-.30),.13,.24); BE=bell(.085)
    for s in (-1,1): ng=unary_union([Polygon([(0,0),(.22,.02),(.34,.12),(.34,.20),(.24,.24),(0,.24)]),Point(.26,.17).buffer(.07)]).buffer(-.006).buffer(.012); plate(m,ng,.11,'cloth_white',.012,2,move(s*4.60,yp,zt-.30)@np.diag([s,1,1,1.])@upright((0,.055,0)),tint=(1.05,1.02,.98))
    bar(m,(-4.72,yp,0),(4.72,yp,0),.22,.28); bar(m,(-4.6,yp,.47),(4.6,yp,.47),.13,.12)
    for a,b in zip(xs[:-1],xs[1:]):
        w=b-a-.20; c=(a+b)/2; panel(m,a,b,.27,.48,yp-.02); lattice_box(m,w,.80,move(c,yp-.01,.59)); m.join(kaeru(.72,zc-zt+.02),move(c,yp,zt-.06)); m.join(BE,move(c,yp-.02,zt-.30)); tube(m,[(c,yp-.02,zt-.30),(c,yp-.02,zt-.32)],.008,'iron',6)
        block(m,(a+.1,yp+.05,1.38),(b-.1,yp+.55,1.41),'sumi',.006)
    for x,y,z in PLACES_GON: tube(m,[(x,y,z+.26),(x,y,I['low'](y)+.02)],.005,GILT,6)
    block(m,(-5.9,-4.6,-.25),(5.9,4.9,.02),'granite_pave',.02); H_.finish_hall(m,'gon',size=[12.6,10.58],ridge=7.95)
OKU=.79      # the three-bay hall at the top of the hill stairs is drawn at the size of the gon hall and made smaller: outline 9.1 x 8.3 m, height 6 m on the aerial model
PLACES_OKU=[(s*1.27*OKU,-3.50*OKU,2.95*OKU) for s in (-1,1)]
def okumiya():
    """three bays under one long roof, white walls, black lattice boxes, bells, two steps of stone below (okumiya01.jpg)"""
    m=Mesh(); ky,kz,k0=.75,.69,.82; sc=lambda L:[(y*ky,z*kz+k0) for y,z in L]; F=Flow(sc(H_.SIDE_LINE),5.76,2.75*ky,mid=sc(H_.MID_LINE),th=.28,roll=1.25)
    xs=[-3.48,-1.27,1.27,3.48]; C=dict(name='gon',moss=.8,old=1.,shut=1,gutter=0,F=F,xs=xs,ys=[3.65,2.08,.50,-1.05],yp=-3.84,r=.135,zf=1.60,zn=3.70,ve=(.95,1.15,.70),steps=6,fit=dict(flowers=(.50,-1.04,-2.75,3.43),hang=(.50,-1.02,-3.68,3.52),s=.76))
    I=H_.nagare(m,C); H_.veranda(m,C); zr=7.52; ridge_box(m,-4.5,4.5,zr-.02,lift=.08,w=.36,h=(.08,.22,.12),bosses=(-2.8,0,2.8),r=.095,y=F.yr)
    for s in (-1,1): m.join(ridge_end(1.08,.34),place((s*4.58,F.yr,6.88),s*math.pi/2)@np.diag([1.05,1,1,1.]))
    yp=C['yp']; zc=I['zc'](yp); zt=zc-.40; bar(m,(-3.9,yp,zt-.30),(3.9,yp,zt-.30),.13,.24); BE=bell(.095)
    for s in (-1,1): ng=unary_union([Polygon([(0,0),(.22,.02),(.34,.12),(.34,.20),(.24,.24),(0,.24)]),Point(.26,.17).buffer(.07)]).buffer(-.006).buffer(.012); plate(m,ng,.11,'cloth_white',.012,2,move(s*3.58,yp,zt-.30)@np.diag([s,1,1,1.])@upright((0,.055,0)),tint=(1.05,1.02,.98))
    bar(m,(-3.70,yp,0),(3.70,yp,0),.22,.28); bar(m,(-3.58,yp,.47),(3.58,yp,.47),.13,.12)
    for a,b in zip(xs[:-1],xs[1:]): w=b-a-.20; c=(a+b)/2; panel(m,a,b,.27,.48,yp-.02); lattice_box(m,w,.80,move(c,yp-.01,.59)); m.join(kaeru(.80,zc-zt+.02),move(c,yp,zt-.06)); m.join(BE,move(c,yp-.02,zt-.30)); tube(m,[(c,yp-.02,zt-.30),(c,yp-.02,zt-.32)],.008,'iron',6); block(m,(a+.1,yp-.045,1.395),(b-.1,yp+.55,1.425),'sumi',.006); block(m,(a+.12,yp-.02,1.425),(b-.12,yp+.02,1.50),WHITE,.006,tint=(1.02,1.01,.99)); tube(m,[(a+.2,yp+.02,1.50),(a+.2,yp+.02,1.74),(b-.2,yp+.02,1.74),(b-.2,yp+.02,1.50)],.011,'bronze',8)      # white paper strip and the thin rail on the box
    for x,y,z in PLACES_OKU: tube(m,[(x/OKU,y/OKU,z/OKU+.26),(x/OKU,y/OKU,I['low'](y/OKU)+.02)],.005,GILT,6)
    q=Mesh(); q.join(m,np.diag([OKU,OKU,OKU,1.])); m=q; R=np.random.default_rng(3)
    for (X0,Y0,Y1,z0,z1) in ((4.35,-4.05,3.95,-.20,.0),(4.80,-4.50,4.35,-.60,-.155)):      # two low steps: edge stones 32 cm wide with a worn, mossy arris, slabs of warm grey granite between them; the lower one reaches into the ground
        for (a,b),(c_,d) in (((-X0,Y0),(X0,Y0+.32)),((-X0,Y1-.32),(X0,Y1)),((-X0,Y0+.32),(-X0+.32,Y1-.32)),((X0-.32,Y0+.32),(X0,Y1-.32))):
            al=c_-a>d-b; t=a if al else b; e=c_ if al else d
            while t<e-.01: L=min(R.uniform(1.1,2.1),e-t); L=e-t if e-t-L<.6 else L; dz=R.normal(0,.003); block(m,(t+.003,b,z0) if al else (a,t+.003,z0),(t+L-.003,d,z1+dz) if al else (c_,t+L-.003,z1+dz),'granite_old',.016,2,tint=tuple(A(1.06,1.03,.96)*R.uniform(.84,1.10)),size=(1.3,1.1)); t+=L
        if z1>-.01:
            y=Y0+.32
            while y<Y1-.33:
                w=min(R.uniform(.48,.62),Y1-.32-y); w=Y1-.32-y if Y1-.32-y-w<.3 else w; x=-X0+.32
                while x<X0-.33: L=min(R.uniform(.7,1.3),X0-.32-x); L=X0-.32-x if X0-.32-x-L<.4 else L; block(m,(x+.003,y+.003,z1-.1),(x+L-.003,y+w-.003,z1-.003+R.normal(0,.002)),'granite_pave',.006,1,tint=tuple(A(1.04,1.0,.92)*R.uniform(.82,1.08)),size=(.8,1.2)); x+=L
                y+=w
            block(m,(-X0+.05,Y0+.05,z0),(X0-.05,Y1-.05,z1-.06),'granite_old',0,tint=(.35,.34,.31))
        else: block(m,(-X0+.05,Y0+.05,z0),(X0-.05,Y1-.05,z1-.06),'granite_old',0,tint=(.35,.34,.31))
    H_.finish_hall(m,'okumiya',size=[9.1,8.36],ridge=6.3)
def okusha():
    """gable towards the visitor, copper roof with a thick brown edge; the back is closed by a board wall with a door (the sanctuary behind it is not built)"""
    m=Mesh(); XH,YF,YR=5.0,-3.75,3.75; E=Pc([0,.9,1.8,2.7,3.6,4.3,5.0],[5.02,4.56,4.16,3.82,3.55,3.41,3.34]); TH=.30
    AL=np.linspace(0,XH,300); LL=np.r_[0,np.cumsum(np.hypot(np.diff(AL),np.diff(E(AL))))]
    for s in (-1,1): S=lambda u,v:(lambda x:np.stack([s*x,s*u,E(np.minimum(np.abs(x),XH))],-1))(np.interp(LL[-1]-v,LL,AL)-np.minimum(v,0)); copper(m,S,YF,YR,0,LL[-1],seed=20+s,h=.33,du=.6)
    x=np.r_[-np.linspace(0,XH,60)[::-1],np.linspace(0,XH,60)[1:]]; c=np.c_[x,E(np.abs(x))]; nd=normals_down(c,.5); BR=dict(mat='copper_brown',tint=(1.05,1.02,1.0)); LIP=dict(mat='copper_green',tint=(1.45,1.35,1.22))      # thick grey-brown edge, light green sheet folded over it, black line below (okusha01)
    for s,y in ((-1,YF),(1,YR)): thick_edge(m,np.c_[x,0*x+y,c[:,1]-.004],np.c_[nd[:,0],0*x,nd[:,1]],(0,s,0),TH,inset=.10,n=5,inner=.26,seed=3+s,**BR)
    for s in (-1,1): y=np.linspace(YF,YR,30); thick_edge(m,np.c_[0*y+s*XH,y,0*y+E(XH)-.004],(0,0,-1),(s,0,0),TH,inset=.10,n=5,inner=.30,seed=8,**BR)
    for s,y in ((-1,YF),(1,YR)): bow(m,np.c_[x,0*x+y+s*.012,c[:,1]-.030],.050,.042,b=.008,**LIP)
    for s in (-1,1): bow(m,[(s*(XH+.012),y_,E(XH)-.030) for y_ in np.linspace(YF,YR,12)],.050,.042,b=.008,**LIP)
    AG=Along(c); ok=rect(-XH+.18,0,XH-.18,9)
    for s in (-1,1):
        M=I4 if s<0 else place((0,0,0),math.pi); y=YF+.34; plate(m,board(c,TH-.05,TH+.03,ok),.16,'sumi_old',.004,1,M@upright((0,y+.03,0)),tint=(.55,.55,.58)); plate(m,board(c,TH-.02,TH+.15,ok),.05,WHITE,.004,1,M@upright((0,y+.01,0))); plate(m,board(c,TH+.14,TH+.36,ok),.08,RED,.007,2,M@upright((0,y+.05,0))); g_=gegyo(.62,RED,neck=.2); g_.names=['shu_new' if n==GILT else n for n in g_.names]; m.join(g_,M@move(0,y+.035,E(0)-TH-.56)); m.join(nail_cover(.05),M@move(0,y-.001,E(0)-TH-.56-.11))
    ribs=board(c,TH+.20,TH+.31,rect(-XH+.5,0,XH-.5,9)); rp=part(plate,ribs,.075,RED,.004,1,upright((0,.0375,0))); many(m,rp,[move(0,y,0) for y in np.arange(YF+.55,YR-.4,.30)]); plate(m,board(c,TH+.17,TH+.20,rect(-XH+.4,0,XH-.4,9)),YR-YF-.8,WHITE,0,1,upright((0,YR-.4,0)),tint=(.94,.93,.92))
    X1,X2=1.725,3.43; Y1=YF+1.05; ys=[Y1,Y1+1.85,Y1+3.70,YR-1.05]; zk=lambda x:float(E(abs(x)))-TH-.36
    for y in ys:
        for xx in (-X2,-X1,X1,X2):
            if abs(xx)<2 and y in ys[1:2]: pass
            sqpost(m,xx,y,.10,zk(xx)-.24,.205,.02); block(m,(xx-.18,y-.18,-.05),(xx+.18,y+.18,.105),'granite_smooth',.02); hijiki(m,.34,zk(xx)-.25,.14,.15,M=move(xx,y,0)@turn('z',90))
    for xx in (-X2,-X1,X1,X2): bar(m,(xx,YF+.42,zk(xx)-.11),(xx,YR-.42,zk(xx)-.11),.17,.20); [bar(m,(xx,e*(YR-.425),zk(xx)-.113),(xx,e*(YR-.40),zk(xx)-.118),.186,.216,GILT,b=.003) for e in (-1,1)]
    bar(m,(0,YF+.42,zk(0)-.13),(0,YR-.42,zk(0)-.13),.20,.24)
    for y in (ys[0],ys[-1]):
        N=I4 if y<0 else place((0,0,0),math.pi); d=-abs(y); bar(m,(-X1-.35,d,3.02),(X1+.35,d,3.02),.16,.26,M=N)
        for s in (-1,1): bar(m,(s*X1,d,2.62),(s*(X2+.2),d,2.62),.12,.15,M=N); bar(m,(s*X1,d,2.28),(s*X2,d,2.28),.10,.13,M=N)
        g=Polygon(np.r_[c,[[XH,0],[-XH,0]]]).buffer(0).difference(board(c,-.1,TH+.22)).intersection(rect(-X2,2.72,X2,9)).difference(rect(-X1,2.5,X1,3.15)); q=Mesh(); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,WHITE,nrm=(0,0,1)) for t in tris(g)]; m.join(q,N@upright((0,d-.03,0)))
        for x_ in np.arange(-3.3,3.4,.42): bar(m,(x_,d-.035,2.78),(x_,d-.035,max(2.8,zk(x_)-.05)),.008,.006,WHITE,b=.001,up=(0,1,0),mid=True,M=N,tint=(.7,.68,.66))
        bar(m,(0,d,3.26),(0,d,zk(0)-.10),.16,.18,up=(0,1,0),mid=True,M=N)
        for s in (-1,1): bar(m,(s*1.35,d,3.28),(s*.12,d,zk(0)-.22),.12,.15,mid=True,M=N)
    # rope, paper, straw
    sx=np.linspace(-X1+.05,X1-.05,41); ry=Y1-.20; rz=2.86+.42*(np.abs(sx)/X1)**2.6; rope(m,np.c_[sx,0*sx+ry,rz],.050+.022*(1-(np.abs(sx)/X1)**2),3,7.5,n=12)
    for s in (-1,1): rope(m,[(s*(X1-.05),ry,3.28),(s*(X1+.02),ry,3.45)],[.05,.03],3,7.5)
    zz=lambda a:float(np.interp(a,sx,rz))-.05
    for i in range(4): a=-.66+i*.44; m.join(shide(.56,.26,4,.0016,seed=i),move(a,ry-.06,zz(a)+.02)@turn('z',5*(i-1.5)))
    for i in range(5): a=-.88+i*.44; m.join(straw(.78,.060,i),move(a,ry-.01,zz(a)+.02)@turn('y',2*np.sin(i*3)))
    # fence, offering box, racks with fox-shaped tablets
    w=X1-.11; fence(m,w,move(0,Y1+.02,.08),h=.97,pitch=.20,a=.075,big=.10,base=.04,every=5,last=True); bar(m,(-w,Y1+.02,.0),(w,Y1+.02,.0),.13,.12,'sumi'); sb=Mesh(); block(sb,(-1.25,-.28,0),(1.25,.28,.72),'wood_old',.01,tint=(.9,.75,.6)); [block(sb,(x_-.02,-.24,.71),(x_+.02,.24,.75),'wood_old',.005,tint=(.9,.75,.6)) for x_ in np.arange(-1.18,1.2,.10)]; m.join(sb,move(0,Y1+.75,.25)); block(m,(-1.5,Y1+.35,-.02),(1.5,Y1+1.15,.25),'granite_rough',.02)
    fx=Polygon([(-.045,.055),(-.030,.030),(0,.036),(.030,.030),(.045,.055),(.050,.0),(.034,-.040),(0,-.085),(-.034,-.040),(-.050,.0)]).buffer(.004); tb=Mesh(); plate(tb,fx,.007,'wood_hinoki',.0015,1,upright(),tint=(1.35,1.5,1.8))
    for s in (-1,1): e=Mesh(); plate(e,affinity.scale(Polygon([(s*.012,.004),(s*.034,.018),(s*.030,.004)]),1,1),.006,'sumi',0,1,upright((0,-.0068,0)),back=False); tb.join(e)
    e=Mesh(); plate(e,Point(0,-.070).buffer(.006,8),.006,'sumi',0,1,upright((0,-.0068,0)),back=False); tb.join(e); tube(tb,[(-.012,-.004,.030),(-.006,-.006,.085),(.006,-.006,.085),(.012,-.004,.030)],.0025,'cloth_purple',5,ends=False,tint=(1.6,1.6,1.6)); R=np.random.default_rng(6)
    for s in (-1,1):
        cx=s*(X1+X2)/2; w=(X2-X1)/2-.13; fence(m,w,move(cx,Y1+.02,.08),h=.62,pitch=.20,a=.06,big=.07,base=.04,every=4,last=True); bar(m,(cx-w,Y1+.02,0),(cx+w,Y1+.02,0),.13,.12,'sumi'); Ms=[]; rk=move(cx,Y1+.05,.88)@turn('x',-24); bar(m,(-w,0,0),(w,0,0),.05,.06,M=rk); bar(m,(-w,0,.66),(w,0,.66),.05,.06,M=rk)
        for z in (.16,.32,.48): bar(m,(-w,0,z),(w,0,z),.03,.035,M=rk)
        for e in (-1,1): bar(m,(e*w,0,0),(e*w,0,.72),.05,.05,up=(0,1,0),mid=True,M=rk)
        block(m,(-w,.03,.0),(w,.045,.68),RED,.003,M=rk)
        for z in (.05,.21,.37,.53):
            for x_ in np.arange(-w+.10,w-.05,.125):
                if R.random()<.86: Ms.append(rk@move(x_+R.normal(0,.014),-.035-.012*R.random(),z+.035+R.normal(0,.006))@turn('y',R.normal(0,7))@turn('x',16))
        many(m,tb,Ms)
    # ridge and its end piece
    bow(m,[(0,YF+.20,E(0)-.03),(0,YR-.20,E(0)-.03)],.30,.16,'copper_brown',b=.02,tint=(1.0,.98,.95)); bow(m,[(0,YF+.20,E(0)+.125),(0,YR-.20,E(0)+.125)],.20,.10,'copper_brown',b=.02,tint=(.9,.9,.9)); bow(m,[(0,YF+.20,E(0)+.215),(0,YR-.20,E(0)+.215)],.30,.045,**LIP)
    for s in (-1,1): oni(m,place((0,s*(YR-.20),E(0)-.03),0 if s<0 else math.pi),w=.30,d=.26,h=.62,mat='kawara',tint=(.92,.93,.95),foot=.62,slope=.62,tubes=3,crest=False,r=.09)      # tiled end piece with its rolls, grey
    # back: closed board wall with a door and steps
    y=ys[-1]; bar(m,(-X2,y+.02,.10),(X2,y+.02,.10),.16,.20); 
    for i in range(4): block(m,(-.95,y-.30-.30*i,0),(.95,y-.30*i+.02,.72-.18*i),'granite_rough',.015)
    gilt_door(m,2.3,1.55,move(0,y+.03,.74))
    block(m,(-X2+.1,y+.005,2.28),(X2-.1,y+.045,2.66),'wood_dark',.005); block(m,(-X1+.05,y+.006,2.66),(X1-.05,y+.044,3.06),'wood_dark',.005); bar(m,(-X2,y+.02,2.30),(X2,y+.02,2.30),.10,.13)
    for s in (-1,1): block(m,(min(s*1.17,s*(X2-.1)),y,.28),(max(s*1.17,s*(X2-.1)),y+.05,2.28),'wood_dark',.005); window(m,1.1,1.1,1.95,move(s*2.45,y-.02,0),fr=RED,ft=(1,1,1))
    H_.finish_hall(m,'okusha',size=[10.0,7.5],ridge=5.2)
def pine(w,h,seed=1):
    """old pine painted on a board wall: trunk and cloud-shaped needles as thin layers of colour; origin = lower middle"""
    q=Mesh(); R=np.random.default_rng(seed); t=np.linspace(0,1,40); P=np.c_[w*(-.06+.16*np.sin(t*5.2)*(1-.3*t)),h*.86*t]; plate(q,shape([(P,w*.045*(1-.72*t)+.012)]),.004,'bark_sugi',.001,1,upright(),back=False,tint=(1.5,1.,.8)); N=[]
    for k,s_ in ((.34,-1),(.46,1),(.60,-1),(.72,1),(.86,-1)):
        i=int(k*39); p=P[i]; u=np.linspace(0,1,24); L=w*(.40-.16*k); B=np.c_[p[0]+s_*L*u,p[1]+h*.05*np.sin(u*3)-h*.03*u]; plate(q,shape([(B,w*.016*(1-.6*u)+.006)]),.004,'bark_sugi',.001,1,upright((0,-.004,0)),back=False,tint=(1.5,1.,.8)); N+=[(B[j][0],B[j][1]+h*.02,w*(.13-.03*k)*(1+.2*R.normal())) for j in (9,16,23)]
    N.append((P[-1][0],P[-1][1],w*.13))
    for i,(x,z,r) in enumerate(N):
        g=unary_union([affinity.scale(Point(x+r*a,z+r*b).buffer(r*.5,10),1.3,.62) for a,b in ((-.8,-.05),(-.35,.18),(.15,.26),(.6,.10),(.95,-.08),(0,-.05))]); plate(q,g,.004,'green',.001,1,upright((0,-.008-.0045*(i%4),0)),back=False,tint=(.55+.25*R.random(),.60+.15*R.random(),.55)); plate(q,g.buffer(-.006).difference(g.buffer(-.016)),.004,GILT,0,1,upright((0,-.0125-.0045*(i%4),0)),back=False,tint=(.75,.68,.55))
    return q
def kagura():
    """stage of dark bare wood under a bark roof, gable to the front (built with the ridge along x, then turned)"""
    m=Mesh(); X,Y=3.55,4.75; OV=1.85; R=Roof(X+OV,Y+OV,[(0,4.02),(.6,4.20),(1.3,4.45),(2.1,4.79),(3.,5.22),(4.,5.79),(5.,6.46),(5.9,7.12),(6.6,7.62)],lift=.34,run=4.2,xv=2.95,xg=2.35,thick=(.28,.38),fade=2.8); ZK=4.20
    fn=eave_frame(m,R,X,Y,0.,ZK,step=.30,ji=(.085,.11),hi=(.075,.095),slope=(.44,.28),ends=(1.02,1.58),up=(.08,.26),board='wood_dark'); hip_rafters(m,R,X,Y,fn,0.,(1.02,1.58),w=.14,h=(.19,.15)); bark_roof(m,R,step=.11,drop=.20,seed=9)
    Yc=R.Yc; tv=R.Xc-R.xv; y=np.linspace(-(Yc-tv),Yc-tv,141); t=Yc-np.abs(y); c=np.c_[y,R.F(t,np.full(len(t),tv))-.20*sd((t-tv)/1.2)]; zs=float(R.F(R.Xc-R.xg,9.))
    for s in (-1,1):
        M=place((0,0,0),s*math.pi/2); ok=rect(-9,zs-.3,9,20); d=-(R.xg+.10); plate(m,board(c,.36,.64,ok),.08,RED,.006,2,M@upright((0,d+.05,0))); plate(m,board(c,.30,.40,ok),.04,'sumi_old',.004,1,M@upright((0,d+.10,0)),back=False)
        g=Polygon(np.r_[c,[[c[-1,0],0],[c[0,0],0]]]).buffer(0).difference(board(c,-.1,.56)).intersection(rect(-9,zs+.1,9,20)); w0=g.bounds
        for x_ in np.arange(w0[0],w0[2],.17):
            h=g.intersection(rect(x_+.002,0,x_+.168,30)); [plate(m,k,.03,RED,.003,1,M@upright((0,-(R.xg-.10),0)),back=False,tint=np.array(tone())*.9) for k in getattr(h,'geoms',[h]) if k.geom_type=='Polygon' and k.area>.002]
        L=w0[2]+.2; bar(m,(-L,-(R.xg+.02),zs-.06),(L,-(R.xg+.02),zs-.06),.14,.24,M=M); bar(m,(0,-R.xg,zs+.18),(0,-R.xg,c[:,1].max()-.9),.22,.18,up=(0,1,0),mid=True,M=M); bar(m,(-L*.55,-R.xg,zs+.95),(L*.55,-R.xg,zs+.95),.14,.22,M=M)
        AG=Along(c); yp=d-.045; m.join(apex_plate(c,.35,.66,.95,M,yp,r=.16)); q=gegyo(.72,GILT,neck=.25); m.join(q,M@move(0,d+.03,AG.at(0,.64)[1]-.10))
        for e in (-1,1): AG.put(m,foliage_plate(.78,.32,res=.0075),AG.find(e*1.95,.5),.50,M,yp); AG.put(m,mouth_plate(1.0,.30,1 if e<0 else 0,1 if e>0 else 0,crest=False,res=.0075),AG.find(e*(abs(w0[0])-.15),.5),.50,M,yp)
    zr=7.50; ridge_box(m,-2.55,2.55,zr,lift=.05,w=.42,h=(.10,.24,.14),mat='kawara',tint=(.8,.82,.85),bosses=())
    for s in (-1,1): q=ridge_end(1.15,.36,mat='kawara',tint=(.85,.87,.9)); q.names=['kawara' if n==GILT else n for n in q.names]; m.join(q,place((s*2.62,0,6.90),s*math.pi/2))
    # front = +x side of this frame. Stage floor, posts, beams
    zf=1.0; YS=Y-.35; XS=X-.15
    k=34
    for i in range(k): a=-YS+i*2*YS/k; block(m,(-XS,a+.0015,zf-.05),(XS+.35,a+2*YS/k-.0015,zf),'wood_floor',.003,tint=np.array((.95,.82,.74))*np.array(tone()))
    for s in (-1,1): bar(m,(-XS,s*YS,zf-.30),(XS+.30,s*YS,zf-.30),.16,.25)
    for x in (-XS,XS+.25): bar(m,(x,-YS-.1,zf-.30),(x,YS+.1,zf-.30),.16,.25); 
    for y_ in (-3.1,0,3.1): m.join(scroll_plate(.20,.17,res=.008),place((XS+.34,y_,zf-.17),math.pi/2))
    for x in (-X+.15,X-.15):
        for s in (-1,1): sqpost(m,x,s*(Y-.20),.05,ZK-.20,.27,.03); block(m,(x-.26,s*(Y-.20)-.26,-.05),(x+.26,s*(Y-.20)+.26,.07),'granite_smooth',.03); m.join(part(masu,.42,.18),move(x,s*(Y-.20),ZK-.42))
    for M,H,o in ((I4,X,Y),(place((0,0,.005),math.pi/2),Y,X),(place((0,0,0),math.pi),X,Y),(place((0,0,.005),-math.pi/2),Y,X)): bar(m,(-H-.5,-o,ZK-.22),(H+.5,-o,ZK-.22),.20,.21,M=M); bar(m,(-H,-o+.17,ZK-.72),(H,-o+.17,ZK-.72),.15,.28,M=M)
    for x in np.arange(0,Y,.95):
        for s in (-1,1) if x>0 else (1,): pass
    for (x,s) in [(a,e) for a in (-2.85,-.95,.95,2.85) for e in (1,)]: m.join(part(masu,.24,.20),move(X-.16,x,ZK-.45))
    q=Mesh(); q.add('solid',[(-X,-Y,ZK-.02),(-X,Y,ZK-.02),(X,Y,ZK-.02),(X,-Y,ZK-.02)],[(0,1,2),(0,2,3)],[(0,0),(0,9.5),(7.1,9.5),(7.1,0)],'wood_dark',nrm=(0,0,-1),tint=(.9,.8,.75)); m.join(q)
    for i in range(20): a=-Y+i*2*Y/19; bar(m,(-X,a,ZK-.08),(X,a,ZK-.08),.05,.055)
    # back wall with painted pine, side railing, purple curtain with two white flowers
    n=26
    for i in range(n): a=-YS+i*2*YS/n; block(m,(-X+.02,a+.001,zf),(-X+.06,a+2*YS/n-.001,ZK-.72),'wood_dark',.003,tint=np.array((1.5,1.25,1.1))*np.array(tone()))
    F=place((-X+.06,0,zf),math.pi/2); m.join(pine(3.6,2.7,2),F@move(-1.55,-.006,.10)@np.diag([1,2.1,1,1.])); m.join(pine(3.0,2.4,5),F@move(2.1,-.006,.10)@np.diag([1,2.1,1,1.]))
    for a in (-2.2,0,2.2): bar(m,(a,-.03,0),(a,-.03,2.9),.12,.10,up=(0,1,0),mid=True,M=F); [m.join(flower(.045,12),F@move(a+e*.35,-.02,1.0)) for e in (-1,1)]
    G=place((X-.02,0,ZK-.74),math.pi/2); W=2*Y-.75;  u=np.linspace(-1,1,121); v=np.linspace(0,1,40); U,V=np.meshgrid(u,v[::-1]); drop=.62+1.55*np.abs(U)**1.25; fold=.055*np.sin(U*46+2.2*np.abs(U)*V*6)*(.15+V)*(1-.45*np.abs(U))+.05*np.sin(U*17)*V; Pq=np.stack([U*W/2*(1-.02*V),-.10-fold,-V*drop],-1); H1=Mesh(); skin(H1,Pq,'cloth_purple',uv=np.stack([U*W/2,-V*drop],-1),tint=(.62,.62,.72)); B=Pq.copy(); B[...,1]+=.004; skin(H1,B,'cloth_purple',uv=np.stack([U*W/2,-V*drop],-1),flip=True,tint=(.55,.55,.65)); m.join(H1,G)
    from scipy.interpolate import RegularGridInterpolator as RG; fy=RG((v,u),(-.10-fold)[::-1]); fz=RG((v,u),(-V*drop)[::-1])
    for s in (-1,1):      # twelve white petals and an eye, laid on the folds
        cu_,cv_=s*.60,.50; L=W/2
        for j in range(13):
            a=j*np.pi/6; pg=Point(0,0).buffer(.085,16) if j==12 else Polygon([(r*np.cos(a+d),r*np.sin(a+d)) for r,d in ((.11,-.10),(.25,-.19),(.40,-.225),(.455,-.16),(.475,0),(.455,.16),(.40,.225),(.25,.19),(.11,.10))]).buffer(-.012).buffer(.008); pg=pg.segmentize(.05); I_=np.array([(x,z) for x in np.arange(-.5,.5,.035) for z in np.arange(-.5,.5,.035)]); I_=I_[shapely.contains_xy(pg.buffer(-.012),I_[:,0],I_[:,1])]; P_=np.r_[np.array(pg.exterior.coords)[:-1],I_]; T=Delaunay(P_,qhull_options='QJ').simplices; ct=P_[T].mean(1); T=T[shapely.contains_xy(pg,ct[:,0],ct[:,1])]; cr=np.cross(np.c_[P_[T[:,1]]-P_[T[:,0]],0*T[:,0]],np.c_[P_[T[:,2]]-P_[T[:,0]],0*T[:,0]])[:,2]; T[cr<0]=T[cr<0][:,::-1]; T=T[np.abs(cr)>1e-9]
            uu=np.clip(cu_+P_[:,0]/L,-1,1); dr=.62+1.55*np.abs(uu)**1.25; d0=.62+1.55*abs(cu_)**1.25; vv=np.clip((cv_*d0-P_[:,1])/dr,0,1); Q=np.c_[uu*L*(1-.02*vv),fy((vv,uu))-.0105,-vv*dr]; q=Mesh(); q.add('solid',Q,T,P_,'cloth_white',nrm=(0,-1,0),tint=(1.1,1.08,1.1)); m.join(q,G)
    m.join(tassel(.34,.05,low='cloth_red'),G@move(0,-.16,-.60)); tube(m,[(0,-.16,.02),(0,-.17,-.60)],.008,'cloth_red',8,M=G)
    for s in (-1,1): bar(m,(-X+.3,s*(Y-.20),zf+.62),(X-.3,s*(Y-.20),zf+.62),.06,.07); bar(m,(-X+.3,s*(Y-.20),zf+.32),(X-.3,s*(Y-.20),zf+.32),.045,.05); [bar(m,(x_,s*(Y-.20),zf),(x_,s*(Y-.20),zf+.62),.06,.06,up=(0,1,0),mid=True) for x_ in np.linspace(-X+.5,X-.5,6)]
    # black low fence with crossed bars round the stage
    for M,H,o in ((I4,X+.95,Y+.75),(place((0,0,0),math.pi/2),Y+.75,X+.95),(place((0,0,0),math.pi),X+.95,Y+.75)):
        n=max(2,int(round(2*H/1.5))); xs=np.linspace(-H,H,n+1)
        for x_ in xs[:-1]: sqpost(m,x_,-o,0,.82,.085,.01,'sumi',M=M)
        for z in (.12,.66): bar(m,(-H,-o,z),(H,-o,z),.05,.07,'sumi',M=M)
        for a,b in zip(xs[:-1],xs[1:]): bar(m,(a,-o+.012,.19),(b,-o+.012,.64),.022,.05,'sumi',M=M,caps=False); bar(m,(a,-o-.012,.64),(b,-o-.012,.19),.022,.05,'sumi',M=M,caps=False)
    for s in (-1,1): panel(m,-XS,XS,.02,zf-.30,-YS+.05,place((0,0,0),0 if s<0 else math.pi),'wood_dark')
    panel(m,-YS,YS,.02,zf-.30,-XS-.10,place((0,0,0),math.pi/2),'wood_dark')
    k=Mesh(); k.join(m,place((0,0,0),-math.pi/2)); H_.finish_hall(k,'kagura',swap={'shu_new':'wood_dark'},size=[2*R.Yc,2*R.Xc],ridge=8.1)
def bridge():
    """the covered way that leads to the stage from the left (x from -11.6 to -4.5 in the frame of the stage), boards at the back, railing in front, bark roof with a tiled ridge"""
    m=Mesh(); x0,x1=-11.6,-4.55; yc=1.9; w=1.05; zf=1.0; q=Mesh(); gable_roof(q,x0-.5,x1+.55,w+.85,[(0,3.02),(.5,3.20),(1.0,3.45),(1.5,3.80),(w+.85,4.15)],thick=.20,verge=(1,0)); m.join(q,move(0,yc,0)); ridge_box(m,x0-.35,x1+.5,4.08,lift=.02,w=.30,h=(.06,.14,.09),mat='kawara',tint=(.8,.82,.85),y=yc); q=ridge_end(.62,.24,mat='kawara',tint=(.85,.87,.9)); q.names=['kawara' if n==GILT else n for n in q.names]; m.join(q,place((x0-.38,yc,3.78),-math.pi/2))
    xs=np.linspace(x0,x1-.1,5)
    for x in xs:
        for s in (-1,1): sqpost(m,x,yc+s*w,.05,2.94,.16,.018); block(m,(x-.15,yc+s*w-.15,-.05),(x+.15,yc+s*w+.15,.06),'granite_rough',.02)
        bar(m,(x,yc-w,2.80),(x,yc+w,2.80),.12,.15)
    for s in (-1,1): bar(m,(x0-.3,yc+s*w,2.92),(x1+.3,yc+s*w,2.92),.14,.14); bar(m,(x0-.1,yc+s*w,zf-.20),(x1,yc+s*w,zf-.20),.13,.20)
    n=int((x1-x0)/.22)
    for i in range(n): a=x0+i*(x1-x0)/n; block(m,(a+.0015,yc-w-.12,zf-.045),(a+(x1-x0)/n-.0015,yc+w,zf),'wood_floor',.003,tint=np.array((.95,.82,.74))*np.array(tone())); block(m,(a+.001,yc+w+.0,zf),(a+(x1-x0)/n-.001,yc+w+.03,2.92),'wood_dark',.002,1,tint=np.array((1.3,1.1,1.))*np.array(tone()))
    for z,t in ((zf+.30,.045),(zf+.60,.055)): bar(m,(x0,yc-w,z),(x1,yc-w,z),.05,t)
    for M in (move(0,yc,0),move(0,yc,0)@place((0,0,0),math.pi)):
        c=(x0+x1)/2*(1 if M[0,0]>0 else -1); xr=c+(np.arange(-15,15)+.5)*.24; eave_row(m,xr,-.1,3.62,-w-.70,2.93,.06,.075,M,mat=RED); q=Mesh(); skin(q,np.stack([np.c_[np.array([c-3.9,c+3.9]),[-.1]*2,[3.70]*2],np.c_[np.array([c-3.9,c+3.9]),[-w-.72]*2,[3.005]*2]]),'wood_dark'); m.join(q,M)
    panel(m,x0,x1,.02,zf-.20,yc-w+.05,I4,'wood_dark'); H_.finish_hall(m,'kagura_bridge',swap={'shu_new':'wood_dark'},note='covered way left of the stage, same frame as halls/kagura')
if 'gon' in who: gon()
if 'kagura' in who: kagura(); bridge()
if 'okusha' in who: okusha()
if 'okumiya' in who: okumiya()
