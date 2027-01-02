"""How much sky one sees through the wood, all round, from anywhere (no rendering): every tree piece is thrown as a cloud of leaf areas onto a globe round the eye, the ground hides what lies behind it.
skyscan.py [survey.json | x,y ...] -> per place the open share in four bands of height (degrees), how many trunks cross 90 degrees of the view, how deep the wood is. Photographs: 5 to 11 % (07, 18 to 27 degrees up), 14 to 33 % (44, 35)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../site',H+'/..']
from plan import *; import collections; BAND=((0,8),(8,18),(18,30),(30,55)); _c={}; n_=240
def cloud(g):
    if g not in _c:
        m=Mesh.load(GEO+'/%s.npz'%g); R=np.random.default_rng(1); B=m.arrays(); T=np.concatenate([a['pos'].astype(float)[a['tri']] for a in B.values()]); fill=np.concatenate([np.full(len(a['tri']),.23 if b=='leaf' and '_far' in g else 1.) for b,a in B.items()]); c=T.mean(1); nr=.5*np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*fill[:,None]; A_=np.linalg.norm(nr,axis=1); k=R.choice(len(T),min(n_,len(T)),replace=False,p=A_/A_.sum()) if len(T)>n_ else np.arange(len(T)); w=A_.sum()/len(k)/np.maximum(A_[k],1e-12) if len(T)>n_ else np.ones(len(k))      # pictures of boughs: 20 to 29 % of a sheet is leaf
        _c[g]=(c[k],nr[k]*w[:,None])
    return _c[g]
def load(): return [e for f in ('trees','maple') for e in json.load(open(OUT+'/place_%s.json'%f))]
def look(L,x,y,up=1.5,reach=150.):
    X=np.array([[e['m'][3],e['m'][7],e['m'][11]] for e in L]); eye=A(x,y,float(ground([(x,y)])[0])+up); D=np.hypot(*(X[:,:2]-eye[:2]).T); az_=np.arange(0,360); el_=np.arange(-10,60); O=np.zeros((360,70)); Z=np.zeros((360,70)); r=np.arange(2,260,3.); hz=np.full(360,-90.)
    for i,a in enumerate(np.radians(az_)): q=np.c_[eye[0]+r*np.sin(a),eye[1]+r*np.cos(a)]; hz[i]=np.degrees(np.arctan2(ground(q)-eye[2],r)).max()
    by=collections.defaultdict(list); [by[L[i]['geo']].append(i) for i in np.nonzero(D<reach)[0]]; tr=[]
    for g,I in by.items():
        c,nr=cloud(g); M=np.array([L[i]['m'] for i in I]).reshape(-1,3,4); P=np.einsum('kij,nj->kni',M[:,:,:3],c)+M[:,None,:,3]-eye; s=np.linalg.norm(M[:,:,0],axis=1); N=np.einsum('kij,nj->kni',M[:,:,:3],nr)*s[:,None,None]; d=np.linalg.norm(P,axis=2); a=np.degrees(np.arctan2(P[...,0],P[...,1]))%360; e=np.degrees(np.arcsin(np.clip(P[...,2]/np.maximum(d,.1),-1,1))); w=np.abs((P*N).sum(2))/np.maximum(d,.3)**3*3282.8/np.maximum(np.cos(np.radians(e)),.2); k=(e>-10)&(e<59.9)&(d>.6); i_,j_=a[k].astype(int)%360,(e[k]+10).astype(int); np.add.at(O,(i_,j_),w[k]); np.add.at(Z,(i_,j_),w[k]*d[k])
        if '_wood' in g or '_tree' in g: [tr.append((np.degrees(np.arctan2(m[0,3]-eye[0],m[1,3]-eye[1]))%360,np.hypot(m[0,3]-eye[0],m[1,3]-eye[1]))) for m in M]
    return dict(az=az_,open=np.exp(-O),layers=O,far=Z/np.maximum(O,1e-9),hz=hz,trunks=np.array(tr))
def tell(r,name):
    el=np.arange(-10,60)+.5; over=el[None]>r['hz'][:,None]; wood=(r['layers'][:,18:40].mean(1)>.25); s=[]
    for a,b in BAND: k=(el>=a)&(el<b); z=over&k[None]&wood[:,None]; s.append('%3.0f'%(100*r['open'][z].mean()) if z.any() else '  -')
    t=r['trunks']; n=(t[:,1]<60).sum()/4 if len(t) else 0; lo=(r['layers']>.05)&over; print('%-10s wood on %3.0f %% of the horizon | open %% at 0-8, 8-18, 18-30, 30-55 degrees: %s | trunks within 60 m in 90 degrees %3.0f | middle distance of the leaves %2.0f m'%(name,100*wood.mean(),' '.join(s),n,np.median(r['far'][lo]) if lo.any() else 0))
if __name__=='__main__':
    L=load()
    for a in sys.argv[1:] or [OUT+'/../survey/a.json']:
        if a.endswith('.json'): [tell(look(L,*v['xy'],v['up']),v['name']+' '+v['part'][:6]) for v in json.load(open(a))]
        else: x,y=map(float,a.split(',')); tell(look(L,x,y),a)
