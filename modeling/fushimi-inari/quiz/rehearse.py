"""The whole quiz for somebody who knows nothing, at the size of a phone: rehearse.py <folder> <photo>=<ours> [..] -> folder/p1_one.jpg, p1_two.jpg, p2_.. (longest side 560, side by chance); the answers go to <folder>.key and are not printed"""
import sys,os,secrets; from PIL import Image
d=sys.argv[1]; os.makedirs(d,exist_ok=True); K=[]
for n,q in enumerate(sys.argv[2:],1):
    a,b=[Image.open(f).convert('RGB') for f in q.split('=')]; b=b.resize(a.size,Image.LANCZOS) if b.size!=a.size else b; k=560/max(a.size); a,b=[i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS) for i in (a,b)]
    r=secrets.randbelow(2); [i.save('%s/p%d_%s.jpg'%(d,n,s),quality=90,subsampling=2) for i,s in zip((b,a) if r else (a,b),('one','two'))]; K.append('p%d: photo is %s'%(n,'two' if r else 'one'))
open(d+'.key','w').write('\n'.join(K)+'\n'); print(len(K),'pairs ready')
