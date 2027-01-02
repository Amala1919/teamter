"""Everything one walks on: paving, steps, pebble beds, drain, and the soil around -> geo/stone/*, geo/land/*, out/place_stone.json, out/keep.json"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from slabs import *; from plan import *; from scipy.spatial import cKDTree
H=lambda q:ground(q); S_=lambda l,p:float(l.sd([p])[0][0]); PL=[]
def thing(n,M,**k): PL.append(dict(geo=n,m=np.asarray(M)[:3].round(5).ravel().tolist(),**k))
def bond(w,n,edge=None):
    """edges of a row of n stones over the width w; every second row is shifted"""
    def f(i,R):
        c=np.linspace(-w/2,w/2,n+1); c[1:-1]+=(w/n/2*(.5 if i%2 else -.5))+R.normal(0,.03,n-1); return c
    return f
def tunnel(name,line,seed,s1=None,s0=.10):
    L=s1 or line.len; m=Mesh(); strip(m,line,s0,L,[-.385,.385],H,rows=(.25,.52),seed=seed,joint=.010,bump=.0018); edging(m,line,s0,L,-.555,-.385,H,(.60,.92),seed+1,joint=.010); edging(m,line,s0,L,.385,.555,H,(.60,.92),seed+2,joint=.010); sys.path.insert(0,HERE+'/halls'); import wood; wood.heal(m);      # not beyond the end of the line: there stones have no length
    check(m,name); save('stone/'+name,m)      # the strips beside it come from nature/strips.py
def scallop(m,line,s0,s1,seed):
    """wavy black edging of cast pieces on the side of the posts, 4 cm high"""
    R=np.random.default_rng(seed+50); w=.17
    for side in (-1,1):
        for s in np.arange(s0,s1,w+.004):
            if R.random()<.06: continue
            p,d=line.at(s,side*(.735+R.normal(0,.006))); a=math.atan2(d[0,1],d[0,0])+R.normal(0,.03); x=np.linspace(-w/2,w/2,9); y=.016*np.cos(x/w*2*np.pi); P=np.c_[x,y,np.zeros(9)]; z=ground(p)[0]+R.normal(0,.004)-.012; sweep(m,[(-.008,-.05),(.008,-.05),(.008,.036),(.005,.041),(-.005,.041),(-.008,.036)],P,(0,0,1),'sumi_foot',M=place((*p[0],z),a)@turn('x',R.normal(0,3)),size=(1.6,1))
def way(name,line,s0,s1,w,n,seed,rows=(.40,.60),edge=.22,**k):
    m=Mesh(); strip(m,line,s0,s1,bond(w,n),H,rows=rows,seed=seed,**k)
    if edge: [edging(m,line,s0,s1,a,b,H,(.7,1.2),seed+3+i,**k) for i,(a,b) in enumerate(((-w/2-edge,-w/2),(w/2,w/2+edge)))]
    check(m,name); save('stone/'+name,m)
def long_way(name,line,s0,s1,w,n,seed,**k):
    """rows of long stones that run with the path: the long joints go through, the short ones are out of step"""
    m=Mesh(); R=np.random.default_rng(seed); e=np.linspace(-w/2,w/2,n+1)+np.r_[0,R.normal(0,.012,n-1),0]
    for i in range(n): edging(m,line,s0+(R.uniform(0,.5) if i else 0)*0,s1,e[i],e[i+1],H,(.34,.95),seed*10+i,joint=.010,bump=.0022,step=.0032,tilt=.004,round_=.012,moss=(.35,2.6),**k)
    check(m,name); save('stone/'+name,m)
def clear_way(name,line):
    """takes the stones of a place away where a tunnel runs on over them"""
    m=Mesh.load(GEO+'/stone/%s.npz'%name); a=m.arrays()['solid']; T=a['tri']; c=a['pos'][T].mean(1); s,d=line.sd(c[:,:2]); keep=~((np.abs(d)<1.05)&(s>.3)&(s<line.len-.02)); m.b['solid']['tri']=[T[keep]]; save('stone/'+name,m)
FRONT_=12.75      # metres of the approach in front of the stairs that belong to approach/front.py (lane that widens, setts in arcs)
def setts():
    """the approach: small split granite cubes in bent courses, made as squares of 1.2 m"""
    for v in range(5):
        R=np.random.default_rng(900+v); m=Mesh(); Q=[]; n=12; h=1.2/n
        for j in range(n):
            c=np.linspace(-.6,.6,13)+(h*.5 if j%2 else 0); c=c[:-1] if j%2 else c; c=np.r_[c[0],c[1:-1]+R.normal(0,.006,len(c)-2),c[-1]]; y0,y1=-.6+j*h,-.6+(j+1)*h
            for a,b in zip(c[:-1],c[1:]): d=R.normal(0,.0022,(4,2)); Q.append(np.array([(a,y0),(b,y0),(b,y1),(a,y1)])+d)
            if j%2: Q.append(np.array([(-.6,y0),(c[0],y0),(c[0],y1),(-.6,y1)])); Q.append(np.array([(c[-1],y0),(.6,y0),(.6,y1),(c[-1],y1)]))
        Q=np.array(Q); slabs(m,Q,np.zeros((len(Q),4)),'q_pave',joint=.012,round_=.010,deep=.05,bump=.0022,step=.0022,tilt=.014,seed=900+v,tint=(.66,.90),moss=(.15,1.6),inner=1,corner=.008); save('stone/sett%d'%v,m)
    m=Mesh(); R=np.random.default_rng(8); L=SANDO.len; W=4.8; N=8; Q=[]
    for i,s in enumerate(np.arange(L-FRONT_,2.,-1.2)):      # the lane of the gods: eight slabs wide, joints in line; its wide end before the stairs is made by approach/front.py
        for a in range(N): d0,d1=-W/2+a*W/N,-W/2+(a+1)*W/N; Q.append([SANDO.at(s-1.2,d1)[0][0],SANDO.at(s-1.2,d0)[0][0],SANDO.at(s,d0)[0][0],SANDO.at(s,d1)[0][0]])
    Q=np.array(Q); slabs(m,Q,H(Q.reshape(-1,2)).reshape(-1,4),'q_pave',joint=.005,round_=.004,bump=.0008,step=.0009,tilt=.0006,seed=8,tint=(.93,1.10),moss=(.05,.7),corner=.004,inner=2); check(m,'lane'); save('stone/lane',m); R=np.random.default_rng(9)
    for s in np.arange(SANDO.len-FRONT_-.6,.5,-1.2)[::-1]:
        for d in np.r_[-(3.0+1.2*np.arange(8)),3.0+1.2*np.arange(8)]:
            p,t=SANDO.at(s,d); a=math.atan2(t[0,1],t[0,0]); f=.5; gx=(ground(p+t*f)-ground(p-t*f))[0]/(2*f); M=place((*p[0],ground(p)[0]),a)@turn('y',-math.degrees(math.atan(gx)))@turn('z',90+180*int(R.integers(2))); thing('stone/sett%d'%R.integers(5),M)
def field(name,poly,hallframe,w,l,seed,mat='q_pave',**k):
    """running bond in a rectangle given in axis coordinates u0,u1,v0,v1"""
    u0,u1,v0,v1=hallframe; R=np.random.default_rng(seed); Q=[]; v=v0; i=0
    while v<v1-.05:
        ve=min(v+w,v1); u=u0-(l/2 if i%2 else 0)
        while u<u1-.02:
            a,b=max(u,u0),min(u+l*R.uniform(.85,1.15),u1); u=b
            if b-a>.12: Q.append([hall(a,v),hall(b,v),hall(b,ve),hall(a,ve)])
        v=ve; i+=1
    Q=np.array(Q); m=Mesh(); slabs(m,Q,H(Q.reshape(-1,2)).reshape(-1,4),mat,seed=seed,**k); check(m,name); save('stone/'+name,m)
def main():
    for i in range(4): save('stone/peb%d'%i,pebbles(.60,r=(.015,.030),seed=i))
    import importlib.util as iu; q=iu.spec_from_file_location('sitefork',HERE+'/site/fork.py'); SF=iu.module_from_spec(q); q.loader.exec_module(SF); __import__('joints').main()      # both tunnels, joints as photographed
    import fork_stone; fork_stone.main(); __import__('joints').worn('fork_way_left',LEFT)      # front paving, kerbs, drain and the first metres of both ways
    a,b,c,d=S_(HILL,(102.3,22.2)),S_(HILL,(115.2,21.5)),S_(HILL,(72.3,33.2)),S_(HILL,(92.4,33.4)); e1,e2=S_(HILL,(84.1,33.3)),S_(HILL,(87.9,33.3))
    way('hill0',HILL,0,c,4.6,5,50); way('hill01',HILL,e1,e2,6.2,7,55); way('hill1',HILL,d,a,4.2,5,60); long_way('hill2',HILL,b,HILL.len-3.6,1.64,6,70); way('end',END,0,END.len,5.2,6,80); clear_way('end',LEFT)
    for n,s in STAIRS.items():
        if n=='gate': continue      # approach/front.py
        m=Mesh(); stairs(m,s['foot'],s['n'],s['tread'],s['z0'],s['z1'],seed=ord(n[0]),length=(.9,1.5) if n!='gate' else (1.2,2.0)); check(m,'stairs '+n); save('stone/stairs_'+n,m)
    setts(); field('podium',None,(-6.4,6.5,-7.5,7.5),.55,1.1,95); field('court_axis',None,(6.6,33.1,-3.2,3.2),.60,1.15,96); field('upper_axis',None,(36.1,42.5,-9,10),.60,1.1,97)
    # soil and courts in squares of 16 m: fine near the walked lines
    g=np.load(OUT+'/ground.npz'); Z,K=g['z'],g['kind']; x0,y0,st=float(g['x0']),float(g['y0']),float(g['step']); T=cKDTree(np.concatenate([l.p for l in (SANDO,HILL,RIGHT,LEFT,END)]+[np.array([hall(u,v) for u in np.arange(-6,78,4.) for v in np.arange(-18,30,4.)])])); m={}; R=np.random.default_rng(5); from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
    low=np.where((K==1)|(K==3),.085,0.); low=np.where(K==3,.16,low); dp=distance_transform_edt((K==0)|(K==6))*0; path=distance_transform_edt(~np.isin(K,(1,2,3,4)))*st; n1=gaussian_filter(R.normal(0,1,Z.shape),1.2); n1/=n1.std(); n2=gaussian_filter(R.normal(0,1,Z.shape),5); n2/=n2.std(); n3=gaussian_filter(R.normal(0,1,Z.shape),22); n3/=n3.std(); soilmask=np.isin(K,(0,5,6)); fade=np.clip(path/.8,0,1)*soilmask; ZZ=Z-low+(n1*.012+n2*.03)*fade
    wl=np.clip(.30+.55*np.clip(path/1.6,0,1)+.18*n2,0,1); ws=np.clip(.95*np.exp(-path/1.1)+.10*n2+.10*(n3>1.1),0,1); wm=np.clip(.33+.24*n3+.16*n2+.25*np.exp(-np.abs(path-.7)/.5),0,1)
    import fork_stone; fs=fork_stone.SF; YY,XX=np.mgrid[:Z.shape[0],:Z.shape[1]]; fq=fs.to_frame(np.stack([x0+XX*st,y0+YY*st],-1)); fm=(fq[...,1]>3.3)&(fq[...,1]<34)&(np.abs(fq[...,0])<16); fl,fr=fs.near(fs.way('LEFT'),*fq[fm].T),fs.near(fs.way('RIGHT'),*fq[fm].T); k=(np.abs(fl[1])>.45)&(np.abs(fr[1])>.45)&(fl[1]<2.6)&(fr[1]>-2.6); k=np.flatnonzero(fm)[k]; wl.ravel()[k]=1.; ws.ravel()[k]=.06; wm.ravel()[k]*=.4      # dry leaves lie closed round the marker stone and between the two rows
    ZZ[(np.abs(fq[...,0])<3.0)&(fq[...,1]>-1.0)&(fq[...,1]<3.2)]-=.06      # there lies the trodden earth of fork_stone.py
    C=Mesh(); nx,ny=Z.shape[1]-1,Z.shape[0]-1; B=int(16/st); far=Mesh(); cnt=0
    for j in range(0,ny,B):
        for i in range(0,nx,B):
            cx,cy=x0+(i+B/2)*st,y0+(j+B/2)*st; d=T.query([cx,cy])[0]; k=1 if d<22 else 4 if d<75 else 16; I=np.arange(i,min(i+B,nx)+1,k); J=np.arange(j,min(j+B,ny)+1,k); JJ,II=np.meshgrid(J,I,indexing='ij'); P=np.stack([x0+II*st,y0+JJ*st,ZZ[JJ,II]],-1); q=K[J[:-1]+k//2][:,I[:-1]+k//2] if k>1 else np.minimum(K[JJ,II][:-1,:-1],9); N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); r,c=P.shape[:2]; tri=grid_tri(r,c); cell=np.tile(q.ravel(),2); W=np.stack([wl,ws,wm],-1)[JJ,II]
            for ks,mat in (((0,1,2,3,5,6),'mix:litter+soil+moss'),((4,),'gravel_white')):
                w=np.isin(cell,ks)
                if w.any(): u=np.unique(tri[w]); re=np.zeros(r*c,int); re[u]=np.arange(len(u)); (C if k==1 else far).add('solid',P.reshape(-1,3)[u],re[tri[w]],P.reshape(-1,3)[u][:,:2],mat,nrm=N.reshape(-1,3)[u],tint=W.reshape(-1,3)[u] if mat[:3]=='mix' else (1,1,1)); cnt+=int(w.sum())
            if k>1 or d<40:      # skirts against gaps between the grids
                for e,nn in ((P[0],(0,-1,0)),(P[-1][::-1],(0,1,0)),(P[:,0][::-1],(-1,0,0)),(P[:,-1],(1,0,0))): v=np.r_[e-(0,0,.6),e]; far.add('solid',v,grid_tri(2,len(e)),v[:,:2],'mix:litter+soil+moss',nrm=(0,0,1),tint=(.8,.2,.4))
    save('land/near',C); save('land/far',far); print('ground triangles',cnt)
    json.dump(PL,open(OUT+'/place_stone.json','w')); print('placed',len(PL))
    keep=dict(clear=[[list(map(float,p)) for p in f['poly']] for f in [*FLAT.values(),dict(poly=rect(-36,-5,-17,-4.5)),dict(poly=rect(-18,-3,4.5,27.5))]],lines=[dict(pts=l.p[::4].round(2).tolist(),half=h) for l,h in ((SANDO,7.),(HILL,2.2),(RIGHT,1.5),(LEFT0,1.5),(END,2.4))]); json.dump(keep,open(OUT+'/keep.json','w'))
if __name__=='__main__': main()
