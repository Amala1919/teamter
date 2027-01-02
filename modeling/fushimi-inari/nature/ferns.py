"""Ferns for places where one can come near: every frond has a grooved stalk, leaflets that hang each at its own angle, notched to the rib, brown tips, gaps and broken ends -> geo/plants/fern_<a..d>_close, fern_<a..d>, fern_<a..d>_mid. Same size and frame as the ferns of small.py, so they can change places"""
from veg import *
KIND=dict(a=(10,.66,24,.34),b=(9,.47,20,.40),c=(7,.58,21,.34),d=(5,.30,15,.44))      # fronds, length, pairs of leaflets, longest leaflet as a share of the length
def frond(m,rs,o,az,rise,arch,L,q,wl,mat,tint,dead=0.,coarse=1.):
    n=q+7; t=np.linspace(0,1,n); el=rise-arch*t**1.35; side=rs.normal(0,.22); a=az+side*t**2; d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],-1); P=o+np.cumsum(np.r_[np.zeros((1,3)),(d[1:]+d[:-1])/2*L/(n-1)],0); end=n if rs.random()>.16 else int(n*rs.uniform(.62,.9)); x=unit(np.cross(d,UP)+1e-6); up=np.cross(x,d); r=.0021*(L/.5)**.6*(1-.80*t)+.0004
    V=np.stack([P+x*(r*c)[:,None]+up*(r*s_)[:,None] for c,s_ in ((-1,.35),(-.42,.75),(0,.15),(.42,.75),(1,.35),(.6,-.8),(-.6,-.8),(-1,.35))],1)[:end]; skin(m,V,'stalk',bucket='leaf',tint=np.array((.72,.80,.42))*(1+1.1*np.exp(-t[:end]*7))[:,None,None].repeat(8,1)*np.ones((end,8,3)))      # groove along the top
    PV,PT,PN,PC=[],[],[],[]; BV,BT,BN,BC=[],[],[],[]
    for i in range(6,min(end,n-1)):
        u=(t[i]-t[5])/(1-t[5]); w=L*wl*np.clip((1-u)**.72*(1-np.exp(-u*9-.55)),.02,1)*rs.uniform(.88,1.08)
        for sg in (-1,1):
            z=rs.random()
            if z<.035: continue      # leaflet lost
            br=z<.10+dead or dead>.9; cut=rs.uniform(.35,.75) if .10<z<.15 else 1.; ang=np.radians(78-34*u+rs.normal(0,5)); roll=rs.normal(0,.28)+sg*.10; dr=rs.uniform(.15,.75)*(1.6 if br else 1.); e0=d[i]*np.cos(ang)+x[i]*sg*np.sin(ang)+up[i]*(.20+rs.normal(0,.10)); e0=unit(e0); nn=unit(up[i]*np.cos(roll)+np.cross(e0,up[i])*np.sin(roll)); k=max(3,int(w/(.0052+.004*(L/.66))/coarse)); s_=np.linspace(0,1,k+1); h=w*.155*np.clip(1-s_**2.2,.06,1)*(1-.35*np.exp(-s_*9)); ax=P[i]+up[i]*r[i]*.4+e0*(s_*w)[:,None]-UP*(dr*.5*w*s_**2)[:,None]+d[i]*(.10*w*s_**2)[:,None]; b=unit(np.cross(e0,nn))
            for j in range(k):
                if s_[j]>cut: break
                f=d[i]*0+e0; brown=br or s_[j]>rs.uniform(.72,1.25); c=(np.array((1.05,.98,.90)) if brown else np.array((1.,1.,1.)))*tint*np.exp(rs.normal(0,.10))*(.80+.30*s_[j]); W,X_,NN,CC=(BV,BT,BN,BC) if brown else (PV,PT,PN,PC)
                for s2 in (-1,1):      # one lobe: broad at the rib, leaning to the tip, its own small tilt
                    tl=rs.normal(0,.20)-.16; l=h[j]*rs.uniform(.86,1.1); st_=w/k; p0=ax[j]; p1=ax[j+1]-(ax[j+1]-ax[j])*.12; ou=b*s2*np.cos(tl)+nn*np.sin(tl); o_=sum(len(v) for v in W); q0=np.array([p0,p0+ou*l*.72+e0*st_*.22,p0+ou*l+e0*st_*.80,p1+ou*l*.55]); q0=np.vstack([q0,p1]); W.append(q0); X_.append(np.array([(0,1,2),(0,2,3),(0,3,4)])+o_); NN.append(np.tile(unit(nn*np.cos(tl)-b*s2*np.sin(tl)),(5,1))); CC.append(np.tile(c,(5,1))*np.array([.85,1.,1.08,1.,.85])[:,None])
    for V_,T_,N_,C_,mt in ((PV,PT,PN,PC,mat),(BV,BT,BN,BC,'fern_old')):
        if V_: V_=np.concatenate(V_); m.add('leaf',V_,np.concatenate(T_),np.zeros((len(V_),2)),mt,nrm=np.concatenate(N_),tint=np.clip(np.concatenate(C_),.2,1.9))
def fern(k,level='_close',coarse=1.):
    num,L0,q,wl=KIND[k]; rs=RNG(5400+ord(k)); m=Mesh(); q=int(q*(1 if coarse<2 else .8 if coarse<3.4 else .62))
    for i in range(num):
        az=i*2.39996+rs.uniform(-.3,.3) if k!='c' else -np.pi/2+rs.uniform(-1.15,1.15); L=L0*rs.uniform(.68,1.18); old=rs.random()<.20; yo=not old and rs.random()<.2; rise=np.radians(rs.uniform(42,80) if not old else rs.uniform(-4,20)); arch=rs.uniform(.85,1.7); frond(m,rs,A(np.cos(az)*.012,np.sin(az)*.012,-.01),az,rise,arch,L,q,wl,'fern_old' if old else 'fern',np.array((1.18,1.12,.95) if yo else (1.,1.,1.))*rs.uniform(.82,1.12),1. if old else rs.uniform(0,.05),coarse)
    keep('fern_%s%s'%(k,level),m,kind='fern',r=L0)
if __name__=='__main__': [fern(k,l,c) for k in sys.argv[1:] or KIND for l,c in (('_close',1.),('',2.3),('_mid',4.))]      # within 6 m, further off, far
