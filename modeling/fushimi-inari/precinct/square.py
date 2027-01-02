"""Square of the inner hall: wall of round stones with the red fence, way up the mountain with its steps, foxes and great torii, hut of the weighing stones, racks, tent, sales house, sanctuary behind the hall. square.py [names] -> geo/precinct/*, entries for out/place_precinct.json. The slabs on the ground come from stone/"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from parts import *; from common import ashlar,coping
WHO=sys.argv[1:]; H=at('okusha')      # frame of the hall: people come from -y
WALL=Path([(257.35,-57.9),(257.55,-59.35),(277.3,-59.6),(277.5,-79.),(275.4,-88.5)],.8)
tw=lambda s:np.interp(s,[0,1.4,3.,9.,15.,21.2,24.,33.,41.,46.,50.9],[1.55,1.9,2.25,2.7,3.15,3.5,3.55,3.45,3.1,2.75,2.3])
TR=Path([(253.3,-61.0),(253.2,-57.),(252.6,-49.)],.5); TRr=Path([(256.5,-49.),(257.1,-57.),(257.2,-60.0)],.5)
ty=lambda y:60.+np.interp(-np.asarray(y,float),[49.,53.,58.2,59.6,61.7,61.75],[2.15,1.55,.88,.85,.0,.0]); cx=lambda y:np.interp(-np.asarray(y,float),[49.,57.,61.],[254.4,255.15,255.25])      # height and middle of the way along its course
def walls():
    m=Mesh(); n=cobbles(m,WALL,tw,seed=1); coping_line(m,WALL,tw,.1,WALL.len-.05); pickets(m,WALL,lambda s:tw(s)+.07,1.6,20.4,1.28,.100,.062); pickets(m,WALL,lambda s:tw(s)+.07,22.1,WALL.len-.2,1.05,.165,.066); print('stones',n); done('wall_square',m)
    b=Mesh(); bank(b,WALL,tw); done('bank_square',b)
WW=Path([(249.75,-67.4),(250.0,-61.6),(252.55,-60.55)],1.1); tww=lambda s:np.interp(s,[0,1.,3.,6.,8.6],[.9,1.35,1.7,1.9,1.75])
def west():
    """low wall below the slope between the end of the left tunnel and the steps"""
    m=Mesh(); cobbles(m,WW,tww,size=(.36,.25),seed=5,batter=.14); coping_line(m,WW,tww,.05,WW.len-.05); done('wall_west',m); b=Mesh(); bank(b,WW,tww,4.); done('bank_west',b)
def _heights():
    def foot(P_): return lambda s:np.maximum(ty(P_.at(np.atleast_1d(s))[0][:,1])-60.,0) if np.ndim(s) else float(np.maximum(ty(P_.at(A(s))[0][0,1])-60.,0))
    bl,br=foot(TR),foot(TRr); tl=lambda s:bl(s)+np.interp(s,[0,1.5,5,12],[1.15,1.2,1.0,.9]); tr=lambda s:br(s)+np.interp(s,[0,6,10,11.1],[.9,1.0,1.1,1.15]); return tl,tr,bl,br
TLR=_heights()
def trail():
    """five worn steps, side walls, earth and flags of the way"""
    m=Mesh(); R=np.random.default_rng(8); hw=1.55
    for i in range(5):
        y0=-61.68+i*.42; x=-hw-.1; z=60.+.17*(i+1)
        while x<hw+.05:
            L=min(R.uniform(.7,1.25),hw+.1-x); L=hw+.1-x if hw+.1-x-L<.4 else L; block(m,A(cx(y0)+x+.003,y0+R.normal(0,.006),z-.20)-O,A(cx(y0)+x+L-.003,y0+.47,z+R.normal(0,.004))-O,'granite_old',.016,2,tint=tuple(A(1.0,.98,.93)*R.uniform(.82,1.12)),size=(1.2,1.8)); x+=L
    X,Y=np.meshgrid(np.linspace(-1.75,1.75,19),np.linspace(-59.6,-48.5,46)); Z=ty(Y)+.012*gf(R.normal(0,1,X.shape),1.2)*3-.05*(X/1.75)**2+.02; P=np.stack([X+cx(Y),Y,Z],-1)-O; skin(m,P,'mix:litter+soil+moss',uv=np.stack([X,Y],-1),tint=np.stack([np.clip(.15+.35*np.abs(X/1.75)**2,0,1),np.full(X.shape,.85),np.clip(.1+.3*np.abs(X/1.75)**3,0,1)],-1).reshape(-1,3))
    y=-59.5      # worn flags in the middle of the way
    while y<-49.2:
        L=R.uniform(.42,.66); z0,z1=float(ty(y))+.045,float(ty(y+L))+.045; c=float(cx(y+L/2)); a=-.62
        while a<.6:
            w=min(R.uniform(.38,.72),.64-a); w=.64-a if .64-a-w<.25 else w; q=Mesh(); block(q,(a+.006,.006,-.10),(a+w-.006,L-.006,0),'granite_old',.014,2,tint=tuple(A(1.,.98,.94)*R.uniform(.78,1.1)),size=(1.5,1.6)); m.join(q,move(c-O[0],y-O[1],z0-O[2])@turn('x',math.degrees(math.atan2(z1-z0,L)))@turn('y',R.normal(0,.5))); a+=w
        y+=L
    tl,tr,bl,br=TLR; cobbles(m,TR,tl,bl,(.40,.27),21,.14); cobbles(m,TRr,tr,br,(.40,.27),22,.14); done('trail',m); b=Mesh(); bank(b,TR,tl,3.2); bank(b,TRr,tr,2.6); done('bank_trail',b)
def pedestal():
    """tall granite base of a fox: two big blocks, three steps, table with a moulded edge (fox stands at 2.08 m)"""
    m=Mesh(); R=np.random.default_rng(4); g=lambda a=1.:dict(tint=tuple(A(.98,.97,.92)*a*R.uniform(.9,1.08)),size=(1.4,1.2))
    for s in (-1,1): block(m,(min(0,s*.66)+.002,-.62,-.10),(max(0,s*.66)-.002,.62,.34),'granite_old',.02,**g(.9))
    block(m,(-.58,-.54,.34),(.58,.54,1.10),'granite_old',.018,**g()); block(m,(-.50,-.552,.44),(.50,-.535,1.0),'granite_old',.005,**g(1.04))
    block(m,(-.62,-.58,1.10),(.62,.58,1.27),'granite_old',.022,**g(1.05)); block(m,(-.47,-.44,1.27),(.47,.44,1.47),'granite_old',.018,**g(.95)); block(m,(-.36,-.34,1.47),(.36,.34,1.64),'granite_old',.018,**g(1.02)); lp=[(.30,1.64),(.28,1.69),(.26,1.72),(.33,1.79),(.37,1.845),(.375,1.875),(.36,1.89),(.01,1.89)]
    for (a,z0),(b,z1) in zip(lp[:-1],lp[1:]): c=lambda r,z:[(-r,-r*1.25,z),(r,-r*1.25,z),(r,r*1.25,z),(-r,r*1.25,z),(-r,-r*1.25,z)]; skin(m,np.array([c(a,z0),c(b,z1)]),'granite_old',smooth=False,**g())
    block(m,(-.24,-.32,1.89),(.24,.34,2.08),'granite_old',.02,**g(.95)); done('pedestal_tall',m)
def great(W=2.95,H=3.75,r0=.170,seed=3,foot=.62,name='torii_trail',zl=2.79):
    """great torii with its plaque over the steps; letters of 'offered' on the posts"""
    m=torii(W,H,r0,True,seed,foot); J=json.load(open(TEX+'/signs.json'))['honou']['items']; r=r0+.002
    for s,it in ((1,'ho_1'),(-1,'no_1')):
        u0,v0,u1,v1=J[it]['uv']; th=np.linspace(-.95,.95,13); P=[];N=[]
        for z in np.linspace(zl-r0,zl+r0,7): x0=s*(W/2-.045*W*z/H); P.append(np.c_[x0+(r+.002)*np.sin(th),-(r+.002)*np.cos(th),0*th+z]); N.append(np.c_[np.sin(th),-np.cos(th),0*th])
        U,V=np.meshgrid(np.linspace(u0,u1,13),np.linspace(v0,v1,7)); m.add('sign',np.concatenate(P),grid_tri(7,13),np.c_[U.ravel(),V.ravel()],'honou',nrm=np.concatenate(N))
    done(name,m)
def gatehut():
    """small gabled gate of grey wood in the corner of the wall, closed, on a granite step"""
    m=Mesh(); W=dict(mat='wood_old',tint=(.78,.66,.56)); R=np.random.default_rng(3); block(m,(-1.12,-.62,-.1),(1.12,.35,.17),'granite_rough',.02,tint=(1.,1.,.96)); block(m,(-1.3,-.95,-.1),(1.3,-.60,.06),'granite_rough',.02,tint=(.95,.95,.92))
    for s in (-1,1): block(m,(s*.98-.075,-.075,.17),(s*.98+.075,.075,2.30),W['mat'],.008,tint=W['tint']); bar(m,(s*.98,-.72,2.26),(s*.98,.30,2.26),.10,.13,**W)
    bar(m,(-1.25,0,2.12),(1.25,0,2.12),.13,.17,**W); bar(m,(-1.0,0,1.86),(1.0,0,1.86),.09,.08,**W); bar(m,(0,0,2.29),(0,0,2.60),.10,.12,up=(0,1,0),mid=True,**W)
    for s in (-1,1):
        for i in range(6): x=s*(.02+.145*i); block(m,(min(x,x+s*.142),-.030,.24),(max(x,x+s*.142),.0,1.84),'wood_old',.004,tint=tuple(A(.80,.70,.60)*R.uniform(.82,1.12)))
        for z in (.36,1.0,1.62): bar(m,(s*.03,.03,z),(s*.90,.03,z),.05,.09,**W)
        tube(m,[(s*.10,-.05,1.05),(s*.10,-.075,1.0),(s*.10,-.05,.95)],.008,'iron',8)
    sgn(m,'keep_off',.17,.24,move(-.45,-.036,1.35)); hz=Pc([0,.5,1.0],[2.70,2.37,2.16])
    for s in (-1,1):
        S_=lambda u,v:(lambda y:np.stack([-s*u,s*y,hz(y)],-1))(np.clip(1.0-v*.90,0,1.05)); copper(m,S_,-1.42,1.42,0,1.11,h=.277,w=.9,du=.7,seed=3+s); y=np.linspace(-1.42,1.42,6); thick_edge(m,np.c_[-s*y,0*y+s*1.0,0*y+2.155],(0,0,-1),(0,s,0),.07,inset=.02,n=2,inner=.30)
        q=Mesh(); skin(q,np.array([[(-1.40,s*.99,2.085),(1.40,s*.99,2.085)],[(-1.40,s*.5,2.295),(1.40,s*.5,2.295)],[(-1.40,0,2.62),(1.40,0,2.62)]]),'wood_old',flip=s>0,tint=(.62,.52,.45)); m.join(q)
        for x in np.arange(-1.3,1.35,.2): bar(m,(x,s*.97,2.03),(x,s*.5,2.235),.045,.055,**W); bar(m,(x,s*.5,2.235),(x,0,2.555),.045,.055,**W)
        for x in (-1.43,1.43): bar(m,(x,s*1.02,1.985),(x,s*.49,2.215),.035,.15,**W); bar(m,(x,s*.51,2.205),(x,0,2.535),.035,.15,**W)
    bow(m,[(-1.45,0,2.67),(0,0,2.66),(1.45,0,2.67)],.17,.13,'copper_green',b=.02,tint=(1.1,1.05,1.)); done('gatehut',m)
def emarack():
    """long red rack under a black roof, fox tablets in four rows on both sides"""
    m=Mesh(); R=np.random.default_rng(5); L=3.4
    for x in (-L/2+.2,0,L/2-.2): block(m,(x-.07,-.07,-.1),(x+.07,.07,.34),'wood_old',.008,tint=(.6,.5,.42)); block(m,(x-.055,-.055,.34),(x+.055,.055,2.10),RED,.006); bar(m,(x,-.52,2.02),(x,.52,2.02),.07,.08)
    block(m,(-L/2+.1,-.012,.78),(L/2-.1,.012,1.86),RED,.003,tint=(.92,.92,.92))
    for z in (.72,1.02,1.32,1.62,1.88): [bar(m,(-L/2+.02,s*.045,z),(L/2-.02,s*.045,z),.032,.045) for s in (-1,1)]
    for s in (-1,1):
        P=[(s*.60,2.03),(s*.30,2.17),(0,2.36)]; q=Mesh(); skin(q,np.array([[(-L/2-.28,y,z+.03),(L/2+.28,y,z+.03)] for y,z in P]),'sumi_old',flip=s>0,tint=(.8,.8,.82)); skin(q,np.array([[(-L/2-.27,y*.99,z),(L/2+.27,y*.99,z)] for y,z in P]),'wood_dark',flip=s<0); m.join(q); bar(m,(-L/2-.28,s*.60,2.005),(L/2+.28,s*.60,2.005),.03,.055,'sumi_old'); [bar(m,(x,s*.58,1.965),(x,0,2.29),.035,.045) for x in np.arange(-L/2-.2,L/2+.25,.34)]
        for e in (-1,1): bar(m,(e*(L/2+.285),s*.61,1.97),(e*(L/2+.285),0,2.33),.028,.10)
    bow(m,[(-L/2-.31,0,2.36),(L/2+.31,0,2.36)],.13,.09,'sumi_old',b=.02); T=[fox_tablet(i) for i in range(30)]; Ms=[[] for _ in T]
    for s in (-1,1):
        for z in (1.90,1.64,1.34,1.04):
            for x in np.arange(-L/2+.22,L/2-.2,.118):
                if R.random()<(.80 if s<0 else .5): Ms[int(R.integers(20)) if R.random()<.74 else 20+int(R.integers(10))].append(move(x+R.normal(0,.02),s*(.066+.022*R.random()),z+.01)@rot((0 if s<0 else 180)+R.normal(0,9))@turn('y',R.normal(0,8))@turn('x',R.uniform(-2,7)))
    [many(m,t,M) for t,M in zip(T,Ms)]; done('ema_rack_long',m)
def omokaru():
    """roof of bark and bamboo on brown posts with carved arms over the two lanterns whose balls people lift; notices, offering box, rope"""
    m=Mesh(); R=np.random.default_rng(6); W=dict(mat='wood_dark',tint=(1.95,1.45,1.10)); x0,y0=1.55,.72; old=lambda a=1.:dict(mat='wood_old',tint=tuple(A(.80,.66,.52)*a*R.uniform(.85,1.1)),size=(1.2,2.2))
    for x in (-x0,x0):
        for y in (-y0,y0): block(m,(x-.07,y-.07,.60),(x+.07,y+.07,2.28),W['mat'],.01,tint=tuple(A(*W['tint'])*R.uniform(.85,1.1)),size=(.6,2.2)); block(m,(x-.0705,y-.0705,.05),(x+.0705,y+.0705,.602),**{'bev':.01,**old(.62)}); block(m,(x-.14,y-.14,-.08),(x+.14,y+.14,.07),'granite_rough',.02)
        bar(m,(x,-.95,2.26),(x,.95,2.26),.11,.14,W['mat'],tint=W['tint'],size=(.5,2.)); [bar(m,(x,e*.949,2.26),(x,e*1.15,2.26),.1102,.1402,**old()) for e in (-1,1)]
    for y in (-y0,y0):
        bar(m,(-1.80,y,2.38),(1.80,y,2.38),.11,.15,W['mat'],tint=tuple(A(*W['tint'])*R.uniform(.8,1.1)),size=(.5,2.)); [bar(m,(e*1.799,y,2.38),(e*2.05,y,2.38),.1102,.1502,**old(.95)) for e in (-1,1)]; bar(m,(-x0,y,1.98),(x0,y,1.98),.07,.11,**old(.9))
    arm=Polygon([(0,0),(.52,0),(.52,-.07),(.44,-.10),(.40,-.17),(.30,-.19),(.24,-.28),(.13,-.30),(.09,-.42),(0,-.44)])
    for x in (-x0,x0):
        e=-np.sign(x)
        for y in (-y0,y0): plate(m,affinity.scale(arm,e,1,origin=(0,0)),.05,W['mat'],.006,1,upright((x+e*.07,y+.025,2.37)),tint=W['tint'])
    for s in (-1,1):      # bark boards held by split bamboo
        n=9
        for i in range(n):
            a=-2.3+i*4.6/n; j=.006*R.normal(); q=Mesh(); P=np.array([[(a+.004,s*1.30,2.34),(a+4.6/n-.004,s*1.30,2.34)],[(a+.004,s*.65,2.63+j),(a+4.6/n-.004,s*.65,2.63+j)],[(a+.004,0,2.90),(a+4.6/n-.004,0,2.90)]]); skin(q,P,'hiwada',flip=s>0,tint=tuple(A(1.25,1.05,.85)*R.uniform(.85,1.15))); skin(q,P-A(0,0,.022),'wood_dark',flip=s<0,tint=(1.1,.85,.65)); m.join(q)
        bar(m,(-2.3,s*1.30,2.318),(2.3,s*1.30,2.318),.03,.03,'bamboo',tint=(.8,.7,.5)); [tube(m,[(-2.34,s*y,z),(2.34,s*y,z)],.016,'bamboo',10,tint=(.85,.72,.48)) for y,z in ((1.24,2.385),(.86,2.555),(.48,2.72),(.12,2.875))]; [tube(m,[(x,s*1.31,2.37),(x,0,2.935)],.014,'bamboo',8,tint=(.78,.66,.44)) for x in np.arange(-2.2,2.25,.55)]
        for x in np.arange(-2.1,2.15,.42): bar(m,(x,s*1.26,2.285),(x,0,2.835),.04,.05,**W)
    tube(m,[(-2.38,0,2.94),(2.38,0,2.94)],.045,'bamboo',14,tint=(.7,.6,.42))
    for s in (-1,1): m.join(omo_lantern(3+s),move(s*.62,.12,.0)@rot(3*s))
    block(m,(-1.25,-.42,-.10),(1.25,.62,.025),'granite_pave',.012,tint=(.95,.93,.9)); sx=np.linspace(-x0,x0,41); rope(m,np.c_[sx,0*sx-y0+.02,1.93-.16*np.cos(sx/x0*np.pi/2)],.011,3,8,n=7,seg=8)
    for a in (-.75,-.1,.55): m.join(shide(.26,.08,4,.0014,seed=int(a*9)+20),move(a,-y0+.015,1.77+.05*abs(a)))
    for a in np.linspace(-1.25,1.25,9): tube(m,[(a,-y0+.02,1.80),(a+.01*R.normal(),-y0+.02,1.80-R.uniform(.25,.42))],.0045,'rope',5)
    def board(x,y,item,w,h,z,a,mat='wood_old',tint=(.95,.82,.68)):      # notice with its own small roof on two posts
        q=Mesh(); boardplate(q,item,w,h,.03,move(0,0,z),mat,tint)
        for s in (-1,1): block(q,(s*w*.30-.028,.012,-.1),(s*w*.30+.028,.05,z+h/2),mat,.005,tint=tint); bar(q,(s*(w/2+.11),.01,z+h/2+.02),(0,.01,z+h/2+.13),.13,.022,mat,tint=tint)
        m.join(q,move(x,y,0)@rot(a))
    board(-1.32,-1.02,'omo_long',.66,.78,1.34,12); board(.03,-.30,'omo_small',.30,.42,1.38,0,'wood_old',(.85,.62,.45)); sgn(m,'omo_paper',.20,.25,move(-.66,-y0-.012,1.24)); m.join(box_offer(.46,.30,.44,RED,(1,1,1)),move(1.18,-.72,0)); sgn(m,'price_5',.20,.14,move(1.18,-.874,.25)); done('omokaru',m)
def strips():
    """ropes between posts, full of knotted paper strips"""
    m=Mesh(); R=np.random.default_rng(9); L=2.2
    for x in (-L/2,0,L/2): block(m,(x-.04,-.04,-.1),(x+.04,.04,1.66),RED,.005); block(m,(x-.042,-.042,1.655),(x+.042,.042,1.73),'sumi',.004)
    Ks=[knot(i) for i in range(10)]; Ms=[[] for _ in Ks]
    for z_ in (1.52,1.24,.96,.68):
        tube(m,[(-L/2,0,z_),(-L/4,0,z_-.014),(0,0,z_),(L/4,0,z_-.017),(L/2,0,z_)],.0045,'rope',8); full=np.interp(np.arange(-L/2,L/2,.01),np.linspace(-L/2,L/2,9),R.uniform(.35,1.05,9)); x=-L/2+.06
        while x<L/2-.05:
            if abs(x)>.055 and R.random()<full[min(len(full)-1,int((x+L/2)/.01))]: sag=-.014*np.sin(np.pi*((x%(L/2))/(L/2))); Ms[R.integers(10)].append(move(x,R.normal(0,.002),z_+sag)@rot((180 if R.random()<.45 else 0)+R.normal(0,11))@turn('y',R.normal(0,7)))
            x+=R.uniform(.019,.040)
    for K,M_ in zip(Ks,Ms): many(m,K,M_)
    done('paper_strips',m)
def ribbon(m,P,W,w,t=.0011,tint=(1,1,1)):
    """strip of folded paper along points P, W = direction of its width at each point: two leaves that gape a little at the open edge, sharp folds at the points"""
    P,W=np.array(P,float),unit(np.array(W,float)); T=np.gradient(P,axis=0); N=unit(np.cross(T,W)); g=np.linspace(0,1,len(P))[:,None]
    for off,tt in ((t,1.),(-t*1.6,.93)): a=P+W*w/2+N*off; b=P-W*w/2+N*off*(1+2.2*g); S=np.stack([a,(a+b)/2+N*off*.5,b],1); skin(m,S,'paper',flip=off<0,tint=tuple(A(*tint)*tt))
    for e,o in ((1,1),(-1,1.)): S=np.stack([P+e*W*w/2+N*t,P+e*W*w/2-N*t*1.6],1); skin(m,S,'paper',flip=e>0,tint=tuple(A(*tint)*.86))
def knot(seed):
    """fortune slip folded to a narrow band and tied round the rope: loop, crossing band, two unequal tails with creases"""
    R=np.random.default_rng(900+seed); K=Mesh(); w=R.uniform(.012,.017); c=tuple(A(1.08,1.06,1.0)*R.uniform(.86,1.02)*A(1,R.uniform(.975,1.),R.uniform(.93,1.)))
    a=np.linspace(-.35,2*np.pi-.9,11); ribbon(K,np.c_[.004*np.sin(a*.5),-.0085*np.cos(a),.0085*np.sin(a)+.001],np.tile(A(1,0,.12),(11,1)),w*1.05,tint=c); ribbon(K,[(-.009,-.0095,.007),(-.002,-.0125,.001),(.008,-.0105,-.009)],[(.5,0,.85)]*3,w*.9,tint=tuple(A(*c)*.97))
    for s in (-1,1):
        L=R.uniform(.045,.105); ang=math.radians(R.uniform(6,42)); d=A(s*math.sin(ang),-.10+.1*R.normal(),-math.cos(ang)); P=[A(s*.003,-.011-.002*(s>0),-.003)]; n=R.integers(3,6); W=[A(math.cos(ang),0,s*math.sin(ang))]
        for i in range(n): ang+=math.radians(R.normal(-4,13)); tw=math.radians(R.normal(0,26)*(i+1)/n); d=unit(A(s*math.sin(ang),R.normal(-.05,.22),-math.cos(ang))); P.append(P[-1]+d*L/n); W.append(A(math.cos(ang)*math.cos(tw),math.sin(tw),s*math.sin(ang)*math.cos(tw)))
        ribbon(K,P,W,w,tint=tuple(A(*c)*R.uniform(.95,1.02)))
    return K
def yard():
    """things that lie about: rubber cable cover with the cable, drain with stone rim, loose stones at the foot of walls and kerbs"""
    R=np.random.default_rng(12); m=Mesh()
    for i in range(4): x=i*.90+R.normal(0,.004); y=R.normal(0,.008); g=Polygon([(-.125,0),(-.055,.028),(.055,.028),(.125,0)]); plate(m,g,.894,'sumi_old',.003,1,frame((x,y,0),(0,1,0),(0,0,1),(1,0,0)),tint=(1.25,1.22,1.18)); [block(m,(x+.03+k*.11,y+e*.088-.022,.0145),(x+.06+k*.11,y+e*.088+.022,.0185),'sumi_old',.001,1,tint=(1.4,1.38,1.3)) for k in range(8) for e in (-1,1)]
    for s,P in ((0,[(0,0,.012),(-.25,.03,.008),(-.6,.14,.008),(-.95,.10,.008),(-1.25,.22,.008)]),(1,[(3.6,0,.012),(3.85,-.05,.008),(4.1,.05,.008),(4.5,.02,.008),(4.7,.02,.008)])): tube(m,P,.0065,'sumi',8)
    done('cable_cover',m); m=Mesh()
    for a,b in (((-.36,-.30),(.36,-.22)),((-.36,.22),(.36,.30)),((-.36,-.216),(-.28,.216)),((.28,-.216),(.36,.216))): block(m,(*a,-.12),(*b,.006),'granite_old',.008,2,tint=tuple(A(.95,.94,.9)*R.uniform(.85,1.05)),size=(1.6,1.3))
    block(m,(-.28,-.22,-.14),(.28,.22,-.11),'sumi_old',0,tint=(.4,.4,.4)); [bar(m,(x,-.217,-.006),(x,.217,-.006),.010,.022,'iron',b=.002,tint=(1.1,.95,.8)) for x in np.arange(-.26,.27,.030)]; [bar(m,(-.275,y,-.010),(.275,y,-.010),.008,.014,'iron',b=.002,tint=(1.1,.95,.8)) for y in (-.10,.10)]; done('drain',m)
    from scipy.spatial import ConvexHull
    def stone(r): q=unit(R.normal(0,1,(16,3)))*A(1,R.uniform(.65,.95),R.uniform(.4,.7)); h=ConvexHull(q); return q*r,h
    def scatter(name,P_,K,wid,c=A(*O)):
        m=Mesh()
        for i in range(K):
            s_=R.uniform(0,P_.len) if R.random()<.5 else (P_.len*((i*7919%23)/23)+R.normal(0,.25))%P_.len; p,t,nr=P_.at(np.array([s_])); d=abs(R.normal(0,wid))+.015; q,h=stone(np.clip(np.exp(R.normal(np.log(.012),.5)),.005,.045)); xy=p[0][:2]+nr[0][:2]*d; z=float(ground([xy])[0]); col=tuple(A(1.,.97,.92)*R.uniform(.6,1.25)); a=R.uniform(0,6.28); rot_=A((math.cos(a),-math.sin(a),0),(math.sin(a),math.cos(a),0),(0,0,1)); q=q@rot_.T+A(*xy,z+.35*np.abs(q[:,2]).max())-c
            for f_ in h.simplices: v=q[f_]; n=np.cross(v[1]-v[0],v[2]-v[0]); v=v if n@(v.mean(0)-q.mean(0))>0 else v[::-1]; n=np.cross(v[1]-v[0],v[2]-v[0]); m.add('solid',v,[(0,1,2)],v[:,:2],'granite_old',nrm=tuple(n/np.linalg.norm(n)),tint=col)
        done(name,m)
    scatter('stones_wall',WALL,420,.10); scatter('stones_open',Path([(252.3,-61.9),(252.3,-76.0),(259.5,-87.6)],0.),150,.5)
def stall():
    """tent with its tables: red and brown, boxes, cards, trays with tablets"""
    m=tent(); R=np.random.default_rng(4); m.join(table(1.8,.62,.72),move(-1.45,-1.15,0)); m.join(table(1.8,.60,.66,RED,(1,1,1)),move(.55,-1.22,0)@rot(2)); m.join(table(1.8,.62,.72),move(-.3,1.05,0)@rot(180)); m.join(table(1.5,.45,.40,'wood_dark',(1.2,1.,.9),low=False),move(2.0,.2,0)@rot(88)); tb=[fox_tablet(i) for i in (2,7,15)]
    def tray(x,y,z,w,d,mat='wood_hinoki',t=(1.1,1.05,1.)): [block(m,a,b,mat,.003,tint=t) for a,b in (((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+.012)),((x-w/2,y-d/2,z),(x+w/2,y-d/2+.012,z+.06)),((x-w/2,y+d/2-.012,z),(x+w/2,y+d/2,z+.06)),((x-w/2,y-d/2,z),(x-w/2+.012,y+d/2,z+.06)),((x+w/2-.012,y-d/2,z),(x+w/2,y+d/2,z+.06)))]
    for x,y,z,k in ((-2.0,-1.12,.72,0),(-1.45,-1.12,.72,1),(-.92,-1.14,.72,2),(.1,-1.20,.66,3),(.72,-1.20,.66,4)):
        tray(x,y,z,.44,.32); q=Mesh(); boardplate(q,'price_%d'%k,.21,.145,.012,move(0,0,.10),'wood_hinoki',(1.,.95,.9),.006); m.join(q,move(x,y+.20,z)@turn('x',-14)); many(m,tb[k%3],[move(x+R.uniform(-.15,.15),y+R.uniform(-.06,.12),z+.016+.008*i)@rot(R.uniform(-60,60))@turn('x',-88) for i in range(9)])
    m.join(box_offer(.34,.26,.34,'wood_old'),move(1.22,-1.18,.66)); [tube(m,[(x,1.0,.72),(x,1.0,.90)],.03,'bamboo',12,tint=(.9,.8,.55)) for x in (-.05,.06)]; [tube(m,[(a+.01*R.normal(),1.0+.01*R.normal(),.80),(a+.05*R.normal(),1.0+.05*R.normal(),.98)],.0035,'sumi',6) for a in (-.05,.06) for _ in range(6)]; sgn(m,'ask',.50,.37,move(2.52,-1.835,1.35),.01); done('tent',m)
def house():
    """sales house and rest place: red posts, white walls, copper roof, open counter with trays and hanging charms, bench room beside it. Front -y, 8.2 x 3.4 m (invented after the sales place at the main hall)"""
    m=Mesh(); R=np.random.default_rng(11); X,Y=4.0,1.6; xs=[-4.0,-1.35,1.35,4.0]; zk=2.62; prof=Pc([0,.6,1.3,2.0,2.55],[2.72,2.90,3.16,3.50,3.84]); D=Y+.95; tt=np.linspace(0,D,120); LT=np.r_[0,np.cumsum(np.hypot(np.diff(tt),np.diff(prof(tt))))]; XV=X+.85
    for s in (-1,1):
        S_=lambda u,v:(lambda t:np.stack([-s*u,s*(D-t),prof(t)],-1))(np.interp(v,LT,tt)+np.minimum(v,0)); copper(m,S_,-XV,XV,0,LT[-1],seed=7+s,du=.8,h=.33); x=np.linspace(-XV,XV,20); thick_edge(m,np.c_[-s*x,0*x+s*D,0*x+prof(0)-.004],(0,0,-1),(0,s,0),.17,inset=.05,n=3,inner=.22,seed=4)
        for a in np.arange(-XV+.25,XV-.2,.28): bow(m,[(a,s*(D-t),float(prof(t))-.285) for t in (.16,.8,1.5,D-.1)],.06,.085)
        q=Mesh(); skin(q,np.array([[(-XV+.1,s*(D-t),float(prof(t))-.196),(XV-.1,s*(D-t),float(prof(t))-.196)] for t in (.2,.8,1.5,D)]),WHITE,flip=s>0); m.join(q)
        for e in (-1,1): yy=np.linspace(0,D,24); thick_edge(m,np.c_[0*yy+e*XV,s*yy,prof(D-yy)-.004],(0,0,-1),(e,0,0),.17,inset=.05,n=3,inner=.3,seed=5); bow(m,np.c_[0*yy+e*(XV-.16),s*yy,prof(D-yy)-.47],.05,.28,RED,b=.006)
    bow(m,[(-XV-.02,0,prof(D)-.02),(0,0,prof(D)-.03),(XV+.02,0,prof(D)-.02)],.26,.20,'copper_green',b=.03,tint=(.55,.60,.52)); bow(m,[(-XV-.05,0,prof(D)+.17),(XV+.05,0,prof(D)+.17)],.34,.06,'copper_green',b=.02,tint=(.55,.60,.52))
    block(m,(-X-.45,-Y-.55,-.15),(X+.45,Y+.35,.12),'granite_rough',.02)
    for x in xs:
        for y in (-Y,Y): block(m,(x-.10,y-.10,.12),(x+.10,y+.10,zk),RED,.012); block(m,(x-.16,y-.16,.08),(x+.16,y+.16,.17),'granite_smooth',.02)
        bar(m,(x,-Y-.45,zk-.02),(x,Y+.45,zk-.02),.13,.16)
    for y in (-Y,Y): bar(m,(-X-.7,y,zk-.02),(X+.7,y,zk-.02),.14,.18); bar(m,(-X,y,2.16),(X,y,2.16),.09,.13)
    for e in (-1,1):
        g=Polygon([(-Y,zk)]+[(y,float(prof(D-abs(y)))-.30) for y in np.linspace(-Y,Y,21)]+[(Y,zk)]); plate(m,g,.03,WHITE,0,1,place((e*(X+.02),0,0),math.pi/2)@upright((0,.015,0))); bar(m,(e*(X+.05),-Y,zk+.30),(e*(X+.05),Y,zk+.30),.05,.10); block(m,(e*X-.02,-Y+.1,.95),(e*X+.02,Y-.1,2.18),WHITE,.003); block(m,(e*X-.03,-Y+.1,.14),(e*X+.03,Y-.1,.95),'wood_dark',.003,tint=(1.3,1.1,1.))
    block(m,(-X+.1,Y-.02,.14),(X-.1,Y+.02,2.18),WHITE,.003); block(m,(-X+.1,-Y+.02,2.27),(X-.1,-Y+.05,zk),WHITE,.003); block(m,(-X+.1,Y-.05,2.27),(X-.1,Y-.02,zk),WHITE,.003); q=Mesh(); skin(q,np.array([[(-X,-Y,.135),(X,-Y,.135)],[(-X,Y,.135),(X,Y,.135)]]),'wood_floor'); m.join(q)
    C=[(.62,.05,.04),(.90,.72,.22),(.10,.16,.42),(.86,.84,.80),(.12,.34,.20),(.55,.22,.42)]; Ch=Mesh(); block(Ch,(-.019,-.006,-.062),(.019,.006,0),'cloth_white',.003,1,tint=(1,1,1)); tube(Ch,[(0,0,0),(0,-.001,.03)],.0022,'cloth_white',5,ends=False)
    def charms(Ms,c): q=Mesh(); many(q,Ch,Ms); [B['tint'].__setitem__(i,np.asarray(t)*A(*c).astype('f4')) for B in q.b.values() for i,t in enumerate(B['tint'])]; m.join(q)
    for a,b in ((xs[0],xs[1]),(xs[1],xs[2])):      # two fields with counter, lattice below, shelves with charms behind
        lattice_box(m,b-a-.24,.62,move((a+b)/2,-Y+.10,.16),gold=False); block(m,(a+.10,-Y-.22,.80),(b-.10,-Y+.42,.845),'wood_hinoki',.006); block(m,(a+.1,-Y+1.15,.14),(b-.1,-Y+1.19,2.16),'wood_hinoki',.003,tint=(.9,.85,.78))
        for z in (1.02,1.36,1.70):
            block(m,(a+.15,-Y+.88,z),(b-.15,-Y+1.14,z+.022),'wood_hinoki',.004); xx=np.arange(a+.2,b-.18,.052)
            for k in range(0,len(xx),7): charms([move(x+R.normal(0,.003),-Y+.865,z-.032)@turn('y',R.normal(0,3)) for x in xx[k:k+7]],C[(k//7+int(z*10))%6])
        for i,x in enumerate(np.arange(a+.36,b-.3,.47)):
            block(m,(x-.19,-Y-.16,.845),(x+.19,-Y+.20,.885),'wood_dark',.004,tint=(1.3,1.1,1.)); charms([move(x+dx,-Y+dy,.893)@turn('x',-90)@rot(R.normal(0,8)) for dx in np.arange(-.15,.16,.05) for dy in (-.05,.05,.15)],C[(i+int(a+9))%6]); q=Mesh(); boardplate(q,'price_%d'%((i*2+1)%6),.16,.11,.008,move(0,0,.07),'wood_hinoki',(1,1,1),.004); m.join(q,move(x,-Y+.26,.885)@turn('x',-12))
        q=Mesh(); boardplate(q,('board_mamori','board_ema')[int(a>-2)],1.95,.30,.03,I4,'wood_dark',(1.,.9,.8),.03); m.join(q,move((a+b)/2,-Y-.10,2.43)@turn('x',-6))
    a,b=xs[2],xs[3]      # rest place: open room with a red bench
    block(m,(a+.02,-Y,.14),(a+.05,Y-.1,2.18),WHITE,.003); block(m,(a+.25,.55,.50),(b-.15,1.0,.55),RED,.01); [block(m,(x-.03,.60,.14),(x+.03,.95,.50),RED,.006) for x in (a+.5,(a+b)/2,b-.4)]; block(m,(a+.3,-.9,.50),(b-.7,-.48,.55),'wood_hinoki',.01); [block(m,(x-.03,-.86,.14),(x+.03,-.52,.50),'wood_hinoki',.006) for x in (a+.5,b-.9)]; q=Mesh(); boardplate(q,'board_rest',1.95,.30,.03,I4,'wood_dark',(1.,.9,.8),.03); m.join(q,move((a+b)/2,-Y-.10,2.43)@turn('x',-6)); sgn(m,'no_smoke',.21,.30,move((a+b)/2+.5,Y-.03,1.5))
    gutter(m,XV-.05,D+.05,float(prof(0))-.10,I4,r=.05,mat='copper_brown',drop=.03); [tube(m,[(e*(XV-.1),-D-.05,2.56),(e*(XV-.3),-Y-.3,2.35),(e*(X+.12),-Y-.14,2.2),(e*(X+.12),-Y-.14,.15)],.028,'copper_brown',12) for e in (-1,1)]; done('house_sales',m)
def sanctuary():
    """what stands behind the hall: small red sanctuary under a bark roof on a stone base, joined to the hall by a short covered bridge (form guessed; 18.9 m over all measured on the aerial photo)"""
    m=Mesh(); R=np.random.default_rng(12); y0,y1=6.6,10.0; yc=(y0+y1)/2; X=1.95; zf=1.25; zk=3.55
    block(m,(-X-1.0,4.45,-.15),(X+1.0,y1+1.0,.14),'granite_rough',.02,tint=(.9,.9,.88))
    for (a,b),(c,d) in (((-X-.55,y0-.5),(X+.55,y0-.5)),((X+.55,y0-.5),(X+.55,y1+.5)),((X+.55,y1+.5),(-X-.55,y1+.5)),((-X-.55,y1+.5),(-X-.55,y0-.5))):
        L=math.hypot(c-a,d-b); u=unit(A(c-a,d-b)); M=frame((a,b,.12),(u[0],u[1],0),(0,0,1),(u[1],-u[0],0)); ashlar(m,M,L,.86,seed=int(abs(a*7+b)),course=(.26,.32),length=(.5,1.0),green=.3); coping(m,M@move(0,.86,0),L,seed=3,w=.30,t=.12)
    block(m,(-X-.50,y0-.45,.5),(X+.50,y1+.45,1.06),'granite_rough',.01); xs=(-X,-.72,.72,X); ys=(y0,yc,y1)
    for x in xs:
        for y in ys:
            if abs(x)<X and y==ys[1]: continue
            sqpost(m,x,y,1.05,zk-.2,.20,.018); block(m,(x-.17,y-.17,1.0),(x+.17,y+.17,1.12),'granite_smooth',.02)
    for y in (y0,y1): bar(m,(-X-.45,y,zk-.20),(X+.45,y,zk-.20),.16,.20); bar(m,(-X,y,zk-.62),(X,y,zk-.62),.10,.14); bar(m,(-X,y,zf-.10),(X,y,zf-.10),.12,.16)
    for x in (-X,X): bar(m,(x,y0-.45,zk-.20),(x,y1+.45,zk-.20),.16,.20); bar(m,(x,y0,zk-.62),(x,y1,zk-.62),.10,.14); bar(m,(x,y0,zf-.10),(x,y1,zf-.10),.12,.16); block(m,(x-.02,y0+.1,zf+.02),(x+.02,y1-.1,zk-.60),WHITE,.003); window(m,1.0,1.9,2.6,place((x+math.copysign(.03,x),(y0+yc)/2,0),math.copysign(math.pi/2,x)),fr=RED,ft=(1,1,1))
    for s in (-1,1): block(m,(min(s*.82,s*(X-.1)),y0-.02,zf+.02),(max(s*.82,s*(X-.1)),y0+.02,zk-.60),WHITE,.003); window(m,.72,1.75,2.55,move(s*1.33,y0-.03,0),fr=RED,ft=(1,1,1))
    block(m,(-X+.1,y1-.02,zf),(X-.1,y1+.02,zk-.6),WHITE,.003); gilt_door(m,1.34,1.62,move(0,y0-.02,zf+.02)); q=Mesh(); skin(q,np.array([[(-X,y0,zk-.02),(X,y0,zk-.02)],[(-X,y1,zk-.02),(X,y1,zk-.02)]]),'wood_hinoki',flip=True); m.join(q)
    q=Mesh(); Dp=(y1-y0)/2+1.05; PR=[(0,3.42),(.5,3.56),(1.05,3.80),(1.7,4.16),(2.3,4.58),(Dp,4.92)]; gable_roof(q,-X-.95,X+.95,Dp,PR,thick=.22,lift=.10,verge=(1,1),seed=8); m.join(q,move(0,yc,0)); ridge_box(m,-X-.75,X+.75,4.90,lift=.05,w=.34,h=(.07,.18,.10),y=yc,bosses=(-1.5,0,1.5),r=.09); f=Pc(*np.array(PR).T)
    for s in (-1,1):
        M=place((0,yc,0),0 if s<0 else math.pi)
        for x in np.arange(-X-.75,X+.8,.19): bow(m,[(x,-(Dp-t),float(f(t))-.345) for t in (.20,.9,1.7,Dp-.05)],.06,.085,M=M); cap(m,(x,-(Dp-.20),float(f(.2))-.345),(0,-1,-.2),.06,.085,.03,M=M)
        g=Mesh(); skin(g,np.array([[(-X-.85,-(Dp-t),float(f(t))-.255),(X+.85,-(Dp-t),float(f(t))-.255)] for t in (.18,.9,1.7,Dp)]),WHITE,flip=False); m.join(g,M)
        N=place((s*(X+.62),yc,0),s*math.pi/2); yy=np.linspace(-Dp+.05,Dp-.05,41); [bow(m,np.c_[yy,0*yy+e,f(Dp-np.abs(yy))-.25-h_],.05,h_,mt,b=.006,M=N) for e,h_,mt in ((.0,.26,RED),(.02,.07,WHITE))]; G_=place((s*(X+.02),yc,0),s*math.pi/2); gg=Polygon([(-1.6,zk-.02)]+[(y,max(zk,float(f(Dp-abs(y)))-.30)) for y in np.linspace(-1.6,1.6,21)]+[(1.6,zk-.02)]).buffer(0); plate(m,gg,.03,WHITE,0,1,G_@upright((0,.015,0))); bar(m,(0,-.03,3.6),(0,-.03,float(f(Dp))-.35),.13,.12,up=(0,1,0),mid=True,M=G_); m.join(gegyo(.42,OLD,neck=.1),N@move(0,-.03,float(f(Dp))-.56))
    for x in (-.95,.95): sqpost(m,x,5.0,.14,2.86,.15,.015); bar(m,(x,4.3,2.84),(x,y0,2.84),.12,.15)      # bridge to the hall
    q=Mesh(); gable_roof(q,-1.15,1.15,1.50,[(0,3.02),(.5,3.14),(1.0,3.34),(1.5,3.62)],thick=.13,lift=.02,verge=(1,1),seed=9); m.join(q,place((0,5.40,0),math.pi/2))
    block(m,(-.95,4.47,.14),(.95,y0-.45,.50),'granite_rough',.015); [block(m,(-.85,y0-.50-.28*(3-i),.50+.18*i),(.85,y0-.05-.28*(3-i)+.25,.68+.18*i),'granite_rough',.012) for i in range(3)]
    for (a,b),(c,d) in (((-X-1.0,4.55),(-X-1.0,y1+1.0)),((X+1.0,y1+1.0),(X+1.0,4.55)),((-X-1.0,y1+1.0),(X+1.0,y1+1.0)),((-X-1.0,4.55),(-1.25,4.55)),((1.25,4.55),(X+1.0,4.55))):
        L=math.hypot(c-a,d-b); u=unit(A(c-a,d-b)); fence(m,L/2,frame(((a+c)/2,(b+d)/2,.14),(u[0],u[1],0),(-u[1],u[0],0),(0,0,1)),h=1.10,pitch=.14,a=.06,big=.10,every=8,last=True)
    done('sanctuary',m)
def boards():
    """picture map under its own roof; standing notice; pole with camera and strips; fire box; low wooden fence"""
    m=Mesh(); T=dict(mat='wood_dark',tint=(1.5,1.,.75)); [block(m,(s*.66-.06,-.05,-.1),(s*.66+.06,.05,2.28),T['mat'],.008,tint=T['tint']) for s in (-1,1)]; block(m,(-.60,-.02,.50),(.60,.02,2.18),T['mat'],.004,tint=T['tint']); sgn(m,'map',1.06,1.50,move(0,-.022,1.34)); [bar(m,(-.62,-.03,z),(.62,-.03,z),.05,.07,**T) for z in (.50,2.11)]
    for s in (-1,1): q=Mesh(); skin(q,np.array([[(-1.0,s*.42,2.30),(1.0,s*.42,2.30)],[(-1.0,0,2.47),(1.0,0,2.47)]]),'sumi_old',flip=s>0); skin(q,np.array([[(-1.0,s*.42,2.275),(1.0,s*.42,2.275)],[(-1.0,0,2.445),(1.0,0,2.445)]]),T['mat'],flip=s<0); m.join(q); bar(m,(-1.0,s*.42,2.255),(1.0,s*.42,2.255),.03,.05,**T)
    bar(m,(-1.03,0,2.45),(1.03,0,2.45),.12,.05,'sumi_old'); [bar(m,(x,-.40,2.20),(x,.40,2.20),.06,.07,**T) for x in (-.66,.66)]; done('map_board',m)
    I=dict(mat='iron'); m=Mesh(); block(m,(-.16,-.10,0),(.16,.10,.03),'iron',.006,tint=(1.5,1.5,1.5)); tube(m,[(0,0,.03),(0,0,.66),(0,-.02,.82)],.015,'iron',12,tint=(1.8,1.8,1.9)); boardplate(m,'stand',.42,.42,.012,move(0,-.03,.96)@turn('x',-28),'iron',(1.8,1.8,1.9),.004); done('notice_stand',m)
    m=Mesh(); tube(m,[(0,0,-.2),(0,0,4.6)],.055,'iron',20,tint=(1.1,1.1,1.1)); lathe(m,[(.10,0),(.10,.05),(.06,.07)],'iron',n=20,tint=(1.1,1.1,1.1)); bar(m,(0,0,3.35),(0,-.34,3.42),.035,.035,'iron',tint=(1.3,1.3,1.3)); tube(m,[(0,-.24,3.42),(0,-.52,3.36)],.048,'paper',16); tube(m,[(0,-.52,3.36),(0,-.545,3.355)],.040,'sumi',16); block(m,(-.10,-.09,2.5),(.10,-.05,2.95),'iron',.004,tint=(1.6,1.6,1.6)); sgn(m,'camera',.24,.34,move(0,-.075,1.95),.006); th=np.linspace(-1.1,1.1,11); u0,v0,u1,v1=SG['fire_strip']['uv']; P=[np.c_[.058*np.sin(th),-.058*np.cos(th),0*th+z] for z in (1.05,1.65)]; U,V=np.meshgrid(np.linspace(u0,u1,11),[v0,v1]); m.add('sign',np.concatenate(P),grid_tri(2,11),np.c_[U.ravel(),V.ravel()],'precinct',nrm=np.tile(np.c_[np.sin(th),-np.cos(th),0*th],(2,1))); done('camera_pole',m)
    m=Mesh(); block(m,(-.22,-.12,.10),(.22,.12,.78),RED,.012,tint=(.75,.55,.5)); sgn(m,'fire_box',.38,.147,move(0,-.122,.62)); block(m,(-.17,-.126,.18),(.17,-.119,.50),RED,.003,tint=(.68,.5,.45)); [block(m,(s*.16-.02,-.10,0),(s*.16+.02,.10,.10),'iron',.004) for s in (-1,1)]; tube(m,[(.13,-.135,.32),(.13,-.14,.38)],.007,'iron',8,tint=(2,2,2)); done('fire_box',m)
    m=Mesh(); R=np.random.default_rng(13); L=1.8; W=dict(mat='wood_old',tint=(.62,.52,.44)); block(m,(-L/2-.05,-.05,-.25),(-L/2+.05,.05,1.12),W['mat'],.008,tint=W['tint']); [bar(m,(-L/2,.0,z),(L/2,.0,z),.045,.085,**W) for z in (.35,.86)]; [block(m,(x-.038,-.042,.10),(x+.038,-.0235,1.02+R.normal(0,.004)),'wood_old',.004,1,tint=tuple(A(.64,.54,.45)*R.uniform(.8,1.2))) for x in np.arange(-L/2+.13,L/2-.03,.125)]; done('fence_wood',m)
    m=Mesh(); block(m,(-.05,-.05,-.25),(.05,.05,1.12),W['mat'],.008,tint=W['tint']); done('fence_wood_post',m)
def places():
    """where everything stands"""
    R_=np.random.default_rng(3); Ow=move(*O)
    for n in ('wall_square','bank_square','wall_west','bank_west','trail','bank_trail'): put('precinct/'+n,Ow)
    for n in ('stones_wall','stones_open'): put('precinct/'+n,Ow)
    put('precinct/cable_cover',spot(264.35,-82.9,-82.,dz=.0)); put('precinct/drain',spot(274.35,-71.3,90.,dz=.0)); put('props/broom_dustpan',spot(269.45,-84.64,180.))
    put('precinct/sanctuary',H); put('precinct/gatehut',spot(276.35,-61.45,-90.,60.)); put('precinct/ema_rack_long',spot(271.4,-60.75,0.,60.))
    for i,y in enumerate((-58.95,-57.75,-56.6,-55.45,-54.3,-53.15,-52.0,-50.85)):
        x,z=float(cx(y)),float(ty(y))
        if i==0: put('precinct/torii_trail',place((x,y,z),math.radians(1)))
        else: put('torii/b%d'%(i*5%32),place((x,y,z-.02),math.radians(R_.normal(2,1.5)),.97+.05*R_.random()),ins=int(i*7%60))
    for s,f in ((-1,'props/fox_stone_scroll'),(1,'props/fox_stone_jewel')): x=255.25+s*2.42; put('precinct/pedestal_tall',place((x,-61.15,60.),math.radians(-4*s))); put(f,place((x,-61.15,62.08),math.radians(28*-s),1.12)); put('props/lantern_stone_old_off',place((255.25+s*2.05,-62.75,59.99),math.radians(7*s),.98))
    put('precinct/map_board',spot(258.95,-60.55,8.,60.)); put('precinct/notice_stand',spot(257.15,-62.35,14.,60.)); put('precinct/camera_pole',spot(259.95,-60.05,0.,60.)); put('precinct/fire_box',spot(260.6,-60.2,0.,60.))
    put('precinct/omokaru',spot(275.55,-82.6,-90.,60.)); put('precinct/torii_small',spot(271.9,-82.6,-90.,60.)); put('precinct/paper_strips',spot(273.6,-87.35,168.,60.)); put('precinct/paper_strips',spot(276.05,-76.6,-90.,60.)); put('precinct/tent',spot(263.1,-81.6,182.,60.)); put('precinct/house_sales',spot(265.9,-86.5,180.,60.))
    for a,b in ((-4.0,-1.35),(-1.35,1.35)):
        for x in np.arange(a+.28,b-.2,.36): q=spot(265.9,-86.5,180.,60.)@A(x,-1.90,2.14,1); put('props/chochin_off',place(q[:3],math.radians(180+R_.normal(0,6)),.62),lit='props/chochin_on')
    put('props/temizu',spot(262.4,-61.35,0.,60.))
    for x,y,a in ((268.2,-61.2,0),(271.5,-85.6,176)): put('props/bench',spot(x,y,a,60.))
    for x,y,a,g in ((252.0,-75.0,96,'lantern_stone_b_off'),(274.9,-65.6,-90,'lantern_stone_old_off'),(274.9,-69.4,-88,'lantern_stone_off'),(275.0,-73.3,-92,'lantern_stone_old_b_off')): put('props/'+g,spot(x,y,a,60.))
    F=[(250.6,-76.0),(254.2,-77.1),(257.9,-78.7),(258.7,-83.0),(259.4,-87.7),(261.3,-88.1)]      # wooden fence along the drop
    for a,b in zip(F[:-1],F[1:]):
        a,b=A(*a),A(*b); L=np.linalg.norm(b-a); n=max(1,int(round(L/1.8))); an=math.atan2(b[1]-a[1],b[0]-a[0])
        for i in range(n): c=a+(b-a)*(i+.5)/n; put('precinct/fence_wood',place((*c,60.),an)@np.diag([L/n/1.8,1,1,1]))
    for P_,t_,b_,k in ((WALL,tw,lambda s:0*np.asarray(s),1),(WW,tww,lambda s:0*np.asarray(s),2),(TR,lambda s:TLR[0](s),lambda s:TLR[2](s),3),(TRr,lambda s:TLR[1](s),lambda s:TLR[3](s),4)): joints(P_,t_,b_,2.2,k)
    ferns('precinct/bank_west',O,16,3); ferns('precinct/bank_trail',O,14,4)
    put('precinct/fence_wood_post',place((*F[-1],60.))); rs=np.random.default_rng(21)      # ferns out of the joints
    for i in range(46): s=rs.uniform(.5,WALL.len-.5); p,d,n=WALL.at(A(s)); z=rs.uniform(.25,float(tw(s))-.3); q=p[0]+n[0]*(.05-.10*z); put('plants/fern_%s'%'abcd'[int(rs.integers(4))],place((*q,60+z-.05),math.atan2(n[0,1],n[0,0])+math.pi/2+rs.normal(0,.3),rs.uniform(.22,.48))@turn('x',-28))
    f=OUT+'/place_precinct.json'; old=[e for e in (json.load(open(f)) if os.path.exists(f) else []) if e.get('by')!='square']; [e.update(by='square') for e in PL]; json.dump(old+PL,open(f,'w')); miss={e['geo'] for e in PL if not os.path.exists(GEO+'/%s.npz'%e['geo'])}; print('placed',len(PL),'missing',miss)
ALL=dict(yard=yard,walls=walls,west=west,trail=trail,pedestal=pedestal,great=great,first=lambda:great(3.05,4.85,.225,8,.80,'torii_first',3.62),gatehut=gatehut,emarack=emarack,omokaru=omokaru,strips=strips,stall=stall,house=house,sanctuary=sanctuary,boards=boards,small=lambda:done('torii_small',torii(2.5,2.55,.105,False,5,.42)))
if __name__=='__main__':
    for n in (WHO or list(ALL)):
        if n in ALL: ALL[n]()
    places()
