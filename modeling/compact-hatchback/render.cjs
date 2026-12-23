// render.cjs <glb> <output prefix> ids|look [views] : pictures of the finished GLB.
// ids gives the four orthographic views overlay.py reads; look gives shaded views.
// Needs playwright, and three from this repository's npm install (or THREE_ROOT, the folder that holds node_modules).
const {chromium}=require('playwright');const fs=require('fs');const http=require('http');const path=require('path');
const [,,glb,out,mode,only]=process.argv;
(async()=>{
 const root=process.env.THREE_ROOT||path.join(__dirname,'..','..');const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];let f=u==='/m.glb'?glb:u==='/'?null:path.join(root,u);if(!f){r.setHeader('content-type','text/html');r.end('<!doctype html><body style="margin:0"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script></body>');return}
  r.setHeader('content-type',f.endsWith('.js')?'text/javascript':'application/octet-stream');fs.createReadStream(f).on('error',()=>{r.statusCode=404;r.end()}).pipe(r)}).listen(0);
 const port=srv.address().port;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage();p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:'+port+'/');
 const shots=await p.evaluate(async({mode,only})=>{
  const T=await import('three');const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');const {RoomEnvironment}=await import('three/addons/environments/RoomEnvironment.js');
  const g=await new GLTFLoader().loadAsync('/m.glb');const s=new T.Scene();s.add(g.scene);const res={};
  const R=new T.WebGLRenderer({antialias:mode!='ids',preserveDrawingBuffer:true});R.setPixelRatio(1);document.body.appendChild(R.domElement);
  const views={side:{w:2160,h:1020,sx:1.7908,sy:1.749,ox:1069.5,oy:985,d:[-1,0,0],r:[0,0,1],u:[0,1,0]},front:{w:1280,h:1060,sx:1.68,sy:1.68,ox:637.5,oy:1022,d:[0,0,1],r:[1,0,0],u:[0,1,0]},rear:{w:1280,h:1060,sx:1.69,sy:1.68,ox:625.5,oy:1022,d:[0,0,-1],r:[-1,0,0],u:[0,1,0]},top:{w:2160,h:1200,sx:1.7908,sy:1.781,ox:1069.5,oy:607.5,d:[0,1,0],r:[0,0,1],u:[1,0,0]}};
  if(mode=='ids'){
   let i=1;s.background=new T.Color(0,0,0);R.outputColorSpace=T.LinearSRGBColorSpace;const fam={};
   s.traverse(o=>{if(o.isMesh){const k=++i;o.material=new T.ShaderMaterial({uniforms:{id:{value:k/255}},vertexShader:'varying vec3 n;void main(){n=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 n;uniform float id;void main(){vec3 m=normalize(n);gl_FragColor=vec4(id,m.x*.5+.5,m.y*.5+.5,1.);}',side:2});}});
   for(const k in views){const v=views[k];R.setSize(v.w,v.h);const c=new T.OrthographicCamera(-v.ox*v.sx/1000,(v.w-v.ox)*v.sx/1000,v.oy*v.sy/1000,-(v.h-v.oy)*v.sy/1000,.01,20);
    c.position.set(...v.d.map(x=>x*8));c.up.set(...v.u);c.lookAt(0,0,0);R.render(s,c);res[k]=R.domElement.toDataURL('image/png');}
  }else{
   const pm=new T.PMREMGenerator(R);s.environment=pm.fromScene(new RoomEnvironment(),.04).texture;s.background=new T.Color('#cfd4d8');R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.62;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
   const f=new T.Mesh(new T.CircleGeometry(30,60),new T.MeshStandardMaterial({color:'#aab0b4',roughness:.95}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f);
   const l=new T.DirectionalLight('#fff',2.2);l.position.set(4,7,5);l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-4,right:4,top:4,bottom:-4});l.shadow.bias=-.0004;l.shadow.normalBias=.01;s.add(l);
   s.traverse(o=>{if(o.isMesh&&o!==f){o.castShadow=o.receiveShadow=true;}});
   const cams={f34:[[3.6,1.5,4.6],[0,.65,0],30],r34:[[-3.7,1.7,-4.6],[0,.65,0],30],side:[[-7.5,.9,0],[0,.72,0],30],nose:[[.9,.95,3.6],[.1,.6,1.6],36],tail:[[.9,1.1,-3.6],[0,.75,-1.6],36],top:[[1.2,6.6,2.2],[0,.7,0],32],wheel:[[2.2,.5,1.9],[.8,.4,1.17],30],cab:[[2.4,1.7,1.9],[.3,1.1,.5],34],spo:[[-2.2,1.75,-2.6],[-.5,1.38,-1.45],22],arch:[[-3,.6,1.2],[-.8,.55,1.2],24],lamp:[[1.5,1.2,3.2],[.62,.85,1.5],20],tab:[[-2.2,.35,1.3],[-.8,.55,1.2],18],chin:[[1.9,.5,2.9],[.7,.4,1.55],22],fend:[[1.8,1.5,.6],[.68,.93,.95],24],door:[[3.2,1.3,-1.2],[.8,.6,0],32]};
   for(const k in cams){if(only&&!only.split(',').includes(k))continue;const [a,t,fov]=cams[k];R.setSize(1500,900);const c=new T.PerspectiveCamera(fov,1500/900,.05,60);c.position.set(...a);c.lookAt(...t);R.render(s,c);res[k]=R.domElement.toDataURL('image/png');}
  }
  return res;},{mode,only});
 for(const k in shots)fs.writeFileSync(out+k+'.png',Buffer.from(shots[k].split(',')[1],'base64'));
 await b.close();srv.close();
})();
