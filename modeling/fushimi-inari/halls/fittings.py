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
def curtain(w,h,widths=(.26,.62,.62,.62,.62,.62,.26),crests=(1,3,5),seed=2,sh='gate_cloth'):
    """white curtain of n strips hung from a pole (z=0 is the upper edge), falling in soft folds; weave, seams and flowers are in the sheet. Origin = upper middle"""
    m=Mesh(); R=np.random.default_rng(seed); q_=w/sum(widths); n=len(widths); xx=-w/2+np.r_[0,np.cumsum(widths)]*q_
    for i in range(n):
        W=widths[i]*q_; x0=xx[i]+.003; x1=x0+W-.006; ph=R.uniform(0,6.28,4); am=R.uniform(.6,1.2,4)
        def fold(x,z):
            t=np.clip(-z/h,0,1); s=(x-x0)/W; return -(.012+.030*t*am[0]*np.sin(s*np.pi*2.1+ph[0]+t*.7)+.014*am[1]*np.sin(s*np.pi*5+ph[1])*(.35+.65*t)+.018*t*am[2]*np.cos(ph[2]+t*3.2)+.025*t**2*am[3]*(s-.5))
        xs=np.linspace(x0,x1,37); zs=-np.linspace(0,h+.012*np.sin(ph[3]),31)[::-1]; X,Z=np.meshgrid(xs,zs); P=np.stack([X,fold(X,Z),Z+.006*np.sin((X-x0)/W*6.28+ph[1])*(-Z/h)],-1); k='crest' if i in crests else 'plain'; uu=(0,1) if W>.5 else ((1-W/.62,1) if i==0 else (0,W/.62)); sheet(m,sh,k,P,u=uu); B=P.copy(); B[...,1]+=.016; sheet(m,sh,k,B,u=uu,flip=True,tint=(.9,.9,.9)); sheet(m,sh,k,np.stack([B[0],P[0]]),u=uu,v=(0,.004),tint=(.9,.9,.9))
    tube(m,[(-w/2-.05,.012,.018),(w/2+.05,.012,.018)],.018,'wood_dark',12); k=part(tube,[(0,.012+.021*np.sin(a),.018+.021*np.cos(a)) for a in np.linspace(0,2*np.pi,9)],.004,'rope',6)
    many(m,k,[move(-w/2+(i+.5)*w/(n*3),0,0) for i in range(n*3)]); return m
def tassel(l=.24):
    """silk tassel: red knot, a dark skirt of threads that opens downwards"""
    m=Mesh(); lathe(m,[(0,-l),(.076,-l),(.070,-l*.72),(.060,-l*.36)],'cloth_white',n=28,tint=(.055,.036,.040)); k=part(tube,[(0,-.0765,-l),(0,-.0705,-l*.72),(0,-.0605,-l*.36)],.0030,'cloth_white',5,ends=False,tint=(.085,.052,.056)); many(m,k,[turn('z',i*15) for i in range(24)]); lathe(m,[(.060,-l*.36),(.063,-l*.30),(.061,-l*.10),(.050,-l*.02),(0,0)],'cloth_red',n=28,tint=(1.1,1.6,1.)); tube(m,[(0,0,-.01),(0,0,.10)],.006,'cloth_red',8); return m
def blind(w,h,strips=3,tassels=True):
    """bamboo blind with brocade edging, origin = upper middle"""
    m=Mesh(); f=lambda x,z:-.006*np.sin(x*2.3+1)*(-z/h); x=np.linspace(-w/2,w/2,17); X,Z=np.meshgrid(x,np.linspace(-h,0,9)); k='blind%d'%strips
    sheet(m,'gate',k,np.stack([X,f(X,Z),Z],-1)); sheet(m,'gate',k,np.stack([X,f(X,Z)+.008,Z],-1),flip=True,tint=(.9,.9,.9))
    tube(m,[(-w/2,.004,-h-.012),(w/2,.004,-h-.012)],.019,'bamboo',12,tint=(1.5,.8,.5))
    if tassels:
        for s in (-1,1): m.join(tassel(),move(s*w*.25,-.012,-h+.0))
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
        q=Mesh(); P2=[(x,y-.0045,z) for x,y,z in P]; q.quad('solid',P2,'paper',glow=.35,tint=(1,.72,.42)); L.join(q,M)
        for j in range(1,5): s=j/5*2-1; bar(m,(s*w0,-w0-.016,z0),(s*w1,-w1-.016,z1),.008,.010,GREEN,b=.001,up=(0,1,0),mid=True,M=M)
        for j in range(1,5): z=z0+(z1-z0)*j/5; w=c(z)-.012; bar(m,(-w,-w-.017,z),(w,-w-.017,z),.010,.008,GREEN,b=.001,M=M)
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
def glyph(c,px,size=.9):
    from PIL import Image,ImageDraw,ImageFont
    p=next(p for p in (WORK+'/font/YujiBoku-Regular.ttf',HERE+'/../work/rolling-houses/font/YujiBoku-Regular.ttf') if os.path.exists(p)); f=ImageFont.truetype(p,int(px*size)); im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[0]-b[2])/2,(px-b[1]-b[3])/2),c,font=f,fill=255); return im
def brush(im,seed,amount=1.):
    """a printed letter becomes a painted one: the outline wanders, thin places dry out"""
    from scipy.ndimage import gaussian_filter,map_coordinates
    a=np.asarray(im,float)/255; h,w=a.shape; r=np.random.default_rng(seed); n=lambda s:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,(h,w)),s)); Y,X=np.mgrid[0:h,0:w].astype(float); k=w/512*amount
    a=map_coordinates(a,[Y+n(w*.03)*3.2*k+n(w*.006)*1.1*k,X+n(w*.03)*3.2*k+n(w*.006)*1.1*k],order=1); a=gaussian_filter(a,.8*w/512); hair=gaussian_filter(r.normal(0,1,(h,w)),(w*.03,w*.0022)); hair/=hair.std(); body=gaussian_filter(a,w*.012); a=a*(1-np.clip((hair-1.25)*.9,0,.85)*(body<.93)); return np.clip((a-.35)*3.2,0,1)
def letters_gilt(text,w,h,seed=4):
    """brush letters one under the other as raised gilt pieces; middle at 0,0"""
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
def running(text,w,h,seed=6):
    """the same letters in a running hand: slim strokes, every letter its own size and slant, hair lines from one to the next. Middle at 0,0"""
    from skimage.measure import find_contours; from scipy.ndimage import grey_erosion,gaussian_filter,map_coordinates
    R=np.random.default_rng(seed); n=len(text); N=300; sz=np.array([1.04,.95,1.12,1.08,.92,1.02,1.,1.])[:n]; wd=np.array([1.04,.84,1.06,.98,1.02,1.0,1.,1.])[:n]; sl=np.array([-.05,.05,-.02,.05,-.03,.02,0,0])[:n]; dx=np.array([.02,-.03,.015,-.02,.02,.0,0,0])[:n]; cell=h/sz.sum(); y=h/2; out=[]; E=[]
    for i,c in enumerate(text):
        a=np.pad(brush(glyph(c,N,.94),seed+i,1.),20); a=grey_erosion(a,footprint=np.hypot(*np.mgrid[-2:3,-2:3])<2.3); Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(float); q=lambda k:(lambda b:b/b.std())(gaussian_filter(R.normal(0,1,a.shape),k)); a=gaussian_filter(map_coordinates(a,[Y+2.2*q(40),X+2.6*q(36)],order=1),2.2); M=a.shape[0]; P=[]
        for q_ in find_contours(a,.40):
            g=Polygon([(x/N-M/N/2,M/N/2-y_/N) for y_,x in q_]).buffer(0)
            if g.area>2e-4: P.append(g)
        P.sort(key=lambda g:-g.area); G=Polygon()
        for g in P: G=G.difference(g) if G.contains(g.representative_point()) else G.union(g)
        k=sz[i]*cell; G=affinity.affine_transform(G,[w*wd[i],w*.10*wd[i],sl[i]*k*.5,k*1.04,dx[i]*w,y-k/2]); G=G.simplify(.0008); y-=k; out.append(G); v=np.concatenate([np.array(g.exterior.coords) for g in getattr(G,'geoms',[G])]); E.append((v[v[:,1].argmax()],v[v[:,1].argmin()]))
    for i,((t0,b0),(t1,b1)) in enumerate(zip(E[:-1],E[1:])):
        if i not in (1,3): continue      # only two letters run into the next one
        t=np.linspace(0,1,9)[:,None]; c=b0+(t1-b0)*t+A(.016,0)*np.sin(np.pi*t); d=unit(np.gradient(c,axis=0)); e=np.c_[-d[:,1],d[:,0]]*np.linspace(.0075,.0045,9)[:,None]*.8; out.append(Polygon(np.r_[c+e,(c-e)[::-1]]).buffer(.001))
    return unary_union(out)
def plaque(text='伏見稲荷大社',w=.575,h=1.17,W=1.20,H=1.78):
    """deep blue field with raised gilt letters, gilt inner frame with studs, carved and painted cloud board (green, two blues, red, white lines) with a thick gilt edge cut into lobes. Origin = middle of the back, field in the plane y=0"""
    m=Mesh(); U=lambda y:upright((0,y,0)); plate(m,rect(-w/2-.01,-h/2-.01,w/2+.01,h/2+.01),.02,'cloth_red',.001,1,U(.01),tint=(.005,.40,3.2),size=(0,0))
    plate(m,running(text,.245,1.10),.010,GILT,.003,1,U(-.0095),back=False,tint=(1.1,1.05,.95))
    fr=lambda a,b:rect(-w/2-b,-h/2-b,w/2+b,h/2+b).difference(rect(-w/2-a,-h/2-a,w/2+a,h/2+a))
    plate(m,fr(-.004,.050),.050,GILT,.016,3,U(.005)); k=part(lathe,[(.0095,0),(.008,.004),(0,.007)],'sumi',n=8); pts=[]; a,b=w/2+.023,h/2+.023
    for i in np.linspace(-1,1,9): pts+=[(i*a,b),(i*a,-b)]
    for i in np.linspace(-1,1,17)[1:-1]: pts+=[(a,i*b),(-a,i*b)]
    many(m,k,[U(-.0445)@move(x,y) for x,y in pts],tint=(5.,2.6,.9))
    # outline of one quarter: a square corner, half a lobe on top, one and a half lobes at the side; sharp cuts between them
    def lobe(c,half,out,deep,ax,n=15): t=np.linspace(-1,1,n); u=c+half*t; v=out*(1-np.abs(t)**3.2*.10); return np.stack([v,u] if ax else [u,v],-1)
    L=[rect(-W/2+.12,-H/2+.12,W/2-.12,H/2-.12)]
    for sx in (-1,1):
        for sy in (-1,1): L.append(Polygon([(sx*a_,sy*b_) for a_,b_ in ((W/2-.33,H/2-.33),(W/2-.33,H/2-.012),(W/2-.28,H/2+.004),(W/2+.006,H/2+.012),(W/2+.006,H/2-.34),(W/2-.006,H/2-.385),(W/2-.09,H/2-.395),(W/2-.2,H/2-.36))]).buffer(0))
        for c,hh in ((0,.155),): L.append(Polygon([(sx*(W/2-.16),c-hh*.62),*[(sx*x,y) for x,y in lobe(c,hh,W/2-.002,.1,1)],(sx*(W/2-.16),c+hh*.62)]).buffer(0))
        for sy in (-1,1): L.append(Polygon([(sx*(W/2-.16),sy*.335-.07),*[(sx*x,y) for x,y in lobe(sy*.335,.145,W/2-.004,.1,1)],(sx*(W/2-.16),sy*.335+.07)]).buffer(0))
    for sy in (-1,1): L.append(Polygon([(-.13,sy*(H/2-.16)),*[(x,sy*y) for x,y in lobe(0,.20,H/2-.030,.1,0)],(.13,sy*(H/2-.16))]).buffer(0))
    O=unary_union(L).buffer(-.004).buffer(.004); I=rect(-w/2-.045,-h/2-.045,w/2+.045,h/2+.045); F=O.difference(I); e=.047
    plate(m,F.buffer(-.02),.03,'cloth_red',.001,1,U(.03),tint=(.02,.3,.3),size=(0,0)); rim=O.difference(O.buffer(-e,join_style='mitre')); plate(m,rim,.085,GILT,.022,4,U(.03),tint=(1.05,1.,.92))
    g=O.buffer(-e+.002,join_style='mitre').difference(I); pnt=lambda q,d,c,mt='cloth_red':None if q.is_empty else plate(m,q,.008,mt,.001,1,U(-.022-d),back=False,tint=c,size=(0,0)); WH,GR,N1,N2,RD=(1.,28.,23.),(.02,5.,2.5),(.009,.57,3.1),(.14,6.7,12.),(1.,1.4,1.4)
    ring_=lambda q,a_,b_:q.buffer(-a_).difference(q.buffer(-b_)); pnt(g,0,GR); pnt(ring_(g,.014,.023),.004,WH); pnt(g.buffer(-.046).difference(g.buffer(-.054)),.004,tuple(.55*q for q in WH))
    def heart(x,y,r,turn_,c,mid=RD):
        q=affinity.translate(affinity.rotate(unary_union([Point(-.42*r,.25*r).buffer(.55*r,8),Point(.42*r,.25*r).buffer(.55*r,8),Polygon([(-.88*r,.0),(0,-1.05*r),(.88*r,.0),(0,.5*r)])]),turn_,origin=(0,0)),x,y).intersection(g); pnt(q.buffer(.008).intersection(g),.008,WH); pnt(q,.012,c); pnt(affinity.scale(q,.42,.42),.016,mid)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*(W/2-.165),sy*(H/2-.165); heart(x,y,.058,math.degrees(math.atan2(sy,sx))-90,N1); heart(x-sx*.115,y+sy*.018,.040,0 if sy>0 else 180,N1,N2); heart(x+sx*.018,y-sy*.125,.040,90*-sx,N1,N2); heart(sx*(W/2-.115),sy*.49,.030,90*sx,RD,WH); heart(sx*(W/2-.115),sy*.165,.030,90*sx,RD,WH); heart(sx*(W/2-.125),sy*.33,.045,-90*sx,N1,N2); heart(sx*.235,sy*(H/2-.125),.030,180 if sy>0 else 0,RD,WH)
        heart(sx*(W/2-.125),0,.050,-90*sx,N1)
    for sy in (-1,1): heart(0,sy*(H/2-.135),.055,0 if sy>0 else 180,N1)
    for s in (-1,1): bar(m,(s*.34,.10,-H/2+.05),(s*.34,-.02,-H/2-.03),.07,.09,'sumi',b=.01)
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
    m.join(flower(.165,12),move(0,-t/2-.006,h*.66)); L=t+.10
    for x,z,r in ((0,h+.045,.050),(-.20,h-.045,.044),(.20,h-.045,.044)): M=frame((x,t/2+.02,z),(1,0,0),(0,0,1),(0,-1,0)); lathe(m,[(0,0),(r-.004,0),(r,.008),(r,L-.008),(r-.004,L),(r*.8,L),(r*.8,L-.010),(0,L-.010)],mat,M=M,n=24,tint=tint); m.join(flower(r*.74,10,t=.012),move(x,t/2+.02-L+.006,z))
    bar(m,(0,t/2,h-.03),(0,-t/2-.05,h-.03),.40,.05,mat,b=.010,tint=tint)
    for B in m.b.values():      # the foot steps forward in a curve
        for i,P in enumerate(B['pos']): P=np.array(P,float); P[:,1]-=.14*np.clip(1-P[:,2]/h,0,1)**1.6; B['pos'][i]=P.astype('f4')
    return m
def pendant(s=1.):
    """gable ornament (gegyo): turnip-shaped pendant with leaf scrolls left and right, red with gilt rims, six-sided boss; origin = its upper middle"""
    m=Mesh(); q=lambda *p:np.array(p)*s
    half=[(0,.02),(.30,-.20),(.60,-.52),(.74,-.72),(.66,-.70),(.60,-.76),(.52,-.68),(.46,-.72),(.40,-.62),(.33,-.60),(.34,-.72),(.28,-.84),(.20,-.88),(.17,-.99),(.10,-1.00),(.06,-1.10),(0,-1.20)]
    from scipy.interpolate import splprep,splev
    f=lambda pts,n=160:(lambda t:np.array(splev(np.linspace(0,1,n),t)).T)(splprep(np.array(pts,float).T,s=0,k=2)[0]); R_=f(half[3:]); O=Polygon(np.r_[np.array(half[:3]),R_,(R_*[-1,1])[::-1],np.array(half[1:3])[::-1]*[-1,1]]*s).buffer(0)
    holes=[Point(x*s*k,z*s).buffer(r*s,8) for k in (-1,1) for x,z,r in ((.155,-.60,.030),(.23,-.70,.028),(.44,-.56,.026),(.10,-.78,.024))]; O=O.difference(unary_union(holes)).simplify(.001); M=upright((0,.05*s,0)); plate(m,O,.07*s,RED,.008,2,M,tint=(.95,.9,.9)); plate(m,O.difference(O.buffer(-.022*s)),.070*s+PROUD+.002,GILT,.003,1,M,back=False)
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
def seated(left,q=1.):
    """guard on his bench as the niches show him between blind and pickets: narrow shoulders, sleeves that end like leaves at both sides, a striped or plain robe front between patterned trousers. z=0 = seat, looks to -y; left: dark red silk, otherwise black"""
    m=Mesh(); CW=A(.680,.665,.625); C=lambda *c:tuple(A(*c)/CW); W_='cloth_white'; cl=dict(size=(0,.0)); coat=C(.42,.085,.13) if left else C(.050,.052,.056); th=np.linspace(0,2*np.pi,41)
    def ring(z,a,b,y=0.,p=.85): return np.stack([a*np.sign(np.cos(th))*np.abs(np.cos(th))**p,y+b*np.sign(np.sin(th))*np.abs(np.sin(th))**p,np.full(41,z)],-1)
    rows=np.array([(.46,.300,.20),(.52,.315,.205),(.60,.330,.20),(.68,.325,.19),(.75,.300,.18),(.80,.262,.165),(.84,.200,.14),(.865,.130,.115),(.885,.085,.090)]); z=np.linspace(0,8,40); k=np.arange(9); P=np.stack([ring(*[np.interp(t,k,rows[:,c]) for c in range(3)]) for t in z]); N=P-A(0,0,0); f=np.sin(P[...,0]*31+P[...,2]*9)*np.sin(P[...,2]*17+P[...,0]*5); P=P*(1+.030*f[...,None]*A(1,1,0)); v=np.broadcast_to((.70+.45*np.clip((P[...,2:]-.5)/.35,0,1)+.22*f[...,None])*(1+.35*np.exp(-((np.abs(P[...,:1])-.10-.10*(P[...,2:]-.5)/.35)/.035)**2)),P.shape); skin(m,P,W_,tint=(v*A(*coat)).reshape(-1,3),**cl); m.add('solid',P[0],[(0,i+1,i) for i in range(1,40)],P[0][:,:2],W_,nrm=(0,0,-1),tint=coat)
    lathe(m,[(.092,.872),(.094,.90),(.078,.905)],W_,n=28,tint=C(.62,.58,.50),**cl); lathe(m,[(.055,.88),(.052,.97)],'wood_hinoki',n=20,tint=(.55,.30,.24)); blob(m,ell((0,-.01,1.05),(.082,.095,.115)),(-.11,-.13,.92),(.11,.11,1.18),.012/q,'wood_hinoki',tint=(.60,.34,.27)); blob(m,ell((0,.02,1.12),(.10,.11,.07)),(-.13,-.12,1.10),(.13,.16,1.20),.012/q,'sumi')
    for s in (-1,1):
        blob(m,ell((s*.105,.02,.975),(.028,.05,.055)),(s*.105-.05,-.05,.90),(s*.105+.05,.09,1.05),.010/q,'sumi')      # side hair and the fans of the hat
        t=np.linspace(0,1,15); up=np.c_[.26+.40*t,.545+.030*np.sin(t*np.pi)-.075*t**1.5]; dn=np.c_[.26+.40*t,.405-.020*np.sin(t*np.pi)+.055*t**2]; g=Polygon(np.r_[up,dn[::-1]]*[s,1]).buffer(-.02).buffer(.03); U=upright((0,-.10,0)); plate(m,g,.07,W_,.028,3,U,tint=coat,**cl); li=affinity.scale(g,.80,.52,origin=(s*.50,.468)); plate(m,li,.073,W_,.002,1,U,tint=C(.62,.26,.30) if left else C(.24,.15,.16),back=False,**cl)
        blob(m,ell((s*.085,-.215,.565),(.050,.040,.022)),(s*.085-.06,-.27,.53),(s*.085+.06,-.16,.60),.010/q,'wood_hinoki',tint=(.34,.17,.15))
    # front of the robe: from the waist over the knees, narrow folds, colours in upright bands
    xs=np.linspace(-.335,.335,135); zs=np.linspace(.17,.56,34); X,Z=np.meshgrid(xs,zs); a=np.abs(X); hang=1-np.clip((Z-.30)/.26,0,1)**2; Y=-.19-.21*hang-.035*np.exp(-((a-.19)/.07)**2)*hang+.10*np.clip((a-.27)/.07,0,1)**2+.006*np.sin(X*95); ck=((np.floor(X/.022)+np.floor(Z/.026))%2)[...,None]; dia=((np.floor((X+Z*.5)/.016)+np.floor((X-Z*.5)/.016))%2)[...,None]; B=lambda lo,hi:((a>=lo)&(a<hi))[...,None]; ln=(.75+.5*(np.sin(X*210)>0))[...,None]
    if left: T=B(0,.050)*(A(.36,.38,.62)*(1-ck*.55))+B(.050,.175)*A(.30,.100,.190)*ln+B(.175,.262)*(A(.62,.50,.24)*dia+A(.30,.21,.10)*(1-dia))+B(.262,1)*A(.020,.045,.26)
    else: T=B(0,.040)*(A(.62,.30,.085)*(1-.35*ck))+B(.040,.125)*A(.014,.014,.022)+B(.125,.140)*A(.05,.08,.35)+B(.140,.255)*(A(.66,.58,.42)*dia+A(.20,.15,.085)*(1-dia))+B(.255,1)*A(.014,.014,.016)
    T=T*(1.9 if left else 2.3)*(.80+.25*np.sin(X*95+1.2))[...,None]; skin(m,np.stack([X,Y,Z],-1),W_,tint=(T/CW).reshape(-1,3),**cl)
    for s in (-1,1): t=np.linspace(-.1,np.pi+.1,13); tube(m,np.c_[s*.115+.062*np.cos(t),np.full(13,-.46),.185+.040*np.sin(t)],.011,'paper',8,tint=(1.05,1.05,1.05)); blob(m,ell((s*.115,-.47,.165),(.050,.09,.045)),(s*.115-.07,-.58,.10),(s*.115+.07,-.36,.23),.012/q,'sumi')
    # bow on the back, end of the quiver, sword
    tube(m,[(.36,-.03,.40),(.48,-.06,.31),(.58,-.08,.20)],.009,'sumi',6); plate(m,affinity.rotate(rect(-.10,-.022,.10,.022),38),.02,'sumi',.004,1,upright((-.49,-.05,.30)),tint=(2.,1.8,1.7))
    # the draped dais under him: black, teal in the middle, white squares along both edges
    block(m,(-.60,-.62,-.52),(.60,.16,-.002),'sumi',.006); plate(m,rect(-.19,-.50,.19,-.06),.02,W_,.002,1,upright((0,-.62,0)),tint=C(.02,.20,.19),**cl)
    for z_ in (-.045,-.345):
        for i in range(-4,5): plate(m,rect(i*.145-.040,z_-.022,i*.145+.040,z_+.022),.012,'paper',.001,1,upright((0,-.642,0)),tint=(1.05,1.05,1.05))
    return m
