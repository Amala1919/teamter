"""Small things the own photographs show beside the way: stakes, ferns, seedlings. things() -> entries for out/place_props.json"""
from own import *
def stakes():
    """split bamboo and wooden stakes stuck in the pebbles"""
    for k,(h,r,c) in enumerate(((.46,.011,(1.5,1.28,.95)),(.62,.012,(1.05,.84,.62)))):
        m=Mesh(); from kit import tube; z=np.array([-.12,0,h*.3,h*.62,h]); tube(m,np.c_[.004*np.sin(z*5+k),.003*np.cos(z*4),z],r*np.array([1,1,.96,.95,.9]),'wood_old',n=14,tint=c,size=(.3,1)); save('props/stake_%d'%k,m)
def gpx(n,x,y,z=0.):
    """place on the ground (s, d) a pixel looks at"""
    C,line,v=cam(n); S,DD=np.meshgrid(v[0]-np.arange(.6,24,.02),np.arange(-1.3,1.3,.01),indexing='ij'); P_,w=C.see(along(line,S.ravel(),-DD.ravel(),z)); e=np.hypot(P_[:,0]-x,P_[:,1]-y)+1e6*(w<.2); i=int(e.argmin()); return float(S.ravel()[i]),float(DD.ravel()[i])
# photograph, thing, foot (pixel), lean to the side and along (degrees), size
WHAT=dict(qt_03=[('props/stake_0',1186,1143,0,0,1.),('props/stake_0',1222,1196,0,-5,1.1),('plants/fern_b',1236,1236,0,0,.28),('plants/seedling_b',1236,1215,0,0,1.5),('plants/seedling_a',1172,975,0,0,1.3)],
 qt_04=[('props/stake_1',183,1178,0,13,.8),('plants/seedling_a',430,1232,0,0,0.70),('plants/seedling_b',520,1278,0,0,0.64),('plants/seedling_b',602,1318,0,0,0.87),('plants/seedling_a',578,1322,0,0,0.52),('plants/seedling_b',693,1372,0,0,0.58),('plants/seedling_a',712,1400,0,0,0.87),('plants/seedling_a',735,1430,0,0,0.64),('plants/seedling_b',330,1222,0,0,0.58)])
def things():
    L=[]; R_=np.random.default_rng(8)
    for n,W in WHAT.items():
        C,line,v=cam(n)
        for g,x,y,ax,ay,k in W:
            s,d=gpx(n,x,y); d=float(np.clip(d,-.66,.66)) if 'stake' in g else d; q,t=line.at(s,-d); z=float(ground(line.at(s)[0])[0])-(.0 if 'stake' in g else .02); M=place((*q[0],z),math.atan2(t[0,1],t[0,0])+(0 if 'stake' in g else R_.uniform(0,6.28)))@turn('x',ax+R_.normal(0,1.5))@turn('y',ay+R_.normal(0,1.5))@np.diag([k,k,k,1.]); L.append(dict(geo=g,m=M[:3].round(5).ravel().tolist())); print(n,g,'s %.2f d %.2f'%(s,d))
    H_=hedge(RIGHT,-1,54.,70.5,3,True)+hedge(LEFT,-1,44.,80.,5,True)+hedge(LEFT,1,44.,79.,6,True)+hedge(RIGHT,1,58.,70.,7)+hedge(RIGHT,-1,45.,54.,31,True)+hedge(RIGHT,1,45.,58.,32,True)+hedge(RIGHT,-1,45.2,64.,33,True); L+=[e for e in H_ if clear(e)]; g3=lambda line,s:A(*line.at(s,0.)[0][0],float(ground(line.at(s,0.)[0])[0])+.3); L+=[veil('veil_31',g3(RIGHT,66.),234.5,35.,8.5,2.7,46000,3,.70),veil('veil_31c',g3(RIGHT,67.3),234.5,35.,6.5,1.9,26000,14,.60,.42),veil('veil_31d',g3(RIGHT,66.5),234.5,35.,21.,4.6,30000,15,.62,1.1),cable('cable_31',-1,66.2,70.4,33,RIGHT,(.9,.62,.42),.60,.0085),veil('veil_31b',g3(RIGHT,61.5),234.5,35.,11.,3.2,60000,4,.68),veil('veil_03',g3(LEFT,60.5),106.,47.,9.,4.6,24000,5,.72),veil('veil_03b',g3(LEFT,61.),90.,88.,5.2,4.4,30000,6,.86),veil('veil_03c',g3(LEFT,79.4),106.,47.,7.,2.6,26000,8,.58),spare('spare_15',10.08,-.995),cable('cable_15a',-1,1.2,12.2,31),cable('cable_15b',1,2.,12.4,32)]
    R2=np.random.default_rng(22); s=8.6
    while s<13.2: k=R2.uniform(.66,.84); q,_=LEFT.at(s,-1.48+R2.normal(0,.05)); L.append(dict(geo='plants/shrub_b_near',m=(place((*q[0],float(ground(q)[0])-.04),R2.uniform(0,6.28))@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist())); s+=R2.uniform(.30,.50)
    R2=np.random.default_rng(23)      # dense young trees behind the other tunnel: the far end of photograph 03 is dark
    for x,y in [[223.76, -68.48], [224.61, -68.14], [223.28, -67.74], [224.14, -67.41], [222.81, -66.98], [223.68, -66.67], [222.32, -66.19], [223.2, -65.91]]: k=R2.uniform(1.35,1.65); L.append(dict(geo='plants/under_a_mid',m=(place((x,y,float(ground([[x,y]])[0])-.06),R2.uniform(0,6.28))@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist()))
    for s,k in ((9.9,.92),(10.7,.98),(11.5,.95),(12.3,.9)): q,_=LEFT.at(s,-1.98); L.append(dict(geo='plants/under_c_near',m=(place((*q[0],float(ground(q)[0])-.05),s*2.3)@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist()))
    R2=np.random.default_rng(21); s=59.6
    while s<65.: k=R2.uniform(.78,.98); q,_=LEFT.at(s,-1.62+R2.normal(0,.05)); L.append(dict(geo='plants/'+str(R2.choice(['shrub_b_near','shrub_a_near'])),m=(place((*q[0],float(ground(q)[0])-.04),R2.uniform(0,6.28))@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist())); s+=R2.uniform(.26,.46)      # the strip between the two tunnels is overgrown
    for g,s,d,k,a in (('under_c_near',64.35,-2.05,.98,.4),('shrub_a_near',65.15,-1.72,1.02,2.1),('under_c_near',62.9,-2.1,.95,4.)):      # leaves that the sun must pass before it reaches the floor of photograph 31
        q,_=RIGHT.at(s,d); L.append(dict(geo='plants/'+g,m=(place((*q[0],float(ground(q)[0])-.05),a)@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist()))
    return L
REACH={'fern_b':.6,'under_b_near':.85,'shrub_b_near':.55,'fern_a':.6,'shrub_a_near':.6,'under_c_near':.95,'under_a_mid':1.05}
def clear(e):
    """no twig reaches into a tunnel"""
    k=np.hypot(*np.array(e['m'])[[0,4]]); return min(abs(float(l.sd([[e['m'][3],e['m'][7]]])[1][0])) for l in (LEFT,RIGHT))>.97+REACH[e['geo'][7:]]*k
def spare(name,s,d,r=.072,top=2.02):
    """a post that stands behind the row where two others lean apart"""
    from kit import tube; q,_=LEFT.at(s,d); m=Mesh(); z=np.linspace(.46,top,24); tube(m,np.c_[0*z,0*z,z],r*(1-.035*z),'shu_mid',n=28,ends=False,tint=(.86,.78,.80)); z=np.array([-.2,0,.2,.47]); tube(m,np.c_[0*z,0*z,z],r*1.02*np.ones(4),'sumi_foot',n=28,ends=False); save('props/'+name,m); return dict(geo='props/'+name,m=np.c_[np.eye(3),A(*q[0],float(ground(LEFT.at(s,0.)[0])[0]))].round(5).ravel().tolist())
def cable(name,side,s0,s1,seed,line=LEFT,tint=(3.2,3.1,2.9),d0=.655,r=.0062):
    """a grey cable for the lamps, laid along the foot of the posts: one length from end to end, here on top of the stones, there under the leaves"""
    R=np.random.default_rng(seed); from kit import tube; s=np.arange(s0,s1,.03); k=len(s); from scipy.ndimage import gaussian_filter1d as gf; n=lambda w:(lambda q:q/q.std())(gf(R.normal(0,1,k),w/.03)); d=side*(d0+.022*n(.10)+.016*n(.35)); q,_=line.at(s,d); z=ground(line.at(s,0.)[0])-.012+.011*np.clip(n(.16)+.35,-1.5,1.3); c=A(*q[0],z[0]); m=Mesh(); dust=np.repeat((3.2+.9*n(.2)).clip(1.4,5.5),15)[:,None]*A(1.,.97,.90); tube(m,np.c_[q,z]-c,r,'black_rubber',n=14,ends=True,tint=tint); save('props/'+name,m); return dict(geo='props/'+name,m=np.c_[np.eye(3),c].round(5).ravel().tolist())
def veil(name,at,az,el,dist,r,n,seed,cover=.5,grain=1.):
    """a branch high above the way, seen by nobody: what the sun lets through between its leaves breaks up the stripes on the floor"""
    R=np.random.default_rng(seed); a,e=math.radians(az),math.radians(el); u=A(math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)); x=unit(np.cross(u,A(0,0,1))); y=np.cross(x,u); q,_=(at if isinstance(at,tuple) else (at,0)); c=A(*q[:2],q[2])+u*dist
    from kit import move; from scipy.ndimage import gaussian_filter as gf; N=160; f=lambda s:(lambda g:g/g.std())(gf(R.normal(0,1,(N,N)),s*N/(2*r))); F=f(.42*grain)+.75*f(.15*grain)+.45*f(.055*grain); th=np.quantile(F,1-cover); P=R.uniform(-r,r,(n*4,2)); i=np.clip(((P+r)/(2*r)*N).astype(int),0,N-1); P=P[(F[i[:,0],i[:,1]]+R.normal(0,.16,len(P))>th)&(np.hypot(*P.T)<r)][:n]; k=len(P); w=R.normal(0,.5,k); C=c+P[:,:1]*x+P[:,1:]*y+w[:,None]*u
    d=unit(R.normal(0,1,(k,3))); s=unit(np.cross(d,unit(R.normal(0,1,(k,3))))); l=R.uniform(.030,.060,k)[:,None]; b=l*R.uniform(.20,.30,(k,1)); C=C-A(*q); V=np.stack([C-d*l,C-d*l*.25+s*b,C+d*l*.45+s*b*.75,C+d*l,C+d*l*.45-s*b*.75,C-d*l*.25-s*b],1); T=np.array([(0,1,5),(1,2,5),(2,4,5),(2,3,4)]); m=Mesh(); m.add('solid',V.reshape(-1,3),(T[None]+6*np.arange(k)[:,None,None]).reshape(-1,3),np.zeros((6*k,2)),'strand',nrm=np.repeat(np.cross(d,s),6,0),tint=(.5,.8,.3)); save('plants/'+name,m); return dict(geo='plants/'+name,m=move(*[float(x) for x in q])[:3].ravel().tolist())
def hedge(line,side,s0,s1,seed,tall=False):
    """young growth outside the posts: keeps the gaps between them dark, lets the sun in above 2 m"""
    R_=np.random.default_rng(seed); L=[]
    for d,step,kinds in ((1.72,.40,('fern_a','fern_b')),(2.1,.62,('under_b_near','shrub_b_near','under_b_near','fern_a')),(2.9,.75,('shrub_a_near','under_c_near','shrub_b_near')),(4.1,1.1,('under_a_mid','under_c_near','under_a_mid')))+(((5.0,.85,('under_a_mid','under_a_mid')),) if tall else ()):
        s=s0+R_.uniform(0,.5)
        while s<s1:
            q,_=line.at(s,side*(d+R_.normal(0,.16))); z=float(ground(q)[0]); k=R_.uniform(.8,1.05)*(1.42 if d>4.5 else 1.); L.append(dict(geo='plants/'+kinds[int(R_.integers(len(kinds)))],m=(place((*q[0],z-.05),R_.uniform(0,6.28))@np.diag([k,k,k,1.]))[:3].round(5).ravel().tolist())); s+=step*R_.uniform(.75,1.3)
    return L
if __name__=='__main__': stakes(); things()
