"""The inner worship hall (naihaiden, 1961) with the curved porch (karahafu) of 1694. Origin: middle of the main roof at the level of the upper terrace. inner.py [q]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *; from fittings import ridge_end
from scipy.interpolate import PchipInterpolator as Pc
Q=float(sys.argv[1]) if len(sys.argv)>1 else 1.
m=Mesh(); CG='copper_green'
YE=6.5; XV=10.55; YC=4.72; XC=[-8.18,-3.77,3.77,8.18]      # half depth and half length of the main roof, posts
YB=-10.72; YH=-10.42; YP=-8.93; XP=3.58; PW=.42           # front edge of the porch, its curved board, its posts
# ---- main roof: two slopes, a little lift at the ends, rounded down at the verges
f=Pc([0,1,2,3,4,5,5.8,6.5],[4.76,4.99,5.33,5.82,6.45,7.23,7.95,8.66]); tt=np.linspace(0,6.5,400); LL=np.r_[0,np.cumsum(np.hypot(np.diff(tt),np.diff(f(tt))))]; LT=LL[-1]; T_=lambda v:np.interp(v,LL,tt)
def H(t,x): c=XV-np.abs(x); return f(t)+.30*np.maximum(0,1-c/4.2)**2.6*np.maximum(0,1-np.asarray(t)/4.)**1.5-.46*np.clip((1.3-c)/1.3,0,1)**2.2*sd(np.asarray(t)/1.8)
def front(u,v): t=T_(v)+np.minimum(v,0); return np.stack([u,-YE+t,H(np.maximum(t,0),u)+np.minimum(t,0)*.2],-1)
def back(u,v): p=front(-u,v); return np.stack([p[...,0],-p[...,1],p[...,2]],-1)
copper(m,front,-XV,XV,0,LT-.02,seed=1,du=.6,fine=XV-1.5); copper(m,back,-XV,XV,0,LT-.02,seed=2,du=1.2,fine=XV-1.5)
x=dense(-XV,XV,.3); TH=.42
for s in (-1,1): thick_edge(m,line3(x,H(0*x,x)-.004,s*YE),(0,0,-1),(0,s,0),TH,n=6,seed=s+1,inner=.30)
yv=np.linspace(-YE,YE,81)
def verge(y): t=YE-np.abs(y); return H(t,np.full(np.shape(y),XV))
vz=verge(yv); vd=unit(np.gradient(np.c_[yv,vz],axis=0)); vn=np.c_[vd[:,1],-vd[:,0]]; k=sd((np.abs(yv)-.0)/.5)[:,None]; vn=unit(vn*k+np.array([[0,-1]])*(1-k)); ke=sd((YE-np.abs(yv))/.6)[:,None]; vn=unit(vn*ke+np.array([[0,-1]])*(1-ke)); lim=np.ones(len(yv))*TH
for s in (-1,1): thick_edge(m,np.c_[np.full(len(yv),s*XV),yv,vz-.004],np.c_[0*yv,vn],(s,0,0),lim,n=6,seed=3+s,inner=.45)
# barge boards: white over red, gilt fittings, hanging carvings
vc=np.c_[yv,vz]
for s in (-1,1):
    M=place((0,0,0),s*math.pi/2); c=vc if s>0 else np.c_[-yv[::-1],vz[::-1]]; ok=rect(-YE+.25,0,YE-.25,20); d0=-(XV-.42)
    plate(m,board(c,TH-.03,TH+.15,ok),.05,WHITE,.004,1,M@upright((0,d0+.01,0))); plate(m,board(c,TH+.14,TH+.42,ok),.08,OLD,.006,2,M@upright((0,d0+.03,0)))
    AG=Along(c); m.join(apex_plate(c,TH-.02,TH+.42,1.05,M,d0-.052,r=.14,res=.010)); za=float(vz.max())-(TH+.42)*2.15; m.join(gegyo(.95,OLD,neck=.45),M@move(0,d0+.045,za))
    for sg in (-1,1):
        AG.put(m,foliage_plate(.86,.38,res=.010),AG.find(sg*3.1,TH+.2),TH+.20,M,d0-.055); x_,z_,_=AG.at(AG.find(sg*3.1,TH+.42),TH+.42); m.join(gegyo(.72,OLD,neck=.10),M@move(x_,d0+.04,z_-.05))
        AG.put(m,mouth_plate(.80,.40,1 if sg<0 else 0,1 if sg>0 else 0,crest=False,res=.010),sg*(YE-.68),TH+.20,M,d0-.055)
# gable wall (white with red beams) and the rafters under the verge
for s in (-1,1):
    M=place((0,0,0),s*math.pi/2); c=vc if s>0 else np.c_[-yv[::-1],vz[::-1]]; g=Polygon(np.r_[c,[[YE,0],[-YE,0]]]).buffer(0).difference(board(c,-.2,TH+.22)).intersection(rect(-YC-.1,3.6,YC+.1,20)); xw=8.18
    q=Mesh(); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,WHITE,nrm=(0,0,1)) for t in tris(g)]; m.join(q,M@upright((0,-xw-.05,0)))
    for z,h,w in ((4.02,.28,.30),(5.30,.26,.26),(6.55,.24,.22)): b=g.intersection(rect(-9,z,9,z+h)).bounds; bar(m,(b[0]-(.6 if z<5 else .1),-xw,z),(b[2]+(.6 if z<5 else .1),-xw,z),w,h,M=M)
    for a,z0,z1 in ((0,4.3,8.0),(-2.4,4.3,5.3),(2.4,4.3,5.3),(-1.25,5.5,6.6),(1.25,5.5,6.6)): bar(m,(a,-xw,z0),(a,-xw,z1),.24,.24,up=(0,1,0),mid=True,M=M)
    for i in range(8): xr=xw+.22+i*.235; r=board(c,TH+.20,TH+.32,rect(-YE+.45,0,YE-.45,20)); plate(m,r,.09,OLD,.004,1,M@upright((0,-xr+.045,0)),tint=tone())
    r=board(c,TH+.17,TH+.20,rect(-YE+.4,0,YE-.4,20)); plate(m,r,XV-.45-xw,WHITE,0,1,M@upright((0,-xw,0)),tint=(.93,.92,.91))
# ridge
ridge_box(m,-XV+1.0,XV-1.0,8.62,lift=.10,w=.40,h=(.10,.24,.14),mat=CG,tint=(.52,.60,.52),bosses=(-7.5,-4.5,-1.5,1.5,4.5,7.5),r=.11)
for s in (-1,1): m.join(ridge_end(1.02,.38,mat=CG,tint=(.60,.72,.64)),place((s*(XV-.92),0,8.12),s*math.pi/2)@np.diag([1.1,1,1,1.]))
# ---- eaves of the main roof: two rows of rafters
ZK=4.16; rs=lambda x:.26*np.maximum(0,1-(XV-abs(x))/4.2)**2.6; xr=(np.arange(-44,44)+.5)*.235
for M in (I4,place((0,0,0),math.pi)):
    eave_row(m,xr,-YC+.1,ZK+.03,-YC-.98,ZK-.27,.085,.11,M,rise=rs); eave_row(m,xr,-YC-.62,ZK-.045,-YE+.36,ZK-.17,.075,.095,M,rise=rs)
    X_=dense(-XV+.47,XV-.47,.3)
    for y0,z0,y1,z1,hh in ((-YC+.1,ZK+.03,-YC-.95,ZK-.265,.108),(-YC-.75,ZK-.03,-YE+.33,ZK-.17,.093)):
        q=Mesh(); skin(q,np.stack([np.c_[X_,0*X_+y,z+hh+rs(X_)*fr] for y,z,fr in ((y0,z0,0),(y1,z1,1))]),WHITE,tint=(.93,.92,.91)); m.join(q,M)
    bow(m,np.c_[X_,0*X_-YC-.92,ZK-.26+.11+rs(X_)],.09,.10,M=M); bow(m,np.c_[X_,0*X_-YE+.35,ZK-.17+.09+rs(X_)],.09,.14,M=M)
    bar(m,(-XV+.38,-YC,ZK-.20),(XV-.38,-YC,ZK-.20),.24,.22,M=M)
    for s in (-1,1): bar(m,(s*(XV-.39),-YC,ZK-.208),(s*(XV-.365),-YC,ZK-.208),.257,.236,GILT,b=.003,M=M)
# ---- the porch: curve of the upper edge of the black rim
K=Pc(*zip(*[(0,7.10),(.5,7.08),(1.,7.03),(1.55,6.92),(2.1,6.75),(2.6,6.52),(3.05,6.22),(3.48,5.86),(3.95,5.50),(4.45,5.24),(4.9,5.10),(5.45,5.03),(6.05,5.05)])); XK=6.05
xk=np.linspace(0,XK,800); AL=np.r_[0,np.cumsum(np.hypot(np.diff(xk),np.diff(K(xk))))]; AT=AL[-1]
def porch(sg):
    def S(u,v): x=np.interp(AT-v,AL,xk)-np.minimum(v,0); return np.stack([sg*x,(-1 if sg<0 else 1)*0+u*sg if False else (u if sg>0 else -u),K(np.minimum(x,XK))],-1)
    return S
# the porch skin ends where it meets the main slope
tk=lambda z:np.interp(z,f(tt),tt); back_y=lambda v:-YE+tk(K(np.interp(AT-v,AL,xk)))+.03
copper(m,porch(1),YB,lambda v:float(back_y(v)),0,AT,seed=3,h=.33,du=.5); copper(m,porch(-1),lambda v:-float(back_y(v)),-YB,0,AT,seed=4,h=.33,du=.5)
xe=np.r_[-np.linspace(0,XK,70)[::-1],np.linspace(0,XK,70)[1:]]; Ke=K(np.abs(xe)); dk=unit(np.gradient(np.c_[xe,Ke],axis=0)); nk=np.c_[dk[:,1],-dk[:,0]]; ke=sd((XK-np.abs(xe))/.8)[:,None]; nk=unit(nk*ke+np.array([[0,-1.]])*(1-ke)); TP=.46
thick_edge(m,np.c_[xe,0*xe+YB,Ke-.004],np.c_[nk[:,0],0*xe,nk[:,1]],(0,-1,0),TP,inset=.10,n=6,inner=.24,seed=5)
for s in (-1,1): yy=np.linspace(YB,-YE-.1,20); thick_edge(m,np.c_[0*yy+s*XK,yy,0*yy+K(XK)-.004],(0,0,-1),(s,0,0),TP,inset=.10,n=6,inner=.24,seed=6)
ck=np.c_[xe,Ke]; M=I4
W_=Pc(*zip(*[(0,6.24),(.6,6.225),(1.2,6.17),(1.9,6.03),(2.45,5.80),(2.95,5.50),(3.4,5.18),(3.75,4.96),(4.28,4.71),(4.93,4.55),(5.5,4.46),(6.05,4.43)]))      # upper edge of the white band
Kw=W_(np.abs(xe)); rim_=Polygon(np.r_[np.c_[xe,Ke]+nk*(TP-.06),np.c_[xe,Kw-.03][::-1]]).buffer(0); plate(m,rim_,.06,'sumi_old',.004,1,upright((0,YH+.04,0)),tint=(.42,.38,.38))
ck=np.c_[xe,Kw]; dk=unit(np.gradient(ck,axis=0)); TP=.02; Ke=Kw
okp=rect(-5.95,0,5.95,20); wb=board(ck,TP-.02,TP+.17,okp); plate(m,wb,.05,WHITE,.004,1,upright((0,YH+.01,0)))
rb=board(ck,TP+.15,TP+.40,okp); plate(m,rb,.09,RED,.007,2,upright((0,YH+.05,0))); plate(m,board(ck,TP+.395,TP+.425,okp),.07,'sumi',.004,1,upright((0,YH+.05,0)))
def curve_at(t,off): i=np.argmin(np.abs(xe-t)); d=dk[i]; return np.array([xe[i],Ke[i]])+np.array([d[1],-d[0]])*off,math.degrees(math.atan2(d[1],d[0]))
# curved rafters, white boards over them, gilt bands at the joints
yr=np.arange(YH+.18,-YE+.9,.235)
wbz=board(ck,TP+.20,TP+.215,rect(-5.98,0,5.98,20)); plate(m,wbz,-YE+1.0-YH-.05,WHITE,0,1,upright((0,-YE+.95,0)),tint=(.95,.94,.93)); rg=board(ck,TP+.212,TP+.325,rect(-5.96,0,5.96,20)); rp=part(plate,rg,.085,RED,.004,1,upright((0,.0425,0))); many(m,rp,[move(0,y,0) for y in yr])
gb=Mesh()
for s in (-1,1):
    for t,l in ((2.15,.24),(4.75,.24),(5.90,.16)): p,an=curve_at(s*t,TP+.27); block(gb,(-l/2,-.051,-.066),(l/2,.051,.062),GILT,.003,M=move(p[0],0,p[1])@turn('y',-an))
many(m,gb,[move(0,y,0) for y in yr],tint=(1,1,1))
for s in (-1,1): bar(m,(s*5.985,YH+.06,4.235),(s*5.985,-YE+.2,4.235),.09,.335)      # fascia along the side eaves of the porch
# gilt fittings on the curved board and the red carvings under them
def bent(w,h,t,off,seed=1,crest=True,res=.007,ends='both',mat=GILT,g=None,S=None,rim=.006,bh=.9):
    """a gilt plate that follows the curved board: drawn flat (x along the curve, y up), then bent"""
    q=Mesh(); g=g or lobed(w,h,ends=ends); n=max(1,int(round(w*.5/h))); r=h*.30 if crest else 0
    if S is None:
        S=[]
        for s in (-1,1): S+=vine(s*(r+h*.06),s*(w/2-h*.40),0,h*.22,n,h*.045,0 if s>0 else np.pi,seed)
    gilt(q,g,S,res=res,mat=mat,rim=rim,h=bh)
    if crest: q.join(flower(r,12,GILT,r*.26),move(0,-.008,0))
    L=np.r_[0,np.cumsum(np.hypot(np.diff(xe),np.diff(Ke)))]; l0=np.interp(t,xe,L)
    for B in q.b.values():
        for P,N in zip(B['pos'],B['nrm']):
            l=l0+P[:,0]; x=np.interp(l,L,xe); z=np.interp(l,L,Ke); dx=np.interp(l,L,dk[:,0]); dz=np.interp(l,L,dk[:,1]); o=off-P[:,2]; n0,n2=N[:,0].copy(),N[:,2].copy(); P[:,0]=x+dz*o; P[:,2]=z-dx*o; N[:,0]=n0*dx-n2*dz; N[:,2]=n0*dz+n2*dx
    m.join(q,move(0,YH-.045,0))
AG=Along(ck); AG.put(m,mouth_plate(1.56,.385,res=.008),0,TP+.20,y=YH-.048)
for s in (-1,1): AG.put(m,foliage_plate(1.12,.42,res=.0078),s*3.30,TP+.20,y=YH-.048); AG.put(m,mouth_plate(1.02,.385,1 if s<0 else 0,1 if s>0 else 0,crest=False,seed=2,res=.008),s*5.44,TP+.20,y=YH-.048)
for t,w,h,sk in ((0,1.45,.42,0),(-3.30,1.35,.46,.5),(3.30,1.35,.46,-.5)):
    g=pendant_board(w,h,sk); q=Mesh(); plate(q,g,.075,'wood_hinoki',.005,1,upright((0,.055,0)),tint=(1.0,.72,.28)); plate(q,g.buffer(-.0015),.012,RED,.004,1,upright((0,-.0165,0)),back=False); AG.put(m,q,t,TP+.395,y=YH+.01)
# ornament on top of the porch: stepped box, house-shaped face with a gilt flower, three tubes, clouds on both sides; a low ridge runs back from it
GR=dict(tint=(.60,.72,.64)); yo=YB+.36
bow(m,[(0,YB+.02,7.06),(0,-3.2,7.06)],.34,.20,CG,b=.03,**GR); bow(m,[(0,YB+.02,7.24),(0,-3.2,7.24)],.44,.07,CG,b=.02,**GR)
for w_,h0,h1,d_ in ((1.02,-.06,.13,.50),(.96,.13,.17,.46),(.90,.17,.27,.42)):
    xb=np.linspace(-w_,w_,41); zt=7.10+h1-.10*(np.abs(xb)/1.)**2*1.6; zb=7.10+h0-.12*(np.abs(xb)/1.)**2*1.9; plate(m,Polygon(np.r_[np.c_[xb,zb],np.c_[xb,zt][::-1]]),d_,CG,.010,1,upright((0,yo+d_/2,0)),**GR)
fc=Polygon([(-.40,7.34),(.40,7.34),(.40,7.58),(0,7.86),(-.40,7.58)]); plate(m,fc,.38,CG,.012,2,upright((0,yo+.19,0)),**GR); plate(m,fc.difference(fc.buffer(-.045)),.03,CG,.008,1,upright((0,yo-.185,0)),back=False,tint=(.62,.70,.69)); m.join(flower(.145,12),move(0,yo-.20,7.55))
for s in (-1,1): bar(m,(s*.50,yo,7.545),(s*-.01,yo,7.90),.46,.05,CG,b=.01,up=(0,0,1),**GR); bar(m,(s*.46,yo,7.60),(s*-.01,yo,7.93),.34,.05,CG,b=.01,**GR)
for x_,z_ in ((0,8.03),(-.38,7.72),(.38,7.72)): tube(m,[(x_,yo+.30,z_+.03),(x_,yo-.30,z_)],.078,CG,22,**GR); lathe(m,[(.081,0),(.081,.045),(.074,.056),(.058,.056),(.052,.046),(.020,.054),(0,.060)],GILT,M=frame((x_,yo-.27,z_),(1,0,0),(0,0,1),(0,-1,0)),n=28)
def puff(r,seed):
    """cloud of copper: a knot of curls"""
    q=Mesh(); R=np.random.default_rng(seed); o=unary_union([Point(r*.62*np.cos(a),r*.50*np.sin(a)).buffer(r*.46,10) for a in np.linspace(0,2*np.pi,7)[:-1]]+[Point(0,0).buffer(r*.6)]); plate(q,o,r*.95,CG,r*.20,3,upright((0,r*.47,0)),**GR)
    for a in np.linspace(0,2*np.pi,7)[:-1]:
        t=np.linspace(0,1,26); rr=r*.34*(1-.8*t); an=a+t*8.5; P=np.c_[r*.62*np.cos(a)+rr*np.cos(an),0*t-r*.475,r*.50*np.sin(a)+rr*np.sin(an)]; tube(q,P,np.linspace(r*.085,r*.05,26),CG,7,tint=(.66,.74,.72)); P[:,1]*=-1; tube(q,P,np.linspace(r*.085,r*.05,26),CG,7,tint=(.66,.74,.72))
    return q
for s in (-1,1):
    for i,(x_,z_,r_) in enumerate(((.56,7.49,.155),(.78,7.36,.135),(.98,7.20,.145))): m.join(puff(r_,i),move(s*x_,yo-.02*i,z_)@turn('y',s*25*i))
# gutters
for s in (-1,1): gutter(m,2.35,0,0,place((s*6.20,-8.30,4.55),s*math.pi/2),r=.065,stays=.8,drop=.06)
for s in (-1,1): gutter(m,1.95,0,0,move(s*8.20,-YE-.11,4.36),r=.065,stays=1.,drop=.05)
# sloping ceiling between the porch posts and the eaves of the hall
xs_=(np.arange(-15,15)+.5)*.235; eave_row(m,xs_,YP+.16,4.56,-5.95,4.155,.085,.10,g=.05); q=Mesh(); skin(q,np.stack([np.c_[np.array([-3.6,3.6]),[YP+.14]*2,[4.662]*2],np.c_[np.array([-3.6,3.6]),[-5.93]*2,[4.255]*2]])[::-1],WHITE,tint=(.93,.92,.91)); m.join(q)
# ---- posts of the porch, beams
for s in (-1,1):
    sqpost(m,s*XP,YP,.05,3.78,PW,.035); block(m,(s*XP-.36,YP-.36,-.05),(s*XP+.36,YP+.36,.05),'granite_smooth',.02)
    for a in range(4):      # black shoes with a domed upper edge
        w=PW+.016; g=unary_union([rect(-w/2,0,w/2,.52),Point(0,.56).buffer(w*.24,14),Point(-w*.33,.52).buffer(w*.15,10),Point(w*.33,.52).buffer(w*.15,10),rect(-.035,.5,.035,.70),Point(0,.705).buffer(.05,10)]).intersection(rect(-w/2,0,w/2,1)).buffer(.005).buffer(-.005); plate(m,g,.012,'sumi',.004,1,place((s*XP,YP,.05),a*math.pi/2)@upright((0,-PW/2+.003,0)),back=False)
        nr=nails(.012,'sumi'); many(m,nr,[place((s*XP,YP,.05),a*math.pi/2)@upright((x_,-PW/2-.009,z_)) for x_ in (-.14,0,.14) for z_ in (.08,.22,.36)])
mm=lambda a,b,z,h,lift:np.c_[np.linspace(a,b,31),np.full(31,YP),z+lift*(1-np.linspace(-1,1,31)**2)]
def rainbow(y,z,h,w,lift,x1=XP,green=True,Mx=I4):
    P=mm(-x1,x1,z,h,lift); P[:,1]=y; bow(m,P,w,h,b=.022,M=Mx); e=x1-1.15
    for d,mat,ww,hh in ((-.034,GREEN,w+.017,.085),(-.054,'sumi_old',w*.92,.020)):
        xx=np.linspace(-e,e,31); k=np.sqrt(np.clip(1-((np.abs(xx)-e+.10)/.10).clip(0,1)**2,.02,1)); P2=np.c_[xx,np.full(31,y),np.interp(xx,P[:,0],P[:,2])+d]; bow(m,P2,ww,hh,mat,b=.010,M=Mx,scale=np.c_[np.ones(31),k]) if green else None
    L=1.12; S=beam_scroll(L,h*.95,w=.0155); zl=lambda q:np.interp(q,P[:,0],P[:,2])+h*.56
    for sf in (0,1):
        for s in (-1,1): T=[(np.c_[s*(-x1+PW/2+.10+p[:,0]),zl(-x1+PW/2+.10+p[:,0])+p[:,1]],r) for p,r in S]; scroll_line(m,T,Mx@move(0,y,0)@turn('z',180*sf)@move(0,-w/2+.002,0),t=.0115)
rainbow(YP,3.50,.33,.27,.05); rainbow(YP,4.36,.45,.30,.09)
# white field behind the carvings
g=Polygon(np.r_[ck,[[XK,3.5],[-XK,3.5]]]).buffer(0).difference(board(ck,-.3,TP+.33)).intersection(rect(-XP,4.82,XP,9)); q=Mesh(); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,WHITE,nrm=(0,0,1)) for t in tris(g)]; m.join(q,upright((0,YP+.02,0)))
q=Mesh(); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,WHITE,nrm=(0,0,1)) for t in tris(g)]; m.join(q,place((0,YP+.06,0),math.pi)@upright())
# middle strut (fluted), ridge purlin and side purlins that run forward to the curved board
lathe(m,[(.15,4.86),(.19,4.95),(.20,5.2),(.17,5.42),(.16,5.45)],RED,at=(0,YP-.02,0),n=40)
for i in range(18): a=2*np.pi*(i+.5)/18; tube(m,[(.155*np.cos(a),YP-.02+.155*np.sin(a),4.87),(.197*np.cos(a),YP-.02+.197*np.sin(a),4.97),(.205*np.cos(a),YP-.02+.205*np.sin(a),5.2),(.17*np.cos(a),YP-.02+.17*np.sin(a),5.43)],.024,RED,8,ends=False)
m.join(part(masu,.40,.16),move(0,YP-.02,5.43)); hijiki(m,.50,5.55,.18,.15,M=move(0,YP,0))
bar(m,(0,YH+.06,5.62),(0,-YE+.9,5.62),.24,.24); 
for s in (-1,1): bar(m,(s*XP,YH+.06,4.62),(s*XP,-YE+.9,4.62),.24,.30)
def nose(L=.72,h=.40):
    """carved end of a beam (kibana): cloud-shaped outline, along +x from 0"""
    return unary_union([Polygon([(0,0),(L*.55,.03),(L*.62,h*.42),(L*.95,h*.50),(L,h*.80),(L*.70,h),(0,h)]),Point(L*.72,h*.74).buffer(h*.27,14),Point(L*.90,h*.66).buffer(h*.18,12),Point(L*.48,h*.22).buffer(h*.22,12)]).buffer(-.012).buffer(.024).buffer(-.012)
ng=nose(); nS=[moved([curl((.62,.26),150,1,.62,1.2,15,.011,.8,36)],0,0),moved([curl((.40,.10),170,-1,.36,3,24,.009,.8,28)],0,0)]
kS=[s_ for l in nS for s_ in l]
for s in (-1,1):
    Mx=move(s*(XP+PW/2-.02),YP,3.46) if s>0 else move(s*(XP+PW/2-.02),YP,3.46)@place((0,0,0),math.pi)
    plate(m,ng,.19,RED,.02,2,Mx@upright((0,.095,0))); scroll_line(m,kS,Mx@move(0,-.094,0)); scroll_line(m,moved(kS,mirror=True),Mx@place((0,0,0),math.pi)@move(0,-.094,0))
    # bracket set over the post: block, arms to the front and to both sides, ochre end faces
    m.join(part(masu,.50,.24),move(s*XP,YP,3.78)); hijiki(m,.62,3.94,.20,.19,M=move(s*XP,YP,0),ends=(1,1)); tesaki(m,-.60,.62,3.94,.20,.19,M=move(s*XP,YP,0)); tesaki(m,-.80,.90,4.22,.20,.20,M=move(s*XP,YP,0)); 
    for dx,dy in ((-.48,0),(.48,0),(0,-.48),(0,.48),(0,0)): m.join(part(masu,.25,.13),move(s*XP+dx,YP+dy,4.10))
    for dy in (-.74,0,.6): m.join(part(masu,.26,.22),move(s*XP,YP+dy,4.41))
    plate(m,affinity.scale(ng,.9,.8,origin=(0,0)),.17,RED,.02,2,move(s*XP,YP-.25,4.28)@place((0,0,0),-math.pi/2)@upright((0,.085,0)))
# frog-leg struts (kaerumata) between the two beams with a cloud on both shoulders
def kaeru(w=.95,h=.46):
    o=Polygon([(-w/2,0),(-w*.46,h*.13),(-w*.36,h*.20),(-w*.27,h*.55),(-w*.20,h*.80),(-w*.13,h),(w*.13,h),(w*.20,h*.80),(w*.27,h*.55),(w*.36,h*.20),(w*.46,h*.13),(w/2,0),(w*.33,0),(w*.24,h*.10),(w*.18,h*.46),(w*.09,h*.66),(-w*.09,h*.66),(-w*.18,h*.46),(-w*.24,h*.10),(-w*.33,0)]); return o.buffer(-.01).buffer(.02).buffer(-.01)
def cloud(w=.34,h=.11,s=1):
    S=[curl((0,0),8 if s>0 else 172,s,w*1.15,.5/w,11/w,h*.16,.8,30),curl((s*w*.34,h*.02),20 if s>0 else 160,-s,w*.70,1/w,16/w,h*.14,.8,24),curl((s*w*.10,-h*.10),-20 if s>0 else 200,s,w*.55,2/w,16/w,h*.13,.8,22)]; return S
def cloud_bank(w=.42,h=.15,s=1,up=1,seed=0):
    """carved bank of cloud: long tongue that runs out to the side s with curls on it; white rims, blue and green hollows"""
    q=Mesh(); R=np.random.default_rng(seed); o=unary_union([Polygon([(0,0),(0,h*.55),(s*w*.35,h*.78),(s*w*.72,h*.62),(s*w,h*.92*up),(s*w*.94,h*.35),(s*w*.70,0)]),Point(s*w*.22,h*.62).buffer(h*.34,10),Point(s*w*.52,h*.60).buffer(h*.30,10),Point(s*w*.76,h*.40).buffer(h*.26,10)]).buffer(-.006).buffer(.012); plate(q,o,.060,'cloth_white',.012,2,upright((0,.02,0)),tint=(1.18,1.2,1.22))
    for i,(x,z,r) in enumerate(((.20,.52,.27),(.50,.48,.24),(.76,.38,.19))):
        t=np.linspace(0,1,34); an=np.radians(200*s+(-430*s)*t)+(.0 if s>0 else np.pi); rr=h*r*(1-.80*t); c=(s*w*x,h*z); P=np.c_[c[0]+rr*np.cos(an),c[1]+rr*np.sin(an)]; col=(.10,.22,.62) if i%2==0 else (.10,.50,.36); plate(q,shape([(P,np.linspace(h*.050,h*.030,34))]),.012,'cloth_white',.004,1,upright((0,-.0385,0)),back=False,tint=col)
    for k,(x0,x1,z0,z1,col) in enumerate(((.10,.60,.10,.13,(.10,.50,.36)),(.62,.94,.22,.70,(.10,.22,.62)))): P=np.c_[np.linspace(s*w*x0,s*w*x1,16),h*(z0+(z1-z0)*np.linspace(0,1,16)**1.6)]; plate(q,shape([(P,h*.055*np.sin(np.linspace(.25,2.9,16)))]),.010,'cloth_white',.003,1,upright((0,-.0385,0)),back=False,tint=col)
    return q
def fox(w=.30):
    """small white fox running through clouds, in relief"""
    el=lambda x,y,a,b,r=0:affinity.rotate(affinity.scale(Point(x,y).buffer(1,16),a,b),r); u=[el(0,.06,.085,.036,6),el(.090,.085,.034,.027,10),Polygon([(.10,.075),(.155,.066),(.11,.10)]),Polygon([(.072,.10),(.070,.142),(.092,.108)]),Polygon([(.092,.105),(.096,.145),(.112,.100)]),el(-.115,.095,.055,.020,-35),el(.055,.022,.040,.012,-40),el(.080,.040,.040,.011,-15),el(-.06,.020,.042,.013,35),el(-.085,.035,.035,.011,20)]; return unary_union(u)
for x in (-1.28,1.28):
    Mx=move(x,YP,3.855); k_=kaeru(.98,.42); plate(m,k_,.14,RED,.012,2,Mx@upright((0,.07,0))); scroll_line(m,[(np.array([(-.20,.16),(-.15,.30),(-.09,.375),(.09,.375),(.15,.30),(.20,.16)]),np.full(6,.006))],Mx@move(0,-.069,0)); m.join(part(masu,.34,.12),Mx@move(0,0,.40)); block(m,(-.15,-.05,.03),(.15,.03,.30),'sumi',.01,M=Mx,tint=(1.5,2.,1.8))
    fx=affinity.scale(fox(),1.45,1.5,origin=(0,0)); relief(m,fx,lambda p:.030*np.sqrt(np.clip(shapely.distance(shapely.points(p),fx.boundary)/.03,0,1)),'cloth_white',Mx@move(-.01,-.045,.045),res=.006,rim=.006,tint=(1.2,1.2,1.2))
    for s in (-1,1): m.join(cloud_bank(.44,.17,s,1,1),Mx@move(s*.36,0,.0)); m.join(cloud_bank(.42,.10,s,1.25,2),Mx@move(s*.15,-.05,.405)); plate(m,rect(0,0,.40,.09) if s>0 else rect(-.40,0,0,.09),.12,OLD,.02,2,Mx@move(s*.14,.10,.41)@upright())
# ---- paulownia leaves, flowers and a phoenix on both sides of the strut
def kiri_leaf(w=.20,seed=0):
    """three-lobed leaf with veins, towards -y"""
    R=np.random.default_rng(seed); o=unary_union([Polygon([(0,-.06),(.22,-.02),(.40,.10),(.50,.34),(.30,.36),(.24,.58),(.10,.72),(0,1.),(-.10,.72),(-.24,.58),(-.30,.36),(-.50,.34),(-.40,.10),(-.22,-.02)])]).buffer(-.03).buffer(.05); o=affinity.scale(o,w,w*.9,origin=(0,0)); V=[(np.array([(0,-.03),(0,.85)])*w,np.array([.022,.008])*w)]+[(np.array([(0,.10),(.20*s,.24),(.40*s,.30)])*w,np.array([.018,.013,.006])*w) for s in (-1,1)]+[(np.array([(0,.35),(.16*s,.52)])*w,np.array([.014,.006])*w) for s in (-1,1)]
    V=[(np.stack([np.interp(np.linspace(0,1,12),np.linspace(0,1,len(p)),p[:,i]) for i in (0,1)],-1),np.interp(np.linspace(0,1,12),np.linspace(0,1,len(p)),r)) for p,r in V]; b=Bump(V,1.1)
    def hf(p): d=shapely.distance(shapely.points(p),o.boundary); return .16*w*np.sin(np.clip(d/(.22*w),0,1)*np.pi/2)+b(p)*.8-.05*w*np.cos(p[:,0]/w*7)
    q=Mesh(); relief(q,o,hf,'green',res=w*.062,rim=.012,tint=(1.25+.5*R.random(),1.15+.25*R.random(),1.15)); v=unary_union([shape([(p,r*.42)]) for p,r in V]).intersection(o.buffer(-.006)); z_=lambda p:hf(p)+.012+.0035; relief(q,v,lambda p:hf(p)+.0165,'cloth_white',res=.012,rim=.004,tint=(.50,.80,.66)); return q
def kiri_bloom(h=.16):
    """cluster of small violet and white flowers with a yellow eye, towards -y"""
    q=Mesh(); R=np.random.default_rng(4); P=[(0,.02),(.045,.03),(-.045,.035),(.022,.065),(-.024,.07),(.05,.085),(0,.105),(-.045,.095),(.022,.135),(-.018,.14),(0,.172)]
    for i,(x_,z_) in enumerate(P):
        k=.027*(1.1-.35*z_/.17); c=(1.05,1.05,1.12) if i%3==0 else (.50,.46,.95) if i%3==1 else (.30,.26,.72); M_=move(x_,-.030-.018*np.cos(x_*20)*np.cos((z_-.08)*12),z_)@turn('x',-20+R.normal(0,8))@turn('y',R.random()*70)
        for j in range(5): a_=2*np.pi*j/5; e=np.array([0,.35,.75,1.]); w_=np.array([.05,.36,.36,.12]); g=Polygon(np.r_[np.c_[e,w_],np.c_[e,-w_][::-1]]); plate(q,affinity.scale(g,k,k,origin=(0,0)),.006,'cloth_white',0,1,M_@turn('y',-72*j)@move(0,0,0)@upright((0,-.002,0)),back=False,tint=c)
        lathe(q,[(k*.28,0),(k*.18,.006),(0,.009)],'cloth_white',M=M_@upright((0,-.006,0)),n=8,tint=(1.,.75,.15))
    return q
def phoenix():
    """bird seen from the front: two arches of tail feathers, a red fan in the middle, head turned to the side, wings folded out below"""
    q=Mesh(); W=lambda c:('cloth_white',c); C=[W((.06,.20,.13)),W((.95,.62,.16)),W((.62,.07,.05)),W((1.,.95,.85)),W((.10,.30,.20)),W((.90,.50,.12))]
    for s in (-1,1):
        for i in range(6):      # arches
            r=1-.135*i; t=np.linspace(0,1,40); a=np.radians(-62+262*t); w_,h_=.150*r,.205*r; x=s*(.118+w_*np.cos(a)*(1 if True else 0)); z=.30+h_*np.sin(a)-.03*(1-np.cos(a))*0; k=.0105*np.minimum(1,.35+2*np.minimum(t,1-t)); tube(q,np.c_[x,-.012-.004*i-.012*np.sin(np.pi*t),z],k*(1.25 if i==0 else 1),C[i][0],8,tint=C[i][1])
            if i==0:
                for u in np.linspace(.06,.94,17): j=int(u*39); lathe(q,[(0,-.008),(.009,-.004),(.010,.003),(0,.009)],'cloth_white',at=(x[j]+s*.012*np.cos(a[j]),-.02,z[j]+.014*np.sin(a[j])),n=7,tint=(.95,.60,.15))
        D=[W((.07,.26,.17)),W((.62,.08,.05)),W((.09,.17,.40)),W((.88,.58,.15)),W((.10,.30,.20)),W((.55,.16,.06))]      # wing: seven broad feathers, the upper ones spread out to the side
        for i in range(7): P,r_=leaf((s*.045,.155-.012*i),(16-i*14) if s>0 else (164+i*14),.25-.016*i,.024,-22*s,14); d_=.040+.006*(6-i)*.6; relief(q,shape([(P,r_)]),Bump([(P,r_)],.7),D[i%6][0],move(0,-d_,0),res=.008,rim=.008,tint=D[i%6][1]); plate(q,shape([(P[1:-1],r_[1:-1]*.16)]),.004,'cloth_white',0,1,move(0,-d_,0)@upright((0,-.0125-float(r_.max())*.66,0)),back=False,tint=(1,.85,.55))
    for i in range(9): a=90+(i-4)*17; P,r_=leaf((0,.21),a,.165,.017,0,12); relief(q,shape([(P,r_)]),Bump([(P,r_)],.9),'cloth_white',move(0,-.040-.004*(4-abs(i-4)),0),res=.007,rim=.010,tint=(.78,.07,.05) if i%2==0 else (1.,.72,.66))
    lathe(q,[(0,-.10),(.040,-.085),(.060,-.03),(.054,.03),(.036,.07),(0,.09)],'cloth_white',at=(0,-.045,.13),n=18,tint=(.66,.30,.08))
    for j in range(7):      # scales on the breast
        for i in range(5-j%2): a=np.radians(-90+(i-(4-j%2)/2)*24); z=.065+.020*j; r_=np.interp(z,[.03,.10,.16,.20],[.030,.060,.054,.036]); lathe(q,[(.0115,0),(.009,.004),(0,.006)],'cloth_white',M=frame((r_*np.cos(a),-.045+r_*np.sin(a),z),(-np.sin(a),np.cos(a),0),(0,0,1),(np.cos(a),np.sin(a),0)),n=8,tint=((.95,.70,.26),(.12,.34,.22),(.85,.42,.12))[j%3]); lathe(q,[(0,-.035),(.032,-.022),(.038,.0),(.030,.024),(0,.036)],'cloth_white',at=(.012,-.092,.225),n=14,tint=(1.05,1.,.9)); lathe(q,[(0,-.014),(.020,-.008),(.022,.004),(0,.014)],'cloth_white',at=(.018,-.118,.222),n=10,tint=(.80,.06,.04)); lathe(q,[(.014,0),(.011,.022),(0,.048)],'cloth_white',M=frame((.034,-.112,.212),(0,1,0),(-.35,0,.94),(.94,0,.35)) if False else frame((.034,-.112,.212),(0,0,1),unit(A(.5,1,0)),unit(A(1,-.5,0))),n=8,tint=(.95,.60,.12))
    for i in range(4): a=np.radians(60+i*26); tube(q,[(.012,-.095,.255),(.012+.030*np.cos(a),-.097,.255+.035*np.sin(a)),(.012+.055*np.cos(a+.4),-.094,.255+.055*np.sin(a+.3))],[.008,.006,.003],'cloth_white',6,tint=(.85,.08,.05))
    return q
LF=[kiri_leaf(.27,i) for i in range(5)]; BL=kiri_bloom(); PX=phoenix(); RN=np.random.default_rng(11)
for s in (-1,1):
    N=move(0,YP-.02,4.86)@(np.diag([s,1,1,1.])); q=Mesh()
    B=[(.30,.02,-70,.9),(.34,.20,30,.8),(.50,.10,10,1.),(.62,.0,80,1.),(.72,.14,-25,1.05),(.86,.02,-85,1.),(.95,.16,25,1.),(1.10,.06,-10,1.05),(1.24,.0,85,.95),(1.33,.13,-30,1.),(1.48,.03,20,.95),(1.62,.06,-40,.85),(1.74,.0,70,.75),(1.86,.01,-80,.6),(.45,.0,-100,.9),(1.0,-.01,100,.9),(1.42,.0,-95,.8),(.60,.20,-20,.95),(.80,.24,25,1.),(1.02,.25,-12,1.),(1.20,.20,30,.95),(1.44,.15,-20,.85),(1.62,.11,25,.75)]
    for i,(x_,z_,a_,k_) in enumerate(B): q.join(LF[i%5],move(x_,-.012-.014*(i%5),z_)@turn('y',a_*.75)@move(0,0,-.06,k_)@turn('x',-10))
    for i,(x_,z_,k_) in enumerate([(.68,.18,1.1),(.92,.22,1.15),(1.13,.19,1.1),(1.32,.12,1.),(1.53,.10,1.),(1.74,.06,.85),(.46,.08,.85)]): q.join(BL,move(x_,-.085,z_,k_)@turn('y',26*np.sin(i*2.1))); tube(q,[(x_*.97,-.05,z_-.16),(x_*.985,-.075,z_-.05),(x_,-.085,z_+.05)],.006,'green',6,tint=(.8,.9,.7))
    o=unary_union([Point(x_,z_+.03).buffer(.075*k_) for x_,z_,a_,k_ in B]).intersection(rect(0,-.03,3,1)); plate(q,o,.03,'green',.01,1,upright((0,.005,0)),tint=(.35,.38,.42))
    q.join(PX,move(.43,-.055,.22,1.12)@turn('y',6))
    m.join(q,N)
# blue and white lozenge of four curls at the foot of the strut
lz=unary_union([Polygon([(0,-.21),(.145,-.02),(0,.17),(-.145,-.02)]).buffer(.02).buffer(-.035).buffer(.03)]); Mx=move(0,YP-.245,4.86); plate(m,lz,.035,'cloth_white',.008,1,Mx@upright(),tint=(1.15,1.18,1.22))
for sx_ in (-1,1):
    for c_,R_,a_,t_,col in (((sx_*.055,.012),.042,90,-1.3*sx_,(.08,.18,.58)),((sx_*.050,-.082),.040,-90,1.3*sx_,(.08,.34,.26)),((0,sx_*.085-.02),.026,0 if sx_>0 else 180,1.2,(.08,.18,.58) if sx_>0 else (.08,.34,.26))): plate(m,shape([volute(c_,R_,a_,t_,.0085,.0065,.2,1.4)]),.011,'cloth_white',.003,1,Mx@upright((0,-.0345,0)),back=False,tint=col)
plate(m,lz.buffer(-.010).difference(lz.buffer(-.017)),.008,'cloth_white',.002,1,Mx@upright((0,-.0345,0)),back=False,tint=(.08,.18,.58))
for s_ in (-1,1): m.join(cloud_bank(.16,.12,s_,1,3),move(s_*.06,YP-.20,4.80))
# ---- front of the hall: round posts with black shoes, beams, white field, green lattice, short curtain
XT=[-8.18,-5.98,-3.77,-1.27,1.27,3.77,5.98,8.18]; RC=.275
for x_ in XC:
    for y in (-YC,YC): post(m,x_,y,3.72,RC,z0=.03); shoe(m,x_,y,RC,z0=.04,h=.30,top=.52)
    for y in (-1.6,1.6): post(m,x_,y,3.9 if abs(x_)<5 else 3.42,RC*.95,z0=.03,mat=OLD) if abs(x_)>4 or y>0 else None
for My in (I4,place((0,0,0),math.pi)):
    for z,h,w in ((3.19,.40,.36),(3.10,.09,.20),(2.42,.27,.30)): bar(m,(-8.35,-YC,z),(8.35,-YC,z),w,h,M=My)
    panel(m,-8.1,8.1,3.58,3.97,-YC-.03,My); panel(m,-8.1,8.1,3.58,3.97,YC-.03,My@place((0,0,0),math.pi))
    for x_ in XT:
        if abs(x_) not in (8.18,3.77): bar(m,(x_,-YC-.09,2.42),(x_,-YC-.09,3.20),.16,.20,up=(0,1,0),M=My); bar(m,(x_,-YC,3.58),(x_,-YC,3.97),.22,.16,up=(0,1,0),mid=True,M=My)
        q=part(masu,.40,.17); hj=affinity.affine_transform(boat(.62,.15),(0,1,1,0,0,0)); m.join(q,My@move(x_,-YC,3.70)) if abs(x_) in (8.18,3.77) else None; plate(m,hj,.20,RED,.006,1,My@stand(move(x_,-YC-.10,3.82)),tint=tone())
    for a,b in zip(XT[:-1],XT[1:]):
        k_=kaeru(.95,.24); Mx=My@move((a+b)/2,-YC,3.60); plate(m,k_,.10,RED,.008,1,Mx@upright((0,-.01,0))); cs=shape(cloud(.16,.07,1)+cloud(.16,.07,-1),.006); plate(m,cs,.02,GREEN,.004,1,Mx@move(0,-.04,.05)@upright(),back=False)
# lattice of crossed green bars
def transom(w,h,p=.062,b=.017):
    q=Mesh(); o=rect(-w/2,0,w/2,h); L=w+h
    for s in (-1,1):
        for i in range(int(-L/p),int(L/p)+1):
            c=i*p*1.25; l=LineString([(c-s*h*.62,0),(c+s*h*.62,h)]).intersection(rect(-w/2+.01,0,w/2-.01,h))
            if l.length>.03: a_,b_=l.coords[0],l.coords[-1]; bar(q,(a_[0],.006*s,a_[1]),(b_[0],.006*s,b_[1]),b,b,GREEN,b=.002,up=(0,1,0),mid=True,caps=False,tint=(.62,.72,.66))
    for z in (.0,h-.03): bar(q,(-w/2,-.002,z),(w/2,-.002,z),.05,.03,GREEN,b=.004,tint=(.7,.8,.75))
    for x_ in (-w/2+.015,w/2-.015): bar(q,(x_,-.002,0),(x_,-.002,h),.05,.03,GREEN,b=.004,up=(0,1,0),mid=True,tint=(.7,.8,.75))
    return q
TR={}
def noren(w,h=.17,seed=0):
    """short white curtain with pleats and dark bands"""
    q=Mesh(); x_=np.linspace(-w/2,w/2,int(w/.03)); R=np.random.default_rng(seed); y=.010*np.sin(x_*38+R.random()*6)+.006*np.sin(x_*17+1); G=np.stack([np.c_[x_,y*.2,0*x_],np.c_[x_,y*.8,0*x_-h*.5],np.c_[x_,y*1.5,0*x_-h+.006*np.sin(x_*9)]]); skin(q,G[::-1],'cloth_white',tint=(1.05,1.02,.95)); skin(q,G[::-1]+[0,.004,0],'cloth_white',flip=True,tint=(1,.97,.9))
    for a in np.arange(-w/2+.4,w/2-.1,.82):
        j=[np.argmin(np.abs(x_-a)),np.argmin(np.abs(x_-a))+1]; skin(q,G[::-1][:,[j[0],j[1]]]-[0,.005,0],'cloth_purple',tint=(.35,.5,.3))
    return q
for a,b in zip(XT[:-1],XT[1:]):
    ra=RC if abs(a) in (8.18,3.77) else .08; rb_=RC if abs(b) in (8.18,3.77) else .08; w=b-a-ra-rb_; c=(a+ra+b-rb_)/2; k_=round(w,3)
    if k_ not in TR: TR[k_]=transom(w,.41)
    m.join(TR[k_],move(c,-YC-.02,2.69)); m.join(noren(w,seed=int(a*9)%5),move(c,-YC-.10,2.425))
    for x_ in (c-w*.22,c+w*.25): bar(m,(x_,-YC+.30,.62),(x_,-YC+.30,2.45),.045,.045,'wood_hinoki',up=(0,1,0),mid=True)      # slim posts behind the box
# ---- offering boxes along the front: black lattice over a white board
def box(a,b):
    w=b-a; h=.60; y=-YC-.30; q=Mesh(); N=move((a+b)/2,y,0); p=.066
    panel(q,-w/2,w/2,.05,h-.06,.024,mat=WHITE,size=(0,.2)); n=int(round(w/p)); p=w/n
    v=Mesh(); block(v,(-.0125,-.008,.06),(.0125,.012,h-.06),'sumi',.003,tint=(1,1,1)); many(q,v,[move(-w/2+i*p,0,0) for i in range(n+1)],tint=(1,1,1))
    for z in np.arange(.06+p*.72,h-.09,p): bar(q,(-w/2,.010,z-.0125),(w/2,.010,z-.0125),.018,.025,'sumi',b=.003,tint=(1,1,1))
    for z0,z1,d in ((0,.075,.06),(h-.075,h,.07)): block(q,(-w/2,-d*.5,z0),(w/2,d*.5,z1),'sumi',.006)
    for x_ in (-w/2+.03,w/2-.03): block(q,(x_-.035,-.035,0),(x_+.035,.035,h-.01),'sumi',.006)
    block(q,(-w/2,-.03,h-.01),(w/2,.62,h+.025),'sumi',.008)
    for i in range(int(w/.13)): x_=-w/2+(i+.5)*w/int(w/.13); block(q,(x_-.022,.06,h+.022),(x_+.022,.56,h+.045),'sumi',.004)
    for x_ in (-w/2+.10,0,w/2-.10): block(q,(x_-.10,-.045,h-.035),(x_+.10,.03,h+.032),GILT,.004)
    m.join(q,N)
for a,b in ((-7.86,-4.09),(-3.45,-1.30),(-1.22,1.22),(1.30,3.45),(4.09,7.86)): box(a,b)
# ---- straw rope with paper and tassels between the porch posts
sx=np.linspace(-3.50,3.50,61); ry=YP-PW/2-.12; rz=3.60+.30*(np.abs(sx)/3.5)**3.2; rr=.030+.030*(1-(np.abs(sx)/3.5)**2); rope(m,np.c_[sx,np.full(61,ry)+.06*(np.abs(sx)/3.5)**6,rz],rr,3,7.5,n=12)
for s in (-1,1): rope(m,[(s*3.46,ry+.05,3.86),(s*3.50,ry+.02,3.98),(s*3.44,ry-.01,4.16)],[.032,.030,.022],3,7.5); m.join(straw(.50,.040,9),move(s*3.30,ry-.01,3.72)@turn('y',s*3)); m.join(part(lathe,[(.020,0),(.05,.10),(.075,.17),(.06,.18),(0,.10)],'rope',n=12,tint=(1.15,1.05,.8)),move(s*3.44,ry-.01,4.15)@turn('y',s*-12))
SH=[shide(.80,.20,7,.0016,seed=i) for i in range(4)]; ST_=[straw(.50,.036,i) for i in range(4)]; zz=lambda a:float(np.interp(a,sx,rz-rr)); RG=np.random.default_rng(3)
for i in range(10): a=-2.38+i*4.76/9; m.join(SH[i%4],move(a,ry-.045,zz(a)+.02)@turn('z',RG.normal(0,7))@turn('y',RG.normal(0,1)))
for i in range(13): a=-2.95+i*5.90/12; m.join(ST_[i%4],move(a+.02,ry,zz(a)+.015)@turn('y',RG.normal(0,2.5))@turn('z',47*i))
# ---- ten bells with cloth ropes on black hooks
BE=bell(); BR=[bell_rope(2.62,seed=i) for i in range(4)]
hk=Mesh(); tube(hk,[(0,.22,.10),(0,.05,.14),(0,-.06,.11),(0,-.05,.02)],.012,'iron',8); tube(hk,[(0,.10,.0),(0,-.10,.16),(0,-.17,.15)],.014,'iron',8); lathe(hk,[(0,-.02),(.022,-.01),(.022,.02),(0,.03)],'iron',at=(0,.02,.13),n=10)
for i,x_ in enumerate((-7.2,-4.85,-2.6,-1.3,0,1.3,2.6,4.6,5.75,6.95)): m.join(hk,move(x_,-YC-.36,3.22)); m.join(BE,move(x_,-YC-.41,3.235)); m.join(BR[i%4],move(x_,-YC-.41,3.02)@turn('y',RG.normal(0,.5))@turn('x',-4.2))
# ---- red tables beside the posts of the porch: wooden money boxes and blank slips of paper
tb=Mesh(); block(tb,(-.66,-.24,.80),(.66,.24,.84),RED,.005); bar(tb,(-.56,-.17,.62),(.56,-.17,.62),.03,.14); bar(tb,(-.56,.17,.62),(.56,.17,.62),.03,.14)
for x_ in (-.54,.54):
    for y in (-.18,.18): bar(tb,(x_,y,0),(x_,y,.80),.055,.055,up=(0,1,0),mid=True)
    block(tb,(x_*.97-.10,-.10,.84),(x_*.97+.10,.14,.885),RED,.004)
for x_,w,h in ((-.27,.17,.17),(0,.20,.13),(.29,.19,.20)):
    block(tb,(x_-w/2,-.09,.84),(x_+w/2,.11,.84+h),'wood_hinoki',.003,tint=(1.1,1.1,1.05)); block(tb,(x_-w/2-.008,-.10,.84+h),(x_+w/2+.008,.12,.84+h+.04),'wood_hinoki',.004); block(tb,(x_-.05,-.02,.84+h+.0385),(x_+.05,-.005,.84+h+.043),'sumi',.001); block(tb,(x_-w*.34,-.0925,.855),(x_+w*.34,-.089,.84+h*.9),'paper',.0005)
for s in (-1,1): m.join(tb,move(s*4.72,-6.15,0))
# ---- inside: floor, ceiling, back wall with openings and curtains, step
k=70
for i in range(k): a=-8.1+(i+.5)*16.2/k; w=16.2/k; block(m,(a-w/2+.001,-YC+.42,.46),(a+w/2-.001,YC,.50),'wood_floor',.003,tint=np.array((.9,.75,.7))*np.array(tone()))
bar(m,(-8.1,-YC+.45,.0),(8.1,-YC+.45,.0),.08,.49,'wood_dark')
q=Mesh(); q.add('solid',[(-8.1,-YC,3.96),(-8.1,YC,3.96),(8.1,YC,3.96),(8.1,-YC,3.96)],[(0,1,2),(0,2,3)],[(0,0),(0,9.4),(16,9.4),(16,0)],'wood_hinoki',nrm=(0,0,-1),tint=(.55,.42,.34)); m.join(q)
for i in range(36): a=-8.1+i*16.2/35; bar(m,(a,-YC,3.90),(a,YC,3.90),.05,.055,'wood_dark')
for x_ in XC: bar(m,(x_,-YC,3.45),(x_,YC,3.45),.24,.34,OLD)
for a,b in zip(XC[:-1],XC[1:]):
    n=int((b-a-.55)/.52); w=(b-a-.55)/n
    for i in range(n):
        c=a+.275+(i+.5)*w; x_=np.linspace(-w/2+.01,w/2-.01,12); y=.018*np.sin(x_*22+i); G=np.stack([np.c_[x_,y*1.6,0*x_+1.25],np.c_[x_,y,0*x_+1.9],np.c_[x_,y*.2,0*x_+2.45]])
        for fl in (False,True): q=Mesh(); skin(q,G+[0,.004*fl,0],'cloth_white',flip=fl,tint=(.95,.92,.86)); m.join(q,move(c,YC-.1,0))
        bar(m,(c+w/2,YC-.115,1.25),(c+w/2,YC-.115,2.45),.05,.006,'cloth_purple',b=.001,up=(0,1,0),mid=True,tint=(.35,.5,.4))
for x,y,z in PLACES_INNER: tube(m,[(x,y,z+.26),(x,y,3.93)],.005,GILT,6)
# low black tables with gilt corners and a pair of drums on stands
tb=Mesh(); block(tb,(-.50,-.19,.27),(.50,.19,.30),'sumi',.004); [bar(tb,(sx_*.44,sy_*.14,0),(sx_*.44,sy_*.14,.27),.04,.04,'sumi',up=(0,1,0),mid=True) for sx_ in (-1,1) for sy_ in (-1,1)]; [block(tb,(sx_*.5-.06*(sx_>0),sy_*.19-.06*(sy_>0),.298),(sx_*.5+.06*(sx_<0),sy_*.19+.06*(sy_<0),.303),GILT,.001) for sx_ in (-1,1) for sy_ in (-1,1)]
for x_ in (-6.1,-4.9,-2.2,-.8,.8,2.2,4.9,6.1): m.join(tb,move(x_,-3.05,.50))
dr=Mesh(); b_=np.linspace(0,1,13); lathe(dr,[(0,0),(.30,0),(.315,.012)]+[(.315+.055*np.sin(np.pi*q),.02+.62*q) for q in b_]+[(.315,.652),(.30,.664),(0,.664)],'wood_dark',n=40,tint=(1.6,.8,.5)); [lathe(dr,[(0,0),(.296,0)],'paper',at=(0,0,.667),n=40,tint=(1,.9,.72)) if False else None]
q_=Mesh(); lathe(q_,[(.297,0),(.20,.004),(0,.005)],'paper',n=40,tint=(1.,.90,.72)); dr.join(q_,move(0,0,.664)); dr.join(q_,move(0,0,0)@turn('x',180)); nl=nails(.011); many(dr,nl,[move(.318*np.cos(a),.318*np.sin(a),z_)@frame((0,0,0),A(-np.sin(a),np.cos(a),0),A(0,0,1),A(np.cos(a),np.sin(a),0)) for a in np.linspace(0,2*np.pi,41)[:-1] for z_ in (.045,.62)],tint=(1,1,1))
for s in (-1,1):
    M=move(s*7.0,-2.2,.50); m.join(dr,M@move(0,.33,1.02)@turn('x',90)); [bar(m,(sx_*.40,sy_*.26,0),(sx_*.34,sy_*.16,.98),.05,.05,RED,up=(0,1,0),mid=True,M=M) for sx_ in (-1,1) for sy_ in (-1,1)]; [bar(m,(-.40,sy_*.20,.62),(.40,sy_*.20,.62),.04,.06,RED,M=M) for sy_ in (-1,1)]
# side walls: open below with green lattice, white above
for s in (-1,1):
    M=place((0,0,0),s*math.pi/2)
    for z,h in ((2.42,.27),(3.10,.09),(3.19,.40)): bar(m,(-YC,-8.18,z),(YC,-8.18,z),.28,h,M=M)
    panel(m,-YC,YC,3.55,4.05,-8.22,M); xm=-s*2.1; bar(m,(xm,-8.27,2.42),(xm,-8.27,3.20),.16,.20,up=(0,1,0),M=M); a,b=sorted((-s*(YC-RC),s*.55)); w=b-a; q=transom(w,.41); m.join(q,M@move((a+b)/2,-8.20,2.69)); m.join(noren(w,seed=4),M@move((a+b)/2,-8.28,2.425)); fence(m,w/2,M@move((a+b)/2,-8.18,0),h=.95)
# ---- wings on both sides, set back to the rear half of the hall, with a roof of their own: ridge under the gable, long slope outwards. Drawn round y=0, then moved back
hall_=m; m=Mesh(); XA,YA=10.62,2.48; AE=11.42; XRg=7.60; YV=3.22; RT_=AE-XRg; af=Pc([0,.8,1.6,2.4,3.2,RT_],[2.84,2.95,3.13,3.38,3.70,3.99])
ta=np.linspace(0,RT_,100); al=np.r_[0,np.cumsum(np.hypot(np.diff(ta),np.diff(af(ta))))]
def AF(t,y): return af(np.clip(t,0,RT_))+.14*np.maximum(0,1-(YV-np.abs(y))/2.4)**2.6*np.maximum(0,1-t/2.)**1.5
for s in (-1,1):
    S=lambda u,v:(lambda t:np.stack([s*(AE-t),s*u,AF(t,u)],-1))(np.interp(v,al,ta)+np.minimum(v,0)); copper(m,S,-YV,YV,0,al[-1],seed=6+s,du=.5,h=.30)
    copper(m,lambda u,v:np.stack([s*(XRg-.85+v*.84)+0*u,-s*u,3.49+v*.50],-1),-YV,YV,0,1.02,seed=8,du=.8,h=.33)
    y=np.linspace(-YV,YV,40); thick_edge(m,np.c_[0*y+s*AE,y,AF(0*y,y)-.004],(0,0,-1),(s,0,0),.20,inset=.05,n=3,inner=.20,seed=9,tint=(1.0,1.02,.95))
    bar(m,(s*XRg,-YV+.02,3.97),(s*XRg,YV-.02,3.97),.26,.20,CG,b=.03,tint=(.75,.9,.80))
    for e in (-1,1):      # gable ends
        t=np.linspace(0,RT_,50); cu=np.r_[np.c_[AE-t,AF(t,np.full(50,YV))],[[XRg-.35,3.80],[XRg-.80,3.54]]]; cu=cu[np.argsort(cu[:,0])]; d=unit(np.gradient(cu,axis=0)); n_=np.c_[d[:,1],-d[:,0]]; n_=unit(n_*.6+np.array([0,-1])*.4)
        thick_edge(m,np.c_[s*cu[:,0],0*cu[:,0]+e*YV,cu[:,1]-.004],np.c_[s*n_[:,0],0*n_[:,0],n_[:,1]],(0,e,0),.20,inset=.05,n=3,inner=.25,seed=9,tint=(1.0,1.02,.95))
        Mx=place((0,0,0),0 if e<0 else math.pi); g_=s*(1 if e<0 else -1); cc=cu if g_>0 else np.c_[-cu[::-1,0],cu[::-1,1]]; lim=rect(XRg-.75,0,AE-.12,9) if g_>0 else rect(-AE+.12,0,-XRg+.75,9); d0=-YV+.24; bd=lambda a,b:polys(Polygon(np.r_[band(cc,a,b)[0],band(cc,a,b)[1][::-1]]).buffer(0).intersection(lim))
        plate(m,bd(.25,.46),.06,RED,.005,1,Mx@upright((0,d0+.03,0))); plate(m,bd(.17,.255),.03,WHITE,.003,1,Mx@upright((0,d0,0)),back=False); AG=Along(cc); yp_=d0-.036
        AG.put(m,foliage_plate(.56,.24,res=.008),g_*9.35,.33,Mx,yp_); AG.put(m,mouth_plate(.70,.30,1 if g_<0 else 0,1 if g_>0 else 0,crest=False,res=.008),g_*(AE-.52),.32,Mx,yp_)
        for x_,k_ in ((XRg,.62),(9.35,.44)): q_=AG.at(g_*x_,.46); m.join(gegyo(k_,OLD,neck=.15),Mx@move(q_[0],d0+.05,q_[1]-.02))
        p=band(cc,.30,.4)[0]; g=Polygon(np.r_[p,[[p[-1,0],2.3],[p[0,0],2.3]]]).buffer(0).intersection(rect(min(g_*(XRg-.7),g_*XA),2.3,max(g_*(XRg-.7),g_*XA),9)); q=Mesh(); [q.add('solid',np.c_[t_,np.zeros(3)],[(0,1,2)],t_,WHITE,nrm=(0,0,1)) for t_ in tris(g)]; m.join(q,Mx@upright((0,-YA-.03,0)))
        bar(m,(g_*(XRg-.3),-YA,3.02),(g_*9.3,-YA,3.02),.13,.12,M=Mx); m.join(ridge_end(.52,.24,mat=CG,tint=(.75,.9,.80)),place((s*XRg,e*(YV-.06),3.72),0 if e<0 else math.pi)@np.diag([.55,1,1,1.]))
    M=place((0,0,0),s*math.pi/2)
    def wall(a,b,N,nb,ends=True):
        for z,h in ((.05,.18),(.66,.16),(1.96,.20),(2.62,.16)): bar(m,(a,0,z),(b,0,z),.16,h,M=N)
        panel(m,a,b,.05,.70,-.03,N); panel(m,a,b,.80,2.66,.03,N); xs=np.linspace(a,b,nb+1); [sqpost(m,x_,0,.02,2.78,.20,.016,M=N) for x_ in xs if ends or abs(x_)<XA-.1]
        for u,v in zip(xs[:-1],xs[1:]): window(m,v-u-.56,.86,1.92,N@move((u+v)/2,0,0))
    wall(-YA,YA,M@move(0,-XA,0),2)
    for e in (-1,1): N=place((0,0,0),0 if e<0 else math.pi); a,b=sorted(((s if e<0 else -s)*8.45,(s if e<0 else -s)*XA)); wall(a,b,N@move(0,-YA,.005),1,False)
    n_=int((YV-.1)/.235); eave_row(m,(np.arange(-n_,n_)+.5)*.235,-XA+.05,2.74,-AE+.14,2.54,.07,.085,M); q=Mesh(); k_=YV-.12; skin(q,np.stack([np.c_[np.array([-k_,k_]),[-XA,-XA],[2.833,2.833]],np.c_[np.array([-k_,k_]),[-AE+.12]*2,[2.63]*2]]),WHITE); m.join(q,M); bar(m,(-k_,-XA,2.68),(k_,-XA,2.68),.18,.10,M=M)
    gutter(m,YV+.12,0,0,place((s*(AE+.02),0,2.60),s*math.pi/2),r=.055,stays=1.1,drop=.05); gx=s*(AE-.55); tube(m,[(s*(AE+.02),YV-.25,2.52),(s*(AE+.0),YV-.25,2.40),(gx-s*.1,YV-.40,2.22),(gx-s*.1,YV-.40,.05)],.045,CG,14,tint=(.9,1.05,.95))
    fl=YA+.80; fence(m,fl,M@move(0,-XA-.62,0),h=.98)
    for e in (-1,1): N=place((0,0,0),0 if e<0 else math.pi); sg=s if e<0 else -s; fence(m,(XA+.62-8.55)/2,N@move(sg*(XA+.62+8.55)/2,-fl,0),h=.98,last=(e>0)==(s>0))
hall_.join(m,move(0,3.05,0)); m=hall_
print('healed',coat(m)); check(m,'inner'); save('halls/inner',m,size=[2*AE,2*YE],front=YB,ridge=9.2)

# ---- the two paper lanterns in front of the porch posts: files of their own, origin in the middle of the box
from fittings import lantern
for on in (0,1):
    b,L=lantern(); q=Mesh(); q.join(b,move(0,.235,-.40)); q.join(L,move(0,.235,-.40)) if on else None; [B['glow'].__setitem__(i,np.minimum(np.asarray(g),.06)) for B in q.b.values() for i,g in enumerate(B['glow'])]; print('healed',coat(q)); check(q,'porch lamp'); save('halls/porch_lamp_'+('off','on')[on],q)
