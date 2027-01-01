"""Printed sheet of the approach (tex/sign_approach.png): notices, shop curtains, boards, barrel wraps. All words are invented or general (稲荷, 御手水, 授与所); no real shop or brand"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter as G
FD=next(p for p in (WORK+'/font',HERE+'/../work/rolling-houses/font') if os.path.exists(p+'/YujiBoku-Regular.ttf')); BOKU,SYU=FD+'/YujiBoku-Regular.ttf',FD+'/YujiSyuku-Regular.ttf'
N=4096; S=Image.new('RGBA',(N,N),(0,0,0,0)); IT={}; R=RNG(7); lin=lambda c:tuple(int(255*min(1,x)**(1/2.2)) for x in c)
def paper(w,h,c,var=.03,seed=0,soft=(60,8,1.2)):
    r=RNG(seed); n=sum((lambda q:q/q.std())(G(r.normal(0,1,(h,w)),s))*k for s,k in zip(soft,(.6,.35,.3))); return Image.fromarray((np.clip(A(*c)*(1+var*n[...,None]),0,1)*255).astype('u1'),'RGB').convert('RGBA')
def col(d,x,y,s,size,c,font=SYU,pitch=1.06):
    f=ImageFont.truetype(font,size)
    for ch in s:
        if ch==' ': y+=size*.5; continue
        b=d.textbbox((0,0),ch,font=f); r=ch in 'ー〜'; d.text((x-(b[0]+b[2])/2,y+(size-b[1]-b[3])/2),ch if not r else '|',font=f,fill=c); y+=size*pitch
    return y
def line(d,x,y,s,size,c,font=SYU): f=ImageFont.truetype(font,size); b=d.textbbox((0,0),s,font=f); d.text((x-(b[0]+b[2])/2,y-b[1]),s,font=f,fill=c)
def put(name,im,x,y,w,h): S.paste(im,(x,y)); g=2; IT[name]=dict(uv=[(x+g)/N,1-(y+im.size[1]-g)/N,(x+im.size[0]-g)/N,1-(y+g)/N],w=w,h=h)
INK=(22,20,20,255)
# 1 the long notice by the stairs: pale wood, ink columns
im=paper(900,760,(.86,.80,.66),.03,1); d=ImageDraw.Draw(im); col(d,835,50,'楼門御由緒',62,INK); T=('古くよりこの山の麓に 稲荷の大神を','お祀りし 五穀の実りと暮らしの安らぎを','願う人々の道がここに始まります','朱の色は 生命と豊穣をあらわし','門の左右には 鍵と玉をくわえた','御使いの狐が参る人を迎えます','石段は静かにお上がりください')
for i,t in enumerate(T): col(d,735-i*92,64,t,33,INK,pitch=1.05)
put('notice_gate',im,0,0,.90,.76)
# 2 how to wash the hands
im=paper(1100,560,(.93,.93,.90),.015,2); d=ImageDraw.Draw(im); line(d,550,28,'御手水のつかいかた',62,INK); W=('ひだり','みぎ','くち','ひしゃく')
for i,t in enumerate(W):
    x=150+i*266; d.ellipse((x-96,150,x+96,342),outline=(40,70,110,255),width=5); d.arc((x-58,210,x+30,300),0,180,fill=(40,70,110,255),width=9); d.line((x+30,255,x+82,200),fill=(40,70,110,255),width=8); [d.line((x-44+k*26,312,x-50+k*26,330),fill=(70,130,190,255),width=5) for k in range(4)]; line(d,x,372,'一二三四'[i],46,(190,40,25,255)); line(d,x,436,t,46,INK)
put('notice_water',im,920,0,1.10,.56)
# 3 four small boards: tablets, rules, way
for i,(t,c,k) in enumerate((('右側通行',(.93,.92,.88),INK),('順路',(.86,.80,.66),INK),('足元注意',(.93,.92,.88),(190,35,20,255)),('火気厳禁',(.90,.88,.84),(190,35,20,255)))): im=paper(300,620,c,.02,10+i); d=ImageDraw.Draw(im); col(d,150,40,t,118,k,BOKU); put('small_%d'%i,im,2040+i*310,0,.30,.62)
# 4 curtains of the shops: dyed cloth in three panels
def noren(t,c,ci,seed,w=1500,h=560):
    im=paper(w,h,c,.05,seed,(30,5,.8)); d=ImageDraw.Draw(im); n=len(t); s=int(min(h*.56,w/n*.62)); [line(d,w*(i+.5)/n,(h-s)*.52,ch,s,ci,BOKU) for i,ch in enumerate(t)]; [d.line((w*k/3,h*.16,w*k/3,h),fill=(0,0,0,110),width=5) for k in (1,2)]; return im
for i,(t,c,ci) in enumerate((('きつね庵',(.07,.09,.22),(238,234,222,255)),('稲穂茶屋',(.52,.05,.03),(240,234,220,255)),('福玉堂',(.72,.66,.52),(40,28,20,255)),('朱の道',(.10,.20,.15),(238,234,222,255)))): put('noren_%d'%i,noren(t,c,ci,20+i),(i%2)*1510,780+(i//2)*570,1.80,.67)
# 5 long boards over the shop fronts
for i,(t,c,ci) in enumerate((('稲 荷 土 産  きつね庵',(.34,.20,.11),(238,214,160,255)),('甘酒  抹茶  稲穂茶屋',(.30,.17,.09),(245,240,228,255)),('御守  御札  授与所',(.88,.84,.74),INK),('手焼き  狐せんべい',(.42,.26,.14),(30,22,18,255)))): im=paper(2000,250,c,.09,30+i,(3,40,.7)); d=ImageDraw.Draw(im); line(d,1000,42,t,150,ci,BOKU); d.rectangle((6,6,1993,243),outline=(20,14,10,255),width=8); put('board_%d'%i,im,0,1930+i*260,3.2,.40)
# 6 barrels of rice wine, straw cloth with a printed front
def barrel(t,c1,c2,seed):
    im=paper(760,600,(.90,.87,.78),.03,seed); a=np.asarray(im,float).copy(); X=np.arange(760); a[...,:3]*=(1+.05*np.sin(X*2*np.pi/7.)[None,:,None]); im=Image.fromarray(a.clip(0,255).astype('u1'),'RGBA'); d=ImageDraw.Draw(im); [d.ellipse((x-r,y-r,x+r,y+r),fill=c1) for x,y,r in ((130,150,70),(640,160,86),(90,470,60),(680,470,64))]; [d.polygon([(x,y-40),(x+36,y+30),(x-36,y+30)],fill=c2) for x,y in ((130,150),(640,160))]; d.rectangle((268,40,492,560),fill=(244,240,228,255),outline=c1,width=9); s=150 if len(t)==3 else 118; col(d,380,62,t,s,INK,BOKU,1.04); return im
for i,(t,c1,c2) in enumerate((('稲穂鈴',(176,30,22,255),(232,190,70,255)),('三ツ狐',(28,60,110,255),(230,226,214,255)),('朱の舞',(190,60,24,255),(40,90,60,255)),('福の玉',(30,96,62,255),(226,180,60,255)))): put('barrel_%d'%i,barrel(t,c1,c2,40+i),2020+(i%2)*770,1930+(i//2)*610,.57,.45)
# 7 car park, paper lantern front, tablet
im=paper(520,520,(.05,.16,.42),.02,50); d=ImageDraw.Draw(im); line(d,260,70,'P',330,(244,244,244,255)); line(d,260,410,'参拝者駐車場',70,(244,244,244,255)); put('parking',im,3040,780,.50,.50)
for i,t in enumerate(('稲荷','茶','福')): im=paper(300,420,(.93,.88,.76),.02,60+i); d=ImageDraw.Draw(im); s=130 if len(t)>1 else 210; col(d,150,(420-len(t)*s*1.05)/2,t,s,(178,34,20,255),BOKU); put('lamp_%d'%i,im,3040+i*310,1320,.24,.34)
im=paper(900,300,(.70,.42,.16),.07,70,(3,40,.7)); d=ImageDraw.Draw(im); line(d,450,60,'車祓所 この奥',104,INK,BOKU); d.line((640,230,800,230),fill=INK,width=12); d.polygon([(800,205),(850,230),(800,255)],fill=INK); put('way_board',im,0,3000,1.2,.40)
if __name__=='__main__':
    S.save(TEX+'/sign_approach.png',compress_level=5); f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; J['approach']=dict(file='sign_approach.png',px=[N,N],items=IT,alpha=False,rough=.68); json.dump(J,open(f+'.tmp_a','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp_a',f); print('sheet approach',list(IT))
    if len(sys.argv)>1: b=Image.new('RGB',S.size,(120,120,120)); b.paste(S,(0,0),S); b.resize((1400,1400),3).save(sys.argv[1])
