"""Files for the web viewer: models, lighter textures, files.json with their sizes. python3 viewer.py <folder> [textures|models]"""
import sys, os, json, shutil, paths
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D = sys.argv[1]+'/'; TEX = paths.W+paths.FILE+'/Textures/'; os.makedirs(D+'tex', exist_ok=True); what = sys.argv[2:] or ['textures', 'models']; Image.MAX_IMAGE_PIXELS = None
def pic(a):
    src, out, n, q = a; im = Image.open(src).convert('RGB'); im = im if im.width <= n else im.resize((n, n), Image.LANCZOS); im.save(D+'tex/'+out, quality=q, method=4)
if 'textures' in what:
    J = []
    for n in ('Yuwakashimaru_Exterior', 'Yuwakashimaru_Interior', 'Yobinto_Exterior', 'Yobinto_Interior', 'Crew'):
        k = 'RH_'+n; big = n != 'Crew'; J += [(TEX+k+'_BaseColor.png', k+'_c.webp', 4096, 84), (TEX+k+'_BaseColor.png', k+'_c_s.webp', 2048 if big else 1024, 84), (paths.W+k+'_ORM.png', k+'_o.webp', 2048 if big else 1024, 84), (paths.W+k+'_ORM.png', k+'_o_s.webp', 1024, 84), (TEX+k+'_Normal.png', k+'_n.webp', 2048 if big else 1024, 88), (TEX+k+'_Normal.png', k+'_n_s.webp', 1024, 88), (TEX+k+'_Emission.png', k+'_e.webp', 1024, 82)]
    list(ThreadPoolExecutor(3).map(pic, J)); Image.open(TEX+'RH_Glass.png').save(D+'tex/RH_Glass.webp', lossless=True, exact=True)
if 'models' in what: [shutil.copy(paths.W+n+'.glb', D) for n in ('Yuwakashimaru', 'Yobinto', 'RH_Cargo', *('crew/'+n for n in ('Mame_Azuki', 'Mame_Edamame', 'Mame_Daizu', 'Hotaru_Yoi', 'Hotaru_Ake', 'Mame_Motions', 'Hotaru_Motions')))]
def info(n):
    import kettle, lantern, numpy as np
    h = (kettle if n == 'Yuwakashimaru' else lantern).build(); V = np.concatenate([p['m'].V for p in h.P])/1000; s = np.ptp(V, axis=0); c = json.load(open(paths.W+n+'.json')); return {'tri': ['{:,}'.format(c[k]) for k in '012'], '高さ': '%.1f m' % V[:, 2].max(), '長さ': '%.1f m' % s[1], '動く部品': str(len(h.nodes)-1)}
f = [{'f': os.path.relpath(os.path.join(a, x), D), 'b': os.path.getsize(os.path.join(a, x))} for a, _, b in os.walk(D) for x in b if x.endswith(('.glb', '.webp'))]
json.dump(f+[{'f': 'info', 'v': {'kettle': info('Yuwakashimaru'), 'lantern': info('Yobinto')}}], open(D+'files.json', 'w'), ensure_ascii=False, indent=0); print(len(f), 'files', round(sum(x['b'] for x in f)/1e6, 1), 'MB'); print(open(D+'files.json').read()[-330:])
