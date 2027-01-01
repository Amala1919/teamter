"""The light version of the shrine for the browser and for Unity: shared folders, where people can stand, thinning. See README.md.
Environment: MOPT = folder with meshopt_simplifier.js (npm meshoptimizer 1.x), NODE = node"""
import sys,os; HW=os.path.dirname(os.path.abspath(__file__)); HF=os.path.dirname(HW)
for p in (HF+'/render',HF+'/site',HF): sys.path.insert(0,p)
from fi import *; from plan import *
from scipy.spatial import cKDTree
GAME=WORK+'/game'; PAGE=WORK+'/web'; TMP=os.environ.get('WTMP',WORK+'/game/tmp')
for p in (GAME,PAGE,TMP,GAME+'/mesh',GAME+'/light',GAME+'/tex'): os.makedirs(p,exist_ok=True)
_load=Mesh.load
def _patient(f):
    """somebody may be writing the file right now"""
    import time,zipfile
    for k in range(20):
        try: return _load(f)
        except (zipfile.BadZipFile,EOFError,ValueError): time.sleep(4)
    return _load(f)
Mesh.load=staticmethod(_patient)
EYE=1.6; PX=1080/2/math.tan(math.radians(30))      # pixels per metre at one metre: 1080 lines, 60 degrees
def js(f,d=None): return json.load(open(f)) if os.path.exists(f) else ({} if d is None else d)
def places(names):
    """every placed thing: [(list, geo, 4x4, other facts)]"""
    R=[]; on=lambda g:g[:-4]+'_on' if g.endswith('_off') and os.path.exists(GEO+'/%s_on.npz'%g[:-4]) else g      # lanterns: always the version that can burn, the page decides
    for n in names:
        for e in js(OUT+'/place_%s.json'%n,[]): R.append((n,on(e['geo']),np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]],{a:b for a,b in e.items() if a not in('geo','m')}))
    return R
_E={}
def stand(step=1.):
    """points at eye height everywhere people can walk: paving, steps, courts, not inside the halls"""
    if 'p' not in _E:
        g=np.load(OUT+'/ground.npz'); K,Z,x0,y0,st=g['kind'],g['z'],float(g['x0']),float(g['y0']),float(g['step']); k=int(step/st); K,Z=K[::k,::k],Z[::k,::k]; Y,X=np.meshgrid(y0+np.arange(K.shape[0])*step,x0+np.arange(K.shape[1])*step,indexing='ij'); m=np.isin(K,(1,2,3,4))&(X>-150)
        import shapely
        for h,d in HALLS.items():
            if h in('gate','outer'): continue      # those two are open: one walks through
            M=at(h); w,l=d['eaves'][0]/2-1.6,d['eaves'][1]/2-1.6; c=[(M@A(a*w,b*l,0,1))[:2] for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; m&=~shapely.contains_xy(shapely.Polygon(c),X,Y)
        P=np.c_[X[m],Y[m],Z[m]+EYE]; L=[np.c_[l.at(np.arange(0,l.len,.5))[0],ground(l.at(np.arange(0,l.len,.5))[0])+EYE] for l in (SANDO,HILL,RIGHT,LEFT,END)]; _E['p']=np.concatenate([P,*L]); _E['t']=cKDTree(_E['p'])
    return _E['p']
def away(p): stand(); return _E['t'].query(np.asarray(p,float))[0]
def pieces(pos,tri,q=8192.):
    """number of the connected piece of every triangle (pieces join where points coincide)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k=np.round(np.asarray(pos,float)*q).astype(np.int64); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.reshape(-1); t=inv[tri]; n=inv.max()+1; e=np.concatenate([t[:,:2],t[:,1:]]); _,lab=connected_components(coo_matrix((np.ones(len(e),bool),(e[:,0],e[:,1])),(n,n)),False); _,l=np.unique(lab[t[:,0]],return_inverse=True); return l.reshape(-1)
def thin(jobs,name='job'):
    """many meshes in one call of simp.cjs. job = dict(pos, tri, att=(n,k) floats, w=[k weights], err=[metres, one per level], min=smallest share kept, flags) -> per job a list of triangle lists, each level made from the one before"""
    import subprocess
    f=TMP+'/%s_%d'%(name,os.getpid()); H=[]; at=0
    with open(f+'.in','wb') as o:
        for j in jobs:
            p=np.ascontiguousarray(j['pos'],'<f4'); t=np.ascontiguousarray(j['tri'],'<u4'); a=np.ascontiguousarray(j['att'],'<f4'); H.append(dict(nv=len(p),ni=t.size,na=a.shape[1],w=[float(x) for x in j['w']],err=[float(x) for x in j['err']],flags=j.get('flags',['ErrorAbsolute','Prune','Permissive']),at=at,cap=[int(c) for c in j.get('cap',[])])); [o.write(x.tobytes()) for x in (p,a,t)]; at+=p.nbytes+a.nbytes+t.nbytes
    json.dump(H,open(f+'.json','w')); subprocess.run([os.environ.get('NODE','node'),'--max-old-space-size=3000',HW+'/simp.cjs',f],check=True); R=json.load(open(f+'.res.json')); b=np.fromfile(f+'.out','<u4'); out=[]; o=0
    for r in R:
        L=[]
        for n in r: L.append(b[o:o+n].reshape(-1,3).astype(int)); o+=n
        out.append(L)
    [os.remove(f+e) for e in ('.in','.json','.res.json','.out')]; return out
