"""The grey stone torii at the fork of the two tunnels, the small marker stone between them, and the drain grate."""
from pc import *
from pedestal import damp
from scipy.interpolate import PchipInterpolator
def curve2(p,n=16): p=np.asarray(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; u=np.linspace(0,t[-1],n); return np.c_[PchipInterpolator(t,p[:,0])(u),PchipInterpolator(t,p[:,1])(u)]
def closeseam(q,rows,cols):
    for n in q.b['solid']['nrm']: g=n.reshape(rows,cols,3); a=unit(g[:,0]+g[:,-1]); g[:,0]=g[:,-1]=a
def fork(W=4.3,H=3.6,r=.21,left='納||{大正十二年十一月}吉日',right='奉||{京都}|雲井惣右衛門',seed=3,mat='granite_old',columns=True):
    """two round columns leaning in a little, double lintel of two stones each, tie beam through the columns; W = distance of the column axes at the foot, H = top of the lintel in the middle"""
    m=Mesh(); hs=H-.53; lean=.020; N=96; st=r*2*np.pi/N; sz=damp(0,2.4,.7,2.1)
    for s,w in ((-1,left),(1,right)) if columns else ():
        C=cyl(r,taper=.09,H=H,wob=.0016,seed=seed+s,a0=-s*.45); F=lambda p,C=C,s=s:(lambda q:np.stack([q[...,0]+s*(W/2-lean*q[...,2]),q[...,1],q[...,2]],-1))(C(p))      # the letters look a little towards the middle of the path
        g,hh=text(w,.155,top=2.62,pitch=1.04); k=9; y0=max(2.62-hh-.05,.3); u0=(.3+s*.4,.2)
        carve(m,g,(-k*st,y0,k*st,2.68),mat,F=F,strips=st,depth=.0055,levels=4,uv0=u0,size=sz,fill_tint=(.40,.38,.35))
        xs=np.arange(k,N-k+1)*st; xa=np.arange(-k,N-k+1)*st; surf(m,F,xs,np.linspace(y0,2.68,14),mat,uv0=u0,size=sz); surf(m,F,xa,np.linspace(-.25,y0,9),mat,uv0=u0,size=sz); surf(m,F,xa,np.linspace(2.68,hs+.02,4),mat,uv0=u0,size=sz)
        R=np.random.default_rng(seed+s); t=np.linspace(0,2*np.pi,73); pr=curve2([(r*1.80,-.2),(r*1.78,.02),(r*1.70,.085),(r*1.47,.13),(r*1.18,.15),(r*.98,.152)]); ph=R.uniform(0,6,3); k_=1+.02*np.sin(2*t+ph[0])+.012*np.sin(5*t+ph[1])      # collar stone at the foot, hewn by hand
        P=np.stack([np.stack([s*(W/2)+a*k_*np.cos(t),a*k_*np.sin(t),z+.006*np.sin(3*t+ph[2])*(z>0)],-1) for a,z in pr]); P[:,-1]=P[:,0]; q=Mesh(); skin(q,P,mat,uv=np.stack([np.broadcast_to(t*r*1.5,(len(pr),73)),np.repeat(np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))][:,None],73,1)],-1),size=(2.2,1.2)); closeseam(q,len(pr),73); m.join(q)
    L=W/2+.92
    def bow(k0): return lambda p:np.stack([p[...,0]+np.sign(p[...,0])*np.abs(p[...,0]/L)**8*(p[...,2]-hs)*.30,p[...,1],p[...,2]+.125*np.abs(p[...,0]/L)**2.4-k0*p[...,1]**2],-1)
    for a,b,d,LL,kk,sd in ((hs,hs+.23,.175,L-.14,0.,1),(hs+.232,hs+.53,.25,L+.05,1.0,2)):
        for s in (-1,1): stone(m,(min(0,s*LL)+.0015*(s>0),-d,a),(max(0,s*LL)-.0015*(s<0),d,b),mat,r=.010,amp=.0022,seed=seed+sd*3+s,step=.07,F=bow(kk),size=(2.4,1.2) if sd==2 else (1,1.1))
    zn=hs-.66; xn=W/2+.55; hn=.25; dn=.09; xc=W/2-lean*zn      # tie beam: three stones, butting against the columns; wedges
    stone(m,(-(xc-r*.90),-dn,zn),(xc-r*.90,dn,zn+hn),mat,r=.009,amp=.002,seed=31,step=.08)
    for s in (-1,1):
        lo,hi=sorted((s*(xc+r*.82),s*xn)); stone(m,(lo,-dn,zn),(hi,dn,zn+hn),mat,r=.009,amp=.002,seed=33+s,step=.08)
        for e in (-1,1):
            w0=s*xc+e*r*.86; a,b=sorted((w0,w0+e*.25)); q=Mesh(); stone(q,(a,-.05,0),(b,.05,.085),mat,r=.006,amp=.001,seed=35+s+e*2); m.join(bend(q,lambda p,w0=w0,e=e:np.stack([p[...,0],p[...,1],zn+hn+.0005+p[...,2]*(1-.55*np.clip(e*(p[...,0]-w0)/.25,0,1))],-1)))
    stone(m,(-.125,-.08,zn+hn+.0005),(.125,.08,hs+.004),mat,r=.008,amp=.0015,seed=41)
    for y in (-1,1):      # iron cramps over the joint in the middle
        a,b=sorted((y*.174,y*.1815)); block(m,(-.17,a,hs+.085),(.17,b,hs+.125),'iron',bev=.0015)
        for x in (-.13,.13): lathe(m,[(.013,0),(.012,.005),(.007,.009),(0,.010)],'iron',M=move(x,y*.181,hs+.105)@turn('x',90*-y),n=12)
    return m
def marker(mat='granite_old'):
    """奥之院へ: square post with a low pointed top, red letters on the two faces that people see; arrows to the left and right"""
    h=.067; H=.85; m=Mesh(); f=dict(depth=.0042,fill='rope',fill_tint=(.36,.055,.045),levels=4,fsize=(.6,2.))
    def top(p): k=np.maximum(np.abs(p[...,0]),np.abs(p[...,1]))/h; return np.stack([p[...,0],p[...,1],p[...,2]+np.where(p[...,2]>H-.045,(1-np.minimum(k,1))*.032,0)+.0006*wave(p,8,.3)],-1)
    def words(s): g,_=text('奥之院へ|{一丁}',.088,top=H-.155,pitch=1.10); g=g.buffer(.0006); a=shapely.affinity.scale(Polygon([(-.050,.0),(.046,-.004),(.046,.005),(-.030,.006),(-.040,.030),(-.046,.027)]),s,1,origin=(0,0)); return unary_union([g,shapely.affinity.translate(a,0,H-.135)])
    letterstone(m,(-h,-h,-.2),(h,h,H-.03),mat,dict(y=words(1),X=words(-1)),r=.007,F=top,step=.0175,size=damp(0,.7,.8,2.4),carvekw=f)
    for B in m.b.values():      # green and dark with age, as photographed
        for i,(k,c) in enumerate(zip(B['mat'],B['tint'])): B['tint'][i]=np.where(k==m.names.index('rope'),c,c*np.array([[.55,.56,.49]],'f4')).astype('f4')
    return m
def grate(L=1.,w=.16):
    """cast iron strip over the drain, three rows of slanting slots, lying in its frame; the grate is flush with the paving (z = 0)"""
    m=Mesh(); P=box(-L/2+.001,-w/2+.012,L/2-.001,w/2-.012); holes=[]; n=int(L/.0215)
    for j in (-1,0,1):
        for i in range(n): x=(i+.5)*L/n-L/2; y=j*.0435; s=.0075; holes.append(Polygon([(x-.0045-s,y-.0165),(x+.0045-s,y-.0165),(x+.0045+s,y+.0165),(x-.0045+s,y+.0165)]).buffer(.0015,2))
    plate(m,P.difference(unary_union(holes)),.018,'iron',bev=.0012,seg=1,M=move(0,0,-.018),size=(.6,1.3),tint=(.85,.85,.9))
    for s in (-1,1): a,b=sorted((s*(w/2-.0105),s*(w/2))); block(m,(-L/2,a,-.05),(L/2,b,.0015),'iron',bev=.0015,tint=(.9,.85,.8)); a,b=sorted((s*(w/2-.03),s*(w/2-.0105))); block(m,(-L/2,a,-.05),(L/2,b,-.0195),'iron',bev=.001)
    m.add('solid',[(-L/2,-w/2,-.16),(L/2,-w/2,-.16),(L/2,w/2,-.16),(-L/2,w/2,-.16)],[(0,1,2),(0,2,3)],[(0,0),(L,0),(L,w),(0,w)],'concrete_old',nrm=(0,0,1),tint=(.25,.22,.2))
    for s in (-1,1): y=s*(w/2-.011); q=[(-L/2,y,-.16),(L/2,y,-.16),(L/2,y,-.05),(-L/2,y,-.05)]; m.quad('solid',q if s>0 else [q[1],q[0],q[3],q[2]],'concrete_old',tint=(.3,.27,.25))
    return m
def measured():
    """the stone torii of the fork as photographed: its two columns from stone/fork_stone.py, beams of the same build on top; in the frame of the fork"""
    sys.path.insert(0,HERE+'/stone'); import fork_stone as FS; xa,ya=FS.ROWS['stone_a'][:2]; xb,yb=FS.ROWS['stone_b'][:2]; W_=math.hypot(xb-xa,yb-ya); m=fork(W=W_,H=3.6,r=.212,columns=False); q=Mesh(); q.join(m,place(((xa+xb)/2,(ya+yb)/2,float(FS.zz((xa+xb)/2,(ya+yb)/2))),math.atan2(yb-ya,xb-xa))); c=FS.columns(); FS.heal(c); q.join(c); return q
if __name__=='__main__':
    for n,f in (('torii_stone',measured),('marker',marker),('grate',grate)):
        if len(sys.argv)<2 or n in sys.argv[1:]: done(n,f())
