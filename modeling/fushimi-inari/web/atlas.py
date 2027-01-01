"""All leaves on a few square pictures (one array in the page) -> game/tex/leaf_<n>.png + game/leaf.json
kinds: name -> layer, rect (u0 v0 u1 v1), rough, trans, through. A mesh with bucket 'leaf' keeps its names; uv 0..1 is laid into the rect.
Whatever is named in leaves.json or lies on the ground (out/place_leaves.json) finds its place by itself."""
from flat import *; from scene import model_of
S=1024
def facts(q,cut=1): return dict(rough=q.get('rough',.5),trans=q.get('trans',.3),through=q.get('through',[1.5,1.45,.55]),cut=cut)
def build():
    sys.path.insert(0,HF+'/nature'); import small                     # nature/small.py: the same fronds as in the pictures
    page=[]; K={}; shelf=[]
    def new(): page.append((np.zeros((S,S,3)),np.zeros((S,S)),np.tile([0,0,1.],(S,S,1)))); return len(page)-1
    def put(k,name,x,y,rgb,a,n=None,**f):
        C,A_,N_=page[k]; h,w=a.shape; s=(slice(y,y+h),slice(x,x+w)); C[s]=bleed(rgb,a) if a.min()<.5 else rgb; A_[s]=a; N_[s]=n if n is not None else (0,0,1.); K[name]=dict(layer=k,rect=[round(v,6) for v in ((x+.5)/S,1-(y+h-.5)/S,(x+w-.5)/S,1-(y+.5)/S)],**f)
    def room(w,h,gap=6):
        """next free place, row by row"""
        for s in shelf:
            if s['h']>=h and s['h']<=h*1.3+4 and s['x']+w+gap<=S: x=s['x']; s['x']+=w+gap; return s['k'],x,s['y']
        for s in shelf[::-1]:
            if s.get('top') and s['y']+s['h']+gap+h+2<=S: s['top']=False; n=dict(k=s['k'],x=gap//2+w+gap,y=s['y']+s['h']+gap,h=h,top=True); shelf.append(n); return n['k'],gap//2,n['y']
        k=new(); shelf.append(dict(k=k,x=gap//2+w+gap,y=gap//2,h=h,top=True)); return k,gap//2,gap//2
    used={n for e in places(['trees']) for n in [model_of(e[1])]}; want=set()
    for g in {e[1] for e in places(['trees'])}:
        for l in ('mid','far'):
            f=GEO+'/plants/%s_%s.npz'%(g.split('/')[1].rsplit('_',1)[0],l)
            if os.path.exists(f): want|={n for n in Mesh.load(f).names if n.startswith('cards_')}
    for c in sorted(want|{'cards_shii','cards_hinoki'}): q=LEAF[c]; p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGBA').resize((S,S),Image.LANCZOS)).astype('f4')/255; k=new(); put(k,c,0,0,lin(p[...,:3]),p[...,3],**facts(q)); K[c]['items']=q['items']
    # fern fronds: three green, one dry, seen flat from above, foot at the bottom
    L=.6; w,h=224,640
    for i,(mat,pairs,wide,seed) in enumerate((('fern',20,.37,1),('fern',17,.38,2),('fern_old',16,.36,3),('fern',18,.34,4))):
        F=small.Foliage(); tw=[]; m=Mesh(); rs=small.RNG(seed); small.frond(rs,F,tw,A(0,0,0),np.pi/2,L,0.,.0,pairs,True,wide,mat,(1,1,1),0.); F.build(m,rs); small.rods(m,tw,'stalk',4,(.9,.95,.45),bucket='leaf'); hw=L*1.02*w/h/2; r=photo(m,(-hw,-.01*L,hw,1.01*L),(w,h)); k,x,y=room(w,h,16); put(k,'frond_%d'%i,x,y,r['rgb'],r['a'],r['n'],**facts(LEAF[mat])); K['frond_%d'%i].update(w=2*hw/L,h=1.02)
    # what lies on the ground, seen from above
    for n in sorted({e[1].split('/')[1] for e in places(['leaves'])}):
        if n.startswith(('fallen_','drift_')): continue
        m=Mesh.load(GEO+'/plants/%s.npz'%n); P=np.concatenate([a['pos'] for a in m.arrays().values()]); b=np.percentile(np.abs(P[:,:2]),99.8,0)+.01; s=500/(2*b.max()); w,h=int(2*b[0]*s),int(2*b[1]*s); r=photo(m,(-b[0],-b[1],b[0],b[1]),(w,h)); k,x,y=room(w,h); put(k,'top_'+n,x,y,r['rgb'],r['a'],r['n'],rough=.65,trans=.0,through=[1,1,1],cut=1); K['top_'+n].update(box=[-float(b[0]),-float(b[1]),float(b[0]),float(b[1])])
    # single leaves with veins, then plain colours
    for n,q in LEAF.items():
        if n.startswith('cards') or not isinstance(q,dict) or not q.get('file') or n=='momiji_green': continue
        z=(200,200) if 'momiji' in n else (96,192); p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGB').resize(z,Image.LANCZOS)).astype('f4')/255; k,x,y=room(*z); put(k,n,x,y,lin(p),np.ones(z[::-1]),**facts(q,0))
    for i,(n,q) in enumerate(LEAF.items()):
        if n in K or n.startswith('cards') or not isinstance(q,dict): continue
        from scipy.ndimage import gaussian_filter; z=gaussian_filter(np.random.default_rng(i).normal(0,1,(48,48)),(6,1.2),mode='wrap'); z/=z.std(); k,x,y=room(48,48); put(k,n,x,y,np.array(q.get('color',(.1,.2,.05)))*(1+.10*z[...,None]),np.ones((48,48)),**facts(q,0))
    for f in os.listdir(GAME+'/tex'):
        if f.startswith('leaf_'): os.remove(GAME+'/tex/'+f)
    for i,(C,A_,N_) in enumerate(page): Image.fromarray((np.dstack([srgb(C),A_]).clip(0,1)*255+.5).astype('u1')).save(GAME+'/tex/leaf_%d.png'%i); Image.fromarray(((N_*.5+.5).clip(0,1)*255+.5).astype('u1')).save(GAME+'/tex/leaf_%d_n.png'%i)
    json.dump(dict(size=S,layers=len(page),kinds=K),open(GAME+'/leaf.json','w')); print('leaf pictures',len(page),'kinds',len(K))
if __name__=='__main__': build()
