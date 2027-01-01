"""Puts the torii measured on photograph 33 into the shared model where no other photograph has been measured: left row, s 25.85 (end of photograph 04) to 36. To be run again after torii/tunnels.py. The rest (s 17 to 25.7) stands only in the night picture."""
from night_rows import *; import shutil
f=OUT+'/place_torii.json'; O=json.load(open(f)); J=json.load(open(OUT+'/place_night33.json')); own04=[float(LEFT.sd([(e['m'][3],e['m'][7])])[0][0]) for e in O if e['geo'].startswith('torii/o04_')]; lo=max(own04 or [25.69])+.165; O=[e for e in O if not e['geo'].startswith(('torii/n33_','torii/m33_'))]; N=[]
for e in J['torii']:
    M=np.array(e['m']).reshape(3,4); s,d=[float(q[0]) for q in LEFT.sd([M[:2,3]])]
    if s<lo or s>36.05: continue
    c0=LEFT.at(s)[0][0]; dd=float(np.clip(d,-.03,.03)); p=LEFT.at(s,dd)[0][0]; M[:2,3]=p; M[2,3]=float(ground(c0)[0]); N.append(dict(geo=e['geo'].replace('n33_','m33_'),m=M.round(5).ravel().tolist(),ins=e['ins'],line='s',s=round(s,2)))
a,b=min(x['s'] for x in N),max(x['s'] for x in N); keep=[]; gone=0
for e in O:
    if e['geo'].startswith('torii/s'):
        s,d=LEFT.sd([(e['m'][3],e['m'][7])])
        if abs(d[0])<.7 and a-.155<s[0]<b+.155: gone+=1; continue
    keep.append(e)
print('own torii %d from %.2f to %.2f, taken out %d, end of photograph 04 at %.2f'%(len(N),a,b,gone,max(own04 or [0])))
if 'write' in sys.argv:
    from fi import Mesh,GEO,save
    for x in N: m=Mesh.load(GEO+'/%s.npz'%x['geo'].replace('m33_','n33_')); m.names=['shu_mid' if q in('n33_dull','n33_gloss') else q for q in m.names]; m.b={b:B for b,B in m.b.items() if B['n'][0]}; save(x['geo'],m)      # the dull varnish exists only in the night picture
    shutil.copy(f,f+'.before33') if not os.path.exists(f+'.before33') else None; json.dump(keep+N,open(f+'.t33','w')); os.replace(f+'.t33',f); print('written',len(keep+N))
