"""All surfaces of the shrine: layers.py [names ...] [-r pixels]   writes pictures and materials.json into work/fushimi-inari/tex. See SPEC.md, 'Surfaces'."""
import os,sys; os.environ.setdefault('OMP_NUM_THREADS','1'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time; from tx import L,make; import s_paint,s_stone,s_wood,s_ground,s_misc,s_front
if __name__=='__main__':
    a=sys.argv[1:]; R=int(a[a.index('-r')+1]) if '-r' in a else None; a=a[:a.index('-r')]+a[a.index('-r')+2:] if '-r' in a else a; todo=[n for n in L if not a or any(n==x or (x.endswith('*') and n.startswith(x[:-1])) for x in a)]
    for n in todo: t=time.time(); make(n,R); print('   %.0f s'%(time.time()-t),flush=True)
