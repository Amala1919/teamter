"""Stone lanterns, hewn as distance fields: the tall one of six sides with rolled corners (2.1 m, 献燈 on the shaft), and an old squat one of four sides (1.4 m), eaten by weather and moss."""
from sdf import *
from lanterns import pane,WARM
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_g={}
def sign(c,w):
    """signed distance (metres) to a letter of width w; returns a function of (x, z) from its middle"""
    from scipy.ndimage import distance_transform_edt as E,map_coordinates
    if c not in _g: n=160; g=glyph(c); X,Y=np.meshgrid((np.arange(n)+.5)/n*1.2-.1,(np.arange(n)+.5)/n*1.2-.1); m=shapely.contains_xy(g,X,Y); _g[c]=(E(~m)-E(m))*1.2/n
    return lambda x,z:map_coordinates(_g[c],[((z/w+.5)+.1)/1.2*160-.5,((x/w+.5)+.1)/1.2*160-.5],order=1,mode='nearest')*w
def prof(R,z,P):
    """distance (roughly) to a turned shape given as radius over height"""
    P=np.array(P); return np.maximum(np.maximum((R-np.interp(z,P[:,1],P[:,0]))*.8,z-P[-1,1]),P[0,1]-z)
def field(o):
    N=o['n']; h=np.pi/N; seed=o['seed']; er=o['erode']
    def f(p0):
        p=p0+np.stack([vn(p0,seed+i,.30) for i in range(3)],-1)*er*1.1; x,y,z=p.T; R=np.hypot(x,y); a=np.arctan2(x,-y); k=np.floor((a+h)/(2*h)); b=np.abs((a+h)%(2*h)-h); sgn=np.sign((a+h)%(2*h)-h); X,Y=R*np.cos(b),R*np.sin(b); cc,ct=R*np.cos(b-h),R*np.sin(h-b); rad=er*1.2+.004
        def hexa(ap,z0,z1,r=.010): r=r+rad; half=(ap-r)*np.tan(h); d2=np.where(Y>half,np.hypot(np.maximum(X-ap+r,0),Y-half),X-ap+r); d2=np.where((Y>half)&(X<ap-r),Y*0+np.maximum(X-ap+r,cc-(ap-r)/np.cos(h)),d2); q=np.stack([d2,np.abs(z-(z0+z1)/2)-(z1-z0)/2+r],-1); return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
        D=o['D']; d=np.full(len(p),9.)
        for ap,z0,z1 in D['base']: d=np.minimum(d,hexa(ap,z0,z1))
        if 'panel' in D: ap,zc,hz=D['panel']; w=ap*np.tan(h)*.66; cu=np.abs(z-zc)-hz*(.62+.38*np.abs(np.cos(Y/w*np.pi*1.5)))*(Y<w); m=np.maximum(cu,Y-w); d=d+.005*np.exp(-(np.abs(m)/.0045)**2)*(X>ap-.03)+.0025*sst(.002,-.002,m)*(X>ap-.03)
        def lotus(P,n,amp,d,tip):
            """ring of petals, a second ring showing between them; tip 0 = points down, 1 = up"""
            s=np.clip((z-P[0][1])/(P[-1][1]-P[0][1]),0,1); s=s if tip else 1-s; H=0.
            for sh,k_,en in ((.5,.45,.99),(0.,1.,.90)): u=np.abs((a*n/(2*np.pi)+sh)%1-.5)*2; e_=sst(-.035,.05,en-.30*u**2.2-s)*sst(1.0,.90,u); H=np.maximum(H,k_*e_*(.62+.38*np.sqrt(np.clip(1-u*u,0,1)))*(1-.25*np.exp(-((en-.30*u**2.2-s-.10)/.04)**2)))
            return smin(d,prof(R,z,P)-amp*(H-.3),.005+er)
        if 'low' in D: d=lotus(D['low'],D['petals'],.016,d,0)
        d=smin(d,prof(R,z,D['shaft']),.010+er)
        for z0,r,w in D['rings']: q=np.hypot(R-(r-w),z-z0)-w; d=smin(d,np.maximum(q,-9),.006+er)
        if 'up' in D: d=lotus(D['up'],D['petals'],.016,d,1)
        for c,z0,w in D.get('signs',()): 
            m=(np.abs(z-z0)<w)&(np.abs(x)<w*.8)&(y<0); g=sign(c,w)(a[m]*D['rs'],z[m]-z0); d[m]+=.0055*sst(.0012,-.0030,g)
        ap,z0,z1=D['mid']; d=smin(d,hexa(ap,z0,z1,.006),.006+er)
        if o['n']==6: v=np.abs(z-(z0+z1)/2-.014*np.sin(Y*sgn*2*np.pi/.095)); d=d+.0035*np.exp(-(v/.005)**2)*(X>ap-.02)*(Y<ap*.5)
        ap,z0,z1,t=D['box']; w=hexa(ap,z0-.004,z1+.02,.004); inn=hexa(ap-t,z0+.012,z1-.006,.01); kk=k.astype(int)%N; front=(kk==0)|(kk==N//2); ww,wz=D['win']; zc=(z0+z1)/2; op=np.where(front,np.maximum(np.abs(z-zc)-wz,Y-ww),9.)
        if N==6: cy=Y*sgn; rn=np.hypot(cy,z-zc-.045)-.032; cr=np.maximum(rn,-(np.hypot(cy-.018,z-zc-.045)-.030)); op=np.where((kk%6==1)|(kk%6==5),rn,op); op=np.where((kk%6==2)|(kk%6==4),cr,op)
        else: op=np.where(~front,np.hypot(Y,z-zc)-min(ww,wz)*.9,op)
        w=smax(w,-np.maximum(op,.5*ap-X),.003+er*.5); fr=np.where(front,np.maximum(np.abs(z-zc)-wz-.014,Y-ww-.014),9.); w=np.where(front&(X>ap*.8),w+.004*sst(.003,-.003,np.abs(op-.007)-.007)*0,w); box_=smax(w,-inn,.003); d=smin(d,box_,.004+er*.5)
        # roof: hollow curve, eaves rising to the corners, corners rolled up
        re,z0,z1,th,lift=D['roof']; Rc=re/np.cos(h); s=np.clip(X/re,0,1.15); up=lift*np.clip(cc/Rc,0,1.1)**5; zt=z0+th+(z1-z0-th)*np.clip(1-s,0,1)**1.55+up; zb=z0+.9*up+.012*np.clip(1-s,0,1); e=np.maximum(np.maximum((z-zt)*.72,(zb-z)*.95),(X-re)*.95); e=smax(smax((z-zt)*.72,(zb-z)*.95,.016),(X-re)*.95,.018); rid=D.get('ridge',0); e=smin(e,np.maximum(np.maximum(np.hypot(np.maximum(ct-rid,0),np.maximum(z-zt-rid*.35,0))-.012,zb-z),cc-Rc),.010) if rid else e; d=smin(d,e,.008)
        if 'curl' in D:
            cr,cz,ro,rw=D['curl']; u=cc-cr; v=z-cz; rr=np.hypot(u,v); th_=np.arctan2(v,u); g=np.full(len(p),9.)
            for i in range(3): tt=(-th_+2*np.pi*i)+np.pi*.10; tt=np.where(tt<-.3,9e9,tt); r_=ro*(1-.20*tt/np.pi); ok=tt<2*np.pi*1.45; g=np.minimum(g,np.where(ok,np.abs(rr-r_+.016)-.0165*(1-.12*tt/np.pi),9.))
            g=np.minimum(g,rr-ro*.22); g=np.maximum(g,rr-ro-.02); g=smax(g,ct-rw,.008); d=smin(d,g,.010)
        d=smin(d,prof(R,z,D['neck']),.008)
        if N==6: d=lotus(D['cup'],8,.010,d,1)
        jr,jz,jp=D['jewel']; q=p-A(0,0,jz); l=L(q); pol=np.arctan2(R,q[:,2]); d=smin(d,(l-jr*(1+jp*np.exp(-(pol/.30)**2)))*.85,.006)
        d=d+er*(.55*vn(p0,seed+11,.060)+.30*vn(p0,seed+12,.022)+1.1*np.clip(vn(p0,seed+13,.10)-1.0,0,1.2))
        return np.maximum(d,-.12-z)
    return f
TALL=dict(n=6,erode=.0016,seed=3,hi=(.47,2.14),glass=.0,D=dict(base=[(.365,-.3,.155),(.300,.150,.335)],panel=(.300,.245,.055),low=[(.285,.325),(.292,.345),(.262,.392),(.190,.428),(.150,.440)],petals=12,shaft=[(.150,.42),(.128,.47),(.119,.56),(.116,.95),(.122,1.01),(.135,1.03)],rs=.119,rings=[(.475,.142,.018),(.742,.146,.021),(.716,.131,.010),(.768,.131,.010)],signs=[('献',.880,.150),('燈',.600,.150)],up=[(.130,1.015),(.165,1.03),(.222,1.075),(.238,1.105),(.232,1.12)],mid=(.248,1.112,1.215),box=(.172,1.215,1.465,.038),win=(.058,.072),roof=(.300,1.462,1.745,.052,.050),ridge=.020,curl=(.330,1.592,.074,.040),neck=[(.112,1.68),(.098,1.735),(.100,1.765)],cup=[(.085,1.755),(.108,1.785),(.100,1.812)],jewel=(.088,1.890,.42)))
OLD=dict(n=4,erode=.0048,seed=8,hi=(.46,1.48),D=dict(base=[(.330,-.3,.110)],low=[(.27,.09),(.25,.14),(.19,.185)],petals=8,shaft=[(.185,.10),(.150,.20),(.138,.34),(.146,.50),(.160,.56)],rs=.14,rings=[(.345,.166,.024)],mid=(.230,.548,.668),box=(.172,.668,.905,.042),win=(.070,.070),roof=(.370,.895,1.170,.085,.045),ridge=.014,neck=[(.105,1.10),(.095,1.165),(.100,1.185)],jewel=(.088,1.262,.35)))
def make(name,o,cell,target):
    f=field(o); w,top=o['hi']; v,t,n=mesh(f,(-w,-w,-.13),(w,w,top),cell,target,top=8); a=np.clip(run(f,v+n*.02)/.02,0,1.2); b=np.clip(run(f,v+n*.06)/.06,0,1.2); sk=.5*a+.5*b; m0=Mesh(); hol=np.clip(1.1-sk,0,1)
    old=o['n']==4; up=np.clip(n[:,2],0,1); low=np.clip(1-v[:,2]/(.9 if old else .55),0,1); mo=np.clip((1.0 if old else .35)+(1.4 if old else .8)*up+2.0*low**1.3+1.0*hol+.7*wave(v,31,.30),0,3); tt=(1.06-.60*hol**1.1)[:,None]*(1+.08*wave(v,33,.5)[:,None])*A(1.06,1.05,1.04)*(1.-.30*np.clip(wave(v*A(1,1,.35),34,.35),0,1)*(1-up))[:,None]
    boxuv(m0,v,t,n,'granite_old',off=(.3,.7),tint=tt,size=np.c_[mo,np.clip(.8+1.1*hol+.4*wave(v,35,.2),0,3)]); _,z0,z1,th=o['D']['box']; ap=o['D']['box'][0]; ww,wz=o['D']['win']; zc=(z0+z1)/2
    for s in ('off','on'):
        on=s=='on'; m=Mesh(); m.join(m0); y=-(ap-th*.62)
        for a_ in (0,180):      # wooden lattice with paper in the two windows
            q=Mesh(); W_,Hz=ww+.006,wz+.006; k=dict(mat='wood_old',bev=.0015,tint=(.55,.5,.45))
            for x0,x1,zz0,zz1 in ((-W_,-W_+.010,-Hz,Hz),(W_-.010,W_,-Hz,Hz),(-W_,W_,-Hz,-Hz+.010),(-W_,W_,Hz-.010,Hz)): block(q,(x0,y-.006,zc+zz0),(x1,y+.006,zc+zz1),**k)
            block(q,(-.003,y-.004,zc-Hz+.005),(.003,y+.003,zc+Hz-.005),**k); [block(q,(-W_+.005,y-.0035,zc+d-.003),(W_-.005,y+.0025,zc+d+.003),**k) for d in (-.024,.024)]
            pane(q,flat(0,y+.0045,zc),2*W_-.004,2*Hz-.004,'pane',on,.30); q.quad('solid',[(W_,y+.0055,zc-Hz),(-W_,y+.0055,zc-Hz),(-W_,y+.0055,zc+Hz),(W_,y+.0055,zc+Hz)],'paper',glow=.3 if on else 0.,tint=WARM if on else (.8,.78,.7)); m.join(q,turn('z',a_))
        lathe(m,[(0,0),(.018,.001),(.022,.006),(.020,.050),(.008,.066),(0,.070)],'paper',at=(0,0,z0+.014),n=18,glow=3. if on else 0.,tint=WARM if on else (.9,.87,.8)); done('%s_%s'%(name,s),m,height=top,light_z=zc)
if __name__=='__main__':
    W=sys.argv[1:]
    if not W or 'tall' in W: make('lantern_stone',TALL,.0045,150000)
    if not W or 'old' in W: make('lantern_stone_old',OLD,.0045,110000)
