"""Stands the camera of every photograph in the finished ground: keeps the course of the way fixed and solves only place, direction and lens -> match/cams.json; then reads the posts next to the camera from the photograph -> match/posts.json"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../site']; import importlib; from plan import *; from scipy.optimize import least_squares; import fit
class C3:
    def __init__(s,p,yaw,pitch,roll,F,c): s.p,s.F,s.c=np.asarray(p,float),F,c; cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch); f=A(cy*cp,sy*cp,sp); r=A(sy,-cy,0.); u=np.cross(r,f); cr,sr=np.cos(roll),np.sin(roll); s.f,s.r,s.u=f,r*cr+u*sr,u*cr-r*sr
    def see(s,P): v=np.asarray(P,float)-s.p; w=v@s.f; return np.stack([s.c[0]+s.F*(v@s.r)/w,s.c[1]-s.F*(v@s.u)/w],-1),w
def along(line,s,d,z): p,_=line.at(s,d); return np.c_[p,ground(line.at(s)[0])+z]
def stand(name,q,line,s0,down=True,starts=(-1.,0.,1.)):
    """s0 = first guess of the place along the line"""
    J=json.load(open(H+'/../site/bends.json')); W,Hh=q.SIZE; F0=q.F35/36*W; sg=-1 if down else 1; n=len(q.OBS); reach=q.KN[-1]
    def cam(v): p,d=line.at(v[0],sg*v[1]); a=math.atan2(sg*d[0,1],sg*d[0,0]); return C3((*p[0],float(ground(line.at(v[0])[0])[0])+v[2]),a+v[3],v[4],v[5],F0*math.exp(v[6]),(W/2,Hh/2+100*v[7]))
    U=lambda d,z,v:(d+(v[8] if d>0 else -v[9]),z+(v[10] if z<1 else v[11])) if z else (d,z)
    def dist(C,v,d,z,pts):
        d,z=U(d,z,v); s=v[0]+sg*np.arange(.2,reach+2,.05); s=s[(s>0)&(s<line.len)]; P,w=C.see(along(line,s,sg*d,z)); P=P[w>.15]; P=P if len(P)>1 else np.array([[-900.,-900],[-901,-900]]); a,b=P[:-1],P[1:]; X=np.asarray(pts,float)[:,None]; ab=b-a; t=np.clip(((X-a)*ab).sum(-1)/np.maximum((ab**2).sum(-1),1e-9),0,1); return np.linalg.norm(X-(a+t[...,None]*ab),axis=-1).min(1)
    def res(v):
        C=cam(v); R=[w*np.minimum(dist(C,v,d,z,p),150)/3 for d,z,p,w in q.OBS]; _,dd=line.at(v[0]+sg*1.5); f=sg*dd[0]; left=A(-f[1],f[0])
        for side,(x1,y1),(x2,y2) in q.POSTS: V=A(*(-left*side*.018),1.); dx=C.F*(V@C.r)-(x1-C.c[0])*(V@C.f); dy=-C.F*(V@C.u)-(y1-C.c[1])*(V@C.f); R.append([2.*(x1+dx/dy*(y2-y1)-x2)/3])
        sh=q.KW.get('shift'); R.append([v[1]*q.KW.get('side',0.),(v[0]-s0)*.3,v[5]*30,v[6]/max(q.KW.get('F_free',0) or .025,.01),v[7]*(3. if sh else 1e4),v[8]*30,v[9]*30,v[10]*40,v[11]*30]); return np.concatenate(R)
    best=None
    for ds in starts:
        r=least_squares(res,np.r_[s0+ds,0,1.25,0,-.02,0,0,0,0,0,0,0],loss='soft_l1',x_scale=np.r_[.3,.1,.1,.1,.1,.05,.1,.5,.05,.05,.05,.05],max_nfev=300)
        if best is None or r.cost<best.cost: best=r
    v=best.x; C=cam(v); print(name,'cost %.1f s %.2f side %.2f height %.2f yaw %.1f pitch %.1f roll %.1f lens %.1f shift %.0f | posts left %+.3f right %+.3f feet %+.3f beams %+.3f'%(best.cost,*v[:3],*np.degrees(v[3:6]),C.F/W*36,100*v[7],*v[8:12]))
    for d,z,p,w in q.OBS: print('  ',d,z,np.round(dist(C,v,d,z,p)).astype(int).tolist())
    return C,v
def record(C,size): q=C.p+C.f*5; return dict(p=C.p.round(4).tolist(),look=q.round(4).tolist(),mm=round(C.F/size[0]*36,3),roll=round(math.degrees(math.atan2(C.r[2],C.u[2]))*1.,4),cy=round(C.c[1]-size[1]/2,2),size=list(size))
if __name__=='__main__':
    import p10,p36,p32; J=json.load(open(H+'/../site/bends.json')); out={}
    for n,q,line,s0 in (('q_bend',p10,RIGHT,RIGHT.len-14.5),('q_night',p36,LEFT,71.03),('q_long',p32,LEFT,79.63)):
        if len(sys.argv)>1 and n not in sys.argv[1:]: continue
        C,v=stand(n,q,line,s0); out[n]=dict(record(C,q.SIZE),v=v.round(5).tolist(),line='RIGHT' if line is RIGHT else 'LEFT')
    f=H+'/cams.json'; o=json.load(open(f)) if os.path.exists(f) else {}; o.update(out); json.dump(o,open(f,'w'),indent=0)
