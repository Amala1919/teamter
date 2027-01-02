"""Single pictures, real and made, mixed for a judge who knows nothing: mixed.py <out folder> <seed> <made.jpg>... -- <real.jpg>...
Same size (720 px on the long side), same compression, no file facts; names are numbers; the answer goes to <out>.key (read it before believing any remark)."""
import sys,os,json,random; from PIL import Image
out,seed,rest=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; k=rest.index('--'); L=[(f,1) for f in rest[:k]]+[(f,0) for f in rest[k+1:]]; R=random.Random(seed); R.shuffle(L); os.makedirs(out,exist_ok=True); key=[]
for i,(f,m) in enumerate(L):
    im=Image.open(f).convert('RGB'); w,h=im.size; a=1.5 if w>h else 1/1.5      # cut to 3:2 or 2:3 about a place drawn by lot
    nw,nh=(w,round(w/a)) if w/h<a else (round(h*a),h); x,y=(round((w-nw)*R.uniform(.2,.8)),round((h-nh)*R.uniform(.2,.8))); im=im.crop((x,y,x+nw,y+nh)); s=720/max(im.size); im=im.resize((round(im.size[0]*s),round(im.size[1]*s)),Image.LANCZOS); im.save('%s/%02d.jpg'%(out,i+1),quality=88,subsampling=2); key.append(dict(n=i+1,made=m,file=os.path.basename(f)))
json.dump(key,open(out.rstrip('/')+'.key','w'),indent=0); print(len(L),'pictures')
