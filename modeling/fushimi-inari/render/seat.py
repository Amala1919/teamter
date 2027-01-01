"""Memory desk: every job that loads Blender asks here first. seat(gb) waits until so much is free; first come, first served; the seat is given back when the process ends."""
import os,json,time,fcntl
W=os.environ.get('FI_WORK') or os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../work/fushimi-inari'); TOTAL=12.5; _mine=[0.]
def _alive(p): return os.path.exists('/proc/%d'%p)
def _edit(f):
    os.makedirs(W,exist_ok=True)
    with open(W+'/seats.lock','w') as l:
        fcntl.flock(l,fcntl.LOCK_EX)
        try: Q=json.load(open(W+'/seats.json'))
        except Exception: Q=[]
        Q=[q for q in Q if _alive(q['pid'])]; r=f(Q); json.dump(Q,open(W+'/seats.json','w')); return r
def seat(gb,name=''):
    """gb: the most the process will need, all in all"""
    import sys
    if _mine[0]>=gb: return
    if not os.environ.get('FI_FIRST') and not _mine[0]: os.nice(12)      # the pictures of main go first
    pid=os.getpid(); name=name or ' '.join(sys.argv)[:60]; t=time.time()
    def enter(Q): Q[:]=[q for q in Q if q['pid']!=pid]; Q.insert(0 if os.environ.get('FI_FIRST') else len(Q),dict(pid=pid,gb=gb,on=0,name=name))
    def look(Q):
        used=sum(q['gb'] for q in Q if q['on']); me=next(q for q in Q if q['pid']==pid); before=[q for q in Q[:Q.index(me)] if not q['on']]
        if not before and (used+gb<=TOTAL or used==0): me['on']=1; return True
        return False
    _edit(enter); told=False
    while not _edit(look):
        if not told: print('waiting for %.1f GB ..'%gb,flush=True); told=True
        time.sleep(1)
    _mine[0]=gb
    if told: print('got the seat after %.0f s'%(time.time()-t),flush=True)
if __name__=='__main__': _edit(lambda Q:[print(q) for q in Q])
