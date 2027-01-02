"""Faces that visitors drew on the fox tablets, and wishes on their backs -> tex/sign_ema.png, entry `ema` in signs.json. All drawn by rule; wishes are our own, without names."""
import sys,os,json,math; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_]; from fi import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter; from scipy.ndimage import gaussian_filter as G
W_,H_T,NC,NR=300,420,6,5; K=2700.; FD=next(p for p in (WORK+'/font',HERE+'/../work/rolling-houses/font') if os.path.exists(p+'/YujiMai-Regular.ttf') or os.path.exists(p+'/YujiBoku-Regular.ttf')); FONT=[FD+'/'+f for f in ('YujiMai-Regular.ttf','YujiSyuku-Regular.ttf','YujiBoku-Regular.ttf') if os.path.exists(FD+'/'+f)]
WISH=('合格\nできます\nように','家族みんな\n元気で\nすごせます\nように','また京都に\n来られます\nように','商売繁盛','いい一年に\nなりますように','試合に\n勝てます\nように','体が\nよくなり\nますように','Peace and\ngood health','ありがとう\nございます','ねこが長生き\nしますように')
def wood(R,old):
    n=G(R.normal(0,1,(H_T,W_)),(60,1.2)); n/=n.std(); b=G(R.normal(0,1,(H_T,W_)),30); b/=b.std(); base=A(.86,.77,.62)*(1-.25*old)+A(.02,.02,.05)*old; return Image.fromarray((np.clip(base*(1+.035*n+.03*b)[...,None],0,1)*255).astype('u1'))
def wob(R,p,amp=1.6):
    p=np.array(p,float); q=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/6)),endpoint=False) for a,b in zip(p[:-1],p[1:])]+[p[-1:]]); n=G(R.normal(0,1,q.shape),(3,0)); return q+n/max(n.std(),1e-6)*amp*.6
def pen(d,R,p,c,w): q=wob(R,p); [d.line([tuple(a),tuple(b)],fill=c,width=max(1,int(round(w*R.uniform(.8,1.15))))) for a,b in zip(q[:-1],q[1:])]; [d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c) for x,y in q[::2]]
def arc(cx,cy,r,a0,a1,ry=None,n=14): t=np.radians(np.linspace(a0,a1,n)); return np.c_[cx+r*np.cos(t),cy+(ry or r)*np.sin(t)]
def face(k):
    R=np.random.default_rng(100+k); im=wood(R,R.random()); d=ImageDraw.Draw(im); c=[(20,18,20),(20,18,20),(28,30,80),(120,20,24),(60,36,22)][int(R.integers(5))]; w=R.uniform(3,6.5); mx=W_/2+R.normal(0,4); ey=H_T*R.uniform(.38,.46); ex=R.uniform(44,62); kind=int(R.integers(7))
    for s in (-1,1):
        x=mx+s*ex; r=R.uniform(9,19)
        if kind==0: pen(d,R,arc(x,ey+8,r*1.3,200,340),c,w)
        elif kind==1: d.ellipse((x-r,ey-r*1.2,x+r,ey+r*1.2),fill=c); d.ellipse((x-r*.1,ey-r*.8,x+r*.6,ey-r*.1),fill=(250,248,240))
        elif kind==2: pen(d,R,[(x-s*r*1.5,ey+r*.6),(x+s*r*1.5,ey-r*.7)],c,w*1.5); d.ellipse((x-4,ey-1,x+5,ey+8),fill=c)
        elif kind==3: d.ellipse((x-r*1.3,ey-r,x+r*1.3,ey+r),outline=c,width=int(w)); d.ellipse((x-r*.5,ey-r*.5,x+r*.5,ey+r*.5),fill=c); [pen(d,R,[(x+i*9,ey-r),(x+i*13,ey-r-11)],c,w*.6) for i in (-1,0,1)]
        elif kind==4: pen(d,R,[(x-r,ey-r),(x+r,ey+r)],c,w); pen(d,R,[(x-r,ey+r),(x+r,ey-r)],c,w)
        elif kind==5: pen(d,R,[(x-s*r*1.6,ey-3),(x,ey-r*.6),(x+s*r*1.8,ey+r*.1)],c,w); pen(d,R,[(x-s*r*1.2,ey+3),(x+s*r*1.4,ey+6)],(170,30,26),w*.8)
        else: pen(d,R,arc(x,ey-4,r*1.2,20,160),c,w)
        if R.random()<.4: d.ellipse((x+s*12-14,ey+36,x+s*12+14,ey+54),fill=(226,140,130))
        if R.random()<.5: pen(d,R,[(x-15,ey-38-R.uniform(0,9)),(x+15,ey-38-R.uniform(0,9))],c,w*.8)
        if R.random()<.55: pen(d,R,[(mx+s*96,26),(mx+s*116,20),(mx+s*112,74)],(190,40,30),5)
    ny=H_T*.80; d.ellipse((mx-11,ny-8,mx+11,ny+8),fill=c); m=int(R.integers(4))
    if m<2: pen(d,R,np.r_[arc(mx-17,ny+4,17,20,160)[::-1],arc(mx+17,ny+4,17,20,160)[::-1]],c,w*.8)
    elif m==2: d.ellipse((mx-14,ny+14,mx+14,ny+34),outline=c,width=int(w))
    if R.random()<.5: [pen(d,R,[(mx+s*30,ny-8+i*11),(mx+s*74,ny-16+i*16)],c,w*.5) for s in (-1,1) for i in range(3)]
    if R.random()<.25: d.text((mx-40,90),'福' if R.random()<.5 else '笑',font=ImageFont.truetype(FONT[0],64),fill=(190,40,30))
    return im.filter(ImageFilter.GaussianBlur(.6))
def back(k):
    R=np.random.default_rng(300+k); im=wood(R,R.random()); d=ImageDraw.Draw(im); s=WISH[k%len(WISH)]; f=ImageFont.truetype(FONT[k%len(FONT)],int(R.uniform(30,38))); y=70+R.uniform(0,14)
    for l in s.split('\n'): b=d.textbbox((0,0),l,font=f); d.text((W_/2-(b[2]-b[0])/2+R.normal(0,7),y+R.normal(0,2)),l,font=f,fill=[(22,20,24),(30,32,84),(22,20,24)][k%3]); y+=f.size*1.18
    return im.rotate(float(R.normal(0,2.5)),resample=Image.BICUBIC,fillcolor=(205,185,150)).filter(ImageFilter.GaussianBlur(.5))
if __name__=='__main__':
    S=Image.new('RGB',(W_*NC,H_T*NR),(205,185,150)); IT={}
    for i in range(NC*NR): S.paste(face(i) if i<20 else back(i-20),((i%NC)*W_,(i//NC)*H_T)); IT['e%d'%i]=dict(uv=[round((i%NC)/NC,5),round(1-(i//NC+1)/NR,5),round((i%NC+1)/NC,5),round(1-(i//NC)/NR,5)],w=round(W_/K,4),h=round(H_T/K,4))
    S.save(TEX+'/sign_ema.png'); f=TEX+'/signs.json'; J=json.load(open(f)); J['ema']=dict(file='sign_ema.png',px=[W_*NC,H_T*NR],items=IT,alpha=False,rough=.72); json.dump(J,open(f+'.tmp_e','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp_e',f); print('tablets',len(IT)); S.resize((W_*NC//2,H_T*NR//2)).save(sys.argv[1]) if len(sys.argv)>1 else None
