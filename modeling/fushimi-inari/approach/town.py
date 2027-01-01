"""The row of shops and offices north of the gate court, the house beside the second torii, simple neighbours along the approach -> geo/approach/shop_*, town_*. House frame: middle of the plan, front -y"""
from houses import *
def plain(m,lo,hi,mat,bev=0,seg=0,M=None,skip='',**k): m.box(tuple(np.minimum(lo,hi)),tuple(np.maximum(lo,hi)),mat,M=M,**k)      # block without rounded edges, for houses far away
def light(on=True,_b={}):
    import houses,roofs,street
    for x in (houses,roofs,street,sys.modules[__name__]): _b.setdefault(x.__name__,x.block); x.block=plain if on else _b[x.__name__]
def panel(m,M,item,w,h,t=.05,wood='wood_dark',wt=WD): o=Mesh(); block(o,(-w/2-.03,-t,-.03),(w/2+.03,-.002,h+.03),wood,.006,tint=wt); sign(o,item,w,h,move(0,-t-.0045,0)); m.join(o,M)
def rail(m,M,w,h=.78,step=.15,wood='wood_dark',wt=WD):
    o=Mesh(); [block(o,(-w/2,-.035,z),(w/2,.035,z+.06),wood,.005,tint=wt) for z in (0,h-.06,h*.55)]; b=Mesh(); block(b,(-.018,-.018,.06),(.018,.018,h-.06),wood,.003,1,tint=wt); many(o,b,[move(x,0,0) for x in np.linspace(-w/2+.05,w/2-.05,max(3,int(w/step)))]); [block(o,(x-.05,-.05,-.05),(x+.05,.05,h+.08),wood,.006,tint=wt) for x in np.linspace(-w/2,w/2,max(2,round(w/1.9)+1))]; m.join(o,M)
def plot(x,n,R,kinds): return kinds[int(R.integers(len(kinds)))]
def machiya(W,D,seed=0,two=True,q=1.,wall=(1.,.97,.90),front=None,items=(0,0),wt=WD,wood='wood_dark',roof_t=(1,1,1),h1=2.95,h2=2.35,pitch=.40,low_roof=True,awn=None,red=False,side_low=.45,back=0.):
    """town house: open or latticed front, lean-to roof between the storeys, lattice and plaster above"""
    R=RNG(seed); m=Mesh(); S=sides(W,D); H=h1+h2 if two else h1+.25; n=max(3,round(W/1.97)); k=dict(wood=wood,wt=wt,tint=wall,q=q); fr=front or [plot(i,n,R,('shop','shop','glass','lattice','paper')) for i in range(n)]
    bays=[(1,[(f,0.,0. if f in('shop','glass','paper','board','shutter') else .28,1.,.80 if f!='shutter' else .84)],.28 if f=='lattice' else None) if f!='wall' else (1,[],side_low) for f in fr]; frame_wall(m,S[0],W,h1,bays,seed,base=.10,top=.20,**k)
    for s in (1,2,3):
        w=W if s==2 else D; nb=max(2,round(w/2.1)); frame_wall(m,S[s],w,h1,[(1,[('glass',.2,.32,.8,.82)] if R.random()<.35 else [],side_low) for _ in range(nb)],seed+s,base=.16,**k)
    if two:
        U=move(0,0,h1); nu=max(3,round(W/1.97)); frame_wall(m,U@S[0]@move(0,.02,0),W-.04,h2,[(1,[(('lattice','glass','paper')[int(R.integers(3))],.06,.20,.94,.86)]) for _ in range(nu)],seed+5,base=.06,top=.16,skirt=.05,**k)
        for s in (1,2,3): w=(W if s==2 else D)-.04; nb=max(2,round(w/2.1)); frame_wall(m,U@S[s]@move(0,.02,0),w,h2,[(1,[('glass',.25,.30,.75,.80)] if R.random()<.35 else []) for _ in range(nb)],seed+6+s,base=.06,skirt=.05,**k)
    gable_field(m,W-(.04 if two else 0),D,H,pitch,wt=wt,wood=wood,tint=wall); zt=gable(m,W,D,H,pitch,.75,.42,seed,q,tint=roof_t,wt=A(*wt)*1.1,wood=wood,drop=0.,rafters=q>.3)
    zf=h1 if two else h1-.02
    if two and low_roof: hood(m,S[0]@move(0,-.01,h1+.16),W+.3,1.05,seed+2,q,roof_t,.36)
    if red: block(m,(-W/2-.1,-D/2-.03,h1-.26),(W/2+.1,-D/2-.012,h1-.10),'shu_mid',.004); 
    if two and low_roof and q>.4: rail(m,S[0]@move(0,-.16,h1+.34),W-.3,.72,wt=A(*wt)*.8)
    return m,S,H,zt
def shop_row(k):
    """the named shops, each with its own front"""
    light()
    if k=='a':
        m,S,H,zt=machiya(9.0,8.2,21,True,.5,front=['shop','shop','glass','lattice'],red=True,wt=(.60,.54,.48)); F=S[0]; panel(m,F@move(-1.4,-.06,2.32),'board_0',3.2,.40); noren(m,F@move(-2.25,-.10,2.28),'noren_0',3.6,.62,1); awning(m,F@move(-2.2,-.10,2.66),4.4,1.25,.40,.22,(.95,.86,.66)); meter(m,S[1]@move(-2.5,0,1.75)); cooler(m,S[1]@move(1.2,-.05,-.02)); 
        block(m,(-4.4,-4.1,2.98),(4.4,4.0,3.00),'wood_dark')
    if k=='b':
        m,S,H,zt=machiya(8.1,7.6,33,True,.5,front=['lattice','shop','shop','board'],wall=(.92,.84,.68),wt=(.48,.44,.42),h1=2.85,h2=2.2); F=S[0]; panel(m,F@move(.2,-.06,2.25),'board_1',3.2,.40); noren(m,F@move(-.0,-.10,2.20),'noren_1',3.5,.60,2); meter(m,S[3]@move(2.4,0,1.75)); cooler(m,F@move(3.3,-.12,0))
    if k=='c':
        m,S,H,zt=machiya(12.2,8.6,47,True,.5,front=['glass','glass','wall','shop','shop','glass'],wall=(1.05,1.04,1.02),wt=(.42,.38,.36),h1=3.05,h2=2.35,red=True); F=S[0]; panel(m,F@move(2.,-.06,2.42),'board_2',3.2,.40); noren(m,F@move(2.,-.10,2.35),'noren_3',3.7,.60,3); awning(m,F@move(-4.0,-.1,2.66),3.8,1.15,.36,.2,(.62,.80,.66))
    if k=='d':
        m,S,H,zt=machiya(12.0,7.8,59,False,.5,front=['shutter','shop','shop','shop','board','board'],wall=(.95,.88,.74),h1=3.0,pitch=.36); F=S[0]; panel(m,F@move(-1.5,-.06,2.42),'board_3',3.2,.40); noren(m,F@move(-1.5,-.10,2.36),'noren_2',3.7,.58,4); awning(m,F@move(-4.4,-.1,2.72),3.0,1.15,.36,.2,(.55,.82,.70))
    if k=='e':      # house with a garden beside the second torii: latticed, quiet
        m,S,H,zt=machiya(15.5,9.0,71,True,.5,front=['wall','lattice','glass','glass','glass','lattice','wall','board'],wall=(1.02,1.,.96),wt=(.50,.45,.42),h1=3.0,h2=2.4); meter(m,S[1]@move(2.5,0,1.75)); cooler(m,S[1]@move(-1.2,-.05,0)); [cooler(m,S[3]@move(x,-.05,0)) for x in (-2.,1.5)]
    light(False); return m
def office(W,D,storeys,seed=0,wall=(.80,.78,.74),h=3.1,q=1.,mat='plaster',tile=False):
    """plain concrete or tiled house with aluminium windows, flat roof with a parapet"""
    R=RNG(seed); m=Mesh(); S=sides(W,D); H=storeys*h; AL=(4.2,4.2,4.1)
    for s in range(4):
        w=W if s%2==0 else D; nb=max(2,round(w/2.7)); holes=[]; wins=[]
        for i in range(storeys):
            for j in range(nb):
                if R.random()<(.80 if s==0 else .45): c=-w/2+(j+.5)*w/nb; ww=min(1.7,w/nb*.72); z=i*h+(.85 if i or s else .15); hh=1.25 if i or s else 2.05; wins.append((c-ww/2,z,c+ww/2,z+hh))
        infill(m,S[s]@move(0,0,0),w,H+.55,wins,mat,.14,wall)
        for a in wins: opening(m,S[s]@move(0,.09,0),*a,'glass',seed+s,wood='iron',wt=AL); q_=Mesh(); block(q_,(a[0]-.05,-.05,a[1]-.045),(a[2]+.05,.12,a[1]),'iron',.004,1,tint=AL); m.join(q_,S[s])
        for i in range(1,storeys+1): q_=Mesh(); block(q_,(-w/2-.02,-.025,i*h-.10),(w/2+.02,.02,i*h+.04),mat,.006,1,tint=A(*wall)*.94); m.join(q_,S[s])
        q_=Mesh(); block(q_,(-w/2-.06,-.06,H+.55),(w/2+.06,.20,H+.62),'concrete_old',.012,tint=(.9,.9,.88)); block(q_,(-w/2-.01,-.02,-.3),(w/2+.01,.02,.22),'concrete_old',.006,tint=(.62,.62,.60)); m.join(q_,S[s])
    m.add('solid',[(-W/2,-D/2,H),(W/2,-D/2,H),(W/2,D/2,H),(-W/2,D/2,H)],[(0,1,2),(0,2,3)],[(0,0),(W,0),(W,D),(0,D)],'concrete_old',nrm=(0,0,1),tint=(.5,.52,.5)); [cooler(m,place((R.uniform(-W*.3,W*.3),R.uniform(-D*.2,D*.3),H),R.choice([0,math.pi/2]))) for _ in range(3)]; tube(m,[(W/2-.25,-D/2-.05,H+.1),(W/2-.25,-D/2-.05,0)],.045,'plaster',n=10,tint=A(*wall)*.8); return m
WEST=[(-142.1,.9,19.1,6.8,0,3,'o',(.46,.47,.48)),(-125.3,1.0,13.8,7.1,1,2,'m',None),(-106.3,15.8,14.,12.5,1,1,'m',None),(-95.7,3.8,7.6,9.8,3,1,'m',None),(-110.9,25.4,22.1,9.,2,2,'m',None),(-128.2,21.7,10.8,13.9,0,2,'m',None),(-146.3,24.6,14.1,7.7,1,2,'o',(.72,.70,.64)),(-107.6,34.7,13.8,7.2,-1,2,'m',None),(-118.4,43.8,6.3,22.9,1,3,'o',(.80,.79,.76)),(-133.8,32.7,8.2,4.3,0,2,'m',None),(-137.6,-45.3,19.2,14.,181,2,'o',(.70,.66,.58)),(-142.7,-51.6,12.8,5.3,181,3,'o',(.62,.60,.58))]
NORTH=[(-40.5,30.8,19.8,15.8,23,2,'o',(.86,.84,.78)),(-43.7,41.,11.4,6.,21,1,'m',None),(-34.5,61.,8.,13.1,27,2,'m',None),(32.5,39.5,9.2,10.5,7,1,'m',None),(29.4,59.6,12.4,24.,2,2,'m',None),(11.,49.,18.,8.,4,1,'m',None),(-8.,46.5,11.,7.,4,1,'m',None)]
SOUTH=[(-2.1,-30.5,14.6,9.8,175,1,'m',None),(11.2,-20.5,4.5,4.3,-6,1,'m',None),(14.8,-44.,7.2,12.1,-5,1,'m',None),(8.2,-69.5,18.,8.3,177,1,'m',None),(14.8,-59.3,9.4,10.1,-6,1,'m',None)]
WEST_O=(-205.,0.)
def town(L,seed,q=.3,at=(0.,0.)):
    """simple houses at their real places, in world metres around the point `at` (the loader leaves out what is far from its own origin)"""
    light(); m=Mesh(); R=RNG(seed)
    for i,(x,y,W,D,yaw,st,k,c) in enumerate(L):
        z=min(gz(*[float(v[0]) for v in uv((x+a*W*.4,y+b*D*.4))]) for a in (-1,1) for b in (-1,1)); M=place((x-at[0],y-at[1],z+.08-BASE),math.radians(yaw)); t=R.uniform(.88,1.05); h=office(W,D,st,seed+i,c) if k=='o' else machiya(W,min(D,10.),seed+i*13,st>1,q,wall=((1.02,1.,.96),(.93,.85,.70),(.80,.72,.58))[int(R.integers(3))],wt=A(.50,.45,.42)*R.uniform(.8,1.3),roof_t=(t,t*1.01,t*1.03),low_roof=True,h1=2.9 if st>1 else 2.75,h2=2.25,front=['glass' if R.random()<.5 else ('lattice','wall','board','paper')[int(R.integers(4))] for _ in range(max(3,round(W/1.97)))])[0]; m.join(h,M)
    light(False); return m
def parking():
    """ground of the car park in the south and of the cleared plots in the north, its rail fence"""
    m=Mesh(); R=RNG(5)
    def field(u0,u1,v0,v1,mat,tint,dz=.09,st=1.,skipf=None):
        u=np.arange(u0,u1+.01,st); v=np.arange(v0,v1+.01,st); U,V=np.meshgrid(u,v); Z=ground(np.stack([O[0]+E_[0]*U+N_[0]*V,O[1]+E_[1]*U+N_[1]*V],-1).reshape(-1,2)).reshape(U.shape)-BASE+dz; P=np.stack([-V,U,Z],-1)[::-1]; N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); 
        if N[...,2].mean()<0: P=P[:,::-1]
        skin(m,P,mat,uv=np.stack([P[...,0],P[...,1]],-1),tint=tint)
    field(-60,-17.4,-62,-17.4,'concrete_old',(.30,.30,.31)); field(-95,-60,-62,-22,'concrete_old',(.34,.34,.35),st=2.); field(-90,-52,24,62,'gravel_white',(.85,.84,.8),st=2.); field(-20,48,23,33.5,'concrete_old',(.62,.60,.56),.10,.5); field(-36,-26.6,12.45,27.,'concrete_old',(.60,.58,.54),.10,.5); field(-34,-20,26.9,33.,'concrete_old',(.60,.58,.54),.11,.5); field(-26.7,-14.35,19.85,27.,'concrete_old',(.60,.58,.54),.105,.5)
    W=(3.2,3.2,3.1)
    for a in range(2):      # white lines of the places
        for i in range(15): u=-58+i*2.6; v=-27-a*17.; p=[(-v,u),(-v+5.,u),(-v+5.,u+.11),(-v,u+.11)]; z=[gz(y,-x)-BASE+.096 for x,y in p]; f=A(*[(x,y,zz) for (x,y),zz in zip(p,z)]); m.quad('solid',f,'plaster',tint=(.8,.8,.78),size=(0,1.5))
    return m
if __name__=='__main__':
    T=dict(storehouse=storehouse,garden_wall=garden_wall,wall_white=lambda:garden_wall(3.6,5,1.95,stone=.78),base_south=base_south,parking=parking,town_west=lambda:town(WEST,300,at=WEST_O),town_north=lambda:town(NORTH,400),town_south=lambda:town(SOUTH,500),**{'shop_'+k:(lambda k=k:shop_row(k)) for k in 'abcde'})
    for n,f in T.items():
        if len(sys.argv)<2 or any(a==n or a.endswith('*') and n.startswith(a[:-1]) for a in sys.argv[1:]):
            SPOTS.clear(); m=f(); done(n,m)
            if n=='base_south': json.dump(SPOTS,open(GEO+'/approach/%s_spots.json'%n,'w'))
