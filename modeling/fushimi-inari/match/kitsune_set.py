"""The things behind the fox in `q_fox`: tiled house, green market tent, stone lantern, trees -> geo/match/qf_*, out/qf_things.json. Places come from the camera (kitsune.ray). python3 kitsune_set.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/props'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *; import kitsune as K; from pc import surf
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); T=[]
def out(n,m,M=np.eye(4)): check(m,n); save('match/qf_'+n,m); T.append(('match/qf_'+n,M[:4].tolist()))
def sheet_(m,P,mat,**k):
    """a surface through a grid of points, seen from both sides"""
    P=np.asarray(P,float); skin(m,P,mat,**k); skin(m,P[:,::-1],mat,**k)
def house():
    """long low house: pan tiles, ridge of flat tiles, boarded wall under the eaves"""
    m=Mesh(); a,b=K.ray(52,1386,30.),K.ray(430,1414,30.4); b[2]=a[2]-.10; d=unit(b-a); n=unit(A(d[1],-d[0],0.)); a0=a-d*.0; L_=11.; run=2.9; sl=.47; c=.235; pw=.265; nu=int(L_/pw*9); nv=int(run*1.1/c)
    for j in range(nv):
        s0,s1=j*c*.905,(j+1)*c*.905+.02; u=np.linspace(0,L_,nu+1); w=(u/pw)%1; h=.030*np.where(w<.72,-np.sin(np.pi*w/.72)*.75,np.sin(np.pi*(w-.72)/.28)*.9); P=[]
        for s,o in ((s1,.034),(s1,.012),(s0,.0)): P.append(a0+d*u[:,None]+n*s+A(0,0,1.)*(-s*sl+h+o)[:,None]+A(0,0,1.)*(.006*np.sin(u*1.7+j))[:,None])
        skin(m,np.array(P),'kawara',tint=(1.15+.12*np.sin(j*2.1),1.15,1.18))
    for k,(h,w) in enumerate(((.05,.15),(.11,.13),(.17,.11))): block(m,(0,-w,-.02+h-.055),(L_,w,h),'kawara',bev=.01,M=frame(a0+A(0,0,.02),d,-n,A(0,0,1.)),tint=(1.3,1.3,1.35))
    tube(m,[a0+A(0,0,.22),a0+d*L_+A(0,0,.22)],.075,'kawara',n=12,tint=(1.5,1.5,1.5)); e=a0+n*run*.97-A(0,0,run*.97*sl+.07); block(m,(0,-.03,-.10),(L_,.0,0.),'wood_dark',M=frame(e,d,-n,A(0,0,1.)),bev=.004,tint=(.9,.85,.8))
    W0=frame(a0+n*(run-.85)-A(0,0,run*sl+.10),d,-n,A(0,0,1.)); block(m,(.2,0,-3.4),(L_-.2,.12,0.),'plaster',M=W0,tint=(.34,.32,.30),bev=.005)
    for x in np.arange(.2,L_,.92): block(m,(x-.05,-.05,-3.4),(x+.05,.0,0.),'wood_dark',M=W0,bev=.005)
    block(m,(.2,-.04,-.42),(L_-.2,.0,-.33),'wood_dark',M=W0,bev=.004); out('house',m)
def tent():
    """market tent of green sheet, its eaves hanging in several layers"""
    m=Mesh(); R=np.random.default_rng(3); top=[(-60,1531,13.6),(95,1534,13.6),(150,1522,13.8),(205,1506,14.),(266,1488,14.2),(325,1516,13.9),(383,1545,13.6),(440,1572,13.3)]; eav=lambda x:1576+(x/378)*14
    Q=np.array([K.ray(x,y,d) for x,y,d in top]); E=np.array([K.ray(x,eav(x),12.4) for x,_,_ in top]); from scipy.interpolate import PchipInterpolator as PI; s=np.linspace(0,1,len(top)); u=np.linspace(0,1,90); Q,E=PI(s,Q)(u),PI(s,E)(u); v=np.linspace(0,1,24)[:,None,None]; P=E[None]*(1-v)+Q[None]*v; P[...,2]+=-.05*np.sin(np.pi*v[...,0])*(.6+.4*np.sin(u*9))+.010*np.sin(u*34+v[...,0]*3)*np.sin(np.pi*v[...,0]); sheet_(m,P,'qf_tent',tint=(.060,.43,.20))
    def strip(y0,y1,dist,tint,amp=.01,k=40):
        x=np.linspace(-60,440,120); A_=np.array([[K.ray(a,eav(a)+y,dist) for a in x] for y in (y1,(y0+y1)/2,y0)]); A_[...,1]-=amp*np.sin(np.linspace(0,k,120)+1.5*np.sin(np.linspace(0,9,120)))*np.array([1.,.6,.1])[:,None]; sheet_(m,A_,'qf_tent',tint=tint)
    strip(-1,4,12.38,(.02,.10,.06),0.); strip(4,16,12.42,(.040,.27,.15)); strip(15,21,12.40,(.02,.09,.06),0.); strip(20,31,12.5,(.036,.27,.19),.012,31); strip(30,54,12.55,(.060,.33,.29),.014,23); strip(53,58,12.5,(.015,.06,.05),0.); strip(57,65,12.6,(.05,.28,.24),.01)
    # dark stall under it with posts, boxes and hanging things
    a,b=K.ray(-80,1640,14.5),K.ray(460,1660,14.5); d=unit((b-a)*A(1,1,0)); n=A(-d[1],d[0],0.); F=frame(a*A(1,1,0)+A(0,0,-1.6),d,n,A(0,0,1.)); block(m,(-1,0,-1),(5,.05,1.75),'wood_dark',M=F,tint=(.25,.25,.28))
    for x in np.arange(-.3,4.,.42): h=R.uniform(.5,1.35); block(m,(x,-.5,-1),(x+R.uniform(.12,.34),-.2,h),('wood_dark','plaster','cloth_white','kawara')[R.integers(4)],M=F,tint=(.30,.27,.24) if R.random()<.7 else (.45,.25,.2),bev=.01)
    for px in (28,172,300): q=K.ray(px,1640,12.5); tube(m,[q,q-A(0,0,2.2)],.022,'iron',n=8,tint=(3,3,3.2))
    out('tent',m)
def lantern():
    """stone lantern with a broad low cap, open window: the green of the tent shows through"""
    c=K.ray(137,1530,8.8); z0=c[2]; 
    def f(p0):
        p=p0+np.stack([vn(p0,5+i,.25) for i in range(3)],-1)*.0035; x,y,z=p.T; z=z-z0; x,y=x-c[0],y-c[1]; an=np.radians(-8); x,y=x*np.cos(an)+y*np.sin(an),-x*np.sin(an)+y*np.cos(an); R=np.hypot(x,y); ax,ay=np.abs(x),np.abs(y); sq=lambda a,r:np.hypot(np.maximum(ax-a+r,0),np.maximum(ay-a+r,0))+np.minimum(np.maximum(ax-a+r,ay-a+r),0)-r
        m=np.maximum(ax,ay); cor=np.minimum(ax,ay)/np.maximum(m,1e-6); up=.040*np.clip(R/.43,0,1.1)**5*cor**2; zt=.030+.185*np.clip(1-(m/.385)**2.3,0,1)+up; zb=-.030+up*.9+.012*np.clip(m/.385,0,1); cap_=smax(smax((z-zt)*.75,(zb-z),.022),sq(.372,.10),.022)
        d=cap_; d=smin(d,np.maximum(sq(.160,.03),np.maximum(z-.02,-.300-z)),.008); win=np.maximum(ax-.078,np.maximum(z+.058,-.205-z)); win2=np.maximum(ay-.078,np.maximum(z+.058,-.205-z)); d=smax(d,-np.minimum(win,win2),.006); d=smax(d,-np.maximum(sq(.118,.02),np.maximum(z+.03,-.262-z)),.006)
        pl=smax(sq(.262,.05),np.maximum(z+.300,-.375-z),.016); d=smin(d,pl,.006); ta=np.maximum((R-np.interp(z,[-.62,-.50,-.44,-.37],[.130,.140,.175,.235]))*.8,np.maximum(z+.365,-2.4-z)); d=smin(d,ta,.012); d=smin(d,np.maximum(R-.135,np.maximum(z+.5,-2.4-z)),.02)
        nk=np.maximum((R-np.interp(z,[.18,.215,.30,.325],[.160,.125,.122,.145]))*.85,np.maximum(z-.335,.15-z)); d=smin(d,nk,.012); q=np.stack([x,y,(z-.425)*1.12],-1); l=L(q); pol=np.arctan2(R,q[:,2]); d=smin(d,(l-.105*(1+.34*np.exp(-(pol/.27)**2)))*.85,.010); d=smin(d,np.hypot(R-.085,z-.345)-.022,.012); return d+.0030*vn(p0,9,.06)+.0016*vn(p0,10,.02)+.004*np.clip(vn(p0,11,.10)-1,0,1)
    v,t,n=mesh(f,c+A(-.48,-.48,-.75),c+A(.48,.48,.60),.008,60000); m=Mesh(); up=np.clip(n[:,2],0,1); a=np.clip(run(f,v+n*.03)/.03,0,1.2); boxuv(m,v,t,n,'qf_granite',tint=(.62+.55*up**.7)[:,None]*np.clip(a,.35,1)[:,None]*(1+.10*vn(v,3,.15))[:,None]*A(1,.985,.96)); out('lantern',m)
def trees():
    pl=lambda g,x,y,z,a,s=1.:T.append((g,(place((x,y,z),math.radians(a))@np.diag([s,s,s,1.])).tolist()))
    pl('match/rm_camphor_a',4.1,57.,-1.75,200,1.); pl('match/rm_camphor_b',1.0,47.5,-4.6,70,.66); pl('match/rm_camphor_b',9.5,50.,-5.2,250,.70); pl('plants/momiji_green_a_near',-1.9,35.5,-1.4,40,1.08); pl('match/rm_camphor_b',-6.5,44.,-5.0,10,.72)
if __name__=='__main__':
    house(); tent(); lantern(); trees(); json.dump(T,open(OUT+'/qf_things.json','w')); print(len(T),'things')
