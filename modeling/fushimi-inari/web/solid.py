"""Everything that stands once: paving, steps, soil, halls, single things -> game/mesh/s_<block>.npz, game/solid.json   python3 solid.py [names ...]
Each connected piece is thinned for its nearest visitor (common.stand), then points are added where faces are wider than the light can vary.
Levels: 0 near, 1 for a block seen from 22 m and more, 2 from 65 m and more. All levels use the same points."""
from models import *; import glob
BUDGET={'halls/gate':150e3,'halls/gate_wing':26e3,'halls/outer':110e3,'halls/inner':115e3,'halls/main':60e3,'halls/gon':36e3,'halls/okusha':56e3,'halls/kagura':30e3,'halls/kagura_bridge':7e3,'stone/right':30e3,'stone/left':30e3,'stone/hill2':26e3,'stone/hill1':12e3,'stone/lane':26e3,'stone/podium':10e3,'stone/court_axis':10e3,'stone/upper_axis':8e3,'stone/end':8e3,'approach/terrace_left':8e3,'approach/terrace_right':9e3,'approach/temizuya':36e3,'approach/town_north':26e3,'approach/town_south':20e3,'approach/town_west':30e3,'approach/pine_a':14e3,'approach/pine_b':14e3,'approach/pine_c':14e3,'props/fox_bronze_key':13e3,'props/fox_bronze_jewel':13e3,'props/fox_stone_jewel':11e3,'props/fox_stone_scroll':11e3,'props/torii_stone':12e3,'props/lantern_red_off':13e3}
SKIP=('peb','sett')
ROUGHER=dict(gold=2.6,cloth_white=3.,cloth_red=3.,cloth_purple=3.,rope=3.,iron=2.,sumi_foot=5.,bronze=1.3,wood_hinoki=1.6,bark_kusu=2.,litter=2.); VERSION=7      # small metal, cloth and cord may lose more of their form than beams and roofs
def things():
    """(geo, 4x4, dry) of all that is not in models.json"""
    import collections; L=[(n,np.eye(4),0) for n in sorted('stone/'+os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/*.npz')) if not any(k in n for k in SKIP)]
    for h in HALLS:
        for g in ('halls/'+h,)+(('halls/gate_wing',) if h=='gate' else ()):
            if os.path.exists(GEO+'/%s.npz'%g): L.append((g,at(h),0))
    C=collections.Counter(e[1] for e in places(['props','approach','halls']))
    for n,g,M,k in places(['props','approach','halls']):
        if g.startswith('plants/') or '/sett' in g or g.replace('/','__') in REG: continue
        L.append((g,M,k.get('dry',0)))
    L+=[(g,M,0) for n,g,M,k in places(['torii']) if 'great' in g]; return L
def piece_dist(pos,tri):
    L=pieces(pos,tri); d=away(pos); dm=np.full(L.max()+1,1e9); np.minimum.at(dm,np.repeat(L,3),d[tri.ravel()]); return dm[L]
def thinned(g,M,budget):
    """bucket dicts of one thing in world place with three levels"""
    R=rows(Mesh.load(GEO+'/%s.npz'%g)); tot=sum(len(a['tri']) for a in R.values()); jobs=[]; I=[]; out={}; flip=np.linalg.det(M[:3,:3])<0
    for b,a in R.items():
        a['pos']=a['pos'].astype(float)@M[:3,:3].T+M[:3,3]; a['nrm']=unit(a['nrm']@np.linalg.inv(M[:3,:3])).astype('f4'); T=a['tri'][:,::-1] if flip else a['tri']; d=piece_dist(a['pos'],T); a['band']=np.round(np.log2(np.clip(d,1.,64))*2)/2; a['T']=T; m=a['mat'][T[:,0]]
        for q in np.unique(m):
            for z in np.unique(a['band'][m==q]): t=T[(m==q)&(a['band']==z)]; u,inv=np.unique(t,return_inverse=True); I.append((b,u,2**z*ROUGHER.get(str(q),1.))); jobs.append((a['pos'][u]-M[:3,3],a['nrm'][u],a['uv'][u],a['tint'][u],inv.reshape(-1,3)))
    f=1.; FL=dict(flags=['ErrorAbsolute','Permissive']) if g.startswith('stone/') else {}
    for k in range(9):
        q=[simple(*j,[i[2]*f/PX],wn=.16,wu=.06,**FL) for i,j in zip(I,jobs)]; L0=[r[0] for r in thin(q,'solid')]; n=sum(map(len,L0))
        if n<=budget: break
        f*=1.35
    q=[simple(*j[:4],t,[max(22.,i[2]*1.5)*1.4/PX,max(65.,i[2]*3)*1.6/PX],() if FL else (len(t)*.45,len(t)*.13),wn=.12,wu=.03,**FL) if len(t) else simple(*j[:4],j[4][:1],[9.,9.]) for i,j,t in zip(I,jobs,L0)]; L12=thin(q,'solid')
    for b,a in R.items():
        lod=[[],[],[]]
        for (bb,u,_),t0,t12 in zip(I,L0,L12):
            if bb==b: [lod[i].append(u[t]) for i,t in enumerate((t0,*t12))]
        a['lod']=[np.concatenate(x) for x in lod]; [a.pop(k) for k in('T','band','tri')]; out[b]=a
    if g.startswith('stone/'):
        for a in out.values(): n=a['nrm']; w=n[:,2]>.93; n[w]=unit(n[w]*(.22,.22,1)).astype('f4')      # the slopes of a few left-over points would show as blotches on flat slabs
    print('%-28s %8d -> %7d %6d %6d  pixel %.1f'%(g,tot,*[sum(len(a['lod'][i]) for a in out.values()) for i in range(3)],f),flush=True); return out
def finer(a,step,slim=3.2):
    """splits edges that are longer than step(middle) on broad faces, and than slim x that on narrow ones (a beam needs few points along it)"""
    K=[k for k in a if k!='lod']; T=a['lod'][0]; V={k:a[k] for k in K}
    for it in range(14):
        p=V['pos'].astype(float); e=np.stack([np.linalg.norm(p[T[:,i]]-p[T[:,(i+1)%3]],axis=1) for i in range(3)],1); i=e.argmax(1); r=np.arange(len(T)); A_,B_=T[r,i],T[r,(i+1)%3]; C_=T[r,(i+2)%3]; mid=(p[A_]+p[B_])/2; st=step(mid); hi_=np.linalg.norm(np.cross(p[B_]-p[A_],p[C_]-p[A_]),axis=1)/np.maximum(e[r,i],1e-9); w=e[r,i]>st*np.where(hi_>.38*st,1.,slim)
        if not w.any(): break
        lo,hi=np.minimum(A_,B_)[w],np.maximum(A_,B_)[w]; u,inv=np.unique(np.c_[lo,hi],axis=0,return_inverse=True); inv=inv.reshape(-1); o=len(p); n={}
        for k in K: x,y=V[k][u[:,0]],V[k][u[:,1]]; n[k]=x if k=='mat' else unit((x+y)/2.+1e-9).astype('f4') if k=='nrm' else (x+y)/2
        V={k:np.concatenate([V[k],n[k]]) for k in K}; m=o+inv; T=np.concatenate([T[~w],np.c_[A_[w],m,C_[w]],np.c_[m,B_[w],C_[w]]])
    a.update(V); a['lod'][0]=T; return a
def step(p): d=away(p); return np.clip(.75+.17*d,.9,7.)
def write(name,B,dry=0.,**f):
    q={}
    for b,a in B.items():
        used=np.unique(np.concatenate([t.ravel() for t in a['lod']])); re=np.full(len(a['pos']),-1); re[used]=np.arange(len(used))
        if not len(used): continue
        for k in a:
            if k!='lod': v=a[k][used]; q[b+'.'+k]=v.astype('U40') if k=='mat' else v
        for i,t in enumerate(a['lod']): q['%s.t%d'%(b,i)]=re[t].astype('i4')
    np.savez_compressed(GAME+'/mesh/s_%s.npz'%name,**q); return dict(tri=[int(sum(len(a['lod'][i]) for a in B.values())) for i in range(3)],points=int(sum(len(q[k]) for k in q if k.endswith('.pos'))),**f)
def land():
    """the soil: one sheet; height counts less the farther from the path"""
    m=Mesh.load(GEO+'/land/near.npz'); m.join(Mesh.load(GEO+'/land/far.npz')); a=rows(m)['solid']; T=a['tri']; up=a['pos'][T]; c=np.cross(up[:,1]-up[:,0],up[:,2]-up[:,0]); flat=c[:,2]>.05*np.linalg.norm(c,axis=1); skirt=~flat; P=a['pos'].astype(float); d=np.maximum(away(P+(0,0,EYE))-.3,0.); s=1/np.clip(.9+.42*d,1.,26.); r={}
    for nm,w in (('mix',np.array([str(x).startswith('mix') for x in a['mat'][T[:,0]]])),('gravel_white',a['mat'][T[:,0]]=='gravel_white')):
        t=T[w&flat]; q=np.c_[P[:,:2]-(100,0),(P[:,2]-50)*s]; k,inv=np.unique(np.round(P[t.ravel()]*[256,256,256]).astype(np.int64),axis=0,return_index=True,return_inverse=True)[1:]; u=t.ravel()[k]; t=inv.reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
        L=thin([dict(pos=q[u],tri=t,att=np.c_[a['tint'][u],a['nrm'][u]*s[u][:,None]],w=[.035]*3+[.035]*3,err=[.011,.05],cap=[105000 if nm=='mix' else 9000,0],flags=['ErrorAbsolute'])],'land')[0]; sk=T[w&skirt]; n=len(u); v,inv=np.unique(sk,return_inverse=True); b={k_:np.concatenate([a[k_][u],a[k_][v]]) for k_ in a if k_!='tri'}; S=inv.reshape(-1,3)+n; b['lod']=[np.r_[L[0],S*0+0][:len(L[0])],L[1],L[1]]; print('land',nm,len(t),'->',[len(x) for x in b['lod']],flush=True); r[nm]=b
    return r
def split(B,size,org=(0,0)):
    """cuts a bucket dict into squares by the middle of every triangle; a triangle keeps its square in all levels only roughly (each level is cut on its own)"""
    R={}
    for b,a in B.items():
        for i,t in enumerate(a['lod']):
            c=a['pos'][t].mean(1); k=np.floor((c[:,:2]-org)/size).astype(int) if len(t) else np.zeros((0,2),int)
            for q in np.unique(k,axis=0) if len(t) else []:
                e=R.setdefault((int(q[0]),int(q[1])),{}).setdefault(b,dict({x:a[x] for x in a if x!='lod'},lod=[np.zeros((0,3),int)]*3)); e['lod']=[t[(k==q).all(1)] if j==i else e['lod'][j] for j in range(3)]
    return R
def zone(p): return 'f' if p[0]>84 else 'a'
if __name__=='__main__':
    want=sys.argv[1:]; IDX=js(GAME+'/solid.json'); import pickle; C=GAME+'/tmp/thin'; os.makedirs(C,exist_ok=True); L=things(); groups={}
    for i,(g,M,dry) in enumerate(L):
        f=GEO+'/%s.npz'%g; key='%s/%s_%d.pkl'%(C,g.replace('/','__'),i); sig=(VERSION,os.path.getmtime(f),M.round(4).tolist(),BUDGET.get(g)); old=pickle.load(open(key,'rb')) if os.path.exists(key) else None
        if old and old[0]==sig and not any(w in g for w in want): B=old[1]
        else:
            n=int(BUDGET.get(g,9000 if 'stairs' in g or 'shop' in g or 'storehouse' in g else 5000 if not g.startswith('halls/') else 2200)); B=thinned(g,M,n)
            for b in B:
                if len(B[b]['lod'][0]): finer(B[b],(lambda p:step(p)*1.5) if g.startswith('stone/') else step)
                B[b]['dry']=np.full(len(B[b]['pos']),float(dry),'f4')
            pickle.dump((sig,B),open(key,'wb'))
        big=g in BUDGET and g.startswith('halls/') and BUDGET[g]>3e4; p=M[:3,3] if abs(M[:3,3]).sum()>0 else np.mean([B[b]['pos'].mean(0) for b in B],0)
        if big: groups.setdefault(g.split('/')[1],[]).append(B)
        else:
            for k,v in split(B,26.).items(): groups.setdefault('c_%d_%d'%k,[]).append(v)
    f=GEO+'/land/near.npz'; key=C+'/land.pkl'; sig=(os.path.getmtime(f),os.path.getmtime(HW+'/solid.py') if 'land' in want else 0); old=pickle.load(open(key,'rb')) if os.path.exists(key) else None
    if old and old[0][0]==sig[0] and 'land' not in want: R=old[1]
    else:
        R=land(); 
        for nm in R: finer(R[nm],lambda p:step(p)*1.4); R[nm]['dry']=np.zeros(len(R[nm]['pos']),'f4')
        pickle.dump((sig,R),open(key,'wb'))
    for k,v in split({'solid':R['gravel_white']},26.).items(): groups.setdefault('c_%d_%d'%k,[]).append(v)
    for k,v in split({'land':R['mix']},64.).items(): groups.setdefault('l_%d_%d'%k,[]).append(v)
    [os.remove(x) for x in glob.glob(GAME+'/mesh/s_*.npz')]; IDX={}
    for n,V in sorted(groups.items()):
        B={b:joinb([v[b] for v in V if b in v]) for b in sorted({b for v in V for b in v})}; P=np.concatenate([a['pos'][np.unique(np.concatenate([t.ravel() for t in a['lod']]))] for a in B.values()]); IDX[n]=write(n,B,box=[*P.min(0).round(3).tolist(),*P.max(0).round(3).tolist()])
    json.dump(IDX,open(GAME+'/solid.json','w')); print('blocks',len(IDX),'triangles',[sum(v['tri'][i] for v in IDX.values()) for i in range(3)],'points',sum(v['points'] for v in IDX.values()))
