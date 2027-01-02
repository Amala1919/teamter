"""All surfaces of the shrine: layers.py [names ...] [-r pixels]   writes pictures and materials.json into work/fushimi-inari/tex. See SPEC.md, 'Surfaces'."""
import os,sys; os.environ.setdefault('OMP_NUM_THREADS','1'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time; from tx import L,make,BAKED; import s_paint,s_stone,s_wood,s_ground,s_misc,s_front,s_court
if __name__=='__main__':
    a=sys.argv[1:]; R=int(a[a.index('-r')+1]) if '-r' in a else None; a=a[:a.index('-r')]+a[a.index('-r')+2:] if '-r' in a else a; todo=[n for n in L if n not in BAKED and (not a or any(n==x or (x.endswith('*') and n.startswith(x[:-1])) for x in a))]
    # a surface of 4096 points needs several GB for a minute: ask at the memory desk like every render (measured: see the line 'peak')
    import importlib.util as iu,resource; q=iu.spec_from_file_location('seat',os.path.dirname(os.path.abspath(__file__))+'/../render/seat.py'); m=iu.module_from_spec(q); q.loader.exec_module(m); m.seat(4.5,'layers '+' '.join(todo)[:40])
    for n in todo: t=time.time(); make(n,R); print('   %.0f s'%(time.time()-t),flush=True)
    print('peak %.2f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
