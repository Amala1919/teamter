import numpy as np
from scipy.interpolate import PchipInterpolator as PC, make_interp_spline
# ---- drawing (4x crop px) -> mm
def sYZ(p):  # side view
    p=np.asarray(p,float); return np.stack([(1069.5-p[...,0])*1.7908,(985-7*(p[...,0]-325)/1400-p[...,1])*1.749],-1)
def fXZ(p):  # front view: (mirrored to +x by abs later)
    p=np.asarray(p,float); return np.stack([(p[...,0]-637.5)*1.68,(1022-p[...,1])*1.68],-1)
def rXZ(p):
    p=np.asarray(p,float); return np.stack([-(p[...,0]-625.5)*1.69,(1022-p[...,1])*1.68],-1)
def tXY(p):
    p=np.asarray(p,float); return np.stack([(607.5-p[...,1])*1.781,(1069.5-p[...,0])*1.7908],-1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def interp(xs,ys): 
    f=PC(xs,ys,extrapolate=False); lo,hi=xs[0],xs[-1]
    return lambda x: f(np.clip(x,lo,hi))
def crom(P,n=12,closed=False):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.sqrt(np.linalg.norm(np.diff(P,axis=0),axis=1)))]
    s=make_interp_spline(d,P,k=3) if len(P)>3 else make_interp_spline(d,P,k=min(len(P)-1,2))
    return s(np.concatenate([np.linspace(d[i],d[i+1],n,endpoint=False) for i in range(len(d)-1)]+[[d[-1]]]))
# ---- centreline silhouette in the side view (px)
hood=[(1655,404),(1690,392.5),(1715,392),(1750,397),(1800,404),(1850,412),(1900,420.5),(1950,432),(1975,440),(2000,452),(2025,469),(2042,488),(2056,514),(2063,540)]
nose=[(2065,556),(2068,580),(2072,604),(2078,622),(2085,640),(2087,665),(2087,690),(2084,715),(2078,742),(2072,764),(2069,782)]
chin=[(2076,793),(2086,801),(2090,810),(2086,824),(2075,838),(2060,850),(2042,868),(2030,888)]
under=[(2025,895),(1600,895),(1000,895),(400,895),(100,895)]
rearb=[(92,890),(80,855),(70,828),(60,805),(52,790),(49,777),(49,762),(46,735),(44.5,710),(44,690),(45,665),(48,640),(52,615),(56,590),(58.5,560),(59.5,530),(60.5,500),(62,470),(64.5,445),(69,420),(77,395),(88,370)]
glass_r=[(100,350),(125,310),(152,268),(178,232),(204,197),(214,180)]
roofc=[(222,160.5),(250,155),(320,140),(400,127),(470,120),(600,115.5),(700,113.5),(800,113),(900,115),(1000,119.5),(1100,126.5),(1180,136.5),(1230,149),(1270,166)]
wind=[(1330,198),(1400,238),(1500,295.5),(1600,357),(1660,396)]
sil_px=hood+nose+chin+under+rearb+glass_r+roofc+wind
SIL=sYZ(sil_px)
def smooth_closed(P,creases=(),n=10):
    # piecewise: split at sharp corners
    k=len(P); out=[]
    cs=sorted(creases)
    for a,b in zip(cs,cs[1:]+[cs[0]+k]):
        idx=[i%k for i in range(a,b+1)]; out.append(crom(P[idx],n)[:-1])
    return np.concatenate(out)
# corners: cowl notch, underbody ends
i_cowl=0; i_u0=len(hood)+len(nose)+len(chin); i_u1=i_u0+len(under)-1
i_rt=len(hood)+len(nose)+len(chin)+len(under)+len(rearb)+len(glass_r)
SC=smooth_closed(SIL,[i_cowl,i_u0,i_u1,i_rt,i_rt-1],8)
def setsil(sc):
    global A_,B_,D_,L2
    A_=sc; B_=np.roll(sc,-1,axis=0); D_=B_-A_; L2=(D_**2).sum(1)
_g2=[(100,350),(108,300),(114,250),(118,200),(121,184)]; _r2=[(122,180),(175,169.5)]+roofc[1:]
_s2=sYZ(hood+nose+chin+under+rearb+_g2+_r2+wind); _n=i_u0+len(under)+len(rearb)+len(_g2)
SC2=smooth_closed(_s2,[i_cowl,i_u0,i_u1,_n-1,_n],8)
setsil(SC)
def sd_sil(y,z):
    sh=np.shape(y); q=np.stack([np.ravel(y),np.ravel(z)],-1); out=np.empty(len(q))
    for i in range(0,len(q),20000):
        p=q[i:i+20000]; w=p[:,None]-A_[None]; t=np.clip((w*D_).sum(-1)/L2,0,1)
        d2=((w-t[...,None]*D_)**2).sum(-1); d=np.sqrt(d2.min(1))
        # crossing test
        a=A_[None];b=B_[None]; c=((a[...,1]>p[:,None,1])!=(b[...,1]>p[:,None,1])); 
        with np.errstate(divide='ignore',invalid='ignore'):
            xi=(b[...,0]-a[...,0])*(p[:,None,1]-a[...,1])/(b[...,1]-a[...,1])+a[...,0]
        ins=(c&(p[:,None,0]<xi)).sum(1)%2==1
        out[i:i+20000]=np.where(ins,-d,d)
    return out.reshape(sh)
# ---- half width of the body at mid length
P_=interp([150,190,230,262,300,420,474,540,608,692,760,830,894,961,1015,1030,1070,1129,1213,1297,1381,1440,1520,1600],
          [716,733,754,776,792,806,812,817,820,821,816,808,797,776,752,747.5,742,734,714,689,661,639,606,566])
def zbelt(y): return 1022+(np.clip(y,-900,1500)-955)*(27/1528.)
TFu=interp([-1840,-1700,-1600,-1505,-1434,-1347,-1165,-1000,-850,-700,-500],[175,128,103,82,68,51,31,15,5,1,0])
TFl=interp([-1840,-1700,-1630,-1559,-1452,-1300,-1000],[60,33,22,12,3,0,0])
TRu=interp([1000,1200,1330,1467,1611,1700,1780,1840],[0,2,8,24,44,58,74,90])
TRl=interp([1300,1500,1647,1718,1780,1840],[0,1,5,14,26,45])
CF=(-1168.,287.); CR=(1333.,287.)
def tri(u): return np.clip(1-np.abs(u),0,1)
_sh=sYZ([(300,430),(395,449),(540,458),(900,465),(1090,470),(1300,474),(1500,478),(1530,477),(1560,469),(1590,452),(1620,432)]); _shc=interp(_sh[::-1,0],_sh[::-1,1])
_lo=sYZ([(600,694),(760,685),(950,686),(1250,690),(1400,697),(1485,711)]); _loc=interp(_lo[::-1,0],_lo[::-1,1])
_t1=sYZ([(620,797),(650,778),(690,755),(745,740),(1000,740),(1322,742),(1370,758),(1410,779),(1445,799)]); _t1c=interp(_t1[::-1,0],_t1[::-1,1])
_t2=sYZ([(620,799),(660,784),(700,768),(750,759),(1000,758),(1312,761),(1360,773),(1405,789),(1445,801)]); _t2c=interp(_t2[::-1,0],_t2[::-1,1])
def folds(y,z):
    """fold lines of the doors as small offsets of the side surface: shoulder line, lower line, scoop above the sill, arc ahead of the door"""
    y=np.asarray(y,float); z=np.asarray(z,float)
    a=5.5*tri((z-_shc(y))/55)*ss(-900,-760,y)*(1-ss(950,1180,y))
    d=_loc(y)-z; b=-5.*ss(0,26,d)*(1-ss(40,170,d))*ss(-760,-640,y)*(1-ss(700,850,y))
    zb=364.; h=np.clip((_t1c(y)-zb)/95,0,1); t=np.clip((_t1c(y)-z)/np.maximum(_t1c(y)-_t2c(y),8),0,1); r=np.clip((z-zb+4)/np.maximum(_t2c(y)-zb,20),0,1)
    c=-11.*h*np.minimum(t,r**.8)*(z>zb-4)
    q=np.hypot(y+1168,z-287); e=4.*tri((q-672)/48)*ss(330,460,z)*(1-ss(720,800,z))*ss(-800,-700,y)*(1-ss(-560,-470,y))
    return a+b+c+e
def S(y,z,flare=True):
    zz=z+(1015-zbelt(y))*ss(860,990,z)*(1-ss(1060,1250,z))
    p=P_(zz)
    wu=ss(560,740,z); 
    s=p-(TFu(y)*wu+TFl(y)*(1-wu))-(TRu(y)*wu+TRl(y)*(1-wu))
    # top of the cabin runs narrower to the rear and front
    s=s+folds(y,z)
    if flare:
        for (cy,cz),R,lip in ((CF,455.,826.),(CR,449.,828.)):
            r=np.hypot(y-cy,z-cz); w=ss(R,384,r)*0.94
            up=ss(150,330,z)
            s=s+np.maximum(lip-s,0)*w*up
    return s
def shift(x,y,z):
    x=np.abs(x); x2=x*x; x4=x2*x2
    # front
    kf=np.interp(z,[200,560,640,740,910,1010,1040],[.50,.50,.62,1.0,1.38,1.3,1.3])
    ff=(1.79e-4*x2+4.97e-10*x4)*kf
    # windscreen
    ww=np.interp(z,[1030,1430,1520],[1.0,.72,.45]); fw=(6.3e-5*x2+6.17e-10*x4)*ww
    w=ss(-1140,-1000,y); f=ff*(1-w)+fw*w
    front=1-ss(-520,150,y)
    a=np.interp(z,[200,900,1010,1070,1380,1480],[0,0,5e-5,2.16e-4,2.2e-4,1.5e-4]); b=np.interp(z,[200,520,800,1010,1070,1380,1480],[2.2e-10,2.2e-10,3.55e-10,4.5e-10,1.53e-10,2e-10,1.5e-10])
    fr=a*x2+b*x4
    rear=ss(900,1500,y)
    ax=np.abs(x)
    nose=3.2*tri((z-855)/30)*(1-ss(400,450,ax))*(1-ss(-1560,-1500,y)); tail=2.6*tri((z-914)/34)*(1-ss(430,480,ax))*ss(1500,1560,y)
    return -f*front+fr*rear+nose-tail
def crown(x,y,z):
    x2=x*x
    roof=ss(1250,1400,z)*(5.3e-5*x2)
    hd=(1-ss(1010,1060,z))*ss(840,930,z)*(1-ss(-900,-800,y))*np.interp(y,[-1600,-1433,-1308,-1129,-900],[7e-5,7e-5,3.5e-5,2.2e-5,1.5e-5])*x2
    xh=np.interp(y,[-1568,-1147],[467,521]); xr=np.interp(y,[-296,1557],[459,387]); ax=np.abs(x)
    fold=5.*ss(xh-16,xh+16,ax)*(1-ss(1000,1030,z))*ss(850,905,z)*(1-ss(-1130,-1040,y))+3.5*ss(xr-14,xr+14,ax)*ss(1400,1440,z)*ss(-330,-250,y)
    return roof+hd+fold
def smax(a,b,k):
    h=np.clip(k-np.abs(a-b),0,None)/k; return np.maximum(a,b)+h*h*k*.25
def f0(x,y,z):
    x=np.abs(np.asarray(x,float)); y=np.asarray(y,float); z=np.asarray(z,float)
    x,y,z=np.broadcast_arrays(x,y,z)
    g=sd_sil(y+shift(x,y,z),z+crown(x,y,z))
    s=x-S(y,z)
    kr=np.interp(y,[-650,-420,-150,150],[34,42,75,105]); k=np.interp(z,[200,300,700,860,960],[50,100,110,75,48]); w=ss(1000,1060,z); k=k*(1-w)+kr*w
    return smax(g,s,k)
def _targets():
    T=[]
    def a(x,y,z): 
        x,y,z=np.broadcast_arrays(*[np.asarray(v,float) for v in (x,y,z)]); T.extend(np.stack([x.ravel(),y.ravel(),z.ravel()],-1))
    a([227,370,459,548,601,726,770],[-1827,-1818,-1806,-1793,-1760,-1693,-1630],550)
    a([797,815],[-1559,-1452],550)
    a([432,512,610,699],[-1732,-1702,-1648,-1577],740); a([735,751],[-1505,-1434],[760,800])
    a([412,512,663,740],[-1720,-1594,-1415,-1347],[779,899,930,918])
    a([747,735,708],[-788,-1129,-1308],[1009,994,968]); a(672,[-1129,-1218,-1308,-1433],[1006,997,979,926])
    
    for yy in (0,300,600,900,1150): a([747,734,712,686,656,630,611,580,545],yy,[1028,1129,1208,1297,1381,1440,1468,1494,1505])
    a([300,495,533,584],300,[1521,1514,1505,1494])
    a([569,620,669],[-296,-596,-896],[1403,1236,1024]); a([594,622,651],[-413,-592,-771],[1343,1238,1114]); a([658,686,722],[-413,-592,-745],[1322,1212,1062]); a([674,706],[-413,-592],[1290,1180])
    a([334,494,583,690,752,784],[1835,1822,1813,1797,1781,1754],520); a([802,817],[1718,1647],520)
    a([548,672,747],[1781,1736,1700],800); a([512,610,711],[1763,1700,1643],1005)
    a([334,459,565,699],[1736,1718,1682,1620],1070); a([699,615],[1620,1467],[1070,1385])
    T=np.array(T); A=[]
    for y,z in SIL[::3]: A.append([0,y,z])
    for y in (-700,-300,200,700): 
        for z in (350,500,700,900): A.append([S(np.array(y),np.array(z)),y,z])
    for y in (-1168,1333):
        for z in (670,): A.append([826,y,z])
    return T,np.array(A,float)
_T,_A=_targets(); _P=np.r_[_T,_A]; _r=np.r_[f0(*_T.T),0*_A[:,0]]; _sg=np.array([190.,230.,130.])
def _K(p,q): return np.exp(-.5*(((p[:,None]-q[None])/_sg)**2).sum(-1))
_w=np.linalg.solve(_K(_P,_P)+0.12*np.eye(len(_P)),_r)
def f(x,y,z):
    x=np.abs(np.asarray(x,float)); x,y,z=np.broadcast_arrays(x,np.asarray(y,float),np.asarray(z,float)); v=f0(x,y,z)
    p=np.stack([x.ravel(),y.ravel(),z.ravel()],-1); c=np.concatenate([_K(p[i:i+20000],_P)@_w for i in range(0,len(p),20000)]) if len(p) else np.zeros(0)
    return v-c.reshape(v.shape)
def root(o,d,lo,hi,n=36,it=26):
    """first outside crossing seen from far: march from hi inward; o,d arrays (...,3)"""
    o=np.asarray(o,float);d=np.asarray(d,float);o,d=np.broadcast_arrays(o,d)
    ts=np.linspace(hi,lo,n); prev=np.full(o.shape[:-1],hi,float); res=np.full(o.shape[:-1],np.nan); found=np.zeros(o.shape[:-1],bool); last=prev.copy()
    A=np.full(o.shape[:-1],hi,float);B=np.full(o.shape[:-1],lo,float)
    for i,t in enumerate(ts):
        p=o+d*t; v=f(p[...,0],p[...,1],p[...,2])<0
        new=v&~found; B[new]=t; A[new]=ts[max(i-1,0)]; found|=new
        if found.all(): break
    for _ in range(it):
        m=(A+B)/2; p=o+d*m[...,None]; v=f(p[...,0],p[...,1],p[...,2])<0
        B=np.where(v,m,B);A=np.where(v,A,m)
    m=np.where(found,(A+B)/2,np.nan)
    return o+d*m[...,None]
def on_side(y,z): 
    y,z=np.broadcast_arrays(np.asarray(y,float),np.asarray(z,float)); o=np.stack([0*y,y,z],-1); return root(o,np.array([1.,0,0]),0,900)
def on_front(x,z,y0=-900):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return root(np.stack([x,0*x+y0,z],-1),np.array([0,-1.,0]),0,1000)
def on_rear(x,z,y0=900):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return root(np.stack([x,0*x+y0,z],-1),np.array([0,1.,0]),0,1000)
def on_top(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); return root(np.stack([x,y,0*x+600],-1),np.array([0,0,1.]),0,1000)
def normal(p,h=.5):
    p=np.asarray(p,float); g=np.stack([f(p[...,0]+(h if i==0 else 0),p[...,1]+(h if i==1 else 0),p[...,2]+(h if i==2 else 0))-f(p[...,0]-(h if i==0 else 0),p[...,1]-(h if i==1 else 0),p[...,2]-(h if i==2 else 0)) for i in range(3)],-1)
    return g/np.linalg.norm(g,axis=-1,keepdims=True)
