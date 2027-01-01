"""Surfaces for the light version: every layer as two square pictures -> game/tex/l_<name>_a.png (colour + height), l_<name>_n.png (normal x y, roughness + occlusion), game/layers.json   python3 surfaces.py [names ...]"""
from flat import *; from scipy.ndimage import gaussian_filter; S=1024
def used():
    """all names of bucket solid that occur in blocks and models"""
    import glob; N=set()
    for f in glob.glob(GAME+'/mesh/[st]_*.npz'):
        q=np.load(f,allow_pickle=True)
        if 'solid.mat' in q.files: N|={str(x) for x in np.unique(q['solid.mat'])}
    return sorted((N|{'litter','soil','moss','shu_new','shu_mid','shu_old','sumi','copper_brown'})-{'none'})
def load(f,mode): i=Image.open(TEX+'/'+f).convert(mode); return np.asarray(i.resize((S,S),Image.BOX if min(i.size)>=S*1.9 else Image.LANCZOS) if i.size!=(S,S) else i).astype('f4')/255
def wrapblur(h,s): return gaussian_filter(h,s,mode='wrap')
def layer(n):
    if n.startswith('top_'):      # seen from above: pebble bed or setts with sand in the joints
        g,half={'p':('stone/peb',.30),'s':('stone/sett',.60)}[n[4]][0]+n[-1],.30 if n[4]=='p' else .60; m=Mesh.load(GEO+'/%s.npz'%g); r=photo(m,(-half,-half,half,half),(S,S),ss=2); a=r['a'][...,None]; z=r['z']; lo=-.03 if half<.5 else -.022; h=np.where(a[...,0]>.5,z,lo); d=np.array([.045,.036,.026]); col=r['rgb']*a+d*(1-a); nr=unit(r['n']*a+A(0,0,1)*(1-a)); px=2*half/S; oc=np.clip(1-sum(np.clip(gaussian_filter(h,s/px/1000,mode='nearest')-h,0,None)*k for s,k in ((4,60.),(12,50.))),.12,1); q=MAT['pebble' if half<.5 else 'granite_rough']; rg=np.full((S,S),.5 if half<.5 else .72)*a[...,0]+.95*(1-a[...,0]); hh=np.clip((h-lo)/max(h.max()-lo,1e-6),0,1); f=dict(tile=[2*half,2*half],metal=0.,coat=0.,porous=.5,moss=.7,dirt=.0,macro=1.,vary=1.,iso=False,micro=0.,ior=1.5)
    else:
        q=MAT.get(n)
        if not q or not q.get('a'): print('no picture for',n); return None
        col=lin(load(q['a'],'RGB')); nn=load(q['n'],'RGB')*2-1; rg=load(q['r'],'L'); h=load(q['h'],'L'); L=np.linalg.norm(nn,axis=-1); rg=np.sqrt(np.clip(rg**2+np.clip(1-L,0,.3)*.5,0,1)); nr=unit(nn); mm=q.get('height_mm',2.)/1000; px=np.mean(q['tile'] if isinstance(q['tile'],list) else [q['tile']]*2)/S; oc=np.clip(1-sum(np.clip(wrapblur(h,s)-h,0,None)*mm/(s*px)*k for s,k in ((2.,1.1),(7.,1.6),(20.,1.8))),.25,1); hh=h
        t=q.get('tile',[1,1]); f=dict(tile=t if isinstance(t,list) else [t,t],**{k:q.get(k,d) for k,d in dict(metal=0.,coat=0.,porous=.5,moss=0.,dirt=.35,macro=1.,vary=1.,iso=False,micro=.4,ior=1.5).items()})
    sv=lambda a,e:Image.fromarray((a.clip(0,1)*255+.5).astype('u1')).save(GAME+'/tex/l_%s_%s.png'%(n,e),compress_level=3); sv(np.dstack([srgb(col),np.clip(hh,.004,1)]),'a'); sv(np.dstack([nr[...,0]*.5+.5,nr[...,1]*.5+.5,rg,np.clip(oc,.004,1)]),'n'); f['mean']=[round(float(x),4) for x in col.mean((0,1))]; f['rough']=round(float(rg.mean()),3); return f
if __name__=='__main__':
    L=js(GAME+'/layers.json'); want=sys.argv[1:]
    for n in used():
        q=MAT.get(n,{}); src=max([os.path.getmtime(TEX+'/'+q[k]) for k in 'anrh' if q.get(k)] or [os.path.getmtime(HW+'/surfaces.py')]); o=GAME+'/tex/l_%s_a.png'%n
        if n in L and os.path.exists(o) and os.path.getmtime(o)>src and n not in want: continue
        f=layer(n)
        if f: L[n]=f; print(n,f['mean'],f['rough'],flush=True)
    json.dump(L,open(GAME+'/layers.json','w'),indent=0); print('layers',len(L))
