"""The floor of the wood in kinds, so that it changes from place to place: floor_deep (dry leaves in layers, curled, 2 to 12 cm), floor_humus (crumbs, bits and a few leaves for places where dark earth shows; the earth itself is painted into the ground, out/soil_spots.json), floor_twig (twigs, acorns with their cups), floor_needle (brown sprays of cedar and cypress), heap (leaves piled against the upper side of a trunk), footmoss (low cushions between the roots) -> geo/plants
python3 litter.py [kind ...]"""
import strips; from strips import *
def field(rs,half=.70):
    strips.GX0,strips.GX1,strips.GY0,strips.GY1=-half,half,-half,half; strips.NX=strips.NY=int(round(2*half/RES))+1; n=strips.NX; b=Bed(rs); g=lambda s:(lambda q:q/q.std())(gaussian_filter(rs.normal(0,1,(n,n)),s)); return b,g
def spots(rs,Rd,k,cl=.045,num=5,floor_=.30):
    cx=rs.uniform(-1,1,(num,2))*Rd; q=rs.uniform(-Rd,Rd,(5*k,2)); r=np.linalg.norm(q,axis=1); w=np.clip((Rd-r)/(.25*Rd),0,1)*(floor_+(1-floor_)*np.exp(-((q[:,None]-cx[None])**2).sum(2)/cl).sum(1).clip(0,1)); return q[rs.choice(len(q),k,replace=False,p=w/w.sum())]
def sizes(b,n,at,LK,med=.055,sg=.40,**k):
    """leaves from 2 to 12 cm, the large ones first"""
    l=np.sort(np.clip(med*np.exp(b.rs.normal(0,sg,n)),.020,.125))[::-1]; 
    for p in np.array_split(l,5): b.leaves(len(p),at,LK,size=(p.min(),p.max()),**k)
def dome(b,g,name,Rx,Ry,top,rough,tint,uvm=1.,m=45):
    """a thin patch of earth or moss whose ragged edge dips below the ground"""
    rs=b.rs; x=np.linspace(-Rx*1.25,Rx*1.25,m); y=np.linspace(-Ry*1.25,Ry*1.25,m); X,Y=np.meshgrid(x,y); a=np.arctan2(Y/Ry,X/Rx); r=np.hypot(X/Rx,Y/Ry); w=1+sum(.16/k**.6*np.cos(k*a+rs.uniform(0,6.28))*rs.uniform(.4,1) for k in (2,3,5,8)); u=np.clip((w-r)/.38,-1,1); n1,n2,n3=g(16),g(6),g(2.2); H=lambda X,Y:n1[cell(X,Y)]*rough+n2[cell(X,Y)]*rough*.5+n3[cell(X,Y)]*rough*.28; Z=top*np.where(u>0,1-(1-u)**2,u*1.6)+H(X,Y)*np.clip(u+.25,0,1)-.004
    t=np.exp(.22*n1[cell(X,Y)]+.16*n2[cell(X,Y)]); skin(b.m,np.stack([X,Y,Z],-1),name,uv=np.stack([X+rs.uniform(0,9),Y+rs.uniform(0,9)],-1)*uvm,tint=(t[...,None]*tint).reshape(-1,3),size=(.25,0)); n=strips.NX; yy,xx=np.mgrid[0:n,0:n]*RES+strips.GX0; from scipy.ndimage import map_coordinates; b.H=map_coordinates(Z,[(yy-y[0])/(y[1]-y[0]),(xx-x[0])/(x[1]-x[0])],order=1,mode='nearest').clip(-.004,None); return b
def acorns(b,n,at):
    """acorns 1.6 to 2.2 cm and empty cups"""
    rs=b.rs
    for x,y in at(n):
        l=rs.uniform(.016,.022); w=l*rs.uniform(.50,.62); cup=rs.random()<.35; a=rs.uniform(0,6.28); d=A(math.cos(a),math.sin(a),rs.normal(0,.12)); u=unit(np.cross(d,UP)); v=np.cross(u,d); t=np.linspace(0,1,6) if not cup else np.linspace(0,.42,4); r=w/2*np.array([.25,.80,1.,.93,.55,.06]) if not cup else w/2*np.array([.30,.95,1.12,1.10]); th=np.linspace(0,2*np.pi,8); z=b.H[cell(A(x),A(y))][0]+w*.42; P=np.array([x,y,z])+d*(t[:,None,None]-.5)*l+(u*np.cos(th)[None,:,None]+v*np.sin(th)[None,:,None])*r[:,None,None]; c=(A(.9,.62,.38) if not cup else A(.75,.66,.52))*rs.uniform(.7,1.3); skin(b.m,P,'bark_shii',tint=c*A(1.1,1.,.9),size=(.02,0))
def sprays(b,n,at):
    """brown cord-like sprays of cedar, flat on the ground"""
    from conifers import CORD,FAN; rs=b.rs; P=at(n); z=b.H[cell(P[:,0],P[:,1])]+.004; a=rs.uniform(0,6.28,n); d=np.c_[np.cos(a),np.sin(a),rs.normal(0,.06,n)]; nn=unit(UP+ball(rs,n)*.25); h=rs.random(n)<.7; ti=tone(rs,n,.28,.05)
    b.F.add('sugi_dead',CORD,np.c_[P,z][h],d[h],nn[h],rs.uniform(.06,.17,h.sum()),ti[h]*1.5); b.F.add('hinoki_dead',FAN,np.c_[P,z][~h],d[~h],nn[~h],rs.uniform(.07,.16,(~h).sum()),ti[~h]*1.3)
def deep(v): rs=RNG(1900+v); b,g=field(rs); b.H=.008*g(14)+.004*g(5); at=lambda k:spots(rs,.64,k,.06,6,.45); b.crumbs(160,at); sizes(b,430,at,leaf_kinds(False),.050,.38,press=.42,tilt=.22); b.twig(7,at); sizes(b,250,at,leaf_kinds(True),.060,.42,press=.55,tilt=.34); b.done('floor_deep_%s'%'abc'[v],damp=A(.40,.41,.46))
def humus(v): rs=RNG(1910+v); b,g=field(rs); b.H=.003*g(10); at=lambda k:spots(rs,.66,k,.07,6,.35); b.crumbs(520,at,(.003,.014)); b.twig(12,at); sizes(b,26,at,leaf_kinds(True),.048,.45,press=.7,tilt=.20); sprays(b,10,at); b.done('floor_humus_%s'%'abc'[v],damp=A(.40,.40,.42))
def twigs_(v):
    rs=RNG(1920+v); b,g=field(rs); b.H=.004*g(12); at=lambda k:spots(rs,.60,k,.07,4,.5); b.crumbs(170,at,(.004,.020)); sizes(b,60,at,leaf_kinds(True),.050,.45,press=.6,tilt=.25); b.twig(26,at)
    for x,y in at(9): a=rs.uniform(0,6.28); l=rs.uniform(.16,.55); t=np.linspace(-.5,.5,9); w=np.cumsum(rs.normal(0,.010,9)); q=np.c_[x+np.cos(a)*l*t-np.sin(a)*w,y+np.sin(a)*l*t+np.cos(a)*w]*.9; z=b.H[cell(q[:,0],q[:,1])]; b.tw.append((np.c_[q,np.maximum(z,z.max()*.5)+.004],np.linspace(.0048,.0016,9)*rs.uniform(.6,1.25)))
    acorns(b,int(rs.integers(9,18)),at); b.done('floor_twig_%s'%'abc'[v],damp=A(.42,.42,.46))
def needle(v): rs=RNG(1930+v); b,g=field(rs); b.H=.005*g(12); at=lambda k:spots(rs,.62,k,.08,5,.5); b.crumbs(120,at); sprays(b,150,at); sizes(b,40,at,leaf_kinds(True),.050,.4,press=.6,tilt=.25); b.twig(8,at); b.done('floor_needle_%s'%'abc'[v],damp=A(.42,.42,.46))
def heap(v):
    rs=RNG(1940+v); b,g=field(rs); dome(b,g,'soil',.34,.105,.050,.0040,A(.7,.66,.62),m=39); q=lambda k:np.c_[np.clip(rs.normal(0,.27,k),-.62,.62),np.clip(rs.normal(0,.095,k),-.40,.40)]; b.crumbs(90,q); sizes(b,240,q,leaf_kinds(False),.050,.38,press=.35,tilt=.30); b.twig(6,q); sizes(b,150,q,leaf_kinds(True),.062,.40,press=.5,tilt=.40); b.done('heap_%s'%'abc'[v],damp=A(.40,.41,.46))
def footmoss(v):
    rs=RNG(1950+v); b,g=field(rs); dome(b,g,'moss',.26,.17,.024,.0045,A(1.1,1.1,.9),m=35); k=900; P=np.c_[rs.normal(0,.13,k),rs.normal(0,.085,k)]; z=b.H[cell(P[:,0],P[:,1])]; ok=z>.006; P,z=P[ok],z[ok]; n=len(P); d=unit(UP+ball(rs,n)*.7); b.F.add('mossy',[tpl([(-.18,0,0),(.18,0,0),(0,1,0)],[(0,1,2)])],np.c_[P,z-.001],d,ball(rs,n),rs.uniform(.006,.013,n),tone(rs,n,.25,.10)*1.2); b.leaves(4,lambda k:np.c_[rs.normal(0,.12,k),rs.normal(0,.08,k)],leaf_kinds(True),size=(.04,.08),press=.7); b.done('footmoss_%s'%'abc'[v],damp=A(.75,.78,.70))
def cushions(v):
    """moss as it grows: single cushions of 3 to 26 cm with thickness and ragged rims, earth and bits between them, never one cloth"""
    rs=RNG(1960+v); b,g=field(rs); R0=(.30,.42,.36,.24)[v]; n=(9,15,11,6)[v]; C=[]; H0=.003*g(12); b.H=H0.copy(); yy,xx=np.mgrid[0:strips.NX,0:strips.NX]*RES+strips.GX0; wob=.30*g(7)+.16*g(2.5); lump=np.zeros_like(H0); hi=np.zeros_like(H0)
    for i in range(n):
        r=float(np.clip(np.exp(rs.normal(np.log(.060),.55)),.018,.13)); 
        for _ in range(40):
            a=rs.uniform(0,6.28); d=R0*np.sqrt(rs.random()); c=A(np.cos(a)*d,np.sin(a)*d*.8)
            if all(np.hypot(*(c-q[0]))>(r+q[1])*.80 for q in C): break
        C.append((c,r)); e=rs.uniform(.75,1.3); u=(xx-c[0])/e; w=(yy-c[1])*e; d=np.clip(np.hypot(u,w)/r+wob*min(1.,.04/r+.35),0,None); h=(.20+.16*rs.random())*r+.004; z=h*np.sqrt(np.clip(1-d*d,0,1)); k=z>lump; lump=np.where(k,z,lump); hi=np.where(k,rs.random(),hi)
    lump*=(1+.22*g(3)); b.H=H0+lump; M=121; x=np.linspace(-.52,.52,M); X,Y=np.meshgrid(x,x); c=cell(X,Y); Z=np.where(lump[c]>.0025,b.H[c]-.0035,-.03); TR=grid_tri(M,M); on_=lump[c].ravel()>.0025; TR=TR[on_[TR].any(1)]; nz_=np.stack([-np.gradient(Z,x,axis=1),-np.gradient(Z,x,axis=0),np.ones_like(Z)],-1).clip(-3,3); b.m.add('solid',np.stack([X,Y,Z],-1).reshape(-1,3),TR,np.stack([X+rs.uniform(0,9),Y],-1).reshape(-1,2),'moss',nrm=unit(nz_.reshape(-1,3)),tint=(np.exp(.18*g(6))[c][...,None]*A(.62,.68,.55)).reshape(-1,3),size=(.0,0)); N=int(lump[lump>.0025].size*RES*RES/7.5e-6); q=rs.uniform(-.5,.5,(N*12,2)); ok=lump[cell(q[:,0],q[:,1])]>.0025; P=q[ok][:N]; c=cell(P[:,0],P[:,1]); gy,gx=np.gradient(gaussian_filter(b.H,1.2),RES); nn=unit(np.c_[-gx[c],-gy[c],np.ones(len(P))]); d=unit(nn+ball(rs,len(P))*.75); s_=unit(np.cross(d,ball(rs,len(P))+1e-6)); l=rs.uniform(.0045,.0105,len(P)); w=rs.uniform(.0008,.0016,len(P)); o=np.c_[P,b.H[c]-.0025]
    V=np.stack([o-s_*w[:,None],o+s_*w[:,None],o+d*l[:,None]],1).reshape(-1,3); t=(np.exp(.22*g(9)[c]+rs.normal(0,.20,len(P)))*(.75+.5*hi[c]))[:,None,None]*np.array([.45,.45,1.45])[None,:,None]*np.where((hi[c]>.55)[:,None,None],A(1.1,1.02,.95),A(.82,1.,.95))*np.exp(rs.normal(0,.05,(len(P),1,3))); b.m.add('leaf',V,np.arange(len(V)).reshape(-1,3),np.zeros((len(V),2)),'mossy',nrm=np.repeat(unit(nn+d*.5),3,0),tint=np.clip(t,.08,1.9).reshape(-1,3)); at=lambda k:rs.normal(0,R0*.6,(k,2)).clip(-.6,.6); b.crumbs(150,at,(.003,.012)); sprays(b,3,at); sizes(b,9,at,leaf_kinds(True),.045,.45,press=.6,tilt=.25); b.done('cushion_%s'%'abcd'[v],damp=A(.72,.74,.68))
ALL=dict(cushion=cushions,deep=deep,humus=humus,twig=twigs_,needle=needle,heap=heap,footmoss=footmoss)
if __name__=='__main__': [ALL[k](v) for k in (sys.argv[1:] or ALL) for v in range(4 if k=='cushion' else 3)]
