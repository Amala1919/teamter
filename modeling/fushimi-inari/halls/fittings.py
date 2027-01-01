"""Movable and decorative things of the halls: lantern, curtain, blind, name plaque, ridge end, gable ornament, doors, windows, guardian figures. Front towards -y, each round its own origin."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from halls.wood import *
NAVY=(.45,.95,3.6)      # tint that turns black lacquer into deep blue
def signs(): return json.load(open(TEX+'/signs.json'))
def sheet(m,sh,item,P,M=None,u=(0,1),v=(0,1),flip=False,**k):
    """grid of points P (rows from below, columns to the right) covered with a part of a picture sheet"""
    a=signs()[sh]['items'][item]['uv']; P=np.asarray(P,float); r,c=P.shape[:2]; U,V=np.meshgrid(np.linspace(*u,c),np.linspace(*v,r)); uv=np.stack([a[0]+(a[2]-a[0])*U,a[1]+(a[3]-a[1])*V],-1); q=Mesh(); skin(q,P,sh,uv=uv,bucket='sign',flip=flip,**k); m.join(q,M)
def petals(r,n=12,inner=.16,gap=.07,tip=.20):
    """round flower as flat polygons: n wedges with round ends, a disc in the middle"""
    R=[]
    for i in range(n):
        a=2*np.pi*i/n; h=np.pi/n*(1-gap); w=r*np.sin(h)/(1+np.sin(h)); g=unary_union([Polygon([(r*inner*np.cos(-h),r*inner*np.sin(-h)),((r-w)*np.cos(h),-(r-w)*np.sin(h)),((r-w)*np.cos(h),(r-w)*np.sin(h)),(r*inner*np.cos(h),r*inner*np.sin(h))]),Point(r-w/np.cos(0)*1.0,0).buffer(w*.99,8)]); R.append(affinity.rotate(g,np.degrees(a),origin=(0,0)))
    return R,Point(0,0).buffer(r*inner*.86,12)
def curtain(w,h,n=7,crests=(1,3,5),r=.20,mat='cloth_white',col=(.62,.55,1.0),seed=2,edges=(.05,(.80,.035,.03)),shift=0.):
    """white curtain of n strips hung from a pole (z=0 is the upper edge), falling in soft folds, flowers in an invented form dyed on; origin = upper middle"""
    m=Mesh(); R=np.random.default_rng(seed); W=w/n
    for i in range(n):
        x0=-w/2+i*W+.004; x1=x0+W-.008; ph=R.uniform(0,6.28,4); am=R.uniform(.6,1.2,4)
        def fold(x,z):
            t=np.clip(-z/h,0,1); s=(x-x0)/W; return -(.012+.030*t*am[0]*np.sin(s*np.pi*2.1+ph[0]+t*.7)+.014*am[1]*np.sin(s*np.pi*5+ph[1])*(.35+.65*t)+.018*t*am[2]*np.cos(ph[2]+t*3.2)+.025*t**2*am[3]*(s-.5))
        xs=np.linspace(x0,x1,33); zs=-np.linspace(0,h+.012*np.sin(ph[3]),27)[::-1]; X,Z=np.meshgrid(xs,zs); Zs=Z+.006*np.sin((X-x0)/W*6.28+ph[1])*(-Z/h); P=np.stack([X,fold(X,Z),Zs],-1); uv=np.stack([X,Z],-1)
        skin(m,P,mat,uv=uv,size=(0,.6)); B=P.copy(); B[...,1]+=.0025; skin(m,B,mat,uv=uv,flip=True,size=(0,.6))
        if edges:
            e,c=edges; f=Mesh(); k=xs>=x1-e;  k[np.argmax(k)-1]=True; Q=P[:,k].copy(); Q[...,1]-=.0018; skin(f,Q,mat,uv=uv[:,k],tint=c,size=(0,.4)); m.join(f); Q=Q.copy(); Q[...,1]+=.0060; skin(m,Q,mat,uv=uv[:,k],tint=c,flip=True,size=(0,.4)); k=xs>=x1-e*.5; k[np.argmax(k)-1]=True; Q=P[:,k].copy(); Q[...,1]-=.0030; skin(m,Q,mat,uv=uv[:,k],tint=(.05,.06,.20),size=(0,.4))
        if i in crests:
            cx,cz=(x0+x1)/2-.02,-h*.44+shift; G,disc=petals(r,16)
            for g,c in [(g,col) for g in G]+[(disc,col)]:
                g=affinity.translate(g,cx,cz)
                for cell in _cells(g,.03):
                    for T in tris(cell):
                        x,z=T[:,0],T[:,1]; e=1e-3; nx,nz=(fold(x+e,z)-fold(x-e,z))/(2*e),(fold(x,z+e)-fold(x,z-e))/(2*e); N=unit(np.c_[nx,-np.ones(3),nz]); zz=z+.006*np.sin((x-x0)/W*6.28+ph[1])*(-z/h); m.add('solid',np.c_[x,fold(x,z)-.0012,zz],[(0,1,2)],T,mat,nrm=N,tint=(.10*c[0],.07*c[1],.27*c[2]),size=(0,.3)); m.add('solid',np.c_[x,fold(x,z)+.0037,zz],[(0,2,1)],T,mat,nrm=-N,tint=(.14*c[0],.10*c[1],.33*c[2]),size=(0,.3))
    tube(m,[(-w/2-.05,.012,.018),(w/2+.05,.012,.018)],.018,'wood_dark',12); k=part(tube,[(0,.012+.021*np.sin(a),.018+.021*np.cos(a)) for a in np.linspace(0,2*np.pi,9)],.004,'rope',6)
    many(m,k,[move(-w/2+(i+.5)*w/(n*3),0,0) for i in range(n*3)]); return m
def _cells(g,s):
    x0,y0,x1,y1=g.bounds; R=[]
    for i in range(int(np.floor(x0/s)),int(np.ceil(x1/s))):
        for j in range(int(np.floor(y0/s)),int(np.ceil(y1/s))):
            h=g.intersection(rect(i*s,j*s,(i+1)*s,(j+1)*s))
            if h.area>1e-9: R.append(h)
    return R
def tassel(l=.30):
    m=Mesh(); lathe(m,[(0,-l),(.052,-l),(.049,-l*.6),(.041,-l*.34)],'cloth_red',n=24,tint=(.055,.55,.6)); k=part(tube,[(0,-.0525,-l),(0,-.0495,-l*.6),(0,-.0415,-l*.34)],.0022,'cloth_red',5,ends=False,tint=(.08,.6,.7)); many(m,k,[turn('z',i*15) for i in range(24)]); lathe(m,[(.041,-l*.34),(.044,-l*.30),(.042,-l*.14),(.036,-l*.08)],'cloth_red',n=24,tint=(.9,1.3,1.9)); lathe(m,[(.036,-l*.08),(.032,-l*.03),(0,0)],GILT,n=24); tube(m,[(0,0,-.01),(0,0,.10)],.006,'cloth_red',8); return m
def blind(w,h,strips=3,band=.19,tassels=True):
    """bamboo blind with brocade edging, origin = upper middle"""
    m=Mesh(); f=lambda x,z:-.006*np.sin(x*2.3+1)*(-z/h); x=np.linspace(-w/2,w/2,17)
    for d,fl in ((0,False),(.008,True)): z=np.linspace(-h,-band+.01,7); X,Z=np.meshgrid(x,z); sheet(m,'gate','blind',np.stack([X,f(X,Z)+d,Z],-1),u=(0,min(1,w/1.93)),v=(0,min(1,(h-band)/.85)),flip=fl)
    z=np.linspace(-band,0,3); X,Z=np.meshgrid(x,z); sheet(m,'gate','band',np.stack([X,f(X,Z)-.004,Z],-1),u=(0,min(1,w/1.93))); sheet(m,'gate','band',np.stack([X,f(X,Z)+.010,Z],-1),u=(0,min(1,w/1.93)),flip=True)
    for i in range(strips):
        c=-w/2+(i+1)*w/(strips+1); xx=np.linspace(c-.036,c+.036,3); z=np.linspace(-h-.01,-band+.02,7); X,Z=np.meshgrid(xx,z); sheet(m,'gate','strip',np.stack([X,f(X,Z)-.004,Z],-1),v=(0,min(1,(h-band)/.811)))
    tube(m,[(-w/2,.004,-h-.012),(w/2,.004,-h-.012)],.019,'bamboo',12,tint=(1.5,.8,.5))
    if tassels:
        for s in (-1,1): m.join(tassel(.27),move(s*w*.25,-.012,-h-.07))
    return m
def lantern(glow=0.,H=.74):
    """box lantern with a little gabled roof (gable to the front), hung on a post behind it (y=0 is the face of the post). Returns the lantern and its lit panes apart"""
    m=Mesh(); L=Mesh(); z0,z1=.06,H; a0,a1=.150,.185; d=.235; C=A(0,-d,0); c=lambda z:a0+(a1-a0)*(z-z0)/(z1-z0)
    for sx in (-1,1):
        for sy in (-1,1): bar(m,C+A(sx*c(z0),sy*c(z0),0),C+A(sx*c(z1),sy*c(z1),z1+.06),.030,.030,RED,b=.003,up=(0,1,0),mid=True)
    for z,t,e in ((z0-.03,.032,.03),(z1,.030,.012)):
        for i in range(4): M=move(*C)@turn('z',90*i); w=c(z)+e; bar(m,(-w,-c(z),z),(w,-c(z),z),.034,t,RED,b=.003,M=M)
    m.join(part(block,(-a0-.01,-a0-.01,z0-.022),(a0+.01,a0+.01,z0-.004),RED,.003),move(*C)); [m.join(part(block,(-.016,-.016,-.05),(.016,.016,.01),RED,.003),move(*(C+A(sx*(a0+.005),sy*(a0+.005),0)))) for sx in (-1,1) for sy in (-1,1)]
    for i in range(4):
        M=move(*C)@turn('z',90*i); w0,w1=c(z0)-.014,c(z1)-.014; P=[(-w0,-w0-.004,z0),(w0,-w0-.004,z0),(w1,-w1-.004,z1),(-w1,-w1-.004,z1)]; q=Mesh(); q.quad('solid',P,'paper',size=(0,.5)); m.join(q,M)
        q=Mesh(); P2=[(x,y-.0012,z) for x,y,z in P]; q.quad('solid',P2,'paper',glow=1.,tint=(1,.72,.42)); L.join(q,M)
        for j in range(1,5): s=j/5*2-1; bar(m,(s*w0,-w0-.010,z0),(s*w1,-w1-.010,z1),.008,.010,GREEN,b=.001,up=(0,1,0),mid=True,M=M)
        for j in range(1,5): z=z0+(z1-z0)*j/5; w=c(z)-.012; bar(m,(-w,-w-.011,z),(w,-w-.011,z),.010,.008,GREEN,b=.001,M=M)
        q=Mesh(); z=z1+.030; w=c(z); q.quad('solid',[(-w,-w+.004,z),(w,-w+.004,z),(w,-w+.004,z+.075),(-w,-w+.004,z+.075)],WHITE); m.join(q,M)
    # roof: two bent slopes, white gable, red barge boards
    zr=z1+.075; W,D=.375,.33; x=np.linspace(0,W,9); zt=lambda x:zr+.205-.34*x-.34*(x)*(1-x/W)*1.0+.10*(x/W)**3; t=.020
    for s in (-1,1):
        X=s*x; top=np.stack([np.c_[X,np.full(9,y),zt(x)+t] for y in (-D,D)]); bot=np.stack([np.c_[X,np.full(9,y),zt(x)] for y in (-D,D)]); q=Mesh(); skin(q,top,'sumi_old',flip=s<0,tint=(1.3,1.2,1.2)); skin(q,bot,WHITE,flip=s>0,tint=(.95,.93,.9)); skin(q,np.stack([bot[:,-1],top[:,-1]]),'sumi_old',flip=s<0)
        for j,y in enumerate((-D,D)): skin(q,np.stack([bot[j],top[j]]),'sumi_old',flip=(s<0)^(j==1))
        m.join(q,move(*C))
        for y in (-D+.035,D-.035): bow(m,np.c_[X,np.full(9,y),zt(x)-.040],.022,.040,RED,b=.002,M=move(*C))
        for u in (.10,.22,.33): bar(m,(s*u,-D+.05,float(zt(u))-.018),(s*u,D-.05,float(zt(u))-.018),.022,.018,RED,b=.002,M=move(*C))
        for e in (-D,D): bar(m,(s*(W-.03),e*.93,float(zt(W-.02))-.045),(s*(W+.005),e*.93,float(zt(W))-.045),.030,.045,GILT,b=.003,M=move(*C),tint=(1,1,1))
    bar(m,(0,-D-.02,zr+.212),(0,D+.02,zr+.212),.045,.038,'sumi_old',b=.006,M=move(*C)); lathe(m,[(.012,0),(.020,.010),(.012,.022),(.026,.045),(.020,.066),(.006,.085),(0,.092)],GILT,at=(0,-d-D+.03,zr+.248),n=16)
    G=Polygon([(-.12,zr+.10),(0,zr+.175),(.12,zr+.10),(.05,zr+.04),(0,zr+.015),(-.05,zr+.04)]); plate(m,G,.012,RED,.002,1,move(*C)@upright((0,-D+.045,0))); m.join(nail_cover(.022),move(0,-d-D+.030,zr+.10))
    for s in (-1,1): g=Polygon([(s*c(z1),z1+.055),(0,z1+.055),(0,zr+.19),(s*.05,zr+.165),(s*.17,zr+.085)]); plate(m,g,.008,WHITE,0,1,move(*C)@upright((0,-c(z1)+.010,0)),back=False)
    for z in (.20,z1-.06): bar(m,(0,-.02,z),(0,-d+c(z)-.005,z),.05,.035,'iron',b=.004)
    return m,L
# ---- name plaque -----------------------------------------------------------------------------------------------------------------
def letters_gilt(text,w,h,seed=4):
    """brush letters one under the other as raised gilt pieces; middle at 0,0"""
    from torii.letters import glyph,brush
    from skimage.measure import find_contours
    n=len(text); N=300; s=min(w,h/n*1.12); out=[]
    for i,c in enumerate(text):
        a=np.pad(brush(glyph(c,N,.94),seed+i,1.),4); a=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter(a,1.6); P=[]
        for q in find_contours(a,.45):
            g=Polygon([((x-4)/N-.5,.5-(y-4)/N) for y,x in q]).buffer(0)
            if g.area>2e-4: P.append(g)
        P.sort(key=lambda g:-g.area); G=Polygon()
        for g in P: G=G.difference(g) if G.contains(g.representative_point()) else G.union(g)
        out.append(affinity.translate(affinity.scale(G,s,s,origin=(0,0)),0,h/2-(i+.5)*h/n).simplify(.0008))
    return unary_union(out)
def plaque(text='伏見稲荷大社',w=.54,h=1.17,W=1.19,H=1.80):
    """blue field, raised gilt letters, gilt inner frame, carved cloud frame in green, blue, white and gold. Origin = middle of the back, field in the plane y=0"""
    m=Mesh(); U=lambda y:upright((0,y,0)); plate(m,rect(-w/2-.01,-h/2-.01,w/2+.01,h/2+.01),.02,'sumi',.001,1,U(.01),tint=NAVY)
    plate(m,letters_gilt(text,.36,1.04),.007,GILT,.002,1,U(-.0095),back=False,tint=(1,1,1))
    fr=lambda a,b:rect(-w/2-b,-h/2-b,w/2+b,h/2+b).difference(rect(-w/2-a,-h/2-a,w/2+a,h/2+a))
    plate(m,fr(-.008,.062),.050,GILT,.008,2,U(.005)); plate(m,fr(.012,.020),.056,GILT,.002,1,U(.005)); plate(m,fr(.040,.046),.056,GILT,.002,1,U(.005))
    k=part(lathe,[(.0075,0),(.006,.004),(0,.006)],GILT,n=8); pts=[]; a,b=w/2+.030,h/2+.030
    for i in np.linspace(-1,1,13): pts+=[(i*a,b),(i*a,-b)]
    for i in np.linspace(-1,1,25)[1:-1]: pts+=[(a,i*b),(-a,i*b)]
    many(m,k,[U(-.0445)@move(x,y) for x,y in pts],tint=(1,1,1))
    # cloud frame: lobes round a rectangle, slightly hollow towards the field
    ia,ib=w/2+.055,h/2+.055; L=[]; nx,ny=3,7
    for sx in (-1,1):
        for j in range(ny): L.append(Point(sx*(W/2-.105),(j-(ny-1)/2)*(H-.30)/(ny-1)*1.0).buffer(.118,12))
    for sy in (-1,1):
        for j in range(nx): L.append(Point((j-1)*(W-.44)/2,sy*(H/2-.115)).buffer(.128,12))
    for sx in (-1,1):
        for sy in (-1,1): L.append(Polygon([(sx*(W/2-.30),sy*(H/2-.03)),(sx*(W/2+.02),sy*(H/2+.03)),(sx*(W/2-.02),sy*(H/2-.34)),(sx*(W/2-.3),sy*(H/2-.3))]).buffer(.02))
    O=unary_union([rect(-W/2+.11,-H/2+.11,W/2-.11,H/2-.11),*L]).buffer(-.012).buffer(.012); I=rect(-ia,-ib,ia,ib); F=O.difference(I)
    plate(m,F,.055,GILT,.010,2,U(.03)); plate(m,F.buffer(-.018),.008,WHITE,.001,1,U(-.024),back=False); plate(m,F.buffer(-.026),.010,GREEN,.001,1,U(-.024),back=False)
    spots=[]; 
    for sx in (-1,1):
        for sy in (-1,1): spots.append((sx*(W/2-.155),sy*(H/2-.165),math.degrees(math.atan2(-sy,-sx)),.155,0))
        for j,yy in enumerate(np.linspace(-.42,.42,4)): spots.append((sx*(W/2-.105),yy,180 if sx>0 else 0,.088,1+j%2))
    for sy in (-1,1): spots.append((0,sy*(H/2-.135),-90 if sy>0 else 90,.115,1))
    col=[NAVY,(3.2,.5,.8),(.9,1.6,3.4)]
    for x,y,a,r,c in spots:
        for i,da in enumerate((-64,-32,0,32,64)):
            p=affinity.translate(affinity.rotate(affinity.scale(Point(r*.60,0).buffer(1,10),r*.38,r*.20,origin=(r*.60,0)),a+180+da,origin=(0,0)),x+.35*r*math.cos(math.radians(a)),y+.35*r*math.sin(math.radians(a))).intersection(F.buffer(-.03))
            if p.area<1e-5: continue
            plate(m,p,.004,WHITE,.001,1,U(-.0335),back=False); plate(m,p.buffer(-.0055),.005,'sumi',.001,1,U(-.0345),back=False,tint=col[c])
        m.join(part(lathe,[(r*.16,0),(r*.15,.008),(r*.08,.015),(0,.017)],GILT,n=14),U(-.034)@move(x+.35*r*math.cos(math.radians(a)),y+.35*r*math.sin(math.radians(a))))
    for s in (-1,1): bar(m,(s*.30,.10,-H/2+.05),(s*.30,-.02,-H/2-.03),.07,.09,'sumi',b=.01)
    return m
# ---- ridge end, gable ------------------------------------------------------------------------------------------------------------
def ridge_end(h=1.28,t=.37,mat='sumi_old',tint=(1.35,1.2,1.15)):
    """stepped end board of the ridge with cloud-shaped edges (its rolls show from the front of the hall), flower in the middle, three capped rolls on top. Face towards -y, z=0 at its foot"""
    m=Mesh(); p=[(.20,h),(.27,h*.93),(.30,h*.84),(.31,h*.75),(.37,h*.66),(.43,h*.57),(.47,h*.47),(.52,h*.37),(.60,h*.27),(.68,h*.17),(.76,h*.07)]; c=[Point(s*x,z).buffer(.058+.012*(i%3),8) for s in (-1,1) for i,(x,z) in enumerate(p)]
    body=Polygon([(-.20,h),(.20,h),(.30,h*.75),(.46,h*.47),(.60,h*.25),(.76,h*.02),(.62,0),(.50,h*.16),(.30,h*.20),(-.30,h*.20),(-.50,h*.16),(-.62,0),(-.76,h*.02),(-.60,h*.25),(-.46,h*.47),(-.30,h*.75)]); G=unary_union([body,*c]).buffer(.006).buffer(-.006); plate(m,G,t,mat,.016,3,upright((0,t/2,0)),tint=tint)
    H=Polygon([(-.16,h*.96),(.16,h*.96),(.25,h*.74),(.30,h*.42),(-.30,h*.42),(-.25,h*.74)]); plate(m,H.difference(H.buffer(-.022)),.022,mat,.005,1,upright((0,-t/2+.002,0)),tint=tint)
    for s in (-1,1):
        for x,z,r in ((.36,h*.60,.060),(.44,h*.44,.070),(.56,h*.27,.080),(.69,h*.10,.065)):
            a=np.linspace(0,4.2*np.pi,40); k=r*(1-a/a[-1]*.86); tube(m,np.c_[s*(x+k*np.cos(a)*.9),np.full(40,-t/2-.002),z+k*np.sin(a)],np.linspace(.011,.006,40),mat,8,tint=tint)
    m.join(flower(.165,12),move(0,-t/2-.006,h*.66)); L=t+.34
    for x,z in ((0,h+.115),(-.235,h-.015),(.235,h-.015)): M=frame((x,t/2+.06,z),(1,0,0),(0,0,1),(0,-1,0)); lathe(m,[(0,0),(.082,0),(.086,.01),(.086,L-.01),(.082,L),(.066,L),(.066,L-.012),(0,L-.012)],mat,M=M,n=24,tint=tint); m.join(flower(.060,10,t=.014),move(x,t/2+.06-L+.008,z))
    bar(m,(0,t/2,h-.03),(0,-t/2-.10,h-.03),.44,.07,mat,b=.012,tint=tint); return m
def pendant(s=1.):
    """gable ornament (gegyo): turnip-shaped pendant with leaf scrolls left and right, red with gilt rims, six-sided boss; origin = its upper middle"""
    m=Mesh(); q=lambda *p:np.array(p)*s
    half=[(0,.02),(.30,-.20),(.60,-.52),(.74,-.72),(.66,-.70),(.60,-.76),(.52,-.68),(.46,-.72),(.40,-.62),(.33,-.60),(.34,-.72),(.28,-.84),(.20,-.88),(.17,-.99),(.10,-1.00),(.06,-1.10),(0,-1.20)]
    from scipy.interpolate import splprep,splev
    f=lambda pts,n=160:(lambda t:np.array(splev(np.linspace(0,1,n),t)).T)(splprep(np.array(pts,float).T,s=0,k=2)[0]); R_=f(half[3:]); O=Polygon(np.r_[np.array(half[:3]),R_,(R_*[-1,1])[::-1],np.array(half[1:3])[::-1]*[-1,1]]*s).buffer(0)
    holes=[Point(x*s*k,z*s).buffer(r*s,8) for k in (-1,1) for x,z,r in ((.155,-.60,.030),(.23,-.70,.028),(.44,-.56,.026),(.10,-.78,.024))]; O=O.difference(unary_union(holes)).simplify(.001); M=upright((0,.05*s,0)); plate(m,O,.07*s,RED,.008,2,M,tint=(.95,.9,.9)); plate(m,O.difference(O.buffer(-.022*s)),.078*s,GILT,.003,1,M,back=False)
    for k in (-1,1):
        for x,z,r,d in ((.30,-.46,.085,1),(.17,-.76,.085,-1),(.49,-.60,.055,1),(.10,-.96,.045,-1)):
            a=np.linspace(0,3.3*np.pi,36); e=r*(1-a/a[-1]*.85); tube(m,np.c_[k*(x+d*e*np.cos(a))*s,np.full(36,-.022*s),(z+e*np.sin(a))*s],np.linspace(.010,.005,36)*s,GILT,8)
    m.join(nail_cover(.105*s),move(0,-.022*s,-.40*s)); return m
# ---- doors, windows --------------------------------------------------------------------------------------------------------------
def door_leaf(w,h,hinge=-1):
    """plank door: studs and straps on the front (-y), frame and panels behind; hinge at x=0, leaf runs to +x (hinge=-1) ; foot z=0"""
    m=Mesh(); t=.055; n=9
    for i in range(n): a,b=w*i/n,w*(i+1)/n; m.join(part(block,(a+.0012,-t,0),(b-.0012,0,h),RED,.003,1,tint=tone()))
    for z in np.linspace(.09,h-.09,7): bar(m,(.02,.045,z-.06),(w-.02,.045,z-.06),.09,.12,RED)
    for x in (.06,w*.5,w-.06): bar(m,(x,.030,.02),(x,.030,h-.02),.10,.06,RED,up=(0,1,0),mid=True)
    k=Mesh(); g=Polygon([(-.052,0),(0,.062),(.052,0),(0,-.062)]); plate(k,g,.008,'sumi',.003,1,upright(),back=False); lathe(k,[(.022,0),(.021,.012),(.013,.021),(0,.024)],'sumi',n=14,M=upright((0,-.007,0))); Z=np.linspace(h*.10,h*.90,4); at=[move(x,-t-.001,z) for z in Z for x in np.linspace(w*.14,w*.90,5)]; many(m,k,at,tint=(1,1,1))
    s=unary_union([rect(0,-.05,.36,.05),Point(.37,0).buffer(.066,12),Point(.30,.03).buffer(.045),Point(.30,-.03).buffer(.045)])
    for z in (h*.045,h*.955): plate(m,affinity.translate(s,0,z),.009,'sumi',.003,1,upright((0,-t-.001,0))); [lathe(m,[(.010,0),(.007,.006),(0,.008)],'sumi',M=upright((x,-t-.009,z)),n=8) for x in (.06,.14,.22,.30,.37)]
    plate(m,rect(w-.10,0,w,.10),.006,GILT,.002,1,upright((0,-t-.001,0)),back=False); return m
def slat_window(w,h,n=None,mat=GREEN,fr=.085,gilt=True,d=.07,back=True):
    """window with upright slats in a red frame, thin gilt edge inside; origin = middle of the sill line"""
    m=Mesh()
    for x in (-w/2+fr/2,w/2-fr/2): bar(m,(x,0,0),(x,0,h),fr,.13,RED,up=(0,1,0),mid=True)
    for z in (0,h-fr): bar(m,(-w/2+fr,0,z),(w/2-fr,0,z),.13,fr,RED)
    a,b=w/2-fr,h-2*fr
    if gilt:
        for y in (-.050,.050):
            for s in (-1,1): bar(m,(s*(a-.012),y,fr),(s*(a-.012),y,fr+b),.024,.026,GILT,b=.003,up=(0,1,0),mid=True,tint=(.9,.85,.7)); bar(m,(-a+.024,y,fr+(b-.024 if s>0 else 0)),(a-.024,y,fr+(b-.024 if s>0 else 0)),.026,.024,GILT,b=.003,tint=(.9,.85,.7))
    n=n or int((2*a-.05)/.062); q=part(bar,(0,0,fr+.02),(0,0,fr+b-.02),.036,.036,mat,b=.002,up=unit(A(1,1,0)),mid=True,caps=False,tint=(1,1,1)); many(m,q,[move(-a+.03+(i+.5)*(2*a-.06)/n,0,0) for i in range(n)]); return m
# ---- guardian figure -------------------------------------------------------------------------------------------------------------
def blob(m,f,lo,hi,h,mat,tint=(1,1,1),**k):
    """surface of a field f(x,y,z)>0 inside (marching cubes), smooth normals"""
    from skimage.measure import marching_cubes as mc
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; X=np.meshgrid(*ax,indexing='ij'); F=f(*X); v,t,n,_=mc(F,0.,spacing=(h,)*3); v=v+np.array(lo); e=h*.5; g=-np.stack([f(*(v+d).T)-f(*(v-d).T) for d in np.eye(3)*e],-1); g=unit(g); tint=tint(*v.T) if callable(tint) else tint; c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); fl=(c*g[t[:,0]]).sum(1)<0; t=t.copy(); t[fl]=t[fl][:,::-1]; m.add('solid',v,t,np.c_[v[:,0]+v[:,1]*.5,v[:,2]],mat,nrm=g,tint=tint,**k)
def ell(c,r):
    c,r=np.array(c,float),np.array(r,float); return lambda x,y,z:(1-np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2))*r.min()
def capsule(a,b,r0,r1):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=d@d
    def f(x,y,z): t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/l,0,1); return r0+(r1-r0)*t-np.sqrt((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2+(z-a[2]-t*d[2])**2)
    return f
def melt(k,*fs):
    def f(x,y,z): a=np.stack([g(x,y,z) for g in fs]); return k*np.log(np.exp(np.clip(a/k,-60,60)).sum(0))
    return f
def guardian(robe=(.045,.30,.35),pink=(.50,.20,.24),open_mouth=True,q=1.,trim=(.75,.62,.35)):
    """seated court guard (zuijin), 1.25 m high over his seat: black hat with side fans, wide-sleeved robe with a white collar, chequered trousers, gold-worked belt end, bow, quiver of arrows fanned behind"""
    m=Mesh(); h=.015/q; cl=dict(size=(0,.3)); R_='cloth_red'
    def fold(f,a,kx,kz): return lambda x,y,z:f(x,y,z)+a*np.sin(x*kx+z*kz+np.sin(y*9)*1.3)*np.clip((.82-z)*1.6,0,1)+a*.5*np.sin(x*kx*2.3-z*7+y*11)*np.clip((.82-z)*1.6,0,1)
    body=melt(.03,ell((0,.06,.58),(.27,.19,.36)),capsule((-.17,.05,.82),(.17,.05,.82),.095,.095),capsule((-.24,.03,.77),(-.345,-.10,.50),.095,.150),capsule((.24,.03,.77),(.345,-.10,.50),.095,.150),capsule((-.345,-.12,.47),(-.19,-.27,.45),.125,.105),capsule((.345,-.12,.47),(.19,-.27,.45),.125,.105),ell((0,-.05,.40),(.30,.22,.13))); blob(m,fold(body,.008,30,9),(-.62,-.46,.16),(.62,.36,1.0),h,R_,tint=robe,**cl)
    lathe(m,[(.070,0),(.074,.015),(.062,.050),(.056,.052)],'cloth_white',at=(0,.005,.885),n=24,tint=(1.1,1.1,1.1),**cl); lathe(m,[(.095,-.02),(.088,.012),(.072,.030)],R_,at=(0,.008,.872),n=24,tint=robe,**cl)
    for s in (-1,1):      # sleeve ends lie out to both sides like long leaves, pale lining inside
        t=np.linspace(0,1,16); up=np.c_[.20+.66*t,.47+.055*np.sin(t*np.pi)-.10*t**1.6]; dn=np.c_[.20+.66*t,.27-.035*np.sin(t*np.pi)+.10*t**2.2]; g=Polygon(np.r_[up,dn[::-1]]*[s,1]).buffer(-.03).buffer(.045); B=turn('z',s*9); plate(m,g,.085,R_,.035,4,B@upright((0,-.12,0)),tint=robe,**cl); li=Polygon((np.r_[np.c_[.44+.38*t,.415+.02*np.sin(t*np.pi)-.045*t],np.c_[.44+.38*t,.345-.030*np.sin(t*np.pi)+.025*t][::-1]])*[s,1]); plate(m,li,.088,'cloth_white',.004,1,B@upright((0,-.119,0)),tint=pink,back=False,**cl)
        check_=lambda x,y,z:np.where((((x*s+y*.6)*24).astype(int)+(z*24+40).astype(int)+((x*s-y*.6)*24).astype(int)*0)[:,None]%2==0,np.array([[.95,.90,.78]]),np.array([[.52,.48,.42]]))
        leg=melt(.03,capsule((s*.12,-.04,.26),(s*.24,-.42,.25),.150,.140),capsule((s*.24,-.41,.23),(s*.225,-.45,-.10),.135,.110)); blob(m,fold(leg,.007,36,5),(min(0,s*.5),-.64,-.24),(max(0,s*.5),.20,.48),h,'cloth_white',tint=check_,**cl); blob(m,melt(.02,capsule((s*.23,-.46,-.16),(s*.25,-.62,-.205),.062,.045),ell((s*.255,-.66,-.19),(.045,.05,.05))),(s*.24-.12,-.74,-.28),(s*.24+.12,-.36,-.06),h,'sumi')
        hand=melt(.008,ell((s*.15,-.365,.475),(.040,.050,.030)),*[capsule((s*(.125+.017*i),-.395,.470-.004*i),(s*(.120+.016*i),-.415,.445-.004*i),.0095,.008) for i in range(4)],capsule((s*.125,-.36,.495),(s*.108,-.395,.488),.011,.009)); blob(m,hand,(s*.15-.075,-.45,.41),(s*.15+.075,-.29,.53),.0055/q,'wood_hinoki',tint=(.62,.44,.34),**cl)
    skin_=(.66,.47,.36); hd=dict(tint=skin_,size=(0,.3)); head=melt(.010,ell((0,0,1.055),(.078,.094,.115)),ell((0,-.040,.985),(.050,.052,.048)),capsule((0,-.090,1.075),(0,-.108,1.030),.008,.014),ell((-.013,-.096,1.026),(.010,.012,.008)),ell((.013,-.096,1.026),(.010,.012,.008)),ell((-.034,-.070,1.022),(.026,.024,.024)),ell((.034,-.070,1.022),(.026,.024,.024)),ell((-.032,-.082,1.088),(.026,.012,.008)),ell((.032,-.082,1.088),(.026,.012,.008)),capsule((0,.01,.86),(0,0,.95),.046,.046),ell((0,-.088,.999),(.020,.010,.006)),ell((0,-.084,.978 if open_mouth else .985),(.018,.010,.006)),ell((-.080,.01,1.045),(.010,.020,.030)),ell((.080,.01,1.045),(.010,.020,.030))); blob(m,head,(-.11,-.14,.82),(.11,.12,1.19),.006/q,'wood_hinoki',**hd)
    for s in (-1,1): blob(m,ell((s*.032,-.083,1.062),(.0165,.010,.0068)),(s*.032-.03,-.10,1.045),(s*.032+.03,-.06,1.08),.0035/q,'paper'); lathe(m,[(.0068,-.004),(.0058,.0005),(0,.0015)],'sumi',M=frame((s*.032,-.0925,1.062),(1,0,0),(0,0,1),(0,-1,0)),n=10); tube(m,[(s*.014,-.094,1.097),(s*.034,-.095,1.105),(s*.056,-.080,1.099)],[.0025,.0042,.002],'sumi',6); tube(m,[(s*.003,-.1005,1.008),(s*.020,-.098,1.004),(s*.038,-.083,.992),(s*.043,-.074,.975)],[.003,.0042,.003,.001],'sumi',6)
    blob(m,ell((0,-.088,.989),(.017,.006,.0075 if open_mouth else .002)),(-.03,-.10,.97),(.03,-.07,1.005),.003/q,R_,tint=(.10,.3,.3)); tube(m,[(0,-.086,.958),(0,-.090,.940),(0,-.084,.905)],[.006,.007,.001],'sumi',8)
    # hat: cap, upright back, tail, fans of horsehair at the temples
    K=dict(tint=(1.2,1.2,1.25)); blob(m,ell((0,.012,1.125),(.092,.106,.062)),(-.13,-.13,1.118),(.13,.15,1.21),.008/q,'sumi',**K); lathe(m,[(.088,-.016),(.093,-.012),(.094,.012),(.088,.016)],'sumi',at=(0,.008,1.118),n=32,**K); blob(m,melt(.01,ell((0,.072,1.215),(.034,.030,.070)),ell((0,.060,1.165),(.050,.045,.030))),(-.07,0,1.12),(.07,.13,1.31),.008/q,'sumi',**K); tube(m,[(0,.09,1.25),(0,.16,1.235),(0,.19,1.15),(0,.20,1.0),(0,.20,.80)],[.012,.014,.016,.018,.018],'sumi',8)
    for s in (-1,1):
        for i in range(15): a=math.radians(-62+i*9.); tube(m,[(s*.084,.004,1.085),(s*(.084+.030*math.cos(a)),-.004,1.085+.030*math.sin(a)),(s*(.084+.062*math.cos(a)),-.010,1.082+.062*math.sin(a))],[.0045,.0045,.003],'sumi',5)
        tube(m,[(s*.088,-.01,1.11),(s*.082,-.045,1.0),(s*.03,-.072,.945),(0,-.075,.94)],.003,'cloth_purple',5)
    # belt end: gold work on a dark ground
    Z=turn('x',-7); plate(m,rect(-.050,-.06,.050,.40),.018,GILT,.004,1,upright((0,-.455,0))@Z,tint=trim); plate(m,rect(-.038,-.048,.038,.388),.004,R_,.001,1,upright((0,-.474,0))@Z,back=False,tint=(.06,.4,.5))
    for i in range(5): m.join(flower(.026,8,t=.007),upright((0,-.478,0))@Z@move(0,.0+i*.085,0)@np.linalg.inv(upright()))
    plate(m,Polygon([(-.17,.36),(.17,.36),(.15,-.12),(-.15,-.12)]),.03,R_,.01,2,upright((0,-.40,0))@Z,tint=robe,**cl)
    for i in range(13):
        a=math.radians(-40+i*68/12); d=A(math.sin(a),.05,math.cos(a)); p=A(.07+.22*math.sin(a),.25,.66); tube(m,[p,p+d*.66],.0042,'bamboo',6,tint=(.45,.38,.3)); b=p+d*.62
        for s in (-1,1): e=A(math.cos(a)*s,0,-math.sin(a)*s); plate(m,Polygon([(0,-.12),(.017,-.10),(.017,.0),(0,.02)]),.0015,'paper',0,1,frame(b,e,d,np.cross(e,d)),tint=(.35,.30,.27))
    m.join(part(block,(-.04,.20,.34),(.20,.30,.70),'sumi',.02)); t=np.linspace(-1,1,31); c=np.c_[-.46+.42*t,-.36+.05*np.cos(t*np.pi/2),.40-.20*t+.07*np.cos(t*np.pi)*.8]; tube(m,c,.0105,'sumi',8); tube(m,[c[0],c[-1]],.0018,'rope',5); g0=A(.50,-.05,.36); tube(m,[g0,A(.80,.12,.16)],[.018,.014],'sumi',10); tube(m,[A(.40,-.16,.46),A(.46,-.10,.60)],[.014,.016],'cloth_white',8); lathe(m,[(.020,0),(.024,.012),(.012,.03),(0,.034)],GILT,at=(.46,-.10,.60),n=12); return m
