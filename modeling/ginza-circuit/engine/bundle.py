"""parcels for the web: python3 bundle.py <web folder> <new folder> <order file from test.cjs with ORDER=...> [MB per parcel]
Hundreds of small files become a few dozen parcels in the order in which the page asks for them. The manifest keeps every entry
and gets, for each one, the number of its parcel and its place in it; js/data.js cuts the pieces out again.
A parcel is a JSON text (base64), because plain binary files are not handed to everybody by every host."""
import sys,os,json,shutil,hashlib,base64
src,dst,order=sys.argv[1:4]; size=float(sys.argv[4])*1e6 if len(sys.argv)>4 else 2.5e6; D=src+'/data/'; man=json.load(open(D+'manifest.json')); E={}
def walk(o):
    if isinstance(o,dict):
        if 'file' in o and 'bytes' in o and os.path.exists(D+o['file']): E.setdefault(o['file'],[]).append(o)
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(man); ask=[l.strip() for l in open(order)]; ready=ask.index('--ready--'); first=[f for f in ask[:ready] if f in E]; later=[f for f in ask[ready+1:] if f in E and f not in first]; seen=set(first+later); rest=sorted(f for f in E if f not in seen)
shutil.rmtree(dst,ignore_errors=True); os.makedirs(dst+'/data'); shutil.copytree(src+'/js',dst+'/js'); [shutil.copy(src+'/'+f,dst+'/'+f) for f in ('index.html','style.css')]
par=[]; car=[f for f in later+rest if f.startswith('cars/')]; later=[f for f in later if f not in car]; rest=[f for f in rest if f not in car]
def close(cur):
    if not cur: return
    b=b''.join(open(D+f,'rb').read() for f in cur); name='p%02d-%s.json'%(len(par),hashlib.sha1(b).hexdigest()[:6]); open(dst+'/data/'+name,'w').write(json.dumps(base64.b64encode(b).decode())); at=0
    for f in cur:
        for o in E[f]: o['in']=len(par); o['at']=at; assert o['bytes']==os.path.getsize(D+f),f
        at+=os.path.getsize(D+f)
    par.append(dict(file=name,bytes=len(b)))
for group in [first,later,rest]+[[f for f in car if f.split('.')[0]==k] for k in sorted({f.split('.')[0] for f in car})]:
    cur=[]; n=0
    for f in group:
        k=os.path.getsize(D+f)
        if n+k>size and cur and not f.startswith('cars/'): close(cur); cur=[]; n=0
        cur.append(f); n+=k
    close(cur)
man['parcels']=par; json.dump(man,open(dst+'/data/manifest.json','w'),separators=(',',':'),ensure_ascii=False)
left=[os.path.relpath(os.path.join(a,f),D) for a,_,g in os.walk(D) for f in g if os.path.relpath(os.path.join(a,f),D) not in E and f!='manifest.json']; print('parcels',len(par),'%.1f MB before the start,'%(sum(os.path.getsize(D+f) for f in first)/1e6),'%.1f MB in all;'%(sum(p['bytes'] for p in par)/1e6),'files that no entry names:',left)
