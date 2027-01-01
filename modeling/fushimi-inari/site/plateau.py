"""City model (PLATEAU, Kyoto 2025) around the shrine -> ../../work/fushimi-inari/data/bldg.pkl. Source to name: 国土交通省 PLATEAU, edited. Only sizes and places are used; the aerial photo textures are not."""
import os,sys,json,subprocess,urllib.request
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.abspath(H+'/../../work/fushimi-inari/data')
for m in ('52353661','52353662','52353651'):
    u=[f['url'] for c in json.load(urllib.request.urlopen('https://api.plateauview.mlit.go.jp/datacatalog/citygml/m:'+m))['cities'] for f in c['files']['bldg']][0]; g='%s/%s.gml'%(D,m)
    if not os.path.exists(g): urllib.request.urlretrieve(u,g+'.part'); os.rename(g+'.part',g); print(u,os.path.getsize(g)/1e6)
    subprocess.run([sys.executable,'-I',H+'/gml.py',g,'%s/%s.pkl'%(D,m)],check=True)
