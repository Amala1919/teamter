"""Test tunnel for the paint: posts, feet and paving set up like photograph 10 and shown beside it at the same scale.
tunnel.py <out without ending> [w=640] [spp=32] [box=x0,y0,x1,y1 (pixels of the photo, 1280 wide)] [alb=r,g,b factor on all vermilion] [cloud=14000] [beam=1]"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_+'/render',H_+'/match',H_]
from seat import seat; seat(2.5)
from rk import *; from p10 import *; from fi import Mesh as Me
from kit import plate; import pickle; from shapely.geometry import Polygon
k=dict(w=640,spp=32,box=None,alb=(1,1,1),cloud=14000.,beam=1,threads=1,only=1,tint=(1.,1.,1.),back=3.,stone=1.)
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else float(b)
A=lambda *a:np.array(a,float); W0,H0=1280,853; f=WORK+'/tex/.cam10.pkl'
if os.path.exists(f): C,Y=pickle.load(open(f,'rb'))
else: C,Y=solve(OBS,SIZE,F35,np.array([0,1.5,3,4.5,6,8,10,13.]),[1.0,0,0,-.02,0],posts=POSTS,shift=1); pickle.dump((C,Y),open(f,'wb'))
S=start(int(k['spp']),.02,int(k['threads']),int(k['w']),round(k['w']*H0/W0)); S.cycles.diffuse_bounces=int(k.get('bounce',10)); S.cycles.max_bounces=14; sky(0,40,cloud=k['cloud'],tint=k['tint'])
def frame_at(s,d=0.):
    if s<-1.4: M=frame_at(-1.4,d); M[:3,3]+=M[:3,1]*(s+1.4); return M      # straight on behind the camera
    p=Y.at([s],d)[0]; q=Y.at([s+.05],d)[0]; y=unit(q-p); x=unit(np.cross(y,A(0,0,1))); z=np.cross(x,y); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,y,z,p; return M
def paint(n):
    """a torii with its vermilion multiplied; beams get a surface of their own"""
    m=Me.load(GEO+'/torii/%s.npz'%n)
    for i,x in enumerate(m.names):
        if x.startswith('shu'): B=m.b['solid']; [B['tint'].__setitem__(j,np.where(np.asarray(B['mat'][j]).reshape(-1,1)==i,np.asarray(B['tint'][j])*np.array(k['alb']),B['tint'][j])) for j in range(len(B['tint']))]
    return m
order=['s1','s13','s6','s4','s2','s8','s0','s12','s5','s9','s3','s7','s14','s10','s1','s6','s11','s2','s15','s4']; R=np.random.default_rng(4); s=-k['back']; i=0; cache={}
while s<12.2:
    if s<.98 and s+.2>=.98: s=.98; i=0
    n=order[i%len(order)]; cache[n]=cache.get(n) or data(paint(n),n); M=frame_at(s,-.05); M[:3,2]=(0,0,1); M[:3,1]=unit(np.cross(M[:3,2],M[:3,0])); M[:3,3]-=(0,0,.03); M=M@place((R.normal(0,.01),0,0),np.pi+R.normal(0,.02)); put(cache[n],M,ins=int(R.integers(30))); s+=.155+R.uniform(.035,.07); i+=1
# paving: one wide slab between two kerbs
m=Mesh()
def slab(s0,s1,d0,d1):
    M=frame_at((s0+s1)/2); q=np.linspace(s0,s1,5); P=np.r_[Y.at(q,d1),Y.at(q[::-1],d0)]; L=(np.linalg.inv(M)@np.c_[P,np.ones(len(P))].T)[:2].T; L=L if Polygon(L).exterior.is_ccw else L[::-1]; M[2,3]+=-.10+R.normal(0,.0015); plate(m,Polygon(L),.10,'granite_pave',.005,2,M=M,tint=(k['stone'],)*3,uv0=tuple(R.uniform(0,20,2)),back=False)
for d0,d1,lo,hi in ((-.383,.383,.25,.48),(.395,.555,.55,.9),(-.555,-.395,.55,.9)):
    s=-1.1
    while s<12: l=R.uniform(lo,hi); slab(s+.005,s+l-.005,d0,d1); s+=l
put(m,name='pave')
def ribbon(d,dz,mat,step=.15):
    q=np.arange(-1.45,13,step); P=np.stack([Y.at(q,e)+(0,0,dz) for e in d],1); g=Mesh(); from kit import skin; skin(g,P[:,::-1] if d[0]<d[-1] else P,mat,uv=np.stack(np.broadcast_arrays(np.array(d[::-1] if d[0]<d[-1] else d)[None,:],q[:,None]),-1)); put(g,name='r%s%s'%(mat,d[0]))
ribbon(np.linspace(-.7,.7,6),-.018,'soil'); ribbon(np.linspace(.55,2.6,8),-.035,'litter'); ribbon(np.linspace(-2.6,-.55,8),-.035,'litter')
g=Mesh(); c=Y.at([4.],0)[0]      # the wood behind, dark green, open to the sky above
for a in np.arange(0,2*np.pi,np.pi/8): p=[c+(9*np.cos(b),9*np.sin(b),z) for b,z in ((a,-2),(a+np.pi/8,-2),(a+np.pi/8,7),(a,7))]; g.add('solid',p,[(0,2,1),(0,3,2)],[(0,0),(3,0),(3,9),(0,9)],'moss',tint=(.45,.45,.45),nrm=unit(c-np.mean(p,0)))
put(g,name='wood')
mm=C.F/W0*36; r=C.p+C.f; camera(tuple(C.p),tuple(r),mm,roll=0.); cam=S.camera; X=np.eye(4); X[:3,0],X[:3,1],X[:3,2],X[:3,3]=C.r,C.u,-C.f,C.p; cam.matrix_world=Matrix(X.tolist()); cam.data.shift_x=-(C.c[0]-W0/2)/W0; cam.data.shift_y=(C.c[1]-H0/2)/W0
for M_ in bpy.data.materials:      # stains belong to the upper and lower edge: beams are shifted along the grain only
    if M_.name=='solid:shu_beam': [M_.node_tree.links.remove(l) for l in list(M_.node_tree.links) if l.to_node.type=='COMBXYZ' and l.to_socket.name=='X' and l.to_node.outputs[0].links and l.to_node.outputs[0].links[0].to_node.type=='MAPPING']
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/W0,x1/W0; S.render.border_min_y,S.render.border_max_y=1-y1/H0,1-y0/H0
shoot(sys.argv[1]+'.exr')
import dev; a=dev.load(sys.argv[1]+'.exr'); np.save(sys.argv[1]+'.npy',a.astype('f2')); os.remove(sys.argv[1]+'.exr'); print(a.shape)
