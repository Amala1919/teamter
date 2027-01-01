"""Brush lettering for the torii: sheet `honou` (the signs for 'offered') and sheet `donor` (30 pairs: date | giver). All givers are invented. Font: Yuji Boku (SIL OFL 1.1)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fi import *; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter,map_coordinates
FONTS=[WORK+'/font/%s-Regular.ttf'%n for n in ('YujiBoku','YujiSyuku','YujiMai')]; FONT=next(p for p in (WORK+'/font/YujiBoku-Regular.ttf',HERE+'/../work/rolling-houses/font/YujiBoku-Regular.ttf') if os.path.exists(p)); R=np.random.default_rng(11)
K=3      # letters are drawn K times larger, then brought down
def _down(a): h,w=a.shape[:2]; return a.reshape(h//K,K,w//K,K,*a.shape[2:]).mean((1,3))
def carve(im,px,seed,size,grow=.016,age=0.):
    """a printed letter becomes one cut by hand: strokes full and smooth with soft ends, cut to a V whose two slopes meet in a clean line, lacquered black.
    im K times larger than the result, px = metres per pixel of the result, size = height of a letter (m), age 0..1 = lacquer gone. Returns colour and edge distance (RGBA), normal, roughness"""
    from scipy.ndimage import distance_transform_edt as edt
    p=px/K; r=np.random.default_rng(seed); a=np.asarray(im,'f4')/255; h,w=a.shape; n=lambda m:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,(h//4+1,w//4+1)).astype('f4'),m/p/4))
    from scipy.ndimage import zoom; N=lambda m:zoom(n(m),4,order=1)[:h,:w]
    Y,X=np.mgrid[0:h,0:w].astype('f4'); a=map_coordinates(a,[Y+N(size*.22)*size*.006/p,X+N(size*.22)*size*.006/p],order=1); sd=edt(a>.5)-edt(a<=.5); sd=gaussian_filter(sd.astype('f4'),size*.010/p)+size*grow/p; m=sd>0; d=(edt(m)-edt(~m)).astype('f4')*p      # metres to the edge, inside positive
    steep=.78+.10*N(size*.5); z=-np.maximum(d,0)*steep; z=-.0075*np.tanh(-z/.0075); z=gaussian_filter(z,.9)+.00004*N(.0013)*m      # knife marks
    gy,gx=np.gradient(z,p); nn=np.dstack([-gx,gy,np.ones_like(z)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    chip=N(.0028)+.65*N(.0012)+.45*N(.014)+.9*N(.09); lost=np.clip((chip-(4.4-1.7*age))*6,0,1)*m; wear=np.clip((N(.0022)+.6*N(.02)-(1.9-1.0*age))*2.5,0,1); rim=np.clip(1-np.abs(d+.00035)/.00055,0,1)*wear*(~m); top=np.clip(1-d/.0008,0,1)*wear*m
    c=np.empty((h,w,3),'f4'); c[:]=np.array([.0062,.0058,.0060],'f4')*(1+.25*age*(2+N(.03)))[...,None]; c+=np.array([.030,.027,.023],'f4')*(age*np.clip(.5+.5*N(.008),0,1)*.55)[...,None]
    for q,k in ((top*.75,(.52,.17,.055)),(lost*.9,(.33,.155,.070))): c=c*(1-q[...,None])+np.array(k,'f4')*q[...,None]
    c=np.where(m[...,None],c,np.array([.74,.27,.085],'f4')); al=np.maximum(d,np.where(rim>.35,.0004-np.abs(d+.0004),-1)); al=np.clip(.5+al/px/8,0,1); ro=np.clip(.135+.035*N(.006)+.18*age+.35*np.maximum(lost,top*.6),.1,.9)
    c=_down(c); c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); nn=_down(nn); nn/=np.linalg.norm(nn,axis=2,keepdims=True); u=lambda x:(np.clip(x,0,1)*255+.5).astype('u1'); return np.dstack([u(c),u(_down(al))]),u(nn*.5+.5),u(_down(ro))
def glyph(c,px,size=.9):
    f=ImageFont.truetype(FONT,int(px*size)); im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[0]-b[2])/2,(px-b[1]-b[3])/2),c,font=f,fill=255); return im
def hand(g,r,weight=0.):
    """no sign is cut twice alike: a little wider or taller, tilted, its strokes drawn out or squeezed, fuller or thinner"""
    a=np.asarray(g,'f4')/255; h,w=a.shape; Y,X=np.mgrid[0:h,0:w].astype('f4'); y,x=(Y-h/2)/h,(X-w/2)/w; n=lambda m:(lambda q:q/max(q.std(),1e-6))(gaussian_filter(r.normal(0,1,(h//6+2,w//6+2)).astype('f4'),m/6,mode='reflect')); from scipy.ndimage import zoom; N=lambda m:zoom(n(m),(h/(h//6+2),w/(w//6+2)),order=1)[:h,:w]
    sx,sy=1+r.normal(0,.045),1+r.normal(0,.045); t=np.radians(r.normal(0,1.5)); k=r.normal(-.02,.03); l=r.normal(0,.05); U=(x*(1+l*y*2)*sx+np.sin(t)*y)*w+w/2+N(w*.16)*w*.011+r.normal(0,.010)*w; V=(y*sy-np.sin(t)*x+k*x)*h+h/2+N(w*.16)*w*.011
    a=map_coordinates(a,[V,U],order=1); q=.57+np.clip(r.normal(-weight,.05),-.16,.16); return Image.fromarray((np.clip((gaussian_filter(a,w*.014)-q)*5+.5,0,1)*255).astype('u1'))
def column(s,w,h,top=0.,size=None,bottom=None,seed=0):
    """letters one under the other, as wide as the column allows; '|' makes a small gap, lower case marks small letters: {..}"""
    h,w,top=int(h)*K,w*K,top*K; size=size and size*K; im=Image.new('L',(w,h)); items=[]; small=False
    for c in s:
        if c=='{': small=True
        elif c=='}': small=False
        else: items.append((c,small))
    H=sum(.35 if c=='|' else .70 if sm else 1. for c,sm in items); px=min(size or w*.92,(h-top)/H*1.); y=top if not bottom else h-H*px
    r=np.random.default_rng(seed); wg=r.normal(0,.045); drift=r.normal(0,.03)
    for c,sm in items:
        if c=='|': y+=px*.35*r.uniform(.8,1.2); continue
        k=.70 if sm else 1.; g=hand(glyph(c,int(px*k*1.12),.88),r,wg); im.paste(255,(int((w-g.width)/2+r.normal(0,px*.022)+drift*px*(y/h-.5)),int(y-px*k*.06+r.normal(0,px*.018))),g); y+=px*k*(1+r.normal(0,.018))
    return im,px/K
DATE=[e+y+'年'+m for e,ys in (('平成',('四','七','九','十一','十三','十五','十六','十七','十八','十九','二十','二十一','二十二','二十三','二十四','二十五','二十六','二十七','二十八','二十九','三十')),('令和',('元','二','三','四','五','六','七','八')),('昭和',('五十八','六十二'))) for y in ys for m in ((R.choice(['一月','二月','三月','四月','五月','六月','七月','八月','九月','十月','十一月','十二月','初午'],p=[.08]*12+[.04])),)]
# ---- givers: real towns, everything else (quarters, houses, people) is invented
CITY='京都市伏見区 京都市山科区 大阪市西区 堺市西区 東京都足立区 東京都大田区 名古屋市熱田区 神戸市長田区 北九州市小倉北区 広島県安芸郡 静岡県菊川市 岐阜市 一宮市 寝屋川市 愛媛県四国中央市 奈良県橿原市 和歌山県御坊市 滋賀県草津市 福岡市博多区 岡山県倉敷市 横浜市鶴見区 札幌市東区 金沢市 新潟市中央区 仙台市青葉区 高松市 姫路市 豊田市 東大阪市 尼崎市'.split()
TOWN='朱鷺町 雲井浜 霧ヶ谷 月見原 千歳森 鈴懸町 灯台前 花筏 北雁木 南白浜 風待町 露草 星ヶ辻 梅ヶ枝町 雁ノ洲 松籟町'.split(); NO='一 二 三 四 五 六 七 八 九 十 十一 十二 十四 十六 二十 二十三'.split()
FIRM='ともしび堂 朝霧海運 露草製菓 星合建具 水無瀬電気 しののめ商店 月瀬醸造 北斗灯器 千羽染物 潮見坂倉庫 霞台印刷 鹿鳴木工所 みかさ農園 青葉谷工務店 鳴海川刃物 ほしみ水産 雪椿酒造 白樺精機 播磨灯瓦 雲母坂織物 遠音楽器 あさなぎ建設 花背興業 宵待プロパン 八重垣工業 波留間測量設計 梛ノ木不動産 ヒノデ化成 カナリヤ電機 トキワ運輸 みなとや製麺 アサヒナ鋼材 サンライト工芸 つきみ観光'.split()
SUR='雨森 霜鳥 卯月野 花咲 東雲 水無瀬 早乙女 鈴懸 月岡 朝比奈 稲葉 若狭 榊原 橘 葛城 篠宮 梶原 望月 有馬 大庭 三枝 宇佐見 本庄 近江 深草'.split(); GIV='健一 千尋 明 直美 昭夫 和子 誠二 洋子 進 恵美 武 幸子 一郎 政子 浩 勝巳 正孝 絹江 慎太郎 秋光 貞夫 悦子 利夫 義昭 久美'.split(); TITLE=('代表取締役','代表取締役','取締役社長','税理士','会長','店主')
def giver(k):
    r=np.random.default_rng(700+k); c=lambda l:str(l[int(r.integers(len(l)))]); town=CITY[k%len(CITY)]+(c(TOWN)+(c(NO)+('ノ' if r.random()<.5 else '番')+c(NO)+('' if r.random()<.5 else '号') if r.random()<.6 else '') if r.random()<.75 else ''); town=town.replace('番'+'号','番')
    firm=c(FIRM); f=r.random(); firm=('株式会社'+firm if f<.35 else firm+'㈱' if f<.5 else '㈲'+firm if f<.65 else '有限会社'+firm if f<.75 else firm); name=c(SUR)+c(GIV); q=r.random()
    return '{'+town+'}|'+(firm+'|{'+c(TITLE)+'}|'+name if q<.30 else firm+'|'+name if q<.55 else firm if q<.75 else name if q<.9 else name+'・'+c(GIV))
if __name__=='__main__':
    def sheet(name,S,NM,RO): Image.fromarray(S).save(TEX+'/sign_%s.png'%name,compress_level=4); Image.fromarray(NM).save(TEX+'/sign_%s_n.png'%name,compress_level=4); Image.fromarray(RO).save(TEX+'/sign_%s_r.png'%name,compress_level=4)
    blank=lambda h,w:(np.zeros((h,w,4),'u1'),np.full((h,w,3),(128,128,255),'u1'),np.full((h,w),50,'u1')); N=512; S,NM,RO=blank(2*N,4*N); it={}
    for j,(c,k) in enumerate((('奉','ho'),('納','no'))):
        for i in range(4): q=np.s_[j*N:(j+1)*N,i*N:(i+1)*N]; S[q],NM[q],RO[q]=carve(glyph(c,N*K,.90),.2/N,j*10+i,.18,.008,(0,.2,.1,.6)[i]); it['%s_%d'%(k,i)]=dict(uv=[i/4,1-(j+1)/2,(i+1)/4,1-j/2],w=.2,h=.2)
    sheet('honou',S,NM,RO); nc,nr=12,5; w,h=192,1344; S,NM,RO=blank(nr*h,nc*2*w)
    for k in range(nc*nr):
        c,r=k%nc,k//nc; y=(nr-1-r)*h; globals()['FONT']=FONTS[[0,1,0,2,0][k%5]]; a,pa=column(DATE[(k*7)%len(DATE)]+('吉日' if k%9 else '{二十五日}')+'|'*int(k%3==0)+'建之',w,h*.90,12,w*(.66+.10*((k*5)%4)/3),seed=3000+k); q=giver(k); b,pb=column(q,w,h,12,w*(.60+.32*((k*3)%5)/4),seed=4000+k); age=(0,.1,.3,.05,0,.8,.15,.4,0,.2,.55)[k%11]
        for x,(im,p) in enumerate(((a,pa),(b,pb))): C,M_,Q=carve(im,.14/w,100+2*k+x,p*.14/w,.009,age); v=np.s_[y:y+C.shape[0],(2*c+x)*w:(2*c+x+1)*w]; S[v],NM[v],RO[v]=C,M_,Q
        print(k,end=' ',flush=True)
    sheet('donor',S,NM,RO)
    f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J['honou']=dict(file='sign_honou.png',n='sign_honou_n.png',r='sign_honou_r.png',sdf=1,px=[4*N,2*N],items=it,alpha=True,rough=.2); J['donor']=dict(file='sign_donor.png',n='sign_donor_n.png',r='sign_donor_r.png',sdf=1,px=[nc*2*w,nr*h],items={'date':dict(uv=[0,0,.5,1],w=.14,h=.98),'giver':dict(uv=[.5,0,1,1],w=.14,h=.98)},alpha=True,strips=[nc,nr],rough=.2); json.dump(J,open(f+'.tmp','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp',f)
