"""Local frame of the scene: metres, x east, y north, z = height above sea level; origin 34.96714 N 135.77267 E (in front of the tower gate)."""
import math,os
LAT0,LON0=34.96714,135.77267; a=6378137.0; f=1/298.257222101; e2=f*(2-f); s=math.sin(math.radians(LAT0)); N=a/math.sqrt(1-e2*s*s); M=a*(1-e2)/(1-e2*s*s)**1.5
KX=math.radians(1)*N*math.cos(math.radians(LAT0)); KY=math.radians(1)*M
WORK=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../work/fushimi-inari'); DATA=WORK+'/data'
def xy(lon,lat): return (lon-LON0)*KX,(lat-LAT0)*KY
