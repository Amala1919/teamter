"""Opens the crowns where the sun must reach the floor in broken flecks: looks at the wood from the sun, lays an uneven pattern of gaps over the stretch of way and takes out the boughs (never a trunk) that fill those gaps. Called by place.py; python3 sungaps.py shows the numbers of the finished lists"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site'); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from plan import *; from scipy.ndimage import gaussian_filter
CELL=.08; _m={}
# stretch: way, from, to (m), compass of the sun, height, share of the floor that the crowns leave in sun, size of the gaps (m), seed
SPOTS=[('RIGHT',61.5,68.5,241.,35.,.50,.11,31)]
def tri(g):
    if g not in _m: m=Mesh.load(GEO+'/%s.npz'%g); _m[g]=np.concatenate([a['pos'].astype(float)[a['tri']] for a in m.arrays().values()]); _m[g]=_m[g] if len(_m[g])<9000 else _m[g][::2]; _m[g+'#']=2. if len(_m[g])*2>9000 else 1.
    return _m[g]
class Sun:
    def __init__(s,way,a,b,az,el,n=60):
        az,el=math.radians(az),math.radians(el); s.u=A(math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)); s.x=unit(A(s.u[1],-s.u[0],0.)); s.y=np.cross(s.x,s.u); s.y=s.y if s.y[2]>0 else -s.y; l=globals()[way]; q=np.linspace(a,b,n); P=np.concatenate([np.c_[l.at(q,np.full(n,d))[0],ground(l.at(q)[0])+h] for d,h in ((-.9,0.03),(-.45,0.),(0.,0.),(.45,0.),(.9,.03),(-.8,1.2))]); s.o=P.mean(0); p=s.flat(P); s.lo=p.min(0)-.3; s.N=np.ceil((p.max(0)+.3-s.lo)/CELL).astype(int); i=((p-s.lo)/CELL).astype(int); s.i=i; W=np.zeros(s.N); W[i[:,0],i[:,1]]=1; s.win=gaussian_filter(W,2.5)>.03
    def flat(s,Q): return np.stack([(Q-s.o)@s.x,(Q-s.o)@s.y],-1)
    def near(s,e):
        d=A(e['m'][3],e['m'][7],e['m'][11])-s.o; f=s.flat(d+s.o); r=3.2 if 'bough' in e['geo'] else 22.; return 1.<d@s.u<75 and (f>s.lo-r).all() and (f<s.lo+s.N*CELL+r).all()
    def cover(s,e):
        """layers of leaves that this piece lays over every cell of the window"""
        M=np.array(e['m'],float).reshape(3,4); T=tri(e['geo'])@M[:,:3].T+M[:,3]; c=T.mean(1); q=s.flat(c); k=((q>s.lo)&(q<s.lo+s.N*CELL-1e-6)).all(1)&((c-s.o)@s.u>1.2); D=np.zeros(s.N)
        if k.any(): ar=.5*np.abs(np.cross(T[k,1]-T[k,0],T[k,2]-T[k,0])@s.u)*(_m[e['geo']+'#']); i=((q[k]-s.lo)/CELL).astype(int); np.add.at(D,(i[:,0],i[:,1]),ar/CELL**2)
        return D
    def share(s,D): return float(np.exp(-D[s.i[:,0],s.i[:,1]]).mean())
def open_(T_,say=True):
    for way,a,b,az,el,want,size,seed in SPOTS:
        s=Sun(way,a,b,az,el); I=[i for i,e in enumerate(T_) if s.near(e) and os.path.exists(GEO+'/%s.npz'%e['geo'])]; C=[s.cover(T_[i]) for i in I]; K=[j for j,c in enumerate(C) if c.sum()>.5]; tot=sum(C[j] for j in K); p0=s.share(tot); R=np.random.default_rng(seed); n=gaussian_filter(R.normal(0,1,s.N),size/CELL)+.55*gaussian_filter(R.normal(0,1,s.N),size*2.6/CELL)*2.6; n/=n.std()
        gone=set(); q=.30
        while q<.95:      # wider gaps until enough sun comes through
            hole=(n<np.quantile(n[s.win],q))&s.win
            for j in K:
                if j in gone or '_bough' not in T_[I[j]]['geo']: continue
                c=C[j]
                if c[hole].sum()>.30*c.sum() and c[hole].sum()*CELL**2>.010: gone.add(j); tot=tot-c
            if s.share(tot)>=want: break
            q+=.05
        T_[:]=[e for i,e in enumerate(T_) if i not in {I[j] for j in gone}]
        if say: print('sun on %s %.1f-%.1f: %.2f before, %.2f now, %d boughs taken out'%(way,a,b,p0,s.share(tot),len(gone)))
if __name__=='__main__':
    L=json.load(open(OUT+'/place_trees.json'))
    for way,a,b,az,el,want,size,seed in SPOTS: s=Sun(way,a,b,az,el); D=sum(s.cover(e) for n in ('trees','under','extra') for e in json.load(open(OUT+'/place_%s.json'%n)) if s.near(e) and os.path.exists(GEO+'/%s.npz'%e['geo'])); print(way,a,b,'sun that comes through all plants: %.3f'%s.share(D))
