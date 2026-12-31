"""the 48 bends that carry the letters of the iroha poem (20 up, 28 down), sun and view data -> out/bends.json, out/track.png"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.join(H,'..','..','work','iroha-circuit'); sys.path.insert(0,os.path.join(H,'..','..','ginza-circuit'))
from core import *; from PIL import Image,ImageDraw,ImageFont; C=Course(); k=C.curv; n=C.N; sg=np.sign(k)*(np.abs(k)>1/70.); L=[]; i=0
while i<n:
    if sg[i]==0: i+=1; continue
    j=i
    while j<n and sg[j]==sg[i]: j+=1
    a=float(np.degrees(np.abs(k[i:j].sum()))); q=i+int(np.argmax(np.abs(k[i:j]))); L.append(dict(s=int((i+j)//2),apex=q,a=i,b=j,deg=round(a),side='L' if sg[i]>0 else 'R',r=round(float(1/np.abs(k[i:j]).max()),1),z=round(float(C.z[q])))); i=j
KANA='いろはにほへとちりぬるをわかよたれそつねならむうゐのおくやまけふこえてあさきゆめみしゑひもせすん'; top=int(np.argmax(C.z)); up=[b for b in L if b['s']<top and b['s']>600]; dn=[b for b in L if b['s']>9800]
def pick(B,m): return sorted(sorted(B,key=lambda b:-b['deg'])[:m],key=lambda b:b['s'])
S=pick(up,20)+pick(dn,28); [b.update(kana=c,no=i+1) for i,(b,c) in enumerate(zip(S,KANA))]; json.dump(S,open(OUT+'/bends.json','w'),ensure_ascii=False,indent=0); print(len(S),'top at',top,[(b['kana'],b['s'],b['deg'],b['r'],b['z']) for b in S])
lo=C.c.min(0)-80; hi=C.c.max(0)+80; q=1800/(hi-lo)[0]; im=Image.new('RGB',(1800,int((hi-lo)[1]*q)),(246,244,238)); d=ImageDraw.Draw(im); f=lambda A:[(float((a[0]-lo[0])*q),float((hi[1]-a[1])*q)) for a in A]; d.line(f(np.r_[C.c,C.c[:1]]),fill=(40,44,50),width=5)
for a in range(0,n,500): x,y=f(C.c[a:a+1])[0]; d.ellipse((x-4,y-4,x+4,y+4),fill=(220,60,40)); d.text((x+6,y-6),str(a),fill=(200,40,30))
im.save(OUT+'/track.png'); s=np.arange(0,n,250); print('heights each 250 m',C.z[s].round().astype(int).tolist())
