"""Only measures, writes nothing: how much sun the trees leave on the way at the bend of photograph 31 (RIGHT s 62 to 68, 22 September, sun at compass 241, height 35), tree by tree as seen from the sun. The photograph shows about half of it"""
import sys,os,json,math; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../site']; from plan import *
AZ,EL=241.,35.; a_,e_=math.radians(AZ),math.radians(EL); U=np.array([math.sin(a_)*math.cos(e_),math.cos(a_)*math.cos(e_),math.sin(e_)]); X=np.array([U[1],-U[0],0.])/np.hypot(U[0],U[1]); Y=np.cross(X,U)
if Y[2]<0: Y=-Y
def window(n=40):
    """the patch of sunlight that matters, seen from the sun: points of the floor and of the gaps in the left wall"""
    P=np.concatenate([np.c_[RIGHT.at(np.linspace(61.5,68.5,n),d)[0],ground(RIGHT.at(np.linspace(61.5,68.5,n),0.)[0])+h] for d,h in ((-.45,0.),(0,0.),(.45,0.),(-.8,1.2))]); return P
def cover(geo,M,P,cell=.10):
    """share of the points of P that lie in the shadow of this piece"""
    m=Mesh.load(GEO+'/%s.npz'%geo); o=P.mean(0); g=lambda Q:np.stack([(Q-o)@X,(Q-o)@Y],-1); p=g(P); lo=p.min(0)-.3; hi=p.max(0)+.3; N=np.ceil((hi-lo)/cell).astype(int); A_=np.zeros(N)
    for a in m.arrays().values():
        T=(a['pos'].astype(float)@M[:,:3].T+M[:,3])[a['tri']]; c=T.mean(1); q=g(c); k=((q>lo)&(q<hi)).all(1)&((c-o)@U>1.5)
        if not k.any(): continue
        ar=.5*np.abs(np.cross(T[k,1]-T[k,0],T[k,2]-T[k,0])@U); i=((q[k]-lo)/cell).astype(int); np.add.at(A_,(i[:,0],i[:,1]),ar/cell**2)
    i=np.clip(((p-lo)/cell).astype(int),0,N-1); return A_[i[:,0],i[:,1]]
def measure(names=('trees','under','extra')):
    P=window(); o=P.mean(0); R=[]
    for n in names:
        for j,e in enumerate(json.load(open(OUT+'/place_%s.json'%n))):
            M=np.array(e['m'],float).reshape(3,4); d=M[:2,3]-o[:2]; u=U[:2]/np.hypot(*U[:2]); t=d@u; b=abs(d[0]*u[1]-d[1]*u[0])
            if -3<t<48 and b<9 and os.path.exists(GEO+'/%s.npz'%e['geo']):
                D=cover(e['geo'],M,P)
                if D.mean()>.01: R.append((n,j,e['geo'],round(t,1),round(b,1),D))
    return P,sorted(R,key=lambda r:-r[5].mean())
if __name__=='__main__':
    P,R=measure(); [print(r[0],r[1],r[2],'distance',r[3],'beside',r[4],'leaf layers %.2f'%r[5].mean(),'points free %.2f'%(np.exp(-r[5]).mean())) for r in R[:24]]; T=sum(r[5] for r in R); print('all together: layers %.2f, sun that comes through %.3f'%(T.mean(),np.exp(-T).mean()))
