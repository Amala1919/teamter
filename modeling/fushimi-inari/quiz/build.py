"""Puts the pairs of the photo quiz together: same crop, same size, same JPEG for both, side by chance, no traces in names. build.py -> work/fushimi-inari/quiz/ ; pairs are listed in work/fushimi-inari/quiz_pairs.json:
[{"photo": file, "ours": file, "title": .., "credit": .., "licence": .., "url": .., "note": what was added for this one picture only, shown with the answers, "crop": [x0,y0,x1,y1] in shares, optional}]"""
import json,os,secrets,base64,shutil,sys; from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.abspath(H+'/../../work/fushimi-inari'); O=W+'/quiz'; L=json.load(open(W+'/quiz_pairs.json')); shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'/img'); out=[]
for p in L:
    a,b=[Image.open(p[k] if os.path.isabs(p[k]) else W+'/'+p[k]).convert('RGB') for k in ('photo','ours')]
    if b.size!=a.size: b=b.resize(a.size,Image.LANCZOS)
    c=p.get('crop',[0,0,1,1]); w,h=a.size; box=[round(c[0]*w),round(c[1]*h),round(c[2]*w),round(c[3]*h)]; a,b=a.crop(box),b.crop(box); m=max(a.size); k=min(1,1280/m)
    if k<1: a,b=[i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS) for i in (a,b)]
    right=secrets.randbelow(2); f=[secrets.token_hex(6)+'.jpg' for _ in range(2)]; pair=[b,a] if right else [a,b]
    for i,n in zip(pair,f): i.save(O+'/img/'+n,quality=90,subsampling=2)
    v=secrets.randbelow(100)*2+right; out.append(dict(f=f,w=a.width,h=a.height,t=p['title'],c=p['credit'],l=p['licence'],u=p.get('url',''),m=p.get('note',''),k=base64.b64encode(bytes([v,secrets.randbelow(200)])).decode()))
secrets.SystemRandom().shuffle(out); json.dump(out,open(O+'/pairs.json','w'),ensure_ascii=False,indent=0); shutil.copy(H+'/index.html',O+'/index.html'); print(len(out),'pairs,',sum(os.path.getsize(O+'/img/'+f) for q in out for f in q['f'])//1024,'KB')      # the sides are not printed on purpose
