from px import *
B=lambda x0,y0,x1,y1: box(x0,y0,x1,y1)
CABOPEN=None
def frame3(n,o,z,x): return '  frame %s = place(origin: [%.2f, %.2f, %.2f], z: [%.5f, %.5f, %.5f], x: [%.5f, %.5f, %.5f])\n'%(n,*o,*z,*x)
class View:
    """a slanted view direction for the lamps: points -> plane, rays -> surface"""
    def __init__(s,o,n,u):
        s.o=np.array(o,float); s.n=np.array(n,float)/np.linalg.norm(n); u=np.array(u,float); u-=s.n*(u@s.n); s.u=u/np.linalg.norm(u); s.v=np.cross(s.n,s.u)
    def to(s,P): P=np.asarray(P,float)-s.o; return np.stack([P@s.u,P@s.v],-1)
    def cast(s,us,vs):
        U,V=np.meshgrid(us,vs); O=s.o+U[...,None]*s.u+V[...,None]*s.v; return root(O-450*s.n,s.n,0,900,n=60)[::-1]
    def cutter(s,p,outside=False,mirror=False,note='outline',tol=.6):
        _c[0]+=1; k=_c[0]; m=np.array([-1,1,1.]) if mirror else np.ones(3); q=sc_(p,-1,1,origin=(0,0)) if mirror else p
        o=(s.o+450*s.n)*m; z=s.n*m; x=s.u*m*(-1 if mirror else 1)
        t='  // %s\n'%note+frame3('view_%d'%k,o,z,x)+'  sketch edge_%d_plan on view_%d { outline = %s }\n'%(k,k,path(q,tol))
        return t+'  edge_%d = cut(edge_%d_plan, %s)\n'%(k,k,'outside: true' if outside else 'depth: 900')
from lib import _c
def ringpoly(P): return poly(dense(np.asarray(P,float),[i==0 for i in range(len(P))],True,10))
HV=View((620,-1700,520),(.45,-.62,.64),(.8,.6,0))
setmode('front')
_h=[(467,-1868,418),(520,-1853,398),(580,-1833,389),(640,-1812,390),(688,-1788,394),(736,-1752,412),(757,-1733,449),(763,-1698,505),(750,-1655,572),(714,-1618,612),(655,-1574,645),(612,-1600,633),(580,-1655,605),(537,-1745,549),(500,-1822,487)]
HL=ringpoly(HV.to(_h))
TV=View((620,1700,650),(.38,.70,.60),(-.88,.475,0))
_t=[(473,1822,555),(480,1802,612),(500,1775,669),(527,1730,719),(585,1648,750),(650,1576,757),(695,1580,748),(722,1610,725),(753,1662,669),(763,1712,614),(757,1738,565),(735,1752,548),(610,1796,549)]
TL=ringpoly(TV.to(_t))
CENTW=lambda: halfpoly(fXZ(crom([(960,180),(973,250),(985,270),(990,281),(995,295),(999.5,307),(1003,320),(1007,330),(1010.5,338),(1012,380)],8)))
HOODWHITE=Polygon([(-374,-2000),(374,-2000),(580,-780),(600,-600),(-600,-600),(-580,-780)])
LOUV=tri_(tXY,"141.5,173* 226.5,156* 230.5,158.5* 224.5,193* 137.5,206.5*")
def both(p): return [p,sc_(p,-1,1,origin=(0,0))]
def hood():
    setmode('front'); ys=ctr(-1822,-690,42); XM=interp([-1822,-1760,-1650,-1500,-1300],[520,575,655,715,734]); R=symm(taper(np.linspace(0,1,16),ys,lambda y:min(XM(y),650)))
    pins=[Point(*tXY(p)).buffer(17) for p in ((131.5,171),(129,209))]; clips=[Point(*tXY((247.5,193.3))).buffer(15)]
    b=(skin(R)+'',cutm(TOP,both(LOUV.buffer(1)),note='louvre openings'))
    o=HOOD.buffer(-2); W=o.intersection(HOODWHITE)
    part('hood','ボンネット',WHITE,b[0]+out(TOP,big(W.buffer(-.45)),.4)+b[1]+HV.cutter(HL.buffer(2),note='room for the lamps')+HV.cutter(HL.buffer(2),mirror=True,note='same on the other side'))
    G=o.difference(HOODWHITE).intersection(B(0,-3000,2000,0))
    b=skin(taper(np.linspace(0,1,12),ys,XM,345.))+out(TOP,big(big(G).buffer(-.45)),.4)+HV.cutter(HL.buffer(2),note='room for the lamp')
    part('hood_side','ボンネット脇',GREEN,b)
    # louvre slats: each rises from 24 mm below the surface to flush
    L=[((141.5,173),(137.5,206.5)),((152,171),(149,204.5)),((163.5,168.8),(160,202.7)),((175,166.6),(172,200.8)),((187,164.2),(184,198.8)),((200,161.7),(196.8,196.8)),((229.5,158),(224.5,193))]
    b=''
    for i,(p,q) in enumerate(zip(L[:-1],L[1:])):
        a=resamp(tXY(np.array(p)),5); c=resamp(tXY(np.array(q)),5); e=(c-a); e/=np.linalg.norm(e,axis=1)[:,None]
        for w in (a,c): d=(w[-1]-w[0])/np.linalg.norm(w[-1]-w[0]); w[0]+=d*3; w[-1]-=d*3
        a=a+e*3; c=c-e*(2.5 if i==5 else -4); m=4; t=np.linspace(0,1,m)[:,None,None]; Q=a[None]*(1-t)+c[None]*t; S=on_top(Q[...,0],Q[...,1]); n=normal(S); d=np.interp(t[:,0,0],[0,1],[25,7. if i<5 else 1.])[:,None,None]
        S=S-n*d; S=orient(S[::-1]); b+='  // slat %d, rising to the rear\n  slat_%d = skin(%s, back: %s)\n'%(i+1,i+1,grid(S),grid(S-np.array([0,0,3.])))
    b+='  // side rails that carry the slats\n'
    for k,(p,q) in enumerate((((143,173),(228,157)),((139.5,205.5),(223,192.5)))):
        a=tXY(np.array([p,q])); a=resamp(a,8); s=on_top(a[:,0],a[:,1]); d=np.array([0,0,1.]); n=np.array([-(a[-1]-a[0])[1],(a[-1]-a[0])[0]]); n=n/np.linalg.norm(n)*(-1 if k else 1); off3=np.r_[n*4,0]
        top=s-[0,0,3]; bot=s-[0,0,34]; r=np.stack([top,bot]); b+='  rail_%d = skin(%s, back: %s)\n'%(k+1,grid(r if k else r[:,::-1]),grid((r+off3*(1)) if k else (r+off3)[:,::-1]))
    part('hood_louvre','ボンネットルーバー',WHITE,b)
    for k,((u,v,r),nm) in enumerate(zip([(131.5,171,17),(129,209,17),(247.5,193.3,14)],('外','内','後'))):
        p=on_top(*tXY((u,v))); n=normal(p[None])[0]
        part('hood_pin_%d'%(k+1),'ボンネットピン '+nm,TRIM,'  // quick-release pin, 3 mm proud of the hood\n'+frame3('pin_place',p+n*.8,n,(1,0,0))+'  sketch pin_plan on pin_place { outline = circle(d: %g) }\n  pin = extrude(pin_plan, 3)\n'%(2*r),'"1018 steel"','made by turn then coat')
FENDER=poly(sYZ(np.r_[[(100,581),(170,581),(170,612.4)],[(311.3,612.4)],crom([(311.3,612.4),(309.5,600),(307.3,582),(307,566),(308.8,553.5),(312,546.5),(317.5,541.5)],8)[1:],[(317.5,470),(100,470)]]))
GF=poly(sYZ(np.r_[crom([(100,622),(112,612),(125,598),(140,587),(150,577),(163,567),(178,558),(195,551),(207,547.5),(225,546),(245,549),(262,555.5),(280,559.5),(309,557.5),(330,556.8)],8),[(330,440),(100,440)]]))
def fender():
    setmode('front'); ys=np.r_[np.linspace(-1745,-1500,9)[:-1],np.linspace(-1500,-722,18)]
    R=fan_y(ys,lambda y:560 if y<-1600 else 640,310,34,430)
    inner=unary_union([HOOD,COWL,CABT,B(-620,-1500,620,-600)]).buffer(2.1)
    b=R; c=cut(SIDE,ARCHF,note='wheel arch')+cut(TOP,big(inner),note='room for the hood and cowl')+HV.cutter(HL.buffer(2),note='room for the lamp')
    splitcol('front_fender',{'':'フロントフェンダー','_lower':'フェンダー白部'},(b,c),[('',GREEN,GF),('_lower',WHITE,None)],FENDER.buffer(-2,join_style='mitre').difference(ARCHF.buffer(-30)),SIDE)
    # return panel between the fender's rear edge and the door
    e=resamp(sYZ(crom([(311.3,612.4),(309.5,600),(307.3,582),(307,566),(308.8,553.5),(312,546.5),(316,542.8)],8)),14)[::-1]; xo=on_side(e[:,0]-12,e[:,1])[:,0]-3; xi=Sdoor(e[:,0]+8,e[:,1])-14
    r=np.stack([np.stack([xo,e[:,0]+3,e[:,1]],-1),np.stack([(xo+xi)/2,e[:,0]+3,e[:,1]],-1),np.stack([xi,e[:,0]+3,e[:,1]],-1)],1)
    part('fender_return','フェンダー後端パネル',TRIM,'  // closes the step from the wide fender to the door\n  panel = skin(%s, back: %s)\n'%(grid(r),grid(r-[0,4,0])),made='made by layup')
BSIDE=Polygon([(-2200,60),(-1480,60),(-1480,498),(-1718,498),(-1718,900),(-2200,900)])
def bumper():
    setmode('front'); zs=np.array([134,170,215,260,295,318,332,345,358,372,386,400,414,430,450,475,500,525,550,580])
    end=poly(sYZ(np.r_[crom([(152.5,614.5),(149,620),(147.3,628),(147.8,643),(148,652)],6),[(148,680),(260,680),(260,612)]])).union(ARCHF)
    cuts=cut(SIDE,big(end.union(ARCHF.buffer(2))),note='wheel arch')+cut(TOP,HOOD.buffer(2),note='room for the hood')
    low=fXZ((0,369.5))[1]
    full=B(-1000,138,1000,640)
    RF=wrap_z(zs,True,-1470,24); 
    op=cutm(FRONT,[GRL]+both(DIN),700,'grille and side intakes')
    C=big(full.intersection(CENTW())); part('front_bumper','フロントバンパー',WHITE,skin(crop(RF,'xz',C))+out(FRONT,big(C.buffer(-.45)),.4)+out(SIDE,BSIDE.buffer(-2),note='edge toward the fender')+cuts+cut(FRONT,GRL,700,note='grille opening')+HV.cutter(HL.buffer(2))+HV.cutter(HL.buffer(2),mirror=True))
    R=wrap_z(zs,True,-1470,26,xmin=330)
    H=big(full.intersection(B(0,0,1000,900)).difference(CENTW()))
    pur=Polygon(np.r_[PURF,[(500,0),(1000,0)]]).buffer(0); pur=pur.intersection(B(526,0,1100,900)); gr=Polygon(np.r_[GRNF,[(530,0),(300,0),(300,900),(1000,900)]]).buffer(0)
    b=R; c=out(SIDE,BSIDE.buffer(-2),note='edge toward the fender')+cuts+cut(FRONT,DIN,700,note='side intake')+cut(FRONT,GRL,700,note='grille opening')+HV.cutter(HL.buffer(2))
    splitcol('front_bumper',{'_purple':'バンパー紫部','_green':'バンパー緑部','_side':'バンパー脇'},(b,c),[('_purple',PURPLE,pur),('_green',GREEN,gr),('_side',WHITE,None)],H,FRONT)
    # canard: thin blade that follows the lower corner
    t=np.linspace(0,1,15); cz=np.interp(t,[0,.2,.5,.8,1],[150,160,195,250,300]); yy=np.interp(t,[0,.3,.6,1],[-1880,-1790,-1690,-1605])
    p=on_side(yy,cz); n=normal(p); n[:,2]=0; n/=np.linalg.norm(n,axis=1)[:,None]; w=np.interp(t,[0,.12,.5,1],[6,26,34,20])[:,None]
    a=p+n*1.; c_=p+n*w; c_[:,0]=np.minimum(c_[:,0],936); r=np.stack([c_,(a+c_)/2,a]); 
    b='  // blade standing out from the bumper, 5 mm thick\n  blade = skin(%s, back: %s)\n'%(grid(r[::-1]),grid(r[::-1]-[0,0,5]))
    part('canard','カナード',PURPLE,b,made='made by layup then coat')
def splitter():
    P=np.array([(72,236),(72.4,215),(73.5,195),(75.5,170),(78,148),(83,130),(91,112.5),(99,98.5),(107,87),(113.5,81.5),(121,79.8),(135,79.3),(150,79.3),(162.5,79.3)],float)
    c=resamp(tXY(crom(P,10)),30); h=c; T=np.gradient(h,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; n=np.stack([-T[:,1],T[:,0]],-1); w=ss(450,926,h[:,0]); n=np.stack([h[:,0]*(1-.185*w),h[:,1]+170*(1-w)],-1)-h; n/=170.   # toward a smaller copy of the outline
    prof=[(170,112),(95,124),(38,139),(12,141),(2,136),(0,126),(7,104),(28,78),(60,62),(105,54),(170,52)]
    rows=[]
    for d,z in prof:
        q=h+n*d; q[:,0]=np.maximum(q[:,0],0); q[0,0]=0; rows.append(np.c_[q,np.full(len(q),z)])
    R=symm(np.array(rows)); inn=[]
    for (d,z) in prof:
        dd=min(d+6,170) ; zz=z-6 if z>126 or d>60 and z>90 else z+6 if d>5 and z<100 else z; q=h+n*dd; q[:,0]=np.maximum(q[:,0],0); q[0,0]=0; inn.append(np.c_[q,np.full(len(q),zz)])
    part('splitter','フロントスプリッター',DARK,'  // lip traced from the top and side views, open at the back\n  lip = skin(%s, back: %s)\n'%(grid(R),grid(symm(np.array(inn)))),made='made by layup')
def bars(poly_,pitch,bar,ang):
    """two sets of straight bars clipped to an outline"""
    x0,y0,x1,y1=poly_.bounds; c=((x0+x1)/2,(y0+y1)/2); L=np.hypot(x1-x0,y1-y0); S=[]
    for a in (ang,ang+90):
        l=[]
        for k in np.arange(-int(L/pitch/2)-1,int(L/pitch/2)+2):
            r=translate(box(-L,-bar/2,L,bar/2),0,k*pitch); r=translate(rotate(r,a,origin=(0,0)),*c).intersection(poly_)
            for q in (r.geoms if hasattr(r,'geoms') else [r]):
                if q.area>bar*bar*1.5 and q.geom_type=='Polygon': l.append(q)
        S.append(l)
    return S
def polytxt(p): return 'polygon([%s])'%', '.join(fmt(q) for q in list(p.simplify(.05).exterior.coords)[:-1])
def mesh(file,title,poly_,o,n,x,pitch,bar,ang,color=DARK,t=3):
    """o, n, x: origin, outward direction and x axis of the mesh plane. Bars stop in the middle of a 7 mm rim, and no faces share a plane."""
    poly_=big(poly_.buffer(-3).buffer(3)); A,B_=bars(big(poly_.buffer(-3.5)),pitch,bar,ang); o,n=np.array(o,float),np.array(n,float)
    b='  // planes of the two sets of bars, 1 mm into each other, and of the rim\n'+frame3('front_plane',o+n*.5,n,x)+frame3('back_plane',o-n*.5,n,x)+frame3('rim_plane',o+n*2,n,x)
    b+='  // first set of bars, then the crossing set\n  sketch across_plan on back_plane { bars = %s }\n  across = extrude(across_plan, %g)\n'%(' + '.join(polytxt(p) for p in A),t)
    b+='  sketch down_plan on front_plane { bars = %s }\n  down = extrude(down_plan, %g, down: true)\n'%(' + '.join(polytxt(p) for p in B_),t)
    b+='  // rim that ties the bars together\n  sketch rim_plan on rim_plane { rim = %s - %s }\n  rim = extrude(rim_plan, 4, down: true)\n'%(path(poly_,.6),path(big(poly_.buffer(-7)),.6))
    part(file,title,color,b,'"304 stainless"','made by "wire weaving" then coat')
def fitmesh(file,title,P,on,proj,d,pitch,bar,ang,grow=5):
    """mesh on the flat plane that best fits the surface behind an outline"""
    R=np.asarray(P.buffer(grow).exterior.coords)[:-1]; S=inward(on(R),d); o=S.mean(0); _,_,vt=np.linalg.svd(S-o); n=vt[2]; n=n if n@normal(S[:1])[0]>0 else -n
    if proj=='y':   # seen from the rear the mesh fills the opening exactly, and it lies behind the surface everywhere
        R0=on(R); A_=np.c_[R0[:,0],R0[:,2],0*R0[:,0]+1]; c_=np.linalg.lstsq(A_,R0[:,1],rcond=None)[0]; c_[2]-=(A_@c_-R0[:,1]).max()+9; S=np.stack([R0[:,0],A_@c_,R0[:,2]],-1)
        n=np.array([-c_[0],1,-c_[1]]); n/=np.linalg.norm(n); o=S.mean(0); print(file,'mesh depth behind the surface',np.round([(R0-S)[:,1].min(),(R0-S)[:,1].max()]))
    o=o-n*max(0,((S-o)@n).max()*.2)*(proj!='y'); x=np.cross([0,0,1.],n); x/=np.linalg.norm(x); v=np.cross(n,x); q=np.stack([(S-o)@x,(S-o)@v],-1)
    mesh(file,title,poly(q),o,n,x,pitch,bar,ang)
def frontmesh():
    g_=big(GRL.intersection(B(-413,137,413,297))).buffer(4); mesh('grille','フロントグリル',g_,(0,-1905,0),(0,-1,0),(1,0,0),26,3.4,0)
    setmode('front'); part('side_intake','サイドインテーク奥板',TRIM,skin(wrap_z(np.linspace(100,360,9),True,-1700,16,xmin=360),t=3,d=16)+out(FRONT,DIN.buffer(36).intersection(B(424,129,900,900))),ABS,INJ)
    b='  // upright beside the mesh, as drawn at each end of the grille\n  sketch post_plan on xz(1912) { outline = rect(9, 168, center: [%.1f, 217]) }\n  post = extrude(post_plan, 8)\n'%fXZ((1012,300))[0]; part('grille_post','グリル支柱',DARK,b,ABS,INJ)
def cowl():
    setmode('front'); a=curve(tXY,COWL_F,20); c=curve(tXY,WS_B,20); R=ribbon(a+(a-c)*.12,c+(c-a)*.12,6)
    part('cowl','カウルパネル',TRIM,skin(R,t=4,d=4)+out(TOP,COWL.buffer(-2).intersection(B(-680,-1100,680,-500))),ABS,INJ)
if __name__=='__main__':
    for n in sys.argv[1:] or ['hood','fender','bumper','splitter','frontmesh','cowl']: globals()[n]()
    print(DONE)
