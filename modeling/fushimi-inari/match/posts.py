"""Where the torii near the three cameras stand, read from the photographs (edges of the posts in pixels) -> match/posts.json: per row a list of [s, turn in degrees, radius]"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../site']; from place import *
from scipy.optimize import brentq,minimize
CAMS=json.load(open(H+'/cams.json'))
def cam(n): q=CAMS[n]; v=q['v']; line=dict(RIGHT=RIGHT,LEFT=LEFT)[q['line']]; W,Hh=q['size']; p,d=line.at(v[0],-v[1]); a=math.atan2(-d[0,1],-d[0,0]); return C3((*p[0],float(ground(line.at(v[0])[0])[0])+v[2]),a+v[3],v[4],v[5],q['mm']/36*W,(W/2,Hh/2+100*v[7])),line,v
def px(C,line,s,d,z): return C.see(along(line,np.atleast_1d(s),d,z))[0][:,0]
def find(C,line,x,d,z,s1,reach,step=.02,near=.3):
    """s below the camera where a point at side d (left of the one who walks down) and height z stands at pixel x; the nearest one"""
    s=s1-np.arange(near,reach,step); f=px(C,line,s,-d,z)-x; i=np.flatnonzero(f[:-1]*f[1:]<=0); i=[k for k in i if abs(f[k]-f[k+1])<80]; return None if not i else float(np.interp(0,sorted([f[i[0]],f[i[0]+1]]),[s[i[0]],s[i[0]+1]] if f[i[0]]<f[i[0]+1] else [s[i[0]+1],s[i[0]]]))
out={}
RI=.0755*math.sin(.78); RF=.0755*math.cos(.78)      # the lettering sits 45 degrees round the post, towards the walkers
def pairs(name,n,left,right,row,thick=()):
    """torii from the middle of the lettering on both sides, one after the other from the camera on; None = not seen"""
    C,line,v=cam(n); dr=-(.775+v[9]); dl=.775+v[8]; T=[]; W=dl-dr+.15; D=[]
    for i,(xl,xr) in enumerate(zip(left,right)):
        a=None if xr is None else find(C,line,xr,dr-.075+RI,1.25,v[0],16.,near=.3); b=None if xl is None else find(C,line,xl,dl+.075-RI,1.25,v[0],16.,near=.3)
        if a is None and b is None: continue
        t=0. if a is None or b is None else math.degrees(math.atan2(b-a,W)); D.append(t); s=(a+b)/2 if a and b else (a or b); T.append([round(s-RF,3),round(t,2),.093 if i in thick else .0755,a is None or b is None])
    for i in range(1,len(T)): T[i][0]=min(T[i][0],round(T[i-1][0]-.155,3))      # two that seem to touch are kept just apart
    m=float(np.median([t[1] for t in T if not t[3]] or [0.])); T=[[t[0],m if t[3] else float(np.clip(t[1],m-4,m+4)),t[2]] for t in T]; print(name,'inner faces %.3f'%(dl-dr),[(round(v[0]-t[0],2),round(t[1],1)) for t in T]); out[name]=dict(line=row,T=T,mid=(dl+dr)/2)
# ---- photograph 10
pairs('bend','q_bend',[27,155,193,253,293,319,345,368,383,400,425,440,455],[1352,1230,1120,1027,977,937,907,885,862,845,832,820,809],'RIGHT',(1,2,3))
# ---- photograph 36: middle of the posts of the outer wall at the edge of the black feet
C,line,v=cam('q_night'); zf=.575+v[10]; do=.775+v[8]+.075; X=[518,545,563,580,602,616,641,669,707,734,775,873,906,934,961,988]; T=[]
for x in X:
    s=find(C,line,x,do,zf,v[0],14.,near=1.5)
    if s is not None: T.append([round(s,3),0.,.0755])
print('night: outer axis %.3f'%do,[round(v[0]-t[0],2) for t in T]); out['night']=dict(line='LEFT',T=T,mid=(v[8]-v[9])/2)
# ---- photograph 32
pairs('long','q_long',[35,113,180,245,305,328,372,400,430,455,482,500,523,542,565,580,595,608,618,628],[1235,1165,1110,1083,1047,1035,1008,992,982,970,960]+[None]*9,'LEFT')
# ---- lanterns: place on the way where a point of known height stands at a pixel
def on(C,line,x,y,z,s1,reach):
    S,D=np.meshgrid(s1-np.arange(.6,reach,.02),np.arange(-1.,1.01,.02),indexing='ij'); P,w=C.see(along(line,S.ravel(),-D.ravel(),z)); e=np.hypot(P[:,0]-x,P[:,1]-y)+1e6*(w<.3); i=e.argmin(); return float(S.ravel()[i]),float(D.ravel()[i]),float(e[i])
C,line,v=cam('q_bend'); a=on(C,line,370,80,1.85+v[11],v[0],4.); C,line,v=cam('q_night'); b=on(C,line,868,172,1.66,v[0],10.); print('lanterns: 10 at s %.2f d %.2f (%.0f px), 36 at s %.2f d %.2f (%.0f px)'%(a+b)); out['lanterns']=dict(RIGHT=[[a[0],a[1]]],LEFT=[[b[0],b[1]]])
json.dump(out,open(H+'/posts.json','w'),indent=0)
