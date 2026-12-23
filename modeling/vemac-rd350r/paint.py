"""White and blue livery with number 62, read off photographs of the 2005 car. Sponsor marks are left off. See kit/livery.py for what each name means."""
import numpy as np
from shapely.geometry import LineString, Polygon
from scipy.interpolate import PchipInterpolator
from livery import Mask, digits, stamp, rect, panel
from shapes import smooth, line
S = 4096; MM = 5400.
#      axes (u, v), sign, origin mm at the lower left corner, place on the sheet (mm), size (mm), side it is seen from
CH = {'left': (1, 2, 1, (-2420, 30), (40, 40), (4640, 830), (0, 1)), 'right': (1, 2, -1, (-2220, 30), (40, 910), (4640, 830), (0, -1)), 'top': (1, 0, 1, (-2420, -1000), (40, 1780), (4640, 2000), (2, 1)), 'front': (0, 2, 1, (-1000, 30), (40, 3820), (2000, 800), (1, -1)), 'rear': (0, 2, -1, (-1000, 200), (2080, 3820), (2000, 800), (1, 1)),
      'cab_left': (1, 2, 1, (-880, 630), (40, 4660), (2630, 520), (0, 1)), 'cab_right': (1, 2, -1, (-1750, 630), (2710, 4660), (2630, 520), (0, -1))}
SW = {'white': (4860, 140), 'blue': (4860, 340), 'yellow': (4860, 540), 'dark': (4860, 740)}; PLATE = ((4740, 1000), (400, 360))
COL = {'white': (236, 237, 239), 'blue': (30, 80, 182), 'dark': (52, 56, 62), 'yellow': (246, 198, 24), 'red': (206, 24, 34), 'ink': (12, 12, 12)}
SKIN = ('shell', 'body', 'ramps', 'step')
FLAT = {'band_blue': 'blue', 'band_yellow': 'yellow', 'arch_f': 'blue', 'arch_r': 'blue', 'pod_lips': 'blue', 'sills': 'blue'}
def chart(nm, n, c):
    r = np.full(len(n), 'top', dtype='<U9'); sd = np.abs(n[:, 0]) > .52; r[sd & (c[:, 0] > 0)] = 'left'; r[sd & (c[:, 0] < 0)] = 'right'; e = np.abs(n[:, 1]) > np.maximum(np.abs(n[:, 0]), np.abs(n[:, 2])); r[e & (n[:, 1] < 0) & (c[:, 1] < -1500)] = 'front'; r[e & (n[:, 1] > 0) & (c[:, 1] > 1700)] = 'rear'
    r[(r == 'top') & (n[:, 2] < 0) & (c[:, 1] > 1700)] = 'rear'       # the underside of the tail lip would share the deck's place on the sheet
    if nm == 'shell': u = (np.abs(c[:, 0]) < 735) & (c[:, 2] > 650); r[u & (r == 'left')] = 'cab_left'; r[u & (r == 'right')] = 'cab_right'
    if nm == 'step': r[:] = np.where(sd, r, 'sw:blue')
    return r
def SV(*ps): return Mask((1, 2), (-2500, 0), (2300, 900), [smooth(p) if isinstance(p, str) else p for p in ps])
def FV(p): return Mask((0, 2), (0, 0), (1100, 900), [smooth(p)])
def TV(p): return Mask((0, 1), (0, -2500), (1100, 0), [smooth(p)])
def stroke(s, w): return SV(np.array(LineString(line(s)).buffer(w/2).exterior.coords))
# front fender: the blue wraps the headlamp and runs back to the line under the window
FEND_F = FV("1100,366* 949,366 909,360 822,353 723,356 651,368 597,389 566,413 551,441 550,474 560,516 578,560 584,620* 560,700* 500,900* 1100,900*")
FEND_T = TV("500,-2500* 500,-2000* 545,-1900 567,-1800 584,-1700 606,-1570 642,-1420 708,-1220 780,-1040 838,-880* 838,-700* 1100,-700* 1100,-2500*")
TEAR = "-1500,522* -1604,525 -1691,518 -1776,484 -1804,453 -1762,430 -1628,428 -1500,428*"
TEAR_W, TEAR_D = SV(TEAR), SV(np.array(Polygon(smooth(TEAR)).buffer(13).exterior.coords))
STRIPE = SV("-900,648* -757,621 -630,617 -436,633 -243,646 -120,663 1,686 127,707 238,728 368,756 440,770 506,781* 482,758 454,735 414,713 330,693 214,671 90,651 10,635 -121,607 -251,587 -444,569 -573,561 -765,555 -900,560*")
SEDGE = stroke("-900,553 -765,548 -573,554 -444,562 -251,580 -121,600 10,628 90,644 214,664 330,686 418,706 461,730 490,755 512,780", 14)
TIP = SV("252,487* 205,479 160,459 133,431 163,396 230,358 338,337* 338,487* 264,487* 252,484*", np.array([(-200, 0), (-200, 60), (-14, 130), (89, 160), (209, 200), (318, 245), (350, 262), (350, 0)], float))
DOOR = SV("-885,242* -672,234 -344,261 -47,292 202,326 340,353* 340,250* 202,220* -47,190* -344,160* -885,140*"); TIPL = stroke("336,342 230,365 150,405 127,431 158,467 250,495 300,513 350,533 400,552", 13)
TONGUE = SV("2300,520* 2068,533 1958,537 1866,551 1822,574 1804,605 1830,639 1870,667 1906,687* 1896,900* 2300,900*"); WEDGE = SV("-1500,322* -1635,319 -1918,311 -2060,304 -1917,297 -1639,303 -1500,303*"); N62 = digits(270, 140, '62')
# the three lines over the rear fender: (y, z) on its side, and for the inner two (y, x) where they lie on top. The white arc between the first two widens into the tail
LZ = [([200,246,298,431,568,708,854,1010,1215,1403,1541,1671,1783,1857,1912], [468,484,505,557,605,649,685,717,746,751,737,714,696,689,686]), ([331,435,548,653,720,831,989,1100,1154,1383], [533,572,613,647,666,693,724,742,750,773]), ([299,342,429,524,613,694,761,904,1057,1100,1251,1383], [522,542,578,616,650,678,695,722,747,752,771,780])]
LX = [None, ([1000,1154,1383,1600,1850], [932,930,909,870,812]), ([1000,1100,1251,1383,1600,1850], [914,912,903,888,850,812])]
def curve(y, a, b): return PchipInterpolator(a, b)(np.clip(y, a[0], a[-1]))
def outside(i, x, y, z):
    """mm outside line i, negative inside"""
    d = curve(y, *LZ[i])-z
    if LX[i]: w = np.clip((y-950)/300, 0, 1); w = w*w*(3-2*w); d = d*(1-w)+(x-curve(y, *LX[i]))*w
    return d
def soft(d): return np.clip(d/2+.5, 0, 1)
def colour(P, N, part):
    A = P.copy(); A[:, 0] = np.abs(A[:, 0]); x, y, z = A.T; C = np.tile(np.array(COL['white'], np.float32), (len(P), 1)); shell, body = part == 0, part == 1
    def put(m, c): m = np.clip(m, 0, 1)[:, None]; C[:] = C*(1-m)+np.array(COL[c], np.float32)*m
    # nose and front fenders
    put(body*FEND_F(A)*FEND_T(A), 'blue'); t = body*(x > 700); put(t*TEAR_D(A), 'dark'); put(t*TEAR_W(A), 'white'); put(t*WEDGE(A), 'dark')
    lip = np.interp(x, [0, 424, 581, 728, 826, 882, 908, 948], [146, 146, 130, 124, 134, 150, 158, 169]); put(body*(z < 230)*np.clip((lip+13-z)/2, 0, 1), 'dark'); put(body*np.clip((lip-z)/2, 0, 1), 'blue')
    # line under the window, lower edge of the door, rear fender with its white arc
    s = shell*(y < 1500); put(s*STRIPE(A)*(x > 560)*(y < 520), 'blue'); put(s*SEDGE(A)*(x > 560)*(y < 520), 'dark')
    r = shell*(y > 246)*(x > 560); a, b, c = (outside(i, x, y, z) for i in range(3)); g = r*(y > 299)*(y < 1850); w = 13*np.clip((y-290)/120, .3, 1)*np.clip((1480-y)/330, 0, 1); put(g*soft(c+w)*(w > .5), 'dark'); put(g*soft(c), 'blue'); put(g*soft(b), 'white'); r = r*np.where(y < 338, soft(z-np.interp(y, [230, 338], [358, 337])), 1); v = 14*np.clip((520-y)/190, 0, 1); put(r*soft(a+v)*(v > .5), 'dark'); put(r*(y < 1915)*soft(a), 'blue'); put(r*(y >= 1912), 'blue')
    put(s*(x > 780)*TIP(A), 'blue'); put(s*(x > 780)*(y < 340)*DOOR(A), 'dark'); put(s*(x > 780)*(y < 300)*TIPL(A), 'dark')
    # tail
    put(shell*(y > 1700)*TONGUE(A), 'white'); e = np.interp(x, [0, 243, 618, 720, 860, 931, 955], [466, 468, 476, 482, 496, 514, 528]); q = shell*(y > 2030)*(np.abs(N[:, 1]) > .5); put(q, 'white'); put(q*np.clip((e-z)/2+.5, 0, 1), 'blue'); put((part == 3)*1., 'blue')
    # number panels: both doors, and the right front fender
    sg = np.where(P[:, 0] > 0, 1., -1.); panel(put, shell*(np.abs(N[:, 0]) > .5)*(y < -400), (y+736)*sg, z-436, 298, N62)
    dx, dy = P[:, 0]+715, P[:, 1]+1520; panel(put, body*(P[:, 0] < 0)*(N[:, 2] > .25), dx*.835-dy*.55, dx*.55+dy*.835, 300, N62); return C
def plate_uv(m): (u, v), (w, h) = PLATE; g = np.stack([(u+(-325-m.V[:, 0])*2)/MM, (v+(m.V[:, 2]-336)*2)/MM], -1); return np.where(m.N[:, 1:2] > .9, g, np.array(SW['yellow'])/MM)
SPECIAL = {'plate': plate_uv}
def extra(img, K):
    (u, v), (w, h) = PLATE; gx, gy = np.meshgrid((np.arange(int(w*K)+8)-4+.5)/K-w/2, (np.arange(int(h*K)+8)-4+.5)/K-h/2); d = stamp(N62, gx/2, gy/2, 172, 120)[..., None]; y0, x0 = int(v*K)-4, int(u*K)-4; img[y0:y0+gx.shape[0], x0:x0+gx.shape[1]] = np.array(COL['yellow'])*(1-d)+np.array(COL['ink'])*d
