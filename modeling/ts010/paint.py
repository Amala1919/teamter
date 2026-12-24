"""White and red livery with number 36, read off photographs of the 1993 Le Mans car. Sponsor marks are left off. See kit/livery.py for what each name means."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from livery import Mask, stamp
S = 4096; MM = 6000.
#      axes (u, v), sign, origin mm at the lower left corner, place on the sheet (mm), size (mm), side it is seen from
CH = {'left': (1, 2, 1, (-2330, 30), (40, 40), (4860, 1040), (0, 1)), 'right': (1, 2, -1, (-2530, 30), (40, 1100), (4860, 1040), (0, -1)), 'top': (1, 0, 1, (-2330, -1000), (40, 2160), (4860, 2000), (2, 1)),
      'front': (0, 2, 1, (-1000, 30), (40, 4180), (2000, 1040), (1, -1)), 'rear': (0, 2, -1, (-1000, 30), (2080, 4180), (2000, 1040), (1, 1)),
      'cab_left': (1, 2, 1, (-1360, 540), (40, 5240), (1920, 520), (0, 1)), 'cab_right': (1, 2, -1, (-560, 540), (2000, 5240), (1920, 520), (0, -1))}
SW = {'white': (5300, 140), 'red': (5300, 340), 'dark': (5300, 540), 'black': (5300, 740)}
COL = {'white': (236, 237, 239), 'red': (205, 22, 32), 'dark': (52, 56, 62), 'black': (14, 14, 15)}
SKIN = ('shell', 'scoop', 'arch_f', 'arch_r', 'sills')
FLAT = {'band_top': 'white'}
def chart(nm, n, c):
    r = np.full(len(n), 'top', dtype='<U9'); out = n[:, 0]*np.sign(c[:, 0]) > .52
    # a side chart shows the outermost skin only, so it takes the flanks alone: what faces outward further in is painted from above
    sd = out & (np.abs(c[:, 0]) > 800); r[sd & (c[:, 0] > 0)] = 'left'; r[sd & (c[:, 0] < 0)] = 'right'
    e = np.abs(n[:, 1]) > np.maximum(np.abs(n[:, 0]), np.abs(n[:, 2])); r[e & (n[:, 1] < 0) & (c[:, 1] < -1900)] = 'front'; r[e & (n[:, 1] > 0) & (c[:, 1] > 1750)] = 'rear'
    r[(r == 'top') & (n[:, 2] < 0) & (c[:, 1] > 1700)] = 'rear'
    if nm == 'shell': u = out & (np.abs(c[:, 0]) < 660) & (c[:, 2] > 570) & (c[:, 1] > -1340) & (c[:, 1] < 520); r[u & (c[:, 0] > 0)] = 'cab_left'; r[u & (c[:, 0] < 0)] = 'cab_right'
    if nm in ('arch_f', 'arch_r', 'sills'): r[:] = np.where(c[:, 0] > 0, 'left', 'right')
    return r
def curve(y, pts): a, b = np.array(pts, float).T; return PchipInterpolator(a, b)(np.clip(y, a[0], a[-1]))
def soft(d, w=3.): return np.clip(d/w+.5, 0, 1)
# front fenders: seen from above, everything outside this line is red, down to the lower edge on the side
FRONT_TOP = Mask((0, 1), (0, -2400), (1100, -900), [[(428, -2400), (428, -2100), (431, -1800), (436, -1650), (448, -1480), (470, -1320), (520, -1160), (600, -1070), (700, -1015), (1100, -1005), (1100, -2400)]])
LOW_F = [(-2330, 180), (-2120, 195), (-1950, 240), (-1710, 350), (-1600, 402), (-1520, 455), (-900, 462)]
# the stripe along the shoulder past the door, the rear fender above it
STRIPE = [(-1100, 455), (-728, 503), (-480, 517), (-151, 522), (100, 536), (395, 586)]
LOW_R = [(395, 586), (672, 648), (912, 683), (1150, 700), (1350, 690), (1550, 640), (1660, 560), (1760, 450), (1860, 325), (1935, 300)]
IN_R = [(560, 985), (720, 870), (860, 790), (1000, 730), (1400, 722), (1700, 745), (1935, 715)]
# red along the foot of the sides
BAND = [(-2330, 148), (-2000, 168), (-1740, 196), (-1550, 176), (-1080, 176), (-600, 212), (-313, 228), (55, 222), (391, 242), (731, 282), (908, 306), (1750, 322), (1935, 300)]
def number(w, h, t):
    f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 600); d = ImageDraw.Draw(Image.new('L', (8, 8))); b = d.textbbox((0, 0), t, font=f)
    g = Image.new('L', (b[2]-b[0], b[3]-b[1])); ImageDraw.Draw(g).text((-b[0], -b[1]), t, font=f, fill=255); c = Image.new('L', (w+40, h+40)); c.paste(g.resize((w, h), Image.LANCZOS), (20, 20)); return nd.gaussian_filter(np.asarray(c)[::-1].astype(np.float32)/255, 1.)
N36 = number(330, 300, '36')
def colour(P, N, part):
    A = P.copy(); A[:, 0] = np.abs(A[:, 0]); x, y, z = A.T; C = np.tile(np.array(COL['white'], np.float32), (len(P), 1))
    def put(m, c): m = np.clip(m, 0, 1)[:, None]; C[:] = C*(1-m)+np.array(COL[c], np.float32)*m
    side = np.abs(N[:, 0]) > .45; outer = soft(x-760, 40.)
    # nose and front fenders
    low = curve(y, LOW_F)*outer+165*(1-outer); put(FRONT_TOP(A)*soft(z-low)*(y < -900), 'red')
    s = curve(y, STRIPE+LOW_R[1:4]); put((x > 870)*(y >= -1100)*soft(z-s)*soft(s+84-z)*soft(1000-y, 60.), 'red')        # runs on into the foot of the rear fender
    flank = soft(x-900, 40.); put((y >= 560)*soft(x-curve(y, IN_R), 6.)*soft(z-curve(y, LOW_R)+160*(1-flank)), 'red')       # the lower edge is drawn on the flank only; on top the inner line alone decides
    # the foot: red below, with a white patch round the flag
    b = curve(y, BAND); flagwin = soft(y+690)*soft(-332-y); put((x > 660)*soft(b-z)*soft(z-84)*(1-flagwin*soft(z-92))*((y > -2060) | (x > 690)), 'red')
    # flag and number on both sides
    face = side*(x > 880); put(face*soft(58-np.hypot(y+504, z-182)), 'red')
    sg = np.where(P[:, 0] > 0, 1., -1.); put(face*stamp(N36, (y+813)*sg, z-320, 370, 340), 'black')
    return C
def extra(img, K): pass
SPECIAL = {}
