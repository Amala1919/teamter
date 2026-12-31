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
# ---- big screens and what stands on Ginza's things with that town's name on it, drawn again for this course
SRC = open(GP+'/sheet_prop.py').read().split("if __name__ == '__main__':")[0].replace('GINZA STREET CIRCUIT', 'IROHA MOUNTAIN CIRCUIT'); SP = {'__file__': GP+'/sheet_prop.py', '__name__': 'sheet_prop'}; exec(compile(SRC, 'sheet_prop', 'exec'), SP); PI = SP['S'].ITEMS['prop']; TEAMS = SP['TEAMS']
_r = np.load(OUT+'/raceline.npz'); LAP = float((1/np.maximum(_r['v'], 1)).sum()); _q = np.load(OUT+'/course.npz')
mmss = lambda t: '%d:%06.3f' % (t//60, t % 60)
def plan(c, x0, y0, W, H, lw):
    """the course from above, north up, climb red, lake road yellow, descent blue"""
    q = _q['c']; m = q.min(0); e = np.ptp(q, axis=0); k = min(W/e[0], H/e[1]); o = (x0+(W-e[0]*k)/2, y0+(H+e[1]*k)/2); P = [(o[0]+(p[0]-m[0])*k, o[1]-(p[1]-m[1])*k) for p in q[::10]]; n = len(P); c.line(P+P[:1], '#ffffff', lw*2.2); [c.line(P[int(a*n):int(b*n)+2], col, lw) for a, b, col in ((0, .47, '#e23b3b'), (.47, .65, '#ffd23c'), (.65, 1, '#35a0ff'))]; return P
def times(c):
    c.rect(0, 0, .62, .03, '#c4161c'); c.text(.01, .016, 'P2 FINAL  IROHA MOUNTAIN CIRCUIT', BC, .02, '#ffffff', a='lm'); r = np.random.default_rng(1); T = LAP*1.012
    for i in range(14): y = .045+i*.022; c.rect(0, y-.010, .62, y+.011, '#121820' if i % 2 else '#0c1016'); T += abs(r.normal(0, .9)); c.text(.02, y, str(i+1), BC, .018, '#9fb3c8'); c.rect(.038, y-.008, .044, y+.008, TEAMS[i % 6][2]); c.text(.07, y, str([7, 22, 3, 81, 14, 45, 9, 31, 60, 5, 18, 77, 11, 26][i]), BC, .018, '#ffffff'); c.text(.10, y, ['KGR', 'SKZ', 'TBM', 'KGS', 'MKZ', 'AKT'][i % 6], BC, .018, '#cfd8e0', a='lm'); c.text(.27, y, mmss(T), BC, .018, '#d66bff' if i == 0 else '#e8e8e8'); [c.text(.38+k*.08, y, mmss(T*f+r.normal(0, .5)), BC, .017, ['#4be36b', '#ffd23c', '#d66bff'][r.integers(3)]) for k, f in enumerate((.40, .22, .38))]
def pmap(c): P = plan(c, .03, .04, .40, .29, .0028); [c.disc(*P[i % len(P)], .006, TEAMS[j][2], '#ffffff', .001) for j, i in enumerate((60, 210, 420, 700, 1010, 1330))]; c.text(.53, .20, 'LAP 0/8', BC, .034, '#ffffff'); c.text(.53, .235, 'TRACK DRY  8°C', BC, .022, '#6fc3ff')
def pcam(c):
    c.grad('#a9c4dd', '#e8dcc4'); r = np.random.default_rng(5); c.poly([(0, .20), (.12, .11), (.24, .16), (.38, .08), (.52, .15), (.62, .10), (.62, .30), (0, .30)], '#8a7768')
    for s in (-1, 1):
        for i in range(26): t = i/25; x = .31+s*(.05+.30*t**1.4+r.normal(0, .008)); R = .018+.055*t; c.disc(x, .215-R*.45, R, ['#b4431b', '#c9781f', '#d8a22c', '#7d2a16', '#5d6a2c'][r.integers(5)])
    c.poly([(.29, .22), (.33, .22), (.62, .36), (0, .36)], '#55575c'); [c.poly([(.309-t*.012, .24+t*.10), (.311+t*.012, .24+t*.10), (.311+t*.018, .26+t*.10), (.309-t*.018, .26+t*.10)], '#e4e6e8') for t in (.1, .45, .9)]; c.text(.02, .02, 'CAM 12  T27', BC, .02, '#ffffff', a='lm'); c.disc(.59, .02, .006, '#ff3030')
FN = dict(screen_times=times, screen_map=pmap, screen_cam=pcam); REDO = [n for n in PI if n.startswith(('truck_', 'screen_', 'van_'))]
lt = lambda n: S.item('iroha_led', n, 8., 4.5, 124, 'led', bg='#0b1016')
@lt('led_iroha')
def _(c):
    c.grad('#7a1410', '#e0761c'); c.poly([(0, 4.5), (0, 3.1), (1.5, 2.2), (2.6, 2.9), (4.2, 1.7), (5.6, 2.8), (6.7, 2.2), (8, 3.), (8, 4.5)], '#8f2a14'); c.poly([(0, 4.5), (0, 3.7), (1.9, 3.1), (3.4, 3.7), (5.2, 2.9), (8, 3.8), (8, 4.5)], '#4a130c'); c.text(4., .62, 'いろは峠サーキット', MN, .62, '#ffe9c4', fit=6.8); c.text(4., 1.62, 'IROHA', SX, 1.45, '#ffffff', fit=6.4); c.text(4., 2.62, 'MOUNTAIN CIRCUIT', BC, .66, '#ffffff', fit=6.4); c.text(4., 3.72, '本日決勝  15,841 m  48 曲がり', NS, .42, '#ffd98a', fit=6.8)
@lt('led_map')
def _(c):
    P = plan(c, .4, .35, 4.6, 3.8, .045); [c.disc(*P[i % len(P)], .085, TEAMS[j][2], '#ffffff', .016) for j, i in enumerate((60, 210, 420, 700, 1010, 1330))]; c.rect(5.3, .4, 7.7, .95, '#c4161c'); c.text(6.5, .68, 'P2 FINAL', BC, .42, '#ffffff')
    for j, (en, jp, a, b, d, no) in enumerate(TEAMS): y = 1.32+j*.48; c.rect(5.3, y-.2, 5.42, y+.2, a); c.text(5.75, y, str(no), BC, .36, '#ffffff'); c.text(7.7, y, mmss(LAP*1.012+j*.83+.21), BC, .36, '#d66bff' if j == 0 else '#e8e8e8', a='rm')
def draw(q, n, w, h, P): c = S.C(q['w'], q['h'], q['dens'], q['bg'], zlib.crc32(n.encode())); q['fn'](c); return Image.fromarray(np.pad(np.asarray(c.im.resize((w, h), Image.BOX)), ((P, P), (P, P), (0, 0)), 'edge'))
def atlas(sheet, px, py):
    pos = S.pack(sheet, px, py); at = Image.new('RGB', (px, py), '#202020'); J = {}; P = S.PAD
    for n, q in S.ITEMS[sheet].items(): x, y, w, h = pos[n]; at.paste(draw(q, n, w, h, P), (x-P, y-P)); J[n] = dict(uv=[round(x/px, 6), round(1-(y+h)/py, 6), round((x+w)/px, 6), round(1-y/py, 6)], w=q['w'], h=q['h'], kind=q['kind'])
    at.save(f'{PROPS}/{sheet}.jpg', quality=91, subsampling=0, optimize=True); return dict(file=f'{sheet}.jpg', px=[px, py], items=J)
if __name__ == '__main__':
    G0 = os.path.join(WORK, '..', 'ginza-circuit', 'props'); q = json.load(open(G0+'/sheets.json'))
    for k in q: shutil.copy(f"{G0}/{q[k]['file']}", PROPS)
    at = Image.open(PROPS+'/prop.jpg').convert('RGB'); W, H = at.size
    for n in REDO: u = q['prop']['items'][n]['uv']; x, y, x1, y1 = round(u[0]*W), round((1-u[3])*H), round(u[2]*W), round((1-u[1])*H); at.paste(draw(dict(PI[n], fn=FN.get(n, PI[n]['fn'])), n, x1-x, y1-y, S.PAD), (x-S.PAD, y-S.PAD))
    at.save(PROPS+'/prop.jpg', quality=90, subsampling=0, optimize=True)
    q['way'] = atlas('way', 1024, 1024); q['iroha_led'] = atlas('iroha_led', 2048, 1024); old = json.load(open(PROPS+'/sheets.json')) if os.path.exists(PROPS+'/sheets.json') else {}; q.update({k: old[k] for k in ('spray',) if k in old}); json.dump(q, open(PROPS+'/sheets.json', 'w'), indent=1); print({k: len(v['items']) for k, v in q.items()}, 'drawn again', REDO, 'lap', mmss(LAP))
