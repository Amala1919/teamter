"""One pair for somebody who knows nothing: blind.py <photo> <ours> <folder> -> folder/one.jpg, two.jpg, same size, same JPEG, sides by chance; the answer goes to <folder>.key and is not printed"""
import sys,os,secrets; from PIL import Image
p,o,d=sys.argv[1:4]; os.makedirs(d,exist_ok=True); a,b=[Image.open(f).convert('RGB') for f in (p,o)]; b=b.resize(a.size,Image.LANCZOS) if b.size!=a.size else b; k=min(1,1280/max(a.size)); a,b=[i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS) if k<1 else i for i in (a,b)]
r=secrets.randbelow(2); [i.save(d+'/'+n,quality=90,subsampling=2) for i,n in zip((b,a) if r else (a,b),('one.jpg','two.jpg'))]; open(d+'.key','w').write('photo is '+('two' if r else 'one')); print('ready',a.size)
