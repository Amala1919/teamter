"""Things that always stand between the two tunnels: the young evergreen behind the marker stone. Called by place.py and torii_stone.py"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_,H_+'/site',H_+'/match',H_+'/stone',H_+'/props',H_+'/halls']
from kit import *; import p07; from p07_posts import tangent; from p07_rows import Torii,yb; import importlib.util as _u; _s=_u.spec_from_file_location('sitefork',H_+'/site/fork.py'); SF=_u.module_from_spec(_s); _s.loader.exec_module(SF)
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union; import shapely
V=np.array(json.load(open(H_+'/match/fork.json'))['v']); ROWS=json.load(open(H_+'/match/fork_rows.json')); CAM=p07.parts(V)[0]; zz=SF.plane; G=SF.G; W=SF.W; LW,RW=SF.way('LEFT'),SF.way('RIGHT')
on=lambda x,y,z=None:CAM.on(x,y,z if z is not None else (lambda a,b:float(zz(a,b))))      # the point of the ground that stands at a pixel of the photograph
have=lambda a,b:a if os.path.exists(TEX+'/%s_a.jpg'%a) else b
def heal(m): import wood; wood.heal(m)
def sapling():
    """young evergreen between the two rows: one dark stem, thin steep twigs, leathery leaves"""
    m=Mesh(); SD=[]; R=np.random.default_rng(21); foot=on(637,590); D=foot[1]; P=lambda x,y,d=0.: CAM.p+CAM.ray(x,y)*((D+d)/CAM.ray(x,y)[1]); stem=[P(638,596),P(636,520),P(634,440),P(631,360),P(632,300),P(628,240)]; t=np.linspace(0,1,40); st=np.stack([np.interp(t,np.linspace(0,1,6),np.array(stem)[:,i]) for i in range(3)],-1); wob=lambda n,a:np.stack([a*(np.sin(np.linspace(0,5.5,n)*k_+q_)+.5*np.sin(np.linspace(0,13,n)*k_+2*q_)) for k_,q_ in zip(R.uniform(.8,1.3,2),R.uniform(0,6.28,2))]+[np.zeros(n)],-1); st=st+wob(40,.009)*np.clip(t*6,0,1)[:,None]; st=np.r_[[st[0]+(.010,-.004,-.20),st[0]+(.006,-.002,-.05)],st]; kn=1+.16*np.abs(np.sin(np.arange(42)*1.9+R.uniform(0,6)))*(R.random(42)<.5); rr=np.r_[.030,.0215,np.interp(t,[0,.06,.3,1],[.0150,.0128,.0100,.0035])]*kn; tube(m,st,rr,'bark_shii',12,tint=(.42,.34,.29))
    for k0,(x1,y1),(x2,y2) in ((4,(647,505),(655,420)),(9,(622,455),(614,372)),(16,(640,395),(651,318))):      # it forks close to the ground
        a_=st[k0]; q=np.array([a_,a_*.6+P(x1,y1)*.4+(0,0,.02),P(x1,y1,.03),P(x1*.4+x2*.6,(y1+y2)/2,.06),P(x2,y2,.10)]); u=np.linspace(0,1,18); q=np.stack([np.interp(u,np.linspace(0,1,5),q[:,i]) for i in range(3)],-1)+wob(18,.006)*np.clip(u*5,0,1)[:,None]; tube(m,q,np.linspace(.0078,.0028,18),'bark_shii',9,tint=(.38,.31,.27)); SD.append(q)
    LV=[]
    def leaf_(o,d,l,roll):
        d=unit(d); s=unit(np.cross(d,(0,0,1))+1e-6); u=np.cross(s,d); s,u=s*math.cos(roll)+u*math.sin(roll),u*math.cos(roll)-s*math.sin(roll); LV.append((o,d,s,u,l))
    def twig(p,d,L,r,depth):
        n=max(4,int(L/.03)); q=[p]; dd=unit(np.asarray(d,float))
        for i in range(n): dd=unit(dd+R.normal(0,.10,3)+(0,0,.05)); q.append(q[-1]+dd*L/n)
        q=np.array(q); tube(m,q,np.linspace(r,r*.45,n+1),'bark_shii',6,tint=(.36,.28,.24))
        for i in range(1,n+1):
            if depth and i>1 and R.random()<.34: twig(q[i],unit(dd+R.normal(0,.55,3)+(0,0,.15)),L*R.uniform(.35,.6),r*.6,depth-1)
            if i>n*.35 or depth==0:
                for _ in range(1 if i<n else 4):
                    if R.random()<.78: a=R.uniform(0,6.28); leaf_(q[i],unit(dd*.55+A(math.cos(a),math.sin(a),R.uniform(-.45,.5))),R.uniform(.045,.085),R.normal(0,.5))
    for k in np.linspace(.26,.99,30): i=2+int(k*39); a=R.uniform(0,6.28); twig(st[i],(math.cos(a)*.75,math.sin(a)*.55,R.uniform(.45,1.1)),R.uniform(.16,.40)*(1.15-.5*k),.0036,1)
    for q in SD:
        for i in (6,9,12,14,16,17): b_=R.uniform(0,6.28); twig(q[i],(math.cos(b_)*.7,math.sin(b_)*.5,R.uniform(.5,1.1)),R.uniform(.10,.22),.0026,1)
    us=np.array([-1,0,1.]); ys=np.linspace(0,1,7); hw=np.interp(ys,[0,.12,.35,.6,.85,1],[.02,.55,.98,1.,.55,.0]); V=[];T=[];N=[];UV=[];C=[]; o=0
    for p,d,s,u,l in LV:
        w=l*.20*R.uniform(.85,1.15); arc=R.uniform(-.1,.5); X=us[None]*hw[:,None]*w; fold=np.abs(us)[None]*hw[:,None]*w*.35; Y=ys*l; z=-arc*l*(ys**2)*.5; Q=p+d*(Y[:,None]+.006)[...,None]+s*X[...,None]+u*(fold+z[:,None])[...,None]; V.append(Q.reshape(-1,3)); tr=grid_tri(7,3); T.append(tr+o); o+=21; UV.append(np.stack([np.broadcast_to(us[None]*.5+.5,(7,3)),np.broadcast_to(ys[:,None],(7,3))],-1).reshape(-1,2)); n_=unit(np.cross(np.gradient(Q,axis=1),np.gradient(Q,axis=0))); N.append(n_.reshape(-1,3)); C.append(np.ones((21,3))*R.uniform(.55,1.25)*A(1.,1.,R.uniform(.8,1.1)))
    m.add('leaf',np.concatenate(V),np.concatenate(T),np.concatenate(UV),'ever_old',nrm=np.concatenate(N),tint=np.concatenate(C)*A(.55,.62,.72)); print('leaves',len(LV)); return m
def marker_place():
    """frame -> place of the marker stone: turned so that two of its faces show to those who arrive"""
    p=on(666,640); return place((p[0],p[1]+.085,float(G(p[0],p[1]))-.02),math.radians(-30)+math.atan2(-p[0],p[1]))
def lantern_places():
    """the three lanterns that the photograph shows: pixel of the top, distance at which it hangs beside the posts, size from its width"""
    L=[]
    for x,y,D,k in ((400,284,8.27,.89),(936.3,311.5,14.2,.67),(963,321.5,20.,.78)): d=CAM.ray(x,y); p=CAM.p+d*(D/(d@CAM.f)); L.append(place(p,math.atan2(-p[0],p[1])+.35)@np.diag([k,k,k,1.]))      # pixel, metres away, size
    return L
if __name__=='__main__': m=sapling(); heal(m); check(m,'sapling'); save('props/fork_sapling',m)
