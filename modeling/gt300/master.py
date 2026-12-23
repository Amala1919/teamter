import numpy as np
from scipy.interpolate import PchipInterpolator as PC, make_interp_spline
# ---- drawing px -> mm.  written wheelbase, width and height win; each view has its own two scales
def sYZ(p): p=np.asarray(p,float); return np.stack([(p[...,0]-454)*5.28,(671-p[...,1])*5.55],-1)
def fXZ(p): p=np.asarray(p,float); return np.stack([-(p[...,0]-1083)*5.372,(395-p[...,1])*5.156],-1)   # left half of the picture -> +x
def rXZ(p): p=np.asarray(p,float); return np.stack([-(p[...,0]-1083)*5.376,(671-p[...,1])*5.53],-1)
def tXY(p): p=np.asarray(p,float); return np.stack([(236-p[...,1])*5.915,(p[...,0]-454)*5.28],-1)        # upper half of the picture -> +x
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def interp(xs,ys):
    f=PC(xs,ys,extrapolate=False); lo,hi=xs[0],xs[-1]
    return lambda x: f(np.clip(x,lo,hi))
def crom(P,n=12):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(P,axis=0),axis=1)))]
    s=make_interp_spline(d,P,k=3) if len(P)>3 else make_interp_spline(d,P,k=min(len(P)-1,2))
    return s(np.concatenate([np.linspace(d[i],d[i+1],n,endpoint=False) for i in range(len(d)-1)]+[[d[-1]]]))
def chain(*segs):
    out=[]
    for s in segs: out.append(crom(s,8)[:-1] if len(s)>2 else np.linspace(s[0],s[1],8,endpoint=False))
    return np.concatenate(out)
class Sil:
    def __init__(s,P): s.A=P; s.B=np.roll(P,-1,0); s.D=s.B-s.A; s.L=(s.D**2).sum(1)+1e-12
    def __call__(s,y,z):
        sh=np.shape(y); q=np.stack([np.ravel(y),np.ravel(z)],-1); out=np.empty(len(q))
        for i in range(0,len(q),20000):
            p=q[i:i+20000]; w=p[:,None]-s.A[None]; t=np.clip((w*s.D).sum(-1)/s.L,0,1); d=np.sqrt(((w-t[...,None]*s.D)**2).sum(-1).min(1))
            a,b=s.A[None],s.B[None]; c=((a[...,1]>p[:,None,1])!=(b[...,1]>p[:,None,1]))
            with np.errstate(divide='ignore',invalid='ignore'): xi=(b[...,0]-a[...,0])*(p[:,None,1]-a[...,1])/(b[...,1]-a[...,1])+a[...,0]
            out[i:i+20000]=np.where((c&(p[:,None,0]<xi)).sum(1)%2==1,-d,d)
        return out.reshape(sh)
# ---- centre section of the lower body (mm)
nose=[(-1936,40),(-1938,172),(-1945,320)]
lip=[(-1945,320),(-1963,345),(-1969,372),(-1963,400),(-1911,466),(-1785,540),(-1610,638),(-1500,673),(-1341,711),(-1235,723),(-1130,736),(-1030,749),(-900,752),(-700,753)]
mid=[(-700,753),(0,800),(700,846),(1000,853)]
deck=[(1000,853),(1093,844),(1220,828),(1370,808),(1536,782),(1610,768),(1690,751),(1740,737),(1778,716),(1808,686),(1827,655),(1840,618),(1868,580),(1900,543),(1922,512),(1928,488),(1921,464)]
tail=[(1921,464),(1908,455),(1905,435),(1897,360),(1880,240),(1878,40)]
SB=Sil(chain(nose,lip,mid,deck,tail,[(1878,40),(-1936,40)]))
# ---- centre section of the cabin
ws=[(-1100,650),(-905,759),(-813,807),(-681,882),(-549,955),(-417,1024),(-285,1087),(-153,1133),(-21,1153),(111,1160),(243,1159),(375,1143),(507,1110),(639,1066),(771,1007),(903,944),(1008,884),(1093,844),(1300,740)]
SCB=Sil(chain(ws,[(1300,740),(1300,500)],[(1300,500),(-1100,500)],[(-1100,500),(-1100,650)]))
Pn=interp([0,200,361,473,538,600,688,736,804,870,911,935,960],[0,7,24,58,82,112,160,198,258,335,405,470,560])
Pt=interp([0,300,473,556,650,753,793,850,887,915,935,960],[0,9,34,56,82,118,136,172,212,275,380,520])
kn=interp([300,400,505,572,608,650,720],[1,1.02,.70,.33,.22,.14,.08])
kt=interp([400,555,669,735,770],[1,1.12,1.2,.95,.55])
zbelt=interp([-690,-580,0,390,780,1000],[731,735,764,783,800,818])
prof=interp([-60,0,15,40,85,160,250,600],[672,726,752,790,831,850,857,862])
def Sdoor(y,z): return prof(zbelt(y)-z)
_q=[(520,interp([200,440,510,560,620,690,745,783,820],[904,903,890,871,857,838,795,728,690])),
    (800,interp([200,560,640,690,730,765,800,830],[924,922,912,893,853,775,662,610])),
    (1035,interp([200,640,700,735,760,790,830],[936.5,936.5,928,906,850,740,620])),
    (1280,interp([200,680,900],[937.5,937.5,937.5]))]
def Srear(y,z):
    """smooth curve in y through the sections above, no overshoot"""
    y,z=np.broadcast_arrays(np.asarray(y,float),np.asarray(z,float))
    Y=np.array([250,420]+[a for a,_ in _q]); V=np.stack([Sdoor(y,z),Sdoor(y,z)+4*ss(620,480,z)]+[q(z) for _,q in _q]); h=np.diff(Y).reshape((-1,)+(1,)*y.ndim); d=np.diff(V,axis=0)/h
    m=np.zeros_like(V); w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]
    with np.errstate(divide='ignore',invalid='ignore'): k=(w1+w2)/(w1/d[:-1]+w2/d[1:])
    m[1:-1]=np.where(d[:-1]*d[1:]>0,k,0); m[-1]=0
    i=np.clip(np.searchsorted(Y,y,'right')-1,0,len(Y)-2); t=np.clip((y-Y[i])/(Y[i+1]-Y[i]),0,1); H=Y[i+1]-Y[i]; g=lambda A,j: np.take_along_axis(A,j[None],0)[0]
    return (2*t**3-3*t**2+1)*g(V,i)+(t**3-2*t**2+t)*H*g(m,i)+(3*t**2-2*t**3)*g(V,i+1)+(t**3-t**2)*H*g(m,i+1)
def Sfront(y,z): return interp([150,300,560,800],[932.5,937.5,936.5,932.5])(z)+0*np.asarray(y,float)
Arear=interp([600,800,1035,1246,1400,1563,1650,1750],[20,85,95,55,48,40,20,0])
def Sside(y,z,mode): return Sfront(y,z) if mode=='front' else Sdoor(y,z) if mode=='door' else Srear(y,z)
def body0(x,y,z,mode):
    sh=Pn(x)*kn(z)*(1-ss(-1100,-900,y))-Pt(x)*kt(z)*ss(1250,1520,y)
    cr=Arear(y)*ss(560,790,x)*(y>500)+np.interp(y,[-1150,-1030,-900,-745],[0,20,30,42])*ss(640,790,x)*(y<0)
    g=SB(y-sh,z+cr); s=x-Sside(y,z,mode)
    k=np.interp(y,[-1700,-1500,900,1400,1700],[45,62,40,62,60]); return smax(g,s,k)
Sc=interp([600,745,785,861,940,1012,1095,1130,1200],[790,728,712,664,628,592,532,500,430])
rd=interp([300,390,544,771,929,1093],[0,2,12,48,90,140])
aw=interp([745,940,1036,1062,1110,1160],[5.8e-4,5.3e-4,4.2e-4,3.6e-4,2.2e-4,1e-4])
bw=interp([850,1000,1100],[1.9e-9,1.4e-9,.8e-9])
def cabin0(x,y,z):
    sh=aw(z)*x*x*(1-ss(-250,100,y))-bw(z)*x**4*ss(250,560,y)
    cr=1.35e-4*x*x*ss(900,1040,z)+7*ss(178,158,x)*ss(1080,1130,z)*ss(-190,-120,y)*ss(500,440,y)
    g=SCB(y-sh,z+cr); s=x-(Sc(z)-rd(y)*1.)
    s=s*.86
    return smax(g,s,np.interp(y,[-600,-300,0,600,900],[30,40,60,45,40]))
def ss_(a,b,x): return ss(a,b,x)
def smax(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.maximum(a,b)+h*h*k*.25
def _T(rows): return np.array(rows,float)
# points where two views agree, used to pull the surface onto the lamps
TF=_T([(467,-1868,418),(580,-1833,389),(688,-1788,394),(736,-1752,412),(757,-1733,449),(763,-1698,505),(747,-1655,572),(714,-1622,608),(650,-1585,638),(537,-1755,546),(580,-1682,593),
       (361,-1930,250),(538,-1900,250),(698,-1812,250),(804,-1712,250),(890,-1590,250),(0,-1943,300),(0,-1911,466),(0,-1610,638),(0,-1341,711),(0,-1100,740),(800,-1300,722),(800,-1000,727),(860,-1240,726)])
TR=_T([(753,1662,669),(763,1712,614),(750,1742,550),(715,1602,735),(473,1822,555),(500,1775,669),(527,1730,719),(650,1576,755),(0,1827,655),(0,1540,782),(0,1200,830),(556,1866,440),(793,1808,400),(887,1760,400),(0,1905,435),(780,1246,769),(800,1450,752),(840,1300,754)])
SG=np.array([150.,190.,110.]); 
def _K(p,q): return np.exp(-.5*(((p[:,None]-q[None])/SG)**2).sum(-1))
_w={}
def corr(mode,p):
    T=TF if mode=='front' else TR
    if mode not in _w:
        r=body0(*T.T,mode); _w[mode]=np.linalg.solve(_K(T,T)+.3*np.eye(len(T)),r)
    return np.concatenate([_K(p[i:i+30000],T)@_w[mode] for i in range(0,len(p),30000)]) if len(p) else np.zeros(0)
MODE='front'
def setmode(m):
    global MODE; MODE=m
def f(x,y,z):
    x=np.abs(np.asarray(x,float)); x,y,z=np.broadcast_arrays(x,np.asarray(y,float),np.asarray(z,float))
    if MODE=='cabin': return cabin0(x,y,z)
    if MODE=='door': return (x-Sdoor(y,z))*.9
    if MODE=='sideq': return (x-Srear(y,z))*.9
    v=body0(x,y,z,MODE)
    return v-corr(MODE,np.stack([x.ravel(),y.ravel(),z.ravel()],-1)).reshape(v.shape)
def root(o,d,lo,hi,n=36,it=24):
    o=np.asarray(o,float);d=np.asarray(d,float);o,d=np.broadcast_arrays(o,d)
    ts=np.linspace(hi,lo,n); found=np.zeros(o.shape[:-1],bool); A=np.full(o.shape[:-1],hi,float);B=np.full(o.shape[:-1],lo,float)
    for i,t in enumerate(ts):
        p=o+d*t; v=f(p[...,0],p[...,1],p[...,2])<0; new=v&~found; B[new]=t; A[new]=ts[max(i-1,0)]; found|=new
        if found.all(): break
    for _ in range(it):
        m=(A+B)/2; p=o+d*m[...,None]; v=f(p[...,0],p[...,1],p[...,2])<0; B=np.where(v,m,B);A=np.where(v,A,m)
    return o+d*np.where(found,(A+B)/2,np.nan)[...,None]
def on_side(y,z): y,z=np.broadcast_arrays(np.asarray(y,float),np.asarray(z,float)); return root(np.stack([0*y,y,z],-1),np.array([1.,0,0]),0,1050)
def on_front(x,z,y0=-1200): x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return root(np.stack([x,0*x+y0,z],-1),np.array([0,-1.,0]),0,900)
def on_rear(x,z,y0=1250): x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return root(np.stack([x,0*x+y0,z],-1),np.array([0,1.,0]),0,800)
def on_top(x,y,z0=300): x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); return root(np.stack([x,y,0*x+z0],-1),np.array([0,0,1.]),0,1000)
def normal(p,h=.7):
    p=np.asarray(p,float); g=np.stack([f(*(p[...,j]+(h if i==j else 0) for j in range(3)))-f(*(p[...,j]-(h if i==j else 0) for j in range(3))) for i in range(3)],-1)
    return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-12)
