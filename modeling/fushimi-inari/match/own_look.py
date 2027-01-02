"""Photograph and render side by side, with numbers. Nothing of the photograph gets into the render: it is only looked at and measured.
  own_look.py fit <shot> <render.npy> <out.jpg> [k=v ..]            fits film and colour to the photograph (own_grade.fit), stores the numbers in own_grade.json, writes the pair
  own_look.py crop <shot> <render.npy> <out.jpg> z=1.3 x,y,w,h ..   the same places of both at 1:1 times z, photograph left
  own_look.py noise <shot> <render.npy>                             fine detail in quiet and busy tiles, by brightness: says how much noise, blur and sharpening the camera had
  own_look.py spread <shot> <render.npy> x0,x1,.. y0,y1             colour of every post between the borders x0,x1,..: near its left edge, near its right edge, and the raw brightness of the render
The photograph of a shot and the places compared stand in own_regions.json: {shot: {"photo": file, name: [x0,y0,x1,y1,weight]}}"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as g; import own_dev as D,own_grade as G,grade as G0
REFS=os.path.abspath(H+'/../../work/fushimi-inari/refs/torii'); LW=np.array([.299,.587,.114])
def load(shot,f):
    R=json.load(open(H+'/own_regions.json'))[shot.replace('m_','')]; P=Image.open(REFS+'/'+R['photo']).convert('RGB'); a=np.load(f) if f.endswith('.npy') else D.load(f); h,w=a.shape[:2]; k=1280/max(h,w); s=(round(w*k),round(h*k)); return P.resize(s,Image.LANCZOS),D.shrink(a,s),{n:b for n,b in R.items() if n!='photo'},s[0]/P.size[0]
def tiles(a,n=24):
    l=a@LW; d1=l-g(l,.8); d2=g(l,.8)-g(l,1.6); cr=a[...,0]-l; dc=cr-g(cr,1.); W=l.shape; return np.array([(l[y:y+n,x:x+n].mean(),d1[y:y+n,x:x+n].std(),d2[y:y+n,x:x+n].std(),dc[y:y+n,x:x+n].std()) for y in range(0,W[0]-n,n) for x in range(0,W[1]-n,n)])
def noise(name,a):
    """per step of brightness: quietest 15 % of the tiles (fine, middle, colour) = noise; busiest 10 % (fine, middle) = sharpness"""
    T=tiles(a); out=[]
    for lo,hi in ((.02,.15),(.15,.3),(.3,.5),(.5,.75),(.75,.97)):
        q=T[(T[:,0]>lo)&(T[:,0]<hi)]
        if len(q)<20: out.append('-'); continue
        f=q[q[:,1]<=np.quantile(q[:,1],.15)]; b=q[q[:,1]>=np.quantile(q[:,1],.9)]; out.append('%.4f %.4f %.4f / %.3f %.3f'%(f[:,1].mean(),f[:,2].mean(),f[:,3].mean(),b[:,1].mean(),b[:,2].mean()))
    print('%-6s'%name,' | '.join(out))
def main():
    what,shot,f=sys.argv[1:4]; o={k:float(v) for k,v in (x.split('=') for x in sys.argv[4:] if '=' in x)}; rest=[x for x in sys.argv[4:] if '=' not in x]; z=o.pop('z',1.); P,a,R,s=load(shot,f); ph=np.asarray(P,float)/255; GJ=H+'/own_grade.json'; J=json.load(open(GJ)) if os.path.exists(GJ) else {}; c=J.setdefault(shot,{}); med=lambda I,b:np.median(I[int(b[1]*s):int(b[3]*s)+1,int(b[0]*s):int(b[2]*s)+1].reshape(-1,3),0)
    if what=='fit':
        G.HK=o.get('hk',c.get('k',{}).get('hk',0.)); c['p']=[round(float(x),5) for x in G.fit(a,ph,n=96 if P.size[0]>P.size[1] else 64,reg=[(med(a,b),med(ph,b),b[4] if len(b)>4 else 1.) for b in R.values() if len(b)<5 or b[4]>0])]; c.setdefault('k',{}).update(o); json.dump(J,open(GJ,'w'),indent=0)
    y=D.picture(shot,a); Y=Image.fromarray((y*255+.5).astype('u1')); print('mean difference of the small pictures %.4f'%np.abs(G0.small(y)-G0.small(ph)).mean())
    if what=='fit': [print('%-12s photo %s ours %s'%(n,(med(ph,b)*255).astype(int).tolist(),(med(y,b)*255).astype(int).tolist())) for n,b in R.items()]; W=Image.new('RGB',(2*P.size[0]+6,P.size[1])); W.paste(P,(0,0)); W.paste(Y,(P.size[0]+6,0)); W.save(rest[0],quality=92)
    if what=='crop':
        B=[tuple(map(int,x.split(','))) for x in rest[1:]]; W=Image.new('RGB',(int(2*max(b[2] for b in B)*z)+6,int(sum(b[3] for b in B)*z)+6*len(B)),(128,)*3); yy=0
        for b in B:
            q=(int(b[2]*z),int(b[3]*z)); bx=(b[0],b[1],b[0]+b[2],b[1]+b[3]); W.paste(P.crop(bx).resize(q,Image.LANCZOS),(0,yy)); W.paste(Y.crop(bx).resize(q,Image.LANCZOS),(W.size[0]//2+3,yy)); yy+=q[1]+6
        W.save(rest[0],quality=94)
    if what=='noise': noise('photo',ph); noise('ours',y)
    if what=='spread':
        X=list(map(float,rest[0].split(','))); y0,y1=map(int,rest[1].split(','))
        for i,(p,q) in enumerate(zip(X[:-1],X[1:])):
            p,q=min(p,q),max(p,q); w=q-p; m=lambda I,u,v:np.median(I[y0:y1,int(p+u*w):max(int(p+v*w),int(p+u*w)+2)].reshape(-1,3),0); c_=lambda t:(t*255).astype(int).tolist(); print(i,'left edge: photo',c_(m(ph,.08,.30)),'ours',c_(m(y,.08,.30)),'raw %.3f'%m(a,.08,.30)[0],' right edge: photo',c_(m(ph,.62,.88)),'ours',c_(m(y,.62,.88)),'raw %.3f'%m(a,.62,.88)[0])
if __name__=='__main__': main()
