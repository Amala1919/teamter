"""Puts the foxes together: figure, collar and bib, what they hold in the mouth, bronze plinth. python3 foxes.py [names] [q=1]"""
from fox import *
BASE=.042      # stone foxes sit on a slab of their own
SHIFT=.055      # the middle of the footprint over the origin (share of the height)
def stand(m,H=.45,lx=.37,ly=.62,mat='bronze',tint=(1,1,1),z00=0.,size=(1,1)):
    """the stand under the foxes: table on rolled feet with a cusped edge, slab with a running wave, box with fluted panels. Top at z00+H"""
    from shapely.geometry import LineString,Point; from lanterns import scroll; k=dict(tint=tint,size=size); S_=H/.45; zt=.185*S_; zs=.092*S_; q=Mesh(); sim=lambda g,e=.0006:g.simplify(e).buffer(0)
    for w,d,a in ((lx,ly,0),(ly,lx,90),(lx,ly,180),(ly,lx,270)):
        rv=zt*.44; o=w-2*rv*.98; x=np.linspace(-o,o,121); cu=zt*.60-.016*S_*np.abs(np.sin(np.pi*(x/o*3.5+.5)))-.012*S_*np.exp(-(x/(.10*o))**2)+.030*S_*(np.abs(x/o))**6*0; top=Polygon([(-w,zt),(-w,rv),(-w+rv,rv),(-o-.01,zt*.56),*zip(x,cu),(o+.01,zt*.56),(w-rv,rv),(w,rv),(w,zt)]).buffer(0); g=unary_union([top]+[Point(s*(w-rv),rv).buffer(rv) for s in (-1,1)]).buffer(-.004*S_).buffer(.004*S_)
        lines=[]
        for s in (-1,1): c=scroll(rv*.80,rv*.10,1.75,(s*(w-rv),rv),np.pi/2 if s>0 else np.pi/2,s); lines.append(LineString(c).buffer(.0042*S_)); lines.append(Point(s*(w-rv),rv).buffer(rv*.07))
        lines.append(LineString(np.c_[x[4:-4],cu[4:-4]+.016*S_]).buffer(.0028*S_)); M=turn('z',a)@move(0,-d+.030,0)@turn('x',90); plate(q,sim(g.difference(unary_union(lines)).intersection(box(-w+.0005,-1,w-.0005,1))),.030,mat,bev=.0035*S_,seg=3,M=M,back=True,**k); plate(q,sim(g.buffer(-.003)),.030,mat,bev=.001,seg=1,M=turn('z',a)@move(0,-d+.053,0)@turn('x',90),**k)
    for sx in (-1,1):
        for sy in (-1,1): plate(q,box(-.030*S_,-.030*S_,.030*S_,.030*S_),zt,mat,bev=.016*S_,seg=4,M=move(sx*(lx-.034*S_),sy*(ly-.034*S_),0),**k)
    block(q,(-lx+.012,-ly+.012,zt*.72),(lx-.012,ly-.012,zt-.001),mat,bev=.003,**k)
    def slab(hx,hy,z0,prof):
        r=.012; an=[a for a0 in (0,90,180,270) for a in np.radians(a0+np.linspace(0,90,6))]; ce=[(sx,sy) for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)) for _ in range(6)]; n=np.array([(np.cos(a),np.sin(a)) for a in an]); p=np.array([(sx*(hx-r),sy*(hy-r)) for sx,sy in ce])+n*r; p=np.r_[p,p[:1]]; n=np.r_[n,n[:1]]; u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; A_,B_=smooth_line(np.array(prof),40)
        for i,((o0,h0),(o1,h1)) in enumerate(zip(prof[:-1],prof[1:])):
            P=np.stack([np.c_[p+n*o,np.full(len(p),z0+h)] for o,h in ((o0,h0),(o1,h1))]); N=np.stack([np.c_[-n*e[0],np.full(len(p),-e[1])] for e in (A_[i],B_[i])]); q.add('solid',P.reshape(-1,3),grid_tri(2,len(p)),np.stack([np.stack([u,u]),np.repeat([[h0+o0],[h1+o1]],len(p),1)],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),**k)
        o,h=prof[-1]; [q.add('solid',np.c_[t_,np.full(3,z0+h)],[(0,1,2)],t_,mat,nrm=(0,0,1),**k) for t_ in tris(Polygon(p+n*o))]
    f=S_; b=np.linspace(0,np.pi/2,5); hx,hy=lx-.030,ly-.030; slab(hx,hy,zt,[(.010*f,0),(.010*f,.006*f),(0,.012*f),(0,.064*f),(.008*f,.066*f)]+[(.008*f+.006*f*np.sin(a),.072*f-.006*f*np.cos(a)) for a in b]+[(.014*f,.082*f)]+[(.014*f-.008*f*(1-np.cos(a)),.084*f+.008*f*np.sin(a)) for a in b])
    for w,d,a in ((hx,hy,0),(hy,hx,90),(hx,hy,180),(hy,hx,270)):      # wave in a frame on the edge of the slab
        M=turn('z',a); zc=zt+.038*f; nw=max(3,int(w*2/(.17*f))); x=np.linspace(-w+.035*f,w-.035*f,nw*14+1); tube(q,np.c_[x,np.full(len(x),-d-.0005),zc+.0095*f*np.sin((x/w)*np.pi*nw)],.0042*f,mat,n=10,M=M,**k); e=[(-w+.016*f,zc),(-w+.026*f,zc+.018*f),(w-.026*f,zc+.018*f),(w-.016*f,zc),(w-.026*f,zc-.018*f),(-w+.026*f,zc-.018*f),(-w+.016*f,zc)]; tube(q,np.array([(a_*(1-t)+c_*t,-d-.0003,b_*(1-t)+d_*t) for (a_,b_),(c_,d_) in zip(e[:-1],e[1:]) for t in (0,.33,.66)]+[(e[0][0],-d-.0003,e[0][1])]),.0025*f,mat,n=8,M=M,**k)
    z1=zt+zs; hx,hy=lx*.79,ly*.86; h=H-z1; slab(hx,hy,z1,[(.008*f,0),(.008*f,.008*f),(.001,.014*f),(0,.016*f)])
    for w,d,a in ((hx,hy,0),(hy,hx,90),(hx,hy,180),(hy,hx,270)):
        c=.042*f; nn=1 if w<.45*f else 2; L_=(2*w-c*(nn+1))/nn; y0,y1=.018*f,h-.030*f; M=turn('z',a)@move(0,-d+.016*f,z1+.016*f)@turn('x',90); holes=[]
        for i in range(nn):
            x0=-w+c+i*(L_+c); g=box(x0,y0,x0+L_,y1).difference(unary_union([Point(px,py).buffer(.017*f) for px in (x0,x0+L_) for py in (y0,y1)])); holes.append(g); nf=int(L_/(.027*f)); st=(L_-.030*f)/nf
            for j in range(nf): xx=x0+.015*f+(j+.5)*st; yy=np.linspace(y0+.016*f,y1-.016*f,5); tube(q,np.c_[xx+0*yy,yy,0*yy+.003*f],[st*.30]+[st*.40]*3+[st*.30],mat,n=12,M=M@np.diag([1,1,.8,1.]),**k)
            ring=g.buffer(.0075*f).difference(g.buffer(.0030*f)); plate(q,sim(ring),.0035*f,mat,bev=.0012*f,seg=1,M=M@move(0,0,.0155*f),back=False,**k)
        plate(q,sim(box(-w+.0002,0,w-.0002,h-.0165*f).difference(unary_union(holes))),.016*f,mat,bev=.0025*f,M=M,back=False,**k); q.add('solid',np.array([(-w+.01,.005,.002),(w-.01,.005,.002),(w-.01,h-.03*f,.002),(-w+.01,h-.03*f,.002)])@M[:3,:3].T+M[:3,3],[(0,1,2),(0,2,3)],[(0,0),(2*w,0),(2*w,h),(0,h)],mat,nrm=M[:3,2],**k)
    [q.add('solid',np.c_[t_,np.full(3,H)],[(0,1,2)],t_,mat,nrm=(0,0,1),**k) for t_ in tris(box(-hx,-hy,hx,hy))]; m.join(q,move(0,0,z00))
BT=(.80,.86,.82)
def make(name,S,yaw,gape,hold,mat,pl=0.,q=1.,cells=(270,720),tg=(140000,165000),pitch=-8,bibk={},cl=(1,1,1),hem=(.8,.7,.7),seed=1):
    o=dict(yaw=yaw,gape=gape,pitch=pitch,flame=mat!='bronze'); m=Mesh()
    if hold=='scroll': o['extra']=scroll_sdf(o)
    f=lambda p:field(p,o); v,t,n=sculpt(o,int(cells[0]*(q if q<1 else 1)),int(cells[1]*(q if q<1 else 1)),[int(x*q) for x in tg]); sk,ed=shade(f,v,n); pl0=pl; pl=pl or BASE; M=move(0,S*SHIFT,pl)@np.diag([S,S,S,1.]); V=v*S+A(0,S*SHIFT,pl); R=np.random.default_rng(seed)
    if mat=='bronze':      # dark green skin, paler bloom of verdigris where rain stands, worn brighter on the ridges
        hol=np.clip((1.0-sk)*1.7,0,1)[:,None]; edge=np.clip((.86-ed)*2.2,0,1)[:,None]*(1-hol); up=np.clip(n[:,2],0,1)[:,None]; run_=np.clip(wave(V*A(1,1,.16),seed+8,.10)-.55,0,1)[:,None]*np.clip(1-np.abs(n[:,2:3]),0,1); tt=A(*BT)*(1-.66*hol**.8)*(1+.13*wave(V,seed+2,.5)[:,None])+A(.42,.50,.46)*.55*run_+A(.34,.36,.32)*(.35*edge+.30*up*(1-hol)); sz=np.c_[np.clip(.4+hol[:,0],0,2),np.full(len(v),1.)]
    else:      # granite: dark in the hollows, lichen and moss on shoulders, paws, tail root; pale where the rain washes
        wet=np.clip(1.15-sk,0,1)[:,None]; up=np.clip(n[:,2],0,1)[:,None]; tt=(1.02-.62*wet**1.2+.10*up)*(1+.07*wave(V,seed,.30)[:,None])*A(1.12,1.10,1.06); low=np.clip(1-v[:,2]/.45,0,1); sz=np.c_[np.clip(.35+1.9*low+1.3*wet[:,0]+.6*wave(V,seed+4,.25),0,3),np.clip(.7+1.3*wet[:,0]+.5*wave(V,seed+5,.2),0,3)]
    boxuv(m,V,t,n,mat,off=(R.uniform(0,1),R.uniform(0,1)),tint=tt,size=sz)
    P,B,T=bib(o,seed=seed,**dict(dict(drop=.145,Wf=1.6),**bibk)); cm='cloth_red'; c=Mesh(); cloth(c,P,cm,.0022/S*1.0,.48*S,.20*S,tint=cl,hem=(.11,hem)); m.join(c,M); band(m,B,.030,'cloth_white',S,M,th=.0026,seed=seed); writing(m,B,.030,S,M); knot(m,B,'cloth_white',M,(1,1,1),S)
    if hold=='key': key(m,o,M,'bronze',tuple(np.array(BT)*1.1))
    if hold=='jewel': jewel(m,o,M,*(('gold',(.80,.74,.60)) if mat=='bronze' else (mat,(1.25,1.22,1.18))))
    if hold=='rice': rice(m,o,M,tint=(1.1,1.08,1.02))
    if pl0: stand(m,pl+.003,.37,.62,'bronze',BT)
    else: stone(m,(-.215*S,-(.335-SHIFT)*S,0.),(.215*S,(.415+SHIFT)*S,BASE+.004),mat,r=.006,amp=.0012,seed=5,size=(2,1.2),tint=(1.,.98,.95),step=.05)
    done(name,m,height=S+pl); return m
JOBS=dict(
 fox_bronze_key=dict(S=1.33,yaw=-54,gape=13.,hold='key',mat='bronze',pl=.44,seed=1),
 fox_bronze_jewel=dict(S=1.33,yaw=52,gape=21.,hold='jewel',mat='bronze',pl=.44,seed=2),
 fox_stone_scroll=dict(S=.75,yaw=-32,gape=19.,hold='scroll',mat='granite_smooth',seed=3,cells=(250,600),cl=(1.1,1.9,2.0),hem=(.9,.9,.7)),
 fox_stone_jewel=dict(S=.75,yaw=30,gape=21.,hold='jewel',mat='granite_smooth',seed=4,cells=(250,600)),
 fox_stone_rice=dict(S=.75,yaw=-10,gape=14.,hold='rice',mat='granite_smooth',seed=5,cells=(250,600),cl=(1.08,1.3,1.3)))
if __name__=='__main__':
    q=1.; W=[]
    for a in sys.argv[1:]:
        if a.startswith('q='): q=float(a[2:])
        else: W.append(a)
    for n,k in JOBS.items():
        if not W or n in W: make(n,q=q,**k)
