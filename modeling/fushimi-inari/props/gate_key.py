"""The north fox of the gate with stand and granite, after the photographs: geo/props/gate_key (figure, key, bib), gate_stand, gate_granite. Fox frame: looks to -y, letters of the granite on the -x face, z=0 = top of the granite. python3 gate_key.py [fox] [stand] [granite] [q=1]"""
from fox_gate import *; import stand_gate as SG; from pedestal import course,lettered,blockmesh
ZT=SG.BOX[3]
def patina(m,f,v,t,n,seed,lines=None,mat='bronze',paint=None):
    """blue-grey skin, dark in the hollows, ochre-green where rain runs, milky on worn ridges"""
    a=np.clip(run(f,v+n*.014)/.014,0,1.2); b=np.clip(run(f,v+n*.045)/.045,0,1.2); ed=np.clip(-run(f,v-n*.012)/.012,0,1.2); hol=np.clip((1.02-.45*a-.55*b)*1.5,0,1)[:,None]; edge=np.clip((.88-ed)*2.,0,1)[:,None]; up=np.clip(n[:,2],0,1)[:,None]
    c0=vn(v,seed,.16)[:,None]; c1=vn(v,seed+1,.050)[:,None]; run_=np.clip(vn(v*A(1,1,.13),seed+2,.020)*.7+vn(v*A(1,1,.2),seed+3,.06)*.6-.35,0,1)[:,None]*np.clip(1-np.abs(n[:,2:3])*.8,0,1)
    b0=vn(v,seed+4,.33)[:,None]; w3=v+.02*np.stack([vn(v,seed+7+i,.08) for i in range(3)],-1); blot=np.clip(vn(w3,seed+5,.085)*.9+vn(w3,seed+6,.03)*.45,-1.6,1.6)[:,None]; fl=np.clip(vn(w3*A(1,1,.35),seed+12,.011)*.8+vn(w3,seed+13,.022)*.5,-1.5,1.5)[:,None]
    tt=A(.90,.94,1.04)*np.exp(.24*blot+.16*b0+.10*fl)*(1+A(-.10,.0,.12)*np.clip(c0,-1,1)); tt=tt*(1-.60*hol)+A(.46,.45,.32)*(.75*run_*(1+.5*fl)+.45*edge*(.5+.5*c1.clip(-1,1)))*(1-.6*hol)+A(.34,.37,.38)*up*(1-hol)*np.clip(.6+.5*c0,0,1)
    if paint is not None: tt=tt*paint(v,n,vn(v,seed+9,.05)[:,None])
    if lines is not None: tt=tt*(1-.25*lines[:,None])+A(.95,.86,.52)*.62*lines[:,None]*np.clip(.55+.6*c1,0,1.2)
    boxuv(m,v,t,n,mat,off=(.3+seed*.17,.6),tint=np.clip(tt,.05,3),size=np.c_[np.zeros(len(v)),np.clip(.7+hol[:,0],0,2)])
def soot(v,n,w):
    """what rain never reaches stays dark and brownish: breast and belly between the legs, under the cloth, the backs of the upper arms; grease under the jaw"""
    x,y,z=(v+.012*w).T; s=lambda a,b,q:sst(a,b,q); br=s(.135,.095,np.abs(x-XM+.005))*s(-.02,-.09,y)*s(.80,.70,z)*s(.2,-.3,n[:,1]); sh=s(.395,.425,z)*s(.80,.70,z)*s(-.00,-.06,y); R_=sh*s(.07,.11,x); L_=sh*s(-.07,-.11,x); lo=s(.06,.10,x)*s(.44,.38,z)*s(-.10,-.16,y)*np.clip(.55+.5*w[:,0],0,1); k=1-.62*br-.58*R_-.34*L_-.42*lo; H=(v-A(*HEAD['pos']))@hframe()[0]; jaw=s(.34,0.,np.abs(H[:,2]+.125)/.1)*0+s(-.065,-.095,H[:,2]+.45*(-H[:,1]-.05))*s(-.03,.03,-H[:,1])*(L(H)<.26); nose=s(.190,.206,-H[:,1]-.48*(H[:,2]+.080))*s(.25,-.1,n@hframe()[0][:,2])*(L(H)<.26); k=k*(1-.55*jaw)*(1-.60*nose)
    return np.clip(k,.2,1)[:,None]*(1+A(.14,.02,-.14)*(br+.5*jaw)[:,None])*(1+A(-.06,.0,.08)*(R_+L_)[:,None])
def fox(q=1.):
    o={}; f=lambda p:field2(p,o); v,t,n=sculpt2(o,.0050/q,.0032/q,(int(190000*q),int(210000*q))); m=Mesh(); patina(m,f,v,t,n,3,paint=soot); key2(m,o,'bronze',(.95,.92,.95)); P,smp=bib2(o,**BIB); c=Mesh(); FX.cloth(c,P,'cloth_red',.0024,.62,.20,tint=(1.18,1.15,1.15),hem=(.045,(1.10,1.05,1.05))); m.join(c); neckband(m,smp,tint=(.98,.86,.90)); names(m,P); strip(m); return m
BIB=dict()
def names(m,P):
    """thin brush writing of the giver down the left and the right edge of the cloth"""
    nv,nu=P.shape[:2]
    for it,(r0,r1,c0,c1) in (('bib_l',(8,nv-4,9,26)),('bib_r',(8,nv-12,nu-50,nu-28))):
        if it not in sheet_items(): continue
        Q=P[r0:r1,c0:c1]; N=unit(np.cross(np.gradient(P,axis=1),-np.gradient(P,axis=0)))[r0:r1,c0:c1]; s=np.sign((N*(Q-P.mean((0,1)))).sum()); N=N*s; a,b,c,d=sheet_items()[it]['uv']; U,V=np.meshgrid(np.linspace(a,c,Q.shape[1]),np.linspace(d,b,Q.shape[0])); X=(Q+N*.0022); T=grid_tri(*Q.shape[:2]); w=np.cross(X[0,1]-X[0,0],X[1,0]-X[0,0])@N[0,0]>0; m.add('sign',X.reshape(-1,3),T if w else T[:,::-1],np.stack([U,V],-1).reshape(-1,2),'props',nrm=N.reshape(-1,3))
STRIP=[(.150,-.105,1.010),(.180,-.105,.962),(.198,-.105,.905),(.236,-.105,.843)]
def strip(m):
    """the loose end of the band behind the shoulder"""
    p=curve(STRIP,14); w=np.interp(np.linspace(0,1,14),[0,.3,.75,1.],[.005,.009,.014,.002]); d=unit(np.gradient(p,axis=0)); s=unit(np.cross(d,A(-.3,-.9,-.3))); P=np.stack([p-s*w[:,None],p,p+s*w[:,None]],1); c=Mesh(); FX.cloth(c,P,'cloth_white',.0016,.05,.25); m.join(c)
def moss(v,n,w):
    """ochre-green dust in the sunk grounds of the panels, blue-black on the lower lip of the slab and on the rolls"""
    x,y,z=v.T; s=lambda a,b,q:sst(a,b,q); hx=np.where(z>.3134,SG.BOX[0],SG.SLAB[0]); hy=np.where(z>.3134,SG.BOX[1],SG.SLAB[1]); dep=np.minimum(hx-np.abs(x),hy-np.abs(y)); g=s(.0025,.0050,dep)*s(.016,.010,dep)*((z>.232)&(z<.298)|(z>.358)&(z<.466)); lip=s(.235,.222,z)*s(.200,.208,z); r=np.hypot(np.where(y<-.55,np.abs(x)-.168,9.),z-.09); rol=s(.07,.03,r)
    return (1+A(.26,.20,.0)*(g*np.clip(.8+.5*w[:,0],.2,1.3))[:,None])*(1-.30*lip[:,None])*(1-A(.24,.18,.06)*(rol*np.clip(.75+.6*w[:,0],0,1))[:,None])
def stand(q=1.):
    v,t,n=SG.build(.0034/q,int(260000*q)); SG.field(v[:10]); m=Mesh(); patina(m,SG.field,v,t,n,21,SG.lines(v)*1.,paint=moss)
    block(m,(-.215,-.430,.002),(.215,.430,.165),'bronze',bev=.02,tint=(.16,.14,.12)); return m
def granite(tt=(1.,1.,1.)):
    """top slab with the letters on the long west face, the next step, the courses below"""
    m=Mesh(); X,L_,H,ex,ey=.4474,.725,.2793,.1404,.1733; mat='granite_smooth'; w=.205; G=unary_union([shapely.affinity.affine_transform(glyph(c),[w,0,0,w,x-w/2,-.139-w/2]).buffer(.0032) for c,x in (('奉',-.365),('献',.325))]); k=dict(tint=tt,size=(.15,1.2))
    letterstone(m,(-X,-L_,-H),(X,L_,0),mat,dict(x=G),r=.007,step=.12,carvekw=dict(depth=.022,slope=1.2,levels=5,fill_tint=np.array(tt)*A(1.35,1.25,1.05),fsize=(.3,1.6)),**k); hx,hy=X+ex,L_+ey
    for i,(z0,z1) in enumerate(((-.62,-H-.0022),)): course(m,hx,hy,z0,z1,2,2,71+i,mat,size=(.2,1.2),base=tt,r=.009,amp=.0012)
    course(m,hx+.20,hy+.20,-.94,-.622,2,3,81,mat,size=(.3,1.2),base=tt,r=.009); block(m,(-hx-.25,-hy-.25,-2.1),(hx+.25,hy+.25,-.945),mat,bev=.01,tint=tt); return m
if __name__=='__main__':
    q=1.; W=[a for a in sys.argv[1:] if '=' not in a]
    for a in sys.argv[1:]:
        if a.startswith('q='): q=float(a[2:])
    if not W or 'fox' in W: done('gate_key',fox(q))
    if not W or 'stand' in W: done('gate_stand',stand(q))
    if not W or 'granite' in W: done('gate_granite',granite())
