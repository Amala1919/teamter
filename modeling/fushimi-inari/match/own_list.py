"""What the torii, pavings and beds consist of: triangles per group (every shape once, and as placed), materials with the size of their pictures. own_list.py [out.json]"""
import sys,os,json,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../site'); from plan import *; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
MT,SG,LV=[json.load(open(TEX+'/'+f)) if os.path.exists(TEX+'/'+f) else {} for f in ('materials.json','signs.json','leaves.json')]
def group(g):
    d,n=g.split('/'); return None if d not in('torii','stone','plants','props') else 'torii: both ways, shared shapes' if d=='torii' and n[0]=='s' else 'torii: first metres at the fork' if n[:5]=='fork_' and d=='torii' else 'torii: measured one by one (31, 03)' if n[:2]=='o3' or n[:2]=='o0' else 'torii: stretch of photograph 33' if n[:3]=='t33' else 'torii: thick row of the hill way' if d=='torii' and n[0] in 'b' else 'torii: twelve of photograph 18' if n[:3]=='t18' else 'torii: the two great ones' if n[:6]=='great_' else 'beds: litter, stones, gravel' if n[:5]=='strip' else 'beds: leaves on the paving' if n[:5]=='crumb' else 'cables, stakes, spare post' if n[:5] in('cable','stake','spare') else None
def main():
    T=collections.defaultdict(lambda:[0,0,0,0]); M=collections.Counter(); C={}
    def count(g):
        if g not in C: m=Mesh.load(GEO+'/%s.npz'%g); a=m.arrays(); C[g]=(sum(len(x['tri']) for x in a.values()),m.names,os.path.getsize(GEO+'/%s.npz'%g))
        return C[g]
    P=[e['geo'] for n in ('torii','strip','extra') for e in json.load(open(OUT+'/place_%s.json'%n))]
    for g,k in collections.Counter(P).items():
        q=group(g)
        if q: t,names,b=count(g); T[q][0]+=1; T[q][1]+=t; T[q][2]+=k; T[q][3]+=t*k; [M.update({x:k}) for x in names]
    for f in sorted(os.listdir(GEO+'/stone')):
        if f.endswith('.npz') and not f.startswith(('peb','sett')): g='stone/'+f[:-4]; t,names,b=count(g); q='floor: both tunnels' if f[:-4] in('left','right','left33') or 'way_' in f else 'floor: fork, kerbs, drain' if f[:4]=='fork' else 'floor: hill way' if f[:4]=='hill' else 'floor: stairs behind the main hall and up the hill' if f[:-4] in('stairs_back1','stairs_back2','stairs_hill') else 'floor: inner square' if f[:-4] in('end','square_covers') else 'floor: west of x 70 and kerbs (not mine any more)'; T[q][0]+=1; T[q][1]+=t; T[q][2]+=1; T[q][3]+=t; [M.update({x:1}) for x in names]
    L=[]
    for n,k in sorted(M.items()):
        q=MT.get('granite_dry' if n=='granite_pave' else n) or SG.get(n) or LV.get(n) or {}; fs={x:q[x] for x in ('a','n','r','h','file') if isinstance(q.get(x),str)}; L.append(dict(name=n,used=k,tile=q.get('tile'),pictures={x:(f,list(Image.open(TEX+'/'+f).size),round(os.path.getsize(TEX+'/'+f)/1e6,1)) for x,f in fs.items() if os.path.exists(TEX+'/'+f)},color=q.get('color')))
    return {k:dict(shapes=v[0],triangles_of_shapes=v[1],placed=v[2],triangles_placed=v[3]) for k,v in sorted(T.items())},L
if __name__=='__main__':
    T,L=main(); [print('%-42s shapes %3d, %8d triangles | placed %4d, %9d'%(k,*v.values())) for k,v in T.items()]; [print('%-14s'%m['name'],'used',m['used'],{x:(p[1],p[2]) for x,p in m['pictures'].items()} or 'colour only') for m in L]
    if len(sys.argv)>1: json.dump(dict(groups=T,materials=L),open(sys.argv[1],'w'),indent=1)
