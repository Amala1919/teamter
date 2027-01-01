import sys; import place as M_; from place import *; import p32,io,contextlib
ln,a,b,st=sys.argv[1],*map(float,sys.argv[2:5]); line=dict(L=LEFT,R=RIGHT)[ln]
ls=M_.least_squares
def quick(f,x0,**k): k['max_nfev']=25; return ls(f,x0,**k)
M_.least_squares=quick
for s0 in np.arange(a,b,st):
    o=io.StringIO()
    with contextlib.redirect_stdout(o): stand('x',p32,line,s0,starts=(0.,))
    print(ln,s0,o.getvalue().split('\n')[0][2:135],flush=True)
