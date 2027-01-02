"""The two front torii at the fork and the first metres of both rows, read from a photograph edge by edge (match/p07_rows.py). Called by tunnels.py."""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_,H_+'/site',H_+'/match',H_+'/stone',H_+'/props',H_+'/halls']
from kit import *; import p07; from p07_posts import tangent; from p07_rows import Torii,yb; import importlib.util as _u; _s=_u.spec_from_file_location('sitefork',H_+'/site/fork.py'); SF=_u.module_from_spec(_s); _s.loader.exec_module(SF)
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union; import shapely
V=np.array(json.load(open(H_+'/match/fork.json'))['v']); ROWS=json.load(open(H_+'/match/fork_rows.json')); CAM=p07.parts(V)[0]; zz=SF.plane; G=SF.G; W=SF.W; LW,RW=SF.way('LEFT'),SF.way('RIGHT')
on=lambda x,y,z=None:CAM.on(x,y,z if z is not None else (lambda a,b:float(zz(a,b))))      # the point of the ground that stands at a pixel of the photograph
have=lambda a,b:a if os.path.exists(TEX+'/%s_a.jpg'%a) else b
def heal(m): import wood; wood.heal(m)
sd_=SF.soft; CAP=have('q7_cap','sumi_old')
# ---------------------------------------------------------------- torii
RD=.062; HN,HS,HR=.118,.088,.056      # heights of tie beam, lintel, roof board
def torii7(w,lean,hn,r=.0715,sl=(.5,.5),post=('shu_mid','shu_mid'),beam='shu_beam',tint=((1,1,1),(1,1,1),(1,1,1)),seed=0,front=False,hs=None,over=(.37,.40,.53),wedge=(0,0,0,0),n=40,rs=None,honou=0,cap=(1,1,1),ins=None):
    """one torii in its own frame: middle between the feet, people come from -y; posts at +-w, leaning in by `lean`; hn = underside of the tie beam, hs = underside of the lintel; sl = black feet left, right; wedge = which wedges are driven (left outer, left inner, right inner, right outer)"""
    m=Mesh(); R=np.random.default_rng(seed); hs=hs or hn+.315; px=lambda z:w-lean*z; rz=lambda z:r*(1.02-.055*z/2.1); rs=rs or (1,1); t=np.linspace(0,2*np.pi,n+1)
    for i,s in enumerate((-1,1)):
        k=rs[i]; a0=R.uniform(0,6.28); fl=.0012*np.sin(8*t+a0)+.0007*np.sin(3*t+a0); fl[-1]=fl[0]      # planed by hand: faint flats
        def ring(z,g=0.): return np.stack([s*px(z)+(rz(z)*k+fl+g)*np.cos(t-np.pi/2),(rz(z)*k+fl+g)*np.sin(t-np.pi/2),np.full(n+1,z)],-1)
        zs=np.r_[sl[i]-.02,np.linspace(sl[i]+.05,hs+.03,9)]; P=np.stack([ring(z) for z in zs]); own_=post[i][:7]=='q7_post'; u0,v0=(0.,0.) if own_ else (R.uniform(0,1.2),R.uniform(0,2.4)); kr=.42/(2*np.pi) if own_ else r
        skin(m,P,post[i],uv=np.stack([np.broadcast_to(t*kr+u0,(len(zs),n+1)),np.broadcast_to(zs[:,None]+v0,(len(zs),n+1))],-1),tint=tint[i],size=(.3,1.)); line=.0016*np.sin(t*2+a0)+.0010*np.sin(t*5+2*a0)+.0006*np.sin(t*13+a0); line[-1]=line[0]
        zf=np.r_[-.30,-.04,.03,.12,.25,sl[i]]; F=np.stack([ring(z,.0011) for z in zf]); F[-1,:,2]+=line; E=ring(sl[i],0.); E[:,2]+=line; F=np.concatenate([F,E[None]]); skin(m,F,'sumi_foot',uv=np.stack([np.broadcast_to(t*r+u0,(len(zf)+1,n+1)),np.broadcast_to(np.r_[zf,zf[-1]][:,None],(len(zf)+1,n+1))],-1),size=(.5,1))
    xn=px(hn); xt=px(hs); bt=tint[2]; v=R.uniform(0,2.4)
    def beam_(x0,x1,y,z0,z1,mat,u0=0.,tn=bt,b=.0035,bow=None,slant=0.,ks=41,size=(1,1)):
        """squared timber along x with rounded edges; uv: u round the section from its underside, v along; bow(x) lifts it, slant = how far the ends lean out at the top"""
        h=z1-z0; f=np.array([(-y+b,0),(y-b,0),(y,b),(y,h-b),(y-b,h),(-y+b,h),(-y,h-b),(-y,b)]); g=np.r_[f,f[:1]]; a_,b_=plank_line(g); a_,b_=-a_,-b_; c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]; x=np.linspace(x0,x1,ks); up=bow(x) if bow else 0*x; xe=(x-(x0+x1)/2)/((x1-x0)/2)
        for i in range(8):
            P=np.stack([np.stack([x+slant*np.sign(xe)*np.abs(xe)**14*g[j,1],np.full(ks,-g[j,0]),z0+up+g[j,1]*(1+(thick(x) if mat=='sumi_old' or mat=='q7_cap' else 0))],-1) for j in (i,i+1)]); N=np.stack([np.tile((0,-q[0],q[1]),(ks,1)) for q in (a_[i],b_[i])]); T=grid_tri(2,ks); W=P.reshape(-1,3); fl=np.cross(W[T[0,1]]-W[T[0,0]],W[T[0,2]]-W[T[0,0]])@N[0,0]<0; m.add('solid',W,T[:,::-1] if fl else T,np.stack([np.broadcast_to([[c[i]+u0],[c[i+1]+u0]],(2,ks)),np.broadcast_to(x+v,(2,ks))],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tn,size=size)
        for e,X in ((-1,x0),(1,x1)):
            k=0 if e<0 else -1
            for q in tris(Polygon(f)): P=np.c_[X+e*slant*q[:,1],-q[:,0],z0+(up[k] if np.ndim(up) else 0)+q[:,1]*(1+(thick(np.array([X]))[0] if mat in('sumi_old','q7_cap') else 0))]; no=unit(A(e,0,-slant)); fl=np.cross(P[1]-P[0],P[2]-P[0])@no<0; m.add('solid',P[::-1] if fl else P,[(0,1,2)],(q[::-1] if fl else q)[:,::-1]+(u0,v),mat,nrm=no,tint=tuple(np.array(tn)*.96),size=size)
    thick=lambda x:.75*np.clip((np.abs(x)-xt-.12)/.40,0,1.2)**1.3
    lift=lambda x:.030*np.clip((np.abs(x)-xt+.10)/.60,0,1.2)**1.8
    ub=(-.046,.033) if beam[:2]=='q7' else (0.,.028); v=0. if front else v; beam_(-xn-over[0],xn+over[0],.025,hn,hn+HN,beam,ub[0],size=(.6,1)); beam_(-.055,.055,.021,hn+HN+.0004,hs+.006,post[0],.3,ks=3) if False else block(m,(-.055,-.021,hn+HN),(.055,.021,hs+.006),post[0],bev=.004,tint=bt)
    beam_(-xt-over[1],xt+over[1],.045,hs,hs+HS,beam,ub[1],bow=lambda x:lift(x)*.45,slant=.20,size=(1,1)); beam_(-xt-over[2],xt+over[2],RD,hs+HS+.0015,hs+HS+HR,CAP,0.,(1,1,1) if CAP=='q7_cap' else (.50,.50,.52),.006,lambda x:lift(x),.55,ks=61,size=(1.4,1))
    for q,(s,e) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):      # wedges: thin end in, thick end out
        if wedge[q]: x0=s*xn+e*rz(hn)*.97; a=.105*wedge[q]; g=Polygon([(x0,0),(x0+e*a,0),(x0+e*a*1.03,.047),(x0,.022)]); plate(m,g if g.exterior.is_ccw else Polygon(list(g.exterior.coords)[::-1]),.036,post[0],bev=.002,M=move(0,.018,hn+HN+.0005)@turn('x',90),tint=bt)
    from torii import mortise; R3=np.random.default_rng(seed+991); [mortise(m,s_,px,(lambda z,k_=rs[(s_+1)//2]:rz(z)*k_+.0012),hn,HN,.025,post[(s_+1)//2],tint[(s_+1)//2],R3) for s_ in (-1,1)]
    def write(sheet,uv,s,mid,z1,wd,ht,nz=7):
        """lettering laid round the post s, its middle at the angle mid, from z1 downwards"""
        r_=rs[(s+1)//2]; nn=13 if front else 7; half=min(wd/2/(r*r_),1.25); th=np.linspace(-half,half,nn); P=[];N=[]
        for z in np.linspace(z1-ht,z1,nz): an=mid+th; no=np.c_[np.cos(an),np.sin(an),0*an]; P.append(no*(rz(z)*r_+.0022)+A(s*px(z),0,z)); N.append(no)
        U,Q=np.meshgrid(np.linspace(uv[0],uv[2],nn),np.linspace(uv[1],uv[3],nz)); m.add('sign',np.concatenate(P),grid_tri(nz,nn),np.c_[U.ravel(),Q.ravel()],sheet,nrm=np.concatenate(N))
    for s,c in ((1,'ho'),(-1,'no')) if honou<9 else (): j=honou%4; y0=.5 if c=='ho' else 0.; write('honou',(j/4,y0,(j+1)/4,y0+.5),s,-np.pi/2,hn+.062+.066,.132,.132)
    if ins is not None:      # date and giver, for those who come down; `ins` picks the pair on the sheet
        c,l=ins%12,ins//12%5; hh=hn-max(sl)-.26; hd=min(.78,hh*.8); write('donor',(c,l,c+.5,l+1),-1,np.pi/2-.78,hn-.10,hd/7,hd); write('donor',(c+.5,l,c+1,l+1),1,np.pi/2+.78,hn-.15,hh/7,hh)
    return m
def MT(K):
    """4x4 place of a Torii (p07_rows) frame"""
    X,Z=K.pt(1,0)-K.o,K.pt(0,1)-K.o; return frame(K.o,X,np.cross(Z,X),Z)
def sleeve(K,side,w,r,row):
    """how high the black foot reaches so that its edge lies where the photograph shows it; None where it cannot be seen"""
    X,Yb=yb(row); z=np.linspace(.36,.70,69); px=np.array([tangent(CAM,K.post(side,t),r,-side) for t in z]); y=np.interp(px[:,0],X,Yb,left=np.nan,right=np.nan); d=px[:,1]-y
    if np.isnan(d).any() or d[0]<0 or d[-1]>0: return None
    return float(np.interp(0,-d,z))
BEAMS=dict(L=[(2.132,'shu_faded'),(2.140,'q7_beam_r'),(2.200,'q7_beam_r'),(2.235,'q7_beam_r'),(2.173,'q7_beam_r'),(2.156,'q7_beam_r'),(2.17,'q7_beam_o')],R=[(2.182,'q7_beam_o'),(2.181,'q7_beam_o'),(2.198,'q7_beam_o'),(2.202,'shu_faded'),(2.192,'q7_beam_o'),(2.193,'q7_beam_r'),(2.196,'q7_beam_o')])      # height of the lintels (read between the front beams) and their surface
TONE=dict(orange=(1.,1.08,1.05),deep=(.98,.98,.90),pink=(.98,1.25,1.55),pale=(1.02,1.10,1.15),olive=(.80,1.02,.95))
PL=[]
def rows():
    """front torii and the first metres of both rows: every torii where the photograph shows it, further up in the same manner -> geo/torii/fork_*; returns the places"""
    WR=np.random.default_rng(79); WORN={('R',3):'q7_post_w1',('R',4):'q7_post_w1',('R',8):'q7_post_w2',('R',9):'q7_post_w1',('R',11):'q7_post_w1',('L',6):'q7_post_w2',('L',9):'q7_post_w1'}      # the weathered ones that the photograph shows
    R=np.random.default_rng(77); INS=np.random.default_rng(78).permutation(60); n=0; CH=[('shu_new','orange'),('shu_mid','orange'),('shu_mid','deep'),('shu_new','pale'),('shu_old','orange'),('shu_mid','pale'),('shu_old','deep'),('shu_new','orange')]
    for key,Y,rl,rr,send in (('L',LW,'A','B',SF.OWN['LEFT']-.1),('R',RW,'C','D',SF.OWN['RIGHT']-.1)):
        q=ROWS[key]; f=q['front']; K=Torii(Y,f[0],f[1],f[2],f[3],w=f[4],lean=f[5]); paint=dict(L=(('q7_post_la','q7_post_lb'),'q7_beam_l',((1,1,1),)*3),R=(('q7_post_ra','q7_post_rb'),'q7_beam_r',((1,1,1),)*3))[key]
        have=lambda a:a if os.path.exists(TEX+'/%s_a.jpg'%a) else ('shu_mid' if 'post' in a else 'shu_beam'); z1=[]
        for side,(x,y) in zip((-1,1),dict(L=((150,529.3),(592,510)),R=((703,504.3),(1141,535)))[key]): z=np.linspace(.3,.7,81); p=np.array([CAM.see(K.post(side,t)-A(0,f[6],0))[0] for t in z]); z1.append(float(np.interp(-y,-p[:,1],z)))
        m=torii7(f[4],f[5],f[7],r=f[6],sl=z1,post=tuple(have(a) for a in paint[0]),beam=have(paint[1]),tint=paint[2],seed=5 if key=='L' else 9,front=True,hs=f[8],wedge=(0,0,0,0) if key=='L' else (0,1,1,0),n=72,honou=0 if key=='L' else 2,ins=7 if key=='L' else 40); print(key,'front feet',np.round(z1,3)); check(m,'front'+key); save('torii/fork_front'+key,m); PL.append(('torii/fork_front'+key,MT(K),key,f[0])); S=[]
        Q=[(t[0],t[1],t[2],t[3],h) for t,h in zip(q['q'],q['h'])]; m0=Q[-1][1]; s=Q[-1][0]; last=None
        thick={(k,i) for k,i in (('L',4),('R',8))}
        while s<send: ds=R.choice([R.uniform(.165,.235),R.uniform(.235,.30)],p=(.9,.1)); s+=ds if key=='R' or s<7.5 else .152+(ds-.165)*.28; Q.append((s,m0*max(0,1-(s-Q[len(q['q'])-1][0])/4)+R.normal(0,.010),R.normal(0,.02),R.normal(f[3]*.6,.012),1.82+R.normal(0,.022)))
        for i,(s,mm,yaw,roll,hn) in enumerate(Q):
            K=Torii(Y,s,mm,yaw,roll,w=q['w'] if i<len(q['q']) else q['w']+(.90-q['w'])*min(1,(s-Q[len(q['q'])-1][0])/3)-.08*float(SF.soft((s-send+4.)/4.))); rs=(1.27 if (key,i)==('L',4) else 1.,1.27 if (key,i)==('R',8) else 1.) if i<14 else ((1.24,1.24) if R.random()<.06 else (1,1)); a,b=(sleeve(K,sd,K.w,.0715*rs[j],(rl,rr)[j]) for j,sd in enumerate((-1,1))); g=.51+R.normal(0,.018); a,b=[v if v is None or i<12 or abs(v-.47)<.07 else None for v in (a,b)]; c=CH[int(R.integers(len(CH)))]; c=CH[(CH.index(c)+1)%8] if c==last else c; last=c; be='shu_beam' if R.random()<.72 else c[0]; bt=TONE['pink'] if R.random()<.18 else TONE[c[1]]
            be=str(R.choice(['q7_beam_r','shu_beam','q7_beam_o','q7_beam_2'],p=(.34,.32,.24,.10))); be='shu_faded' if be=='q7_beam_2' else be; bt=TONE[c[1]] if be!='q7_beam_2' else (1,1,1); hs=hn+(.318 if key=='L' else .345)+R.normal(0,.008); fx=BEAMS[key]
            pp=(c[0],)*2
            if i>=8:      # further back every board and every post from another year; down the left way the order that a photograph from s 11.9 shows
                wb=np.random.default_rng(7000+n); be=str(wb.choice(['shu_brown','shu_beam','shu_dark','shu_faded'],p=(.40,.26,.22,.12))); be='shu_dark' if be=='shu_brown' and key!='L' else be; q_=wb.uniform(.66,.98); bt=(q_,q_*wb.uniform(.92,1.10),q_*wb.uniform(.85,1.2)); pp=tuple(str(x) for x in wb.choice(['shu_new','shu_mid','shu_rose','shu_old','shu_worn'],2,p=(.30,.26,.14,.14,.16))); near=sum(1 for t in Q if s<t[0]<11.45)
                if key=='L' and s<11.45 and near<8: pp=(('shu_mid','shu_ring','shu_new','shu_ring','shu_rose','shu_ring','shu_pink','shu_new')[near],('shu_worn','shu_worn','shu_new','shu_worn','shu_mid','shu_worn','shu_old','shu_new')[near]); be=('shu_brown','shu_brown','shu_brown','shu_mid','shu_brown','shu_beam','shu_old','shu_brown')[near]
            if i<len(fx): hs,be=fx[i]; bt=(1,1,1)
            worn=WORN.get((key,i)) or ((None,'q7_post_w1','q7_post_w2')[int(WR.choice(3,p=(.76,.13,.11)))] if i>=12 and key=='R' else None); far=s>14; m=torii7(K.w,K.lean,hn,sl=(a or b or g,b or a or g),post=((worn,)*2 if worn else pp),beam=be,tint=((1,1,1) if worn else TONE[c[1]],)*2+(bt,),seed=100*(key=='R')+i,hs=hs,rs=rs,wedge=tuple(int(v) for v in R.random(4)<.45),n=40 if i<14 else 28,honou=(int(R.integers(4)) if i>3 else R.integers(4)*0+9),ins=int(INS[n%60]))
            if i>=5:      # behind the ones the photograph shows from near: every post its own age, none quite upright
                import wear; wr=np.random.default_rng(4000+n); [wear.wear(m,x,wr,1.1,1.5) for x in ([] if worn else dict.fromkeys(pp))]; wear.shift_beams(m,(be,),wr) if be[:4]=='shu_' else None; ls=.011 if i<8 else .016; lx=lambda: wr.normal(0,ls)+(wr.normal(0,.030) if i>=8 and wr.random()<.14 else 0); wear.lean(m,2*K.w,(lx(),wr.normal(0,.007)),(lx(),wr.normal(0,.007)))
            if key=='L' and i>=8 and near==4:      # one foot has rotted: the black is gone, the wood stands open
                B=m.b['solid']; rf=np.random.default_rng(5); nw=m.names.index('wood_old') if 'wood_old' in m.names else (m.names.append('wood_old'),len(m.names)-1)[1]; fo=m.names.index('sumi_foot')
                for j in range(len(B['pos'])):
                    if int(B['mat'][j].ravel()[0])==fo and B['pos'][j][:,0].mean()>0: P=B['pos'][j].astype(float); t_=np.arctan2(B['nrm'][j][:,1],B['nrm'][j][:,0]); q=np.clip(.55+.35*np.sin(2*t_+1.)+.30*np.sin(5*t_+P[:,2]*9)-.5*np.abs(P[:,2]-.25),0,1); P[:,:2]-=B['nrm'][j][:,:2]*(.011*q)[:,None]; B['pos'][j]=P.astype('f4'); B['mat'][j][:]=nw; B['tint'][j]=(A(.62,.50,.38)*(1-.72*q[:,None])).astype('f4')
            if key=='L':      # names of their own, as in the picture beside photograph 15; further back the red a little deeper
                m.names=[{'donor':'donor_15'}.get(x,x) for x in m.names]; cut={m.names.index(x) for x in m.names if x[:4]=='shu_' and x not in wear.BOARDS} if i>=8 else set(); B=m.b['solid']; B['tint']=[(np.asarray(t)*(1.,.86,.92)).astype('f4') if int(np.asarray(B['mat'][j]).ravel()[0]) in cut else t for j,t in enumerate(B['tint'])]
            S.append((m,MT(K))); n+=1
        for a in range(0,len(S),12):
            m=Mesh(); [m.join(p,M) for p,M in S[a:a+12]]; heal(m); check(m,'%s%d'%(key,a)); save('torii/fork_%s%d'%(key,a//12),m); PL.append(('torii/fork_%s%d'%(key,a//12),np.eye(4),key,Q[a][0]))
    print('torii',n)
    roofs(); return [dict(geo=g,m=(W@M)[:3].round(5).ravel().tolist(),line='s',s=round(float(s),2)) for g,M,k,s in PL]
def roofs():
    """what lies on the black boards: cushions of moss on the left front roof, leaves and needles in the joint"""
    m=Mesh(); R=np.random.default_rng(51); f=ROWS['L']['front']; K=Torii(LW,f[0],f[1],f[2],f[3],w=f[4],lean=f[5]); M=MT(K); zt=f[8]+HS+HR+.0015; xt=f[4]-f[5]*f[8]; from scipy.ndimage import gaussian_filter as gf
    x=np.linspace(-xt-.48,xt+.10,420); y=np.linspace(-RD-.003,RD+.003,26); X,Y=np.meshgrid(x,y); n=gf(R.normal(0,1,X.shape),(1.6,2.6)); n/=n.std(); w=gf(R.normal(0,1,X.shape),(5,16)); w/=w.std(); env=np.interp(x,[-xt-.5,-xt+.1,-xt+.5,-xt+.9,0,.35,xt-.35,xt-.12,xt+.05,xt+.1],[.9,1.15,1.0,.55,.30,.25,.35,1.1,.9,.1]); gap=gf(R.normal(0,1,X.shape),(4,7)); gap/=gap.std(); h=np.where(gap>-.35-1.1*(env-.6),1,-.4)*.0078*env*(1+.95*n*.6+.8*w+.5*gf(R.normal(0,1,X.shape),(.7,.9))*2)-.0012; edge=(np.minimum(np.linspace(0,1,26),np.linspace(1,0,26))*13)[:,None]; h=h*np.clip(edge,0,1)**.5-.004*(edge<.5); h=h.T if False else h; lift=.030*np.clip((np.abs(X)-xt+.10)/.60,0,1.2)**1.8; skin(m,np.stack([X,Y*1.03,zt+lift+h],-1),'moss',uv=np.stack([X,Y],-1),tint=(np.clip(1.+.45*w+.25*n,.35,1.9)[...,None]*A(1.05,1.08,.45)).reshape(-1,3).astype('f4')); 
    for i in range(230):      # needles, twigs and small leaves, many caught at the front edge, some hanging over it
        x_=R.uniform(-xt-.40,xt+.30) if R.random()<.35 else R.uniform(-xt-.35,-xt+1.3); e_=R.random()<.45; y_=-RD+R.uniform(-.004,.010) if e_ else R.uniform(-.05,.05); z_=zt+.030*np.clip((abs(x_)-xt+.10)/.60,0,1.2)**1.8+R.uniform(.004,.016); a_=R.uniform(0,6.28); l_=R.uniform(.018,.055); d_=unit(A(math.cos(a_),math.sin(a_),R.uniform(-.2,.25))) if not e_ else unit(A(R.normal(0,.6),-.35,-R.uniform(.1,1.2)))
        if e_ or R.random()<.6: c0=A(x_,y_,z_); tube(m,np.stack([c0,c0+d_*l_*.5+(0,0,.002),c0+d_*l_*1.3]),np.full(3,R.uniform(.0006,.0015)),'bark_shii',4,tint=tuple(A(.9,.62,.42)*R.uniform(.5,1.3)))
        else: w_=l_*.42; s_=unit(np.cross(d_,(0,0,1))+1e-6)*w_/2; c0=A(x_,y_,z_); m.add('leaf',[c0,c0+d_*l_*.5+s_,c0+d_*l_,c0+d_*l_*.5-s_],[(0,1,2),(0,2,3)],[(.5,0),(1,.5),(.5,1),(0,.5)],str(R.choice(['dry_brown','dry_tan','dry_ochre'])),nrm=(0,-.5,.8),tint=tuple(A(1,.92,.8)*R.uniform(.18,.55)))
    save('torii/fork_moss',m); PL.append(('torii/fork_moss',M,'L',0.))
if __name__=='__main__': print(len(rows()))
