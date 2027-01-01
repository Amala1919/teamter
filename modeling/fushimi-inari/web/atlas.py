"""All leaves on a few square pictures (one array in the page) -> game/tex/leaf_<n>.png + game/leaf.json
kinds: name -> layer, rect (u0 v0 u1 v1), rough, trans, through. A mesh with bucket 'leaf' keeps its names; uv 0..1 is laid into the rect."""
from flat import *
S=1024
def build():
    import small                     # nature/small.py: the same fronds as in the pictures
    page=[]; K={}
    def new(): page.append((np.zeros((S,S,3)),np.zeros((S,S)),np.tile([0,0,1.],(S,S,1)))); return len(page)-1
    def put(k,name,x,y,rgb,a,n=None,pad=True,**f):
        C,A_,N_=page[k]; h,w=a.shape; s=(slice(y,y+h),slice(x,x+w)); C[s]=bleed(rgb,a) if pad and a.min()<.5 else rgb; A_[s]=a; N_[s]=n if n is not None else (0,0,1.); K[name]=dict(layer=k,rect=[round(v,6) for v in ((x+.5)/S,1-(y+h-.5)/S,(x+w-.5)/S,1-(y+.5)/S)],**f)
    facts=lambda q:dict(rough=q.get('rough',.5),trans=q.get('trans',.3),through=q.get('through',[1.5,1.45,.55]),cut=1)
    for c in ('shii','kashi','kusu','sugi','hinoki','bamboo','momiji_red','momiji_orange'):
        q=LEAF['cards_'+c]; p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGBA').resize((S,S),Image.LANCZOS)).astype('f4')/255; k=new(); put(k,'cards_'+c,0,0,lin(p[...,:3]),p[...,3],**facts(q)); K['cards_'+c]['items']=q['items']
    # fern fronds: three green, one dry, seen flat from above, foot at the bottom
    k=new(); L=.6; w,h=224,640
    for i,(mat,pairs,wide,seed) in enumerate((('fern',20,.37,1),('fern',17,.38,2),('fern_old',16,.36,3),('fern',18,.34,4))):
        F=small.Foliage(); tw=[]; m=Mesh(); rs=small.RNG(seed); small.frond(rs,F,tw,A(0,0,0),np.pi/2,L,0.,.0,pairs,True,wide,mat,(1,1,1),0.); F.build(m,rs); small.rods(m,tw,'stalk',4,(.9,.95,.45),bucket='leaf'); hw=.262*L*w/h/(.75*w/h) if 0 else L*1.02*w/h/2; r=photo(m,(-hw,-.01*L,hw,1.01*L),(w,h)); put(k,'frond_%d'%i,8+i*(w+16),8,r['rgb'],r['a'],r['n'],**facts(LEAF[mat])); K['frond_%d'%i].update(w=2*hw/L,h=1.02)
    # bamboo grass: a tuft of blades is too open for a card, its blades are real; plain colours and single leaves below
    x=8; y=664
    for n in ('kusu','kusu_old','shii','kashi','ever_old','under','ivy','lit_brown'): q=LEAF[n]; p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGB').resize((112,224),Image.LANCZOS)).astype('f4')/255; put(k,n,x,y,lin(p),np.ones((224,112)),**dict(facts(q),cut=0)); x+=120
    k=new(); x=8; y=8
    for n in ('momiji_red','momiji_orange','momiji_gold','momiji_wine'): q=LEAF[n]; p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGB').resize((240,240),Image.LANCZOS)).astype('f4')/255; put(k,n,x,y,lin(p),np.ones((240,240)),**dict(facts(q),cut=0)); x+=250
    x=8; y=258
    for n in ('lit_dark','lit_grey','lit_red'): q=LEAF[n]; p=np.asarray(Image.open(TEX+'/'+q['file']).convert('RGB').resize((112,224),Image.LANCZOS)).astype('f4')/255; put(k,n,x,y,lin(p),np.ones((224,112)),**dict(facts(q),cut=0)); x+=120
    i=0
    for n,q in LEAF.items():
        if n in K or n.startswith('cards') or not isinstance(q,dict): continue
        rs=np.random.default_rng(i); from scipy.ndimage import gaussian_filter; z=gaussian_filter(rs.normal(0,1,(56,56)),(6,1.2),mode='wrap'); z/=z.std(); put(k,n,x+(i%10)*60,y+(i//10)*60,np.array(q.get('color',(.1,.2,.05)))*(1+.10*z[...,None]),np.ones((56,56)),**dict(facts(q),cut=0)); i+=1
    # what lies on the ground, seen from above: forest litter, maple litter, rows of long leaves, heaps on steps
    k=new()
    for i,n in enumerate(('litter_forest_a','litter_forest_b','litter_maple_a','litter_maple_b')): r=photo(Mesh.load(GEO+'/plants/%s.npz'%n),(-.66,-.66,.66,.66),(508,508)); put(k,'top_'+n,2+(i%2)*512,2+(i//2)*512,r['rgb'],r['a'],r['n'],rough=.6,trans=.0,through=[1,1,1],cut=1); K['top_'+n].update(box=[-.66,-.66,.66,.66])
    k=new()
    for i,n in enumerate(('strip_a','strip_b','strip_c','strip_d')): r=photo(Mesh.load(GEO+'/plants/%s.npz'%n),(-.56,-.28,.56,.28),(1008,248)); put(k,'top_'+n,8,4+i*256,r['rgb'],r['a'],r['n'],rough=.6,trans=.0,through=[1,1,1],cut=1); K['top_'+n].update(box=[-.56,-.28,.56,.28])
    for i,(C,A_,N_) in enumerate(page): Image.fromarray((np.dstack([srgb(C),A_]).clip(0,1)*255+.5).astype('u1')).save(GAME+'/tex/leaf_%d.png'%i); Image.fromarray(((N_*.5+.5).clip(0,1)*255+.5).astype('u1')).save(GAME+'/tex/leaf_%d_n.png'%i)
    json.dump(dict(size=S,layers=len(page),kinds=K),open(GAME+'/leaf.json','w')); print('leaf pictures',len(page),'kinds',len(K))
if __name__=='__main__':
    sys.path.insert(0,HF+'/nature'); build()
