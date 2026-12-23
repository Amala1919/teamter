"""Where the cameras of the reference photographs stood, and how to read places off them.

python3 photos.py   solves every camera together with the place of the body's landmarks -> work/vemac-rd350r/cams.pkl
                    known beforehand: wheelbase, track and wheel sizes (published). Prints how far each landmark misses, in px.
Then, from Python: lift() meets a sight line with a plane, hit() with the skin that body.py makes, cross() finds a curve seen in two photographs.
mm, front -Y, up +Z, x > 0 the car's left. Landmarks are kept for the left side; side -1 means the photograph shows the mirrored one."""
import paths, numpy as np, pickle
from shapely.geometry import LineString
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
WB=2728.; FY,RY=-WB/2,WB/2; TF,TR=1625/2,1700/2; RF,RR=340.,355.; RIM=244.
known={}
for n,y,t,r in (('F',FY,TF,RF),('R',RY,TR,RR)):
    x=t+140; known[n+'c']=(x,y,r); known[n+'t']=(x,y,r+RIM); known[n+'b']=(x,y,r-RIM); known[n+'l']=(x,y-RIM,r); known[n+'r']=(x,y+RIM,r); known[n+'g']=(t+125,y,0)
SIZE={'A':(1536,864),'B':(800,420),'C':(780,430),'D':(800,420),'E':(800,420)}
OBS={ # photo -> [(landmark, side, u, v)]
'A':[('Ft',-1,544.5,372.7),('Fb',-1,494.5,602),('Rt',-1,142,308),('Rb',-1,94.5,528.6),('Fg',-1,505,641),
 ('tail',-1,46,219),('wsb',1,1162,435),('wst',-1,669.5,211),('wst',1,1040,282),('dwt',-1,644.5,211),
 ('scoop',-1,752,177),('scoop',1,870,205),('fend',-1,467,325),('lampt',-1,712.7,379.5),('lampb',-1,805,497.5),('lampt',1,1350,485),
 ('grt',-1,872,565),('grb',-1,862,641),('grt',1,1296,629),('grb',1,1285,707),('split',1,1445,767),('ep_tr',-1,108,123),('ep_tf',-1,160,129.5),('ep_b',-1,106,202),
 ('skirt',-1,133,552),('duct',-1,263,459),('handle',-1,375,382),('hole',-1,324,379.5),('mir',-1,503,269),('mir',1,1205,390),('fog',-1,788,561),('fog',1,1349,654),('cone',-1,838,513)],
'B':[('Fc',1,209.6,275.4),('Ft',1,210.4,237),('Fb',1,208,316),('Fl',1,175,276.7),('Fr',1,245.8,274.6),('Rc',1,637.5,262.5),('Rt',1,637.5,223),('Rb',1,637.5,303),('Fg',1,202,322),('Rg',1,640,311),
 ('tail',1,757.5,191),('wsb',1,287.5,213),('wsc',1,218,206),('epB',1,692,162),('epB',-1,643.5,130),('nosec',1,57,257),('splc',1,35,307),('wst',1,338,160),('dwf',1,298,214),('dwt',1,350,165),('lampt',1,141,230.5),('lampb',1,88,268),
 ('grt',1,81,276),('grb',1,80,306),('skirt',1,585,306),('duct',1,481,268),('handle',1,421,241),('mir',1,326,199.6),('fog',1,85,283),('bumpb',1,752,256)],
'C':[('Fc',-1,662,273.5),('Ft',-1,668,235),('Fb',-1,656,312),('Rc',-1,361,302),('Rt',-1,366,262),('Rb',-1,356,343),('tail',1,64,204),('dwf',-1,560,219),('dwt',-1,504,176),
 ('ep_tr',-1,259,206),('ep_tf',-1,299,202),('ep_tr',1,75,170),('ep_tf',1,122,163),('skirt',-1,398,342),
 ('tlo',-1,257,262),('tli',-1,239,259),('tlo',1,97,229),('tli',1,110,232),('slt',1,124,226),('slb',1,123,247),('slt',-1,224,246),('slb',-1,223,264),('mir',-1,566,205)],
'D':[('Fc',-1,576,310),('Ft',-1,576,273),('Fb',-1,576,351),('Rc',-1,150,263),('Rt',-1,149,225),('Rb',-1,151,302),('Fg',-1,582,363),('Rg',-1,153,313),('tail',-1,26,197),('wsb',-1,501,227),('wsb',1,547,146),('wst',-1,453,156),('wst',1,484.6,114.6),
 ('dwf',-1,486,227),('dwt',-1,441,169),('fend',-1,495,254),('skirt',-1,197,315),('handle',-1,353,254),('hole',-1,309.6,254)],
'E':[('Fc',-1,437,257),('Ft',-1,444,211),('Fb',-1,431,306),('Rc',-1,111,241),('Rt',-1,113.5,199.6),('Rb',-1,109,284),('Fg',-1,433,321),('Rg',-1,122,299),('tail',-1,28.7,168),('wsb',-1,413.5,186.5),('wsb',1,572,177),('wst',-1,398,133),('wst',1,507,129),
 ('dwf',-1,397,189),('dwt',-1,381,133.5),('scoop',-1,396,109.6),('scoop',1,437,114),('grt',-1,613,266),('grb',-1,613,294),('grt',1,737,251),('grb',1,735,288),('skirt',-1,145,294),('duct',-1,224,251),('handle',-1,282,218),('hole',-1,246,219.6),('mir',-1,357,170),('mir',1,569,159.6)]}
P0={'wsc':(0,-1165,686),'epB':(880,1760,980),'nosec':(0,-2210,400),'splc':(0,-2400,80),'tail':(950,2150,760),'wsb':(640,-800,760),'wst':(470,-150,1060),'dwf':(720,-650,760),'dwt':(560,-150,1020),'dwr':(650,450,900),'scoop':(170,0,1130),'fend':(960,-960,680),'lampt':(760,-1700,650),'lampb':(650,-2150,430),
 'grt':(520,-2300,380),'grb':(520,-2300,200),'split':(950,-2350,80),'ep_tr':(900,2100,1100),'ep_tf':(900,1750,1100),'ep_b':(900,1800,900),'skirt':(980,1000,60),'duct':(950,350,350),'handle':(880,150,560),'hole':(900,350,560),'mir':(880,-500,850),
 'fog':(720,-2200,300),'cone':(600,-2200,430),'bumpb':(900,2050,350),'tlo':(750,2130,600),'tli':(600,2130,600),'slt':(450,2130,660),'slb':(450,2130,520)}
# rough camera places: azimuth measured from the car's front (-Y) towards its left (+X), elevation, distance, focal px, target px
C0={'A':(-38,8,18000,5600),'B':(72,6,26000,4200),'C':(-128,10,26000,4400),'D':(-70,24,14000,2300),'E':(-52,5,17000,2700)}
names=list(P0); ph=list(C0)
def cam0(k):
    az,el,d,f=C0[k]; a,e=np.radians([az,el]); c=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])*d+[0,0,450]; z=(np.array([0,0,450.])-c); z/=np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(z,x); r=np.stack([x,y,z]); return np.r_[R.from_matrix(r).as_rotvec(), r@-c/1000, np.log(f/1000)]
def proj(c,X,k):
    q=R.from_rotvec(c[:3]).apply(X)/1000+c[3:6]; f=np.exp(c[6])*1000; w,h=SIZE[k]; return np.c_[f*q[:,0]/q[:,2]+w/2, f*q[:,1]/q[:,2]+h/2]
def unpack(v): n=7*len(ph); CAM[:]=v[-2:]; v=v[:-2]; return {k:v[7*i:7*i+7] for i,k in enumerate(ph)}, dict(zip(names, v[n:].reshape(-1,3)*1000))
CAM=[0.,0.]
def wheel(n):
    x,y,z=known[n]; c=CAM[n[0]=='R']; r=RF if n[0]=='F' else RR; return (x-(z-r)*np.sin(np.radians(c)) if n[1]!='g' else x, y, z)
def points(L,k): return np.array([np.array(wheel(n) if n in known else L[n])*[s,1,1] for n,s,_,_ in OBS[k]],float)
def res(v,only=None):
    C,L=unpack(v); out=[]
    for k in ph: w=1536/SIZE[k][0]; o=np.array([(a,b) for *_,a,b in OBS[k]]); out.append(((proj(C[k],points(L,k),k)-o)*(1.0 if k!='A' else .6)).ravel())
    p=[(L[n]-np.array(P0[n]))/250 for n in names]; ex=[(CAM[0]-2.5)/1.5,(CAM[1]-2)/1.5,*(np.log(np.linalg.norm(C[k][3:6])/{'A':42,'B':60,'C':60,'D':16,'E':20}[k])/.5 for k in ph),(L['split'][0]-965)/10,(L['split'][2]-80)/10]; return np.concatenate(out+[np.concatenate(p)*.35, (L['wsc']-np.array(P0['wsc']))/6., [L['nosec'][0]/5,L['splc'][0]/5,(L['splc'][2]-80)/10,(L['nosec'][2]-400)/10], ex])
_CAMS=None
def cams():
    global _CAMS
    if _CAMS is None: _CAMS=pickle.load(open(paths.W+'cams.pkl','rb'))
    return _CAMS[0]
def ray(k,u,v):
    c=cams()[k]; r=R.from_rotvec(c[:3]).inv(); w,h=SIZE[k]; f=np.exp(c[6])*1000; return r.apply(-c[3:6])*1000, r.apply([(u-w/2)/f,(v-h/2)/f,1.])
def lift(k,u,v,**p):
    """lift('A',u,v,x=0): where the sight line through a pixel meets a plane"""
    o,d=ray(k,u,v); (a,val),=p.items(); i='xyz'.index(a); t=(val-o[i])/d[i]; return (o+d*t).round(0)
def px(k,X):
    c=cams()[k]; q=R.from_rotvec(c[:3]).apply(np.atleast_2d(X))/1000+c[3:6]; f=np.exp(c[6])*1000; w,h=SIZE[k]; return np.c_[f*q[:,0]/q[:,2]+w/2,f*q[:,1]/q[:,2]+h/2]
def cross(k1,c1,k2,c2,**p):
    """same curve on the car traced in two photos: where it crosses the plane"""
    ax=[i for i in range(3) if i!='xyz'.index(list(p)[0])]; f=lambda k,c: LineString([lift(k,u,v,**p)[ax] for u,v in c]); r=f(k1,c1).intersection(f(k2,c2)); return [] if r.is_empty else [tuple(int(t) for t in g.coords[0]) for g in getattr(r,'geoms',[r])]
_SKIN=None
def hit(k,uv):
    """pixels -> (|x|, y, z) on the uncut skin"""
    global _SKIN
    if _SKIN is None:
        import body as B; from mesh import join; from mathutils.bvhtree import BVHTree
        J=join([B.surface(B.front(),3),B.surface(B.main(),3)]); _SKIN=BVHTree.FromPolygons(J.V.tolist(),J.F.tolist())
    out=[]
    for u,v in uv: o,d=ray(k,u,v); h=_SKIN.ray_cast(tuple(o),tuple(d))[0]; out.append([np.nan]*3 if h is None else [abs(h[0]),h[1],h[2]])
    return np.array(out)
if __name__=='__main__':
    v=np.concatenate([cam0(k) for k in ph]+[np.array(P0[n],float)/1000 for n in names]+[[2.5,2.]]); n=7*len(ph)
    f1=lambda c: res(np.r_[c,v[n:]]); r=least_squares(f1,v[:n],loss='soft_l1',x_scale='jac',max_nfev=300); v[:n]=r.x
    r=least_squares(res,v,loss='soft_l1',x_scale='jac',max_nfev=600); C,L=unpack(r.x)
    for k in ph:
        o=np.array([(a,b) for *_,a,b in OBS[k]]); e=proj(C[k],points(L,k),k)-o; w=R.from_rotvec(C[k][:3]).inv().apply(-C[k][3:6]); print(k,'rms px %.2f'%np.sqrt((e**2).sum(1).mean()),'camera m',w.round(1),'f',round(float(np.exp(C[k][6])*1000)),'worst',[(OBS[k][i][0],OBS[k][i][1],*e[i].round(1)) for i in np.argsort(-np.hypot(*e.T))[:6]])
    print('camber',np.round(CAM,1))
    for a in names: print('%-7s'%a, L[a].round(0))
    pickle.dump((C,L,SIZE),open(paths.W+'cams.pkl','wb'))
