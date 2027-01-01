"""Photograph 07 (the two mouths of the tunnels): what was read from it, in pixels of 1280 x 853, and the fit of camera, ground and both ways.
Frame of this picture: camera over the origin, x right, y into the picture, z up, metres."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np,json,math
from scipy.optimize import least_squares; from scipy.interpolate import PchipInterpolator
A=np.array; W,H,F35=1280,853,24.; DS=.05; OUT=os.path.dirname(os.path.abspath(__file__))+'/fork.json'
# ---- edges of the two ways: d = distance to the left of the middle
LEFT={.555:[(245,675),(279,623),(317,562),(347,520),(377,480),(400,457),(430,430),(458,420),(492,408),(528,397)],.385:[(293,675),(353,562),(377,510),(400,480),(420,457),(432,445)],
 -.385:[(497,660),(494,628),(493,565),(491,520),(491,480),(493,457),(505,437),(532,420)],-.555:[(541,658),(527,560),(522,553),(516,520),(513,497),(512,460),(520,440),(533,427)]}
RIGHT={.555:[(747,651),(766,613),(786,580),(799,558.6),(816,531),(829,514.5),(843,498),(857,489),(867,477),(879.7,461),(897,441),(912.5,426.6),(931,412.5),(945,400),(958,386),(966,370),(975,354)],
 .385:[(785.5,655),(801.7,618),(817,587),(830,556),(843,535),(856,513),(877,489),(892,467),(906,447),(922.7,431),(940.6,417),(956,401.6),(964,387.5),(970,370),(977,354.7)],
 -.385:[(990,674),(982.6,623),(978,580),(972,549),(971.4,530),(973,504),(975,487.5),(977,462.5),(980.5,437.5),(983.6,428),(993.8,416),(996,409),(997.7,387.5),(996,370),(998.4,356)],
 -.555:[(1040,680),(1023,613),(1012,580),(1005,554),(1000.5,527.6),(998,485),(997,465.6),(995,443.8),(997.7,429.7),(1006,413),(1006,400),(1004,386),(1001,372),(1002,354.7)]}
# ---- front pair: posts (left edge, right edge) at two heights of the picture; feet; beams
POST=dict(L1a=(((122,110),(133,672)),((156.5,118),(171,525))),L1b=(((548,125),(586,640)),((578,125),(609,510))),R1a=(((708,145),(684,623)),((737,143),(719,500))),R1b=(((1126.7,103),(1119,680)),((1164,100),(1162.5,530))))
DARK=dict(L1a=529,L1b=510,R1a=503.5,R1b=534.5)      # where the black foot begins, middle of the post
FOOT=dict(L1a=(150,673),L1b=(600,645),R1a=(702,625),R1b=(1141,690))
STONE=dict(a=dict(edge=((120.5,0),(114.5,740)),foot=[(115,747),(97,762),(60,778),(20,788)],ring=[(162,758),(150,778),(120,805),(80,833),(43,845)]),b=dict(edge=((1166,0),(1163.7,740)),foot=[(1163,743),(1180,757),(1215,771),(1250,777)],ring=[(1116,747),(1122,768),(1150,795),(1200,823),(1262,835)]))
class Cam:
    def __init__(s,h,pitch,roll,F,yaw=0.,cy=0.): s.p=A([0,0,h]); s.F=F; cp,sp,cyw,syw=np.cos(pitch),np.sin(pitch),np.cos(yaw),np.sin(yaw); f=A([syw*cp,cyw*cp,sp]); r=A([cyw,-syw,0.]); u=np.cross(r,f); cr,sr=np.cos(roll),np.sin(roll); s.f,s.r,s.u=f,r*cr+u*sr,u*cr-r*sr; s.cy=cy
    def see(s,P): v=np.asarray(P,float)-s.p; w=v@s.f; w_=np.where(w>.05,w,.05); return np.stack([W/2+s.F*(v@s.r)/w_,H/2+s.cy-s.F*(v@s.u)/w_],-1),w
    def ray(s,x,y): return s.f+s.r*((x-W/2)/s.F)-s.u*((y-H/2-s.cy)/s.F)
    def on(s,x,y,z):
        """point of the ray through a pixel on the ground; z = function of (x, y) or number"""
        d=s.ray(x,y); t=(0-s.p[2])/d[2]
        for _ in range(12): q=s.p+d*t; zz=z(q[0],q[1]) if callable(z) else z; t=(zz-s.p[2])/d[2]
        return s.p+d*t
class Way:
    """a way that starts at p with direction a (0 = into the picture, positive = to the left)"""
    def __init__(s,p,a,kap,slo,knots):
        s.S=np.arange(-1.2,knots[-1]+DS,DS); k=PchipInterpolator(knots,kap,extrapolate=False)(np.clip(s.S,knots[0],knots[-1])); g=PchipInterpolator(knots,slo)(np.clip(s.S,knots[0],knots[-1])); i0=int(round(1.2/DS)); h=np.cumsum(k)*DS; h=h-h[i0]+a; s.h=h; X=np.cumsum(np.sin(-h))*DS; Y=np.cumsum(np.cos(h))*DS; Z=np.cumsum(g)*DS; s.X=X-X[i0]+p[0]; s.Y=Y-Y[i0]+p[1]; s.Z=Z-Z[i0]+p[2]
    def at(s,q,d=0.,z=0.): q=np.asarray(q,float); f=lambda a:np.interp(q,s.S,a); h=f(s.h); return np.stack([f(s.X)-d*np.cos(h),f(s.Y)-d*np.sin(h),f(s.Z)+z],-1)
KL,KR=A([0,1.,2,3,4.5,6,8,10,13.]),A([0,1.5,3,4.5,6,8,10,12.5,15,18,22,27,33.])
nl,nr=len(KL),len(KR)
def parts(v):
    C=Cam(v[0],v[1],v[2],853.3*math.exp(v[3])); g=v[4:6]; zz=lambda x,y:g[0]*x+g[1]*(y-3.)+v[6]; i=7; L0=v[i:i+3]; R0=v[i+3:i+6]; i+=6; a=v[i:i+nl]; b=v[i+nl:i+2*nl]; i+=2*nl; c=v[i:i+nr]; d=v[i+nr:i+2*nr]; i+=2*nr
    L=Way((L0[0],L0[1],zz(*L0[:2])),L0[2],a,b,KL); R=Way((R0[0],R0[1],zz(*R0[:2])),R0[2],c,d,KR); return C,zz,L,R,v[i:]
def line_err(C,Y,d,pts,smax):
    q=np.r_[np.arange(-.6,5,.1),np.arange(5,smax,.25)]; P,dep=C.see(Y.at(q,d)); P=P[dep>.3]; P=P if len(P)>1 else A([[-900.,-900.],[-901.,-900.]]); a,b=P[:-1],P[1:]; X=A(pts,float)[:,None]; ab=b-a; t=np.clip(((X-a)*ab).sum(-1)/np.maximum((ab**2).sum(-1),1e-9),0,1); e=X-(a+t[...,None]*ab); return np.linalg.norm(e,axis=-1).min(1)
def res(v):
    C,zz,L,R,u=parts(v); out=[]
    for Y,O,sm in ((L,LEFT,KL[-1]),(R,RIGHT,KR[-1])):
        for d,p in O.items(): out.append(np.minimum(line_err(C,Y,d,p,sm),60)/2)
    # verticals: batter of the torii (both pairs), of the stone posts; each torii may lean sideways
    bt,bs,tL,tR,tS=u[:5]
    def up(x1,y1,x2,y2,lean):      # an edge from foot to top that leans sideways by `lean` (to the right)
        V=A([lean,0,1.]); dx=C.F*(V@C.r)-(x1-W/2)*(V@C.f); dy=-C.F*(V@C.u)-(y1-H/2-C.cy)*(V@C.f); return x1+dx/dy*(y2-y1)-x2
    for n,s,t in (('L1a',1,tL),('L1b',-1,tL),('R1a',1,tR),('R1b',-1,tR)):
        for (top,bot),k in zip(POST[n],(1,-1)): out.append([up(*bot,*top,s*bt+t-k*-.0035)/2])
    for n,s in (('a',1),('b',-1)): top,bot=STONE[n]['edge']; out.append([up(*bot,*top,s*(bs-.006)+tS)/2])
    out.append([(v[0]-1.24)*3,v[3]*50,v[2]*40,v[4]*15,v[5]*10,v[6]*100,(bt-.03)*40,(bs-.045)*40,tL*25,tR*25,tS*60,(v[8]-3.35)*1.5,(v[11]-3.35)*1.5,(v[9]-.15)*3,(v[12]+.16)*3])
    i=13; a,b=v[i:i+nl],v[i+nl:i+2*nl]; i+=2*nl; c,d=v[i:i+nr],v[i+nr:i+2*nr]; out+=[np.diff(a)*5,np.diff(b)*40,np.diff(c)*5,np.diff(d)*60,a*.5,c*.5,(b[:1]-v[5])*10,(d[:1]-v[5])*10]
    return np.concatenate([np.ravel(o) for o in out])
def solve():
    best=None
    for h in (1.2,1.35):
        v=np.r_[h,-.085,0,0, 0,.0,0., -1.0,3.35,.17, .95,3.35,-.16, np.zeros(nl),np.full(nl,.02),np.zeros(nr),np.r_[np.full(nr-5,.02),np.full(5,.05)], .03,.045,0,0,0]; r=least_squares(res,v,loss='soft_l1',max_nfev=120,x_scale='jac'); print(h,'cost',round(r.cost,2),r.nfev,flush=True); best=r if best is None or r.cost<best.cost else best
    return best.x
def report(v):
    C,zz,L,R,u=parts(v); print('height %.3f pitch %.2f roll %.2f F %.0f (%.1f mm) ground tilt x %.3f y %.3f level %.3f'%(v[0],*np.degrees(v[1:3]),C.F,C.F/W*36,v[4],v[5],v[6]),'\nbatter %.3f stone %.3f sideways L %.3f R %.3f S %.3f'%tuple(u[:5])); print('L start',v[7:10].round(3),'R start',v[10:13].round(3))
    for n,Y,O,sm in (('L',L,LEFT,KL[-1]),('R',R,RIGHT,KR[-1])):
        for d,p in O.items(): print(n,d,line_err(C,Y,d,p,sm).round(1).tolist())
    i=13; print('bend L',v[i:i+nl].round(3),'slope',v[i+nl:i+2*nl].round(3)); i+=2*nl; print('bend R',v[i:i+nr].round(3),'slope',v[i+nr:i+2*nr].round(3))
if __name__=='__main__':
    v=solve(); report(v); json.dump(dict(v=v.tolist()),open(OUT,'w'))
