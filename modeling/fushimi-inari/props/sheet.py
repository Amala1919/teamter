"""The printed sheet of the props (tex/sign_props.png): crests, lantern paper, flag, notice, faces on votive plaques, wishes. Everything written here is invented except place names and 奉納."""
from pc import *
from scipy.ndimage import gaussian_filter,map_coordinates
N=4096; S=np.zeros((N,N,4),'f4'); IT={}; R=np.random.default_rng(5)
def put(name,img,x,y,w,h):
    """x, y = upper left corner in pixels"""
    S[y:y+img.shape[0],x:x+img.shape[1]]=img; g=2; IT[name]=dict(uv=[(x+g)/N,1-(y+img.shape[0]-g)/N,(x+img.shape[1]-g)/N,1-(y+g)/N],w=w,h=h)
def rag(a,seed,amt=1.):
    r=np.random.default_rng(seed); n=lambda s:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,a.shape),s)); h,w=a.shape; k=min(h,w)/512; Y,X=np.mgrid[0:h,0:w].astype(float); a=map_coordinates(a,[Y+n(14*k)*2.6*k*amt,X+n(14*k)*2.6*k*amt],order=1); hair=n((9*k+.5,1.1)); return np.clip(a*(1-np.clip((hair-1.5)*.5,0,.5)*amt),0,1)
def txt(s,w,h,size,font=BOKU,top=0,pitch=1.,seed=0,amt=1.):
    im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); y=top
    for c in s:
        if c=='|': y+=size*.45; continue
        f=ImageFont.truetype(font,int(size)); b=d.textbbox((0,0),c,font=f); d.text(((w-b[0]-b[2])/2,y+(size-b[1]-b[3])/2),c,font=f,fill=255); y+=size*pitch
    return rag(np.asarray(im,float)/255,seed,amt)
def ink(a,c): return np.dstack([np.broadcast_to(A(*c),(*a.shape,3)),a]).astype('f4')
def over(img,a,c): img[...,:3]=img[...,:3]*(1-a[...,None])+A(*c)*a[...,None]; img[...,3]=np.maximum(img[...,3],a); return img
def paper(h,w,c,var=.02,seed=0):
    r=np.random.default_rng(seed); n=sum((lambda q:q/q.std())(gaussian_filter(r.normal(0,1,(h,w)),s))*k for s,k in ((40,.6),(6,.3),(1.2,.35))); f=r.normal(0,1,(h,w)); f=gaussian_filter(f,(.7,9))+gaussian_filter(f.T.copy() if h==w else f,(9,.7)); return np.dstack([np.clip(A(*c)*(1+var*(n+f*1.5)[...,None]),0,1),np.ones((h,w))]).astype('f4')
def crest(n,px,ring=True):
    """invented round flower: petals with a notch, a small star of stamens, one fine ring"""
    s=3; M=px*s; Y,X=np.mgrid[0:M,0:M]; x=(X-M/2+.5)/(M/2); y=-(Y-M/2+.5)/(M/2); r=np.hypot(x,y); t=np.arctan2(x,y); u=(t*n/(2*np.pi)+.5)%1-.5; edge=.74*(1-.55*np.abs(u*2)**3.2)-.055*np.exp(-(u/.07)**2); a=(r<edge)&(r>.20)&~((np.abs(u)>.47-.02/np.maximum(r,.05)*.3)&(r<.9)); a&=~((np.abs(u)<.018/np.maximum(r,.1)*.55)&(r<.46)); a|=(r<.13); a|=(np.hypot(((t*n/(2*np.pi))%1-.5)*r*2*np.pi/n,r-.165)<.018)
    if ring: a|=(r<.95)&(r>.865)
    return np.asarray(Image.fromarray((a*255).astype('u1')).resize((px,px),Image.BOX),float)/255
def lay(big,small,x,y): q=np.zeros_like(big); h,w=small.shape; q[y:y+h,x:x+w]=small; return q
# paper lantern: once round (1024 px) by its height (1024 px); crest in front and behind, letters at the sides
img=paper(1024,1024,(.93,.90,.83),.012,1); c=crest(6,300)
for x in (106,618): over(img,lay(np.zeros((1024,1024)),rag(c,x),x,180),(.62,.05,.03))
for x in (106,618): over(img,lay(np.zeros((1024,1024)),txt('奉納',300,420,200,seed=x),x,510),(.05,.045,.045))
put('chochin',img,0,0,1,1)
# pane of the small hanging lantern and of the red standing lantern
g=paper(512,512,(.90,.86,.74),.02,2); over(g,lay(np.zeros((512,512)),rag(crest(8,330),9),91,91),(.55,.36,.08)); put('pane_crest',g,1024,0,.17,.17)
put('pane',paper(512,512,(.92,.90,.85),.015,3),1536,0,.2,.2)
# flag: red cloth, white letters, thin white edge
W_,H_=512,2048; r=np.random.default_rng(4); w_=paper(H_,W_,(.72,.035,.03),.05,4); weave=1+.05*np.sin(np.arange(W_)*2*np.pi/3)[None,:,None]*1+.05*np.sin(np.arange(H_)*2*np.pi/3)[:,None,None]; w_[...,:3]*=weave
over(w_,txt('奉納',W_,H_,230,top=90,seed=1,amt=.5)*.96,(.93,.91,.87)); over(w_,txt('稲荷大神',W_,H_,330,top=610,seed=2,amt=.5)*.96,(.93,.91,.87)); q=np.zeros((H_,W_)); q[16:24,16:-16]=q[-24:-16,16:-16]=1; q[16:-16,16:24]=q[16:-16,-24:-16]=1; over(w_,q*.9,(.93,.91,.87)); put('flag',w_,0,1024,.45,1.8)
# notice: black letters to lie on wood
def notice(lines,w,h,size,head=None,seed=0):
    a=np.zeros((h,w)); x=w-size*1.35-(w-size*(1.75*1.1+1.42*(len(lines)-1)))/2+size*.3
    for i,l in enumerate(lines):
        s=size*(1.45 if i==0 else 1.); a=np.maximum(a,lay(a,txt(l,int(s*1.15),h-30,s,SYUKU,pitch=1.06,top=10+(0 if i==0 else s*.6),seed=seed+i,amt=.35),int(x-(s*1.15-size)/2),15)); x-=size*(1.75 if i==0 else 1.42)
    return a
put('notice',ink(notice(['境内のご案内','本殿|まっすぐ先','千本鳥居|石段の上','奥社奉拝所|鳥居の先','山上の御社|歩いて二時間','足もとに気をつけて','お進みください'],1024,768,57,seed=20),(.045,.04,.04)),2048,0,.9,.675)
put('keep_right',ink(notice(['お願い','鳥居の中は右側をお通りください','火の気はご遠慮ください'],512,768,42,seed=40),(.045,.04,.04)),3072,0,.4,.6)
ro=np.zeros((256,512)); [ro.__setitem__((slice(0,256),slice(x,x+230)),np.maximum(ro[:,x:x+230],txt(c_,230,256,200,seed=80+x,top=22))) for c_,x in (('献',20),('奉',262))]; put('bib',ink(gaussian_filter(ro,2.2)*.74,(.10,.085,.09)),1024,512,.06,.03)
# brush writing on the bib of the gate fox: giver (invented) and wish, thin and a little washed out
for n_,t_,x_,w_ in (('bib_l','松葉屋|講中|一同',1536,160),('bib_r','家内|安全',1712,160)): from scipy.ndimage import maximum_filter; t0=txt(t_,w_,512,64 if n_=='bib_l' else 74,BOKU,top=10,pitch=.98,seed=90+x_,amt=1.2); put(n_,ink((gaussian_filter(maximum_filter(t0,7),1.) if n_=='bib_l' else t0)*(.97 if n_=='bib_l' else .80),(.07,.05,.11)),x_,512,.04,.14)
# wishes for the small offered torii, and 奉納 for the box
for i,t in enumerate(['家内安全','商売繁盛','心願成就','学業成就','病気平癒','良縁祈願','交通安全','五穀豊穣']): put('wish_%d'%i,ink(txt(t,128,512,112,seed=60+i,top=14,pitch=1.08),(.04,.035,.035)),3584+(i%4)*128,(i//4)*512,.03,.12)
put('honou_gold',ink(txt('奉納',256,512,236,seed=70,top=14),(.80,.60,.22)),2048,768,.2,.4); put('saisen',ink(txt('浄財',256,512,236,seed=71,top=14),(.80,.60,.22)),2304,768,.2,.4)
# faces drawn by visitors on the fox plaques: 5 x 5, every hand is different
P=480; k0=0
def face(seed,s=2):
    r=np.random.default_rng(seed*31+7); M=P*s; im=Image.new('RGBA',(M,M),(0,0,0,0)); d=ImageDraw.Draw(im); pen=[(25,22,24),(25,22,24),(25,22,24),(40,40,120),(150,20,20),(90,50,25)][r.integers(6)]; red=(190,30,35); wd=r.uniform(4,9)*s
    def line(pts,c=pen,w=None,close=False):
        pts=np.asarray(pts,float); n=len(pts); t=np.linspace(0,1,40); from scipy.interpolate import make_interp_spline as sp; q=sp(np.linspace(0,1,n),pts,k=min(2,n-1))(t) if n>2 else np.stack([np.interp(t,[0,1],pts[:,i]) for i in (0,1)],1); q=q+np.cumsum(r.normal(0,.35*s,q.shape),0)*.8; w=w or wd
        for i,p in enumerate(q): e=w/2*(.72+.4*np.sin(np.pi*min(1,i/39*1.1))); d.ellipse([p[0]-e,p[1]-e,p[0]+e,p[1]+e],fill=(*c,255))
        for a,b in zip(q[:-1],q[1:]): d.line([*a,*b],fill=(*c,255),width=int(max(1,w*.85)))
    c=M/2; ey=M*r.uniform(.44,.52); ex=M*r.uniform(.13,.185); es=M*r.uniform(.045,.085); kind=r.integers(7); tilt=r.uniform(-.1,.55)*es
    for g in (-1,1):
        x=c+g*ex
        if kind==0: line([(x-es,ey+g*tilt*.5),(x,ey-es*.8),(x+es,ey-g*tilt*.5)])                       # laughing
        elif kind==1: line([(x-es,ey-g*tilt*.0+tilt*(-g)*-.6),(x,ey+es*.55),(x+es,ey-g*tilt*.6)])      # asleep
        elif kind==2: d.ellipse([x-es*.5,ey-es*.75,x+es*.5,ey+es*.75],fill=(*pen,255)); d.ellipse([x-es*.25,ey-es*.55,x+es*.1,ey-es*.15],fill=(255,255,255,255))
        elif kind==3: line([(x-g*es*1.1,ey+tilt*.9),(x,ey-es*.55),(x+g*es*1.2,ey-tilt*1.3)]); line([(x-g*es*1.1,ey+tilt*.9),(x,ey+es*.35),(x+g*es*1.2,ey-tilt*1.3)]); d.ellipse([x-es*.3,ey-es*.4,x+es*.3,ey+es*.25],fill=(*pen,255)); line([(x+g*es*1.2,ey-tilt*1.3),(x+g*es*1.7,ey-tilt*2.)],red)
        elif kind==4: line([(x-es*.7,ey-es*.6),(x+es*.7,ey+es*.6)]) if g<0 else line([(x-es*.7,ey+es*.6),(x+es*.7,ey-es*.6)]); line([(x-es*.7,ey+es*.5),(x+es*.7,ey+es*.4)])
        elif kind==5: [line([(x+es*np.cos(a)*.9,ey+es*np.sin(a)*.9) for a in np.linspace(0,6.4,9)]),d.ellipse([x-es*.35,ey-es*.35,x+es*.35,ey+es*.35],fill=(*pen,255))]; [line([(x+g*es*q,ey-es*.9),(x+g*es*(q+.35),ey-es*1.5)],w=wd*.7) for q in (.2,.7)]
        else: line([(x-es*1.1,ey+g*tilt),(x+es*1.1,ey-g*tilt)],w=wd*1.5)
        if r.random()<.6: y=ey-es*r.uniform(1.7,2.5); line([(x-es,y+g*tilt*.8),(x,y-es*.35),(x+es,y-g*tilt*.8)],w=wd*r.uniform(.8,1.8))
        if r.random()<.45: d.ellipse([x+g*ex*.35-es*.9,ey+es*1.6,x+g*ex*.35+es*.9,ey+es*2.8],fill=(235,120,125,150))
        if r.random()<.55: [line([(x+g*ex*.10,ey+es*(1.9+j*.8)),(x+g*ex*.75,ey+es*(1.6+j*.95))],w=wd*.7) for j in range(2)]
    ny=M*r.uniform(.66,.71); nw=M*.035; d.polygon([(c-nw,ny-nw*.7),(c+nw,ny-nw*.7),(c,ny+nw*.8)],fill=(*pen,255)); m_=r.integers(4); my=ny+nw
    if m_==0: line([(c,my),(c-M*.05,my+M*.035),(c-M*.10,my+M*.01)]); line([(c,my),(c+M*.05,my+M*.035),(c+M*.10,my+M*.01)])
    elif m_==1: line([(c-M*.09,my+M*.02),(c,my+M*.07),(c+M*.09,my+M*.02)],red)
    elif m_==2: line([(c-M*.05,my+M*.04),(c+M*.05,my+M*.04)])
    else: line([(c,my),(c,my+M*.03)]); d.ellipse([c-M*.03,my+M*.03,c+M*.03,my+M*.08],fill=(*red,255))
    if r.random()<.35: [d.ellipse([c-es*.4,M*.33+j*es*1.1,c+es*.4,M*.33+es*.8+j*es*1.1],fill=(*red,255)) for j in range(2)]
    if r.random()<.25: line([(c-M*.10,M*.36),(c-M*.03,M*.39),(c+M*.05,M*.35),(c+M*.10,M*.38)],pen)
    for g in (-1,1): e=[(c+g*M*.262,M*.110),(c+g*M*.170,M*.245),(c+g*M*.300,M*.300)]; d.polygon(e,fill=(200,32,38,235))      # red of the ears, printed
    a=np.asarray(im.resize((P,P),Image.LANCZOS),float)/255; return a.astype('f4')
# an old scrape on the front of the fox's granite: a dark bow, broken and frayed
_s=Image.new('L',(640,512)); _d=ImageDraw.Draw(_s); _q=[(555,8),(600,210),(580,345),(455,418),(330,458),(160,432),(40,368)]; _t=np.linspace(0,1,len(_q)); from scipy.interpolate import PchipInterpolator as _P; _c=_P(_t,np.array(_q,float))(np.linspace(0,1,120)); _r=np.random.default_rng(17)
for a_,b_ in zip(_c[:-1],_c[1:]):
    if _r.random()<.86: _d.line([tuple(a_+_r.normal(0,2.2,2)),tuple(b_+_r.normal(0,2.2,2))],fill=int(_r.uniform(70,235)),width=int(_r.uniform(7,20)))
_a=np.asarray(_s.resize((160,128),Image.BOX),float)/255; put('scar',ink(gaussian_filter(rag(_a,55,1.2)*np.clip(gaussian_filter(np.random.default_rng(8).normal(0,1,_a.shape),7)*9+.25,0,1),1.6)*.44,(.13,.135,.14)),1884,768,.25,.20)
for i in range(30): put('face_%d'%i,face(i),512+(i%7)*(P+4),1536+(i//7)*(P+4),.12,.12)
if __name__=='__main__':
    Image.fromarray((S*255).clip(0,255).astype('u1')).save(TEX+'/sign_props.png',compress_level=4)
    f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J['props']=dict(file='sign_props.png',px=[N,N],items=IT,alpha=True,rough=.7); json.dump(J,open(f,'w'),ensure_ascii=False,indent=0)
    if len(sys.argv)>1: b=S[...,:3]*S[...,3:]+(1-S[...,3:])*.8; Image.fromarray((b*255).clip(0,255).astype('u1')).resize((1400,1400),Image.LANCZOS).save(sys.argv[1])
