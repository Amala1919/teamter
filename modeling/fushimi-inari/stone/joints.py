"""Paving of both tunnels with the joints where the own photographs show them; cross joints hair thin, long joints wide and full of sand -> geo/stone/left, right. Called by paths.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/match'); from own import *; sys.path.insert(0,HERE+'/stone'); from slabs import *; import slabs as SL
JO=dict(qt_31=dict(c=[(620,824),(620,764),(640,718),(640,688),(645,651)],l=[(460,805),(527,704)],r=[(785,841),(789,737)]),
 qt_03=dict(c=[(850,1874),(850,1725),(850,1607),(850,1507),(850,1431),(850,1367),(850,1309),(850,1260),(850,1216),(850,1179),(850,1149),(850,1101)],l=[(545,1654),(570,1462),(620,1322),(660,1229),(700,1158)],r=[(1200,1469),(1140,1326),(1080,1232)]))
def s_at(C,line,x,y,d,s1): S=s1-np.arange(.5,24,.01); S=S[S>0]; P_,w=C.see(along(line,S,-d,0.)); e=np.hypot(P_[:,0]-x,(P_[:,1]-y)*3); i=int(np.argmin(np.where(w>.2,e,1e9))); return float(S[i])
def cuts(line,key,rows,seed,d,s0=.10):
    """joints along the line: the measured ones, in between and beyond a free rhythm"""
    R=np.random.default_rng(seed); K=[]
    for n,q in JO.items():
        if n.endswith('_'): continue
        C,l,v=cam(n)
        if l is not line: continue
        K+=[s_at(C,l,x,y,d,v[0]) for x,y in q.get(key,[])]
    K=sorted([k for k in K if s0+.2<k<line.len]); out=[s0]; E=K+[line.len+.25]
    for e in E:
        while e-out[-1]>rows[1]*1.25: out.append(min(out[-1]+R.uniform(*rows),e-rows[0]*.8))
        if e-out[-1]>.08: out.append(e)
    return np.array(out)
def lay(m,line,s,d0,d1,seed,**k): Q_=np.array([[line.at(a,d0)[0][0],line.at(a,d1)[0][0],line.at(b,d1)[0][0],line.at(b,d0)[0][0]] for a,b in zip(s[:-1],s[1:])]); f=Q_[:,1]-Q_[:,0]; g=Q_[:,3]-Q_[:,0]; Q_=np.where((f[:,0]*g[:,1]-f[:,1]*g[:,0]>0)[:,None,None],Q_,Q_[:,::-1]); z=ground(Q_.reshape(-1,2)).reshape(-1,4); slabs(m,Q_,z,seed=seed,**k)
def tunnel(name,line,seed,s0=.10):
    m=Mesh(); k=dict(joint=.0050,round_=.0036,bump=.0012,step=.0016,tilt=.0018,corner=0.,tint=(.68,1.20),hue=.010,inner=5)
    lay(m,line,cuts(line,'c',(.26,.46),seed,0.,s0),-.3815,.3815,seed,**k); lay(m,line,cuts(line,'r',(.60,.92),seed+1,-.47,s0),.3895,.555,seed+1,**k); lay(m,line,cuts(line,'l',(.60,.92),seed+2,.47,s0),-.555,-.3895,seed+2,**k)
    for key,rows,se,d0,d1 in (('c',(.26,.46),seed,-.3815,.3815),('r',(.60,.92),seed+1,.3895,.555),('l',(.60,.92),seed+2,-.555,-.3895)):      # old dirt in the cross joints, wider where an edge has broken away
        R_=np.random.default_rng(se+40)
        for c in cuts(line,key,rows,se,dict(c=0.,r=-.47,l=.47)[key],s0)[1:-1]:
            d=np.linspace(d0,d1,max(int((d1-d0)/.012),4)); w=.0062+.0030*np.abs(R_.normal(0,1,len(d)))*(R_.random(len(d))<.4); P_=np.stack([np.c_[line.at(np.full(len(d),c)+e*w,d)[0],ground(line.at(np.full(len(d),c),d)[0])-.0042] for e in (-1,1)],1); P_=P_ if np.cross(P_[0,1]-P_[0,0],P_[1,0]-P_[0,0])[2]>0 else P_[:,::-1]; skin(m,P_,'soil',tint=(.36,.38,.42),size=(.5,0))
    for sd in (-1,1): # sand in the long joints: here full to the brim and spilling over, there washed out
        from scipy.ndimage import gaussian_filter1d as gf; S=np.arange(s0,line.len,.02); R_=np.random.default_rng(seed+5+sd); n=lambda w:(lambda q:q/q.std())(gf(R_.normal(0,1,len(S)),w/.02)); fill=.6*n(.30)+.5*n(.06)+.35*n(.02); w0,w1=[.0062+.0016*np.clip(.6*n(.25)+.5*n(.05),-1.4,2.6)*(fill>-.8) for _ in (0,1)]; z=-.0050+.0030*np.clip(fill,-1.6,1.2); mid=ground(line.at(S,sd*.3855)[0]); P_=np.stack([np.c_[line.at(S,sd*.3855+e)[0],mid+z-.0012*abs(k)] for k,e in ((-1,-w0),(0,0*S),(1,w1))],1); P_=P_ if np.cross(P_[0,1]-P_[0,0],P_[1,0]-P_[0,0])[2]>0 else P_[:,::-1]; t_=(1.15 if name=='left' else .70)*np.clip(.80+.16*n(.4)+.10*n(.05),.45,1.3); skin(m,P_,'soil',tint=np.repeat(np.c_[t_*1.02,t_*1.02,t_*.98],3,0),size=(.5,0))
    if name=='left': import night_stretch; night_stretch.paving(m,lambda k:cuts(line,*dict(c=('c',(.26,.46),seed,0.),r=('r',(.60,.92),seed+1,-.47),l=('l',(.60,.92),seed+2,.47))[k],s0))      # the stretch of photograph 33: geo/stone/left33
    sys.path.insert(0,HERE+'/halls'); import wood; wood.heal(m); check(m,name); save('stone/'+name,m)
def worn(name,line,s0=2.,seed=61,warm=(1.,1.,1.),run=None,half=.555):
    """what feet and rain do to a paving: the middle rubbed paler, damp brown patches that do not care for the joints, dirt along the edges; only the tint of the points changes. run = (from s, to s, colour factor at the far end): one stone runs over into the next, so that no line crosses the way where two pavings meet. Call it once, right after the stones have been laid"""
    m=Mesh.load(GEO+'/stone/%s.npz'%name); B=m.b['solid']; R=np.random.default_rng(seed); W=[(R.uniform(0,6.28),np.exp(R.uniform(np.log(.10),np.log(1.1))),R.uniform(0,6.28)) for _ in range(70)]
    for j,p in enumerate(B['pos']):
        xy=np.asarray(p,float)[:,:2]; s,d=line.sd(xy); n=sum(l**.55*np.sin((xy[:,0]*np.cos(a)+xy[:,1]*np.sin(a))*6.28/l+f) for a,l,f in W); n=n/3.1; on=np.clip((s-s0)/3.,0,1); st=np.clip((n-.55)/.75,0,1); k_=half/.555; mid=np.exp(-(d/(.24*k_))**2)*.10; ed=np.clip((np.abs(d)-half+.155)/.15,0,1)*.16
        T=np.ones((len(xy),3))*(1+mid-ed+.05*np.clip(-n,-1,1.5))[:,None]; T*=(1-st[:,None]*np.array([.24,.30,.40]))*np.array(warm); G=1. if not run else np.exp(np.clip((s-run[0])/(run[1]-run[0]),0,1)[:,None]**1.3*np.log(np.array(run[2]))); B['tint'][j]=(B['tint'][j]*(1+(T-1)*on[:,None])*G).astype('f4')
    save('stone/'+name,m)
JOIN=((.72,.69,.68),(1.27,1.35,1.39))      # colour of the upper and of the lower paving at the place where they meet, as factors
def main():
    import importlib.util as iu; q_=iu.spec_from_file_location('sitefork',HERE+'/site/fork.py'); SF=iu.module_from_spec(q_); q_.loader.exec_module(SF); tunnel('right',RIGHT,20,SF.OWN['RIGHT']+.004); tunnel('left',LEFT,30,SF.OWN['LEFT']+.004); worn('right',RIGHT,SF.OWN['RIGHT'],62,run=(SF.OWN['RIGHT']+5.,SF.OWN['RIGHT'],JOIN[0])); worn('left',LEFT,SF.OWN['LEFT'],63,run=(SF.OWN['LEFT']+2.5,SF.OWN['LEFT'],JOIN[0])); sys.path.insert(0,HERE+'/match'); import night_stretch; night_stretch.meet()      # the paving of photograph 33 takes the colour of its neighbours at both ends
if __name__=='__main__': main()
