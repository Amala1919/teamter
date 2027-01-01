"""Cameras of photographs 31, 04 and 03 in the finished ground (after site/ground.py) -> match/own_cams.json"""
from place import *; import q31,q03,q04,q15
J={}
def resid(q,C,v,line,s):
    for d,z,pts,w in q.OBS:
        d0,z0=(d+(v[8] if d>0 else -v[9]),z+(v[10] if z<1 else v[11])) if z else (d,z); S=s-np.arange(.2,24,.05); S=S[S>0]; P,dep=C.see(along(line,S,-d0,z0)); P=P[dep>.15]; a,b=P[:-1],P[1:]; X=np.asarray(pts,float)[:,None]; ab=b-a; t=np.clip(((X-a)*ab).sum(-1)/np.maximum((ab**2).sum(-1),1e-9),0,1); print('  ',d,z,np.linalg.norm(X-(a+t[...,None]*ab),axis=-1).min(1).round().astype(int).tolist())
C,v=stand('04',q04,LEFT,21.7,starts=(-.5,.5)); J['qt_04']=dict(record(C,q04.SIZE),v=v.round(5).tolist(),line='LEFT')
C,v=stand('15',q15,LEFT,13.,starts=(0.,)); J['qt_15']=dict(record(C,q15.SIZE),v=v.round(5).tolist(),line='LEFT')
C,v=stand('03',q03,LEFT,LEFT.len-2.2,starts=(-1.,0.,1.)); J['qt_03']=dict(record(C,q03.SIZE),v=v.round(5).tolist(),line='LEFT')
C,v=stand('31',q31,RIGHT,69.6,starts=(0.,1.)); v[0]-=.13; p,d=RIGHT.at(v[0],-v[1]); a=math.atan2(-d[0,1],-d[0,0]); C=C3((*p[0],float(ground(RIGHT.at(v[0])[0])[0])+v[2]),a+v[3],v[4],v[5],C.F,C.c); resid(q31,C,v,RIGHT,v[0]); J['qt_31']=dict(record(C,q31.SIZE),v=v.round(5).tolist(),line='RIGHT')
json.dump(J,open(H+'/own_cams.json','w'),indent=0)
