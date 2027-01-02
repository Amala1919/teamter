"""What years do to a torii after it is built: every post leans its own way, bleaches, darkens on the rain side, is rubbed by hands and shoulders. Used by tunnels.py (shared shapes) and match/own.py"""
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
    def f(a,z): u=(a/(2*np.pi)%1)*na; v=(1-np.abs(z/2.2%2-1)).clip(0,.999)*(nz-1); i,j=np.floor(u).astype(int),np.floor(v).astype(int); s,t=u-i,v-j; s,t=s*s*(3-2*s),t*t*(3-2*t); i2=(i+1)%na; i%=na; return (g[j,i]*(1-s)+g[j,i2]*s)*(1-t)+(g[j+1,i]*(1-s)+g[j+1,i2]*s)*t
    return f
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def wear(m,paint,R,level=1.,hue=1.,tall=1.):
    """tints per point; hue = how far the colours may drift apart, tall = height against the small torii"""
    from torii import PAINT_; pc=np.array(PAINT_.get(paint,(.60,.13,.05))); B=m.b['solid']; ip=m.names.index(paint); posts=[]      # dust and bare wood have colours of their own, reckoned from the paint they lie on
    for j in range(len(B['pos'])):
        P=B['pos'][j]
        if int(B['mat'][j].ravel()[0])!=ip or len(P)<150 or np.ptp(P[:,2])<1.2 or np.ptp(P[:,0])>.4: continue
        N=B['nrm'][j]; z=P[:,2]; a=np.arctan2(N[:,1],N[:,0]); s=np.sign(P[:,0].mean()); T=np.ones((len(P),3)); own=np.exp(R.normal(0,.10*level)); ga,ba=R.normal(0,.055*level*hue),R.normal(0,.10*level*hue); T*=own*np.array([1,np.exp(ga),np.exp(ga+.35*ba)])      # blue goes with green: paint that fades turns salmon, never purple
       
        top=R.uniform(1.05,1.75)*tall; b=R.beta(1.,2.4)*.9*level*S_(top,top+R.uniform(.15,.6),z+_net(R,7,16,.13)(a,z)); T*=1-b[:,None]+b[:,None]*np.array([1.,1+.22*hue,1+.55*hue])      # sun and rain have taken the red
        a0=R.uniform(-np.pi,np.pi); d=np.abs((a-a0+np.pi)%(2*np.pi)-np.pi); w=R.beta(1.,1.8)*.62*level*S_(R.uniform(.9,1.5),.35,d+_net(R,9,18,.28)(a,z))*(.55+.45*S_(-.2,.5,_net(R,6,9,.5)(a,z))); T*=1-w[:,None]*np.array([.42,.52,.45])      # rain side: dirt and algae
        T*=1-((.10+.15*(float(own)*977%1))*min(level,1.1))*(np.abs(np.sin(a))**3)[:,None]*np.array([.85,1.,1.])      # grime on the sides where posts stand close together: this is what makes them look round under a grey sky (no number drawn for it: the places that follow must not move)
        c=R.uniform(.95,1.3); h=R.beta(1.,2.)*.42*level*np.exp(-((z-c)/.24)**2)*(.6+.4*np.cos(a-(np.pi if s>0 else 0)+R.uniform(-.7,.7))); T*=1-h[:,None]*np.array([.50,.66,.75])      # hands, shoulders, bags
        if paint in('shu_old','shu_pink','shu_worn','shu_rose') and R.random()<.34: lo_=float(z.min()); q=np.clip(S_(.16,.02,z-lo_-.05+_net(R,9,26,.055)(a,z)),0,1)*R.uniform(.55,.9); T*=1-q[:,None]+q[:,None]*np.clip(np.array([.225,.168,.112])/pc,0,5.)      # the paint has gone just above the sleeve, grey-brown wood shows
        R9=np.random.default_rng(int(float(own)*1e7)%2**31); q=np.clip(S_(.42,.03,z-float(z.min())-.05+_net(R9,10,30,.06)(a,z)),0,1)*R9.uniform(.14,.52); T*=1-q[:,None]+q[:,None]*np.clip(np.array([.395,.212,.122])/pc,0,5.)      # dust and dried splashes on the lowest 40 cm (numbers of its own: the places that follow must not move)
        f=R.uniform(.2,.9)*level*S_(.26,.0,z-.50+_net(R,11,20,.05)(a,z)); T*=1-f[:,None]*np.array([.30,.28,.22]); T*=np.exp(_net(R,16,12,.060*level)(a,z)+_net(R,11,5,.080*level)(a,z))[:,None]; hg=_net(R,13,5,.080*level*hue)(a,z)+_net(R,18,13,.042*level*hue)(a,z); T[:,1]*=np.exp(hg-.05*hue); T[:,2]*=np.exp(1.0*hg-.05*hue); g_=T[:,1]/T[:,0]; T[:,1]*=np.where(g_>1.,1+.09*np.tanh((g_-1)/.09),g_)/g_      # streaks of brightness and hue that run down the post, 3 to 8 cm wide and 20 to 50 long: measured, photographs have most of their variation at 3 to 20 cm; lacquer ages towards red and pink, never towards yellow
        T[:,2]=np.minimum(T[:,2],.60*T[:,1]*pc[1]/pc[2])      # old red goes to salmon and brown, never to lilac
        B['tint'][j]=(B['tint'][j]*np.clip(T,.28,(2.2,2.6,5.))).astype('f4'); posts.append((s,own))
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../halls'); import wood; wood.heal(m); return m
def gaussian(R,n,sd): x=R.normal(0,1,n+4); x=np.convolve(x,[.25,.5,.25],'same')[2:-2]; return x*sd
BOARDS=('shu_beam','shu_faded','shu_dark','shu_flame','shu_brown')
def some_beam(R,paint): return str(R.choice(('shu_beam','shu_faded','shu_dark','shu_flame',paint),p=(.44,.17,.17,.05,.17)))
def shift_beams(m,names,R):
    """another length of the same board: the picture moves along the beam"""
    B=m.b['solid']; ids=[m.names.index(x) for x in names if x in m.names]; o=R.uniform(0,2.4)
    for j in range(len(B['uv'])):
        if int(B['mat'][j].ravel()[0]) in ids and np.ptp(B['pos'][j][:,2])<.6: B['uv'][j]=(B['uv'][j]+np.array([0,o])).astype('f4')
