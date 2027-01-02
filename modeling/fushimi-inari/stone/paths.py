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
    heal(m); check(m,name); save('stone/'+name,m)      # the strips beside it come from nature/strips.py
def scallop(m,line,s0,s1,seed):
    """wavy black edging of cast pieces on the side of the posts, 4 cm high"""
    R=np.random.default_rng(seed+50); w=.17
    for side in (-1,1):
        for s in np.arange(s0,s1,w+.004):
            if R.random()<.06: continue
            p,d=line.at(s,side*(.735+R.normal(0,.006))); a=math.atan2(d[0,1],d[0,0])+R.normal(0,.03); x=np.linspace(-w/2,w/2,9); y=.016*np.cos(x/w*2*np.pi); P=np.c_[x,y,np.zeros(9)]; z=ground(p)[0]+R.normal(0,.004)-.012; sweep(m,[(-.008,-.05),(.008,-.05),(.008,.036),(.005,.041),(-.005,.041),(-.008,.036)],P,(0,0,1),'sumi_foot',M=place((*p[0],z),a)@turn('x',R.normal(0,3)),size=(1.6,1))
def way(name,line,s0,s1,w,n,seed,rows=(.40,.60),edge=.22,**k):
    from hill import top; m=Mesh(); strip(m,line,s0,s1,bond(w,n),top,rows=rows,seed=seed,**k)
    if edge: [edging(m,line,s0,s1,a,b,top,(.7,1.2),seed+3+i,**k) for i,(a,b) in enumerate(((-w/2-edge,-w/2),(w/2,w/2+edge)))]
    heal(m); check(m,name); save('stone/'+name,m)
def long_way(name,line,s0,s1,w,n,seed,**k):
    """rows of long stones that run with the path: the long joints go through, the short ones are out of step"""
    from hill import top; m=Mesh(); R=np.random.default_rng(seed); e=np.linspace(-w/2,w/2,n+1)+np.r_[0,R.normal(0,.012,n-1),0]
    for i in range(n): edging(m,line,s0+(R.uniform(0,.5) if i else 0)*0,s1,e[i],e[i+1],top,(.34,.95),seed*10+i,joint=.010,bump=.0022,step=.0030,tilt=.004,round_=.009,moss=(.35,2.6),**k)
    heal(m); check(m,name); save('stone/'+name,m)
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
    Q=np.array(Q); m=Mesh(); slabs(m,Q,H(Q.reshape(-1,2)).reshape(-1,4),mat,seed=seed,**k); heal(m); check(m,name); save('stone/'+name,m)
def main():
    for i in range(4): save('stone/peb%d'%i,pebbles(.60,r=(.015,.030),seed=i))
    import importlib.util as iu; q=iu.spec_from_file_location('sitefork',HERE+'/site/fork.py'); SF=iu.module_from_spec(q); q.loader.exec_module(SF); __import__('joints').main()      # both tunnels, joints as photographed
    import fork_stone; fork_stone.main(); __import__('joints').worn('fork_way_left',LEFT,warm=(1.03,1.03,.84),run=(11.6,16.,__import__('joints').JOIN[1])); __import__('joints').worn('fork_way_right',RIGHT,seed=64,warm=(1.03,1.03,.84),run=(22.,30.,__import__('joints').JOIN[1]))      # front paving, kerbs, drain and the first metres of both ways
    a,b,c,d=S_(HILL,(102.58,22.1)),S_(HILL,(114.80,21.5)),S_(HILL,(72.40,33.2)),S_(HILL,(92.19,33.4)); e1,e2=S_(HILL,(83.93,33.3)),S_(HILL,(87.99,33.3))      # right up to the steps, no trough between
    import hill; way('hill0',HILL,0,c,4.6,5,50,**hill.LAY); way('hill01',HILL,e1,e2,6.2,7,55,**hill.LAY); way('hill1',HILL,d,a,4.2,5,60,**hill.LAY); long_way('hill2',HILL,b,HILL.len-3.6,1.64,6,70,**hill.LAY); hill.hill_way((('hill0',0,c,2.52),('hill01',e1,e2,3.32),('hill1',d,a,2.32),('hill2',b,HILL.len-3.6,.82))); hill.square()
    for n,s in STAIRS.items():
        if n=='gate': continue      # approach/front.py
        m=Mesh(); stairs(m,s['foot'],s['n'],s['tread'],s['z0'],s['z1'],seed=ord(n[0]),length=(.9,1.5),inlay=.33 if n=='hill' else 0.,cheek=.30 if n in('back1','back2','hill') else 0.); heal(m); check(m,'stairs '+n); save('stone/stairs_'+n,m)
    setts(); field('podium',None,(-6.4,6.5,-7.5,7.5),.55,1.1,95); field('court_axis',None,(6.6,33.1,-3.2,3.2),.60,1.15,96); field('upper_axis',None,(36.1,42.5,-9,10),.60,1.1,97)
    # the soil and every other ground surface: site/floor.py, run it after this file
    json.dump(PL,open(OUT+'/place_stone.json','w')); print('placed',len(PL))
    keep=dict(clear=[[list(map(float,p)) for p in f['poly']] for f in [*FLAT.values(),dict(poly=rect(-36,-5,-17,-4.5)),dict(poly=rect(-18,-3,4.5,27.5))]],lines=[dict(pts=l.p[::4].round(2).tolist(),half=h) for l,h in ((SANDO,7.),(HILL,2.2),(RIGHT,1.5),(LEFT0,1.5),(END,2.4))]); json.dump(keep,open(OUT+'/keep.json','w'))
if __name__=='__main__': main()
