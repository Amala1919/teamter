"""Photograph 33 (black and white, night): camera, course of the way, every post, beam and the lantern, read from the picture -> match/night33.json. Same bend of the left row as s 22 to 34.5; own course of a few centimetres beside LEFT, so that the edges of the paving fall on those of the photograph"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../site']
from place import *; import q33; from fit import Way,Cam; from kit import move,turn
S0=34.55; KN=np.array([0,1.5,3,4.5,6,7.5,9,10.5,12,13.5,15,16.5,18,20.5]); N=len(KN)
LEAN=.045      # the posts of this stretch lean in by 2.6 degrees on the mean
class Course:
    """the way as photograph 33 shows it; s runs away from the camera (downhill), d positive = left of who walks down"""
    def __init__(c,v):
        h,d,yaw,pi,ro,lf=v[:6]; c.C0=Cam(h,d,yaw,pi,ro,84.5/36*1280*np.exp(lf),(640,640)); c.Y=Way(v[6:6+N],v[6+N:6+2*N],KN); c.e=v[-8:-4]; c.u=v[-4:]
        j=BENDS['COURSE33']; a=j['a']; c.a=a; q_=np.arange(2.,17.,.25); c.sc=j['sc']; c.p0=np.r_[j['o'],float(np.mean(ground(LEFT.at(c.sc-q_)[0])-np.interp(q_,c.Y.S,c.Y.Z)))]; ca,sa=math.cos(a),math.sin(a); c.R=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]]); q=c.C0; c.C=C3((0,0,0),0,0,0,q.F,q.c); c.C.p=c.R@q.p+c.p0; c.C.f,c.C.r,c.C.u=c.R@q.f,c.R@q.r,c.R@q.u
    def at(c,s,d=0.,z=0.): s=np.atleast_1d(np.asarray(s,float)); return c.Y.at(s,np.broadcast_to(d,s.shape),z)@c.R.T+c.p0
    def head(c,s): return c.a+math.pi/2+np.interp(s,c.Y.S,c.Y.h)      # compass angle (mathematical) of walking down
    def see(c,P): return c.C.see(P)
def slope33(s,h):
    """heights along the left row (s from below) with the slope that photograph 33 shows between its camera and 17.45 m before it; runs out into the surveyed heights at s 16 and 44. Called by site/ground.py"""
    j=BENDS['COURSE33']; Y=Way(*(lambda v:(v[6:6+N],v[6+N:6+2*N]))(np.array(json.load(open(H+'/night33.json'))['v'])),KN); q=j['sc']-s; a,b=j['span']; lo,hi=j['sc']-17.45,j['sc']-1.2; z=np.interp(q,Y.S,Y.Z); m=(s>=lo)&(s<=hi); z=z+(h-z)[m].mean(); d=z-h; d0,d1=np.interp([lo,hi],s,d); f=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); d=np.where(s<lo,d0*f((s-a)/(lo-a)),np.where(s>hi,d1*f((b-s)/(b-hi)),d)); return np.where((s>a)&(s<b),h+d,h)
def load(f=None): return Course(np.array(json.load(open(f or H+'/night33.json'))['v']))
def outline(c,s,d,r,side,z,a,b):
    """pixels of one edge of a post. a = lean to the middle beyond LEAN, b = lean down the way, per metre above z .62"""
    z=np.atleast_1d(np.asarray(z,float)); sg=np.sign(d); P=c.at(np.full(len(z),s),d-sg*(LEAN+a)*(z-.62),0.); h=c.head(s); P[:,:2]+=np.array([math.cos(h),math.sin(h)])*(b*(z-.62))[:,None]; P[:,2]+=z; rr=r*(1-.07*z/2.1); e=P[:,:2]-c.C.p[:2]; D=np.linalg.norm(e,axis=1); an=np.arctan2(e[:,1],e[:,0])-side*np.arcsin(rr/D); t=np.sqrt(D**2-rr**2); P[:,0]=c.C.p[0]+np.cos(an)*t; P[:,1]=c.C.p[1]+np.sin(an)*t; return c.see(P)[0]
def atrow(c,y,*k): z=np.linspace(-.3,2.4,136); P=outline(c,*k[:4],z,*k[4:]); return float(np.interp(-y,-P[::1,1][::1],P[:,0])) if np.all(np.diff(-P[:,1])>0) else float(np.interp(y,P[::-1,1],P[::-1,0])),float(np.interp(y,P[::-1,1],z[::-1]))
def post(c,d,r,side,f,t,last):
    """place s and leans of a post from its edge at the foot line f=(x,y) and near the top t=(x,y); also how the edge moves with s and d"""
    S=np.arange(max(last-.3,.9),20.,.04); X=np.array([atrow(c,f[1],s,d,r,side,0.,0.)[0] for s in S])-f[0]; k=np.flatnonzero((X[:-1]*X[1:]<=0)&(np.abs(X[:-1]-X[1:])<400))
    if not len(k): return None
    k=k[0]; s=S[k]-X[k]*(S[k+1]-S[k])/(X[k+1]-X[k]); s=s-(atrow(c,f[1],s,d,r,side,0.,0.)[0]-f[0])*(S[k+1]-S[k])/(X[k+1]-X[k]); return float(s)
def leans(c,s,d,r,side,f,t):
    g=lambda a,b:atrow(c,t[1],s,d,r,side,a,b)[0]; a=b=0.
    for _ in range(2): x0=g(a,b); ga,gb=(g(a+.01,b)-x0)/.01,(g(a,b+.01)-x0)/.01; wa,wb=.016**2,.020**2; m=t[0]-x0+ga*a+gb*b; q=m/(ga*ga*wa+gb*gb*wb); a,b=ga*wa*q,gb*wb*q
    return float(a),float(b),float(g(a,b)-t[0])
# ---- torii: [y of the lower edge of the tie beam on the right post, on the left post] in pixels; the rest follows from posts33 (edges traced in the photograph)
BEAMS={-3:(10,10),-2:(32,29),-1:(60,58),0:(69,66),1:(82,77),2:(98,103),3:(101,99),4:(107,111),5:(117,125),6:(126,122),7:(135,134),8:(146,141),9:(147,146),10:(155,150),11:(163,158),12:(168,168),13:(173,172),14:(182,184),15:(196,197),16:(198,195),17:(200.5,201),18:(202.5,203),19:(216.5,213),20:(217,212),21:(222,221),22:(230,227),23:(232,229),24:(238,236),25:(239,237),26:(241.7,239),27:(243,241),28:(244,242),29:(246,243),30:(248,246),31:(250,248),32:(248.5,247),33:(249,247),34:(249.5,247.5),35:(250,248),36:(250.5,248),37:(251,248),38:(251.5,249),39:(252,249),40:(270.5,269),41:(278.4,278),42:(279,278),43:(280,279),44:(281,280),45:(281.5,281),46:(285.6,285),47:(287,287),48:(288,288),49:(296.4,297),50:(297,297.5),51:(297.5,298),52:(298,299),53:(299,300),54:(300,301),55:(301,302),56:(303,303),57:(305,304),58:(306,306),59:(308,309)}
LEFTFOOT={2:1245,3:1204,4:1182,5:1100,6:1095,7:1064,8:1000,10:930,12:896,13:884,14:818,16:781,17:797}      # foot of the left posts: pixel rows
def table():
    """every torii as (sR,dR,leanR,footR, sL,dL,leanL,footL, zR,zL), near to far"""
    c=load(); P=json.load(open(H+'/night33.json')); R_=np.random.default_rng(33); R,L=P['R'],P['L']; T=[]; fx=lambda o,y:atrow(c,y,o['s'],o['d'],.0755,1,o['a'],o['b'])[1]
    for i,o in enumerate(L): o['foot']=float(np.clip(fx(o,LEFTFOOT[i])-.0,.42,.66)) if i in LEFTFOOT else None
    med=.522; nl=[o for o in L if o['s']<5.45]; used=[]
    def beam(o,sd,y):
        if y is None: return None
        z=np.linspace(1.5,2.3,81); q=c.at(np.full(81,o['s']+.02),o['d']-np.sign(o['d'])*(.0755+(LEAN+o['a'])*(z-.62)),0.); q[:,2]+=z; return float(np.interp(-y,-c.see(q)[0][:,1],z))
    def other(o,d,ds=0.): return dict(s=o['s']+ds,d=d+float(R_.normal(0,.005)),a=float(R_.normal(0,.010)),b=float(o['b']+R_.normal(0,.006)),foot=None)
    sk=0.
    for s in (-1.43,-1.25,-1.02,-.84,-.63,-.45,-.22,-.03,.19,.37,.58,.80,.97,1.16,1.36,1.58,1.80): o=dict(s=s+.01,d=.861,a=.005,b=0.,foot=None); T.append((other(o,-.849,R_.normal(0,.03)),o,None))
    for i,o in enumerate(nl): sk=.6*sk+R_.normal(0,.022); T.append((other(o,-.849,sk),o,i-len(nl) if i-len(nl)>=-3 else None))
    for i,o in enumerate(R):
        l=min((x for x in L if x['s']>5.45),key=lambda x:abs(x['s']-o['s'])); l=l if abs(l['s']-o['s'])<.11 and id(l) not in used else None; sk=.6*sk+R_.normal(0,.022); l and used.append(id(l)); T.append((o,l or other(o,.861,sk),i))
    s=R[-1]['s']
    while s<19.5: s+=.153+R_.uniform(.01,.08); o=dict(s=s,d=-.85,a=.02,b=.01,foot=None); T.append((o,other(o,.861,0.),None))
    Q_=np.random.default_rng(3311); out=[]; zr=1.83; last=[-9.,-9.]
    for r,l,k in T:
        r,l=dict(r),dict(l)
        for j,o in enumerate((r,l)):      # nobody stands in his neighbour
            o['s']=max(o['s'],last[j]+.1535); last[j]=o['s']
        y=BEAMS.get(k); zR=beam(r,-1,y[0]) if y else zr+R_.normal(0,.012); zL=beam(l,1,y[1]) if y else zR+R_.normal(0,.006)
        if y and abs(zL-zR)>.035: zL=zR+np.sign(zL-zR)*.02      # left ends that are only guessed
        l['b']+=float(Q_.normal(0,.0024))      # the lights on the left posts do not hang on one string
        for o in (r,l): o['foot']=o['foot'] if o['foot'] and .40<o['foot']<.66 else med+float(R_.normal(0,.022))
        out.append((r,l,zR,zL,k))
    return c,out
if __name__=='__main__':
    c,T=table(); [print(k,'R s %.2f foot %.2f beam %.3f | L s %.2f foot %.2f beam %.3f turn %.1f'%(r['s'],r['foot'],zR,l['s'],l['foot'],zL,math.degrees(math.atan2(l['s']-r['s'],1.71)))) for r,l,zR,zL,k in T]
