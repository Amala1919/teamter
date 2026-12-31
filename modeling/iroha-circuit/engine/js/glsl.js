// Shader text of the mountain. World axes: x east, y north, z up, metres. Light unit: 1 = 40,000 cd/m2 (real values / 400), so that the film stage keeps its usual numbers.
// Light: sun with three shadow pictures near the eye and a light field (field.bin) for everything farther; sky as nine numbers per colour; mist and distance by formula.

export const HEAD = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp usampler2D; precision highp sampler2DShadow;
#define PI 3.14159265
#define TAU 6.2831853
float sat(float x){ return clamp(x, 0., 1.); }
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec3 rgbm(vec4 c){ return c.rgb*c.a*16.; }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056, .00583715)))); }
`;

// heights and light field: used in vertex shaders too
export const FIELD = /* glsl */`
uniform sampler2D uH, uField; uniform vec4 uGrid, uFieldR; uniform vec2 uGridN;
float groundAt(vec2 p){ return texelFetch(uH, ivec2(clamp((p-uGrid.xy)*uGrid.w+.5, vec2(0.), uGridN-1.)), 0).r; }
vec4 field(vec2 p){ vec4 f = textureLod(uField, (p-uFieldR.xy)*uFieldR.zw, 0.); return vec4(f.xy*f.xy*160., f.z, f.w*f.w*40.); }      // shade of mountains, shade of trees (metres above ground), share of the sky, height of the trees
`;

export const VERT = FIELD + /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 cameraPosition; uniform float uTime;
in vec4 aPos, aNrm, aTint, aL0, aL1; in vec2 aUV;
out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vT; out vec3 vE; out vec4 vX; out float vH; flat out int vL; flat out float vSeed; out vec3 vQ; out vec2 vR;      // vQ, vR: place seen from the eye and uv without its offset, fine enough for derivatives far from the origin
void main(){
  mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz; vUV = vec2(M[0].w, M[1].w)+aUV*M[2].w; vT = vec4(aTint.rgb*aTint.rgb*2., aTint.a*aTint.a*64.); vSeed = aNrm.w*.5+.5; vL = int(aPos.w+.5);
  vE = rgbm(aL0); vX = aL1; vP = p; vQ = mat3(M)*aPos.xyz+(M[3].xyz-cameraPosition); vR = aUV*M[2].w; vN = aNrm.xyz; vH = max(p.z-groundAt(p.xy), 0.)+.2; gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.));
}`;

// light, sky, shadow, mist
export const LIGHT = FIELD + /* glsl */`
uniform vec3 cameraPosition; uniform float uTime; uniform vec3 uSun, uSunD, uSH[9], uLampK; uniform sampler2D uSky; uniform vec2 uSkyG; uniform sampler2D uNoise; uniform vec4 uMist, uIn; uniform vec3 uAir;
#ifdef SHADOW
uniform sampler2DShadow uSM; uniform mat4 uSMat[3]; uniform vec4 uSMi;
#endif
vec3 irr(vec3 n){ return max(uSH[0]*.282095+.488603*(uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x)+1.092548*(uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[7]*n.x*n.z)+uSH[6]*.315392*(3.*n.z*n.z-1.)+uSH[8]*.546274*(n.x*n.x-n.y*n.y), vec3(0.)); }
vec3 skyAt(vec3 d, float lod){ vec2 u = vec2(atan(d.y, d.x)/TAU, acos(clamp(d.z, -1., 1.))/PI); return lin(textureLod(uSky, u, lod).rgb)*uSkyG.x; }
// what a mirror sees: sky above the tree line, forest below it (b = share of the sky at that place)
vec3 refl(vec3 P, vec3 R, float rough, float b){
  float hor = mix(.95, .03, sqrt(sat(b))), n = texture(uNoise, vec2(atan(R.y, R.x)*.9+P.x*.004, P.y*.004)).x-.5; float el = R.z+n*.16*(1.-b*.6), w = .04+rough*.55; float up = smoothstep(hor-w, hor+w, el); vec3 s = skyAt(normalize(vec3(R.xy, max(R.z, .02))), 1.+rough*7.);
  float to = sat(dot(R.xy, -uSunD.xy)*.5+.5); vec3 wood = vec3(.17, .085, .032)*(uSun*(.03+.2*to)*sat(.35+b)+irr(vec3(0., 0., 1.))*.3); vec3 low = vec3(.075, .06, .045)*(irr(vec3(0., 0., 1.))*b+uSun*.05); return mix(mix(low, wood, smoothstep(-.12, .02, R.z)), s, up);
}
#ifdef SHADOW
float smTap(int c, vec3 q, float r, float a){ vec2 px = uSMi.xy*r; float s = 0.; mat2 m = mat2(cos(a), sin(a), -sin(a), cos(a));
#if QUALITY > 0
  const int K = 6;
#else
  const int K = 4;
#endif
  for (int i = 0; i < K; i++){ float t = (float(i)+.5)/float(K), g = float(i)*2.39996; vec2 o = m*vec2(cos(g), sin(g))*sqrt(t); s += texture(uSM, vec3(q.xy+o*px, q.z)); } return s/float(K); }
#endif
// sunlight that arrives: x = near the eye from the shadow pictures, far from the field. h = height above ground, leaf = 1 for foliage
float sunAt(vec3 P, vec3 N, float h, vec4 f, float dist, float leaf){
  float m = smoothstep(-1., 1.6, h-f.x+.4), far = m*mix(mix(mix(.10, .3, leaf), .5, leaf*smoothstep(150., 600., dist)), 1., smoothstep(-1.5-leaf, 1.5+leaf*3., h-f.y+.4)), s = far;
#ifdef SHADOW
  if (m <= 0.) return 0.; float a = ign(gl_FragCoord.xy)*TAU; float nl = sat(dot(N, uSunD)); vec3 off = N*(.02+.05*(1.-nl));
  for (int c = 0; c < NCAS; c++){ vec3 q = (uSMat[c]*vec4(P+off*(c == 0 ? 1. : c == 1 ? 2.2 : 6.)*(1.-leaf*.6), 1.)).xyz; vec3 lo = vec3(float(c)/float(NCAS), 0., 0.); vec2 u = vec2((q.x-lo.x)*float(NCAS), q.y); vec2 e = min(u, 1.-u); float in_ = min(e.x, e.y); if (in_ > .004 && q.z > 0. && q.z < 1.){ float v = m*smTap(c, q, c == 0 ? 2.6 : c == 1 ? 2. : 1.6, a); s = c == NCAS-1 ? mix(far, v, smoothstep(.004, .08, in_)) : v; break; } }
#endif
  return s;
}
// light of sky and lit surroundings. b = share of the sky, up = height within the trees
vec3 ambient(vec3 N, vec4 f, float h){
  float in_ = f.w > .5 ? sat(h/f.w) : 1., b = mix(f.z, 1., in_*in_); float glow = smoothstep(-4., 8., f.w*.8+4.-f.x);      // are the crowns above in the sun
  vec3 E = irr(N)*mix(b, 1., .08); E += uSun*vec3(1.05, .8, .5)*(.016+.075*(1.-b))*glow*(.75+.25*N.z); return E;
}
float mistAmount(vec3 a, vec3 d, float L){      // height mist (thick at the valley floor) along a ray, plus thin air everywhere
  float H = uMist.y, h0 = max(a.z-uMist.x, -20.)/H, k = d.z/H; float x = abs(k*L) < 1e-3 ? L : (1.-exp(-clamp(k*L, -40., 60.)))/k; return uMist.z*exp(-h0)*x;
}
vec4 haze(vec3 P, out vec3 T){
  vec3 d = P-cameraPosition; float L = length(d); d /= max(L, 1e-3); float m = mistAmount(cameraPosition, d, L)*uIn.x, air = L*exp(-max(min(cameraPosition.z, P.z)-900., 0.)/2600.);
  vec3 ext = uAir*air+m; T = exp(-ext); float mu = dot(d, uSunD); vec3 hor = skyAt(normalize(vec3(d.xy+vec2(1e-5), .10)), 5.)*.6; float g = .72, hg = (1.-g*g)/pow(1.+g*g-2.*g*mu, 1.5)*.25/PI, g2 = (1.-.2)/pow(1.2-.894*mu, 1.5)*.08;
  vec2 pc = cameraPosition.xy+d.xy*min(L, 260.); float sv = mix(uMist.w, smoothstep(-8., 14., mix(cameraPosition.z, P.z, min(L, 260.)/L)-groundAt(pc)-field(pc).x), .55);      // is that air in the sun
  vec3 mist = irr(vec3(0., 0., 1.))*.23+uSun*(hg*.6+.02)*sv; vec3 airC = hor*vec3(.84, .94, 1.08)+uSun*g2*.10*mix(.35, 1., sv); float w = m/max(m+uAir.g*air, 1e-6); return vec4(mix(airC, mist, w), 1.-T.g);
}
vec3 veil(vec3 col, vec3 P){ vec3 T; vec4 h = haze(P, T); vec3 c = col*T+h.rgb*(1.-T)*uIn.x; return any(isnan(c)) || any(isinf(c)) ? vec3(.02) : max(c, 0.); }
vec3 fresnel(vec3 f0, float c, float rough){ return f0+(max(vec3(1.-rough), f0)-f0)*pow(1.-c, 5.); }
float ggx(float nh, float a){ float a2 = a*a, d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float vis(float nl, float nv, float a){ float k = a*.5+.05; return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)); }
vec3 sunSpec(vec3 N, vec3 V, float rough, vec3 f0){ float nl = sat(dot(N, uSunD)); if (nl <= 0.) return vec3(0.); vec3 H = normalize(uSunD+V); float a = max(rough*rough, .003); return uSun*nl*min(ggx(sat(dot(N, H)), a), 400.)*vis(nl, max(dot(N, V), .03), a)*fresnel(f0, sat(dot(V, H)), 0.); }
uniform vec4 uHead[2]; uniform vec3 uHeadD, uHeadC; uniform float uHeadOn;
float beam(vec3 d){ vec3 f = uHeadD, r = normalize(cross(f, vec3(0., 0., 1.))), u = cross(r, f); float x = dot(d, r), y = dot(d, u), z = dot(d, f); if (z <= 0.) return 0.; x /= z; y /= z; float core = exp(-x*x*9.-(y+.045)*(y+.045)*260.)*1.5, wide = exp(-x*x*2.2-(y+.1)*(y+.1)*42.)*.42, cut = 1.-smoothstep(-.02, .025, y-max(-x, 0.)*.12); return (core+wide)*mix(.045, 1., cut); }
vec3 head(vec3 P, vec3 N, vec3 alb){ if (uHeadOn < .01) return vec3(0.); vec3 s = vec3(0.); for (int i = 0; i < 2; i++){ vec3 L = uHead[i].xyz-P; float r2 = dot(L, L); if (r2 > 8000.) continue; L /= sqrt(r2); s += beam(-L)/r2*sat(dot(N, L)); } return s*alb/PI*uHeadC*uHeadOn; }
`;

// the forest floor: leaf litter, rock on steep places, dry grass, gravel
export const SOIL = /* glsl */`
uniform sampler2DArray uA, uN; uniform vec4 uLay[NLAY*2];
vec3 lake(vec3 P, vec3 V, float dist){
  float fl = exp(-dist*.004); vec2 n = (texture(uNoise, P.xy*.0385+uTime*.004).xy+texture(uNoise, P.xy*.015-uTime*.003).zw-1.)*.05*fl+(texture(uNoise, P.xy*.0025).xy-.5)*.015; vec3 N = normalize(vec3(n, 1.)); float nv = sat(dot(N, V)); vec3 R = reflect(-V, N); R.z = abs(R.z)+.08;      // a flat ray would read the ground below the horizon of the sky picture
 
  return refl(P, R, .06, .93)*(.02+.98*pow(1.-nv, 5.))+vec3(.006, .012, .011)*irr(vec3(0., 0., 1.))+sunSpec(N, V, .12, vec3(.02))*.6; }
void one(int l, vec2 p, vec2 dx, vec2 dy, float k, out vec4 A, out vec4 B){ vec2 s = uLay[l*2].xy*k; A = textureGrad(uA, vec3(p*s, l), dx*s, dy*s); B = textureGrad(uN, vec3(p*s, l), dx*s, dy*s); }
void soil(vec3 P, vec3 Ng, float dist, float open, out vec3 alb, out vec3 N, out float rough, out float ao){
  vec2 p = P.xy, dx = dFdx(p), dy = dFdy(p); vec4 m0 = texture(uNoise, p*.0131), m1 = texture(uNoise, p*.097), m2 = texture(uNoise, p*.0027); float steep = Ng.z+(m1.x-.5)*.22+(m0.w-.5)*.1;
  float wr = smoothstep(.72, .60, steep), wg = smoothstep(.52, .68, m0.y+(m1.y-.5)*.35+(open-.55)*.75), wv = smoothstep(.74, .82, m0.z+(m1.z-.5)*.35);
  vec4 A, B, a, b; vec2 r = mat2(.8, .6, -.6, .8)*p; vec2 rx = mat2(.8, .6, -.6, .8)*dx, ry = mat2(.8, .6, -.6, .8)*dy; one(LLITTER, p, dx, dy, 1.6, A, B);
#if QUALITY > 0
  one(LLITTER, r+7.3, rx, ry, 1.13, a, b); float f = smoothstep(.35, .65, m1.w+(a.a-A.a)*.5); f = mix(f, 1., smoothstep(8., 40., dist)*.6); A = mix(A, a, f); B = mix(B, b, f);
#endif
  if (wg > .01){ one(LGRASS, p, dx, dy, 1., a, b); a.rgb *= mix(vec3(1.05, 1.02, .9), vec3(.98, 1.2, .72), smoothstep(.25, .65, m2.y+(m1.x-.5)*.3)*smoothstep(.55, .85, open)*smoothstep(.84, .95, Ng.z)); float w = sat(wg*1.4+(a.a-A.a)*.8-.2)*step(.01, wg); A = mix(A, a, w); B = mix(B, b, w); }
  if (wv > .01){ one(LGRAVEL, r, rx, ry, 1., a, b); float w = sat(wv*1.5+(a.a-A.a)-.25); A = mix(A, a, w); B = mix(B, b, w); }
  { float hu = smoothstep(.5, .72, m1.x*.55+m0.z*.5+(.5-A.a)*.35)*(1.-wg)*smoothstep(120., 40., dist); A.rgb = mix(A.rgb, vec3(.066, .047, .032)*(.6+.9*A.a), hu*.65); float mo = smoothstep(.02, .3, wr)*smoothstep(.95, .4, wr)*smoothstep(.45, .65, m1.y); A.rgb = mix(A.rgb, vec3(.05, .066, .02)*(.5+A.a), mo*.7); }      // humus shows between the leaves, moss round the stones
  vec2 n2 = B.xy*2.-1.; N = normalize(Ng+vec3(n2, 0.)*1.1); alb = A.rgb; rough = B.z; ao = B.w;
  if (wr > .01){      // rock is seen from the side
    vec3 an = pow(abs(Ng), vec3(4.)); float wx = an.x/(an.x+an.y+1e-4); vec2 q1 = P.yz, q2 = P.xz; vec4 a2, b2; one(LROCK, q1, dFdx(q1), dFdy(q1), 1., a, b); one(LROCK, q2, dFdx(q2), dFdy(q2), 1., a2, b2); a = mix(a2, a, wx); b = mix(b2, b, wx); vec2 nr = b.xy*2.-1.;
    vec4 a3, b3; one(LROCK, q1*.27+m0.x, dFdx(q1)*.27, dFdy(q1)*.27, 1., a3, b3); a.rgb *= mix(vec3(1.), a3.rgb/max(lum(a3.rgb), .02)*mix(.6, 1.35, a3.a), .55);
    vec3 t = normalize(vec3(-Ng.y, Ng.x, 1e-3)); vec3 Nr = normalize(Ng+t*nr.x*1.2+vec3(0., 0., 1.)*nr.y*1.2); float moss = smoothstep(.55, .75, m1.y+Ng.z*.25-.1)*(1.-.6*open)*mix(1., .3, smoothstep(35., 80., dist)), ledge = 0.;
#if QUALITY > 0
    float big = smoothstep(22., 60., dist);      // from afar a face shows its large forms: buttresses, dry pale parts, water streaks, ledges with leaves
    if (big > .01){ vec2 q = mix(P.xz, P.yz, step(.5, wx)), qx = mix(dFdx(q2), dFdx(q1), step(.5, wx)), qy = mix(dFdy(q2), dFdy(q1), step(.5, wx)); vec4 c1, d1, c2, d2; one(LROCK, q+m0.x*3., qx, qy, .045, c1, d1); one(LROCK, q*mat2(.9, .43, -.43, .9)+31., qx, qy, .012, c2, d2);
      float H = c1.a*.5+c2.a*.5+(m0.y-.5)*.35, tone = mix(.55, 1.45, smoothstep(.32, .68, H)), st = texture(uNoise, vec2(q.x*.045+m0.z*.04, P.z*.0055)).x*.6+texture(uNoise, vec2(q.x*.13, P.z*.016)).y*.4, dry = smoothstep(.36, .56, m2.w*.5+H*.5+(m0.x-.5)*.35);
      a.rgb = mix(a.rgb, vec3(.33, .30, .255)*(.55+.9*a3.a), (.22+.62*dry)*big); a.rgb *= mix(1., tone*mix(1., .58, smoothstep(.52, .68, st)), big); vec2 nb = (d1.xy*2.-1.)*1.1+(d2.xy*2.-1.)*1.3; Nr = normalize(Nr+(t*nb.x+vec3(0., 0., 1.)*nb.y)*big); ledge = smoothstep(.47, .6, H+(m1.x-.5)*.3)*smoothstep(.4, .54, Ng.z)*big; }
#endif
    a.rgb = mix(a.rgb, vec3(.045, .058, .018)*(.6+a.a), moss*.6); float w = sat(wr*1.6+(a.a-A.a)*.9-.3); w = mix(w, wr, smoothstep(30., 90., dist))*(1.-.85*ledge); alb = mix(alb, a.rgb, w); N = normalize(mix(N, Nr, w)); rough = mix(rough, b.z, w); ao = mix(ao, b.w, w);
  }
  float mac = (m0.x-.5)*.55+(m2.y-.5)*.7+(m1.z-.5)*.25; alb *= vec3(1.+mac, 1.+mac*.92, 1.+mac*.8); alb *= mix(vec3(1.), vec3(1.12, .92, .8), smoothstep(.5, .75, m2.x));
}
`;

export const TERRV = FIELD + /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 cameraPosition; uniform sampler2D uTH, uTN, uNear; uniform vec4 uTG, uShell; uniform vec2 uTGN; uniform sampler2DArray uA;
in vec3 position; in vec4 iT; out vec3 vP; out float vC; out float vTop; out float vK;
void main(){ vec2 g = clamp(iT.xy+position.xy*iT.z, vec2(0.), uTGN-1.); float h = texelFetch(uTH, ivec2(g), 0).r; vec3 p = vec3(uTG.xy+g*uTG.z, h);
#ifndef FAR
  vec4 n = texelFetch(uTN, ivec2(g), 0); float e = n.z*20.-4.; p.z -= (.45*smoothstep(8.4, 6.6, e)+1.2*smoothstep(3.4, 1.6, e)+2.6*smoothstep(7.4, 5., e)*smoothstep(.55, .75, length(n.xy*2.-1.)/.9))*step(.25, n.w);      // on steep ground the bank strips are the surface near the road: keep well under them
  float D = textureLod(uNear, (p.xy-uGrid.xy)/vec2(3910., 3040.), 0.).r*510.; float nz = sqrt(max(1.-dot(n.xy*2.-1., n.xy*2.-1.), 0.)); vec4 f = field(p.xy);
  float steep = smoothstep(.5, .66, nz), dry = step(p.z, 1269.5)*step(.996, nz); float own = smoothstep(238., 280., D)*steep*(1.-dry), d = distance(p.xy, cameraPosition.xy), far = smoothstep(1., 5., f.w)*steep, fs = smoothstep(uShell.x, uShell.y, d); far *= smoothstep(0., .25, fs); vC = max(own, far); float top = mix(f.w*mix(fs*.62, .82, smoothstep(uShell.z, uShell.w, d)), mix(6.5, 11., smoothstep(uShell.z, uShell.w, d)), own);
  if (vC > 0.){ float q = textureLod(uA, vec3(p.xy/80., LFOREST), max(iT.z*.9, 1.)).a; top = max(top+(q-.55)*13./max(1., iT.z*.45), 1.); } vTop = top*vC*smoothstep(4., 13., e+step(n.w, .08)*20.); p.z += vTop;      // the crowns come down to the ground beside the road, or one looks in under them
#else
  vC = 1.; vTop = 9.; vec2 lo = uGrid.xy+70.+iT.z*uTG.z*1.5, hi = uGrid.xy+(uGridN-1.)*uGrid.z-70.-iT.z*uTG.z*1.5; if (all(greaterThan(p.xy, lo)) && all(lessThan(p.xy, hi))) p.z -= 60.; if (p.z < 1269.3 && p.z > 1268. && p.x < -1000.) vC = 0.;
#endif
  vK = position.z; p.z -= position.z*iT.z*uTG.z*1.6; vP = p; gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.)); }`;
export const TERRF = /* glsl */`
uniform sampler2D uTN; uniform vec4 uTG; uniform vec2 uTGN; uniform float uRoadD; uniform sampler2D uTint; uniform vec4 uTintR;
in vec3 vP; in float vC; in float vTop; in float vK; out vec4 oC;
void main(){
  vec2 q = ((vP.xy-uTG.xy)*uTG.w+.5)/uTGN; vec4 nm = texture(uTN, q); vec3 Ng = vec3(nm.xy*2.-1., 0.); Ng.z = sqrt(max(1.-dot(Ng.xy, Ng.xy), .02)); vec3 D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist;
#ifndef FAR
  float re = nm.z*20.-4.; if ((re < mix(2.3, 6., smoothstep(.3, .5, length(nm.xy*2.-1.))*smoothstep(95., 70., dist)*smoothstep(.6, .95, nm.w)) && dist < uRoadD && nm.w > .08) || (vK > .01 && nm.w < .8)) discard; vec4 f = field(vP.xy);      // beyond the drawn road strips the terrain closes the gap and shows the road itself
  float open = f.z;
#else
  vec2 lo = uGrid.xy+25., hi = uGrid.xy+(uGridN-1.)*uGrid.z-25.; if (all(greaterThan(vP.xy, lo)) && all(lessThan(vP.xy, hi))) discard; vec2 fe = vec2(greaterThan(vP.xy, lo))*vec2(lessThan(vP.xy, hi)); vec4 f = vec4(0., 0., .95, 0.); 
#endif
  { vec3 gn = normalize(cross(dFdx(vP), dFdy(vP))); if (gn.z < 0.) gn = -gn; Ng = normalize(mix(Ng, gn, smoothstep(.62, .42, gn.z)*(1.-vC)*smoothstep(400., 200., dist))); }
  float cn = vC; vec3 alb, N; float rough, ao, h = .2;
  if (vP.z-vTop < 1269.05 && Ng.z > .998 && vP.x < -1465. && cn < .5){      // the lake
vec3 W = vP; if (cameraPosition.z > 1269.3) W = cameraPosition-V*min((cameraPosition.z-1268.95)/max(V.z, 1e-4), dist*1.3);      // one level for both grids
oC = vec4(veil(lake(W, V, dist), vP), 1.); return; }
  if (cn < .995) soil(vP, Ng, dist, open_, alb, N, rough, ao);
  if (cn > .005){      // crowns from above
    vec2 p = vP.xy, dx = dFdx(p), dy = dFdy(p); vec4 a, b, a2, b2; one(LFOREST, p, dx, dy, 1., a, b); vec4 m = texture(uNoise, p*.0019), mm = texture(uNoise, p*.0113); mat2 R = mat2(.28, .96, -.96, .28);
#if QUALITY > 0
    one(LFOREST, R*p+31., R*dx, R*dy, .77, a2, b2); vec2 nn = transpose(R)*(b2.xy*2.-1.); float k = smoothstep(.42, .58, mm.z+(a2.a-a.a)*.35); a = mix(a, a2, k); b = mix(b, vec4(nn*.5+.5, b2.zw), k);
#endif
    float near = smoothstep(900., 250., dist); if (near > .01){ one(LCANOPY, R*p, R*dx, R*dy, 1., a2, b2); a.rgb *= mix(vec3(1.), .45+1.1*vec3(a2.a), near*.8); b.xy += (transpose(R)*(b2.xy*2.-1.))*.35*near; }
    float hi = smoothstep(1150., 1750., vP.z+(m.x-.5)*300.), grey = lum(a.rgb); vec3 c = a.rgb; c = mix(c, vec3(grey)*vec3(1.05, .92, .82)*.8, hi*.7); c *= 1.+(m.y-.5)*.7+(mm.x-.5)*.5; c = mix(c, c*vec3(.45, .62, .5), smoothstep(.62, .72, m.z+(mm.y-.5)*.25)); { float w = texture(uNoise, p*.00061).y+(m.y-.5)*.3; c *= mix(vec3(1.), vec3(.88, 1.12, .95), smoothstep(.42, .66, w)); c *= mix(vec3(1.), vec3(1.18, 1.02, .8), smoothstep(.55, .4, w)); c = mix(c, vec3(lum(c)), .34*smoothstep(500., 4500., dist)); }
#ifndef FAR
    { vec4 tc = texture(uTint, (vP.xy+(mm.xy-.5)*14.-uTintR.xy)*uTintR.zw); c = mix(c, tc.rgb*tc.rgb*clamp(lum(a.rgb)/.115, .35, 2.2), tc.a*.8); }
#else
    { vec4 g1 = texture(uNoise, p*.0009), g2 = texture(uNoise, p*.0041); float gr = smoothstep(.54, .62, g1.x*.6+g2.y*.4), la = smoothstep(.55, .66, g1.z*.5+g2.w*.5), hg = smoothstep(1350., 1900., vP.z+(g2.x-.5)*300.); vec3 k = mix(vec3(.37, .19, .06), vec3(.44, .3, .09), la); k = mix(k, vec3(.34, .08, .04), smoothstep(.62, .7, g2.z)*.7); k = mix(k, vec3(.06, .1, .05), gr*.85); k = mix(k, vec3(.2, .165, .13), hg*.8); c = mix(c, k*clamp(lum(a.rgb)/.115, .45, 1.9), .72); }
#endif
    { float fl = smoothstep(250., 1400., dist)*.72; { float g = lum(c); c = mix(c, g*vec3(1.62, .98, .42), .45*smoothstep(200., 900., dist)); } b.xy = mix(b.xy, vec2(.5), fl); c = mix(c, c*clamp(.115/max(lum(a.rgb), .02), .5, 1.8), fl); }      // less grain far away
    float cliff = smoothstep(.66, .5, Ng.z+(mm.w-.5)*.14); c = mix(c, vec3(.115, .105, .095)*(.6+.8*mm.x), cliff);
    float ss = smoothstep(.15, .75, a.a); vec2 n2 = b.xy*2.-1.; vec3 Nc = normalize(Ng+vec3(n2, 0.)*mix(1.9, .5, cliff)); float ac = mix(.42, 1., ss); 
    if (cn > .995){ alb = c; N = Nc; rough = .9; ao = ac; } else { alb = mix(alb, c, cn); N = normalize(mix(N, Nc, cn)); rough = mix(rough, .9, cn); ao = mix(ao, ac, cn); } h = mix(.2, max(vTop, 6.), cn);
  }
#ifndef FAR
  { float rd = smoothstep(2.6, 1.4, re)*smoothstep(.1, .3, nm.w); alb = mix(alb, vec3(.055, .056, .06), rd); N = normalize(mix(N, vec3(0., 0., 1.), rd)); rough = mix(rough, .85, rd); }
#endif
  float sh = sunAt(vP, Ng, h, f, dist, cn); float nl = dot(N, uSunD), wrap = mix(sat(nl), sat((nl+.28)/1.28), cn); vec3 L = uSun*sh*wrap; float glow = pow(sat(dot(-V, uSunD)), 5.)*cn*sh; vec3 E = L+ambient(N, vec4(f.xyz, 0.), h)*ao; E *= 1.; vec3 col = alb*E/PI*(1.+.0*cn)+alb*uSun*glow*.12;
#ifndef FAR
  col += head(vP, N, alb);
#endif
  oC = vec4(veil(col, vP), 1.);
}`.replace('open_', 'field(vP.xy).z');

export const SOLID = /* glsl */`
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec4 vX; in float vH; flat in int vL; flat in float vSeed; in vec3 vQ; in vec2 vR; out vec4 oC;
uniform mat4 uCarInv; uniform vec4 uCarBox; uniform sampler2D uGrain, uLeafS; uniform vec4 uLeafR[3]; uniform float uLen;
vec4 f0_(vec2 p){ return field(p); }
vec2 sat2(vec2 v){ return clamp(v, 0., 1.); }
float seam(float x, float w, float px){ float q = max(w, px*.7); return exp(-x*x/(q*q))*w/q; }
vec4 strew(vec2 p, float dens){      // single leaves that lie on the road: colour, cover
  const float C = .84; vec2 c = floor(p/C), q = p/C-c, dx = dFdx(p)/C, dy = dFdy(p)/C; float h = hash(c), g = hash(c+17.3); if (h > dens*1.6) return vec4(0.); int k = int(g*4.); if (k == 1) { q = vec2(q.y, 1.-q.x); dx = vec2(dx.y, -dx.x); dy = vec2(dy.y, -dy.x); } else if (k == 2) { q = 1.-q; dx = -dx; dy = -dy; } else if (k == 3) { q = vec2(1.-q.y, q.x); dx = vec2(-dx.y, dx.x); dy = vec2(-dy.y, dy.x); }
  vec4 r = uLeafR[int(hash(c+5.1)*2.99)]; vec2 s = r.zw-r.xy; vec4 t = textureGrad(uLeafS, r.xy+clamp(q, .01, .99)*s, dx*s, dy*s); return vec4(lin(t.rgb), smoothstep(.3, .6, t.a)*sat((dens*1.6-h)*6.)); }
void main(){
  vec3 Ng = normalize(vN), D = -vQ; float dist = length(D); vec3 V = D/dist; if (dot(Ng, V) < 0. && vL == LRAIL) Ng = -Ng; vec4 l0 = uLay[vL*2], l1 = uLay[vL*2+1]; vec2 uv = vUV*l0.xy, dx = dFdx(vR)*l0.xy, dy = dFdy(vR)*l0.xy; float lay = float(vL); vec4 f = field(vP.xy); vec4 A, B; vec3 alb, emi = vec3(0.), N; float hgt = .5, metal = l0.w, rough, ao;
  if (vL == LWATER){ oC = vec4(veil(lake(vP, V, dist), vP), 1.); return; }
#ifdef GROUND
  if (vL == LLITTER || vL == LROCK){ soil(vP, Ng, dist, f.z, alb, N, rough, ao); alb *= mix(vec3(1.), vT.rgb, .6); metal = 0.; rough = max(rough, mix(1.02, .8, smoothstep(.65, .5, Ng.z))); } else {      // loose leaves mirror no sky, like the terrain behind them
#endif
  if (l1.y > .5){ vec2 ps = abs(Ng.z) > .7 ? vP.xy : vec2(vUV.x, vP.z); float k = textureLod(uNoise, ps*.021+vP.z*.0, 0.).x*8., fr = fract(k), i = floor(k); vec2 o0 = sin(vec2(3., 7.)*i), o1 = sin(vec2(3., 7.)*(i+1.)); vec4 a0 = textureGrad(uA, vec3(uv+o0, lay), dx, dy), a1 = textureGrad(uA, vec3(uv+o1, lay), dx, dy); fr = smoothstep(.2, .8, fr-.1*dot(a0.rgb-a1.rgb, vec3(1.))); A = mix(a0, a1, fr); B = mix(textureGrad(uN, vec3(uv+o0, lay), dx, dy), textureGrad(uN, vec3(uv+o1, lay), dx, dy), fr); }
  else { A = textureGrad(uA, vec3(uv, lay), dx, dy); B = textureGrad(uN, vec3(uv, lay), dx, dy); }
  float sd = vSeed;
#ifdef ROAD
  sd = 0.;
#endif
  alb = A.rgb*vT.rgb; emi = A.rgb*vT.rgb*vT.w*uLampK; hgt = A.a; rough = B.z; ao = B.w; vec2 n2 = B.xy*2.-1.;
  vec3 q0 = dFdx(vQ), q1 = dFdy(vQ); vec2 t0 = dFdx(vR), t1 = dFdy(vR); vec3 T = q0*t1.y-q1*t0.y, Bt = q1*t0.x-q0*t1.x; float mx = max(dot(T, T), dot(Bt, Bt)), iv = mx > 0. ? inversesqrt(mx) : 0.; if (t0.x*t1.y-t0.y*t1.x < 0.) iv = -iv; vec3 nt = vec3(n2, sqrt(max(1.-dot(n2, n2), .05)));
#ifdef ROAD
  vec2 pw = vP.xy;
#else
  vec2 pw = vUV;      // metres on the surface; a position along the tangent would swirl on curved walls
  if (T.z*T.z > .5*dot(T, T)) pw = pw.yx;
#endif
  vec4 m0 = texture(uNoise, pw*.043+sd*3.1), m1 = texture(uNoise, pw*.31+sd*7.7); 
#ifdef ROAD
  alb *= 1.+(m0.y-.5)*.14+(m1.x-.5)*.1; rough = sat(rough*(1.+(m1.z-.5)*.1));
#else
  alb *= 1.+((m0.y-.5)*.34+(m1.x-.5)*.2)*(1.-metal*.6); rough = sat(rough*(1.+(m1.z-.5)*.35));
#ifdef GROUND
  if (Ng.z > .8 && dist < 70.){ vec4 l = strew(vP.xy, (.08+.5*smoothstep(.42, .75, texture(uNoise, vP.xy*.043).w))*(.35+.65*smoothstep(.5, 4., f.w))); float la = l.a*smoothstep(70., 35., dist); alb = mix(alb, l.rgb*.85, la); rough = mix(rough, .6, la); nt.xy *= 1.-la; }      // single leaves in the gutter and on the shoulder
#endif
#endif
#ifdef ROAD
  float gr = 0.; { float S = vUV.x, dd = vUV.y, X = vX.z*12.8-6.4, br = vX.w; float px = max(length(vec2(dFdx(vR.y), dFdy(vR.y))), 1e-4), ps = max(length(vec2(dFdx(vR.x), dFdy(vR.x))), 1e-4); float in_ = vX.x;
    // age: mottled, wheel paths polished, repairs, tar in the cracks
    float wheel = exp(-pow((abs(abs(dd)-1.78)-.78)/.34, 2.)); alb *= 1.-.1*wheel; rough *= 1.-.12*wheel; float L = floor(dd/3.5+.5); vec2 id = vec2(floor(S/23.+hash(vec2(L, 3.1))), L); float h = hash(id*1.31+7.7), a = hash(id+3.3), b = hash(id+9.1), tar = 0., nw = 0.;
    if (h < .22){ vec2 q = vec2(fract(S/23.+hash(vec2(L, 3.1)))*23., (dd/3.5+.5-L)*3.5), lo = vec2(1.+a*9., .08+.5*step(.6, b)), hi = vec2(21.-b*8., 3.42); vec2 e = min(q-lo, hi-q); float k = min(e.x+(m1.x-.5)*.05, e.y+(m1.y-.5)*.04), p = max(px, ps*.4); nw = smoothstep(-p, p+.01, k); alb *= mix(1., h < .12 ? .62 : 1.3, nw); tar = seam(k, .035, p)*.85; }
    tar = max(tar, seam(dd+(m0.w-.5)*.1, .018, px)*.55*step(.4, hash(vec2(floor(S/61.), 2.)))); float C = floor(S/17.), x = hash(vec2(C, 5.)); if (x > .4) tar = max(tar, seam(fract(S/17.)*17.-4.-x*9.+(m0.x-.5)*1.6+(m1.x-.5)*.3, .024, ps)*.8); float M = floor(S/37.), y = hash(vec2(M, 8.)); if (y > .35){ float t = fract(S/37.); tar = max(tar, seam(dd-(y-.7)*11.-(m0.y-.5)*4.-(m1.z-.5)*.35, .026, px)*.8*smoothstep(0., .04, t)*smoothstep(1., .9, t)); }
    float wh = exp(-pow((abs(X)-.8)/.27, 2.)), rb = (wh*.42+exp(-X*X/3.4)*.2)*(.2+.8*br)*(.5+.9*m0.z); for (int k = 0; k < 3; k++){ float l = 31.+9.*float(k), n = floor(S/l), r = hash(vec2(n, 31.+float(k))), t = fract(S/l), q = hash(vec2(n, 57.+float(k))); if (r > mix(.12, .85, br)) continue; float e = X-(q-.5)*3.-sin(t*2.6+q*6.)*.35*(1.-br), w = abs(abs(e)-.8); rb = max(rb, seam(max(w-.075, 0.), .05, px)*smoothstep(q*.4, q*.4+.1, t)*smoothstep(.98, .72+.2*r, t)*(.4+.5*m1.y)); }
    alb = mix(alb, vec3(.02, .019, .018), max(tar*.85, rb*.62)); rough = mix(rough, .45, tar*.5);
    // damp where the sun has not been: shade of mountains and of trees that stays
    float shade = sat(f.x*.4)*.75+sat(f.y*.12)*.35; float edge = smoothstep(1.1, .0, ((vSeed*2.-1.)*2.5+3.-abs(dd))); float damp = in_ < .5 ? .1 : smoothstep(.74, .92, shade*.3+(m0.z-.5)*.9+(m0.x-.5)*.3+edge*.28-wheel*.22+(.5-hgt)*.35+tar*.1); alb *= mix(1.45, .8, damp); rough = mix(rough, .24+.25*hgt, damp); nt.xy *= 1.-.45*damp; rough = clamp(rough, .1, 1.);
    // leaves: many along the edges, some blown to the middle, none in a tunnel
    float lw = sat(edge*1.1+smoothstep(.6, .88, m0.w)*.2-.14*wheel-.01)*smoothstep(.3, .9, in_)*step(dist, 90.); if (lw > .01){ vec4 l = strew(vP.xy, lw*.8); vec4 l2 = strew(vP.yx*.93+3.7, lw*lw*.7); float fd = smoothstep(90., 40., dist); vec3 lc = l.a > l2.a ? l.rgb : l2.rgb; float la = max(l.a, l2.a)*fd; alb = mix(alb, lc*.85, la); rough = mix(rough, .6, la); nt.xy = mix(nt.xy, vec2(.0), la*.6); damp *= 1.-la; }
    if (dist < 50.){ vec2 g0 = dFdx(vQ.xy), g1 = dFdy(vQ.xy); float sh = min(length(g0), length(g1)), lg = max(log2(max(sh*1.25, .0045)/.0045), 0.), fl = floor(lg), fr = fract(lg), t = exp2(-fl)/(.0045*256.); vec4 a_ = textureGrad(uGrain, vP.xy*t, g0*t*.3, g1*t*.3)-.5; gr = smoothstep(50., 8., dist)*(1.-tar*.7); nt.xy += a_.xy*.34*gr; alb *= 1.+a_.z*.7*gr; }
  }
#else
  if (Ng.z < .5 && metal < .5){ float st = texture(uNoise, vec2(pw.x*.55+vSeed, pw.y*.018)).x*.6+texture(uNoise, vec2(pw.x*1.9, pw.y*.05+vSeed)).y*.4; float run = smoothstep(.5, .75, st); alb *= 1.-.38*run; alb = mix(alb, alb*vec3(.55, .66, .4), smoothstep(.55, .8, m0.w+m1.y*.2-.1)*.6*(1.-f.z*.6)); }      // walls: streaks, moss
#endif
#if !defined(ROAD) && !defined(GROUND)
  if (vL == LGLASS) nt.xy = (texture(uNoise, pw*vec2(.11, .07)+vSeed).xy-.5)*.014;      // window glass: a slow wave only, the 8 bit picture shows its steps in a mirror
#endif
  N = normalize(mat3(T*iv, Bt*iv, Ng)*nt); if (mx <= 0. || dot(N, N) < .5) N = Ng;
#ifdef GROUND
  }
#endif
  float nv = max(dot(N, V), .02); vec3 f0 = mix(vec3(.04), alb, metal), dif = alb*(1.-metal); vec3 ca = (uCarInv*vec4(vP, 1.)).xyz; float cs = 1.; if (uCarBox.w > .5){ vec2 e = max(abs(ca.xy)-uCarBox.xy, 0.); float o = exp(-dot(e, e)*7.)*exp(-max(ca.z, 0.)*5.); vec2 ii = sat2(1.-abs(ca.xy)/uCarBox.xy); cs = 1.-o*(.55+.4*smoothstep(0., .5, min(ii.x, ii.y))); }
  float sh = vX.y > .003 ? sunAt(vP, Ng, vH, f, dist, 0.)*vX.y : 0.; if (dot(Ng, uSunD) < 0.) sh = 0.; vec4 fa = f; float ha = vH;
#ifdef GROUND
  if (vL == LLITTER || vL == LROCK){ fa.w = 0.; ha = .2; }      // the same sky light as on the terrain behind
#endif
  vec3 amb = ambient(N, fa, ha)*vX.x*cs; vec3 E = uSun*sat(dot(N, uSunD))*sh+amb*ao+vE*uLampK*ao*cs*clamp(1.+(dot(N, Ng)-1.)*1.5, .4, 1.);
  vec3 col = dif*E/PI; float gloss = sat(1.35-rough); vec3 R = reflect(-V, N); if (dot(R, Ng) < 0.) R = normalize(R-1.05*dot(R, Ng)*Ng); vec3 rf = mix(refl(vP, R, rough, sat(f.z*1.1)), vE*uLampK*.25, 1.-vX.x); 
#ifdef ROAD
  rf = mix(rf, vec3(lum(rf)), .35)*.8;
#endif
  col += rf*fresnel(f0, nv, rough)*mix(.35, 1., gloss)*ao*cs*(metal > .5 ? 1. : sat(1.6-rough*1.5)); if (sh > 0.) col += sunSpec(N, V, max(rough, .12), f0)*sh;
  col += head(vP, N, dif)+emi; oC = vec4(min(veil(col, vP), vec3(90.)), 1.);
}`;

export const SIGN = /* glsl */`
SHEETDECL
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec4 vX; in float vH; flat in int vL; flat in float vSeed; out vec4 oC;
vec4 sheet(int i, vec2 uv, vec2 dx, vec2 dy){ SHEETS return vec4(.6, .6, .6, 1.); }
void main(){ vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; vec4 t = sheet(vL, vUV, dFdx(vUV), dFdy(vUV)); vec3 alb = t.rgb*vT.rgb; vec4 f = field(vP.xy); float sh = sunAt(vP, N, vH, f, dist, 0.)*vX.y, nl = dot(N, uSunD); if (nl < 0.) sh = 0.; vec3 E = uSun*sat(nl)*sh+ambient(N, f, vH)*vX.x+vE*uLampK; float nv = sat(dot(N, V)); vec3 col = alb*E/PI+alb*vT.w*uLampK+refl(vP, reflect(-V, N), .3, f.z)*(.03+.5*pow(1.-nv, 5.))*vX.x+sunSpec(N, V, .35, vec3(.04))*sh+head(vP, N, alb); oC = vec4(veil(col, vP), 1.); }`;

// everything cut out of a leaf sheet; plants come from PLANTV, cards in the blocks from VERT
// spray at the foot of the waterfall: soft cards that drift, seen through
export const MIST = /* glsl */`
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec4 vX; in float vH; flat in int vL; flat in float vSeed; out vec4 oC;
void main(){ vec3 D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist;
  if (vL == LWATER){      // falling water: threads that run down, thin at the edges, see-through between them. vUV = metres from the left edge, width
    vec2 o = normalize(vN.xy+1e-5); float a = dot(vP.xy, vec2(-o.y, o.x)), z = vP.z-dot(vP.xy, o)*.7, t = uTime, w = max(vUV.y, .01), sag = (texture(uNoise, vec2(a*.07, z*.03+t*.02)).x-.5)*.25; a += sag*.5;
    float n0 = texture(uNoise, vec2(a*.11, z*.005+t*.045)).x, n1 = texture(uNoise, vec2(a*.37+.3, z*.011+t*.095)).y, n2 = texture(uNoise, vec2(a*1.15+n0*.1, z*.017+t*.15)).z, n3 = texture(uNoise, vec2(a*.21, z*.09+t*.75)).x;
    float d = n0*.34+n1*.36+n2*.3, e = min(vUV.x, w-vUV.x), soft = min(w*.48, .16+.5*n1*n1+.25*n3), edge = smoothstep(0., 1., sat((e+(n2-.5)*min(w*.3, .16))/max(soft, .01)));
    float body = smoothstep(.34, .62, d+.10*(n3-.5)), al = edge*mix(.30, .96, body)*mix(.8, 1., smoothstep(.3, .6, n3))*smoothstep(0., .5, vT.x); if (al < .004) discard;
    vec3 N = normalize(vN); float sh = sunAt(vP, N, vH, field(vP.xy), dist, .5); vec3 E = uSun*sh*(.35+.65*sat(dot(N, uSunD)))+irr(normalize(N+vec3(0., 0., .6)))*.85, c = mix(vec3(.42, .49, .51), vec3(.90, .92, .92), smoothstep(.2, .8, body))*(.86+.28*n2); oC = vec4(veil(c*E/PI*1.2, vP)*al, al); return; }
  vec2 b = smoothstep(vec2(0.), vec2(.38), min(vUV, 1.-vUV)); float t = uTime, n = texture(uNoise, vUV*vec2(.13, .1)+vec2(t*.004, -t*.011)+vSeed).x*.6+texture(uNoise, vUV*vec2(.31, .23)+vec2(-t*.007, -t*.019)+vSeed*2.3).y*.4;
  float a = vT.w*b.x*b.y*smoothstep(.22, .75, n)*1.5*smoothstep(0., 1.1, vH-.2)*smoothstep(1., 6., dist)*smoothstep(.05, .45, abs(dot(normalize(vN), V))); if (a < .004) discard;
  vec4 f = field(vP.xy); float sh = sunAt(vP, vec3(0., 0., 1.), vH, f, dist, 1.); vec3 c = vT.rgb*(irr(vec3(0., 0., 1.))*mix(f.z, 1., .3)+uSun*sh*(.25+1.6*pow(sat(dot(-V, uSunD)), 4.)))/PI; oC = vec4(veil(c, vP)*a, a); }`;

export const LEAF = /* glsl */`
SHEETDECL
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec4 vX; in float vH; flat in int vL; flat in float vSeed;
#ifdef PLANT
flat in vec2 vF; uniform float uPool;
#endif
out vec4 oC;
vec4 sheet(int i, vec2 uv, vec2 dx, vec2 dy){ SHEETS return vec4(.2, .3, .1, 1.); }
void main(){
#ifdef PLANT
  vec3 gn = cross(dFdx(vP), dFdy(vP)); float edge = abs(dot(gn, cameraPosition-vP))/max(length(gn)*distance(cameraPosition, vP), 1e-9), fade = min(vF.x, 1.-vF.y), thin = vH > 1.4 ? (uPool > 3.5 && uPool < 4.5 ? smoothstep(.04, .3, edge) : smoothstep(.12, .35, edge)) : 1.; if (fade <= .01 || thin <= .01) discard;      // a card seen from its edge would look like cut paper
#endif
  vec2 dx = dFdx(vUV), dy = dFdy(vUV); vec4 t = sheet(vL, vUV, dx*.6, dy*.6); float px = max(length(dx), length(dy))*2048.*.6, a = t.a*(1.+max(0., log2(max(px, 1.))-.5)*.13); 
#ifdef PLANT
  a = sat((a-.42-.5*(1.-thin))/max(fwidth(a), .02)+.5)*smoothstep(0., .25, thin);
#else
  a = sat((a-.42)/max(fwidth(a), .02)+.5);
  if (vL == LNET){      // wire mesh: near its wires, from afar the 18 % they cover. It has faces for both sides
    if (!gl_FrontFacing) discard; t = sheet(vL, vUV, dx, dy); a = mix(sat((t.a-.5)/max(fwidth(t.a), .02)+.5), .178, smoothstep(.6, 3., max(length(dx), length(dy))*1024.));
#ifdef NOA2C
    if (a < ign(gl_FragCoord.xy)*.98+.01) discard; a = 1.;
#else
    a = min((floor(a*MSAA+ign(gl_FragCoord.xy)*.99)+.25)/MSAA, 1.);      // a thin cover would be rounded to nothing by the few samples
#endif
  }
#endif
  if (a < .03) discard;
#ifdef PLANT
#ifdef NOA2C
  a *= step(ign(gl_FragCoord.xy), fade-.001)+0.;
#else
  a = sat(a*fade+(fade < .99 ? (ign(gl_FragCoord.xy)-.5)*.2 : 0.));
#endif
#endif
#ifdef NOA2C
  if (a < .5) discard; a = 1.;
#endif
  vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; vec3 alb = t.rgb*vT.rgb; float open = vX.z; vec4 f = field(vP.xy);
#ifdef PLANT
  if (vT.w > .5){ float g = lum(alb), pale = smoothstep(.07, .2, g)*smoothstep(.42, .55, texture(uNoise, vUV*5.+vSeed*3.7).x); alb = mix(alb, vec3(g)*vec3(.88, 1.06, .7), .3)*(1.-.66*pale)*.9; }
#endif
  float sh = sunAt(vP, N, vH, f, dist, 1.)*vX.y;
  float nl = dot(N, uSunD), into = sat(dot(-V, uSunD)); vec3 S = uSun*sh; vec3 warm = alb*vec3(1.25, 1., .62); float front = sat((nl+.3)/1.3)*.95, through = sat(.55-.45*nl)*.42+pow(into, 6.)*1.5+into*into*.28;
  vec3 col = (alb*front+warm*through)*S/PI*mix(.38, 1.08, open); vec3 am = ambient(normalize(N+vec3(0., 0., .2)), f, vH)*vX.x*mix(.12, 1.18, open)*(.38+.82*smoothstep(-.7, .8, N.z))+vE*uLampK; col += alb*am/PI*1.15; float nv = sat(dot(N, V)); col += irr(normalize(N+vec3(0., 0., .6)))*vec3(.95, 1., 1.1)*(.35+.65*f.z)*(vH > 1.4 ? .006*smoothstep(-.2, .9, N.z)+.009*pow(1.-nv, 3.) : .003)*open*vX.x+head(vP, N, alb);
  oC = vec4(min(veil(col, vP), vec3(90.)), a);
}`;

// plants: the corners are read by number from uPV; iA = place, w = turn + 256*size + 65536*kind
export const PLANTV = /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 uEye; uniform float uTime; uniform sampler2D uPV, uPT; uniform float uPool; uniform vec4 uFade; uniform float uSw;
in float position; in vec4 iA; out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vT; out vec3 vE; out vec4 vX; out float vH; flat out int vL; flat out float vSeed; flat out vec2 vF;
void main(){
  float w = iA.w, md = floor(w/65536.); w -= md*65536.; float sz = floor(w/256.)*.01, yaw = (w-floor(w/256.)*256.)*TAU/256.; vec4 tb = texelFetch(uPT, ivec2(int(md), int(uPool)), 0); int k = gl_VertexID; float d = distance(iA.xyz+vec3(0., 0., 3.), uEye);
  float in_ = uFade.y > 0. && !(uPool > 1.5 && uPool < 3.5 && md > 23.5 && md < 26.5) ? sat((d-uFade.x)/(uFade.y-uFade.x)*2.) : 1., out_ = uFade.w > 0. ? sat((uFade.w-d)/(uFade.w-uFade.z)*2.) : 1.; vF = vec2(out_, 1.-in_); vP = vN = vE = vec3(0.); vUV = vec2(0.); vT = vX = vec4(0.); vH = 0.; vL = 0; vSeed = 0.;
  if (k >= int(tb.y) || in_ <= 0. || out_ <= 0.){ gl_Position = vec4(0., 0., -2., 1.); return; }
  int i = (int(tb.x)+k)*2; ivec2 at = ivec2(i & 2047, i >> 11); vec4 a = texelFetch(uPV, at, 0), b = texelFetch(uPV, at+ivec2(1, 0), 0); vec3 n = vec3(floor(a.w/65536.), mod(floor(a.w/256.), 256.), mod(a.w, 256.))/127.-1.;
  float c = cos(yaw), s = sin(yaw); mat2 R = mat2(c, s, -s, c); vec3 p = a.xyz*sz; float rn = hash(iA.xy*.37); vec2 tn = vec2(floor(b.z/256.), mod(b.z, 256.))/127.5;      // tint, how open the crown is
  float t = uTime, sw = (sin(t*1.1+iA.x*.31+iA.y*.27)*.6+sin(t*2.7+iA.x+p.x*1.7+p.z*1.1)*.4)*uSw*smoothstep(.4, 9., p.z+uSw*0.); p.xy = R*p.xy; p.xy += vec2(.8, -.35)*sw*.05+vec2(-.3, .7)*sin(t*4.1+dot(p, vec3(2.1, 1.7, 2.9))+iA.x)*.006*uSw;
  if (tb.w > 0. && md < 26.5 && uPool != 1. && uPool != 3.){ vec3 o = vec3(a.xy, (a.z-tb.z)/max(tb.w, .1)*2.6+.5); n = normalize(mix(n, normalize(o+vec3(0., 0., .01)), uPool > 3.5 ? .85 : .62)+vec3(0., 0., 1e-3)); }
  vP = iA.xyz+p; vN = vec3(R*n.xy, n.z); vUV = b.xy; vL = int(mod(b.w, 256.)); float r1 = mod(floor(b.w/256.), 256.)/255.; vT = vec4(vec3(tn.x)*(uPool < .5 && md > 14.5 && md < 20.5 ? 1.13 : 1.)*mix(.72, 1.28, rn)*mix(.74, 1.26, r1)*mix(vec3(1.03, .93, .88), vec3(.97, 1.06, 1.1), fract(rn*7.3))*mix(vec3(1.07, .93, .85), vec3(.95, 1.07, 1.08), fract(r1*5.7))*(uPool > 4.5 ? (abs(md-float(SUSUKI)-.5) < 1. ? vec3(.66, .58, .42) : md < float(SASA)+2.5 ? vec3(.88, .82, .6) : md < float(SASA)+4.5 ? vec3(.62, .62, .55) : md < 26.5 ? vec3(1.) : vec3(.85, .8, .64)) : vec3(1.)), uPool > 4.5 && md > float(SASA)-.5 && md < float(SASA)+4.5 ? 1. : 0.); vX = vec4(1., 1., tn.y, 0.); vH = p.z+.15; vSeed = rn; gl_Position = projectionMatrix*(viewMatrix*vec4(vP, 1.)); }`;
export const PLANTS = /* glsl */`      // bark and stones
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec4 vX; in float vH; flat in int vL; flat in float vSeed; flat in vec2 vF; uniform sampler2DArray uA, uN; uniform vec4 uLay[NLAY*2]; out vec4 oC;
void main(){ float dn = ign(gl_FragCoord.xy); if (dn >= vF.x || dn < vF.y) discard; vec3 Ng = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; vec4 l0 = uLay[vL*2]; vec2 uv = vUV*l0.xy; vec4 A = texture(uA, vec3(uv, float(vL))), B = texture(uN, vec3(uv, float(vL))); vec3 T = normalize(vec3(-Ng.y, Ng.x, 1e-3)), U = cross(Ng, T); vec2 n2 = B.xy*2.-1.; vec3 N = normalize(Ng+T*n2.x+U*n2.y); vec3 alb = A.rgb*vT.rgb; vec4 f = field(vP.xy); alb = mix(alb, alb*vec3(.55, .72, .4), smoothstep(1.2, 0., vH)*.5); float sh = sunAt(vP, Ng, vH, f, dist, .3); if (dot(Ng, uSunD) < -.05) sh = 0.; vec3 E = uSun*sat(dot(N, uSunD))*sh+ambient(N, f, vH)*B.w*mix(.6, 1., smoothstep(0., .6, vH)); oC = vec4(veil(alb*E/PI+head(vP, N, alb), vP), 1.); }`;

export const SHADOWV = /* glsl */`uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec4 aPos; in vec2 aUV; flat out int vL; out vec2 vUV; void main(){ mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz; vUV = vec2(M[0].w, M[1].w)+aUV*M[2].w; vL = int(aPos.w+.5); gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.)); }`;
export const SHADOWF = /* glsl */`
#ifdef CUT
SHEETDECL
in vec2 vUV; flat in int vL; vec4 sheet(int i, vec2 uv, vec2 dx, vec2 dy){ SHEETS return vec4(1.); }
void main(){ if (sheet(vL, vUV, dFdx(vUV), dFdy(vUV)).a < .38) discard; }
#else
void main(){}
#endif`;

export const SKYV = /* glsl */`in vec2 position; uniform mat4 uInvVP; out vec3 vD; void main(){ vec4 a = uInvVP*vec4(position, 1., 1.), b = uInvVP*vec4(position, -1., 1.); vD = a.xyz/a.w-b.xyz/b.w; gl_Position = vec4(position, 1., 1.); }`;
export const SKYF = /* glsl */`
in vec3 vD; out vec4 oC;
void main(){ vec3 d = normalize(vD); vec2 u = vec2(atan(d.y, d.x)/TAU, acos(clamp(d.z, -1., 1.))/PI); vec2 gx = dFdx(u); gx.x -= round(gx.x); vec2 gy = dFdy(u); gy.x -= round(gy.x); vec3 c = lin(textureGrad(uSky, u, gx, gy).rgb)*uSkyG.x; float mu = dot(d, uSunD), an = acos(clamp(mu, -1., 1.)); vec3 s = uSun; c += s*(smoothstep(.0066, .0042, an)*70.+exp(-an*70.)*5.+exp(-an*22.)*1.5+exp(-an*7.)*.3);
  vec3 T; vec4 h = haze(cameraPosition+d*9000., T); float w = exp(-max(d.z, 0.)*24.)*.45, m = (1.-exp(-mistAmount(cameraPosition, d, 4000.)))*exp(-max(d.z, 0.)*7.); c = mix(c, h.rgb, max(w, m*.8)); oC = vec4(min(c, vec3(110.)), 1.); }`;

export const PARTV = /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 cameraPosition; in vec2 position; in vec4 iP, iV, iC; out vec2 vQ; out vec4 vC; out vec3 vW; flat out float vK;
void main(){ vQ = position; vC = iC; vK = iV.w; vec3 p = iP.xyz; vec4 q;
  if (iV.w > .5 && iV.w < 1.5){ vec3 r = normalize(cross(vec3(0., 0., 1.), cameraPosition-p)); p += r*position.x*iP.w*.07+vec3(0., 0., 1.)*position.y*iP.w; q = viewMatrix*vec4(p, 1.); }
  else if (iV.w > 1.5) { p.xy += position*iP.w; q = viewMatrix*vec4(p, 1.); }
  else { q = viewMatrix*vec4(p, 1.); float c = cos(iV.x), s = sin(iV.x); q.xy += mat2(c, s, -s, c)*position*iP.w; }
  vW = p; gl_Position = projectionMatrix*q; }`;
export const PARTF = /* glsl */`
uniform sampler2D uNoise; in vec2 vQ; in vec4 vC; in vec3 vW; flat in float vK; out vec4 oC;
void main(){ float r = length(vQ), a; if (vK < .5){ float n = texture(uNoise, vQ*.16+vC.w*3.1+vW.xy*.02).x*.6+texture(uNoise, vQ*.43+vC.w).y*.4; a = smoothstep(1., .1, r)*smoothstep(.25, .8, n)*vC.w; } else if (vK < 1.5) a = (1.-vQ.y*vQ.y)*(1.-abs(vQ.x))*vC.w; else { a = smoothstep(.16, 0., abs(r-.8))*vC.w; } if (a < .004) discard; oC = vec4(vC.rgb*a, a); }`;

export const CARV = FIELD + /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform mat3 uRot; uniform vec4 uUV;
in vec4 aPos, aNrm, aTint, aL0; in vec2 aUV; out vec3 vP; out vec3 vN; out vec3 vO; out vec2 vUV; out vec3 vT; out vec4 vM; out float vH;
void main(){ vec3 p = aPos.xyz; vP = (modelMatrix*vec4(p, 1.)).xyz; vO = p; vN = uRot*aNrm.xyz; vUV = uUV.xy+aUV*uUV.z; vT = aTint.rgb*aTint.rgb*2.; vM = aL0; vH = .3; gl_Position = projectionMatrix*(viewMatrix*vec4(vP, 1.)); }`;
export const CARF = /* glsl */`
uniform sampler2D uPaint; uniform vec4 uCarL; uniform vec3 uCarScale, uCarBase; uniform float uGround; uniform vec3 uCarE;
in vec3 vP; in vec3 vN; in vec3 vO; in vec2 vUV; in vec3 vT; in vec4 vM; in float vH; out vec4 oC;
void main(){
  vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; float mt = floor(vM.z*255./30.+.5), rough = vM.x, metal = vM.y, a = 1., coat = 0.; vec3 alb = vT, emi = vec3(0.); if (dot(N, V) < 0.) N = normalize(N-1.05*dot(N, V)*V);
  if (mt == 1.){ alb = lin(texture(uPaint, vUV).rgb); rough = .42; coat = 1.; }
  else if (mt == 5.){ alb = vec3(.012+.018*step(.5, fract((floor(vUV.x*8.)+floor(vUV.y*8.))*.5))); rough = .3; coat = .7; }
  else if (mt == 6.){ vec2 w = abs(fract(vUV*6.)-.5); alb = vec3(.02)*step(.25, max(w.x, w.y)); rough = .6; }
  else if (mt == 3.){ emi = vec3(1., .95, .86)*uCarL.x*(.25+3.*pow(sat(dot(N, V)), 6.)); alb = vec3(.5); coat = .6; rough = .15; }
  else if (mt == 4.){ emi = vec3(1., .028, .016)*(uCarL.y*.05+uCarL.z*.6); alb = vec3(.16, .004, .006); coat = 1.; }
  else if (mt == 2.){ a = max(vM.w, .3); coat = 1.; rough = .1; alb *= .4; }
  float gy = max(vP.z-uGround, 0.), oc = mix(.3, 1., smoothstep(0., .5, gy+max(N.z, 0.)*.6)); vec3 lp = uCarBase+vO*uCarScale; if ((mt == 0. || mt == 5.) && abs(lp.y) < .78 && lp.x > -1.15 && lp.x < 1.05 && lp.z > .16 && lp.z < 1.16) oc *= .3+.35*smoothstep(.5, 1.1, lp.z)*sat(N.z);      // inside the cabin
  vec4 f = field(vP.xy); float in_ = uIn.y; float sh = sunAt(vP, N, gy+.2, f, dist, 0.)*(1.-in_); if (dot(N, uSunD) < 0.) sh = 0.; vec3 am = ambient(N, f, gy)*mix(1., .06, in_)+uCarE*(.6+.4*N.z); vec3 E = uSun*sat(dot(N, uSunD))*sh+am*oc; vec3 f0 = mix(vec3(.04), alb, metal), dif = alb*(1.-metal);
  float grime = texture(uNoise, vO.xz*.00005+vO.yy*.00003).x; if (mt < 2.) dif = mix(dif, vec3(.13, .10, .075), .35*smoothstep(.5, 0., gy)*(.4+grime));
  vec3 col = dif*E/PI; float nv = sat(dot(N, V)); vec3 R = reflect(-V, N); float b = sat(f.z*1.1); if (coat < 1.) col += (mix(refl(vP, R, rough, b), uCarE*.3, in_)*fresnel(f0, nv, rough)*oc+sunSpec(N, V, max(rough, .15), f0)*sh)*(1.-coat);
  if (coat > 0.){ float F = .045+.955*pow(1.-nv, 5.); if (mt == 2.) F *= 1.3; float under = smoothstep(-.35, .05, R.z+gy*.1); vec3 env = refl(vP, R, .03, b); float bars = pow(abs(fract(vP.y*.05+vP.x*.05)*2.-1.), 8.); env = mix(env, uCarE*(.15+2.*step(.75, R.z)*bars), in_); col = col*(1.-F*coat)+(env*mix(.25, 1., under)*F+sunSpec(N, V, .07, vec3(.045))*sh)*coat; a = max(a, F); }
  col += emi; oC = vec4(min(veil(col, vP), vec3(90.)), a);
}`;
