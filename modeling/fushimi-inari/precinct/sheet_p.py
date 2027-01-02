"""Printed sheet of the upper precinct (tex/sign_precinct.png): boards at the weighing stones, picture map, notices, price cards, plaque. Wording is our own; names and prices are invented"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_+'/approach',H_]; from common import *
from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter as G
FD=next(p for p in (WORK+'/font',HERE+'/../work/rolling-houses/font') if os.path.exists(p+'/YujiBoku-Regular.ttf')); BOKU,SYU=FD+'/YujiBoku-Regular.ttf',FD+'/YujiSyuku-Regular.ttf'
N=4096; S=Image.new('RGBA',(N,N),(0,0,0,0)); IT={}; INK=(24,21,20,255); pen=[0,0,0]
def paper(w,h,c,var=.03,seed=0,soft=(60,8,1.2),grain=0.):
    r=RNG(seed); n=sum((lambda q:q/q.std())(G(r.normal(0,1,(h,w)),s))*k for s,k in zip(soft,(.6,.35,.3))); g=0
    if grain: g=(lambda q:q/q.std())(G(r.normal(0,1,(h,w)),(70,1.6)))*grain+(lambda q:q/q.std())(G(r.normal(0,1,(h,w)),(160,9)))*grain*.8
    return Image.fromarray((np.clip(A(*c)*(1+(var*n+g)[...,None]),0,1)*255).astype('u1'),'RGB').convert('RGBA')
def stain(im,seed):
    """rain has run down from the little roof and along the edges: brown clouds, grey lower end"""
    a=np.asarray(im,float)/255; h,w=a.shape[:2]; r=RNG(seed+50); n=G(r.normal(0,1,(h,w)),(w*.10,w*.016)); n/=n.std(); b=G(r.normal(0,1,(h,w)),w*.09); b/=b.std(); y=np.arange(h)[:,None]/h; x=np.abs(np.arange(w)[None]/w-.5)*2; k=np.clip((.34-y)/.34+.35*n+.3*b-.15,0,1)*.55+np.clip((x-.86)/.14,0,1)*.35; k=np.clip(k,0,.8)[...,None]; a[...,:3]=a[...,:3]*(1-k)+a[...,:3]*A(.62,.44,.28)*k; g=np.clip((y-.72)/.28+.3*b,0,1)[...,None]*.35; a[...,:3]=a[...,:3]*(1-g)+A(.55,.53,.49)*g; return Image.fromarray((a.clip(0,1)*255).astype('u1'))
def col(d,x,y,s,size,c,font=SYU,pitch=1.06):
    f=ImageFont.truetype(font,size)
    for ch in s:
        if ch in ' 　': y+=size*.5; continue
        b=d.textbbox((0,0),ch,font=f); r=ch in 'ー〜'; d.text((x-(b[0]+b[2])/2,y+(size-b[1]-b[3])/2),ch if not r else '|',font=f,fill=c); y+=size*pitch
    return y
def line(d,x,y,s,size,c,font=SYU): f=ImageFont.truetype(font,size); b=d.textbbox((0,0),s,font=f); d.text((x-(b[0]+b[2])/2,y-b[1]),s,font=f,fill=c)
def put(name,im,w,h):
    x,y,hh=pen
    if x+im.size[0]>N: x,y,hh=0,y+hh+6,0
    S.paste(im,(x,y)); g=2; IT[name]=dict(uv=[(x+g)/N,1-(y+im.size[1]-g)/N,(x+im.size[0]-g)/N,1-(y+g)/N],w=w,h=h); pen[:]=[x+im.size[0]+6,y,max(hh,im.size[1])]
def cols(d,x,y,T,size,step,c=INK,font=SYU,pitch=1.05):
    for i,t in enumerate(T): col(d,x-i*step,y,t,size,c,font,pitch)
OLD_=(.72,.62,.48); NEW_=(.84,.72,.54)
# boards at the weighing stones
im=stain(paper(760,900,(.78,.69,.58),.05,1,grain=.07),1); d=ImageDraw.Draw(im); col(d,660,150,'おもかる石',98,INK,BOKU); cols(d,530,70,('願いごとを心に念じ','石燈籠の上の珠を','そっと持ち上げてください','思ったより軽ければ','願いは近く','重ければ　まだ先と','いわれています'),58,72); put('omo_long',im,.66,.78)
im=stain(paper(300,420,(.52,.37,.22),.05,2,grain=.10),2); d=ImageDraw.Draw(im); col(d,150,36,'おもかる石',66,INK,BOKU); put('omo_small',im,.30,.42)
im=paper(300,380,(.95,.95,.94),.01,3); d=ImageDraw.Draw(im); line(d,150,30,'おもかる石',44,INK); [line(d,150,110+i*44,t,25,INK) for i,t in enumerate(('Make a wish,','then lift the stone.','Light: it may come true.','Heavy: be patient.'))]; d.ellipse((120,300,180,352),outline=INK,width=5); put('omo_paper',im,.24,.30)
# picture map: hills, clouds, red rows; no real lettering of a maker
W,Hh=1100,1560; X,Y=np.meshgrid(np.arange(W),np.arange(Hh)); sky=np.stack([.70+.16*Y/Hh,.86-.04*Y/Hh,.90-.16*Y/Hh],-1); r=RNG(4); a=sky.copy()
for k in range(7):
    b=Hh*(.26+.115*k); ph=r.uniform(0,6.28,3); e=b+70*np.sin(X/210.+ph[0])+34*np.sin(X/95.+ph[1])+12*np.sin(X/33.+ph[2]); c=A(.36,.66,.62)*(1-k/7.)+A(.20,.47,.30)*(k/7.); m=Y>e; a[m]=c*(1+.10*np.sin(X[m]/17.+k)*.3+.05*np.sin(Y[m]/9.)*.5)[:,None]; fr=(Y>e-9)&(Y<e+2); a[fr]=(.95,.96,.93)
im=Image.fromarray((a.clip(0,1)*255).astype('u1'),'RGB').convert('RGBA'); d=ImageDraw.Draw(im)
for k in range(9): x,y=r.uniform(40,W-260),r.uniform(60,Hh-260); [d.ellipse((x+i*46,y+abs(i-2)*9,x+i*46+96,y+58+abs(i-2)*3),fill=(246,248,246,255)) for i in range(5)]
pth=[(W*.50,Hh*.93),(W*.44,Hh*.84),(W*.56,Hh*.74),(W*.47,Hh*.63),(W*.62,Hh*.52),(W*.40,Hh*.43),(W*.54,Hh*.32),(W*.50,Hh*.21)]; d.line(pth,fill=(238,222,184,255),width=26,joint='curve')
for (x0,y0),(x1,y1) in zip(pth[:-1],pth[1:]):
    for t in np.linspace(.1,.9,7): x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; d.line((x-19,y-30,x+19,y-30),fill=(206,62,26,255),width=8); d.line((x-15,y-20,x+15,y-20),fill=(206,62,26,255),width=5); d.line((x-13,y-30,x-13,y+8),fill=(206,62,26,255),width=6); d.line((x+13,y-30,x+13,y+8),fill=(206,62,26,255),width=6)
for (x,y),t in zip(pth[::1],('楼門','本殿','二股','奥社','池','三ツ辻','四ツ辻','一ノ峰')): d.rounded_rectangle((x+46,y-30,x+74+len(t)*34,y+18),8,fill=(250,249,243,255),outline=(70,60,50,255),width=3); f=ImageFont.truetype(SYU,32); d.text((x+58,y-28),t,font=f,fill=INK)
d.rectangle((0,0,W,118),fill=(250,249,243,255)); line(d,W/2,28,'お山めぐり案内',66,INK,BOKU); cx,cy=140,Hh-150; d.regular_polygon((cx,cy,98),8,fill=(44,30,28,255)); [line(d,cx+dx*64,cy+dy*64-17,t,34,(240,234,220,255)) for t,dx,dy in (('北',-1,0),('南',1,0),('東',0,-1),('西',0,1))]; put('map',im,1.06,1.50)
# standing notice, half red half white
im=paper(520,520,(.95,.95,.94),.01,5); d=ImageDraw.Draw(im); d.rectangle((0,0,520,190),fill=(214,66,42,255)); line(d,260,34,'奥社奉拝所',62,(250,248,244,255)); line(d,260,118,'おもかる石 ・ お山の道',36,(250,248,244,255)); [line(d,260,220+i*46,t,32,INK) for i,t in enumerate(('石段にご注意ください','火の取扱い禁止','ごみはお持ち帰りください'))]; q=RNG(6).random((13,13))>.5; [d.rectangle((208+i*8,380+j*8,215+i*8,387+j*8),fill=(214,66,42,255)) for i in range(13) for j in range(13) if q[i,j]]; put('stand',im,.42,.42)
for n,t,c,s in (('no_smoke','境内禁煙',(190,36,24,255),11),('keep_off','立入禁止',(190,36,24,255),12),('camera','防犯カメラ作動中',(24,60,120,255),13)):
    im=paper(300,420,(.96,.96,.95),.008,s); d=ImageDraw.Draw(im); d.ellipse((75,40,225,190),outline=c,width=16); d.line((98,64,202,166),fill=c,width=14); f=54 if len(t)<5 else 32; line(d,150,240,t,f,INK); d.line((40,330,260,330),fill=(150,150,150,255),width=3); line(d,150,350,'社務所',34,INK); put(n,im,.30,.42)
# cards on the tables, boards over the counter
for i,(t,p) in enumerate((('狐絵馬','五百円'),('鳥居絵馬','八百円'),('おみくじ','二百円'),('御守','八百円'),('願い串','三百円'),('ろうそく','百円'))): im=paper(420,290,(.95,.90,.78),.02,20+i); d=ImageDraw.Draw(im); d.rectangle((10,10,410,280),outline=(176,50,30,255),width=6); line(d,210,48,t,84 if len(t)<4 else 66,INK,BOKU); line(d,210,178,p,58,(176,40,24,255)); put('price_%d'%i,im,.21,.145)
for n,t,c,ci,s in (('board_ema','絵 馬  お み く じ',(.88,.84,.76),INK,31),('board_rest','休 憩 所',(.44,.27,.14),(240,232,214,255),32),('board_mamori','御 守  授 与 所',(.88,.84,.76),INK,33)): im=paper(1500,230,c,.05,s,(3,40,.7)); d=ImageDraw.Draw(im); line(d,750,46,t,130,ci,BOKU); put(n,im,1.95,.30)
# plaque of the great torii, strip on the pole, fire box
im=paper(360,640,(.13,.11,.09),.06,41,(4,30,.8)); d=ImageDraw.Draw(im); col(d,180,54,'稲荷大神',128,(222,178,86,255),BOKU); put('plaque',im,.36,.64)
im=paper(120,760,(.80,.20,.13),.03,42); d=ImageDraw.Draw(im); col(d,60,40,'火の用心　消火栓',80,(250,246,238,255)); put('fire_strip',im,.10,.63)
im=paper(620,240,(.78,.13,.08),.03,43); d=ImageDraw.Draw(im); line(d,310,52,'消 火 器',128,(250,248,244,255)); put('fire_box',im,.42,.16)
im=paper(620,240,(.93,.92,.88),.02,44); d=ImageDraw.Draw(im); line(d,310,52,'防火用水',120,(176,36,22,255),BOKU); put('fire_water',im,.34,.13)
im=paper(700,520,(.84,.78,.64),.04,45,grain=.04); d=ImageDraw.Draw(im); col(d,620,40,'お願い',84,INK,BOKU); cols(d,500,40,('この先は神域です','石垣に登らないで','ください','朱の鳥居に','触れたり もたれたり','しないでください'),44,78); put('ask',im,.70,.52)
im=paper(900,260,(.72,.46,.20),.06,46,(3,40,.7)); d=ImageDraw.Draw(im); line(d,450,66,'お山めぐり この道',104,INK,BOKU); put('way_hill',im,1.05,.30)
im=paper(900,260,(.72,.46,.20),.06,47,(3,40,.7)); d=ImageDraw.Draw(im); line(d,450,66,'千本鳥居  奥社',110,INK,BOKU); put('way_senbon',im,1.05,.30)
im=paper(300,900,(.66,.55,.40),.05,48,grain=.08); d=ImageDraw.Draw(im); col(d,150,56,'玉 山 稲 荷 社',104,INK,BOKU); put('post_tama',im,.20,.60)
im=paper(700,420,(.90,.87,.80),.03,49,grain=.03); d=ImageDraw.Draw(im); col(d,620,30,'玉山稲荷社',62,INK,BOKU); cols(d,520,34,('小さなお社ですが','古くから大切に','お守りしています','お供えは','お持ち帰りください'),38,78); put('tama_note',im,.62,.37)
if __name__=='__main__':
    print('used height',pen[1]+pen[2]); S.save(TEX+'/sign_precinct.png',compress_level=5); f=TEX+'/signs.json'; J=json.load(open(f)); J['precinct']=dict(file='sign_precinct.png',px=[N,N],items=IT,alpha=False,rough=.66); json.dump(J,open(f+'.tmp_p','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp_p',f); print('sheet precinct',list(IT))
    b=Image.new('RGB',S.size,(120,120,120)); b.paste(S,(0,0),S); b.crop((0,0,N,min(N,pen[1]+pen[2]+20))).resize((1400,int(1400*min(N,pen[1]+pen[2]+20)/N)),3).save(sys.argv[1]) if len(sys.argv)>1 else None
