"""Smaller copies of the surfaces for pictures that would otherwise not fit into memory: paint and stone 2800 points wide, the rest 2048, lettering as it is -> work/tex_2800. Only what is newer is made again. own_shot.py uses them with tl=2800"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from fi import *; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
OUT_=WORK+'/tex_2800'
def main():
    os.makedirs(OUT_,exist_ok=True); n=0
    for f in sorted(os.listdir(TEX)):
        a,b=TEX+'/'+f,OUT_+'/'+f
        if not os.path.isfile(a) or f[-4:] not in('.jpg','.png') or f.startswith('contact') or '.tmp' in f: continue
        if os.path.exists(b) and os.path.getmtime(b)>=os.path.getmtime(a): continue
        if os.path.lexists(b): os.remove(b)
        lim=2800 if f[:4] in('shu_','sumi','gran','pebb','soil') else 2048; i=Image.open(a); w,h=i.size
        if f[:5]=='sign_' or max(w,h)<=lim: os.symlink(a,b); continue
        k=lim/max(w,h); i.resize((round(w*k),round(h*k)),Image.BOX if k<.55 else Image.LANCZOS).save(b,**(dict(quality=95,subsampling=0) if f.endswith('.jpg') else dict(compress_level=2))); n+=1
    print('made',n,'of',len(os.listdir(OUT_)))
if __name__=='__main__': main()
