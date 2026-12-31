"""Open-licensed fonts (npm @fontsource/*, SIL OFL 1.1) for drawing the pictures.
  python3 fonts.py <folder with unpacked @fontsource packages>   -> ttf slices + character map in the cache
In use: text(draw, xy, 'text', 'noto-serif-jp-700', size, fill, ...). Fonts come in slices, so text is drawn run by run."""
import os, sys, json, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('GINZA_WORK', os.path.join(HERE, '..', '..', 'work', 'ginza-circuit')); CACHE = WORK+'/tex_cache/fonts'
USE = {'shippori-mincho-b1': (500, 700, 800), 'zen-antique': (400,), 'noto-serif-jp': (300, 500, 700, 900), 'zen-kaku-gothic-new': (400, 500, 700, 900), 'noto-sans-jp': (400, 700, 900), 'yuji-syuku': (400,), 'yuji-boku': (400,), 'kaisei-decol': (400, 700),
       'dela-gothic-one': (400,), 'zen-maru-gothic': (500, 700), 'rampart-one': (400,), 'dotgothic16': (400,), 'hina-mincho': (400,), 'reggae-one': (400,), 'potta-one': (400,), 'cormorant-garamond': (400, 600), 'playfair-display': (400, 700, 900), 'cinzel': (400, 600),
       'bodoni-moda': (400, 600), 'josefin-sans': (300, 400, 600), 'barlow-condensed': (400, 500, 600, 700, 800), 'oswald': (400, 600), 'bebas-neue': (400,), 'italiana': (400,), 'great-vibes': (400,), 'overpass': (600, 700, 800), 'saira-extra-condensed': (500, 700, 900),
       'libre-baskerville': (400, 700), 'abril-fatface': (400,), 'montserrat': (300, 400, 600, 800), 'limelight': (400,), 'monoton': (400,)}
def build(src):
    from fontTools.ttLib import TTFont
    for fam, wts in USE.items():
        for w in wts:
            d = f'{CACHE}/{fam}-{w}'; os.makedirs(d, exist_ok=True); m = {}
            if os.path.exists(d+'/map.json'): continue
            fs = sorted(glob.glob(f'{src}/{fam}/files/*-{w}-normal*.woff2'), key=lambda p: (0 if '-latin-%d' % w in p else 1, p))
            for i, p in enumerate(fs):
                f = TTFont(p); cm = f.getBestCmap() or {}; new = [c for c in cm if str(c) not in m]
                if not new: continue
                f.flavor = None; f.save(f'{d}/{i}.ttf'); m.update({str(c): i for c in new})
            json.dump(m, open(d+'/map.json', 'w')); print(fam, w, len(fs), len(m), flush=True)
_M, _F = {}, {}
def _font(name, i, size):
    from PIL import ImageFont
    k = (name, i, size)
    if k not in _F: _F[k] = ImageFont.truetype(f'{CACHE}/{name}/{i}.ttf', size)
    return _F[k]
FALL = ['noto-sans-jp-700', 'noto-serif-jp-700']
def runs(s, name):
    """[(font name, slice, text)]; characters a face does not have come from a fallback face"""
    out = []
    for c in s:
        for n in [name]+FALL:
            if n not in _M: _M[n] = json.load(open(f'{CACHE}/{n}/map.json'))
            i = _M[n].get(str(ord(c)))
            if i is not None: break
        else: raise KeyError(f'no glyph {c!r} in {name}')
        if out and out[-1][0] == n and out[-1][1] == i: out[-1][2] += c
        else: out.append([n, i, c])
    return out
def width(s, name, size, track=0.): return sum(_font(n, i, size).getlength(t) for n, i, t in runs(s, name))+track*size*max(len(s)-1, 0)
def text(dr, xy, s, name, size, fill, anchor='mm', track=0., fit=None, stroke=0, stroke_fill=None):
    """anchor: l/m/r + t/m/b/s by the CAPITAL or kanji body, not the line box. track = extra letter gap in em. fit = largest width in px"""
    size = int(round(size)); w = width(s, name, size, track)
    if fit and w > fit: size = max(int(size*fit/w), 4); w = width(s, name, size, track)
    r = runs(s, name); ref = 'H' if all(ord(c) < 0x2000 for c in s) else '国'
    n0, i0, t0 = r[0]
    try: q = runs(ref, name)[0]; bb = _font(q[0], q[1], size).getbbox(ref, anchor='ls')
    except KeyError: bb = (0, -size*.8, 0, 0)
    top, bot = bb[1], bb[3]; x, y = xy; x -= dict(l=0, m=w/2, r=w)[anchor[0]]; y -= dict(t=top, m=(top+bot)/2, b=bot, s=0)[anchor[1]]
    for n, i, t in r:
        f = _font(n, i, size)
        if track:
            for c in t: dr.text((x, y), c, font=f, fill=fill, anchor='ls', stroke_width=stroke, stroke_fill=stroke_fill); x += f.getlength(c)+track*size
        else: dr.text((x, y), t, font=f, fill=fill, anchor='ls', stroke_width=stroke, stroke_fill=stroke_fill); x += f.getlength(t)
    return size
VERT = {'ー': 90, '―': 90, '—': 90, '〜': 90, '（': 90, '）': 90, '(': 90, ')': 90, '-': 90, '「': 90, '」': 90}
def vtext(dr, xy, s, name, size, fill, pitch=1.08, anchor='t', fit=None, stroke=0, stroke_fill=None):
    """vertical writing; xy = top (or middle) of the column's centre line; every character sits in a size x size cell"""
    from PIL import Image, ImageDraw, ImageFont
    n = len(s); size = int(round(size))
    if fit and n*pitch*size > fit: size = max(int(fit/(n*pitch)), 4)
    x, y = xy; H = (n-1)*pitch*size+size
    if anchor == 'm': y -= H/2
    for c in s:
        fn, i, _ = runs(c, name)[0]; f = _font(fn, i, size); cx, cy = x, y+size/2
        if c in VERT:
            t = Image.new('L', (size*2, size*2)); d = ImageDraw.Draw(t); b = f.getbbox(c, anchor='ls'); d.text((size-(b[0]+b[2])/2, size-(b[1]+b[3])/2), c, font=f, fill=255, anchor='ls', stroke_width=stroke); t = t.rotate(-90)
            dr.bitmap((int(cx-size), int(cy-size)), t, fill=fill)
        elif c != ' ':
            if ord(c) < 0x2000 or c in '、。・': b = f.getbbox(c, anchor='ls'); p = (cx-(b[0]+b[2])/2, cy-(b[1]+b[3])/2)
            else:
                q = runs('国', name)[0]; b = _font(q[0], q[1], size).getbbox('国', anchor='ls'); p = (cx-(b[0]+b[2])/2, cy-(b[1]+b[3])/2)
            dr.text(p, c, font=f, fill=fill, anchor='ls', stroke_width=stroke, stroke_fill=stroke_fill)
        y += pitch*size
    return size
if __name__ == '__main__': build(sys.argv[1])
