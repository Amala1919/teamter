import sys; import place; from place import *; import p32,io,contextlib
for ln,line in (('L',LEFT),('R',RIGHT)):
    for s0 in [float(x) for x in sys.argv[1].split(',')]:
        b=io.StringIO()
        with contextlib.redirect_stdout(b): C,v=stand('x',p32,line,s0)
        print(ln,s0,b.getvalue().split('\n')[0][2:150],flush=True)
