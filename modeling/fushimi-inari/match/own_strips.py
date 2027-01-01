"""The bed beside the paving as photographs 03 and 04 show it: dry blue-grey river stones of 3 to 6 cm up to the posts, sandy soil showing through in places, few leaves -> geo/plants/strip_dry_a..f. A picture asks for them with swap={'strip_open':'strip_dry',...}"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../nature']; import strips as S; from strips import *
def piece(v):
    rs=RNG(1900+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); b.soil(-.036); sand=rs.uniform(-.25,.25),rs.uniform(-.05,.10); bare=(0,0,.55,0,.35,.8)[v]
    cl=lambda x,y:np.clip(1-bare*np.exp(-((x-sand[0])/.13)**2-((y-sand[1])/.09)**2)*1.25,.05,1)
    b.pebbles(430,S.PAVE+.012,.13,mean=.040,level=-.008,clump=cl); b.pebbles(520,S.PAVE+.008,.14,mean=.022,level=-.014,clump=cl); b.crumbs(70,lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE-.02,.2,k)]); U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(S.PAVE,.14,k)]; n=(5,8,11,6,9,13)[v]; b.leaves(n,U,LF,size=(.035,.075),press=.72,share=[('dry_pale',.12),('dry_tan',.28),('dry_grey',.24),('dry_brown',.32),('dry_red',.04)]); b.twig(2,U)
    if v in(1,4): b.seedling(rs.uniform(-.2,.2),rs.uniform(.02,.10))
    B_=b.m.b['solid']; nm=b.m.names.index('pebble'); [B_['tint'].__setitem__(j,np.where(np.asarray(B_['mat'][j]).reshape(-1,1)==nm,np.asarray(B_['tint'][j])*(1.15,1.18,1.20),B_['tint'][j])) for j in range(len(B_['tint']))]; b.done('strip_dry_'+'abcdef'[v],damp=.92,leaves=n)
if __name__=='__main__': [piece(v) for v in range(6)]
