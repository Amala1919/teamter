import pickle,glob,numpy as np,shapely,sys
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
import os; W=os.path.abspath(os.environ.get('GINZA_WORK',os.path.dirname(os.path.abspath(__file__))+'/../../work/ginza-circuit'))+'/'
D=W+'data/'
T=[o for f in sorted(glob.glob(D+'tran_*.pkl')) for o in pickle.load(open(f,'rb'))['objs']]
S={'2000':[],'1000':[],'1020':[],'3000':[]}; hi=[]
for o in T:
    for p in o['polys']:
        q=Polygon(p[3][:,:2],[h[:,:2] for h in p[4]]).buffer(0)
        if q.area<1e-3: continue
        (hi if p[3][:,2].mean()>6.6 else S[p[2]]).append(q)
U={k:unary_union([x.buffer(.02) for x in v]).buffer(-.02) for k,v in S.items()}; H=unary_union([x.buffer(.02) for x in hi])
print({k:round(v.area) for k,v in U.items()},'elevated',round(H.area))
B=[]
for f in sorted(glob.glob(D+'bldg_*.pkl')):
    for o in pickle.load(open(f,'rb'))['objs']:
        G=[p[3] for p in o['polys'] if p[1]=='GroundSurface'] or [p[3] for p in o['polys'] if p[1]=='RoofSurface'] or [p[3] for p in o['polys']]
        u=unary_union([Polygon(g[:,:2]).buffer(.03) for g in G if len(g)>2 and Polygon(g[:,:2]).area>.01]).buffer(-.03); z=np.concatenate([p[3][:,2] for p in o['polys']]); B.append((o['id'],u,float(z.min()),float(z.max()),o['attr']))
pickle.dump(dict(U=U,H=H,B=B),open(W+'out/plan.pkl','wb')); print(len(B),'buildings')
