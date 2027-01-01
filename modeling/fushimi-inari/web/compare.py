"""The page beside the path-traced pictures: python3 compare.py <folder with <view>.jpg> <prefix of test.cjs pictures> <out.jpg> view:index[:reference file] ...   -> rows of (picture of the studio, page, both numbers)"""
import sys,os,numpy as np; from PIL import Image,ImageDraw
ref,pre,out=sys.argv[1:4]; R=[]
for a in sys.argv[4:]:
    v,i,*f=a.split(':'); A=Image.open('%s/%s.jpg'%(ref,f[0] if f else v)).convert('RGB'); B=Image.open('%s_%s.png'%(pre,i)).convert('RGB'); w,h=A.size; k=min(B.width/w,B.height/h); cw,ch=int(w*k),int(h*k); x,y=(B.width-cw)//2,(B.height-ch)//2; B=B.crop((x,y,x+cw,y+ch)); W=720 if w>=h else 480; H=round(W*h/w); A,B=A.resize((W,H),Image.LANCZOS),B.resize((W,H),Image.LANCZOS); im=Image.new('RGB',(2*W+6,H+18)); im.paste(A,(0,0)); im.paste(B,(W+6,0)); d=ImageDraw.Draw(im); a,b=[np.asarray(q).astype(float) for q in (A,B)]
    for q,x0 in ((a,4),(b,W+10)): d.text((x0,H+3),'%s  mean %s  dark 5%% %.0f  bright 5%% %.0f  saturation %.2f'%(v,q.mean((0,1)).round().astype(int).tolist(),np.percentile(q.mean(2),5),np.percentile(q.mean(2),95),((q.max(2)-q.min(2))/np.maximum(q.max(2),1)).mean()),fill=(230,230,230))
    R.append(im)
W=max(r.width for r in R); o=Image.new('RGB',(W,sum(r.height for r in R)),(20,20,20)); y=0
for r in R: o.paste(r,(0,y)); y+=r.height
o.save(out,quality=90); print(out,o.size)
