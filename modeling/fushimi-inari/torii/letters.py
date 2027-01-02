"""Brush lettering for the torii: sheet `honou` (the signs for 'offered') and sheet `donor` (30 pairs: date | giver). All givers are invented. Font: Yuji Boku (SIL OFL 1.1)."""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fi import *; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter,map_coordinates
FONTS=[WORK+'/font/%s-Regular.ttf'%n for n in ('YujiBoku','YujiSyuku','YujiMai')]; FONT=next(p for p in (WORK+'/font/YujiBoku-Regular.ttf',HERE+'/../work/rolling-houses/font/YujiBoku-Regular.ttf') if os.path.exists(p)); R=np.random.default_rng(11)
K=3      # letters are drawn K times larger, then brought down
def _down(a): h,w=a.shape[:2]; return a.reshape(h//K,K,w//K,K,*a.shape[2:]).mean((1,3))
def carve(im,px,seed,size,grow=.0,age=0.,ghost=None):
    """a printed letter becomes one cut with the chisel (photographs 08, 15): every stroke is a V of two flat facets that meet in a crisp line, the edge a steep narrow rim that catches the light of the sky on its lower side; satin black, never wet.
    im K times larger than the result, px = metres per pixel of the result, size = height of a letter (m), age 0..1 = lacquer faded and gone, ghost = an older text that shows through the paint as outlines of grey filler. Returns colour and edge distance (RGBA), normal, roughness"""
    from scipy.ndimage import distance_transform_edt as edt
    p=px/K; r=np.random.default_rng(seed); a=np.asarray(im,'f4')/255; h,w=a.shape; n=lambda m:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,(h//4+1,w//4+1)).astype('f4'),max(m/p/4,.3)))
    from scipy.ndimage import zoom; N=lambda m:zoom(n(m),4,order=1)[:h,:w]
    Y,X=np.mgrid[0:h,0:w].astype('f4'); a=map_coordinates(a,[Y+N(size*.22)*size*.005/p,X+N(size*.22)*size*.005/p],order=1); sd=edt(a>.5)-edt(a<=.5); sd=gaussian_filter(sd.astype('f4'),size*.006/p)+grow/p; m=sd>0; d=(edt(m)-edt(~m)).astype('f4')*p      # metres to the edge, inside positive
    rim=max(.0009,1.2*px); di=np.maximum(d,0); z=-1.55*np.minimum(di,rim)-(.46+.05*N(size*.5))*np.maximum(di-rim,0)+.000025*N(.0016)*m; z=gaussian_filter(z,.6); gy,gx=np.gradient(z,p); nn=np.dstack([-gx,gy,np.ones_like(z)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    fl=.55*N(.0030)+.40*N(.0013)+.55*N(.014)+.75*N(.055); lost=np.clip((fl-(3.6-2.3*age))*3.5,0,1); half=np.clip((N(.10)+.30*N(.012)-(2.6-1.5*age))*3.,0,1)*(age>.55); pale=np.clip(age*1.25-.35+.25*N(.05),0,1)      # flakes, parts of letters gone, black bleached to brown-grey
    c=np.empty((h,w,3),'f4'); c[:]=np.array([.0068,.0066,.0070],'f4'); c=c*(1+.20*N(.006))[...,None].clip(.5,1.8); c=c*(1-pale[...,None]*.85)+np.array([.066,.052,.041],'f4')*(pale*.85)[...,None]; q=np.maximum(lost*.85,half*.92)[...,None]; c=c*(1-q)+np.array([.150,.062,.030],'f4')*q; ro=.42+.05*N(.008)+.20*pale+.18*q[...,0]
    al=d.copy(); nz=m
    if ghost is not None:      # filler of an older inscription: a broken grey line along its strokes, flush with the paint
        g=np.asarray(ghost,'f4')/255; g=g[:h,:w] if g.shape[0]>=h else np.pad(g,((0,h-g.shape[0]),(0,0))); gd=gaussian_filter((edt(g>.5)-edt(g<=.5)).astype('f4'),size*.02/p)*p; ln=.00085*(.7+.5*N(.006))-np.abs(gd+.0006*N(.008)); on=(N(.016)>-.35)&(d<-.0015); ln=np.where(on,ln,-1.); k=ln>-.0006; c=np.where(k[...,None],np.array([.235,.195,.155],'f4')*(1+.14*N(.0016))[...,None],c); ro=np.where(k,.66,ro); al=np.maximum(al,ln); nn=np.where(k[...,None],np.array([0,0,1],'f4'),nn)
    al=np.clip(.5+al/px/8,0,1); c=np.clip(c,0,1); c=_down(c); c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); nn=_down(nn); nn/=np.linalg.norm(nn,axis=2,keepdims=True); u=lambda x:(np.clip(x,0,1)*255+.5).astype('u1'); return np.dstack([u(c),u(_down(al))]),u(nn*.5+.5),u(_down(np.clip(ro,.25,.92)))
ERA={'昭和':1925,'平成':1988,'令和':2018}; NUM={c:i for i,c in enumerate('〇一二三四五六七八九')}
def year(d):
    """western year of a date, None when there is none"""
    if not d: return None
    y=d[2:d.index('年')]; n=1 if y=='元' else (NUM[y[0]] if y[0]!='十' else 1)*10+(NUM[y[-1]] if y[-1]!='十' else 0) if '十' in y else NUM[y]; return ERA[d[:2]]+n
def aged(d,r):
    """how worn the black is: it goes with the date, give or take a repainting"""
    y=year(d); a=.35 if y is None else np.clip((2024-y)/46,0,1); return float(np.clip(a**1.1*r.uniform(.55,1.15)+r.normal(0,.04),0,1))
def holes(c,_c={}):
    """how narrow the white inside a character is: share of its box that a fine brush would already close (0 open .. 1 dense)"""
    if (c,FONT) not in _c: from scipy.ndimage import grey_closing; g=np.asarray(glyph(c,96,.9),'f4')/255; _c[c,FONT]=float((grey_closing(g,(7,7))-g).mean()/max(g.mean(),.02))
    return _c[c,FONT]
def glyph(c,px,size=.9):
    f=ImageFont.truetype(FONT,int(px*size)); im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[0]-b[2])/2,(px-b[1]-b[3])/2),c,font=f,fill=255); return im
HAND=dict(skew=0.,wide=0.,gap=1.)      # the writer of one column: leans his letters, writes them wide or narrow, close or far apart
def writer(r): HAND.update(skew=float(r.normal(0,.055)),wide=float(r.normal(0,.055)),gap=float(r.uniform(.98,1.20)))
def hand(g,r,weight=0.,dense=.15):
    """no sign is cut twice alike: a little wider or taller, tilted, its strokes drawn out or squeezed, fuller or thinner"""
    a=np.asarray(g,'f4')/255; h,w=a.shape; Y,X=np.mgrid[0:h,0:w].astype('f4'); y,x=(Y-h/2)/h,(X-w/2)/w; n=lambda m:(lambda q:q/max(q.std(),1e-6))(gaussian_filter(r.normal(0,1,(h//6+2,w//6+2)).astype('f4'),m/6,mode='reflect')); from scipy.ndimage import zoom; N=lambda m:zoom(n(m),(h/(h//6+2),w/(w//6+2)),order=1)[:h,:w]
    sx,sy=1+HAND['wide']+r.normal(0,.045),1-.5*HAND['wide']+r.normal(0,.045); t=np.radians(r.normal(0,1.5)); k=HAND['skew']+r.normal(-.02,.03); l=r.normal(0,.05); U=(x*(1+l*y*2)*sx+np.sin(t)*y)*w+w/2+N(w*.16)*w*.011+r.normal(0,.010)*w; V=(y*sy-np.sin(t)*x+k*x)*h+h/2+N(w*.16)*w*.011
    a=map_coordinates(a,[V,U],order=1); ink=float(a.mean()); q=.50+np.clip(r.normal(-weight,.04),-.12,.12)-np.clip((.34-ink)*1.15,-.10,.26)+np.clip((dense-.15)*.62,-.05,.17); return Image.fromarray((np.clip((gaussian_filter(a,w*max(.0055,.0205-.047*dense))-q)*5+.5,0,1)*255).astype('u1'))      # open characters get the fuller brush, dense ones the finer
def column(s,w,h,top=0.,size=None,bottom=None,seed=0):
    """letters one under the other, as wide as the column allows; '|' makes a small gap, lower case marks small letters: {..}"""
    h,w,top=int(h)*K,w*K,top*K; size=size and size*K; im=Image.new('L',(w,h)); items=[]; small=False
    for c in re.findall(r'\[[^\]]*\]|.',s):      # [A/B] = two short lines beside each other in half size, A on the right is read first
        if c[0]=='[': items.append((tuple(c[1:-1].split('/')),small)); continue
        if c=='{': small=True
        elif c=='}': small=False
        else: items.append((c,small))
    two=lambda c: max(len(c[0]),len(c[1]))*.56+.10; H=max(sum(two(c) if isinstance(c,tuple) else .35 if c=='|' else (.70 if sm else 1.)*HAND['gap'] for c,sm in items),1.); px=min(size or w*.92,(h-top)/H*1.); y=top if not bottom else h-H*px
    r=np.random.default_rng(seed); wg=r.normal(.01,.125); drift=r.normal(0,.045)
    for c,sm in items:
        if isinstance(c,tuple):
            n_=max(len(c[0]),len(c[1])); hh=two(c)*px
            for side,t in ((1,c[0]),(-1,c[1])):
                st=(hh-px*.10)/max(len(t),1) if len(t)>n_*.6 else px*.56
                for j,q in enumerate(t): g=hand(glyph(q,int(px*.63),.90),r,wg,holes(q)+.12); im.paste(255,(int(w/2+side*px*.275-g.width/2+r.normal(0,px*.010)),int(y+j*st-px*.03)),g)
            y+=hh; continue
        if c=='|': y+=px*.35*r.uniform(.8,1.2); continue
        k=.70 if sm else 1.; g=hand(glyph(c,int(px*k*1.12),.88),r,wg,holes(c)+(.10 if sm else 0.)); im.paste(255,(int((w-g.width)/2+r.normal(0,px*.022)+drift*px*(y/h-.5)),int(y-px*k*.06+r.normal(0,px*.018))),g); y+=px*k*HAND['gap']*(1+r.normal(0,.018))
    return im,px/K
MON='一月 二月 三月 四月 五月 六月 七月 八月 九月 十月 十一月 十二月 初午'.split(); YEAR=[('平成',y) for y in '四 七 九 十一 十三 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五 二十六 二十七 二十八 二十九 三十 三十一'.split()]+[('令和',y) for y in '元 二 三 四 五 六 七 八'.split()]+[('昭和',y) for y in '五十三 五十八 六十二 六十三'.split()]
def dates(n,seed,last,used):
    """n different dates; 令和 begins in May 2019, 平成 ends in April of its year 31"""
    r=np.random.default_rng(seed); Y=[y for y in YEAR if y[0]!='令和' or '元二三四五六七八'.index(y[1])<last]; L=[]
    while len(L)<n:
        e,y=Y[int(r.integers(len(Y)))]; m=MON[int(r.integers(4) if (e,y)==('平成','三十一') else r.integers(4,12) if (e,y)==('令和','元') else r.choice(13,p=[.075]*12+[.10]))]; q=e+y+'年'+m
        if q not in L and (q not in used or len(used)>300): L.append(q); used.add(q)
    return L
def date_line(d,r):
    """how the date is put: most with 吉日 建之, older ones also with 建立, 吉祥日, 奉納; now and then in two short columns; a few posts bear nothing on this side"""
    old=d[:2]=='昭和'; q=r.random()
    if q<.05: return ''
    e=('吉日' if q<.74 else '吉祥日' if q<.84 else '{%s日}'%str(r.choice(['三','八','十一','十五','二十一','二十五']))); f=str(r.choice(['建之','建立','奉納','建之'],p=(.30,.45,.15,.10) if old else (.62,.10,.08,.20))); i=d.index('年')+1
    if r.random()<.10: return '[%s/%s]'%(d[:i],d[i:]+e.strip('{}'))+'|'+f
    return d+('|' if r.random()<.15 else '')+e+'|'*int(r.random()<.5)+f
# ---- givers: real towns, everything else (quarters, houses, people) is invented
CITY='京都市伏見区 京都市山科区 大阪市西区 堺市西区 東京都足立区 東京都大田区 名古屋市熱田区 神戸市長田区 北九州市小倉北区 広島県安芸郡 静岡県菊川市 岐阜市 一宮市 寝屋川市 愛媛県四国中央市 奈良県橿原市 和歌山県御坊市 滋賀県草津市 福岡市博多区 岡山県倉敷市 横浜市鶴見区 札幌市東区 金沢市 新潟市中央区 仙台市青葉区 高松市 姫路市 豊田市 東大阪市 尼崎市'.split()
TOWN='朱鷺町 雲井浜 霧ヶ谷 月見原 千歳森 鈴懸町 灯台前 花筏 北雁木 南白浜 風待町 露草 星ヶ辻 梅ヶ枝町 雁ノ洲 松籟町 西新町 本町 東町 中町 南町 栄町 緑ヶ丘 旭町 若宮町 大手町 寺町 鍛冶屋町 魚屋町 紺屋町 米屋町 瓦町 川端 堤下 上之段 下之段 北浦 南浦 中ノ島 古市 新田 池ノ内 森ノ下 山ノ根 井ノ口 天神下 桜木 松ヶ枝 竹ノ内 梅園 柳町 杉谷 藤ノ木 桐ヶ丘 栗林 桑畑'.split(); NO='一 二 三 四 五 六 七 八 九 十 十一 十二 十四 十六 二十 二十三'.split()
FIRM='ともしび堂 朝霧海運 露草製菓 星合建具 水無瀬電気 しののめ商店 月瀬醸造 北斗灯器 千羽染物 潮見坂倉庫 霞台印刷 鹿鳴木工所 みかさ農園 青葉谷工務店 鳴海川刃物 ほしみ水産 雪椿酒造 白樺精機 播磨灯瓦 雲母坂織物 遠音楽器 あさなぎ建設 花背興業 宵待プロパン 八重垣工業 波留間測量設計 梛ノ木不動産 ヒノデ化成 カナリヤ電機 トキワ運輸 みなとや製麺 アサヒナ鋼材 サンライト工芸 つきみ観光'.split()
SUF='建設 工務店 商店 産業 製作所 食品 運送 電業 鉄工 印刷 興業 工芸 米穀 石材 内装 設備工業 青果 酒店 薬局 歯科医院 不動産 製材所 塗装 精機'.split()
SUR='佐藤 鈴木 高橋 田中 伊藤 渡辺 山本 中村 小林 加藤 吉田 山田 佐々木 山口 松本 井上 木村 林 斎藤 清水 山崎 森 池田 橋本 阿部 石川 山下 中島 石井 小川 前田 岡田 長谷川 藤田 後藤 近藤 村上 遠藤 青木 坂本 斉藤 福田 太田 西村 藤井 金子 岡本 藤原 中野 三浦 原田 中川 松田 竹内 小野 田村 中山 和田 石田 森田 上田 原 内田 柴田 酒井 宮崎 横山 高木 安藤 宮本 大野 小島 谷口 今井 工藤 高田 増田 丸山 杉山 村田 大塚 新井 小山 平野 藤本 河野 上野 野口 武田 松井 千葉 菅原 岩崎 久保 木下 佐野 野村 松尾 菊地 市川 杉本 古川 大西 島田 水野 桜井 高野 渡部 吉川 山内 西田 飯田 菊池 西川 小松 北村 安田 五十嵐 川口 平田 関 中田 服部 岩田 東 土屋 川崎 福島 本田 辻 樋口 秋山 田口 永井 山中 中西 吉村 川上 石原 大橋 松岡 馬場 浜田 森本 星野 矢野 浅野 大久保 松下 吉岡 小池 野田 荒木 松浦 大谷 内藤 熊谷 黒田 尾崎 永田 川村 望月 松村 田辺 菅野 荒井 平井 堀 大島 西山 早川 栗原 広瀬 横田 石橋 岩本 萩原 片山 関口 宮田 大石 本間 須藤 高山 岡崎 小田 吉野 鎌田 伊東 上原 篠原 小西 松原 福井 古賀 大森 成田 南 小泉 内山 桑原 川島 奥村 沢田'.split()
GIV='健一 明 直美 昭夫 和子 誠 洋子 進 恵美 武 幸子 一郎 政子 浩 正 絹子 慎太郎 秋男 悦子 利夫 義昭 久美子 茂 実 清 勝 博 隆 修 豊 弘 稔 薫 昇 勇 剛 学 満 守 治 功 薫子 由美子 京子 節子 恵子 美智子 裕子 陽子 敏子 順子 文子 弘子 信子 静江 千代子 富美子 久子 君子 正子 光子 春子 孝子 良子 澄子 芳江 典子 明美 真由美 智子 直子 純子 礼子 幸一 健二 浩二 雅之 哲也 達也 和也 大輔 拓也 翔太 直樹 秀樹 俊介 康夫 正雄 義男 辰男 勝利 信夫 忠 孝 敏夫 安弘 英明 邦彦 和彦 正彦 伸一 隆志 光男 三郎 二郎 洋一 誠一 賢治 宏 晃 保 徹 聡 淳 真一 裕之 克己 晴美 美穂 香織 絵里 麻衣 里美 里香 奈緒 彩 愛 亮 翼 悟 司 哲夫 一夫 栄一 栄子 喜代子 みどり さゆり'.split()
PRE='霧ヶ谷 雁木 梅ヶ枝 有明 蛍谷 若草野 白露 山吹 浅葱 茜雲 銀杏坂 柊 桔梗屋 水鏡 遠雷 帆影 紅葉谷 篝火 綾部川 瑠璃 竹生野 北辰堂 玉響 花背 常盤野 汐入 結城野 日和 鈴虫 雲取坂 峰見 小夜川 暁町 苔清水 霞ヶ浜 鳴滝口 雪見坂 花見山下 潮路 汐見坂 灯台前 椿坂 楓ヶ丘 柚木坂 欅台 楠木坂 藤棚 菖蒲池口 紫野東 萩の里 葛ヶ谷 笹舟 竹林坂 苗代 稲穂坂 麦畑 川霧 朝靄 夕凪 三日月坂 水車前 石段下 坂ノ上 辻ノ前 渡し場 宿場前 一本松 二ツ池 三本杉 四ツ辻 五軒町 六地蔵口 七曲り 八幡坂 九十九谷 十国台 大和路 中央西 協和北 朝日坂 第一東 西都 東都北 京南 洛東 洛西口 伏水 醍醐野 宇治川端 鴨東 桂坂 嵯峨野西 北山杉 東山口 三条東 大宮通 堀川端 烏丸北 河原町南 木津川西 淀川東 生駒台 葛城山 吉野川端 湖南 湖東 近江路 摂津北 河内野 泉州路 播州 但馬路 丹波口 若狭路 越前屋 加賀路 能登屋 信濃路 甲州屋 駿河台南 三河路 伊勢路 紀州路 阿波屋 讃岐路 伊予路 土佐路 備前屋 安芸路 長門屋 肥後路 日向路 石見路 出雲路 因幡屋 伯耆路 仙北 会津口 武蔵野南 相模路 房総路 つくば野'.split()
SUF='建設 工務店 商店 産業 製作所 食品 運送 電業 鉄工 印刷 興業 工芸 米穀 石材 内装 設備 青果 酒店 薬局 歯科医院 不動産 製材所 塗装 精機 商事 水産 製麺 測量 造園 紙業 倉庫 自動車 硝子 畳店 茶舗 製菓 会計事務所 接骨院 写真館 寝具 呉服店 金物店 楽器 眼鏡 電気工事 板金 左官 鋼材 化成 織物'.split()
KNOWN='山口智子 中山美穂 石川さゆり 原節子 田中裕子 田中美智子 森光子 松本薫 吉田茂 三浦大輔 松井秀樹 中村俊介 木村拓也 桜井翔太 野村克己 高橋大輔 上原浩二 関口宏 加藤茂 萩原健一 尾崎豊 福田康夫 石原慎太郎 斎藤隆 渡辺明 鈴木一郎 山本勇 大谷翔太 伊藤博 小池百合子 佐藤浩 山田孝 岡田奈緒 吉田豊 田村亮 中島哲也 松本隆 岡本信子 高田純子 加藤剛 中村大輔 石田彩'.split()      # pairs that belong to somebody well known are not written
class Stock:
    """one stock of words for all sheets: what has been drawn does not come back before everything else has been used"""
    def __init__(s,words,seed): s.w=list(dict.fromkeys(words)); s.r=np.random.default_rng(seed); s.q=[]
    def __call__(s):
        if not s.q: s.q=[s.w[i] for i in s.r.permutation(len(s.w))]
        return s.q.pop()
ST=dict(sur=Stock(SUR,5001),giv=Stock(GIV,5002),pre=Stock(PRE,5003),suf=Stock(SUF,5004),town=Stock(TOWN,5005),city=Stock(CITY,5006))
def person():
    while True:
        a,b=ST['sur'](),ST['giv']()
        if a+b not in KNOWN: return a+b
def givers(n,seed,used=None):
    """n different givers; no surname, given name or firm word comes twice on a sheet or on two sheets that stand side by side"""
    r=np.random.default_rng(seed); c=lambda l:str(l[int(r.integers(len(l)))]); L=[]
    while len(L)<n:
        town=ST['city'](); k=r.random()
        if k<.75: town+=ST['town']()+(c(NO)+('ノ' if r.random()<.5 else '番')+c(NO)+('' if r.random()<.5 else '号') if r.random()<.6 else '')
        town=town.replace('番号','番'); q=r.random(); fm=''
        if q<.70:
            fm=ST['pre']()+ST['suf'](); f=r.random()
            if not fm.endswith(('医院','薬局','酒店','商店','茶舗','畳店','呉服店','金物店','写真館','接骨院','会計事務所')): fm='株式会社'+fm if f<.38 else '㈱'+fm if f<.46 else fm+'㈱' if f<.56 else '㈲'+fm if f<.72 else '有限会社'+fm if f<.82 else fm
        sp=r.random(); S_,G_,W_=ST['sur'],ST['giv'],ST['pre']      # the more particular ones: clinics with their doctors, families, jubilees, guilds, small shops
        if sp<.07: L.append('{'+town+'}|'+W_()+c(('歯科医院','眼科','内科医院','動物病院','整形外科'))+'|{院長}|'+person()+'|[%s/%s]'%(S_()+G_(),S_()+G_())); continue
        if sp<.13: L.append('{'+town+'}|'+person()+'|[%s/%s]'%(G_()+'・'+G_(),G_()+'・'+G_())); continue
        if sp<.19: L.append('{'+town+'}|[%s/%s]|'%(c(('創業六十周年','創業百年','開店三十周年','商売繁盛','家内安全','新社屋落成')),c(('記念','御礼','祈願')))+W_()+ST['suf']()+'|'+person()); continue
        if sp<.24: L.append('{'+town+'}|'+W_()+c(('商店街振興組合','講社','市場協同組合','同業組合','町内会'))+'|有志一同'); continue
        if sp<.28: L.append('{'+town+'}|'+W_()+c(('食堂','寿司','うどん','そば処','喫茶','旅館','美容室','珈琲'))+'|[%s/%s]'%(S_()+G_(),'　　'+G_())); continue
        L.append('{'+town+'}|'+(fm+'|{'+c(('代表取締役','代表取締役','取締役社長','会長','店主'))+'}|'+person() if q<.28 else fm+'|'+person() if q<.48 else fm if q<.70 else person() if q<.86 else '{税理士}|'+person() if q<.89 else person()+'・'+ST['giv']() if q<.95 else person()+'|家族一同'))
    return L
SHEETS=dict(donor_15=(15,0),donor_31=(31,0),donor_03=(3,0),donor=(0,8))      # one sheet for every picture that stands beside a photograph, none shares a line with another
BIG=(6,5)      # cells of the sheet for the thick torii of the hill way: both strips 2:7, up to three columns
def big_text(n,seed):
    """what stands on a thick post (photograph 08): address small on the right, company large in the middle, its head on the left and lower down"""
    r=np.random.default_rng(seed); c=lambda l:str(l[int(r.integers(len(l)))]); L=[]
    while len(L)<n:
        town=ST['city']()+ST['town']()+(c(NO)+'番'+c(NO)+'号' if r.random()<.45 else ''); fm=ST['pre']()+ST['suf'](); f=r.random(); fm='株式会社'+fm if f<.45 else '有限会社'+fm if f<.58 else fm+'㈱' if f<.68 else fm; q=r.random(); ttl=c(('代表取締役','代表取締役','取締役社長','会長','店主'))
        L.append([(town,.84,.21,.0,.145),(fm,.52,.40,.02,.34),('{'+ttl+'}|'+person(),.16,.28,r.uniform(.10,.24),.25)] if q<.46 else [(town,.74,.24,.0,.16),(fm,.38,.44,.05,.36)] if q<.64 else [(town,.80,.22,.0,.15),(person(),.46,.44,.10,.40),(ST['giv']()+'・'+ST['giv'](),.15,.24,.34,.22)] if q<.78 else [(town,.78,.22,.0,.15),(person(),.42,.50,.16,.46)] if q<.90 else [(c(('商売繁盛','家内安全','開店三十周年記念','創業六十周年記念')),.80,.26,.03,.20),(fm,.42,.42,.06,.36)])
    return L
def compose(cols,w,h,seed):
    from PIL import ImageChops
    im=Image.new('L',(w*K,int(h)*K)); px=0
    for i,(t,x,cw,top,size) in enumerate(cols): g,p=column(t,int(cw*w*1.25),h,top*h,size*w,seed=seed+i); q=Image.new('L',im.size); q.paste(g,(int(x*w*K-g.width/2),0)); im=ImageChops.lighter(im,q); px=max(px,p)
    return im,px
if __name__=='__main__':
    def sheet(name,S,NM,RO):
        for x,e in ((S,''),(NM,'_n'),(RO,'_r')): f=TEX+'/sign_%s%s'%(name,e); Image.fromarray(x).save(f+'.tmp.png',compress_level=4); os.replace(f+'.tmp.png',f+'.png')
    blank=lambda h,w:(np.zeros((h,w,4),'u1'),np.full((h,w,3),(128,128,255),'u1'),np.full((h,w),50,'u1')); N=512; it={}; nc,nr=12,5; w,h=192,1344; want=sys.argv[1:] or ['honou',*SHEETS,'donor_big']; U1,U2=set(),set(); YR={n:[] for n in [*SHEETS,'donor_big']}; TEXT={n:(dates(nc*nr,90+a,b,U1),givers(nc*nr,500+a,U2)) for n,(a,b) in SHEETS.items()}
    S,NM,RO=blank(2*N,4*N)
    for j,(c,k) in enumerate((('奉','ho'),('納','no'))):
        for i in range(4):
            it['%s_%d'%(k,i)]=dict(uv=[i/4,1-(j+1)/2,(i+1)/4,1-j/2],w=.2,h=.2); q=np.s_[j*N:(j+1)*N,i*N:(i+1)*N]
            if 'honou' in want: S[q],NM[q],RO[q]=carve(glyph(c,N*K,.90),.2/N,j*10+i,.18,.0016,(.0,.18,.35,.62)[i])
    if 'honou' in want: sheet('honou',S,NM,RO)
    for name,(sd,_) in SHEETS.items():
        if name not in want: continue
        D_,G_=TEXT[name]; S,NM,RO=blank(nr*h,nc*2*w); r=np.random.default_rng(60+sd)
        for k in range(nc*nr):
            c,rw=k%nc,k//nc; y=(nr-1-rw)*h; F_=lambda:globals().__setitem__('FONT',FONTS[int(r.choice(3,p=(.38,.31,.31)))]); F_(); writer(r); tx=date_line(D_[k],r); sz=w*r.uniform(.40,.68); n_=max(len(re.sub(r'[{}|\[\]/]','',tx)),1)*sz*HAND['gap']*1.03+20; tp=12+r.uniform(0,1)*max(0.,min(.25/.98*h,h-n_-12)); a,pa=column(tx,w,h,tp,sz,seed=3000+k+100*sd)      # 5.6 to 9.5 cm high, beginning up to 25 cm lower
            F_(); writer(r); b,pb=column(G_[k],w,h,12+r.uniform(0,.05)*h*(len(G_[k])<20),w*r.uniform(.54,.92),seed=4000+k+100*sd); age=aged(D_[k],r); YR[name].append(year(D_[k]) if tx else None); gh=r.random()<.07 and column(G_[(k+17)%(nc*nr)],w,h,30,w*.60,seed=5000+k+100*sd)[0]
            for x,(im,p) in enumerate(((a,pa),(b,pb))):
                if np.asarray(im).max()<128: continue
                C,M_,Q=carve(im,.14/w,100+2*k+x+1000*sd,p*.14/w,.00045,age,gh if gh is not False and x==0 else None); v=np.s_[y:y+C.shape[0],(2*c+x)*w:(2*c+x+1)*w]; S[v],NM[v],RO[v]=C,M_,Q
        sheet(name,S,NM,RO); print(name,G_[:4],D_[:4],flush=True)
    if 'donor_big' in want:
        nb,rb=BIG; wb=384; U3=set(); D_=dates(nb*rb,190,8,U3); G_=big_text(nb*rb,650); S,NM,RO=blank(rb*h,nb*2*wb); r=np.random.default_rng(68); m_=.41/wb
        for k in range(nb*rb):
            q,rw=k%nb,k//nb; y=(rb-1-rw)*h; globals()['FONT']=FONTS[int(r.choice(3,p=(.60,.20,.20)))]; age=aged(D_[k],r)
            writer(r); tx=date_line(D_[k],r); YR['donor_big'].append(year(D_[k]) if tx else None); da=compose([(tx,.5,r.uniform(.36,.48),r.uniform(0,.16),r.uniform(.20,.36))],wb,h,7000+9*k); gh=r.random()<.10 and compose(G_[(k+11)%(nb*rb)],wb,h,8600+k)[0]; globals()['FONT']=FONTS[int(r.choice(3,p=(.60,.20,.20)))]; writer(r)
            for x,(im,p) in enumerate((da,compose(G_[k],wb,h,8000+9*k))):
                if np.asarray(im).max()<128: continue
                C,M_,Q=carve(im,m_,9000+2*k+x,p*m_*.5,.0006,age,gh if gh is not False and x==0 else None); v=np.s_[y:y+C.shape[0],(2*q+x)*wb:(2*q+x+1)*wb]; S[v],NM[v],RO[v]=C,M_,Q
        sheet('donor_big',S,NM,RO); print('donor_big',G_[:3],D_[:3],flush=True)
    f=TEX+'/signs.json'; J=json.load(open(f)) if os.path.exists(f) else {}; YR={n:y or J.get(n,{}).get('years',[]) for n,y in YR.items()}; J['honou']=dict(file='sign_honou.png',n='sign_honou_n.png',r='sign_honou_r.png',sdf=1,px=[4*N,2*N],items=it,alpha=True,rough=.2); J.update({d:dict(file='sign_%s.png'%d,n='sign_%s_n.png'%d,r='sign_%s_r.png'%d,sdf=1,px=[nc*2*w,nr*h],items={'date':dict(uv=[0,0,.5,1],w=.14,h=.98),'giver':dict(uv=[.5,0,1,1],w=.14,h=.98)},alpha=True,strips=[nc,nr],rough=.2) for d in SHEETS}); J['donor_big']=dict(file='sign_donor_big.png',n='sign_donor_big_n.png',r='sign_donor_big_r.png',sdf=1,px=[BIG[0]*768,BIG[1]*h],items={'date':dict(uv=[0,0,.5,1],w=.41,h=1.44),'giver':dict(uv=[.5,0,1,1],w=.41,h=1.44)},alpha=True,strips=list(BIG),rough=.2); [J[n].__setitem__('years',y) for n,y in YR.items() if y]; json.dump(J,open(f+'.tmp','w'),ensure_ascii=False,indent=0); os.replace(f+'.tmp',f)
