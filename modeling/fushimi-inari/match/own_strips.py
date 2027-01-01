"""The bed beside the paving as photographs 03 and 04 show it: dry blue-grey river stones of 3 to 6 cm up to the posts, sandy soil showing through in places, few leaves -> geo/plants/strip_dry_a..f. A picture asks for them with swap={'strip_open':'strip_dry',...}"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../nature']; import strips as S; from strips import *
def tone(m,nm,rs,soil=(1.75,1.60,1.42)):
    """every stone its own grey: blue-grey, brownish, a few pale or nearly black; the soil dry and sandy"""
    B=m.b['solid']; so=m.names.index('soil') if 'soil' in m.names else -1
    for j in range(len(B['tint'])):
        T=np.asarray(B['tint'][j],float); M_=np.asarray(B['mat'][j]).ravel(); u=rs.random(); c=np.array((.80,.80,.80))*np.exp(rs.normal(0,.20))*((1.10,1.,.86) if u<.22 else (.92,1.,1.09) if u<.60 else (1,1,1))*(1.5 if u>.95 else .6 if u>.88 else 1.)
        T=np.where((M_==nm)[:,None],T*c,T); B['tint'][j]=np.where((M_==so)[:,None],T*soil,T).astype('f4')
def piece(v):
    rs=RNG(1900+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); b.soil(-.036); sand=rs.uniform(-.25,.25),rs.uniform(-.05,.10),rs.uniform(-.28,.28),rs.uniform(-.1,.12); bare=(.55,.9,1.15,.35,1.0,1.3)[v]
    cl=lambda x,y:np.clip(1-bare*np.maximum(np.exp(-((x-sand[0])/.15)**2-((y-sand[1])/.10)**2)*1.25,.9*np.exp(-((x-sand[2])/.08)**2-((y-sand[3])/.07)**2)),.05,1)
    b.pebbles((330,230,120,420,200,70)[v],S.PAVE+.012,.13,mean=.040,level=-.008,clump=cl); b.pebbles((420,300,190,500,260,120)[v],S.PAVE+.008,.14,mean=.022,level=-.014,clump=cl); b.crumbs(70,lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE-.02,.2,k)]); U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE,.14,k)]; n=(6,14,26,9,18,34)[v]; b.leaves(n,U,LF,size=(.035,.075),press=.72,share=[('dry_pale',.12),('dry_tan',.28),('dry_grey',.24),('dry_brown',.32),('dry_red',.04)]); b.twig((2,4,6,3,5,9)[v],U)
    if v in(1,4): b.seedling(rs.uniform(-.2,.2),rs.uniform(.02,.10))
    B_=b.m.b['solid']; nm=b.m.names.index('pebble'); tone(b.m,nm,rs); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../halls'); import wood; wood.heal(b.m); b.done('strip_dry_'+'abcdef'[v],damp=.92,leaves=n)
LITTER=[('dry_pale',.07),('dry_tan',.24),('dry_grey',.24),('dry_brown',.42),('dry_red',.03)]
def lit(v):
    """late autumn: the bed full of dead leaves, pebbles looking out, the cast edging torn loose and snaking about"""
    rs=RNG(2100+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); b.soil(-.034); b.pebbles((200,120,260,90,160,220)[v],S.PAVE+.012,.13,mean=.036,level=-.008); b.pebbles(160,S.PAVE+.008,.14,mean=.021,level=-.013); [b.edging(False) for _ in range((1,2,1,2,1,1)[v])]; U=lambda k:np.c_[rs.uniform(-EX,EX,k),np.clip(rs.normal(.02,.085,k),S.PAVE-.03,.17)]; b.crumbs(160,U); n=(120,170,95,190,140,110)[v]; k1=int(n*.6); b.leaves(k1,U,LC,size=(.026,.066),press=.6,share=LITTER); b.twig((4,7,3,8,5,3)[v],U); b.leaves(n-k1,U,LF,size=(.034,.082),press=.74,share=LITTER)
    nm=b.m.names.index('pebble'); tone(b.m,nm,rs,(.8,.8,.8)); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../halls'); import wood; wood.heal(b.m); b.m.b['leaf']['tint']=[np.asarray(t)*.72 for t in b.m.b['leaf']['tint']]; b.done('strip_lit_'+'abcdef'[v],damp=.95,leaves=n)
def crumblit(v):
    """a metre of paving with the leaves that have blown onto it, most along the joints and the edges"""
    rs=RNG(2200+v); b=Bed(rs); b.H[:]=.0125; n=(70,110,160)[v]; y=lambda k:np.where(rs.random(k)<.42,rs.choice([-.385,.385,-.52,.52],k)+rs.normal(0,.030,k),rs.uniform(-.55,.55,k)); at=lambda k:np.c_[rs.uniform(-.5,.5,k),y(k)]; b.crumbs(n,at,(.003,.016)); b.leaves((34,52,74)[v],at,leaf_kinds(True),size=(.028,.066),press=.90,tilt=.06,share=LITTER); b.leaves((22,32,44)[v],at,leaf_kinds(False),size=(.022,.048),press=.85,tilt=.08,share=LITTER); b.m.b['leaf']['tint']=[np.asarray(t)*1.25 for t in b.m.b['leaf']['tint']]; b.done('crumblit_'+'abc'[v])
if __name__=='__main__': [piece(v) for v in range(6)]; [lit(v) for v in range(6)]; [crumblit(v) for v in range(3)]
