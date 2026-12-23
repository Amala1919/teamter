"""drops cuts that the build says remove nothing; remembers them for the next time the parts are written"""
import re,os,json,sys
from paths import W, P, HERE
F=os.path.join(HERE,'pruned.json'); n=0
KEEP=set(map(tuple,json.load(open(F)))) if os.path.exists(F) else set()
def block(t,i):
    j=i
    while not t[j].strip().startswith('//'): j-=1
    return j
def shape(t,j,i): return re.sub(r'(view|edge|open)_\d+','#',' '.join(x.strip() for x in t[j+1:i+1]))
if len(sys.argv)>1:   # after a build: learn from its report
    D={}
    for p,l in re.findall(r'WARNING (\w+)\.part:(\d+) It removes nothing',open(W+'build.log').read()): D.setdefault(p,set()).add(int(l))
    for p,L in D.items():
        t=open(P+p+'.part.txt').read().split('\n')
        for i in L:
            if re.match(r'\s*\w+ = cut\(',t[i-1]): KEEP.add((p,shape(t,block(t,i-1),i-1)))
    json.dump(sorted(KEEP),open(F,'w'))
for p in {k[0] for k in KEEP}:
    f=P+p+'.part.txt'
    if not os.path.exists(f): continue
    t=open(f).read().split('\n'); i=len(t)-1
    while i>=0:
        if re.match(r'\s*\w+ = cut\(',t[i]):
            j=block(t,i)
            if (p,shape(t,j,i)) in KEEP: del t[j:i+1]; n+=1; i=j
        i-=1
    open(f,'w').write('\n'.join(t))
print(n,'empty cuts removed')
