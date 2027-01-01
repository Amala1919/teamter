"""What stands behind the north fox of the gate. For good: tiled house, stone lantern, camphor and the lighter tree before it -> geo/gateside/*, out/place_gateside.json (world places, to be loaded with the other lists of the model). By chance on that day: green market tent -> geo/match/qf_tent, out/qf_things.json. Places come from the camera (kitsune.ray). python3 kitsune_set.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/props'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *; import kitsune as K; from pc import surf
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); T=[]; FAR=dict(far_dark=dict(color=[.072,.100,.054],rough=.80,trans=.36,through=[1.5,1.7,.7],vary=.6),far_light=dict(color=[.100,.160,.050],rough=.80,trans=.38,through=[1.5,1.7,.7],vary=.6))
def out(n,m,d='gateside/'): check(m,n); save(d+n,m); T.append((d+n,np.eye(4).tolist()))
def sheet_(m,P,mat,**k):
    """a surface through a grid of points, seen from both sides"""
    P=np.asarray(P,float); skin(m,P,mat,**k); skin(m,P[:,::-1],mat,**k)
def house():
    """long low house: pan tiles, ridge of flat tiles, boarded wall under the eaves"""
    m=Mesh(); a,b=K.ray(52,1386,30.),K.ray(430,1414,30.4); b[2]=a[2]-.10; d=unit(b-a); n=unit(A(d[1],-d[0],0.)); a0=a-d*.0; L_=11.; run=1.45; sl=.47; c=.150; pw=.175; nu=int(L_/pw*9); nv=int(run*1.1/c)
    for j in range(nv):
        s0,s1=j*c*.905,(j+1)*c*.905+.02; u=np.linspace(0,L_,nu+1); w=(u/pw)%1; h=.017*np.where(w<.72,-np.sin(np.pi*w/.72)*.75,np.sin(np.pi*(w-.72)/.28)*.9); P=[]
        for s,o in ((s1,.011),(s1,.003),(s0,.0)): P.append(a0+d*u[:,None]+n*s+A(0,0,1.)*(-s*sl+h+o)[:,None]+A(0,0,1.)*(.006*np.sin(u*1.7+j))[:,None])
        rt=np.random.default_rng(500+j); cw=np.floor(u/pw).astype(int); tn=rt.uniform(.33,.56,cw.max()+2)[cw]*np.where(rt.random(cw.max()+2)[cw]<.04,1.3,1.); lf=rt.normal(0,.0022,cw.max()+2)[cw]; P=[q_+np.c_[0*u,0*u,lf] for q_ in P]; skin(m,np.array(P),'kawara',tint=(np.stack([tn,tn*1.03,tn*1.10],-1)[None]*np.ones((3,1,1))).reshape(-1,3))
    sheet_(m,np.array([[a0+d*x_+n*s_-A(0,0,s_*sl+.045) for x_ in (0,L_)] for s_ in (run,0.)]),'wood_dark',tint=(.25,.25,.27))
    sheet_(m,np.array([[K.ray(x,y,33.) for x in (-90,-10,40,66)] for y in (1660,1452)])+A(0,0,1)*np.array([[0,0,0,0],[.25,.05,.18,-.05]])[...,None],'moss',tint=(.30,.34,.22))
    for k,(h,w) in enumerate(((.02,.13),(.07,.11))): block(m,(0,-w,-.02+h-.055),(L_,w,h),'kawara',bev=.01,M=frame(a0+A(0,0,.02),d,-n,A(0,0,1.)),tint=(.8,.8,.82))
    tube(m,[a0+A(0,0,.085),a0+d*L_+A(0,0,.085)],.050,'kawara',n=12,tint=(1.,.95,.88)); e=a0+n*run*.97-A(0,0,run*.97*sl+.07); block(m,(0,-.03,-.10),(L_,.0,0.),'wood_dark',M=frame(e,d,-n,A(0,0,1.)),bev=.004,tint=(.35,.36,.38))
    W0=frame(a0+n*(run-.35)-A(0,0,run*sl+.06),d,-n,A(0,0,1.)); block(m,(.2,0,-3.4),(L_-.2,.12,0.),'plaster',M=W0,tint=(.17,.155,.145),bev=.005)
    for x in np.arange(.2,L_,2.3): block(m,(x-.05,-.05,-3.4),(x+.05,.0,0.),'wood_dark',M=W0,bev=.005,tint=(.40,.42,.45))
    block(m,(.2,-.04,-.42),(L_-.2,.0,-.33),'wood_dark',M=W0,bev=.004,tint=(.40,.42,.45)); 
    for x0,x1,z0,z1 in ((1.0,2.3,-1.25,-.55),(3.1,4.2,-1.2,-.5),(5.0,6.6,-1.3,-.5)): block(m,(x0,-.02,z0),(x1,.02,z1),'wood_dark',M=W0,tint=(.22,.20,.19),bev=.004)
    g=[K.ray(x,y,18.) for x,y in ((208,1499),(264,1466),(378,1533))]; back=unit(K.ray(264,1466,20.)-g[1])*2.5      # small gable behind the tent
    for p,q in ((g[0],g[1]),(g[2],g[1])): e=(q-p)*A(1,1,1); P=np.array([[p-A(0,0,.03),q-A(0,0,.03)],[p+A(0,0,.06),q+A(0,0,.06)],[p+A(0,0,.06)+back,q+A(0,0,.06)+back]]); sheet_(m,P,'kawara',tint=(.15,.16,.18))
    sheet_(m,np.array([[g[0]-A(0,0,1.5)+back*.1,g[2]-A(0,0,1.5)+back*.1],[g[0]-A(0,0,.03)+back*.1,g[2]-A(0,0,.03)+back*.1]]),'plaster',tint=(.07,.075,.08)); out('house',m)
def tent():
    """market tent of green sheet, its eaves hanging in several layers"""
    m=Mesh(); R=np.random.default_rng(3); top=[(-60,1531,13.6),(95,1534,13.6),(150,1522,13.8),(205,1506,14.),(266,1488,14.2),(325,1516,13.9),(383,1545,13.6),(440,1572,13.3)]; eav=lambda x:1576+(x/378)*14
    Q=np.array([K.ray(x,y,d) for x,y,d in top]); E=np.array([K.ray(x,eav(x),12.4) for x,_,_ in top]); from scipy.interpolate import PchipInterpolator as PI; s=np.linspace(0,1,len(top)); u=np.linspace(0,1,90); Q,E=PI(s,Q)(u),PI(s,E)(u); v=np.linspace(0,1,24)[:,None,None]; P=E[None]*(1-v)+Q[None]*v; P[...,2]+=-.05*np.sin(np.pi*v[...,0])*(.6+.4*np.sin(u*9))+.010*np.sin(u*34+v[...,0]*3)*np.sin(np.pi*v[...,0]); sheet_(m,P,'qf_tent',tint=(.050,.33,.155))
    def strip(y0,y1,dist,tint,amp=.01,k=40):
        x=np.linspace(-60,440,120); A_=np.array([[K.ray(a,eav(a)+y,dist) for a in x] for y in (y1,(y0+y1)/2,y0)]); A_[...,1]-=amp*np.sin(np.linspace(0,k,120)+1.5*np.sin(np.linspace(0,9,120)))*np.array([1.,.6,.1])[:,None]; sheet_(m,A_,'qf_tent',tint=tint)
    strip(-1,4,12.38,(.02,.10,.06),0.); strip(4,16,12.42,(.040,.27,.15),.002,13); strip(15,21,12.40,(.02,.09,.06),0.); strip(20,31,12.5,(.036,.27,.19),.004,31); strip(30,54,12.55,(.060,.33,.29),.014,23); strip(53,58,12.5,(.015,.06,.05),0.); strip(57,65,12.6,(.05,.28,.24),.01)
    # dark stall under it with posts, boxes and hanging things
    a,b=K.ray(-80,1640,14.5),K.ray(460,1660,14.5); d=unit((b-a)*A(1,1,0)); n=A(-d[1],d[0],0.); F=frame(a*A(1,1,0)+A(0,0,-1.6),d,n,A(0,0,1.)); block(m,(-1,0,-1),(5,.05,1.75),'wood_dark',M=F,tint=(.25,.25,.28))
    for x in np.arange(-.3,4.,.42): h=R.uniform(.5,1.35); block(m,(x,-.5,-1),(x+R.uniform(.12,.34),-.2,h),('wood_dark','plaster','cloth_white','kawara')[R.integers(4)],M=F,tint=(.30,.27,.24) if R.random()<.7 else (.45,.25,.2),bev=.01)
    w_=[K.ray(x,y,11.) for x,y in ((-40,1449),(20,1456),(75,1459),(150,1458),(240,1452))]; tube(m,curve(np.array(w_),20),.0045,'iron',n=6,tint=(.8,.8,.8))
    for i in range(26): x=R.uniform(-.4,4.); h=R.uniform(.3,1.5); y=R.uniform(-.75,-.5); block(m,(x,y,h-R.uniform(.05,.25)),(x+R.uniform(.05,.22),y+.1,h),('plaster','cloth_white','wood_dark','paper','iron')[R.integers(5)],M=F,tint=tuple(R.uniform(.10,.75)*np.array([(1,.95,.9),(.9,.35,.3),(.5,.7,1.),(1.,.8,.4)][R.integers(4)])),bev=.006)
    for px in (28,172,300): q=K.ray(px,1640,12.5); tube(m,[q,q-A(0,0,2.2)],.022,'iron',n=8,tint=(1.1,1.2,1.3))
    out('qf_tent',m,'match/')
def lantern():
    """stone lantern with a broad low cap, open window: the green of the tent shows through"""
    c=K.ray(137,1530,8.8); z0=c[2]; 
    def f(p0):
        p=p0+np.stack([vn(p0,5+i,.25) for i in range(3)],-1)*.0025; x,y,z=p.T; z=z-z0; x,y=x-c[0],y-c[1]; an=np.radians(-8); x,y=x*np.cos(an)+y*np.sin(an),-x*np.sin(an)+y*np.cos(an); R=np.hypot(x,y); ax,ay=np.abs(x),np.abs(y); sq=lambda a,r:np.hypot(np.maximum(ax-a+r,0),np.maximum(ay-a+r,0))+np.minimum(np.maximum(ax-a+r,ay-a+r),0)-r
        m=np.maximum(ax,ay); cor=np.minimum(ax,ay)/np.maximum(m,1e-6); up=.040*np.clip(R/.43,0,1.1)**5*cor**2; zt=.006+.150*(1-sst(.120,.345,m))+.020*np.clip(1-(m/.2)**2,0,1)+up*.9; zb=-.010+.016*np.clip(1-m/.36,0,1)+up*.9; cap_=smax(smax((z-zt)*.72,(zb-z),.005),sq(.358,.05),.006)
        d=cap_; d=smin(d,np.maximum(sq(.136,.02),np.maximum(z-.02,-.300-z)),.008); win=np.maximum(ax-.070,np.maximum(z+.058,-.205-z)); win2=np.maximum(ay-.070,np.maximum(z+.058,-.205-z)); d=smax(d,-np.minimum(win,win2),.006); d=smax(d,-np.maximum(sq(.100,.02),np.maximum(z+.03,-.262-z)),.006)
        pl=smax(sq(.235,.03),np.maximum(z+.300,-.352-z),.010); d=smin(d,pl,.006); ta=np.maximum((R-np.interp(z,[-.72,-.56,-.47,-.41,-.355],[.128,.098,.106,.146,.212]))*.8,np.maximum(z+.365,-2.4-z)); d=smin(d,ta,.012); d=smin(d,np.maximum(R-.090,np.maximum(z+.5,-2.4-z)),.02)
        nk=np.maximum((R-np.interp(z,[.16,.185,.25,.268],[.128,.102,.100,.112]))*.85,np.maximum(z-.275,.13-z)); d=smin(d,nk,.012); q=np.stack([x,y,(z-.338)*1.22],-1); l=L(q); pol=np.arctan2(R,q[:,2]); d=smin(d,(l-.084*(1+.42*np.exp(-(pol/.27)**2)))*.85,.010); d=smin(d,np.hypot(R-.068,z-.282)-.016,.012); return d+.0015*vn(p0,9,.06)+.0008*vn(p0,10,.02)+.002*np.clip(vn(p0,11,.10)-1,0,1)
    v,t,n=mesh(f,c+A(-.48,-.48,-.75),c+A(.48,.48,.60),.008,60000); m=Mesh(); up=np.clip(n[:,2],0,1); a=np.clip(run(f,v+n*.03)/.03,0,1.2); boxuv(m,v,t,n,'gate_granite',tint=(.62+.55*up**.7)[:,None]*np.clip(a,.35,1)[:,None]*(1+.10*vn(v,3,.15)-.26*np.clip(vn(v*A(1,1,.5),4,.05)+.5*vn(v,6,.016)-.35,0,1))[:,None]*A(1,.985,.96)); out('lantern',m)
def crowns():
    """the trees of nature/crowns.py, their leaves a little less yellow, and foliage round the thin stem at the left edge"""
    L_=json.load(open(OUT+'/place_foxtree.json')); new={}
    for g in {e['geo'] for e in L_}:
        m=Mesh.load(GEO+'/%s.npz'%g)
        if 'leaf' in m.arrays():
            for t_ in m.b['leaf']['tint']: t_*=np.array((.84,.95,1.04) if '_l' not in g else (.90,.97,1.),'f4')
            new[g]='gateside/'+g.split('/')[1]; save(new[g],m)
    R=np.random.default_rng(12); src=[e for e in L_ if '_c' in e['geo'] or '_b' in e['geo']]; L_=[dict(e,geo=new.get(e['geo'],e['geo'])) for e in L_]
    for i in range(330):
        e=src[R.integers(len(src))]; x,y=R.uniform(-60,175),R.uniform(1275,1500); M=np.array(e['m'],float).reshape(3,4); M[:,3]=K.world(K.ray(x,y,R.uniform(39.5,43.))); M[:,:3]*=1.15; L_.append(dict(geo=new[e['geo']],m=[round(float(v),5) for v in M.ravel()]))
    return L_
if __name__=='__main__':
    house(); lantern(); q=[dict(geo=g,m=[round(float(x),5) for x in (K.M0@np.array(M))[:3].ravel()]) for g,M in T]; q+=crowns(); json.dump(q,open(OUT+'/place_gateside.json','w'),separators=(',',':')); print(len(q),'for good')
    T.clear(); tent(); json.dump(T,open(OUT+'/qf_things.json','w')); print(len(T),'by chance')
