"""props/way.jpg: small lettering for wayside things (emergency phone, grit box, shrine); entry `way` in sheets.json. Also takes over the sheets `prop`, `fence`, `led` of Ginza's props."""
from kit import *; import zlib, shutil, importlib.util
sys.path.insert(0, os.path.join(GP, '..', 'tex')); sp = importlib.util.spec_from_file_location('texsheet', os.path.join(GP, '..', 'tex', 'sheet.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S); from PIL import Image
BC, SX, NS, ZK, MN = 'barlow-condensed-700', 'saira-extra-condensed-900', 'noto-sans-jp-700', 'zen-kaku-gothic-new-900', 'shippori-mincho-b1-700'
it = lambda n, w, h, d, kind, bg='#ffffff': S.item('way', n, w, h, d, kind, bg=bg)
@it('sos', .40, .40, 700, 'plate', '#1a56a8')
def _(c): c.rect(.012, .012, .388, .388, None, '#ffffff', .006, r=.02); c.text(.2, .15, 'SOS', BC, .20, '#ffffff', fit=.33); c.text(.2, .31, '非常電話', NS, .062, '#ffffff', fit=.32)
@it('phone_v', .16, .70, 520, 'plate', '#f0c31a')
def _(c): c.vtext(.08, .05, '非常電話', ZK, .125, '#14243c', pitch=1.12, fit=.60)
@it('grit', .80, .34, 420, 'plate', '#e8a511')
def _(c): c.text(.4, .13, 'すべり止め 砂', ZK, .125, '#1b1b1b', fit=.70); c.text(.4, .26, '凍結時にご自由にお使いください', NS, .044, '#1b1b1b', fit=.70); c.wear(.12)
@it('saisen', .46, .16, 640, 'wood', '#4a3120')
def _(c): c.wood('#4a3120'); c.text(.23, .08, '奉  納', MN, .10, '#e9d9b0', fit=.30)
@it('gaku', .34, .16, 700, 'wood', '#5a3c25')
def _(c): c.wood('#6b4a2d'); c.text(.17, .08, '山 神 社', MN, .085, '#17110c', fit=.29)
@it('bibA', .30, .26, 420, 'cloth', '#a5141a')
def _(c): c.wear(.10); c.text(.15, .13, '安全', MN, .10, '#e8d9b8', fit=.2)
@it('refl', .10, .10, 900, 'reflector', '#e2571a')
def _(c):
    c.rect(0, 0, .1, .1, '#1c1c1c'); c.disc(.05, .05, .044, '#f06a1c')
    for i in range(9): c.line([(.006+.011*i, .0), (.006+.011*i, .1)], '#d2530f', .0012); c.line([(0, .006+.011*i), (.1, .006+.011*i)], '#ff8a3c', .0012)
@it('reflw', .10, .10, 900, 'reflector', '#dfe5ea')
def _(c):
    c.rect(0, 0, .1, .1, '#1c1c1c'); c.disc(.05, .05, .044, '#e9eef2')
    for i in range(9): c.line([(.006+.011*i, .0), (.006+.011*i, .1)], '#c2cad2', .0012); c.line([(0, .006+.011*i), (.1, .006+.011*i)], '#ffffff', .0012)
@it('arrow', .22, .90, 420, 'plate', '#f2f2ee')
def _(c):
    for i in range(4): y = .02+i*.225; c.poly([(0, y), (.11, y+.10), (.22, y), (.22, y+.112), (.11, y+.212), (0, y+.112)], '#c81a1e')
@it('num_race', .60, .30, 420, 'plate', '#f4f4f0')
def _(c): c.text(.3, .11, 'レース開催中', ZK, .10, '#c4161c', fit=.54); c.text(.3, .22, '全線通行止', ZK, .075, '#1b1b1b', fit=.5)
@it('binoc', .20, .20, 600, 'plate', '#e9ecef')
def _(c): c.text(.1, .06, '望遠鏡', NS, .052, '#15407c'); c.text(.1, .135, '100円', ZK, .070, '#c4161c')
if __name__ == '__main__':
    px = py = 1024; pos = S.pack('way', px, py); at = Image.new('RGB', (px, py), '#202020'); J = {}; P = S.PAD
    for n, q in S.ITEMS['way'].items():
        x, y, w, h = pos[n]; c = S.C(q['w'], q['h'], q['dens'], q['bg'], zlib.crc32(n.encode())); q['fn'](c); a = np.pad(np.asarray(c.im.resize((w, h), Image.BOX)), ((P, P), (P, P), (0, 0)), 'edge'); at.paste(Image.fromarray(a), (x-P, y-P)); J[n] = dict(uv=[round(x/px, 6), round(1-(y+h)/py, 6), round((x+w)/px, 6), round(1-y/py, 6)], w=q['w'], h=q['h'], kind=q['kind'])
    at.save(PROPS+'/way.jpg', quality=91, subsampling=0, optimize=True); G0 = os.path.join(WORK, '..', 'ginza-circuit', 'props'); q = json.load(open(G0+'/sheets.json'))
    for k in q: shutil.copy(f"{G0}/{q[k]['file']}", PROPS)
    q['way'] = dict(file='way.jpg', px=[px, py], items=J); json.dump(q, open(PROPS+'/sheets.json', 'w'), indent=1); print(len(J), 'items', list(q))
