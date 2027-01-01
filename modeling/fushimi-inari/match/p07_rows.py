"""Every torii of the first metres of both tunnels as a rigid body: place along and beside the way, turn, lean, height, from the edges in photograph 07 -> match/fork_rows.json"""
from p07_posts import *
RO,LN=.0755,.018
# per torii (number 2 = the first behind the front one): free edge left low (at the black line) | left high (at the tie beam) | right low | right high | underside of the tie beam at the left corner (y) | thick left, right
TL=[(183.8,181.6,573.6,None,200.5),(197,189.7,569.3,None,206.6),(210,205,565.8,None,208.2),(221.7,213.9,563.8,None,211.5),(240.5,234.8,560,551.8,214.7,1,0),(248,244.2,557.8,None,219.5),(258,253.7,553.8,547.8,225.2),(267.5,261.8,548.8,None,233.7),(278,276.3,546.5,544,237.3),(286,285.3,544.5,None,241.3),(293,293.4,540.8,542.4,247),(300,297.4,536,None,252.1),(308,307,532.7,None,257)]
TR=[(724.5,738,1111.3,1116,219.4),(727.8,745,1096,1100,225.5),(732.8,749.7,None,1092,227.7),(739,756.7,1084.5,1088,230),(746.5,760.6,1079.5,1080.4,234.4),(754.8,772.3,1071.3,1072.7,239.4),(760.5,776.6,1063,1069,245.3),(768.5,780,1055.3,1058,253.4),(774.5,None,1045,1040.5,257,0,1),(780,793.4,1040,1034.8,261.6),(785.6,799,1037,1030.4,263.6),(788.6,802.8,1033.5,None,270.6)]
def yb(n):
    S=json.load(open(os.path.dirname(OUT)+'/fork_black.json')); return A(S[n+'x']),A(S[n+'y'])
class Torii:
    """position s, middle m beside the way, turn, sideways lean (rigid), half width w of the axes at the ground"""
    def __init__(s,Y,S,m,yaw,roll,w=.85,lean=LN): s.Y=Y; s.S=S; p=Y.at(S,m); h=float(np.interp(S,Y.S,Y.h))+yaw; s.o=p; s.ex=A([np.cos(h),np.sin(h),0.]); s.ey=A([-np.sin(h),np.cos(h),0.]); s.roll=roll; s.w=w; s.lean=lean
    def pt(s,x,z,y=0.): c,q=np.cos(s.roll),np.sin(s.roll); return s.o+s.ex*(x*c+z*q)+s.ey*y+A([0,0,1.])*(-x*q+z*c)
    def post(s,side,z): return s.pt(side*(s.w-s.lean*z),z)
def fitrow(C,Y,T,m0,s0,step=.20,w=.85):
    n=len(T); MY=max(1,n)
    def mk(v,i): return Torii(Y,v[4*i],v[4*i+1],v[4*i+2],v[4*i+3],w=w+v[-1]*.05)
    def res(v):
        R=[]
        for i,t in enumerate(T):
            K=mk(v,i); thl,thr=(t[5],t[6]) if len(t)>5 else (0,0); hb=1.86+v[4*n+i]
            for side,x,z,th in ((-1,t[0],.50,thl),(-1,t[1],hb,thl),(1,t[2],.50,thr),(1,t[3],hb,thr)):
                if x is None: continue
                px=tangent(C,K.post(side,z),RO*(1.25 if th else 1)*(1 if z<1 else .94),-side)[0]; R.append((px-x)/1.2)
            if t[4]: R.append((C.see(K.pt(-.76,hb))[0][1]-t[4])/1.5)
            R+=[v[4*i+2]/.03,(v[4*i+3]-v[3])/.02 if i else v[3]/.05,v[4*n+i]/.05]
            if i: R+=[(v[4*i]-v[4*i-4]-step)/.03,(v[4*i+1]-v[4*i-3])/.02,(v[4*i+2]-v[4*i-2])/.025]
            if i>1: R.append((v[4*i+1]-2*v[4*i-3]+v[4*i-7])/.02)
        R.append(v[-1]); return np.array(R)
    v0=np.concatenate([[s0+step*i,m0,0.,0.] for i in range(n)]+[np.zeros(n+1)]); r=least_squares(res,v0,loss='soft_l1',max_nfev=300); v=r.x; print('cost %.1f half width %.3f'%(r.cost,w+v[-1]*.05)); q=v[:4*n].reshape(n,4); print(np.c_[q[:,0],np.r_[0,np.diff(q[:,0])],q[:,1],np.degrees(q[:,2:]),1.86+v[4*n:5*n]].round(3)); return q,1.86+v[4*n:5*n],w+v[-1]*.05
# the front pair: free edges (x, height of the picture y, side of the torii, edge: -1 left +1 right), feet, underside of the tie beam (left corner, right corner)
T1=dict(L=dict(e=[(171.3,529,-1,1),(130,529,-1,-1),(162.3,197,-1,1),(122.6,112,-1,-1),(165,285,-1,1),(125.3,285,-1,-1),(575.5,510,1,-1),(609,510,1,1),(553.6,203,1,-1),(586.7,200,1,1),(548,126,1,-1),(578.3,126,1,1)],foot=[(150,673,-1),(600,645,1)],beam=((166,197),(553.6,203.3)),top=((160,113),(548,124.5)),s0=-.05),
 R=dict(e=[(719.3,504,-1,1),(688.3,504,-1,-1),(734,216,-1,1),(706,200,-1,-1),(737,143,-1,1),(1119,534,1,-1),(1161.7,534,1,1),(1122.9,192,1,-1),(1126.7,104,1,-1),(1165,104,1,1)],foot=[(1141,690,1)],beam=((735,216),(1122,191.4)),top=((738,142.5),(1126,103)),s0=.55))
def fitfront(C,Y,q):
    def mk(v): return Torii(Y,v[0],v[1],v[2],v[3],w=v[4],lean=v[5])
    def edge(K,r,x,y,side,e):      # x of the edge of a post where it crosses the row y
        z=np.linspace(-.1,2.4,60); px=tangent(C,K.post(side,z[:,None]*1.)[...,0,:] if False else np.array([K.post(side,t) for t in z]),r,e); return np.interp(-y,-px[::1,1][::1],px[:,0]) if px[0,1]<px[-1,1] else np.interp(y,px[::-1,1],px[::-1,0])
    def res(v):
        K=mk(v); R=[(edge(K,v[6],x,y,s,e)-x)/1. for x,y,s,e in q['e']]
        for x,y,s in q['foot']: p=C.see(K.post(s,0.)-A([0,v[6],0]))[0]; R.append((p[1]-y)/4)
        for (x,y),s in zip(q['beam'],(-1,1)): p=C.see(K.pt(s*(v[4]-.13),v[7],-.025))[0]; R.append((p[1]-y)/1.)
        for (x,y),s in zip(q['top'],(-1,1)): p=C.see(K.pt(s*(v[4]-.13),v[8],-.06))[0]; R.append((p[1]-y)/1.)
        return np.array(R+[v[1]/.2,v[2]/.2,v[3]/.05,(v[4]-.92)/.05,(v[5]-.02)/.01,(v[6]-.0755)/.004,(v[7]-1.83)/.05,(v[8]-v[7]-.32)/.02])
    r=least_squares(res,[q['s0'],.0,0,0,.92,.02,.0755,1.84,2.16],max_nfev=300); v=r.x; print('front: s %.3f beside %.3f turn %.2f lean %.2f half %.3f batter %.4f r %.4f beam %.3f lintel %.3f cost %.1f'%(v[0],v[1],*np.degrees(v[2:4]),*v[4:],r.cost)); print(res(v).round(1)); return v
STONES=dict(a=dict(edge=[(120.5,0),(117,370),(114.5,740)],foot=[(115,747),(97,762),(60,778),(20,788)],ring=[(162,758),(150,786),(120,808),(80,833),(43,845)],side=1),b=dict(edge=[(1166,0),(1164.8,370),(1163.7,740)],foot=[(1163,743),(1180,757),(1215,771),(1250,777)],ring=[(1116,747),(1122,768),(1150,795),(1200,823),(1262,835)],side=-1))
def fitstone(C,zz,q):
    """round column on a round collar: middle, radius at the foot, lean, collar radius and height"""
    sd=q['side']; a=np.linspace(0,2*np.pi,181)
    def rim(x,y,r,z): return C.see(np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(181,z)])[0]
    def res(v):
        x,y,r,le,Rr,t=v; g=zz(x,y); R=[]
        z=np.linspace(.1,3.2,40); P=np.c_[x+sd*le*z,np.full(40,y),g+z]; px=np.array([tangent(C,p,r*(1-.028*h),sd) for p,h in zip(P,z)])
        for X,Y_ in q['edge']: R.append(np.interp(Y_,px[::-1,1],px[::-1,0])-X)
        for pts,c in ((q['foot'],rim(x,y,r,g+t)),(q['ring'],rim(x,y,Rr,g+.012))):
            for p in pts: d=c-p; k=np.hypot(*d.T).argmin(); R.append(np.hypot(*(d[k]))/2)
        return np.array(R+[(r-.18)/.02,(le-.04)/.02,(Rr-.34)/.06,(t-.09)/.04])
    r=least_squares(res,[-sd*1.95,2.75,.18,.04,.34,.09],max_nfev=300); print('stone',r.x.round(3),'cost %.1f'%r.cost,res(r.x).round(1)); return r.x
if __name__=='__main__':
    v=A(json.load(open(OUT))['v']); C,zz,L,R,u=parts(v); np.set_printoptions(linewidth=200,suppress=True); out={}
    for n,Y,T,s0 in (('L',L,TL,-.05),('R',R,TR,.45)): q,h,w=fitrow(C,Y,T,0.,s0); out[n]=dict(q=q.round(4).tolist(),h=h.round(4).tolist(),w=round(float(w),4),front=fitfront(C,Y,T1[n]).round(5).tolist())
    for n in 'ab': out['stone_'+n]=fitstone(C,zz,STONES[n]).round(5).tolist()
    json.dump(out,open(os.path.dirname(OUT)+'/fork_rows.json','w'))
