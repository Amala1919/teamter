"""What lay at the fork by chance on the day of photograph 07: a strip of cedar leaning on the front post, single leaves and pebbles -> geo/match/day_*.npz, out/fork_day.json"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_,H_+'/site',H_+'/match',H_+'/stone',H_+'/props',H_+'/halls']
from kit import *; import p07; from p07_posts import tangent; from p07_rows import Torii,yb; import importlib.util as _u; _s=_u.spec_from_file_location('sitefork',H_+'/site/fork.py'); SF=_u.module_from_spec(_s); _s.loader.exec_module(SF)
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union; import shapely
V=np.array(json.load(open(H_+'/match/fork.json'))['v']); ROWS=json.load(open(H_+'/match/fork_rows.json')); CAM=p07.parts(V)[0]; zz=SF.plane; G=SF.G; W=SF.W; LW,RW=SF.way('LEFT'),SF.way('RIGHT')
on=lambda x,y,z=None:CAM.on(x,y,z if z is not None else (lambda a,b:float(zz(a,b))))      # the point of the ground that stands at a pixel of the photograph
have=lambda a,b:a if os.path.exists(TEX+'/%s_a.jpg'%a) else b
def heal(m): import wood; wood.heal(m)
def board():
    """a strip of cedar with ink lettering, leaning on the front post"""
    a,b=on(164.5,674),on(160,672); w,h=.052,.355; m=Mesh(); block(m,(-w/2,-.005,0),(w/2,.005,h),'wood_hinoki',.0012,tint=(.36,.30,.23))
    import pc
    for s_,x_,z1,w_,dz in (('奥社奉拝所　百二十米',w*.17,h-.022,.0135,1.35),('右側通行',-w*.24,h-.060,.0125,1.5),('昭和五十年',-w*.24,h-.190,.0095,1.35)):      # brush writing, small
        g_,_=pc.text(s_.replace('　','|'),w_,top=z1,pitch=dz,rough=1.5); R_=np.random.default_rng(len(s_))
        for T_ in tris(shapely.affinity.translate(g_,x_,0)): m.add('solid',np.c_[T_[:,0],np.full(3,-.0056),T_[:,1]],[(0,1,2)],T_,'sumi_foot',nrm=(0,-1,0),tint=(1.3,1.2,1.1))
    q=Mesh(); q.join(m,move(float(a[0]),float(a[1])-.01,float(zz(a[0],a[1]))-.012)@turn('z',math.degrees(math.atan2(a[0],-a[1]))+180+0)@turn('y',7.5)@turn('x',-9)); return q
LEAFS=[(219,695,13,20,'y'),(222,808,14,70,'y'),(893,677,13,160,'y'),(907,679,10,20,'y'),(1256,779,15,10,'y'),(580,772,11,5,'o'),(557,828,13,10,'o'),(1004,788,18,-15,'o'),(1000,695,7,10,'b'),(755,732,13,10,'t'),(1012,725,15,0,'t'),(317,703,18,-4,'p'),(140,700,12,20,'p'),(650,672,9,35,'y'),(675,669,9,80,'y'),(595,702,10,10,'t'),(985,640,9,80,'r'),(385,573,8,60,'o'),(430,686,9,0,'t'),(790,664,12,0,'o'),(848,704,9,0,'o'),(310,842,10,15,'b'),(715,834,9,0,'o'),(246,742,8,70,'t'),(183,697,13,10,'t'),(700,652,14,30,'t'),(630,662,11,0,'p'),(470,652,8,5,'t'),(1075,720,9,10,'t'),(1130,795,14,30,'p'),(1118,818,15,10,'t'),(1150,815,17,20,'t'),(1085,752,14,-50,'p'),(1092,764,12,60,'t'),(170,786,21,35,'p'),(166,797,10,0,'p'),(162,808,18,10,'t'),(155,838,12,15,'t'),(120,848,15,30,'o'),(95,836,10,60,'t'),(150,735,15,15,'t'),(172,745,17,20,'o'),(178,758,16,35,'t'),(188,738,13,0,'b'),(1145,838,13,-20,'o'),(1160,832,15,10,'t'),(1098,742,13,15,'t'),(1120,740,12,60,'b')]
STONE_=[(246,842,9),(263,845,8),(272,835,7),(130,809,7),(262,752,8),(140,758,6),(1128,834,10),(1125,808,9),(1163,840,8),(1158,836,6),(1246,841,11),(1235,845,7),(1107,754,8),(1142,800,6),(1180,843,6),(60,849,14),(1055,677,9),(1104,676,13),(178,750,6),(192,750,7)]
def litter():
    """the single leaves and pebbles that one sees in the photograph, at their places"""
    R=np.random.default_rng(61); m=Mesh(); col=dict(y=('dry_ochre',(2.1,2.0,.55)),o=('dry_ochre',(1.7,.95,.55)),t=('dry_tan',(1.25,1.2,1.15)),p=('dry_pale',(1.15,1.15,1.15)),b=('dry_brown',(1.1,1.1,1.1)),r=('dry_red',(1.6,.9,.9))); soil=lambda x,y:(y>728 and (x<205 or x>1062))
    for x,y,px,an,c in LEAFS:
        p=on(x,y); d=float((p-CAM.p)@CAM.f); l=px*d/CAM.F*1.15; w=l*R.uniform(.36,.50); a=math.radians(an+R.uniform(-15,15)+180*(R.random()<.5)); v=np.linspace(0,1,9); u=np.array([-1,-.5,0,.5,1.]); hw=np.interp(v,[0,.08,.25,.48,.72,.9,1],[.04,.35,.80,1.,.78,.35,.0])*w/2; cu=R.uniform(.15,.6)*R.choice([-1,1],p=(.3,.7)); ar=R.uniform(-.2,.5); X=u[None]*hw[:,None]; Y=np.broadcast_to((v[:,None]-.5)*l,X.shape); Z=cu*np.abs(u)[None]*hw[:,None]+ar*((v[:,None]-.5)**2)*l*1.2+.0008*np.sin(v[:,None]*17+u[None]*2); Z=Z-Z.min()+.0012; P=np.stack([X*math.cos(a)-Y*math.sin(a)+p[0],X*math.sin(a)+Y*math.cos(a)+p[1],Z],-1); g=zz(P[...,0],P[...,1])-(.026 if soil(x,y) else .001); P[...,2]+=g; mt,tn=col[c]; skin(m,P,mt,bucket='leaf',uv=np.stack([np.broadcast_to(u*.5+.5,X.shape),np.broadcast_to(v[:,None],X.shape)],-1),tint=tuple(np.array(tn)*R.uniform(.85,1.1)))
    for x,y,px in [q for q in STONE_ if not soil(q[0],q[1]) and q[1]<700]:
        p=on(x,y); d=float((p-CAM.p)@CAM.f); r=px*d/CAM.F*.62; n,k=9,16; th=np.linspace(-.5*np.pi,.5*np.pi,n); ph=np.linspace(0,2*np.pi,k+1); e=R.uniform(.62,.85); h=R.uniform(.42,.6); a=R.uniform(0,3.1); lump=1+.05*np.sin(3*ph+a)+.04*np.sin(2*ph+2*a); lump[-1]=lump[0]; Q=np.stack([np.cos(th)[:,None]*np.cos(ph)*lump*r,np.cos(th)[:,None]*np.sin(ph)*lump*r*e,np.sin(th)[:,None]*np.ones(k+1)*r*h],-1); c,q=math.cos(a),math.sin(a); Q=np.stack([Q[...,0]*c-Q[...,1]*q,Q[...,0]*q+Q[...,1]*c,Q[...,2]],-1)+A(p[0],p[1],float(zz(p[0],p[1]))-(.044 if soil(x,y) else .03)+r*h*.55); skin(m,Q,'pebble',tint=tuple(A(.92,1.,1.12)*R.uniform(.55,1.5)))
    return m
if __name__=='__main__':
    for n,f in (('board',board),('litter',litter)): m=f(); heal(m); check(m,n); save('match/day_'+n,m)
    json.dump([dict(geo='match/day_'+n) for n in ('board','litter')],open(OUT+'/fork_day.json','w'))
