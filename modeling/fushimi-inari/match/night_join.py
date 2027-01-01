"""Puts a part that was rendered again (night_shot.py .. box=x0,y0,x1,y1 with the same w) back into the whole render of qt_33: same scene, same camera, same size. Prints how well both agree at the border; mean below .1 stop is fine.
night_join.py <whole.npy> <part.npy> <x0> <y0> <out.npy>   x0 y0 = upper left corner of the box in pixels of the photograph. The picture in the quiz has its lantern corner (box=640,230,880,420) from such a second render, because the bulb had lit the roof of its own lantern."""
import sys
import numpy as np; from scipy.ndimage import gaussian_filter as gf
a=np.load(sys.argv[1]).astype('f4'); b=np.load(sys.argv[2]).astype('f4'); n=a.shape[0]; k=n/1280; x0=round(float(sys.argv[3])*k); y0=round(float(sys.argv[4])*k); h,w=b.shape[:2]; print('crop',b.shape,'at',x0,y0)
A=a[y0:y0+h,x0:x0+w]; best=min(((np.abs(np.log2(gf(A[4:-4,4:-4].mean(2),1)+1e-4)-np.log2(gf(np.roll(b,(dy,dx),(0,1))[4:-4,4:-4].mean(2),1)+1e-4)).mean()),dx,dy) for dx in (-2,-1,0,1,2) for dy in (-2,-1,0,1,2)); print('best offset (mean difference in stops, dx, dy)',best)
e=8; r=np.zeros((h,w),bool); r[:e]=r[-e:]=r[:,:e]=r[:,-e:]=True; q=np.log2((gf(b.mean(2),2)+1e-4)/(gf(A.mean(2),2)+1e-4)); print('border ring: mean %.3f stops, largest %.3f'%(q[r].mean(),np.abs(q[r]).max()))
m=np.zeros((h,w)); m[12:-12,12:-12]=1; m=gf(m,4)[...,None]; c=a.copy(); c[y0:y0+h,x0:x0+w]=A*(1-m)+b*m; np.save(sys.argv[5],c)
