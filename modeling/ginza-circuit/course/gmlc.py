import math
LON0,LAT0=139.7655,35.6735
a=6378137.0; f=1/298.257222101; e2=f*(2-f); s=math.sin(math.radians(LAT0)); N=a/math.sqrt(1-e2*s*s); M=a*(1-e2)/(1-e2*s*s)**1.5
KX=math.radians(1)*N*math.cos(math.radians(LAT0)); KY=math.radians(1)*M