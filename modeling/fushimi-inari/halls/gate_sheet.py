"""Printed sheet `gate`: bamboo blind and the brocade bands of the tower gate (patterns invented), drawn in linear steps, no shading."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fi import *; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as G, map_coordinates
R=np.random.default_rng(5)
def blind(w,h,ppm):
    """split bamboo laid across, tied by threads"""
    n=int(h/ppm/.0042); Y=np.linspace(0,n,h,endpoint=False); i=Y.astype(int); f=Y-i; tone=R.normal(0,1,n); hue=R.normal(0,1,n); prof=np.clip(1-((f-.5)*2)**4,0,1); run=G(R.normal(0,1,(n,w)),(0,90)); run/=run.std(); fib=G(R.normal(0,1,(h,w)),(.5,30)); fib/=fib.std()
    k=(1+.10*tone[i])[:,None]*(1+.07*run[i])*(1+.05*fib)*(.34+.66*prof)[:,None]; c=np.stack([.47*k*(1+.03*hue[i])[:,None],.285*k,.115*k*(1-.05*hue[i])[:,None]],-1)
    node=R.integers(0,w,(n,3))
    for j in range(n):
        for x in node[j]: c[i==j,max(0,x-3):x+4]*=.72
    for x in np.arange(.05,w/ppm,.095): a=int(x*ppm); c[:,a:a+4]=c[:,a:a+4]*.25+np.array([.55,.42,.22])*.75*(.7+.3*(np.arange(h)%6<4))[:,None,None]
    return c
def brocade(w,h,ppm,pitch,r):
    """pale blue silk with dark round flowers and small lozenges"""
    K=3; im=Image.new('RGB',(w*K,h*K),(118,138,190)); d=ImageDraw.Draw(im); ink=(28,38,92); lt=(196,206,226); p=pitch*ppm*K; q=r*ppm*K; cy=h*K/2
    d.rectangle([0,0,w*K,h*K*.05],fill=ink); d.rectangle([0,h*K*.95,w*K,h*K],fill=ink)
    for i in range(int(w*K/p)+2):
        x=(i+.5)*p; d.ellipse([x-q,cy-q,x+q,cy+q],fill=ink); d.ellipse([x-q*.88,cy-q*.88,x+q*.88,cy+q*.88],fill=lt)
        for a in np.arange(8)*np.pi/4: u,v=x+q*.5*np.cos(a),cy+q*.5*np.sin(a); d.ellipse([u-q*.25,v-q*.25,u+q*.25,v+q*.25],fill=ink); d.ellipse([u-q*.12,v-q*.12,u+q*.12,v+q*.12],fill=(118,138,190))
        d.ellipse([x-q*.2,cy-q*.2,x+q*.2,cy+q*.2],fill=ink)
        for s in (-1,1):
            X,Y=x+p/2,cy+s*q*.62; e=q*.30; d.polygon([(X-e,Y),(X,Y-e*.7),(X+e,Y),(X,Y+e*.7)],fill=ink); d.polygon([(X-e*.5,Y),(X,Y-e*.35),(X+e*.5,Y),(X,Y+e*.35)],fill=lt)
    a=np.asarray(im.resize((w,h),Image.LANCZOS),float)/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); y,x=np.mgrid[0:h,0:w]; return a*(.90+.10*np.sin(x*2.1)*np.sin(y*2.1))[...,None]*(1+.05*G(R.normal(0,1,(h,w)),8)[...,None]*8)
if __name__=='__main__':
    N=2048; S=np.zeros((N,N,3)); it={}; ppm=1060
    def put(name,a,x,y,wm,hm): h,w=a.shape[:2]; S[y:y+h,x:x+w]=a; it[name]=dict(uv=[(x+1)/N,1-(y+h-1)/N,(x+w-1)/N,1-(y+1)/N],w=wm,h=hm)
    put('blind',blind(2048,900,ppm),0,0,2048/ppm,900/ppm); put('band',brocade(2048,212,ppm,.215,.082),0,920,2048/ppm,.2); put('strip',np.rot90(brocade(860,70,ppm,.10,.026)),0,1150,70/ppm,860/ppm)
    b=np.where(S<=.0031308,S*12.92,1.055*np.clip(S,1e-9,1)**(1/2.4)-.055); Image.fromarray((b.clip(0,1)*255+.5).astype('u1')).save(TEX+'/sign_gate.png')
    f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J['gate']=dict(file='sign_gate.png',px=[N,N],items=it,alpha=False,rough=.62); json.dump(J,open(f+'.tmp','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp',f); print('sheet gate',list(it))
