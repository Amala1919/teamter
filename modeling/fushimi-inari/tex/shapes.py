"""Small test shapes for judging surfaces with render/look.py: shapes.py post|slab|wall|ball name[+name ...]  ->  geo/test_tex/<shape>_<names>.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
def post(m,n,x): lathe(m,[(.15,0),(.15,2.4),(.146,2.404),(0,2.404)],n,at=(x,0,0),n=64)
def wall(m,n,x): block(m,(x-.5,-.06,0),(x+.5,.06,1.4),n,.006)
def slab(m,n,x): plate(m,__import__('shapely').geometry.box(-.7,-.5,.7,.5),.12,n,.008,3,move(x,0,0))
def ground_(m,n,x): m.add('solid',[(x-1.5,-1.5,.01),(x+1.5,-1.5,.01),(x+1.5,1.5,.01),(x-1.5,1.5,.01)],[(0,1,2),(0,2,3)],[(-1.5,-1.5),(1.5,-1.5),(1.5,1.5),(-1.5,1.5)],n,nrm=(0,0,1))
def ball(m,n,x): a=np.linspace(-np.pi/2,np.pi/2,40); lathe(m,[(.3*np.cos(t),.3+.3*np.sin(t)) for t in a],n,at=(x,0,0),n=64,crease=90)
def row(m,n,x):      # a stretch of the tunnel: posts close together, black feet, paving, earth and leaves beside it
    r=np.random.default_rng(3); ns=['shu_mid','shu_new','shu_mid','shu_mid','shu_old','shu_new','shu_mid']
    for sd in (-1,1):
        for i in range(16): y=i*.22; R=.078; e=r.normal(0,.006); q=ns[(i*3+(sd>0)*2)%7]; u=r.uniform(0,9); M=Mesh(); K=Mesh(); lathe(K,[(R+.0006,0),(R+.0006,.57)],'sumi_foot',n=48); lathe(M,[(R,.56),(R,1.95)],q,n=48); [B['uv'].__setitem__(k,np.asarray(B['uv'][k])+[u,u*1.7]) for B in M.b.values() for k in range(len(B['uv']))]; M.join(K,np.eye(4)); m.join(M,place((sd*.84+e,y,0),r.uniform(0,6)))
    for i in range(4): plate(m,__import__('shapely').geometry.box(-.5,-.449,.5,.449),.1,'granite_pave',.006,3,move(0,.1+i*.905,-.06),uv0=(r.uniform(0,9),r.uniform(0,9)))
    m.add('solid',[(-3,-1.5,.02),(3,-1.5,.02),(3,5,.02),(-3,5,.02)],[(0,1,2),(0,2,3)],[(-3,-1.5),(3,-1.5),(3,5),(-3,5)],'litter',nrm=(0,0,1))
STEP=dict(row=1,post=.55,wall=1.1,slab=1.5,ground=3.1,ball=.7)
if __name__=='__main__':
    k,ns=sys.argv[1],sys.argv[2].split('+'); m=Mesh(); f=dict(row=row,post=post,wall=wall,slab=slab,ground=ground_,ball=ball)[k]
    for i,n in enumerate(ns): f(m,n,(i-(len(ns)-1)/2)*STEP[k])
    save('test_tex/%s_%s'%(k,sys.argv[3] if len(sys.argv)>3 else '_'.join(ns)),m)
