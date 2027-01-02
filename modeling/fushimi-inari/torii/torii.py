"""One offered torii, every part of it: white ring, black sleeve, posts, tie beam with wedges, curved double lintel, lettering.
Origin between the feet, people arrive from -y. Measures in metres; class by post thickness (1 sun = 3 cm)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
PAINT_=dict(shu_new=(.70,.12,.021),shu_mid=(.63,.095,.022),shu_old=(.62,.147,.075),shu_pink=(.59,.185,.105),shu_rose=(.68,.14,.060),shu_ring=(.66,.16,.075),shu_worn=(.47,.118,.030))      # mean colour of the paints: what lies bare beside them is reckoned from it
def mortise(m,s,px,rad,zn,hn,tn,paint,tint,R,N=30):
    """where the tie beam goes through a post: a dark slot of 1 to 4 mm all round it, uneven, the paint broken away along its edge so that wood shows, now and then a crack that runs on from it. s = which post, px(z) = middle of the post, rad(z) = its radius; the beam is 2 tn thick and hn high from zn on"""
    pc=np.array(PAINT_.get(paint,(.60,.13,.05))); dark,wood=np.array((.022,.013,.008))/pc,np.clip(np.array((.165,.118,.078))*R.uniform(.75,1.2)/pc,0,6.)
    for e in (-1,1):
        L=2*(2*tn+hn); u=np.linspace(0,L,N+1); q=np.array([(-tn+x,0,0,-1) if x<2*tn else (tn,x-2*tn,1,0) if x<2*tn+hn else (tn-(x-2*tn-hn),hn,0,1) if x<4*tn+hn else (-tn,hn-(x-4*tn-hn),-1,0) for x in u]); k=2*np.pi*np.arange(N+1)/N; f=R.uniform(0,6.28,4); n=.5+.30*np.sin(2*k+f[0])+.25*np.sin(5*k+f[1])+.20*np.sin(9*k+f[2]); g=(.0011+.0024*np.clip(n,0,1.2))*R.uniform(.7,1.35); w=.0006+.0125*np.clip(.9*n+.35*np.sin(13*k+f[3])-R.uniform(.25,.95),0,1)
        def at_(o,up): y=q[:,0]+q[:,2]*o; z=zn+q[:,1]+q[:,3]*o; c=rad(z)+up; x=np.sqrt(np.maximum(c*c-y*y,1e-6)); return np.c_[s*px(z)+e*x,y,z],np.c_[e*x/c,y/c,0*z]
        rows=[at_(-.0008,.0007),at_(g,.0007),at_(g,.0005),at_(g+w,.0005)]
        for (A_,Na),(B_,Nb),c in ((rows[0],rows[1],dark),(rows[2],rows[3],wood)):
            V=np.r_[A_,B_]; no=np.r_[Na,Nb]; T=grid_tri(2,N+1); fl=(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])*no[T].sum(1)).sum(1)<0; T=np.where(fl[:,None],T[:,::-1],T); m.add('solid',V,T,np.c_[np.r_[u,u],V[:,2]],paint,nrm=no,tint=tuple(c),size=(.4,1))
    if R.random()<.34:      # a crack that begins at the slot, up or down
        up=R.random()<.35; l=R.uniform(.05,.16) if up else R.uniform(.08,.42); z=np.linspace(zn+hn if up else zn,zn+hn+l if up else zn-l,9); e=-s if R.random()<.7 else s; y=R.uniform(-.7,.7)*tn+np.cumsum(R.normal(0,.0009,9)); hw=.0011*np.sin(np.linspace(.9,0.02,9)*np.pi/2)+.0002; P=[]
        for o in (-1,1): yy=y+o*hw; c=rad(z)+.0006; P.append(np.c_[s*px(z)+e*np.sqrt(c*c-yy*yy),yy,z])
        V=np.r_[P[0],P[1]]; T=grid_tri(2,9); no=np.tile((e,0,0),(18,1)); fl=np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])@no[0]<0; m.add('solid',V,T[:,::-1] if fl else T,V[:,1:],paint,nrm=no,tint=tuple(dark),size=(.3,1))
def turned(m,px,rad,R,amp):
    """a log turned by hand: its radius changes by some millimetres along its length and round it; everything that lies on the post (sleeve, letters, slots) goes with it. The shine wanders with the surface"""
    from wear import _net
    for s in (-1,1):
        a1,a2=_net(R,6,13,amp),_net(R,9,7,amp*.45); d=lambda a,z:a1(a,z)+a2(a,z)
        for B in m.b.values():
            for j,p in enumerate(B['pos']):
                p=np.asarray(p,float); x=p[:,0]-s*px(p[:,2]); q=np.hypot(x,p[:,1])
                if (p[:,0]*s).min()<0 or not (np.abs(q-rad(p[:,2]))<.0055).all(): continue
                a=np.arctan2(p[:,1],x); z=p[:,2]; h=.012; v=d(a,z); dz=(d(a,z+h)-d(a,z-h))/(2*h); da=(d(a+.06,z)-d(a-.06,z))/.12/q; c,t=np.cos(a),np.sin(a); P=p.copy(); P[:,0]+=c*v; P[:,1]+=t*v; n=np.asarray(B['nrm'][j],float); n=unit(n-np.c_[-t*da,c*da,dz]); B['pos'][j]=P.astype('f4'); B['nrm'][j]=n.astype('f4')
def torii(r=.09,W=1.36,H=2.02,lean=.018,sleeve=.50,ring=.13,nuki=.40,paint='shu_new',top='sumi_old',rise=.055,over=.40,seed=0,q=1.,front=True,plaque=False,tint=(1,1,1),ho=0,moss=1.,foot='footing',big=False,taper=.07,size=None,bow=2.6,can=1.21,reach=None,band=None,beam=None,inward=.78,nz=6,feet=None,sheet='donor',wide=7.,pq=None,hand=None,slots=True):
    """r post radius at the foot, W distance of the post axes at the foot, H lower edge of the lintel, lean = how far a post leans in over its height (share of H), nuki = drop of the tie beam below the lintel"""
    nz=nz if hand==0. else max(nz,20)      # a hand-turned post needs its rings as close as the lettering that lies on it
    beam=beam or paint; m=Mesh(); R=np.random.default_rng(seed); n=max(12,int(48*q)); k=dict(tint=tint); xb=W/2; xt=W/2-lean*H; px=lambda z: xb+(xt-xb)*z/H
    for s in (-1,1):
        x=s*xb; rr=r*1.62
        if ring and big: # cast ring like a tyre, its surface smoothed by hand, cracked and mossy
            t=np.linspace(0,2*np.pi,n+1); a=np.linspace(-np.pi/2,np.pi*.5,9); rc=r*1.34; hw=ring*.5; u=.02*np.sin(2*t+R.uniform(0,6))+.012*np.sin(5*t+R.uniform(0,6)); prof=[(rc+hw*1.15,-.2)]+[(rc+hw*1.15*np.cos(v),hw+hw*np.sin(v)) for v in a]+[(r*1.15,ring*.985)]; P=np.stack([np.stack([x+b*(1+u)*np.cos(t),b*(1+u)*np.sin(t),np.full(n+1,z)*(1+.12*np.sin(t+s))],-1) for b,z in prof]); P[:,-1]=P[:,0]; skin(m,P,foot,uv=np.stack([np.broadcast_to(t*rr,(len(prof),n+1)),np.broadcast_to(np.cumsum([0]+[math.dist(b,c) for b,c in zip(prof,prof[1:])])[:,None],(len(prof),n+1))],-1),size=(moss*(1.6 if s*seed%3 else .7),1))
        elif ring: # the ring of cast concrete, hand-smoothed, a little uneven
            t=np.linspace(0,2*np.pi,n+1); prof=[(rr*1.03,-.25),(rr*1.0,ring*.25),(rr*.985,ring*.62),(rr*.90,ring*.90),(rr*.76,ring),(r*1.06,ring*1.015)]; u=.012*np.sin(3*t+R.uniform(0,6))+.008*np.sin(5*t+R.uniform(0,6)); P=np.stack([np.stack([x+a*(1+u)*np.cos(t),a*(1+u)*np.sin(t),np.full(n+1,z)+ring*.10*np.sin(2*t+1)*(z>0)],-1) for a,z in prof]); P[:,-1]=P[:,0]; skin(m,P,foot,uv=np.stack([np.broadcast_to(t*rr,(len(prof),n+1)),np.broadcast_to(np.cumsum([0]+[math.dist(a,b) for a,b in zip(prof,prof[1:])])[:,None],(len(prof),n+1))],-1),size=(moss,1))
        z0=ring*.8
        if feet: feet(m,s,px,z0)
        elif sleeve and big: # wide metal can with a sloping lid, a band and rivets
            a=r*can; mt='sumi' if seed%4 else 'copper_brown'; tube(m,[(s*px(z),0,z) for z in (z0,sleeve-.055,sleeve-.012)],a,'sumi',n=n,ends=False,size=(.8*moss,1)); pr=[(a+.0035,sleeve-.062),(a+.0045,sleeve-.058),(a+.0045,sleeve-.006),(a+.001,sleeve),(r*1.0,sleeve+.022)]; lathe(m,pr,mt,at=(s*px(sleeve),0,0),n=n,size=(.8*moss,1))
            for v in range(8): w=v*np.pi/4+.3+seed; lathe(m,[(.0085,0),(.0075,.004),(.004,.0068),(0,.0078)],mt,M=move(s*px(sleeve)+(a+.003)*np.cos(w),(a+.003)*np.sin(w),sleeve-.034)@frame((0,0,0),(-np.sin(w),np.cos(w),0),(0,0,1),(np.cos(w),np.sin(w),0)),n=10)
        elif sleeve:
            zs=np.r_[-.25,.02,.12,sleeve*.5,sleeve]; t=np.linspace(0,2*np.pi,n+1); edge=.0036*np.sin(t*2+seed)+.0022*np.sin(t*5+2*seed)+.0012*np.sin(t*11+3*seed)-.010*np.clip(np.sin(t*3+seed*1.7+s)-.86,0,1)/.14*(seed%3==0); P=np.stack([np.stack([s*px(z)+(r+.0012)*(1-taper*max(z,0)/H)*np.cos(t),(r+.0012)*(1-taper*max(z,0)/H)*np.sin(t),z+edge*(z==sleeve)],-1) for z in zs]); P[:,-1]=P[:,0]; skin(m,P,'sumi_foot',uv=np.stack([np.broadcast_to(t*r,(len(zs),n+1)),np.broadcast_to(zs[:,None],(len(zs),n+1))],-1),size=(.5*moss,1))
        z=np.r_[sleeve-.05 if sleeve else 0.,np.linspace((sleeve or 0)+(.1 if nz<9 else .05),H+.06,nz if q>.5 else 2)]; tube(m,[(s*px(v),0,v) for v in z],r*(1-taper*z/H),paint,n=n,ends=False,**k)
    L=xt+over; h1=r*1.45; d1=r*1.02; h2=r*1.05; d2=r*1.24; h1,d1,h2,d2=size or ((h1,d1,h2,d2) if big else (r*1.46,r*.80,r*.95,r*1.07)); ks=33 if q>.5 else 13
    def lintel(z0,hh,dd,LL,mat,slope,roof,bev):
        """curved bar with slanting ends; roof = how much the upper side falls off to front and back"""
        u=np.linspace(-1,1,ks); up=rise*(np.abs(u)**bow)*(LL/(xt+.4)); b=bev; f=np.array([(-dd+b,0),(dd-b,0),(dd,b),(dd,hh-roof-b),(dd-b*.8,hh-roof+b*.2),(0,hh),(-dd+b*.8,hh-roof+b*.2),(-dd,hh-roof-b),(-dd,b)]); w=np.r_[f,f[:1]]; a_,b_=plank_line(w); a_,b_=-a_,-b_; c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]
        for i in range(len(w)-1):
            P=np.stack([np.stack([u*LL+np.sign(u)*(np.abs(u)**8)*slope*(w[j,1]),np.full(ks,-w[j,0]),z0+up+w[j,1]*(1+.10*np.abs(u)**4)],-1) for j in (i,i+1)]); N=np.stack([np.tile((0,-q_[0],q_[1]),(ks,1)) for q_ in (a_[i],b_[i])]); UV=np.stack([np.broadcast_to([[c[i]],[c[i+1]]],(2,ks)),np.broadcast_to(u*LL,(2,ks))],-1); T=grid_tri(2,ks); V=P.reshape(-1,3); fl=np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])@N[0,0]<0; m.add('solid',V,T[:,::-1] if fl else T,UV.reshape(-1,2),mat,nrm=N.reshape(-1,3),**(k if mat==beam else {}),size=(1.6*moss if mat==top else 1,1))
        from shapely.geometry import Polygon
        for e in (-1,1):
            for t in tris(Polygon(f)): P=np.c_[e*(LL+slope*t[:,1]),-t[:,0],z0+rise*(LL/(xt+.4))+t[:,1]*1.1]; no=unit(A(e,0,-slope)); fl=np.cross(P[1]-P[0],P[2]-P[0])@no<0; m.add('solid',P[::-1] if fl else P,[(0,1,2)],t[::-1] if fl else t,mat,nrm=no,**(k if mat==beam else {}))
    lintel(H,h1,d1,L,beam,.34,0.,.005); lintel(H+h1+.002,h2,d2,L+(r*1.05 if big else r*2.1),top,.42,r*.42,.007)
    zn=H-nuki; hn=band or r*(1.25 if big else 1.92); tn=r*(.36 if big else .33); xn=reach or px(zn)+over*(.62 if big else .98); block(m,(-xn,-tn,zn),(xn,tn,zn+hn),beam,bev=.004,along=True,**k)
    for s in (-1,1):      # two wedges at each post, driven in from both sides
        for e in (-1,1):
            x0=s*px(zn)+e*r*.90; w=r*(1.05 if big else 2.1); from_=Polygon_([(x0,0),(x0+e*w,0),(x0+e*w*.97,r*.10),(x0,r*(.52 if big else .62))]); plate(m,from_,tn*1.5,paint,bev=.003,M=move(0,tn*.75,zn+hn+.0005)@turn('x',90),**k)
    if plaque: w_,d_,mt_=pq or ((.55 if big else .92),.34,paint); block(m,(-r*w_,-r*d_,zn+hn),(r*w_,r*d_,H+.01),mt_,bev=.004,**k)
    if size:      # great torii: a round slab between post and lintel
        for s in (-1,1): a=r*(1-taper)*1.27; lathe(m,[(a*.8,H-.17),(a*.94,H-.165),(a,H-.14),(a,H-.02),(a*.97,H+.004),(0,H+.004)],paint,at=(s*px(H),0,0),n=n,**k)
    def write(sheet,uv,s,side,z1,w,h):
        """a strip of lettering laid round the post: s = which post, side -1 = towards the arriving"""
        nr=max(7,int(h/.065)); half=min(w/2/r,1.25); nn=max(9,int(2*half/math.sqrt(.0016/r))+2);      # narrow enough that the flat pieces never cut into the round post
        t=np.linspace(-half,half,nn); zs=np.linspace(z1-h,z1,nr); a,b,c,d=uv; P=[];N=[]
        for z in zs: rz=r*(1-taper*z/H)+.0013; ang=(-np.pi/2+t) if side<0 else (np.pi/2+s*inward+t); no=np.c_[np.cos(ang),np.sin(ang),0*ang]; P.append(no*rz+A(s*px(z),0,z)); N.append(no)
        U,V=np.meshgrid(np.linspace(a,c,nn),np.linspace(b,d,nr)); m.add('sign',np.concatenate(P),grid_tri(nr,nn),np.c_[U.ravel(),V.ravel()],sheet,nrm=np.concatenate(N))
    g=min(1.16*r,.30)
    if front: 
        for s,c in ((1,'ho'),(-1,'no')): i=ho%4; y=.5 if c=='ho' else 0.; write('honou',(i/4,y,(i+1)/4,y+.5),s,-1,zn+hn*.5+g*.5,g,g)
        hh=zn-sleeve-.26; hd=min(.80*r/.075,hh*.8); w_=np.random.default_rng(seed+77).uniform(0,.11); write(sheet,(0,0,.5,1),-1,1,zn-.06-w_,hd/wide,hd); write(sheet,(.5,0,1,1),1,1,zn-.15,hh/wide,hh)
    R2=np.random.default_rng(seed+991); rad=lambda z:r*(1-taper*np.maximum(z,0)/H); amp=(.0014 if big else .0011) if hand is None else hand
    if slots: [mortise(m,s,px,rad,zn,hn,tn,paint,tint,R2) for s in (-1,1)]
    if amp: turned(m,px,rad,R2,amp)
    return m
def Polygon_(p):
    from shapely.geometry import Polygon
    return Polygon(p)
if __name__=='__main__':
    for i,p in enumerate(('shu_new','shu_mid','shu_old')): m=torii(paint=p,seed=i,ho=i); check(m,p); save('torii/test_%s'%p,m)
