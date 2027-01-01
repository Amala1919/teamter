"""Photograph 07 in the world: lays the measured fork (fork.json: camera, both ways) on the surveyed line of the right tunnel, which it meets within centimetres, and makes the new beginnings of LEFT and RIGHT -> site/fork.json; with `write` also into site/bends.json.
Both lines stay as they are from a kept point on: LEFT from (215.6,-32.0), RIGHT from (212.8,-43.7)."""
import sys,os,json,math; H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/../site',H_+'/..']
import numpy as np; import p07; from fi import Line,OUT; from scipy.optimize import least_squares
# checked with the row that shows between the two mouths: its posts are 113, 90, 64 px high = 13.3, 16.7, 23 m away, the line below meets them within 5 px
F=H_+'/../site/fork.json'; B=H_+'/../site/bends.json'; KEEP=dict(LEFT=(215.6,-32.0),RIGHT=(212.8,-43.7)); OLD=dict(RIGHT=[(196.0,-18.5),(198.5,-22.0),(201.1,-26.2),(206.6,-34.8),(212.8,-43.7),(218.1,-52.5),(222.2,-59.7),(226.8,-67.2)])      # the survey before
V=np.array(json.load(open(H_+'/fork.json'))['v']); CAM,zz,L,R,_=p07.parts(V)
def to_world(P,v): x,y,a=v[:3]; c,s=math.cos(a),math.sin(a); P=np.asarray(P,float); return np.stack([x+c*P[...,0]-s*P[...,1],y+s*P[...,0]+c*P[...,1]],-1)
def to_frame(Q,v): x,y,a=v[:3]; c,s=math.cos(a),math.sin(a); d=np.asarray(Q,float)[...,:2]-(x,y); return np.stack([c*d[...,0]+s*d[...,1],-s*d[...,0]+c*d[...,1]],-1)
def pose():
    old=Line(OLD['RIGHT'],.1); s=np.arange(2.,27,.5); p=R.at(np.arange(0,32,.05))[:,:2]
    def res(v): q=to_frame(old.at(s)[0],v); return np.linalg.norm(q[:,None]-p[None],axis=2).min(1)
    b=min((least_squares(res,[193.5+d,-15.5,math.radians(a)],loss='soft_l1',f_scale=.1) for d in(-1,1) for a in (-120,-128)),key=lambda r:r.cost); print('camera in the world',b.x[:2].round(3),'turn %.2f'%math.degrees(b.x[2]),'right way misses the survey by mean %.3f max %.3f m'%(b.fun.mean(),b.fun.max())); return b.x
def lines(v):
    J=json.load(open(B)); N={}
    for n,Y,S in (('LEFT',L,np.r_[np.arange(0,13.1,1.)]),('RIGHT',R,np.r_[np.arange(0,24.1,1.5)])):
        new=to_world(Y.at(S)[:,:2],v); P=J[n]; i=next(i for i,p in enumerate(P) if math.hypot(p[0]-KEEP[n][0],p[1]-KEEP[n][1])<.01); pts=[[round(float(a),3),round(float(b),3)] for a,b in new]+P[i:]; l0,l1=Line(P,.1),Line(pts,.1); h=np.unwrap(np.arctan2(l1.dir[:,1],l1.dir[:,0])); k=np.gradient(h,l1.t); s=np.arange(0,l1.sd([KEEP[n]])[0][0]+6,1.)
        far=l0.t>l0.sd([KEEP[n]])[0][0]+1; q=l0.p[far][::10]; d=np.linalg.norm(q[:,None]-l1.p[None],axis=2).min(1).max(); print(n,'length %.3f -> %.3f, shift of s above the kept point %+.3f m'%(l0.len,l1.len,l1.len-l0.len),'| line above it moved by at most %.3f m'%d); print('   bend (1/m) each metre',np.interp(s,l1.t,k).round(2).tolist()); N[n]=dict(pts=pts,shift=l1.len-l0.len)
    return N
if __name__=='__main__':
    v=pose(); N=lines(v); print('fork: starts LEFT',N['LEFT']['pts'][0],'RIGHT',N['RIGHT']['pts'][0])
    if 'write' in sys.argv:
        J=json.load(open(B)); [J.__setitem__(n,N[n]['pts']) for n in N]; json.dump(J,open(B,'w'),indent=0)
        # level of the frame: the right way again against the survey (heights before this change are kept in fork.json once found)
        up=lambda s,z:np.where(s<20,z,np.interp(s,[20,24,28,32,36,40,42],[1.005,1.19,1.46,1.78,2.10,2.42,2.57]))      # right way beyond 20 m: width of the paving gives the distance, its row in the picture the height (41 m away it is 23 px wide at row 350)
        import plan; q=np.arange(3.,26,1.); Zs=plan.ground(Line(OLD['RIGHT'],.1).at(q)[0]); z0=float(np.mean(Zs-np.interp(q,R.S,R.Z))) if not os.path.exists(F) else json.load(open(F))['z0']; t=np.arange(0,42.1,.25); paved=[(-0.9,0.9),(-1.04,1.48),(-1.2,2.04),(-1.37,2.6),(-2.6,2.47),(-2.6,3.12),(-1.72,3.3),(-0.35,3.6),(-0.35,3.45),(0.25,3.3),(1.6,2.95),(2.6,2.95),(2.6,2.38),(1.34,2.6),(1.22,2.07),(1.09,1.5),(0.95,0.9)]
        json.dump(dict(pose=[float(x) for x in v],z0=round(z0,4),tilt=[round(float(x),5) for x in V[4:7]],shift={n:round(N[n]['shift'],4) for n in N},paved=paved,**{n+'_s':t[t<=e].round(2).tolist() for n,e in (('LEFT',13.),('RIGHT',42.))},**{n+'_z':(up(t[t<=e],np.interp(t[t<=e],Y.S,Y.Z)) if n=='RIGHT' else np.interp(t[t<=e],Y.S,Y.Z)).round(4).tolist() for n,Y,e in (('LEFT',L,13.),('RIGHT',R,42.))}),open(F,'w')); print('written, level of the frame %.3f'%z0)
