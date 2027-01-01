"""The bed beside the paving as photographs 03 and 04 show it: dry blue-grey river stones of 3 to 6 cm up to the posts, sandy soil showing through in places, few leaves -> geo/plants/strip_dry_a..f. A picture asks for them with swap={'strip_open':'strip_dry',...}"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../nature']; import strips as S; from strips import *
def tone(m,nm,rs):
    """every stone its own grey: blue-grey, brownish, a few pale or nearly black; the soil dry and sandy"""
    B=m.b['solid']; so=m.names.index('soil') if 'soil' in m.names else -1
    for j in range(len(B['tint'])):
        T=np.asarray(B['tint'][j],float); M_=np.asarray(B['mat'][j]).ravel(); u=rs.random(); c=np.array((.80,.80,.80))*np.exp(rs.normal(0,.20))*((1.10,1.,.86) if u<.22 else (.92,1.,1.09) if u<.60 else (1,1,1))*(1.5 if u>.95 else .6 if u>.88 else 1.)
        T=np.where((M_==nm)[:,None],T*c,T); B['tint'][j]=np.where((M_==so)[:,None],T*(1.75,1.60,1.42),T).astype('f4')
def piece(v):
    rs=RNG(1900+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); b.soil(-.036); sand=rs.uniform(-.25,.25),rs.uniform(-.05,.10),rs.uniform(-.28,.28),rs.uniform(-.1,.12); bare=(.55,.9,1.15,.35,1.0,1.3)[v]
    cl=lambda x,y:np.clip(1-bare*np.maximum(np.exp(-((x-sand[0])/.15)**2-((y-sand[1])/.10)**2)*1.25,.9*np.exp(-((x-sand[2])/.08)**2-((y-sand[3])/.07)**2)),.05,1)
    b.pebbles((330,230,120,420,200,70)[v],S.PAVE+.012,.13,mean=.040,level=-.008,clump=cl); b.pebbles((420,300,190,500,260,120)[v],S.PAVE+.008,.14,mean=.022,level=-.014,clump=cl); b.crumbs(70,lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE-.02,.2,k)]); U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE,.14,k)]; n=(6,14,26,9,18,34)[v]; b.leaves(n,U,LF,size=(.035,.075),press=.72,share=[('dry_pale',.12),('dry_tan',.28),('dry_grey',.24),('dry_brown',.32),('dry_red',.04)]); b.twig((2,4,6,3,5,9)[v],U)
    if v in(1,4): b.seedling(rs.uniform(-.2,.2),rs.uniform(.02,.10))
    B_=b.m.b['solid']; nm=b.m.names.index('pebble'); tone(b.m,nm,rs); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../halls'); import wood; wood.heal(b.m); b.done('strip_dry_'+'abcdef'[v],damp=.92,leaves=n)
if __name__=='__main__': [piece(v) for v in range(6)]
