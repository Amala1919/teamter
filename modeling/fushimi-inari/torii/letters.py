"""Brush lettering for the torii: sheet `honou` (the signs for 'offered') and sheet `donor` (30 pairs: date | giver). All givers are invented. Font: Yuji Boku (SIL OFL 1.1)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fi import *; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter,map_coordinates
FONT=next(p for p in (WORK+'/font/YujiBoku-Regular.ttf',HERE+'/../work/rolling-houses/font/YujiBoku-Regular.ttf') if os.path.exists(p)); R=np.random.default_rng(11)
def brush(im,seed,amount=1.):
    """a printed letter becomes a painted one: the outline wanders, thin places dry out"""
    a=np.asarray(im,float)/255; h,w=a.shape; r=np.random.default_rng(seed); n=lambda s:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,(h,w)),s)); Y,X=np.mgrid[0:h,0:w].astype(float); k=w/512*amount
    a=map_coordinates(a,[Y+n(w*.03)*3.2*k+n(w*.006)*1.1*k,X+n(w*.03)*3.2*k+n(w*.006)*1.1*k],order=1); a=gaussian_filter(a,2.6*w/512); hair=gaussian_filter(r.normal(0,1,(h,w)),(w*.03,w*.0022)); hair/=hair.std(); body=gaussian_filter(a,w*.012); a=a*(1-np.clip((hair-1.25)*.9,0,.85)*(body<.93)); return np.clip((a-.20)*4.,0,1)
def cut(al,px,name,slope=.75,deep=.0045):
    """normals of letters that are cut into the wood with a knife (a valley along the middle of every stroke) and filled with lacquer"""
    from scipy.ndimage import distance_transform_edt
    d=np.minimum(distance_transform_edt(al>110)*px*slope,deep); d=-gaussian_filter(d,.9); gy,gx=np.gradient(d,px); n=unit(np.dstack([-gx,gy,np.ones_like(d)])); Image.fromarray(((n*.5+.5)*255+.5).astype('u1')).save(TEX+'/sign_%s_n.png'%name,compress_level=4)
def glyph(c,px,size=.9):
    f=ImageFont.truetype(FONT,int(px*size)); im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[0]-b[2])/2,(px-b[1]-b[3])/2),c,font=f,fill=255); return im
def column(s,w,h,top=0.,size=None,bottom=None):
    """letters one under the other, as wide as the column allows; '|' makes a small gap, lower case marks small letters: {..}"""
    im=Image.new('L',(w,h)); items=[]; small=False
    for c in s:
        if c=='{': small=True
        elif c=='}': small=False
        else: items.append((c,small))
    H=sum(.35 if c=='|' else .70 if sm else 1. for c,sm in items); px=min(size or w*.92,(h-top)/H*1.); y=top if not bottom else h-H*px
    for c,sm in items:
        if c=='|': y+=px*.35; continue
        k=.70 if sm else 1.; g=glyph(c,int(px*k*1.12),.88); im.paste(255,(int((w-g.width)/2+R.normal(0,px*.012)),int(y-px*k*.06)),g); y+=px*k
    return im
DATE=['昭和五十八年三月','平成四年十一月','平成九年二月','平成十五年初午','平成十九年十月','平成二十二年五月','平成二十六年九月','平成三十年一月','令和元年十一月','令和三年四月','令和四年初午','令和五年八月','令和六年十二月','令和七年三月','令和八年五月']
GIVER=['{京都市}|雲母坂織物工房','{大阪府}|株式会社ともしび堂','{東京都}|朝霧海運合資会社','{神戸市}|露草製菓株式会社','{名古屋市}|星合建具製作所','{滋賀県}|有限会社水無瀬電気','{福岡県}|株式会社しののめ商店','{岡山県}|月瀬醸造元','{札幌市}|北斗灯器株式会社','{金沢市}|千羽染物店','{広島県}|株式会社潮見坂倉庫','{横浜市}|霞台印刷株式会社','{奈良県}|鹿鳴木工所','{和歌山県}|有限会社みかさ農園','{仙台市}|青葉谷工務店','{京都市}|霜鳥|千尋','{大阪市}|卯月野|健','{堺市}|鳴海川刃物製作所','{三重県}|株式会社ほしみ水産','{愛媛県}|柑橘園|たちばな屋','{新潟県}|雪椿酒造株式会社','{長野県}|株式会社白樺精機','{兵庫県}|播磨灯瓦工業所','{東大阪市}|株式会社ねじのひまわり','{福井県}|越前谷眼鏡店','{静岡県}|茶舗|みどり野','{香川県}|株式会社なぎさ製麺','{熊本県}|火の国屋旅館','{埼玉県}|有限会社風見運送','{京都市}|石畳町|喫茶すずらん']
if __name__=='__main__':
    ink=lambda a,c=(16,14,14):np.dstack([np.broadcast_to(np.array(c,'u1'),(*a.shape,3)),(a*255).astype('u1')])
    N=512; S=np.zeros((2*N,4*N,4),'u1'); it={}
    for j,(c,k) in enumerate((('奉','ho'),('納','no'))):
        for i in range(4): S[j*N:(j+1)*N,i*N:(i+1)*N]=ink(brush(glyph(c,N,.94),j*10+i)); it['%s_%d'%(k,i)]=dict(uv=[i/4,1-(j+1)/2,(i+1)/4,1-j/2],w=.2,h=.2)
    Image.fromarray(S).save(TEX+'/sign_honou.png'); cut(S[...,3],.2/N,'honou'); nc,nr=10,3; w,h=256,1792; S=np.zeros((nr*h,nc*2*w,4),'u1')
    for k in range(30):
        c,r=k%nc,k//nc; y=(nr-1-r)*h; a=column(DATE[(k*7)%15]+'|吉日|建之',w,h,30,w*.72); b=column(GIVER[k],w,h,30,w*.92)
        for x,q in ((0,a),(1,b)): S[y:y+h,(2*c+x)*w:(2*c+x+1)*w]=ink(brush(q,100+2*k+x,1.3))
    Image.fromarray(S).save(TEX+'/sign_donor.png',optimize=False,compress_level=4); cut(S[...,3],.14/w,'donor')
    f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J['honou']=dict(file='sign_honou.png',n='sign_honou_n.png',px=[4*N,2*N],items=it,alpha=True,rough=.22); J['donor']=dict(file='sign_donor.png',px=[nc*2*w,nr*h],items={'date':dict(uv=[0,0,.5,1],w=.14,h=.98),'giver':dict(uv=[.5,0,1,1],w=.14,h=.98)},n='sign_donor_n.png',alpha=True,strips=[nc,nr],rough=.22); json.dump(J,open(f,'w'),ensure_ascii=False,indent=0)
    Image.fromarray(np.where(S[...,3:]>0,(255-S[...,3:]).astype('u1'),np.uint8(255)).repeat(3,2)).resize((1280,1344),Image.LANCZOS).save('/tmp/claude-0/s/212887458467/scratchpad/fi/donor.png') if os.path.isdir('/tmp/claude-0/s/212887458467/scratchpad/fi') else None
