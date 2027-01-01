"""The two sharp bends at the top of the tunnels, measured from photographs, set into the surveyed straight parts -> site/bends.json (points of RIGHT and LEFT from below to above, places of the cameras)"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fit import *; import p10,p36,p32
from scipy.optimize import brentq,fsolve
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def embed(C,Y,up,low,top,keep):
    """up=(point,point) of the upper straight in walking-down direction, low likewise; top = upper end; keep = points of the line below"""
    u0,u1,l0,l1=[A(p,float) for p in (*up,*low)]; dU=(u1-u0)/np.linalg.norm(u1-u0); dL=(l1-l0)/np.linalg.norm(l1-l0); T=np.arctan2(dU[0]*dL[1]-dU[1]*dL[0],dU@dL); s=np.arange(0,Y.S[-1],.05); h=np.interp(s,Y.S,Y.h); h=h-h[0]; h=np.maximum(h,T) if T<0 else np.minimum(h,T); print('turn wanted %.1f, seen in the photo %.1f'%(np.degrees(T),np.degrees(h.min() if T<0 else h.max())))
    k=np.argmax(np.abs(h)>=abs(T)*.995) or len(h)-1; h=h*T/h[k]; h[k:]=T; a=np.arctan2(dU[1],dU[0]); W=np.cumsum(np.c_[np.cos(a+h),np.sin(a+h)],0)*.05; W-=W[0]; nL=A([-dL[1],dL[0]]); e=W[min(k+20,len(W)-1)]
    t=-((u0+e-l0)@nL)/(dU@nL); P0=u0+dU*t; end=P0+W[:k+1]; q=(l1-end[-1])@dL; print('camera stands at',P0.round(2),'%.1f m below the upper end; bend ends at'%((P0-A(top))@dU),end[-1].round(2),'%.1f m above the next kept point'%((A(keep[-1])-end[-1])@dL))
    pts=[A(top,float)]+[A(top)+dU*x for x in np.arange(2.,(P0-A(top))@dU-.5,2.)]+[p for p in end[::5] if np.hypot(*(p-end[-1]))>.1]+[end[-1]]; low_=[p for p in keep if (A(p)-end[-1])@dL>1.5]; return [list(map(float,np.round(p,3))) for p in low_]+[list(map(float,np.round(p,3))) for p in pts[::-1]],P0,a
def embed2(Y32,Y36,top,via,low,keep):
    """the left row: from its upper end as photograph 32 shows it (gentle turn), then the sharp bend of photograph 36; passes the surveyed point `via` and runs out into the lower straight"""
    top,via,l0,l1=[A(p,float) for p in (top,via,*low)]; dL=(l1-l0)/np.linalg.norm(l1-l0); nL=A([-dL[1],dL[0]]); aL=np.arctan2(dL[1],dL[0]); st=.05; s32=np.arange(0,12.5,st); h32=np.interp(s32,Y32.S,Y32.h)-np.interp(0,Y32.S,Y32.h); q=np.arange(5.5,Y36.S[-1],st); b=np.interp(q,Y36.S,Y36.h); b=b-b[0]
    def path(th,sb):
        s=np.arange(0,sb+8,st); h=th+np.interp(s,s32,h32); T=aL-h[int(sb/st)]; T=(T+np.pi)%(2*np.pi)-np.pi; c=np.interp(s-sb,q-q[0],b); k=T/b.min() if abs(b.min())<abs(T) else 1.; c=np.maximum(c*max(k,1),T); h=h+c; P=top+np.r_[[[0,0]],np.cumsum(np.c_[np.cos(h),np.sin(h)],0)*st]; return s,h,P
    def err(v): s,h,P=path(v[0],np.clip(v[1],10,17)); return [np.min(np.hypot(*(P-via).T))*np.sign(np.cross(np.r_[np.cos(v[0]),np.sin(v[0]),0],np.r_[via-top,0])[2]),(P[-1]-l0)@nL]
    best=min(((abs(e[0])*.5+abs(e[1]),th,sb) for th in np.radians(np.arange(168,186,.5)) for sb in np.arange(10,17,.25) for e in [err((th,sb))])); _,th,sb=best; s,h,P=path(th,sb); print('left row: first direction %.1f, bend begins %.2f m below the upper end, misses: via %.2f lower line %.2f'%(np.degrees(th),sb,*err((th,sb)))); n=int((sb+5.5)/st); up=[p for p in P[:n:8]]; low_=[p for p in keep if (A(p)-up[-1])@dL>1.5]; return [list(map(float,np.round(p,3))) for p in low_]+[list(map(float,np.round(p,3))) for p in up[::-1]]
if __name__=='__main__':
    out=json.load(open(HERE+'/site/bends.json')) if os.path.exists(HERE+'/site/bends.json') else {}
    upto=lambda n,p:[tuple(q) for q in out[n]][:[tuple(q) for q in out[n]].index(p)+1]; R0,L0=upto('RIGHT',(226.8,-67.2)),upto('LEFT',(227.4,-59.0))      # the lower parts stay as they are: the fork from photograph 07 (p07_world.py), above it the survey
    if 'right' in sys.argv:
        q=p10; C,Y=solve(q.OBS,q.SIZE,q.F35,q.KN,q.G,verbose=0,**q.KW); out['RIGHT'],_,_=embed(C,Y,((248.8,-72.7),(240.3,-73.0)),((226.8,-67.2),(222.2,-59.7)),(248.8,-72.7),R0)
    if 'left' in sys.argv: Y3,Y6=[solve(q.OBS,q.SIZE,q.F35,q.KN,q.G,verbose=0,**q.KW)[1] for q in (p32,p36)]; out['LEFT']=embed2(Y3,Y6,(248.9,-68.7),(241.1,-68.3),((227.4,-59.0),(224.4,-52.4)),L0)
    json.dump(out,open(HERE+'/site/bends.json','w'),indent=0)
