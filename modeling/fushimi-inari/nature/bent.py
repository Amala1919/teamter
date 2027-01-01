"""Old crooked trunks for the wood round the fork: grown trees of veg.py, bent, with deep dark mossy bark; crown thinned -> geo/plants/bent_*_near.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from fi import *
BEND=dict(a=(.55,7.5,.3,.20,3.1,1.),b=(-.42,5.5,1.9,.12,2.2,2.),c=(.30,9.,4.,.10,3.7,.5))      # sway in metres, its length, phase; a second shorter one
def bent(k,src='sugi_a',keep=3):
    m=Mesh.load(GEO+'/plants/%s_near.npz'%src); A1,l1,p1,A2,l2,p2=BEND[k]; f=lambda z:np.clip(z/2.,0,1)*(A1*(np.sin(2*np.pi*z/l1+p1)-np.sin(p1))*.6+A2*np.sin(2*np.pi*z/l2+p2)*.5); R=np.random.default_rng(ord(k))
    for b,B in m.b.items():
        if not B['n'] or not B['n'][0]: continue
        p=B['pos'][0]; z=p[:,2].copy(); p[:,0]+=f(z); p[:,1]+=.6*f(z+2.)-.6*f(np.float64(2.))
        if b=='solid':      # furrows that run up the trunk, knots
            r=np.hypot(p[:,0]-f(z),p[:,1]-(.6*f(z+2.)-.6*f(np.float64(2.)))); an=np.arctan2(p[:,1],p[:,0]-f(z)); w=(r<.6)&(z<14); g=np.sin(an*11+2.2*np.sin(z*1.7)+1.1*np.sin(z*5.1))*.5+np.sin(an*23+3*np.sin(z*2.3+1))*.3; k_=1+np.where(w,.10*g+.10*np.sin(z*.9+an)*np.sin(z*2.1),0); k_=np.where((r>.33)&(z>1.1)&(z<11),.19/np.maximum(r,.01),k_); y0=.6*f(z+2.)-.6*f(np.float64(2.)); st=(r>.33)&(z>1.1)&(z<11); p[:,1]=np.where(st,y0+(p[:,1]-y0)*k_,p[:,1]); p[:,0]=f(z)+(p[:,0]-f(z))*k_; p[:,1]*=np.where(w,1+.06*g,1); B['tint'][0]=(B['tint'][0]*np.clip(.62+.55*g,.18,1.3)[:,None]*np.where((np.sin(z*.8+an*2)>.2)[:,None],(.80,1.,.52),(.72,.70,.60))).astype('f4')
        else: t=B['tri'][0].reshape(len(B['tri'][0]),3); n=13; q=t[:,0]//n; B['tri'][0]=t[R.permutation(q.max()+1)[q]%keep==0]
        B['pos'][0]=p.astype('f4')
    save('plants/bent_%s_near'%k,m)
if __name__=='__main__': [bent(k) for k in BEND]
