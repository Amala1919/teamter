"""From the pixels of photograph 07 to posts: [x of the free edge at the black foot, y of the black line, thick]; A,B = left and right row of the left tunnel, C,D of the right one."""
from p07 import *
RA=[(171.3,529),(183.8,519.5),(197,511.5),(210,501.5),(221.7,494),(240.5,485.5,1),(248,477),(258,474),(267.5,473.5),(278,472),(286,462.5),(293,457),(300,450.5),(308,449.5),(313.5,441),(318.5,437),(322.8,436),(328,434.5),(333.3,437),(338,425.5),(342.6,423),(347,422.5),(351,419.5),(355.5,417.5),(360.3,415.5),(366,411),(371,409),(377,406.5),(382,404.5),(390.5,401.5),(400.8,399)]
RB=[(575.5,510),(573.6,504),(569.3,498),(565.8,489),(563.8,476),(560,462),(557.8,455),(553.8,452.5),(548.8,445),(546.5,439),(544.5,434),(540.8,430.5),(536,431.5),(532.7,419)]
RC=[(719.3,504),(724.5,498),(727.8,494),(732.8,488.5),(739,478),(746.5,475),(754.8,473),(760.5,467),(768.5,463),(774.5,458),(780,452),(785.6,447.5),(788.6,445),(796,451),(803.5,442),(811.5,444),(819,442),(826,442),(831.8,433),(836.6,429),(844.5,427),(851.5,426),(854.5,424),(857.8,419),(861.8,416),(865.5,413),(868.8,416),(874.5,408),(879.5,403.5),(884.5,405),(889.5,401),(896.5,397),(900.5,393.5),(909.5,391),(913.5,389),(922.5,387),(931.5,382),(936.5,380)]
RD=[(1119,533.5),(1111.3,524.5),(1096,516),(1084.5,508),(1079.5,496.5),(1071.3,498.5),(1063,491.5),(1055.3,482.5),(1045,468,1),(1040,459),(1037,453),(1033.5,446),(1031.3,427),(1028.5,420),(1024.5,416),(1020.3,409),(1014,397)]
def tangent(C,P,r,side):
    """pixel column and row of the edge of an upright post with axis point P (..,3); side -1 = its left edge in the picture"""
    d=P[...,:2]-C.p[:2]; D=np.hypot(d[...,0],d[...,1]); a=np.arctan2(d[...,0],d[...,1])+side*np.arcsin(np.minimum(r/D,.99)); k=np.sqrt(np.maximum(D*D-r*r,1e-6)); Q=np.stack([C.p[0]+np.sin(a)*k,C.p[1]+np.cos(a)*k,P[...,2]],-1); return C.see(Q)[0]
def read(C,Y,row,d,side,r=.0755,lean=.018,smax=17.):
    """s and height of the black line for every reading, when the axes stand d beside the way"""
    q=np.arange(-.4,smax,.01); out=[]; z=np.arange(.3,.85,.005); 
    for t in row:
        x,y=t[:2]; rr=r*(1.25 if len(t)>2 else 1.); best=None
        Q,Z=np.meshgrid(q,z,indexing='ij')
        for it in range(1): px=tangent(C,Y.at(Q,d*1.-np.sign(d)*lean*Z,Z),rr,side); e=np.hypot(px[...,0]-x,px[...,1]-y); i=np.unravel_index(e.argmin(),e.shape); best=(q[i[0]],z[i[1]],e[i])
        out.append(best)
    return np.array(out)
if __name__=='__main__':
    v=A(json.load(open(OUT))['v']); C,zz,L,R,u=parts(v); np.set_printoptions(linewidth=220,suppress=True)
    for n,Y,l,r in (('left tunnel',L,RA,RB),('right tunnel',R,RC,RD)):
        for off in (.82,.86,.90):
            a=read(C,Y,l,off,1); b=read(C,Y,r,-off,-1); print(n,'offset',off,'\n s left ',a[:16,0].round(2),'\n s right',b[:16,0].round(2),'\n step %.3f %.3f'%(np.diff(a[1:,0]).mean(),np.diff(b[1:,0]).mean()),'height',np.median(a[1:,1]).round(3),np.median(b[1:,1]).round(3),'err',a[:,2].max().round(1),b[:,2].max().round(1))
