"""The skin as one coarse cage, +x half only, front -Y, millimetres.

Rows run from the nose to the tail edge, columns from the centre line out and down to the lower edge of the side:
  0 centre  1-2 hood, later canopy or engine cover  3 hood edge / canopy side  4 inner wall of a fender / foot of the canopy
  5-6 top of a fender or of the side deck  7 shoulder  8 side  9 lower edge
The numbers come from photographs: see photos.py for how positions were read off them.
"""
import numpy as np
from mesh import subdiv
class Cage:
    def __init__(s): s.V = []; s.Q = []; s.key = {}; s.cr = {}
    def v(s, k, p):
        if k not in s.key: s.key[k] = len(s.V); s.V.append(np.array(p, float))
        return s.key[k]
    def quads(s, G):
        for i in range(len(G)-1):
            for j in range(len(G[0])-1): s.Q.append([G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]])
    def crease(s, ids, w):
        for a, b in zip(ids[:-1], ids[1:]): s.cr[tuple(sorted((a, b)))] = w
def surface(c, lv): m = subdiv(c.V, c.Q, lv, c.cr); return m if m.N[np.argmax(m.V[:, 2])][2] > 0 else m.flip()
def rows(*r):
    """each row: y, then x,z of the ten columns; a column may carry its own y as x,y,z"""
    out = []
    for y, s in r: out.append([(float(t[0]), float(t[1]) if len(t) == 3 else y, float(t[-1])) for t in (c.split(',') for c in s.split())])
    return out
SKIN = rows(
 (-2262, '0,190 190,190 360,-2258,190 480,-2250,190 580,-2240,200 710,-2215,215 835,-2150,200 898,-2070,180 935,-2000,150 950,-1950,45'),
 (-2200, '0,245 190,245 360,-2195,248 485,-2185,255 585,-2175,285 725,-2155,305 850,-2095,290 920,-2010,255 955,-1950,190 965,-1900,45'),
 (-2070, '0,305 190,305 365,-2065,308 495,-2060,315 590,-2060,380 745,-2060,405 878,-2020,385 952,-1940,330 980,-1875,250 985,-1825,45'),
 (-1900, '0,380 190,380 370,385 500,395 600,485 760,510 900,490 975,-1895,420 990,-1860,330 992,-1810,45'),
 (-1680, '0,478 190,478 370,480 500,-1675,485 605,-1660,600 760,-1650,620 905,-1650,590 975,-1650,520 995,-1650,420 997,-1650,45'),
 (-1468, '0,570 190,-1465,568 370,-1440,560 500,-1400,555 610,-1420,665 760,-1420,692 905,-1430,650 975,-1440,575 995,-1450,470 998,-1450,45'),
 (-1230, '0,755 200,-1215,748 340,-1170,700 470,-1180,640 610,-1200,670 760,-1200,697 905,-1210,655 975,-1220,585 995,-1220,470 998,-1220,45'),
 (-990, '0,875 215,-975,866 350,-940,820 450,-920,750 560,-950,640 730,-960,625 900,-960,605 975,-960,560 995,-960,450 998,-960,45'),
 (-700, '0,955 220,-690,945 355,-660,905 455,-660,850 545,-690,620 720,585 895,570 975,540 995,430 998,45'),
 (-450, '0,968 215,960 335,-440,935 420,-440,875 520,-460,600 720,-470,575 895,-470,560 975,-470,530 995,-470,420 998,-470,45'),
 (-200, '0,970 205,962 315,-210,928 395,-220,862 505,-240,595 720,-240,572 895,-240,557 975,-240,528 995,-240,420 998,-240,45'),
 (0, '0,10,955 195,10,940 295,895 385,-20,800 500,-10,590 720,572 895,560 975,530 995,420 998,45'),
 (250, '0,900 190,880 300,820 400,690 540,590 720,590 895,585 975,545 995,430 998,45'),
 (520, '0,820 190,800 320,740 430,640 560,575 720,610 895,615 975,560 995,430 998,45'),
 (780, '0,718 200,705 340,670 450,610 580,590 730,680 890,690 975,610 995,450 998,45'),
 (1050, '0,645 210,640 360,625 480,600 590,672 730,745 870,735 950,672 980,470 983,45'),
 (1300, '0,612 220,608 370,600 495,610 600,718 715,765 845,740 920,690 942,490 945,45'),
 (1550, '0,585 220,582 370,575 495,590 600,700 710,735 840,715 915,665 938,465 940,45'),
 (1750, '0,558 220,555 370,548 490,540 590,590 710,645 835,625 912,560 933,420 935,45'),
 (1920, '0,530 220,528 370,522 490,1918,512 590,1915,505 710,1912,525 830,1910,520 905,1910,480 928,1910,370 930,1905,45'))
# the front face below the nose edge, down to the splitter: (y offset, height) for columns 0..8; its outer end meets the lower edge of the side
FACE = ((-14, 128), (-22, 52))
TAIL = ((1922, 420), (1918, 300))          # the panel under the tail edge
def skin():
    c = Cage(); G = [[c.v(('G', i, j), p) for j, p in enumerate(r)] for i, r in enumerate(SKIN)]; c.quads(G); E = np.array(SKIN[0])
    F = [G[0][:]]
    for r, (dy, z) in enumerate(FACE):
        row = [c.v(('F', r, j), (E[j][0]*(1.004 if j else 0), E[j][1]+dy*(1 if j < 6 else (9-j)/4), z)) for j in range(9)]
        row.append(G[0][9] if r == len(FACE)-1 else c.v(('F', r, 9), (953, -1975, 100))); F.append(row)
    c.quads(F[::-1])
    T = [G[-1][:9]]
    for r, (y, z) in enumerate(TAIL): T.append([c.v(('T', r, j), (SKIN[-1][j][0]*(.99 if j else 0), y, z if j < 8 else z-8)) for j in range(9)])
    c.quads(T)
    c.crease(G[0], .55); c.crease(G[-1], .85); c.crease([g[7] for g in G[:4]], .25); c.crease([g[7] for g in G[3:12]], .35); c.crease([g[7] for g in G[11:]], .45)
    c.crease([g[3] for g in G[:6]], .35); c.crease([g[4] for g in G[5:15]], .3); c.crease([g[9] for g in G], 1.); c.crease([f[0] for f in F], 0.)
    return c
