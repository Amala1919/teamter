"""The two big surfaces, as coarse cages: lower body and cabin. +x half only, mirrored by subdiv()."""
import numpy as np
from mesh import subdiv
def lerp(a, b, t): return np.asarray(a, float)*(1-t)+np.asarray(b, float)*t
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
# ---- lower body: shoulder line along the side (x, y, z), front to rear
SHO = np.array([(872,-1680,520),(918,-1570,612),(938,-1450,694),(943,-1277,752),(943,-1100,768),(943,-900,770),(942,-775,770),(938,-752,766),(826,-744,712),(822,-600,712),(822,-300,724),(822,0,736),(825,240,746),
 (846,430,752),(886,590,757),(918,780,760),(938,1000,760),(943,1277,760),(940,1490,755),(930,1660,745)], float)
FRO = np.array([(0,-2045,598),(180,-2036,594),(362,-2000,576),(525,-1938,540),(665,-1858,508),(785,-1775,500)], float)       # nose edge, centre to corner
REA = np.array([(0,1880,652),(180,1874,654),(370,1856,660),(550,1822,674),(720,1768,700),(845,1712,726)], float)
CY = [-2045,-1930,-1790,-1560,-1330,-1085,-840,-765,-744,-600,-300,0,240,430,590,780,1000,1277,1610,1880]
FX = np.array([0,.2,.4,.6,.76,.9,1])
HT = {1:[685,682,668,634,606,606],2:[733,731,719,690,668,682],3:[785,783,773,752,728,738],4:[825,823,816,795,768,763],5:[840,838,832,816,786,770]}
BELT = {6:770,7:766,8:752,9:757,10:778,11:798,12:812,13:822,14:815,15:800,16:785,17:776,18:762}
def body():
    c = Cage(); n = len(SHO); T = [[None]*7 for _ in range(n)]
    for i in range(n):
        for j in range(7):
            if j == 6: p = SHO[i]
            elif i == 0: p = FRO[j]
            elif i == n-1: p = REA[j]
            else:
                x = FX[j]*SHO[i][0]; f = min(1, i/5) if i < 9 else min(1, (n-1-i)/3)
                y = CY[i]+(SHO[i][1]-CY[i])*FX[j]**2
                if i < 5: xe = np.interp(FX[j], FX, np.r_[FRO[:, 0], SHO[0][0]]); x = xe*(1-i/5)+x*i/5
                z = HT[i][j] if i in HT else (BELT[i] if j == 5 else 735)
                p = (x, y, z)
            T[i][j] = c.v(('T', i, j), p)
    c.quads(T)
    # curtain below the shoulder: outward offset and height, front centre -> side -> rear centre
    edge = [T[0][j] for j in range(7)]+[T[i][6] for i in range(1, n)]+[T[n-1][j] for j in range(5, -1, -1)]; E = np.array([c.V[k] for k in edge]); m = len(E)
    nrm = np.zeros((m, 2)); nrm[:7] = [(0,-1),(.12,-1),(.28,-1),(.45,-.9),(.6,-.8),(.75,-.66),(.88,-.47)]; nrm[7:7+n-1] = (1, 0); nrm[7] = (.97,-.2); nrm[7+n-2] = (.92, .4); nrm[-6:] = [(.6,.8),(.42,.9),(.25,.97),(.12,1),(.05,1),(0,1)]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    K = {0:([42,72,85,85,78,60],[550,465,360,250,150,92]), 2:([46,80,94,94,86,66],[525,440,345,245,150,92]), 4:([42,82,100,102,96,78],[455,395,325,240,150,92]), 6:([30,58,72,74,70,56],[470,405,330,240,150,92]),
         8:([20,28,32,32,30,24],[655,570,440,310,190,100]), 9:([18,25,28,28,26,22],[715,630,480,330,200,110]), 13:([22,28,29,29,27,24],[730,640,490,340,220,130]),
         14:([24,36,41,37,28,16],[668,610,500,390,280,180]), 18:([24,36,41,37,28,16],[690,620,505,390,280,180]), 20:([20,27,30,30,27,22],[715,640,500,350,230,150]), 23:([17,23,26,26,24,20],[722,640,490,340,220,130]),
         24:([8,14,19,20,19,17],[715,640,500,360,240,140]), 25:([10,24,34,38,38,34],[700,630,500,370,250,150]), 28:([24,44,52,50,46,36],[640,570,490,410,340,290]), 31:([25,42,48,46,40,30],[612,545,480,420,365,325])}
    ks = sorted(K); W = [edge]
    for r in range(6):
        off = np.interp(range(m), ks, [K[k][0][r] for k in ks]); z = np.interp(range(m), ks, [K[k][1][r] for k in ks]); W.append([c.v(('W', t, r), (0 if t in (0, m-1) else E[t][0]+nrm[t][0]*off[t], E[t][1]+nrm[t][1]*off[t], z[t])) for t in range(m)])
    c.quads([w[::-1] for w in W])      # same winding as the top
    c.crease(edge[:6], .3); c.crease(edge[8:14], .72); c.crease(edge[14:21], .45); c.crease(edge[21:26], .7); c.crease(edge[27:], .5)
    for r in range(1, 7): c.crease([W[r-1][13], W[r][13]], .8); c.crease([W[r-1][14], W[r][14]], .8)
    c.crease([T[7][j] for j in range(4, 7)], .7)
    c.crease(W[1][14:20], .75); c.crease(W[4][14:19], .45); c.crease([T[i][4] for i in range(1, 6)], .5); c.crease([T[i][3] for i in range(2, 6)], .3)
    return c
# ---- cabin: roof grid (centre to rail), side (rail to belt), rear face
YC = [-1094,-950,-760,-560,-380,-247,-60,150,400,650,900,1150,1400,1600,1760]; ZC = [832,884,957,1015,1064,1097,1119,1128,1120,1104,1074,1038,1000,972,956]
YR = [-752,-690,-585,-450,-300,-165,0,180,410,650,900,1140,1370,1550,1690]; XR = [708,686,650,612,578,556,545,541,540,538,536,533,531,529,526]; ZR = [768,800,862,935,1003,1044,1061,1064,1058,1046,1024,994,955,920,892]
YB = [-712,-640,-540,-410,-270,-130,20,190,415,650,900,1140,1380,1570,1700]; XB = [742,746,750,753,755,757,758,760,762,766,774,788,806,786,735]; ZB = [742,750,757,766,776,787,798,808,820,826,812,786,756,728,704]
def cabin():
    c = Cage(); n = len(YC); fx = [0,.32,.6,.83,1]; fz = [0,.05,.2,.5,1]; G = []
    for i in range(n):
        row = []
        for j in range(5): row.append(c.v(('G', i, j), (XR[i]*fx[j], YC[i]+(YR[i]-YC[i])*(fx[j]**2.4), ZC[i]+(ZR[i]-ZC[i])*fz[j])))
        for j, (t, u) in enumerate(((.27,.3),(.58,.62),(1.,1.),(1.05,1.3))):    # t outward, u down
            row.append(c.v(('G', i, 5+j), (XR[i]+(XB[i]-XR[i])*t, YR[i]+(YB[i]-YR[i])*min(t, 1), ZR[i]+(ZB[i]-ZR[i])*u)))
        G.append(row)
    c.quads(G); last = G[-1]
    y = [1768,1792,1826,1850]; z = [902,818,728,640]; R = [last[:5]]
    for r in range(4):
        q = c.V[last[5+r]]; R.append([c.v(('R', r, j), (lerp(0, q[0], fx[j]), y[r]+(q[1]-y[r])*fx[j]**2.6, z[r]+(q[2]-z[r])*fx[j]**2)) for j in range(4)]+[last[5+r]])
    c.quads(R)
    c.crease([g[4] for g in G[:7]], .35); c.crease([g[4] for g in G[6:]], .25); c.crease(last[:5], .8); c.crease(last[4:], .45); c.crease(R[2], .2)
    return c
def surface(c, lv): m = subdiv(c.V, c.Q, lv, c.cr); return m if m.N[np.argmax(m.V[:, 2])][2] > 0 else m.flip()
