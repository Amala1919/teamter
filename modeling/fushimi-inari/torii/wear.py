"""What years do to a torii after it is built: every post leans its own way, bleaches, darkens on the rain side, is rubbed by hands and shoulders, gets patches of new paint. Used by tunnels.py (shared shapes) and match/own.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
def lean(m,W,left,right,z0=.62):
    """left, right = how far each post leans (to the side, forward) per metre of height; turns about z0, beams and lettering follow"""
    l,r=np.asarray(left,float),np.asarray(right,float)
    for B in m.b.values():
        for j,p in enumerate(B['pos']): k=np.clip((p[:,:1]+W/2)/W,0,1); q=np.asarray(p,float).copy(); q[:,:2]+=(q[:,2:3]-z0)*(l*(1-k)+r*k); B['pos'][j]=q.astype('f4')
def _net(R,na,nz,sd):
    """soft random field round the post (wraps) and up it: f(angle, height 0..2.2)"""
    g=R.normal(0,sd,(nz,na))
    def f(a,z): u=(a/(2*np.pi)%1)*na; v=np.clip(z/2.2,0,.999)*(nz-1); i,j=np.floor(u).astype(int),np.floor(v).astype(int); s,t=u-i,v-j; s,t=s*s*(3-2*s),t*t*(3-2*t); i2=(i+1)%na; i%=na; return (g[j,i]*(1-s)+g[j,i2]*s)*(1-t)+(g[j+1,i]*(1-s)+g[j+1,i2]*s)*t
    return f
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def wear(m,paint,R,level=1.,patches=0.,r=.0755,W=1.69,slope=.018,taper=.07,H=2.06):
    """tints per point; patches = how many repaired places a post has on average"""
    B=m.b['solid']; ip=m.names.index(paint); posts=[]
    for j in range(len(B['pos'])):
        P=B['pos'][j]
        if int(B['mat'][j].ravel()[0])!=ip or len(P)<150 or np.ptp(P[:,2])<1.2 or np.ptp(P[:,0])>.4: continue
        N=B['nrm'][j]; z=P[:,2]; a=np.arctan2(N[:,1],N[:,0]); s=np.sign(P[:,0].mean()); T=np.ones((len(P),3)); own=np.exp(R.normal(0,.10*level)); T*=own*np.array([1,np.exp(R.normal(0,.055*level)),np.exp(R.normal(0,.10*level))])
        top=R.uniform(1.05,1.75); b=R.beta(1.,2.4)*.9*level*S_(top,top+R.uniform(.15,.6),z+_net(R,7,16,.13)(a,z)); T*=1-b[:,None]+b[:,None]*np.array([1.02,1.24,2.1])      # sun and rain have taken the red
        a0=R.uniform(-np.pi,np.pi); d=np.abs((a-a0+np.pi)%(2*np.pi)-np.pi); w=R.beta(1.,1.8)*.62*level*S_(R.uniform(.9,1.5),.35,d+_net(R,9,18,.28)(a,z))*(.55+.45*S_(-.2,.5,_net(R,6,9,.5)(a,z))); T*=1-w[:,None]*np.array([.42,.52,.45])      # rain side: dirt and algae
        c=R.uniform(.95,1.3); h=R.beta(1.,2.)*.42*level*np.exp(-((z-c)/.24)**2)*(.6+.4*np.cos(a-(np.pi if s>0 else 0)+R.uniform(-.7,.7))); T*=1-h[:,None]*np.array([.50,.66,.75])      # hands, shoulders, bags
        f=R.uniform(.2,.9)*level*S_(.26,.0,z-.50+_net(R,11,20,.05)(a,z)); T*=1-f[:,None]*np.array([.30,.28,.22]); T*=np.exp(_net(R,8,24,.045*level)(a,z))[:,None]
        B['tint'][j]=(B['tint'][j]*np.clip(T,.28,2.2)).astype('f4'); posts.append((s,own))
    for s,own in posts:
        for _ in range(int(R.poisson(patches))):      # repaired places: a coat of another year with its own brush edge
            z0=R.uniform(.52,1.45); h=min(R.choice([.10,.22,.45,.8])*R.uniform(.7,1.4),1.72-z0); a0=R.uniform(-np.pi,np.pi); da=R.uniform(.9,2.6) if R.random()<.75 else 6.27; na,nz=26,20; A_,Z_=np.meshgrid(np.linspace(0,1,na),np.linspace(0,1,nz)); ea=gaussian(R,nz,.035),gaussian(R,nz,.035); ez=gaussian(R,na,.014),gaussian(R,na,.014); a=a0+da*(A_*(1+ea[1][:,None]-ea[0][:,None])+ea[0][:,None]); z=z0+h*Z_+ez[0][None]*(1-Z_)+ez[1][None]*Z_; x0=s*(W/2-slope*z); rr=r*(1-taper*z/H)+.0007; n_=np.stack([np.cos(a),np.sin(a),0*a],-1); P=np.stack([x0+rr*n_[...,0],rr*n_[...,1],z],-1); k=own*np.exp(R.normal(0,.14)); skin(m,P,str(R.choice(['shu_new','shu_mid'])),uv=np.stack([a*r+R.uniform(0,1),z+R.uniform(0,2)],-1),tint=(k,k*R.uniform(.82,1.15),k*R.uniform(.8,1.3)))
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../halls'); import wood; wood.heal(m); return m
def gaussian(R,n,sd): x=R.normal(0,1,n+4); x=np.convolve(x,[.25,.5,.25],'same')[2:-2]; return x*sd
def shift_beams(m,names,R):
    """another length of the same board: the picture moves along the beam"""
    B=m.b['solid']; ids=[m.names.index(x) for x in names if x in m.names]; o=R.uniform(0,2.4)
    for j in range(len(B['uv'])):
        if int(B['mat'][j].ravel()[0]) in ids and np.ptp(B['pos'][j][:,2])<.6: B['uv'][j]=(B['uv'][j]+np.array([0,o])).astype('f4')
