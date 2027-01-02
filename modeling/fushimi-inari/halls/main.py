"""The main hall (honden, 1499): five bays wide, nagare roof that sweeps far down to the front, seen mostly from its sides. Origin: middle of the roof at ground height, front (west) towards -y.
Heights and lines read from the side view by camera calibration. nagare() also draws the smaller Gonden (small.py)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *; from fittings import ridge_end
SIDE_LINE=[(-7.05,4.94),(-6.35,4.97),(-5.36,5.08),(-4.07,5.28),(-2.77,5.53),(-1.48,5.84),(-.37,6.17),(.60,6.60),(1.26,7.08),(1.77,7.68),(2.15,8.40),(2.45,9.05),(2.75,9.62),(3.02,9.10),(3.30,8.55),(3.58,8.06),(3.96,7.45),(4.53,6.80),(5.10,6.37),(5.85,6.03),(6.45,5.84),(7.05,5.70)]
MID_LINE=[(-7.05,5.02),(-5.9,5.34),(-4.4,5.76),(-3.02,6.24),(-1.65,6.77),(-.40,7.34),(.57,7.94),(1.27,8.52),(1.75,8.98),(2.2,9.42),(2.75,9.92),(3.25,9.42),(3.74,8.92),(4.14,8.28),(4.75,7.52),(5.36,6.96),(6.14,6.40),(7.05,5.80)]
MAIN=dict(name='main',F=Flow(SIDE_LINE,8.52,2.75,mid=MID_LINE,th=.33),xs=[-5.5,-3.3,-1.1,1.1,3.3,5.5],ys=[4.87,2.77,.66,-1.40],yp=-5.12,r=.165,zf=1.95,zn=4.29,ve=(1.45,1.62,1.35),front='open',fit=dict(flowers=(.66,-1.38,-3.67,4.58),hang=(.66,-1.36,-4.91,4.70),s=1.),ridge=dict(x=7.75,z=9.86,bosses=(-6,-3,0,3,6),h=(.10,.28,.15),w=.46),fence=1.75)
def shutter(m,w,h,N):
    """pair of black lattice shutters with a close grid, frames with small gilt corners, dark boards behind"""
    q=Mesh(); cw=w/2-.01
    for s in (-1,1):
        x0,x1=sorted((s*.004,s*w/2)); lattice(q,rect(x0+.05,.05,x1-.05,h-.05),pv=.072,bv=.024,ph=.072,bh=.024,mat='sumi',dv=.02); block(q,(x0,.030,0),(x1,.045,h),'sumi',.002,tint=(.7,.7,.7))
        for z in (.03,h*.5,h-.03): bar(q,(x0,0,z),(x1,0,z),.05,.06,'sumi',b=.004,mid=True)
        for x in (x0+.03,x1-.03): bar(q,(x,-.001,0),(x,-.001,h),.05,.06,'sumi',b=.004,up=(0,1,0),mid=True)
        for x in (x0+.03,x1-.03): [block(q,(x-.032,-.030,z-.032),(x+.032,-.024,z+.032),GILT,.002) for z in (.03,h-.03)]
    m.join(q,N)
def nagare(m,C,red=RED):
    F=C['F']; xs,ys,yp=C['xs'],C['ys'],C['yp']; X=xs[-1]; yb,yc=ys[0],ys[-1]; yr=F.yr; zf,zn=C['zf'],C['zn']; r=C['r']; fs=C['fit']['s']; RT=max(.53*fs+.02,F.th+.175); XV=F.XV      # RT: depth of the undersides of the rafters below the bark surface
    k_=.5 if C['name']!='main' else 1.; top=lambda y:float(F.edge(y))
    flow_roof(m,F,moss=C.get('moss',.35),old=C.get('old',0.))
    c=F.curve(); nd=normals_down(c); under=lambda y,d:np.interp(y,(c+nd*d)[:,0][np.argsort((c+nd*d)[:,0])],(c+nd*d)[:,1][np.argsort((c+nd*d)[:,0])])
    low=lambda y,d=RT:float(top(y)-d/max(.35,math.cos(math.atan(float((F.edge(y+.05)-F.edge(y-.05))/.10)))))
    # ---- boards and rafters along the slopes (they run through over the gable overhang and show inside the porch)
    M90=place((0,0,0),math.pi/2); cu=c; ok=rect(F.y0+.95*fs,0,F.y1-.95*fs,30); rib=board_(cu,yr,RT-.12,RT,ok); bd=board_(cu,yr,RT-.145,RT-.118,rect(F.y0+.5,0,F.y1-.5,30)); pr=part(plate,rib,.085,red,.004,1,frame((0,0,0),(0,1,0),(0,0,1),(1,0,0))@move(0,0,-.0425))
    st=.235*(fs*.5+.5); n=int((XV-.42)/st); X_=(np.arange(-n,n)+.5)*st; out=[x for x in X_ if abs(x)>X-.05]; many(m,pr,[move(x,0,0) for x in out])
    a_=board_(cu,yr,RT-.12,RT,rect(F.y0+.95*fs,0,yc+.3,30)); b_=board_(cu,yr,RT-.12,RT,rect(yb-.3,0,F.y1-.95*fs,30)); inn=[x for x in X_ if abs(x)<=X-.05]
    for g in (a_,b_): many(m,part(plate,g,.085,red,.004,1,frame((0,0,0),(0,1,0),(0,0,1),(1,0,0))@move(0,0,-.0425)),[move(x,0,0) for x in inn])
    for s in (-1,1): w=XV-.44-X+.2; plate(m,bd,w,WHITE,0,1,frame((s*(X-.2) if s>0 else -X+.2-w,0,0),(0,1,0),(0,0,1),(1,0,0)),tint=(.93,.92,.91))
    for g in (board_(cu,yr,RT-.145,RT-.118,rect(F.y0+.5,0,yc+.35,30)),board_(cu,yr,RT-.145,RT-.118,rect(yb-.35,0,F.y1-.5,30))): plate(m,g,2*X-.3,WHITE,0,1,frame((-X+.15,0,0),(0,1,0),(0,0,1),(1,0,0)),tint=(.93,.92,.91))
    # second row of rafters, laths and gilt ends at both eaves
    for s,ye in ((-1,F.y0),(1,F.y1)):
        M=I4 if s<0 else place((0,0,0),math.pi); Y=abs(ye); ze=lambda d:low(s*(Y-d)); y1=Y-.95*fs; e=Mesh(); z1=ze(.95*fs); zz=ze(1.5*fs); cap(e,(0,-y1,z1),(0,-1,(z1-zz)/(.55*fs)),.085,.12,.075); many(m,e,[M@move(x,0,0) for x in X_],tint=(1,1,1))
        z2=z1+.115; z3=float(F.edge(ye))-F.th-.245*fs; eave_row(m,X_,-y1+.45*fs,z2+.05+(.0),-Y+.34*fs,z3,.075,.095,M)
        L=XV-.42; x=dense(-L,L,.3); bow(m,np.c_[x,0*x-y1+.05,0*x+z1+.11],.09,.10,red,M=M); bow(m,np.c_[x,0*x-Y+.33*fs,0*x+z3+.09],.09,max(.05,float(F.edge(ye))-F.th-z3-.11),red,M=M); q=Mesh(); skin(q,np.stack([np.c_[np.array([-L,L]),[-y1+.4*fs]*2,[z2+.05+.095]*2],np.c_[np.array([-L,L]),[-Y+.3*fs]*2,[z3+.094]*2]]),WHITE,tint=(.93,.92,.91)); m.join(q,M)
        if C.get('gutter',1): L=XV+.18; tube(m,[(-L,0,0),(0,0,-.03),(L,0,-.06)],.055*fs,GILT if s>0 else 'copper_green',20,M=M@move(0,-Y-.035,float(F.edge(ye))-F.th-.09),tint=(1,.95,.85)); [tube(m,[(x_,-Y+.20,float(F.edge(ye))-F.th-.02),(x_,-Y-.035,float(F.edge(ye))-F.th-.03),(x_,-Y-.10,float(F.edge(ye))-F.th-.10),(x_,-Y-.035,float(F.edge(ye))-F.th-.165)],.008,'bronze',6,M=M) for x_ in np.linspace(-XV+.6,XV-.6,9)]
    # ---- barge boards with their gilt
    TH=F.th; d0=-(XV-.40); w1,w2=.115*fs,.21*fs+.01; a0=TH+.035
    for s in (-1,1):
        M=place((0,0,0),s*math.pi/2); q=c if s>0 else np.c_[-c[::-1,0],c[::-1,1]]; yrs=yr*s; ok=rect(min(s*(F.y0+.20),s*(F.y1-.20)),0,max(s*(F.y0+.20),s*(F.y1-.20)),30); B=lambda a,b,k=ok:board_(q,yrs,a,b,k)
        plate(m,B(a0-.10,a0),.03,'sumi_old',.002,1,M@upright((0,d0+.04,0)),tint=(1.3,1.2,1.1)); plate(m,B(a0-.01,a0+w1),.05,WHITE,.004,1,M@upright((0,d0+.01,0))); plate(m,B(a0+w1-.01,a0+w1+w2),.085,red,.006,2,M@upright((0,d0+.03,0))); plate(m,B(a0+w1+w2-.003,a0+w1+w2+.022),.06,'sumi',.004,1,M@upright((0,d0+.03,0)))
        AG=Along(q); mid=a0+(w1+w2)/2; hh=w1+w2+.04; yp_=d0-.060; qq=np.c_[q[:,0]-yrs,q[:,1]]; N=M@move(yrs,0,0); m.join(apex_plate(qq,a0-.01,a0+w1+w2+.015,1.0*fs,N,yp_+.002,r=.135*fs)); za=Along(qq).at(0,a0+w1+w2)[1]; zz=min(za,float(F.edge(yr))-(a0+w1+w2)*2.5); m.join(gegyo(.98*fs,OLD,neck=.5),M@move(yrs,d0+.045,zz-.02))
        for t in C['fit']['flowers']: AG.put(m,foliage_plate(1.02*fs,hh*1.10,res=.0075),AG.find(s*t,mid),mid,M,yp_)
        for t in C['fit']['hang']: x_,z_,_=AG.at(AG.find(s*t,a0+w1+w2),a0+w1+w2); k=(.78 if t!=C['fit']['hang'][2] else .62)*fs; m.join(gegyo(k,OLD,neck=.12),M@move(x_,d0+.045,z_-.03))
        for t,e in ((F.y0+.62*fs,1),(F.y1-.62*fs,-1)): AG.put(m,mouth_plate(1.0*fs,hh,1 if s*e>0 else 0,0 if s*e>0 else 1,crest=False,res=.0075),s*t,mid,M,yp_)
    # ---- posts, beams and the bearing blocks
    yk={y:low(y)-.005 for y in (*ys,yp)}; zc=lambda y:yk[y]-.24      # underside of the purlins
    nc=nail_cover(.062); bz=ys
    for x in xs:
        for i,y in enumerate(ys):
            if abs(x)<X-.1 and 0<i<3: continue
            ztop=min(zc(ys[1]),zc(ys[0])+.05)-.16 if i==1 else zc(y)-.19; z00=zf-.06 if zf>.3 else .03; post(m,x,y,ztop-z00,r,red,z0=z00,base=False)
            if i!=1: m.join(part(masu,.36*fs+.03,.17),move(x,y,zc(y)-.31)); hijiki(m,.46*fs,zc(y)-.17,.15,.165,red,M=move(x,y,0))
            if i==3: hijiki(m,.34*fs,zc(y)-.17,.15,.165,red,M=move(x,y,0)@turn('z',90))
            if zf>.3: sqpost(m,x,y,.05,zf-.05,.26,.02,red)
        a=.24*fs+.03; zt=zc(yp)-.40; zlow=.10; sqpost(m,x,yp,zlow,zt,a,.022,red); m.join(part(masu,.40*fs,.20),move(x,yp,zt-.005)); hijiki(m,.52*fs,zt+.17,.16,.17,red,M=move(x,yp,0),ends=(1,1)); tesaki(m,-.40*fs,.42*fs,zt+.17,.16,.17,red,M=move(x,yp,0)); block(m,(x-.24,yp-.24,-.05),(x+.24,yp+.24,.11),'granite_smooth',.02)
        for dx in (-.40*fs,0,.40*fs): m.join(part(masu,.21,.075+(.0)),move(x+dx,yp,zt+.335))
        # curved tie beam from the porch post to the body
        t=np.linspace(0,1,17); y0_,y1_=yp+a/2,yc-r+.02; zz0,zz1=zt-.02+.10,max(zn+.12,zt+.05); P=np.c_[0*t+x,y0_+(y1_-y0_)*t,zz0+(zz1-zz0)*t+.04*np.sin(np.pi*t)]; bow(m,P,.17,.27*fs,red,b=.015)
    for y in (ys[0],ys[2],ys[3],yp): bar(m,(-XV+.47,y,zc(y)),(XV-.47,y,zc(y)),.19,.24,red); [bar(m,(s*(XV-.475),y,zc(y)-.008),(s*(XV-.45),y,zc(y)-.008),.206,.256,GILT,b=.003,tint=(.95,.82,.6)) for s in (-1,1)]
    bar(m,(-XV+.47,yr,low(yr,RT*1.02)-.62),(XV-.47,yr,low(yr,RT*1.02)-.62),.22,.26,red)
    # ---- side walls
    zb=zc(ys[1]); zb=min(zb,zc(ys[0])+.05)
    for s in (-1,1):
        M=place((0,0,.005),s*math.pi/2); d=-X; hb=lambda ya,yb_,z,h,w:bar(m,(min(s*ya,s*yb_),d,z),(max(s*ya,s*yb_),d,z),w,h,red,M=M)
        hb(yb+.22,yc-.22,zn,.20,.34+.08); hb(yb+.18,yc-.18,zf+.02,.16,.36); hb(yb,yc,zn-.86*fs,.10,.13); hb(yb,ys[2],zn-.13,.14,.14)
        zm=zc(yc)-.02; hb(ys[2],yc,zn+.20+(zm-zn-.20)*.46,.13,.13); hb(ys[2]+.1,yc-.1,zm-.02,.22,.17); z5=zn+.20+(zb-zn-.20)*.58; hb(yb,ys[2],z5,.17,.13); hb(yb+.45,ys[2]-.45,zb,.24,.20)
        q=Mesh(); ar=sorted((s*(yb),s*(yc))); cc=c if s>0 else np.c_[-c[::-1,0],c[::-1,1]]; g=Polygon(np.r_[cc,[[cc[-1,0],0],[cc[0,0],0]]]).buffer(0).difference(board_(cc,yr*s,-.2,RT-.13)).intersection(rect(ar[0],zf,ar[1],30)); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,WHITE,nrm=(0,0,1)) for t in tris(g)]; m.join(q,M@upright((0,d-.02,0)))
        # king post and the two braces under the ridge
        zt=float(low(yr,RT))-.62; kx=s*ys[1]; bar(m,(s*yr,d,zb+.22),(s*yr,d,zt),.24*fs+.04,.19,red,up=(0,1,0),mid=True,M=M)
        for e in (-1,1): p0,p1=(s*yr+e*(yb-yr)*.90,d,zb+.26),(s*yr+e*.10,d,zt-.05); bar(m,p0,p1,.14,.20*fs,red,mid=True,M=M)
        m.join(part(masu,.34*fs,.15),M@move(s*ys[1],d,zb-.15)); hijiki(m,.40*fs,zb-.16,.15,.16,red,M=M@move(s*ys[1],d,0))
        for y in ys: m.join(nc,M@move(s*y,d-.215,zn+.10))
        # two bays with windows, the front bay with a door
        for ya,yb_ in ((ys[0],ys[1]),(ys[1],ys[2])):
            mid_=s*(ya+yb_)/2; w=(ya-yb_)-2*r-.34; window(m,w,zn-.72*fs,zn-.13,M@move(mid_,d-.03,0)); 
            for e in (-1,1): bar(m,(mid_+e*(w/2+.06),d,zn-.80*fs),(mid_+e*(w/2+.06),d,zn-.03),.05,.13,red,up=(0,1,0),mid=True,M=M)
        mid_=s*(ys[2]+ys[3])/2; w=ys[2]-ys[3]-2*r-.28; h=zn-.10-(zf+.20); gilt_door(m,w,h,M@move(mid_,d-.03,zf+.20))
        for e in (-1,1): bar(m,(mid_+e*(w/2+.055),d-.01,zf+.15),(mid_+e*(w/2+.055),d-.01,zn),.11,.16,red,up=(0,1,0),mid=True,M=M)
        hb(ys[2],ys[3],zn-.11,.12,.18); hb(ys[2],ys[3],zf+.10,.11,.20)
    # ---- back wall and front wall
    for y,sg,z0t in ((yb,1,zc(yb)),(yc,-1,zc(yc))):
        M=place((0,0,0),math.pi if sg>0 else 0); d=-abs(y) if sg>0 else y; N=M@move(0,d,0); bar(m,(-X-.2,0,zn),(X+.2,0,zn),.42,.20,red,M=N); bar(m,(-X-.2,0,zf+.02),(X+.2,0,zf+.02),.36,.16,red,M=N); bar(m,(-X,0,zn+.20+(z0t-zn-.20)*.5),(X,0,zn+.20+(z0t-zn-.20)*.5),.13,.13,red,M=N)
        panel(m,-X,X,zn+.18,z0t,-.02,N)
        for x in xs: m.join(nc,N@move(x,-.215,zn+.10))
        if sg>0: panel(m,-X,X,zf+.1,zn+.02,-.02,N); bar(m,(-X,0,(zf+zn)/2+.1),(X,0,(zf+zn)/2+.1),.13,.14,red,M=N)
        else:
            for a,b in zip(xs[:-1],xs[1:]):
                w=b-a-2*r-.10; shutter(m,w,zn-zf-.30,N@move((a+b)/2,.02,zf+.20)) if C.get('shut') else gilt_door(m,w,zn-zf-.30,N@move((a+b)/2,.02,zf+.20)); bl=blind(w+.02,.72*fs,5 if w<2 else 6,band=.18); m.join(bl,N@move((a+b)/2,-.13,zn-.03))
    # white rounded base below the veranda
    if zf>1: 
        for M,H,o in ((place((0,0,0)),X,-yc),(place((0,0,0),math.pi/2),None,X),(place((0,0,0),math.pi),X,yb),(place((0,0,0),-math.pi/2),None,X)):
            h0,h1=(-X,X) if H else ((yc,yb) if M[1,0]>0 else (-yb,-yc)); z=np.linspace(0,1,9); ext=(.85 if C['name']=='main' else .42)*np.sqrt(1-np.minimum(z,.999)**2.2); zz=.08+(zf-.75)*z; G=np.stack([np.stack([np.array([a-e if a==h0 else a+e,-(o+e),q]) for a in (h0,h1)]) for e,q in zip(ext,zz)]); G=np.concatenate([G[:,:1]*(1-t)+G[:,1:]*t for t in np.linspace(0,1,9)[:,None,None]],1) if False else G; q=Mesh(); skin(q,G,WHITE,size=(1.4,1.)); m.join(q,M); panel(m,h0,h1,zf-.70,zf-.03,-(o+.03),M)
    return dict(low=low,zc=zc,X=X,nc=nc,c=c)
def board_(curve,x0,a,b,clip=None):
    """like board(), for a gable whose ridge stands at x0"""
    c=np.asarray(curve,float)-[x0,0]; g=board(c,a,b); g=affinity.translate(g,x0,0); return g if clip is None else g.intersection(clip)
def veranda(m,C,rail=True,steps=True):
    """floor on posts round the body, railing with crossing corners, gilt board ends; open in front of the middle bay"""
    X=C['xs'][-1]; yb,yc=C['ys'][0],C['ys'][-1]; zf=C['zf']; ex,ef,er=C['ve']; x1=X+ex; y0=yc-ef; y1=yb+er; w=.21; T=lambda:np.array((1.25,1.,.9))*np.array(tone())
    for a,b,y_0,y_1 in ((-x1,x1,y0,yc+.1),(-x1,x1,yb-.1,y1)):
        k=int(round((b-a)/w)); ww=(b-a)/k; [block(m,(a+i*ww+.0015,y_0,zf-.05),(a+(i+1)*ww-.0015,y_1,zf),'wood_floor',.004,tint=T()) for i in range(k)]
    for s in (-1,1):
        k=int(round((yb-yc-.2)/w)); ww=(yb-yc-.2)/k; [block(m,(min(s*(X-.1),s*x1),yc+.1+i*ww+.0015,zf-.05),(max(s*(X-.1),s*x1),yc+.1+(i+1)*ww-.0015,zf),'wood_floor',.004,tint=T()) for i in range(k)]
    en=Mesh(); block(en,(-.095,-.0095,zf-.048),(.095,.05,zf-.004),GILT,.003,tint=(.92,.80,.58))
    for M,L,o in ((I4,x1,y0),(place((0,0,0),math.pi),x1,-y1)): many(m,en,[M@move(x,o,0) for x in np.arange(-L+.105,L,.21)],tint=(1,1,1))
    for s in (-1,1): M=place((0,0,0),s*math.pi/2); many(m,en,[M@move(s*y,-x1,0) for y in np.arange(y0+.105,y1,.21)],tint=(1,1,1))
    o=.14
    for s in (-1,1): bar(m,(s*(x1-o),y0+o-.07,zf-.23),(s*(x1-o),y1-o+.07,zf-.23),.14,.18); [(sqpost(m,s*(x1-o),y,.10,zf-.22,.15,.012),block(m,(s*(x1-o)-.15,y-.15,-.04),(s*(x1-o)+.15,y+.15,.11),'granite_rough',.02)) for y in np.linspace(y0+o,y1-o,7)]
    for y in (y0+o,y1-o): bar(m,(-x1+o-.06,y,zf-.236),(x1-o+.06,y,zf-.236),.13,.18); [(sqpost(m,x,y,.10,zf-.22,.15,.012),block(m,(x-.15,y-.15,-.04),(x+.15,y+.15,.11),'granite_rough',.02)) for x in np.linspace(-x1+o,x1-o,8)[1:-1]]
    if not rail: return
    o=.10; hh=.44
    for s in (-1,1): L=(y1-y0)/2-o; railing(m,L,0,zf,np.linspace(-L,L,6)[1:-1],place((s*(x1-o),(y0+y1)/2,.004),s*math.pi/2),hh=hh)
    L=x1-o; railing(m,L,0,zf,np.linspace(-L,L,7),place((0,y1-o,0),math.pi),hh=hh)
    g=(C['xs'][3]+.05 if steps else None)
    if steps:
        for s in (-1,1): a0=g+.30; h=(L-a0)/2; cx=s*(L+a0)/2; railing(m,h,0,zf,np.linspace(-h,h,4),move(cx,y0+o,0),hh=hh)
        n=C.get('steps',7); yp=C['yp']; y9=yp+.25; run=(y0-y9)/(n-1)
        for i in range(n-1): z=zf-(i+1)*zf/n; y=y0-i*run; block(m,(-g+.12,y-run-.03,z-.08),(g-.12,y+.01,z),'wood_floor',.008,tint=(1.2,1.,.9),size=(.4,1.5)); block(m,(-g+.14,y-run+.02,z-zf/n),(g-.14,y-run+.05,z-.07),RED,.004)
        for s in (-1,1): sqpost(m,s*g,y9-.08,.05,.95,.18,.02); giboshi(m,(s*g,y9-.08,.95),.078); [bar(m,(s*g,y0+.02,zf+z_),(s*g,y9-.05,.30+z_),.075,.06) for z_ in (.06,.26)]; tube(m,[(s*g,y0+.06,zf+.42),(s*g,(y0+y9)/2,(zf+.42+.78)/2+.03),(s*g,y9-.02,.78)],.032,RED,16)
    else: railing(m,L,0,zf,np.linspace(-L,L,7),move(0,y0+o,0),hh=hh)
def gilt_lamp(on=0,H=.40,w=.155):
    """square gilt hanging lantern: curved roof with swept corners, white panes behind a fine gilt lattice, pierced apron and four feet. Origin in the middle of the panes"""
    m=Mesh(); z0,z1=-.125,.125; G=dict(tint=(.98,.92,.8))
    for a in range(4):
        Q=turn('z',90*a)@move(0,-w,0); q=Mesh(); q.quad('solid',[(-w+.012,.010,z0),(w-.012,.010,z0),(w-.012,.010,z1),(-w+.012,.010,z1)],'paper',**(dict(glow=.12,tint=(1,.66,.34)) if on else dict(tint=(1.1,1.08,1.02)))); m.join(q,Q)
        for z in (z0-.012,z1+.012): bar(m,(-w-.008,0,z),(w+.008,0,z),.022,.026,GILT,b=.003,mid=True,M=Q,**G)
        for x in np.linspace(-w,w,7)[1:-1]: bar(m,(x,0,z0),(x,0,z1),.005,.007,GILT,b=.001,up=(0,1,0),mid=True,M=Q,**G)
        for z in np.linspace(z0,z1,5)[1:-1]: bar(m,(-w,0,z),(w,0,z),.007,.005,GILT,b=.001,mid=True,M=Q,**G)
        bar(m,(-w,0,z0-.02),(-w,0,z1+.02),.024,.024,GILT,b=.004,up=(0,1,0),mid=True,M=Q,**G)
        x=np.linspace(-w-.01,w+.01,41); y=-.040-.018*np.abs(np.cos(x/w*np.pi*1.5)); ap=Polygon(np.r_[np.c_[x,y],[[w+.01,0],[-w-.01,0]]]).buffer(0).difference(unary_union([trefoil(k,-.022,.014) for k in (-.09,0,.09)])); plate(m,ap,.005,GILT,.001,1,Q@upright((0,-.004,z0-.024)),**G)
        C=turn('z',90*a+45); d=w*1.45; tube(m,[(0,-d,z0-.02),(0,-d-.018,z0-.060),(0,-d-.050,z0-.085)],[.010,.008,.011],GILT,10,M=C,**G)
    rw=w+.095; zr=z1+.022; n=15; u=np.linspace(-1,1,n); v=np.linspace(0,1,7)
    for a in range(4):
        tops=[]
        for dz,fl in ((0,False),(-.007,True)):
            P=np.zeros((7,n,3))
            for j,t in enumerate(v): hw=rw*(1-t)+.045*t; c=np.abs(u)**3; P[j]=np.c_[u*hw*(1+.06*c*(1-t)),np.full(n,-hw)*(1+.06*c*(1-t)),zr+dz+.115*t**1.5+.030*c*(1-t)**2]
            q=Mesh(); skin(q,P,GILT,flip=fl,**G); m.join(q,turn('z',90*a)); tops.append(P[0])
        q=Mesh(); skin(q,np.stack([tops[1],tops[0]]),GILT,**G); m.join(q,turn('z',90*a))
    lathe(m,[(.050,0),(.052,.012),(.030,.022),(.022,.035),(.034,.055),(.030,.075),(.010,.092),(0,.096)],GILT,at=(0,0,zr+.112),n=24,**G); q=Mesh(); q.quad('solid',[(-w,-w,z0-.02),(-w,w,z0-.02),(w,w,z0-.02),(w,-w,z0-.02)],GILT,tint=(.5,.45,.4)); m.join(q)
    tube(m,[(.016*np.cos(a),0,zr+.222+.016*np.sin(a)) for a in np.linspace(0,2*np.pi,15)],.0035,GILT,8); return m
def finish_hall(m,name,swap=None,**k): print('healed',coat(m,swap=swap)); check(m,name); save('halls/'+name,m,**k)
if __name__=='__main__':
    m=Mesh(); C=MAIN; F=C['F']; I=nagare(m,C); veranda(m,C); R_=C['ridge']
    ridge_box(m,-R_['x'],R_['x'],R_['z']-.02,lift=.12,w=R_['w'],h=R_['h'],bosses=R_['bosses'],r=.125,y=F.yr)
    for s in (-1,1): m.join(ridge_end(1.50,.46),place((s*(R_['x']+.10),F.yr,8.98),s*math.pi/2)@np.diag([1.18,1,1,1.]))
    # screens at the back corners of the veranda, posts that carry the gable overhang
    X=5.5; yb=C['ys'][0]; zf=C['zf']
    for s in (-1,1):
        N=place((s*(X+.16),yb,0),0 if s>0 else math.pi)@place((0,0,0),math.pi); w=1.15
        for x_ in (-.03,-w): bar(m,(x_,0,zf),(x_,0,zf+1.75),.12,.12,up=(0,1,0),mid=True,M=N)
        block(m,(-w,-.025,zf+.08),(-.03,.025,zf+1.62),RED,.005,M=N); bar(m,(-w-.16,0,zf+1.62),(.02,0,zf+1.62),.15,.13,M=N); bar(m,(-w-.20,0,zf+1.612),(-w-.14,0,zf+1.612),.165,.146,GILT,M=N)
        for f in (1,-1):
            for x0,sx in ((-.09,-1),(-w+.06,1)):
                for z,k in ((zf+1.60,1),(zf+.12,-1)): m.join(corner_gilt(.17),N@np.diag([1,f,1,1.])@move(x0,-.0255,z)@np.diag([sx,1,k,1.]))
        bar(m,(s*(X+1.2),yb-.03,zf+1.7),(s*(X+1.2),yb-.03,I['zc'](yb)),.11,.11,up=(0,1,0),mid=True)
    # hanging curtain strips between the porch posts, steps of the porch, floor stones
    for a,b in zip(C['xs'][:-1],C['xs'][1:]):
        n=5; w=(b-a-.34)/n
        for i in range(n):
            x_=np.linspace(-w/2+.008,w/2-.008,10); y=.014*np.sin(x_*20+i*2); cx=a+.17+(i+.5)*w
            for fl in (False,True): q=Mesh(); skin(q,np.stack([np.c_[x_,y*1.5+.004*fl,0*x_+2.75],np.c_[x_,y+.004*fl,0*x_+3.3],np.c_[x_,y*.2+.004*fl,0*x_+3.86]]),'cloth_white',flip=fl,tint=(.92,.90,.90)); m.join(q,move(cx,C['yp']+.02,0))
            bar(m,(cx+w/2,C['yp']+.01,2.75),(cx+w/2,C['yp']+.01,3.86),.05,.005,'cloth_purple',b=.001,up=(0,1,0),mid=True,tint=(.4,.5,.4))
        bar(m,(a,C['yp'],3.86),(b,C['yp'],3.86),.16,.22)
    block(m,(-6.6,-6.1,-.05),(6.6,-4.1,.03),'granite_pave',.01)
    # chains of the gilt lanterns (the lanterns are files of their own, see PLACES_MAIN)
    for x,y,z in PLACES_MAIN: tube(m,[(x,y,z+.26),(x,y,I['low'](y)+.02)],.005,GILT,6)
    # sakaki poles with silk strips on both sides of the porch
    R0=np.random.default_rng(8); lf=Mesh(); g=Polygon([(0,0),(.016,.025),(.018,.05),(.010,.078),(0,.092),(-.010,.078),(-.018,.05),(-.016,.025)]); plate(lf,g,.0015,'green',0,1,upright(),tint=(.55,.50,.35)); SK=Mesh(); tube(SK,[(0,0,0),(0,0,2.95)],.026,'wood_hinoki',12); Ms=[]
    for i in range(26):
        a,b=R0.uniform(0,2*np.pi),R0.uniform(15,75); L=R0.uniform(.18,.34); z0=2.72+R0.uniform(0,.28); d=A(np.cos(a)*np.sin(np.radians(b)),np.sin(a)*np.sin(np.radians(b)),np.cos(np.radians(b))); tube(SK,[(0,0,z0),tuple(A(0,0,z0)+d*L)],[.005,.002],'bark_shii',5)
        for k in range(9): p=A(0,0,z0)+d*L*(.25+.75*k/8); Ms.append(move(*p)@turn('z',R0.uniform(0,360))@turn('x',R0.uniform(20,100)))
    many(SK,lf,Ms); lathe(SK,[(.0,-.012),(.11,-.010),(.125,0),(.11,.010),(0,.012)],'rope',M=move(0,-.05,2.52)@turn('x',90),n=28,tint=(1.3,.7,.45)); lathe(SK,[(0,-.014),(.07,-.014),(.075,0),(0,.0)],GILT,M=move(0,-.064,2.52)@turn('x',90),n=24)
    for j,(c_,w_) in enumerate((('green',.10),('cloth_white',.085),('cloth_red',.07),('cloth_purple',.055))):
        z=np.linspace(.55+.12*j,2.45,20); x=.05*np.sin(z*1.7+j)+(j-1.5)*.035; y=-.045-.012*j-.02*np.sin(z*2.3+j*2); G=np.stack([np.c_[x-w_/2,y,z],np.c_[x+w_/2,y+.01*np.sin(z*5),z]],1); skin(SK,G,c_,tint=(1,1,1) if c_!='cloth_purple' else (.5,.8,1.)); skin(SK,G+[0,.002,0],c_,flip=True)
    block(SK,(-.16,-.16,0),(.16,.16,.10),'wood_dark',.01)
    for s in (-1,1): m.join(SK,move(s*6.35,-4.75,0))
    # high fence on a black sill; lower one beside the porch
    h=C['fence']; x2=X+2.30; y2=7.45; y3=-2.75
    for s in (-1,1):
        L=(y2-y3)/2; M=place((s*x2,(y2+y3)/2,0),s*math.pi/2); fence(m,L,M@move(0,0,.16),h=h-.16,pitch=.155,a=.075,big=.125,base=-.06,rails=(.16,.84),last=(s<0)); bar(m,(-L-.25,0,.02),(L+.25,0,.02),.16,.13,'sumi',M=M); [block(m,(x_-.10,-.16,-.03),(x_+.10,.16,.05),'sumi',.01,M=M) for x_ in np.linspace(-L,L,6)]
    M=place((0,y2,0),math.pi); fence(m,x2,M@move(0,0,.16),h=h-.16,pitch=.155,a=.075,big=.125,base=-.06,rails=(.16,.84)); bar(m,(-x2-.2,0,.02),(x2+.2,0,.02),.16,.13,'sumi',M=M)
    for s in (-1,1): L=(y3+7.05)/2; M=place((s*(x2-.25),(y3-7.05)/2,0),s*math.pi/2); fence(m,L,M@move(0,0,.10),h=1.25,pitch=.155,a=.07,big=.115,rails=(.18,.82)); bar(m,(-L,0,.0),(L,0,.0),.14,.11,'sumi',M=M)
    finish_hall(m,'main',size=[17.04,14.1],ridge=10.3)
    for on in (0,1): q=gilt_lamp(on); heal(q); check(q,'lamp'); save('halls/gilt_lamp_'+('off','on')[on],q)
