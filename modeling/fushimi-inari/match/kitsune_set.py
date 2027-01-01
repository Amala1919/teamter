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
    m=Mesh(); a,b=K.ray(52,1386,30.),K.ray(430,1414,30.4); b[2]=a[2]-.10; d=unit(b-a); n=unit(A(d[1],-d[0],0.)); a0=a-d*.0; L_=11.; run=1.45; sl=.47; c=.235; pw=.265; nu=int(L_/pw*9); nv=int(run*1.1/c)
    for j in range(nv):
        s0,s1=j*c*.905,(j+1)*c*.905+.02; u=np.linspace(0,L_,nu+1); w=(u/pw)%1; h=.017*np.where(w<.72,-np.sin(np.pi*w/.72)*.75,np.sin(np.pi*(w-.72)/.28)*.9); P=[]
        for s,o in ((s1,.011),(s1,.003),(s0,.0)): P.append(a0+d*u[:,None]+n*s+A(0,0,1.)*(-s*sl+h+o)[:,None]+A(0,0,1.)*(.006*np.sin(u*1.7+j))[:,None])
        skin(m,np.array(P),'kawara',tint=(.44+.06*np.sin(j*2.1),.46,.50))
    for k,(h,w) in enumerate(((.02,.13),(.07,.11))): block(m,(0,-w,-.02+h-.055),(L_,w,h),'kawara',bev=.01,M=frame(a0+A(0,0,.02),d,-n,A(0,0,1.)),tint=(.8,.8,.82))
    tube(m,[a0+A(0,0,.085),a0+d*L_+A(0,0,.085)],.050,'kawara',n=12,tint=(1.,.95,.88)); e=a0+n*run*.97-A(0,0,run*.97*sl+.07); block(m,(0,-.03,-.10),(L_,.0,0.),'wood_dark',M=frame(e,d,-n,A(0,0,1.)),bev=.004,tint=(.35,.36,.38))
    W0=frame(a0+n*(run-.35)-A(0,0,run*sl+.06),d,-n,A(0,0,1.)); block(m,(.2,0,-3.4),(L_-.2,.12,0.),'plaster',M=W0,tint=(.17,.155,.145),bev=.005)
    for x in np.arange(.2,L_,.92): block(m,(x-.05,-.05,-3.4),(x+.05,.0,0.),'wood_dark',M=W0,bev=.005,tint=(.40,.42,.45))
    block(m,(.2,-.04,-.42),(L_-.2,.0,-.33),'wood_dark',M=W0,bev=.004,tint=(.40,.42,.45)); 
    for x0,x1,z0,z1 in ((1.0,2.3,-1.25,-.55),(3.1,4.2,-1.2,-.5),(5.0,6.6,-1.3,-.5)): block(m,(x0,-.02,z0),(x1,.02,z1),'wood_dark',M=W0,tint=(.22,.20,.19),bev=.004)
    g=[K.ray(x,y,18.) for x,y in ((208,1499),(264,1466),(378,1533))]; back=unit(K.ray(264,1466,20.)-g[1])*2.5      # small gable behind the tent
    for p,q in ((g[0],g[1]),(g[2],g[1])): e=(q-p)*A(1,1,1); P=np.array([[p-A(0,0,.03),q-A(0,0,.03)],[p+A(0,0,.06),q+A(0,0,.06)],[p+A(0,0,.06)+back,q+A(0,0,.06)+back]]); sheet_(m,P,'kawara',tint=(.21,.23,.26))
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
    for px in (28,172,300): q=K.ray(px,1640,12.5); tube(m,[q,q-A(0,0,2.2)],.022,'iron',n=8,tint=(1.1,1.2,1.3))
    out('qf_tent',m,'match/')
def lantern():
    """stone lantern with a broad low cap, open window: the green of the tent shows through"""
    c=K.ray(137,1530,8.8); z0=c[2]; 
    def f(p0):
        p=p0+np.stack([vn(p0,5+i,.25) for i in range(3)],-1)*.0025; x,y,z=p.T; z=z-z0; x,y=x-c[0],y-c[1]; an=np.radians(-8); x,y=x*np.cos(an)+y*np.sin(an),-x*np.sin(an)+y*np.cos(an); R=np.hypot(x,y); ax,ay=np.abs(x),np.abs(y); sq=lambda a,r:np.hypot(np.maximum(ax-a+r,0),np.maximum(ay-a+r,0))+np.minimum(np.maximum(ax-a+r,ay-a+r),0)-r
        m=np.maximum(ax,ay); cor=np.minimum(ax,ay)/np.maximum(m,1e-6); up=.040*np.clip(R/.43,0,1.1)**5*cor**2; zt=.016+.150*(1-sst(.155,.350,m))+.020*np.clip(1-(m/.2)**2,0,1)+up; zb=-.016+up*.95; cap_=smax(smax((z-zt)*.72,(zb-z),.008),sq(.352,.07),.010)
        d=cap_; d=smin(d,np.maximum(sq(.136,.02),np.maximum(z-.02,-.300-z)),.008); win=np.maximum(ax-.070,np.maximum(z+.058,-.205-z)); win2=np.maximum(ay-.070,np.maximum(z+.058,-.205-z)); d=smax(d,-np.minimum(win,win2),.006); d=smax(d,-np.maximum(sq(.100,.02),np.maximum(z+.03,-.262-z)),.006)
        pl=smax(sq(.235,.03),np.maximum(z+.300,-.352-z),.010); d=smin(d,pl,.006); ta=np.maximum((R-np.interp(z,[-.62,-.50,-.44,-.37],[.118,.122,.145,.190]))*.8,np.maximum(z+.365,-2.4-z)); d=smin(d,ta,.012); d=smin(d,np.maximum(R-.120,np.maximum(z+.5,-2.4-z)),.02)
        nk=np.maximum((R-np.interp(z,[.16,.185,.25,.268],[.128,.102,.100,.112]))*.85,np.maximum(z-.275,.13-z)); d=smin(d,nk,.012); q=np.stack([x,y,(z-.338)*1.22],-1); l=L(q); pol=np.arctan2(R,q[:,2]); d=smin(d,(l-.084*(1+.42*np.exp(-(pol/.27)**2)))*.85,.010); d=smin(d,np.hypot(R-.068,z-.282)-.016,.012); return d+.0015*vn(p0,9,.06)+.0008*vn(p0,10,.02)+.002*np.clip(vn(p0,11,.10)-1,0,1)
    v,t,n=mesh(f,c+A(-.48,-.48,-.75),c+A(.48,.48,.60),.008,60000); m=Mesh(); up=np.clip(n[:,2],0,1); a=np.clip(run(f,v+n*.03)/.03,0,1.2); boxuv(m,v,t,n,'gate_granite',tint=(.62+.55*up**.7)[:,None]*np.clip(a,.35,1)[:,None]*(1+.10*vn(v,3,.15)-.26*np.clip(vn(v*A(1,1,.5),4,.05)+.5*vn(v,6,.016)-.35,0,1))[:,None]*A(1,.985,.96)); out('lantern',m)
def clump(name,seed,flat,mat,n=5600,r=1.,leaf=.036):
    """a rounded tuft of foliage: small leaves on and just under the skin of a lumpy ball, thinner below"""
    R=np.random.default_rng(seed); d=unit(R.normal(0,1,(n,3))); d[:,2]=np.where(d[:,2]<-.35,-d[:,2],d[:,2]); rad=r*(.74+.22*vn(d,seed+1,.50)+.16*vn(d,seed+2,.20))*(1-np.abs(R.normal(0,.20,n)))*np.where(R.random(n)<.01,1.08,1.); c=d*rad[:,None]*A(1,1,flat); nn=unit(d+R.normal(0,.55,(n,3))+A(0,0,.30)); t=unit(np.cross(nn,R.normal(0,1,(n,3)))); b=np.cross(nn,t); l=leaf*R.uniform(.7,1.3,n)[:,None]; P=np.stack([c-t*l,c+b*l*.66+nn*l*.10,c+t*l,c-b*l*.66+nn*l*.10],1).reshape(-1,3); q=np.arange(n)[:,None]*4; T_=np.r_[q+A(0,2,1).astype(int),q+A(0,3,2).astype(int)]; f=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]); w=(f*np.repeat(nn,1,0)[T_[:,0]//4]).sum(1)<0; T_[w]=T_[w][:,::-1]; N=np.repeat(unit(nn*.75+d*.75+A(0,0,.15)),4,0)
    m=Mesh(); m.add('leaf',P,T_,np.tile([[0,.5],[.5,0],[1,.5],[.5,1.]],(n,1)),mat,nrm=N,tint=np.repeat(R.uniform(.75,1.25,(n,1)),4,0)*np.ones(3)); a=np.linspace(-np.pi/2,np.pi/2,7); lathe(m,[(.42*r*np.cos(x),.42*r*flat*np.sin(x)) for x in a],'bark_kusu',n=10,crease=90,tint=(.25,.3,.2)); save('gateside/'+name,m)
HOLES=((200,1264,9,7),(216,1289,6,9),(176,1287,8,5),(152,1267,5,4),(22,1297,7,6),(122,1242,3,3),(238,1300,4,5))      # where sky shows through the leaves: x, y, half width, half height in pixels
def crown(name,poly,dist,deep,r,gap,seed,flat=.8,nv=3,keep=1.):
    """fills an outline seen by the camera with tufts on a vaulted surface"""
    import shapely; R=np.random.default_rng(seed); px=np.hypot(*(np.diff(K.see([K.ray(300,1200,dist),K.ray(300,1200,dist)+A(1,0,0)]),axis=0)[0])); g=shapely.Polygon(poly).buffer(5 if dist>45 else 3); inn=g.buffer(-r*px*.72); x0,y0,x1,y1=g.bounds; L_=[]
    e=inn.exterior if inn.geom_type=='Polygon' else max(inn.geoms,key=lambda q:q.area).exterior; L_+=[e.interpolate(s).coords[0] for s in np.arange(0,e.length,gap*px*.62)]
    for _ in range(6000):
        p=(R.uniform(x0,x1),R.uniform(y0,y1))
        if shapely.contains_xy(inn,*p) and min(np.hypot(p[0]-a,p[1]-b) for a,b in L_)>gap*px*.66: L_.append(p)
    c=g.centroid; half=max(x1-x0,y1-y0)/2; ne=int(len(np.arange(0,e.length,gap*px*.62)))
    for n_,p in enumerate(L_):
        if any(((p[0]-a)/(w_+r*px*.34))**2+((p[1]-b)/(h_+r*px*.30))**2<1 for a,b,w_,h_ in HOLES): continue
        if R.random()>keep: continue
        q=np.hypot(p[0]-c.x,(p[1]-c.y))/half; d=dist-deep*np.sqrt(max(0,1-min(q,1)**2))+R.normal(0,.55); w=K.ray(p[0]+R.normal(0,3),p[1]+R.normal(0,3),d); s=r*R.choice([.62,.85,1.1,1.35] if n_>=ne else [.55,.7,.85])*R.uniform(.9,1.1); T.append(('gateside/%s_%d'%(name,R.integers(nv)),(place(w,R.uniform(0,6.28))@turn('x',R.normal(0,8))@np.diag([s,s,s,1.])).tolist()))
    print(name,len(L_),'tufts')
def boughs():
    """stem and main limbs of the camphor, seen only through its gaps"""
    m=Mesh(); J=lambda *q:np.array([K.ray(x,y,d) for x,y,d in q])
    for q,r0,r1 in ((((318,1470,55.),(312,1390,55.),(292,1310,55.),(262,1230,55.),(238,1160,55.),(214,1100,55.)),.42,.05),(((300,1340,55.),(252,1290,54.6),(206,1262,54.4),(150,1236,54.),(96,1206,54.)),.20,.03),(((306,1370,55.),(250,1326,54.5),(186,1300,54.),(120,1296,53.6)),.17,.03),(((296,1320,55.),(338,1240,55.),(392,1170,55.),(430,1110,55.)),.26,.04),(((262,1230,55.),(206,1196,54.6),(160,1140,54.4)),.10,.02),(((252,1290,54.6),(222,1306,54.5),(206,1330,54.4)),.05,.02)):
        p=curve(J(*q),24); p=p+.05*np.stack([vn(p,7+i,.8) for i in range(3)],-1); tube(m,p,np.linspace(r0,r1,24),'bark_kusu',n=10,tint=(.45,.45,.42))
    out('boughs',m)
def trees():
    boughs()
    for i in range(3): clump('clump_d_%d'%i,40+i,.86,'far_dark'); clump('clump_l_%d'%i,50+i,.62,'far_light',4600,leaf=.038)
    crown('clump_d',[(-60,1210),(8,1172),(28,1122),(58,1086),(100,1054),(160,1038),(232,1036),(256,1022),(292,1029),(330,1017),(366,1020),(402,1046),(434,1060),(472,1084),(502,1116),(522,1136),(556,1141),(590,1170),(600,1300),(560,1460),(-60,1460)],57.,6.5,.92,.86,7)
    crown('clump_d',[(22,1186),(44,1130),(108,1072),(170,1052),(250,1046),(330,1034),(392,1050),(450,1078),(500,1122),(560,1166),(575,1230),(560,1460),(22,1460)],58.5,3.,.95,.62,17)
    crown('clump_d',[(190,1290),(300,1275),(420,1290),(520,1310),(560,1480),(190,1480)],50.,2.,.80,.80,8); crown('clump_d',[(-60,1330),(60,1345),(120,1380),(70,1480),(60,1620),(-60,1620)],40.,1.5,.60,.62,9)
    crown('clump_l',[(-60,1166),(40,1168),(118,1172),(168,1192),(203,1216),(200,1252),(172,1290),(150,1318),(96,1342),(-60,1346)],38.,2.6,.50,.48,10)
def leaves():
    f=TEX+'/leaves.json'; J=json.load(open(f))
    if any(J.get(k)!=v for k,v in FAR.items()): J.update(FAR); json.dump(J,open(f+'.tmp','w'),indent=0); os.replace(f+'.tmp',f)
if __name__=='__main__':
    leaves(); house(); lantern(); trees(); q=[dict(geo=g,m=[round(float(x),5) for x in (K.M0@np.array(M))[:3].ravel()]) for g,M in T]; json.dump(q,open(OUT+'/place_gateside.json','w')); print(len(q),'for good')
    T.clear(); tent(); json.dump(T,open(OUT+'/qf_things.json','w')); print(len(T),'by chance')
