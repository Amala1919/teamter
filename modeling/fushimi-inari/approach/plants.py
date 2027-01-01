"""Clipped plants: round azaleas, low hedges for the walls, box hedge, tall hedge beside the second torii; real small leaves -> geo/approach/azalea_*, hedge_*"""
from common import *
def leafs(m,mat,O,D,F,L,W,tint,out=None,k=.5,hexa=True,fold=.22,droop=.12,bucket='leaf'):
    """leaves in bulk. O stalk ends, D directions of the tips, F faces, L lengths, W widths; out = directions away from the plant, mixed into the normals by k"""
    O,D,F=[np.asarray(v,float) for v in (O,D,F)]; n=len(O); L,W=[np.broadcast_to(np.asarray(v,float),n) for v in (L,W)]; D=unit(D); X=unit(np.cross(D,F)); Z=np.cross(X,D)
    V=A((0,0,0),(-.5,.34,1),(.5,.34,1),(-.38,.70,1),(.38,.70,1),(0,1,0)) if hexa else A((0,0,0),(-.5,.45,1),(.5,.45,1),(0,1,0)); T=np.array([(0,2,1),(1,2,4),(1,4,3),(3,4,5)] if hexa else [(0,2,1),(1,2,3)])
    x=V[None,:,0]*W[:,None]; y=V[None,:,1]*L[:,None]; z=fold*np.abs(x)-droop*y*V[None,:,1]; P=O[:,None]+X[:,None]*x[...,None]+D[:,None]*y[...,None]+Z[:,None]*z[...,None]; Nf=Z if out is None else unit(Z*(1-k)+np.asarray(out)*k*np.sign((Z*out).sum(1,keepdims=True)+1e-9)); fl=(Nf*Z).sum(1)<0; Nf[fl]*=-1
    sd=np.sign(V[:,0])[None,:,None]; N=unit(Nf[:,None]-X[:,None]*sd*fold*.8); tri=(T[None]+np.arange(n)[:,None,None]*len(V)).reshape(-1,3); tt=np.broadcast_to(np.asarray(tint,float),(n,3)); c=np.repeat(tt[:,None],len(V),1)*np.where(V[:,2]==0,1.06,1.)[None,:,None]; m.add(bucket,P.reshape(-1,3),tri,np.tile(V[:,:2]*.9+(.5,0),(n,1)),mat,nrm=N.reshape(-1,3),tint=c.reshape(-1,3))
def greens(R,n,base=(1.,1.,1.),val=.16,hue=.10,old=.0,oldc=(4.2,1.5,.9)):
    v=np.exp(R.normal(0,val,n)); h=R.normal(0,hue,n); t=np.c_[v*(1+1.4*h),v*(1+.35*h),v*(1-1.1*h)]*A(*base); w=R.random(n)<old; t[w]=t[w]*A(*oldc); return np.clip(t,.25,7)
def twigset(m,O,D,L,r=.0016,mat='bark_kusu',tint=(.55,.5,.45)):
    """three-sided thin twigs in bulk"""
    O,D=np.asarray(O,float),unit(np.asarray(D,float)); n=len(O); a=unit(np.cross(D,A(.3,.2,.93))); b=np.cross(D,a); L=np.broadcast_to(np.asarray(L,float),n); r=np.broadcast_to(np.asarray(r,float),n); an=np.radians([0,120,240]); N=np.stack([a*np.cos(t)+b*np.sin(t) for t in an],1); P=np.concatenate([O[:,None]+N*r[:,None,None],(O+D*L[:,None])[:,None]+N*r[:,None,None]*.5],1); T=[]
    for j in range(3): k=(j+1)%3; T+=[(j,k,k+3),(j,k+3,j+3)]
    T=(np.array(T)[None]+np.arange(n)[:,None,None]*6).reshape(-1,3); m.add('solid',P.reshape(-1,3),T,np.tile([(0,0),(.01,0),(.02,0),(0,.1),(.01,.1),(.02,.1)],(n,1)),mat,nrm=np.concatenate([N,N],1).reshape(-1,3),tint=tint,size=(.4,.5))
def coat(m,R,P,N,l,w,mat,base,deep=.05,hexa=True,sprig=.012,jit=.75,old=.02,stand=.35,hue=.10,oldc=(4.2,1.5,.9)):
    """leaves on a clipped surface: places P with outward N; whorls of leaves at the cut ends of twigs, some deeper inside, a few shoots that stand out"""
    n=len(P); t=R.random(n)**2.*deep; O=P-N*t[:,None]; a=unit(R.normal(0,1,(n,3))); a=unit(a-N*(a*N).sum(1,keepdims=True)); D=unit(a*.8+N*(stand+R.normal(0,.28,(n,1)))+A(0,0,.22)); F=unit(N*.9+R.normal(0,jit*.5,(n,3))+A(0,0,.35)); s=np.exp(R.normal(0,.20,n)); sh=(1-.58*(t/deep)); tin=greens(R,n,base,old=old,hue=hue,oldc=oldc)*sh[:,None]; leafs(m,mat,O,D,F,l*s,w*s*R.uniform(.85,1.15,n),tin,N,.45,hexa)
    k=max(1,int(n*sprig)); i=R.choice(n,k,replace=False); d=unit(N[i]*.8+A(0,0,.55)+R.normal(0,.3,(k,3))); L=R.uniform(.05,.13,k); twigset(m,P[i]-N[i]*.03,d,L+.03,.0013,tint=(.75,.85,.5)); j=np.repeat(np.arange(k),7); f=np.tile(np.linspace(.25,1,7),k); ph=np.tile(np.arange(7)*2.4,k)+R.uniform(0,6,k)[j]; e=unit(np.cross(d,A(.1,.2,1))); g=np.cross(d,e); r=e[j]*np.cos(ph)[:,None]+g[j]*np.sin(ph)[:,None]; leafs(m,mat,P[i][j]-N[i][j]*.03+d[j]*((L[j]+.03)*f)[:,None],unit(r*.8+d[j]*.7),unit(d[j]-r*.3),l*1.0,w*.9,greens(R,len(j),A(*base)*(1.25,1.2,1.),old=0),N[i][j],.3,hexa)
def dome(a,h,R,n,lump=.05,seed=0):
    """places on a clipped dome: radius a, height h, a little irregular, drawn in where it meets the ground"""
    u=R.uniform(.03,1,n*2); ph=R.uniform(0,2*np.pi,n*2); w=[RNG(seed+i).uniform(0,6.28,3) for i in range(4)]
    def f(ph,u):
        t=np.arcsin(np.clip(u,0,1)); p=2.5; c,s=np.cos(t),np.sin(t); q=(np.abs(c)**p+np.abs(s)**p)**(-1/p); g=1+lump*(np.sin(2*ph+w[0][0])*.5+np.sin(3*ph+w[1][0]+2*t)*.35+np.sin(5*ph+4*t+w[2][0])*.28+np.sin(9*ph+w[3][0])*np.cos(7*t+w[3][1])*.2); tuck=1-.16*np.clip(1-u/.34,0,1)**1.6; return np.stack([a*g*q*c*tuck*np.cos(ph),a*g*q*c*tuck*np.sin(ph),h*g*q*s],-1)
    P=f(ph,u); e=1e-3; N=unit(np.cross(f(ph+e,u)-P,f(ph,np.clip(u+e,0,1))-P)); ok=np.isfinite(N).all(1)&(np.abs(N).sum(1)>.5); return P[ok][:n],N[ok][:n]
def azalea(a=.46,h=.62,seed=0,q=1.,base=(.74,.82,.77)):
    m=Mesh(); R=RNG(seed); ar=2*np.pi*a*a+2*np.pi*a*h*.5; n=int(ar*1e4/2.1*2.1*q); P,N=dome(a,h,R,n,seed=seed); up=.35+.65*np.clip((P[:,2:]/h),0,1); coat(m,R,P,N,.027/q**.5,.0115/q**.5,'grass',base,.05,True,.0016,old=.03,oldc=(2.6,.8,.7)); s=Mesh(); lathe(s,[(a*.45,-.05),(a*.72,h*.12),(a*.83,h*.35),(a*.78,h*.62),(a*.52,h*.82),(0,h*.90)],'soil',n=14,tint=(.35,.33,.28)); m.join(s)
    k=26; ph=R.uniform(0,6.28,k); twigset(m,np.c_[np.cos(ph)*.05,np.sin(ph)*.05,np.full(k,-.03)],np.c_[np.cos(ph),np.sin(ph),R.uniform(.5,1.6,k)],a*.95,.005); return m
def hedge(L=2.,w=.7,h=1.3,leaf=(.030,.014),seed=0,base=(1.,1.,1.),foot=.16,ends='',q=1.,lump=.028,mat='kashi',cover=2.0,rnd=.05,old=.02,stems=5,deep=.07,sprig=.0035,hexa=True,oldc=(2.8,1.1,.9)):
    """clipped hedge: L long (x), w deep, h high, module repeats along x; ends: 'l','r' also clipped there; foot = height where the leaves thin out"""
    m=Mesh(); R=RNG(seed); ph=R.uniform(0,6.28,(12,2)); fx=R.integers(1,7,12); fy=R.uniform(.5,6,12); wob=lambda s,t,o:lump*sum(np.sin(2*np.pi*fx[i]*s/L+ph[i,0]+o*1.7)*np.sin(fy[i]*t*2.2+ph[i,1]+o) for i in range(12))/2.6; la=leaf[0]*leaf[1]*.66; faces=[('f',L*h,A(0,-1,0)),('b',L*h,A(0,1,0)),('t',L*w,A(0,0,1))]+[(e,w*h,A(-1 if e=='l' else 1,0,0)) for e in ends]; PP,NN=[],[]
    for e,ar,nn in faces:
        n=int(ar/la*cover*q); s=R.uniform(0,1,n); t=R.uniform(0,1,n); u=lambda s,t:None
        def f(s,t):
            if e in 'fb': sg=-1 if e=='f' else 1; z=t*h; o=wob(s*L,z,0 if e=='f' else 2)-rnd*np.clip((z-(h-rnd*1.6))/(rnd*1.6),0,1)**2-.05*np.clip((foot*1.6-z)/(foot*1.6),0,1); return np.stack([s*L-L/2,sg*(w/2+o),z],-1)
            if e=='t': y=(t-.5)*w; o=wob(s*L,y,5)*.5-rnd*np.clip((np.abs(y)-(w/2-rnd*1.6))/(rnd*1.6),0,1)**2; return np.stack([s*L-L/2,y,h+o],-1)
            sg=-1 if e=='l' else 1; z=t*h; y=(s-.5)*w; o=wob(y,z,7)-rnd*np.clip((z-(h-rnd*1.6))/(rnd*1.6),0,1)**2-rnd*np.clip((np.abs(y)-(w/2-rnd*1.6))/(rnd*1.6),0,1)**2; return np.stack([sg*(L/2+o),y,z],-1)
        P=f(s,t); d=1e-3; N=np.cross(f(s+d,t)-P,f(s,t+d)-P); N=unit(N*np.sign((N*nn).sum(1,keepdims=True)+1e-12)); keep=R.random(n)<(1. if e=='t' else np.clip((P[:,2]-foot*.25)/(foot*1.3),0,1)**.8); PP.append(P[keep]); NN.append(N[keep])
    P,N=np.concatenate(PP),np.concatenate(NN); coat(m,R,P,N,leaf[0]/q**.5,leaf[1]/q**.5,mat,base,deep,hexa,sprig,old=old,oldc=oldc)
    c=max(.11,deep*1.75); b0=foot*1.15; M=[(-L/2+(c if 'l' in ends else 0),-w/2+c,b0),(L/2-(c if 'r' in ends else 0),w/2-c,h-c*.8)]; m.box(M[0],M[1],'soil',tint=(.30,.30,.22),skip=('' if 'l' in ends else 'x')+('' if 'r' in ends else 'X'))
    k=int(stems*L); x=(np.arange(k)+.5+R.uniform(-.3,.3,k))*L/k-L/2
    for i in range(k): y=R.normal(0,w*.10); tube(m,[(x[i],y,-.06),(x[i]+R.normal(0,.03),y+R.normal(0,.02),h*.22),(x[i]+R.normal(0,.05),y+R.normal(0,.03),h*.5)],[.016,.012,.009],'bark_kusu',n=8,tint=(.8,.75,.7))
    j=int(70*L); i=R.integers(0,k,j); z=R.uniform(.05,h*.6,j); d=np.c_[R.normal(0,.5,j),R.choice([-1,1],j)*R.uniform(.5,1,j),R.uniform(.2,1.1,j)]; twigset(m,np.c_[x[i],np.zeros(j),z],d,w*.52,.0032); return m
if __name__=='__main__':
    T=dict(azalea_a=lambda:azalea(.46,.62,1),azalea_b=lambda:azalea(.58,.70,2,base=(.84,.87,.77)),azalea_c=lambda:azalea(.36,.46,3,base=(.67,.80,.77)),
        hedge_low=lambda:hedge(2.,.62,.42,(.024,.011),11,(.70,.81,.77),mat='grass',foot=.06,rnd=.07,lump=.022,cover=1.65,sprig=.0016),hedge_low_end=lambda:hedge(1.,.62,.42,(.024,.011),12,(.70,.81,.77),mat='grass',foot=.06,ends='r',rnd=.07,lump=.022,cover=1.65,sprig=.0016),
        hedge_box=lambda:hedge(2.,.72,1.30,(.032,.016),13,(.74,.82,.77),mat='grass',hexa=False),hedge_box_end=lambda:hedge(1.,.72,1.30,(.032,.016),14,(.74,.82,.77),mat='grass',ends='r',hexa=False),
        hedge_tall=lambda:hedge(2.,.95,2.08,(.046,.021),15,(1.80,1.60,1.20),mat='shii',foot=.34,lump=.045,old=.06,oldc=(3.0,.85,.9),deep=.10),hedge_tall_end=lambda:hedge(1.,.95,2.08,(.046,.021),16,(1.80,1.60,1.20),mat='shii',foot=.34,ends='r',lump=.045,old=.06,oldc=(3.0,.85,.9),deep=.10))
    for n,f in T.items():
        if len(sys.argv)<2 or any(a in n for a in sys.argv[1:]): done(n,f())
