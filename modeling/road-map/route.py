"""Real roads of Japan from the GSI map tiles (centre lines with width class, heights, aerial photos): the network of an area and the way through given points.
Source to name: 国土地理院, edited. Tiles are kept in $TILES (default ../work/tiles)."""
import math,subprocess,json,os,heapq,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
U='https://cyberjapandata.gsi.go.jp/xyz/'
def fx(la,lo,z): n=2**z; return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
TILES=os.environ.get('TILES',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','tiles')); os.makedirs(TILES,exist_ok=True)
def get(p):
    f=os.path.join(TILES,p.replace('/','_'))
    if not os.path.exists(f):
        r=subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,U+p],capture_output=True)
        if r.returncode: return None
    return f
def tiles(n,e,z,b):
    x0,y1=fx(b[0],b[1],z); x1,y0=fx(b[2],b[3],z); L=[(x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)]
    return {q:f for q,f in zip(L,ThreadPoolExecutor(8).map(lambda q:get('%s/%d/%d/%d.%s'%(n,z,*q,e)),L)) if f}
def dist(a,b): k=math.pi/180*6371000; return math.hypot((a[0]-b[0])*k*math.cos(math.radians(a[1])),(a[1]-b[1])*k)
W={'19.5m以上':25,'13m-19.5m未満':16,'5.5m-13m未満':9,'3m-5.5m未満':4.5,'3m未満':2.5}
class Net:
    def __init__(s,b):
        s.b=b; s.E={}; s.lines=[]; T=tiles('experimental_rdcl','geojson',16,b); key=lambda c:(round(c[0],6),round(c[1],6))
        for f in T.values():
            for q in json.load(open(f))['features']:
                g,p=q['geometry'],q['properties']; C=[g['coordinates']] if g['type']=='LineString' else g['coordinates']; 
                for c in C:
                    c=[key(v) for v in c]; w=W.get(p.get('rnkWidth'),6); s.lines.append((c,w,p))
                    for a,d in zip(c,c[1:]): m=dist(a,d); s.E.setdefault(a,[]).append((d,m,w,p)); s.E.setdefault(d,[]).append((a,m,w,p))
        s.dem=tiles('dem5a_png','png',15,b); s.dem={k:np.array(Image.open(f).convert('RGB')).astype(int) for k,f in s.dem.items()}
    def near(s,la,lo,wide=0): return min((n for n,e in s.E.items() if max(x[2] for x in e)>=wide),key=lambda n:dist(n,(lo,la)))
    def path(s,P,wide=9):
        out=[]; N=[s.near(*p,wide) for p in P]
        for a,b in zip(N,N[1:]):
            D={a:0}; B={}; H=[(0,a)]
            while H:
                d,n=heapq.heappop(H)
                if n==b: break
                if d>D[n]: continue
                for m,l,w,p in s.E[n]:
                    e=d+l*(1 if w>=9 else 4 if w>4 else 9)
                    if e<D.get(m,1e18): D[m]=e; B[m]=(n,l,w,p); heapq.heappush(H,(e,m))
            if b not in B: raise SystemExit('no way from %s to %s'%(a,b))
            r=[]; n=b
            while n!=a: q=B[n]; r.append((q[0],n,*q[1:])); n=q[0]
            out+=r[::-1]
        # a point set a little off the corner makes the way run out and back: drop such spurs, also across the start
        q=[]
        for e in out:
            if q and q[-1][0]==e[1] and q[-1][1]==e[0]: q.pop()
            else: q.append(e)
        while len(q)>2 and q[0][0]==q[-1][1] and q[0][1]==q[-1][0]: q=q[1:-1]
        return q
    def height(s,lo,la):
        x,y=fx(la,lo,15); t=s.dem.get((int(x),int(y)))
        if t is None: return np.nan
        i,j=int((y%1)*256),int((x%1)*256); r,g,b=t[i,j]; v=r*65536+g*256+b; return np.nan if v==8388608 else (v if v<8388608 else v-16777216)*.01
