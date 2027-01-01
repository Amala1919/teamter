"""where the light meter of an EXR would point: auto.py file.exr"""
import sys,dev,numpy as np
for f in sys.argv[1:]: a=dev.load(f); l=a@np.array([.2126,.7152,.0722]); print(f.split('/')[-1],'median %.5f  exposure for 18%% grey: %.2f   1%% %.5f  99%% %.4f'%(np.median(l),np.log2(.18/max(np.exp(np.log(l+1e-7).mean()),1e-7)),np.quantile(l,.01),np.quantile(l,.99)))
