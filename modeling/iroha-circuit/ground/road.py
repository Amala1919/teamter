"""road, gutters, lines, retaining walls, guard rails of the mountain lap in pieces of 120 m -> work/iroha-circuit/ground/<kind>_<piece>.npz"""
import sys,os,glob; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.join(H,'..','..','work','iroha-circuit'); sys.path.insert(0,os.path.join(H,'..','..','ginza-circuit'))
from core import *; C=Course(); G=np.load(OUT+'/ground.npz'); W=OUT+'/../ground'; os.makedirs(W,exist_ok=True); [os.remove(f) for f in glob.glob(W+'/*.npz')]; PC=120; NP=int(np.ceil(C.N/PC)); M={}; R=np.random.default_rng(8)
def mesh(k,s): return M.setdefault((k,int(s%C.N//PC)),Mesh())
def P(s,d,u): return C.pos(s,d,u)
def strip(kind,S,cols,mat,tint=(1,1,1),glow=0.,uvd=None,flip=False):
    """a band along the lap: cols = list of (d(S), up(S)) from right to left as seen in driving direction (d growing); faces look up / to the right-hand rule of that order"""
    S=np.asarray(S,float); pts=[P(S,np.broadcast_to(np.asarray(c[0],float),S.shape),0)+np.c_[0*S,0*S,np.broadcast_to(np.asarray(c[1],float),S.shape)] for c in cols]; n=len(S); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[0],axis=0),axis=1))] if uvd is None else S
    w=[np.zeros(n)]; [w.append(w[-1]+np.linalg.norm(b-a,axis=1)) for a,b in zip(pts,pts[1:])]; q=np.arange(n-1); pc=(S[:-1]%C.N//PC).astype(int)
    for g in np.unique(pc):
        i=q[pc==g]; k=np.r_[i,i[-1]+1]; m=len(k); V=np.concatenate([p[k] for p in pts]); U=np.concatenate([np.c_[L[k],x[k]] for x in w]); T=[]
        for c in range(len(pts)-1): a=np.arange(m-1)+c*m; T+=[np.c_[a,a+1,a+1+m],np.c_[a,a+1+m,a+m]]
        T=np.concatenate(T); T=T[:,::-1] if flip else T; f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,j],f) for j in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; mesh(kind,g*PC).add('solid',V,T,U,mat,nrm=N,tint=tint,glow=glow)
def runs(m,gap=0):
    a=np.nonzero(np.diff(np.r_[0,m.astype(int),0]))[0].reshape(-1,2); return [(int(p),int(q)) for p,q in a]
S=np.r_[np.arange(0,C.N,2.),float(C.N)]; hL,hR=C.at('hwL',S),C.at('hwR',S); f=np.linspace(-1,1,9); crown=lambda x:.05*(1-np.abs(x)**1.6)
strip('road',S,[(np.where(x<0,hR,hL)*x,crown(x)) for x in f],'asphalt',tint=(1.08,1.08,1.1))
# worn wheel tracks are left to the renderer; paint: edge lines, broken centre line, red grip bands before and in the hairpins
for sd,h in ((1,hL),(-1,hR)): a,b=sd*(h-.42),sd*(h-.27); lo,hi=(a,b) if sd>0 else (b,a); u=lambda d,h=h:crown(d/h)+.008; strip('road',S,[(lo,u(lo)),(hi,u(hi))],'line_white',tint=(.92,.92,.9))
k=np.abs(C.curv)
for s in np.arange(0,C.N,15.):
    if k[int(s):int(s)+8].max()<1/16.: q=s+np.arange(0,6.1,2); strip('road',q,[(-.075,.058),(.075,.058)],'line_white',tint=(.9,.9,.88))
hair=[]; 
for a,b in runs(k>1/17.):
    if b-a<10 or C.tunnel[a]: continue
    if hair and a-hair[-1][1]<12: hair[-1][1]=b
    else: hair.append([a,b])
hair=[(a,b) for a,b in hair if np.abs(np.sum(C.curv[a:b]))>1.9]; print('hairpins',len(hair))
for a,b in hair:
    for i in range(9): s=a-62+i*6.; q=np.array([s,s+.75,s+1.5]); w1,w2=C.at('hwR',q)-.5,C.at('hwL',q)-.5; strip('road',q,[(-w1+(w1+w2)*t,crown(np.abs(-1+2*t))+.006) for t in np.linspace(0,1,7)],'kerb_paint',tint=(.42,.13,.09))
# gutter: concrete channel with a lip, then gravel to the shoulder; on the low side a concrete kerb block carries the rail
wl={'L':G['wallL'],'R':G['wallR']}; bank={}
z=lambda p:ground(p[:,:2])
for key,sd,h in (('L',1,hL),('R',-1,hR)):
    wa=np.interp(S,np.arange(C.N+1),np.r_[wl[key],wl[key][:1]]); E=[(h,0.),(h+.32,-.055),(h+.40,-.04),(h+.45,.10),(h+.60,.10),(h+.62,.02)]; E=[(sd*d,u) for d,u in E]; E=E if sd>0 else E[::-1]; strip('edge',S,E,'concrete',tint=(.82,.81,.78))
    G1=[(sd*(h+.62),.02),(sd*(h+1.55),-.03),(sd*(h+2.3),-.35)]; strip('edge',S,G1 if sd>0 else G1[::-1],'gravel',tint=(.8,.78,.74))
    for a,b in runs(wa>.3):
        if b-a<4: continue
        q=S[a:b]; hh=np.maximum(wa[a:b],.6); base=h[a:b]+1.42; lean=.22; t=np.clip(np.minimum(np.arange(len(q)),np.arange(len(q))[::-1])/2.,0,1); hh=hh*(.35+.65*t); F=[(sd*base,-.25),(sd*(base+hh*lean),hh),(sd*(base+hh*lean+.45),hh),(sd*(base+hh*lean+.5),hh-.7)]; kind=['stone_wall','concrete_board','stone_wall','crib'][R.integers(0,4)] if b-a>20 else 'stone_wall'; F=F if sd<0 else F
        strip('wall',q,F if sd>0 else F[::-1],kind,tint=(.86,.85,.80))
        for e,fl in ((0,False),(-1,True)):      # closed ends
            c=[P(q[e],x[0][e],0)+[0,0,x[1][e] if np.ndim(x[1]) else x[1]] for x in F]; v=np.array(c); t_=C.at('t',q[e])*(1 if fl else -1); m=mesh('wall',q[min(e,0)] if e==0 else q[-2]); T=[(0,1,2),(0,2,3)]; nn=np.cross(v[1]-v[0],v[2]-v[0]); T=[x[::-1] for x in T] if nn@np.r_[t_,0]<0 else T; m.add('solid',v,T,np.c_[(v[:,:2]-v[0,:2])@C.at('n',q[e]),v[:,2]-v[0,2]],kind,nrm=np.r_[t_,0],tint=(.86,.85,.80))
    # guard rail where the ground falls away, or on the outside of a bend
    drop=C.at('z',S)-z(P(S,sd*(h+6.),0)); need=((drop>.6)|((C.at('curv',S)*sd<-1/40.)&(wa<.3)))&(wa<.3)&~C.tunnel[(S%C.N).astype(int)]; need=np.convolve(need,np.ones(9),'same')>3; need&=wa<.3; bank[key]=need
    for a,b in runs(need):
        if b-a<8: continue
        q=np.arange(S[a],S[b-1]+.1,2.); hq=C.at('hwL' if sd>0 else 'hwR',q)+.95; prof=[(0.,.42),(.045,.46),(.045,.50),(-.0,.55),(-.0,.57),(.045,.62),(.045,.66),(0.,.70)]      # the W of the beam, bulging toward the road
        fade=np.clip(np.minimum(np.arange(len(q)),np.arange(len(q))[::-1])/2.,.35,1); L=[(sd*(hq-o),u*fade) for o,u in prof]; strip('rail',q,L if sd>0 else L[::-1],'guardrail',tint=(.95,.95,.93)); Lb=[(sd*(hq-o+.012),u*fade) for o,u in prof]; strip('rail',q,Lb[::-1] if sd>0 else Lb,'guardrail',tint=(.6,.6,.58))
        for s in q[1:-1:2]:
            hh=C.at('hwL' if sd>0 else 'hwR',s)+1.05; c=P(s,sd*hh,0); r=.057; A=np.linspace(0,2*np.pi,9); ring=np.c_[np.cos(A),np.sin(A),0*A]; V=np.r_[c+ring*r-[0,0,.3],c+ring*r+[0,0,.78]]; i=np.arange(8); T=np.r_[np.c_[i,i+1,i+10],np.c_[i,i+10,i+9]]; m=mesh('rail',s); m.add('solid',V,T,np.c_[np.tile(A*r,2),np.repeat([0,1.08],9)],'guardrail',nrm=np.r_[ring,ring],tint=(.9,.9,.88)); V=np.r_[c+ring[:8]*r+[0,0,.78]]; m.add('solid',V,[(0,j,j+1) for j in range(1,7)],V[:,:2],'guardrail',nrm=(0,0,1.),tint=(.8,.8,.78))
np.savez(OUT+'/sides.npz',railL=bank['L'],railR=bank['R'],hair=np.array(hair)); T={}
for (k_,p),m in M.items(): m.save('%s/%s_%03d.npz'%(W,k_,p)); T[k_]=T.get(k_,0)+sum(m.count().values())
print('triangles',T,sum(T.values()),'pieces',len(M))
