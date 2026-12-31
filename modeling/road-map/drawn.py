"""A line drawn on the map (KML or GeoJSON) -> the same way along real roads. python3 drawn.py <file.kml or .geojson>   -> <file>.npy (lon, lat of every road point)"""
import sys,json,math,heapq; import route,numpy as np
from lxml import etree
def read(f):
    t=open(f,'rb').read().lstrip(b'\xef\xbb\xbf').strip(); L=[]
    if t[:1]==b'{':
        def geo(g):
            k=g.get('type')
            if k=='FeatureCollection': [geo(x['geometry']) for x in g['features'] if x.get('geometry')]
            elif k=='Feature': geo(g['geometry'])
            elif k=='LineString': L.append(g['coordinates'])
            elif k=='MultiLineString': L.extend(g['coordinates'])
            elif k=='Polygon': L.append(g['coordinates'][0])
            elif k=='Point': L.append([g['coordinates']])
        geo(json.loads(t))
    else:
        r=etree.fromstring(t,etree.XMLParser(resolve_entities=False,no_network=True))
        for e in r.iter():
            if isinstance(e.tag,str) and etree.QName(e).localname=='coordinates' and e.text: L.append([[float(v) for v in c.split(',')[:2]] for c in e.text.split()])
    lines=[l for l in L if len(l)>1]; P=[tuple(c[:2]) for l in (lines or L) for c in l]; Q=[P[0]]; [Q.append(p) for p in P[1:] if route.dist(p,Q[-1])>3]; return Q      # (lon, lat)
class Fine(route.Net):
    """roads with a node at least every 12 m, so that a point can meet a road anywhere"""
    def __init__(s,b):
        super().__init__(b); E={}
        for a,L in s.E.items():
            for d,m,w,p in L:
                if a<d:
                    n=max(1,math.ceil(m/12)); c=[a]+[(a[0]+(d[0]-a[0])*i/n,a[1]+(d[1]-a[1])*i/n) for i in range(1,n)]+[d]
                    for x,y in zip(c,c[1:]): E.setdefault(x,[]).append((y,m/n,w,p)); E.setdefault(y,[]).append((x,m/n,w,p))
        s.E=E; s.N=np.array(list(E)); s.K=list(E)
    def cand(s,c,r,k=7):
        q=s.N-c; d=np.hypot(q[:,0]*math.cos(math.radians(c[1])),q[:,1])*math.pi/180*6371000; i=np.argsort(d)[:60]; out=[]; first=d[i[0]]
        for j in i:
            if d[j]<=max(r,first+8) and len(out)<k and all(route.dist(s.K[j],o[0])>14 for o in out): out.append((s.K[j],d[j]))
        return out
    def ways(s,a,goal,most):
        D={a:0}; B={}; H=[(0,a)]; left=set(goal)
        while H and left:
            d,n=heapq.heappop(H)
            if d>D[n]: continue
            left.discard(n)
            if d>most: break
            for m,l,w,p in s.E[n]:
                e=d+l*(1 if w>=9 else 1.6 if w>4 else 3)
                if e<D.get(m,1e18): D[m]=e; B[m]=(n,l,w,p); heapq.heappush(H,(e,m))
        return D,B
    def follow(s,P,r=35):
        closed=route.dist(P[0],P[-1])<120
        if closed: P=P[:-1]+[P[0]] if route.dist(P[0],P[-1])>3 else P
        C=[s.cand(p,r) for p in P]; bad=[(i,round(c[0][1])) for i,c in enumerate(C) if c[0][1]>60]; memo={}; found=(1e18,None)
        if closed: C[-1]=C[0]
        def ways(i,a):
            if (i,a) not in memo: memo[i,a]=s.ways(a,[n for n,_ in C[i]],route.dist(P[i-1],P[i])*8+1500)
            return memo[i,a]
        # a loop has to end where it began, so each place it could begin is tried by itself
        for start in ([[c] for c in C[0]] if closed else [C[0]]):
            best=[({n:d*2 for n,d in start},{})]
            for i in range(1,len(P)):
                now={}; via={}
                for a,ca in best[-1][0].items():
                    D,B=ways(i,a)
                    for n,d in (start if closed and i==len(P)-1 else C[i]):
                        e=ca+D.get(n,1e9)+d*2
                        if e<now.get(n,1e18): now[n]=e; via[n]=(a,B)
                best.append((now,via))
            e=min(best[-1][0].values())
            if e<found[0]: found=(e,best)
        if found[0]>1e8: raise SystemExit('the line cannot be followed on roads')
        best=found[1]; end=min(best[-1][0],key=best[-1][0].get); out=[]
        for i in range(len(P)-1,0,-1):
            a,B=best[i][1][end]; n=end; seg=[]
            while n!=a: q=B[n]; seg.append((q[0],n,*q[1:])); n=q[0]
            out=seg[::-1]+out; end=a
        q=[]
        for e in out:
            if q and q[-1][0]==e[1] and q[-1][1]==e[0]: q.pop()
            else: q.append(e)
        while len(q)>2 and q[0][0]==q[-1][1] and q[0][1]==q[-1][0]: q=q[1:-1]
        return q,closed,bad
if __name__=='__main__':
    P=read(sys.argv[1]); a=np.array(P); m=.004; n=Fine((a[:,1].min()-m,a[:,0].min()-m,a[:,1].max()+m,a[:,0].max()+m)); q,closed,bad=n.follow(P); A=np.array([q[0][0]]+[e[1] for e in q]); H=[n.height(*c) for c in A]
    st={}; [st.__setitem__(e[4]['state'],st.get(e[4]['state'],0)+e[2]) for e in q]; joined=route.dist(tuple(A[0]),tuple(A[-1]))<15; print(sys.argv[1],'| points drawn',len(P),'| loop' if joined else '| start to finish','| length m',round(sum(e[2] for e in q)),'| height',round(np.nanmin(H),1),'to',round(np.nanmax(H),1),'|',{k:round(v) for k,v in st.items()},'| points far from any road',bad); np.save(sys.argv[1]+'.npy',A)
