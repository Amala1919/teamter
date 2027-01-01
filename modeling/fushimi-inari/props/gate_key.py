"""The two bronze foxes of the gate with their stands, and the two upper courses of granite under them, after photographs: geo/props/fox_bronze_key, fox_bronze_jewel (figure on its stand, z=0 = underside of the stand) and pedestal_gate_top (same frame, z=0 = its top, letters on both long faces). The foxes look to -y; all three are placed at scale 1.24. python3 gate_key.py [key] [jewel] [top] [q=1]"""
from fox_gate import *; import stand_gate as SG; from pedestal import course,lettered,blockmesh
ZT=SG.BOX[3]; BR='gate_bronze'; GR='gate_granite'
def patina(m,f,v,t,n,seed,lines=None,mat=BR,paint=None):
    """blue-grey skin, dark in the hollows, ochre-green where rain runs, milky on worn ridges"""
    a=np.clip(run(f,v+n*.014)/.014,0,1.2); b=np.clip(run(f,v+n*.045)/.045,0,1.2); ed=np.clip(-run(f,v-n*.012)/.012,0,1.2); hol=np.clip((1.02-.45*a-.55*b)*1.5,0,1)[:,None]; edge=np.clip((.88-ed)*2.,0,1)[:,None]; up=np.clip(n[:,2],0,1)[:,None]
    c0=vn(v,seed,.16)[:,None]; c1=vn(v,seed+1,.050)[:,None]; run_=np.clip((vn(v*A(1,1,.10),seed+2,.011)*.75+vn(v*A(1,1,.2),seed+3,.06)*.55-.62)*2.2,0,1)[:,None]*np.clip(1-np.abs(n[:,2:3])*.8,0,1)
    b0=vn(v,seed+4,.33)[:,None]; w3=v+.02*np.stack([vn(v,seed+7+i,.08) for i in range(3)],-1); blot=np.clip(vn(w3,seed+5,.085)*.9+vn(w3,seed+6,.03)*.45,-1.6,1.6)[:,None]; fl=np.clip(vn(w3*A(1,1,.35),seed+12,.011)*.8+vn(w3,seed+13,.022)*.5,-1.5,1.5)[:,None]
    tt=A(.90,.94,1.04)*1.14*np.exp(.02*blot+.03*b0+.12*fl+.10*np.clip(vn(v*A(1,1,.07),seed+15,.014),-1.6,1.6)[:,None]*np.clip(1-np.abs(n[:,2:3])*.7,0,1))*(1+A(-.03,.0,.035)*np.clip(c0,-1,1)); tt=tt*(1-np.where(v[:,2:3]>.90,.20,.42)*hol**1.3)+A(.52,.48,.34)*(.70*run_*(1+.5*fl)+.75*edge*(.5+.5*c1.clip(-1,1)))*(1-.6*hol)+A(.34,.37,.38)*up*(1-hol)*np.clip(.6+.5*c0,0,1)
    if paint is not None: tt=tt*paint(v,n,vn(v,seed+9,.05)[:,None])
    if lines is not None: tt=tt*(1-.25*lines[:,None])+A(1.40,1.15,.60)*.85*lines[:,None]*np.clip(.55+.6*c1,0,1.2)
    boxuv(m,v,t,n,mat,off=(.3+seed*.17,.6),tint=np.clip(tt,.05,3),size=np.c_[np.zeros(len(v)),np.clip(.7+hol[:,0],0,2)])
def soot(v,n,w):
    """what rain never reaches stays dark and brownish: breast and belly between the legs, under the cloth, the backs of the upper arms; grease under the jaw"""
    x,y,z=(v+.012*w).T; s=lambda a,b,q:sst(a,b,q); br=(1-s(-.17,-.21,y)*s(.42,.36,z))*s(.135,.095,np.abs(x-XM+.005))*s(-.02,-.09,y)*s(.80,.70,z)*s(.2,-.3,n[:,1]); sh=s(.395,.425,z)*s(.80,.70,z)*s(-.00,-.06,y); R_=sh*s(.07,.11,x); L_=sh*s(-.07,-.11,x); lo=s(.06,.10,x)*s(.44,.38,z)*s(-.10,-.16,y)*np.clip(.55+.5*w[:,0],0,1); k=1-.76*br-.58*R_-.34*L_-.42*lo; H=(v-A(*HEAD['pos']))@hframe()[0]; jaw=s(.34,0.,np.abs(H[:,2]+.125)/.1)*0+s(-.065,-.095,H[:,2]+.45*(-H[:,1]-.05))*s(-.03,.03,-H[:,1])*(L(H)<.26); nose=s(.190,.206,-H[:,1]-.48*(H[:,2]+.080))*s(.25,-.1,n@hframe()[0][:,2])*(L(H)<.26); q=H*A(1,-1,1)-A(.056,.077,.006); eye=np.exp(-(L(q*A(1,1,1.3))/.026)**2); under=s(.30,-.20,n[:,2])*s(.80,.88,z); lit=s(.415,.385,z)*s(-.12,-.18,y)*(x<0)+.55*s(-.05,-.11,x)*s(.75,.68,z); k=k*(1+.24*lit)*(1-.18*s(.06,.10,x)*s(.44,.38,z)*s(-.10,-.16,y)); k=k*(1-.72*under)*(1-.90*jaw)*(1-.74*nose)*(1-.12*eye)
    return np.clip(k,.12,1.3)[:,None]*(1+A(.14,.02,-.14)*(br+.5*jaw)[:,None])*(1+A(-.06,.0,.08)*(R_+L_)[:,None])*(1+A(-.34,.02,.10)*under[:,None])
FLIP=np.diag([-1.,1,1,1])
JEWEL=dict(head=dict(pos=(-.118,-.300,1.040),yaw=-46.,pitch=15.,roll=-4.),gape=25.)
def fox(q=1.,o=None):
    """the figure with cloth. o = JEWEL: the partner, head to the other side, mouth open round a ball"""
    jw=o is not None; o=o or {}; f=lambda p:field2(p,o); v,t,n=sculpt2(o,.0050/q,.0032/q,(int(150000*q),int(170000*q))); m=Mesh(); P,smp=bib2(o,**BIB); k=dict(tint=(1.40,.52,.52),hem=(.030,(1.30,.48,.48)))
    if jw: v=v*A(-1,1,1); n=n*A(-1,1,1); t=t[:,::-1]; P=P[:,::-1]*A(-1,1,1)
    patina(m,f if not jw else (lambda p:f(p*A(-1,1,1))),v,t,n,3+20*jw,paint=soot if not jw else (lambda v,n,w:soot(v*A(-1,1,1),n*A(-1,1,1),w)),mat=BR); ball(m,o) if jw else key2(m,o,BR,(.72,.70,.72)); c=Mesh(); FX.cloth(c,P,'cloth_red',.0024,.62,.20,**k); faded(c); m.join(c); b=Mesh(); neckband(b,smp,tint=(.98,.86,.90)); strip(b)
    if jw:      # the band is turned over like the figure, its letters are not
        it=sheet_items()['bib']['uv']; B=Mesh(); B.join(b,FLIP)
        for u in B.b['sign']['uv']: u[:,0]=it[0]+it[2]-u[:,0]
        b=B
    m.join(b); names(m,P); return m
def faded(c):
    """sun and rain on the red cotton: uneven, paler where it stands out, a little greyer at the hem"""
    B=c.b['solid']; zz=np.concatenate([p[:,2] for p in B['pos']]); lo,hi=zz.min(),zz.max()
    for i,p in enumerate(B['pos']): p=p.astype(float); h=(p[:,2]-lo)/(hi-lo); g=1+.10*vn(p*A(1,1,.30),81,.045)+.045*vn(p*A(1,1,.35),82,.016)+.03*vn(p,83,.006); pale=np.clip(.35*h+.30*vn(p,84,.11),0,.6)[:,None]; B['tint'][i]=(B['tint'][i]*g[:,None]*(1+(pale*A(.05,.10,.0)+np.clip(vn(p*A(1,1,.5),85,.060)+.2,0,1)[:,None]*A(.10,.55,.05)))).astype('f4')
def ball(m,o):
    """wish-granting jewel between the teeth, a line winding up to its point"""
    R_,H=hframe(o); c=H+R_@A(*U(.158,0,-.103)); B=R_@rot('x',-62); r=.030
    def f(p): q=(p-c)@B; z=q[:,2]; l=L(q); pol=np.arctan2(np.hypot(q[:,0],q[:,1]),z); a=np.arctan2(q[:,1],q[:,0]); g=np.abs((a+pol*5.2)/(2*np.pi)%1-.5); return l-r*(1+.24*np.exp(-(pol/.32)**2))+.0022*np.exp(-((.5-g)*2*np.pi*np.sin(pol)*r/.0030)**2)*sst(.10,.35,pol)
    v,t,n=mesh(f,c-r*1.5,c+r*1.5,r/26,9000); e=Mesh(); boxuv(e,v,t,n,BR,tint=(1.25,1.15,.95)); m.join(e,FLIP)
BIB=dict()
def names(m,P):
    """thin brush writing of the giver down the left and the right edge of the cloth"""
    nv,nu=P.shape[:2]
    for it,(r0,r1,c0,c1) in (('bib_l',(5,nv-4,3,32)),('bib_r',(6,nv-16,nu-46,nu-26))):
        if it not in sheet_items(): continue
        Q=P[r0:r1,c0:c1]; N=unit(np.cross(np.gradient(P,axis=1),-np.gradient(P,axis=0)))[r0:r1,c0:c1]; s=np.sign((N*(Q-P.mean((0,1)))).sum()); N=N*s; a,b,c,d=sheet_items()[it]['uv']; U,V=np.meshgrid(np.linspace(a,c,Q.shape[1]),np.linspace(d,b,Q.shape[0])); X=(Q+N*.0022); T=grid_tri(*Q.shape[:2]); w=np.cross(X[0,1]-X[0,0],X[1,0]-X[0,0])@N[0,0]>0; m.add('sign',X.reshape(-1,3),T if w else T[:,::-1],np.stack([U,V],-1).reshape(-1,2),'props',nrm=N.reshape(-1,3))
STRIP=[(.150,-.105,1.010),(.180,-.105,.962),(.212,-.112,.905),(.262,-.125,.838)]
def strip(m):
    """the loose end of the band behind the shoulder"""
    p=curve(STRIP,14); w=np.interp(np.linspace(0,1,14),[0,.3,.75,1.],[.005,.009,.015,.002]); d=unit(np.gradient(p,axis=0)); s=unit(np.cross(d,A(-.25,-.72,.62))); P=np.stack([p-s*w[:,None],p,p+s*w[:,None]],1); c=Mesh(); FX.cloth(c,P,'cloth_white',.0016,.05,.25); m.join(c)
def moss(v,n,w):
    """ochre-green dust in the sunk grounds of the panels, blue-black on the lower lip of the slab and on the rolls"""
    x,y,z=v.T; s=lambda a,b,q:sst(a,b,q); hx=np.where(z>.3134,SG.BOX[0],SG.SLAB[0]); hy=np.where(z>.3134,SG.BOX[1],SG.SLAB[1]); dep=np.minimum(hx-np.abs(x),hy-np.abs(y)); g=s(.0025,.0050,dep)*s(.016,.010,dep)*((z>.232)&(z<.298)|(z>.358)&(z<.466)); lip=s(.235,.222,z)*s(.200,.208,z); r=np.hypot(np.where(y<-.55,np.abs(x)-.168,9.),z-.09); rol=s(.07,.03,r)
    cn=np.exp(-((np.abs(x)-.300)/.016)**2-((np.abs(y)-.575)/.022)**2)*(z<.20)*np.clip(.5+1.1*vn(v*A(1,1,.06),97,.012),0,1.4); run2=np.clip(vn(v*A(1,1,.05),96,.0085)-.55,0,1.3)*np.clip(1-np.abs(n[:,2])*1.5,0,1)*(z<.315); return (1+run2[:,None]*A(.62,.55,.34))*A(.95,1.,1.05)*(1.10+A(.75,.60,.28)*cn[:,None])*(1+.10*np.clip(vn(v,98,.018),-1.5,1.5)[:,None])*(1+A(.26,.20,.0)*(g*np.clip(.8+.5*w[:,0],.2,1.3))[:,None])*(1-.30*lip[:,None])*(1-A(.20,.23,.30)*s(.212,.204,z)[:,None])*(1-A(.44,.34,.18)*(rol*np.clip(.75+.6*w[:,0],0,1))[:,None])
def stand(q=1.):
    v,t,n=SG.build(.0029/q,int(420000*q)); SG.field(v[:10]); m=Mesh(); gr=SG.vine(v*A(1,1,1)); patina(m,SG.field,v,t,n,21,SG.lines(v)*1.,paint=lambda a,b,c:moss(a,b,c)*(A(1.02,.97,.76)*.90+(1.05-A(1.02,.97,.76)*.90)*gr[:,None]))
    block(m,(-.215,-.455,.002),(.215,.455,.165),BR,bev=.03,tint=(.40,.36,.30)); return m
def granite(tt=(1.,1.,1.)):
    """top slab with the letters on both long faces, and the step under it; the lower courses belong to approach/front.py"""
    m=Mesh(); X,L_,H,ex,ey,Z=.4474,.725,.2793,.125,.093,.568; mat=GR; w=.205; G=unary_union([shapely.affinity.affine_transform(glyph(c),[w,0,0,w,x-w/2,-.139-w/2]).buffer(.0050) for c,x in (('奉',-.365),('献',.325))]); k=dict(tint=tt,size=(.15,1.2))
    letterstone(m,(-X,-L_,-H),(X,L_,0),mat,dict(x=G,X=G),r=.007,step=.022,carvekw=dict(depth=.036,slope=1.5,levels=5,fill_tint=np.array(tt)*A(.92,.94,.97),fsize=(.3,1.6)),**k); hx,hy=X+ex,L_+ey
    shade=G.difference(shapely.affinity.translate(G,.0072,-.0050)).buffer(-.0005).simplify(.0005)      # the left and upper walls of the strokes lie in the dark
    for sd in (-1,1): plate(m,shade,.0006,mat,bev=0,M=frame(A(sd*(X+.0009),0,0),A(0,1.*sd,0),A(0,0,1.),A(1.*sd,0,0)),tint=np.array(tt)*A(.34,.35,.37))
    R=np.random.default_rng(71)
    for i,(a,b) in enumerate(((-hx,-.046),(-.039,hx))):
        for j,(c,d) in enumerate(((-hy,hy),)): t=(1.,.96)[i]; stone(m,(a,c,-Z),(b,d,-H-.0024),mat,r=.009,amp=.0012,seed=60+2*i+j,step=.03,size=(.2,1.2),tint=np.multiply((t,t,t*.98),tt))
    for c in range(len(m.b['solid']['pos'])):      # years of rain: clouds, a dark foot, runs below the letters
        p=m.b['solid']['pos'][c]; z=p[:,2]; u=np.where(np.abs(p[:,0])>X-.002,p[:,1]*np.sign(-p[:,0])*-1,9.); run_=np.clip(vn(p*A(1,1,.10),41,.022)+.35,0,1)*sst(-.20,-.245,z)*(z>-H-.001)*(np.exp(-((u-.365)/.08)**2)+np.exp(-((u+.325)/.08)**2)+np.exp(-((u+.365)/.08)**2)+np.exp(-((u-.325)/.08)**2)); west=(np.abs(p[:,0])>X-.002)*(z>-H-.001); top_=(z>-H-.001)*np.exp(z/.050)*np.clip(vn(p*A(1,1,.12),48,.020)*.8+vn(p,49,.09)*.7-.1,0,1.4); g=(1+.045*vn(p,42,.22)+.03*vn(p*A(1,1,.3),50,.05)-.20*top_)*(1-west*(.15+.07*vn(p*A(1,1,.35),46,.05)+.05*vn(p,47,.16)+.14*sst(-.215,-.27,z)))-.16*np.exp(-((z+H)/.018)**2)*np.clip(.6+.6*vn(p,44,.06),0,1)*(z>-H-.001)-.20*run_; m.b['solid']['tint'][c]=(m.b['solid']['tint'][c]*(g[:,None]*A(1.,1.,1.02))).astype('f4')
    if 'scar' in sheet_items():
        ua,va,ub,vb=sheet_items()['scar']['uv']; U,V=np.meshgrid(np.linspace(0,1,3),np.linspace(0,1,3)); m.add('sign',np.stack([-.236+.25*U,np.full_like(U,-L_-.0007),-.236+.20*V],-1).reshape(-1,3),grid_tri(3,3),np.stack([ua+(ub-ua)*U,va+(vb-va)*V],-1).reshape(-1,2),'props',nrm=(0,-1,0))
    block(m,(-hx+.05,-hy+.05,-Z),(hx-.05,hy-.05,-H-.03),'soil',bev=.004,tint=(.35,.33,.3)); return m
def whole(f,q): m=Mesh(); m.join(stand(q)); m.join(f,move(0,0,ZT)); return m
if __name__=='__main__':
    q=1.; W=[a for a in sys.argv[1:] if '=' not in a]
    for a in sys.argv[1:]:
        if a.startswith('q='): q=float(a[2:])
    if not W or 'key' in W: done('fox_bronze_key',whole(fox(q),q),height=1.76)
    if not W or 'jewel' in W: done('fox_bronze_jewel',whole(fox(q*.8,JEWEL),q*.8),height=1.76)
    if not W or 'top' in W: done('pedestal_gate_top',granite(),top=0.)
