"""The bend of photograph 33 in the left row. The course measured in the photograph (match/night33.json) is only turned and shifted; its free ends run out into the surveyed line at s 16 and s 44. The new piece has the same s as the old one, so every distance measured for other photographs stays valid, and outside 16 to 44 nothing changes at all.
python3 match/night_course.py   -> site/bends.json: COURSE33 (the piece, and the place of the measured course). site/plan.py lays it into LEFT and keeps the surveyed line as LEFT0, for the generators that draw random numbers along it. Afterwards: site/ground.py, stone/paths.py, torii/tunnels.py, nature/strips.py place, props/place.py, site/extra.py"""
import sys,os,json,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..',H+'/../site']
import numpy as np; from scipy.interpolate import PchipInterpolator; from scipy.optimize import least_squares
SC=35.6; QA,QB=1.2,17.45; S0,S1=16.,44.      # place of the camera on the line; measured part (metres before the camera); the part of LEFT that may change
def measured():
    from fit import Way; from night_rows import KN,N; v=np.array(json.load(open(H+'/night33.json'))['v']); return Way(v[6:6+N],v[6+N:6+2*N],KN)
def solve(old,sc=SC):
    Y=measured(); hl=np.unwrap(np.arctan2(old.dir[:,1],old.dir[:,0])); q=np.arange(QA,QB+.01,.1); hq=np.interp(q+.025,Y.S,Y.h); n=int(round((S1-S0)/.05)); S=np.linspace(S0,S1,n+1); ds=S[1]-S[0]; p0,p1=old.at(S0)[0][0],old.at(S1)[0][0]; D0,D1=np.interp([S0,S1],old.t,hl); a,b=sc-QB,sc-QA; base=D0-hq[-1]      # the measured part is first laid with its lower end along the old line
    kl,kh=np.linspace(0,1,4),np.linspace(0,1,7)
    def head(v):
        h=np.interp(sc-S,q,hq)+base+v[0]; ha,hb=hq[-1]+base+v[0],hq[0]+base+v[0]; lo,hi=S<a,S>b; h[lo]=PchipInterpolator(kl,np.r_[D0,v[1:3],ha])((S[lo]-S0)/(a-S0)); t=(S[hi]-b)/(S1-b); h[hi]=PchipInterpolator(kh,np.r_[hb,v[3:8],D1])(t); return h
    def path(v): h=head(v); m=(h[1:]+h[:-1])/2; return p0+np.r_[[[0,0]],np.cumsum(np.c_[np.cos(m),np.sin(m)],0)*ds],h
    free=(S<a)|(S>b)
    def res(v): p,h=path(v); k=np.gradient(h,ds); return np.r_[(p[-1]-p1)*3000,np.diff(k)[free[1:]]*6,k[free]*.25]
    v0=np.r_[0,np.linspace(D0,hq[-1]+base,4)[1:3],np.linspace(hq[0]+base,D1,7)[1:6]]; r=least_squares(res,v0,max_nfev=400,xtol=1e-13,ftol=1e-13,gtol=1e-13); p,h=path(r.x); return S,p,h,r.x,base
def main():
    from plan import LEFT0 as old; f=H+'/../site/bends.json'; J=json.load(open(f)); S,p,h,v,base=solve(old); d=np.hypot(*(p-old.at(S)[0]).T); print('measured part turned by %.2f degrees against the old line at its lower end, away from the surveyed line: most %.3f m at s %.1f, mean %.3f; end misses %.2f mm'%(np.degrees(v[0]),d.max(),S[d.argmax()],d.mean(),d[-1]*1000))
    k=np.gradient(h,S); lo_,hi_=S<SC-QB,S>SC-QA; print('bends 1/m: lower free end %.3f, upper %.3f, measured part %.3f'%(np.abs(k[lo_]).max(),np.abs(k[hi_]).max(),np.abs(k[~lo_&~hi_]).max()))
    Y=measured(); pw=np.array([np.interp(SC-6.,S,p[:,j]) for j in (0,1)]); a=base+v[0]-1.5*math.pi; ca,sa=math.cos(a),math.sin(a); yl=Y.at(np.array([6.]),0.)[0]; o=pw-np.array([ca*yl[0]-sa*yl[1],sa*yl[0]+ca*yl[1]])      # turns and shifts the frame of the photograph into the world
    q=np.linspace(QA,QB,60); w=Y.at(q,0.); W=np.c_[ca*w[:,0]-sa*w[:,1],sa*w[:,0]+ca*w[:,1]]+o; e=np.hypot(*(W-np.stack([np.interp(SC-q,S,p[:,j]) for j in (0,1)],-1)).T); print('measured course against the new line: most %.1f mm'%(e.max()*1000))
    J['COURSE33']=dict(sc=SC,a=a,o=[float(x) for x in o],span=[S0,S1],points=p[::2].round(5).tolist()); json.dump(J,open(f+'.t','w'),indent=0); os.replace(f+'.t',f)
if __name__=='__main__': main()
