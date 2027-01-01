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
def hanging(w,h,ppm,n,band=.19,sw=.072):
    """one whole blind: bamboo, band along the top, n upright bands"""
    W,H=int(w*ppm),int(h*ppm); S=blind(W,H,ppm); S[:int(band*ppm)]=brocade(W,int(band*ppm),ppm,.215,.078)
    for i in range(n): c=int(W*(i+1)/(n+1)); k=int(sw*ppm); S[int(band*ppm):,c-k//2:c-k//2+k]=np.rot90(brocade(H-int(band*ppm),k,ppm,.10,.026))
    k=int(.012*ppm); S[int(band*ppm):int(band*ppm)+k]*=np.linspace(.45,1,k)[:,None,None]; return S      # thin line of shade below the band
def cloth(w,h,ppm,crest,seam=.05,base=(.66,.645,.60),dye=(.040,.020,.105),r=.185):
    """one strip of the white curtain: plain weave, red and blue band along its right edge, round flower of twelve petals in brown and gold"""
    from halls.fittings import petals; from shapely.geometry import Point,box as rect; from shapely import affinity; from shapely.ops import unary_union
    W,H=int(w*ppm),int(h*ppm); y,x=np.mgrid[0:H,0:W]; t=1+.030*np.sin(x*np.pi/1.5)*np.sin(y*np.pi/1.5)+.030*G(R.normal(0,1,(H,W)),(.6,9))*3+.030*G(R.normal(0,1,(H,W)),(9,.6))*3; S=np.array(base)[None,None]*t[...,None]; q=int(seam/2*ppm); S[:,W-2*q:W-q]=np.array((.42,.016,.014))*t[:,W-2*q:W-q,None]; S[:,W-q:]=np.array((.030,.036,.115))*t[:,W-q:,None]
    if crest:      # twelve slim petals, brown with thin gold lines round every one
        K=3; cx,cy=(w/2-seam/2)*ppm*K,h*.44*ppm*K; G_,disc=petals(r,12,.24,.05); o=unary_union([g.buffer(.0045) for g in G_]+[Point(0,0).buffer(r*.27)]); px=lambda g,f:[d.polygon([(cx+a*ppm*K,cy-b*ppm*K) for a,b in p.exterior.coords],fill=f) for p in getattr(g,'geoms',[g]) if not p.is_empty]
        im=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(im); px(o,255); m0=np.asarray(im.resize((W,H),Image.LANCZOS),float)[...,None]/255; im=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(im)
        for g in G_: q_=g.buffer(-.0035); px(q_,255); px(affinity.scale(q_,.16,.16,origin=(0,0)).buffer(0),0); px(affinity.rotate(rect(r*.34,-.0016,r*.80,.0016),G_.index(g)*30,origin=(0,0)),0)
        px(Point(0,0).buffer(r*.20),255); px(Point(0,0).buffer(r*.165),0); px(Point(0,0).buffer(r*.09),255); px(Point(0,0).buffer(r*.045),0); m1=np.asarray(im.resize((W,H),Image.LANCZOS),float)[...,None]/255; S=S*(1-m0)+(np.array((.47,.315,.13))*(1-m1)+np.array(dye)*m1)*t[...,None]*m0
    return S
def notice(w,h,ppm):
    """board at the water basin, all invented: title, four small line drawings of hands and ladle, a few lines of small writing under and beside them"""
    from PIL import ImageFont; import glob
    F=next(p for p in ('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',WORK+'/font/YujiSyuku-Regular.ttf') if os.path.exists(p)); B_=next(iter(glob.glob(WORK+'/font/YujiBoku-Regular.ttf')+glob.glob(HERE+'/../work/rolling-houses/font/YujiBoku-Regular.ttf')),F); W,H=int(w*ppm),int(h*ppm); im=Image.new('RGB',(W,H),(226,229,233)); d=ImageDraw.Draw(im); K=ppm/1000; f=lambda p,s:ImageFont.truetype(p,int(s*K)); ink=(26,26,30); g=(92,92,98); r=np.random.default_rng(3)
    for i,c in enumerate('手水のつかいかた'): d.text((w*ppm-(8-i)*103*K-22*K,10*K),c,font=f(B_,98),fill=ink)
    T=('ひしゃくに水をくみ\n左手をすすぎます','持ちかえて右手を\nすすぎます','左手に水をうけて\n口をすすぎます','柄を立てて流し\nもとへ伏せます')
    def hand(x,y,s,a): 
        t=np.linspace(0,1,12); R_=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); P=lambda q:[tuple(np.array([x,y])*K+R_@(np.array(p)*s*K)) for p in q]; L=dict(fill=ink,width=max(2,int(4*K)),joint='curve')
        d.line(P([(-60,26),(-22,24),(6,30),(30,24),(34,14),(8,12)]),**L); d.line(P([(-60,-16),(-26,-20),(-6,-34),(4,-30),(-8,-12),(40,-12),(44,-4),(40,4),(8,4)]),**L); d.line(P([(40,4),(46,10),(34,14)]),**L)
    for i,t in enumerate(T):
        x=(.5+i)*w*1000/4-24; y=222; hand(x+4,y+34,.95,(-.1,.15,-.5,.9)[i]); d.ellipse([(x-52)*K,(y-62)*K,(x-4)*K,(y-28)*K],outline=ink,width=int(4*K)); d.line([((x-8)*K,(y-48)*K),((x+62)*K,(y-(70,58,84,20)[i])*K)],fill=ink,width=int(6*K)); d.multiline_text(((x-80)*K,(y+88)*K),t,font=f(F,21),fill=ink,spacing=6*K); d.multiline_text(((x-80)*K,(y+146)*K),('水はすくう分だけ\n半分のこします','そでをおさえて\nゆっくりそそぎます','くちびるは\nつけません','にぎった所を\n洗いきよめます')[i],font=f(F,17),fill=g,spacing=5*K)
        for j,c in enumerate('一二三四'[i]+'　'+('左の手','右の手','口','柄')[i]): d.text(((x+78)*K,(y-66+j*25)*K),c,font=f(F,24),fill=(150,40,36) if j==0 else ink)
        for j in range(3): X=(x-30+j*9)*K; d.line([(X,(y-26)*K),(X+r.uniform(-4,4)*K,(y+12)*K)],fill=(70,120,170),width=int(2*K))
        if i: d.line([((i*w*1000/4)*K,150*K),((i*w*1000/4)*K,(h*1000-84)*K)],fill=(176,178,184),width=int(2*K))
    for j,t in enumerate(('一度にたくさん使わず、次の方にゆずってください。お子さまは大人の方とごいっしょに。','水は飲めません。ひしゃくに直接口をつけないでください。  社務所からのお願いです。')): d.text((34*K,(h*1000-70+j*30)*K),t,font=f(F,19.5),fill=g)
    a=np.asarray(im,float)/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def write(name,S,it,rough):
    N=S.shape[0]; b=np.where(S<=.0031308,S*12.92,1.055*np.clip(S,1e-9,1)**(1/2.4)-.055); f=TEX+'/signs.json'; Image.fromarray((b.clip(0,1)*255+.5).astype('u1')).save(TEX+'/sign_%s.png'%name); J=json.load(open(f)) if os.path.exists(f) else {}; J[name]=dict(file='sign_%s.png'%name,px=[S.shape[1],N],items=it,alpha=False,rough=rough); json.dump(J,open(f+'.tmp','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp',f); print('sheet',name,list(it))
if __name__=='__main__':      # gate_sheet.py [notice]
    N=2048
    def sheet(parts):
        S=np.zeros((N,N,3)); it={}
        for name,a,x,y,wm,hm in parts: h,w=a.shape[:2]; S[y:y+h,x:x+w]=a; it[name]=dict(uv=[(x+2)/N,1-(y+h-2)/N,(x+w-2)/N,1-(y+2)/N],w=wm,h=hm)
        return S,it
    write('gate',*sheet([('blind3',hanging(1.86,.79,1095,3),0,0,1.86,.79),('blind2',hanging(2.11,.79,965,2),0,900,2.11,.79)]),.62)
    if len(sys.argv)>1 and 'notice' in sys.argv: a=notice(.95,.56,2000); S=np.zeros((2048,2048,3)); S[:a.shape[0],:a.shape[1]]=a; write('notice',S,dict(notice=dict(uv=[2/2048,1-(a.shape[0]-2)/2048,(a.shape[1]-2)/2048,1-2/2048],w=.95,h=.56)),.5); sys.exit()
    write('gate_cloth',*sheet([('plain',cloth(.62,1.12,1500,False,r=.215),0,0,.62,1.12),('crest',cloth(.62,1.12,1500,True,r=.215),1000,0,.62,1.12)]),.85)
