"""Reads the baked light back: per point of a block, per light place of a model. Where nothing is baked yet, a stand-in by formula takes its place."""
from scene import *; LT=GAME+'/light'; REG=js(GAME+'/models.json'); LO,HI=-9.,5.      # light is stored as log2 between these
def log8(c,gain=1.): return np.clip(np.round((np.log2(np.maximum(np.asarray(c,float)*gain,1e-9))-LO)/(HI-LO)*255),0,255).astype('u1')
DIR=A([1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]); _l={}
def standin(p,n):
    """no bake yet: sky from above, less of it under trees and inside the tunnels, red bounce there. -> rgb, sun, open"""
    if 'tun' not in _l: _l['tun']=[cKDTree(l.p) for l in (RIGHT,LEFT)]; _l['hill']=cKDTree(HILL.p[HILL.t>62]); g=np.load(OUT+'/ground.npz')
    d=np.min([t.query(p[:,:2])[0] for t in _l['tun']],0); h=p[:,2]-ground(p[:,:2]); ins=np.clip((1.05-d)/.3,0,1)*np.clip((2.35-h)/.2,0,1); hl=np.clip((1.6-_l['hill'].query(p[:,:2])[0])/.5,0,1)*np.clip((3.2-h)/.3,0,1)*.5; wood=np.clip((p[:,0]-70)/40,0,1)*np.clip(1-h/16,0,1); up=np.clip(n[:,2]*.5+.5,0,1); open_=(1-.72*wood)*(1-.88*np.maximum(ins,hl))*(.18+.82*up); sky=np.array([3.4,4.6,6.6])*open_[:,None]; E=sky+np.array([1.3,1.0,.65])*(1-up)[:,None]*(1-.6*wood)[:,None]+np.array([1.3,.20,.05])*np.maximum(ins,hl*.6)[:,None]; return E,1-.0*wood,open_
def reader(which):
    """-> blocks(name, bucket, pos, nrm), models(name) ; both give (rgb, sun, open)"""
    f=LT+'/%s.npz'%which
    if not os.path.exists(f) or os.environ.get('NOBAKE'):
        print('light',which,': not baked, stand-in'); k=1. if which=='day' else .02
        def b(name,bucket,p,n): E,s,o=standin(p,n); return E*k,s,o
        def m(name,p,n): E,s,o=standin(p,n); return E*k,s,o
        return b,m
    L=np.load(f)['light']; tag={(t[0],t[1],t[2] if t[0]=='s' else ''):t for t in js(LT+'/points.json')}; cut=lambda q:(np.maximum(q[:,:3],0),q[:,3],q[:,4])
    def b(name,bucket,p,n): t=tag[('s',name,bucket)]; inv=np.load(LT+'/inv_%s.%s.npy'%(name,bucket)); assert len(inv)==len(p),'bake does not fit block '+name; return cut(L[t[-2]:t[-2]+t[-1]][inv])
    def m(name,p,n): t=tag[('m',name,'')]; assert t[-1]==len(p),'bake does not fit model '+name; return cut(L[t[-2]:t[-2]+t[-1]])
    return b,m
def model_places(m,M,T):
    """world places and normals of the light of every copy, in the order of the light picture"""
    r=REG[m]; M=M.reshape(-1,3,4); n=len(M)
    if r['mode']=='pts': lp,ln=T['lp'].astype(float),T['ln'].astype(float); return (np.einsum('nij,kj->nki',M[:,:,:3],lp+ln*.02)+M[:,None,:,3]).reshape(-1,3),unit(np.einsum('nij,kj->nki',M[:,:,:3],ln)).reshape(-1,3),len(lp)
    sc=np.linalg.norm(M[:,:,0],axis=1); K=r['levels']; p=np.zeros((n,K,6,3))
    for j in range(K): p[:,j]=M[:,None,:,3]+M[:,None,:,2]*r['z'][j]+DIR[None]*(sc*r['rad'][j])[:,None,None]*(1,1,.8 if K>1 else .5)
    if K==1: p[:,0,5]=M[:,:,3]+M[:,:,2]*max(r['z'][0]*.5,.03); p[:,0,:,2]=np.maximum(p[:,0,:,2],M[:,None,2,3]+.02)
    return p.reshape(-1,3),np.tile(DIR,(n*K,1)),K*6
