// Shader text. World axes: x east, y north, z up, metres. Light unit: 1 = 683 cd/m2 or lx, as in the picture studio (render/rk.py).
// Light = baked sky and bounce (per point, or per place on a model's skin) + sun with three shadow pictures near the eye, a baked share of sun beyond them.

export const HEAD = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow;
#define PI 3.14159265
#define TAU 6.2831853
float sat(float x){ return clamp(x, 0., 1.); }
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056, .00583715)))); }
`;

// ---------------------------------------------------------------- points
const LOG = /* glsl */`
uniform vec2 uLog; uniform float uGain; vec3 unlog(vec3 c){ return exp2(c*(uLog.y-uLog.x)+uLog.x)*uGain; }`;
const COPY = /* glsl */`
uniform sampler2D uCM, uCL; in float aI;      // uCM: four texels per copy (three rows of the matrix; shape, number of the text, dry, first light place). uCL: light places, log2 rgb, a = sun 4 bit + open 4 bit
vec4 row(int i, int k){ int n = i*4+k; return texelFetch(uCM, ivec2(n&1023, n>>10), 0); }
vec4 place4(int n){ return texelFetch(uCL, ivec2(n&2047, n>>11), 0); }
void part(vec4 t, float w, inout vec3 E, inout vec2 so){ E += t.rgb*w; float b = floor(t.a*255.+.5), h = floor(b/16.); so += vec2(h, b-h*16.)/15.*w; }
`;
export const VERT = LOG + /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 cameraPosition; uniform float uTime;
in vec4 aPos, aNrm, aTint, aX; in vec2 aUV;
#ifdef COPIES
in vec4 aJ;` + COPY + /* glsl */`
#else
in vec4 aE;
#endif
#ifdef SHAPES
uniform sampler2D uSP; flat out vec4 vI; out vec3 vO;
#endif
out vec3 vP, vQ, vN, vE; out vec2 vUV, vR, vS; out vec4 vT, vX; flat out int vL; flat out float vSeed;
#ifdef FADE
flat out float vF;
#endif
void main(){
  mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz, n = aNrm.xyz; vec2 ub = vec2(M[0].w, M[1].w), ud = aUV*M[2].w; vec3 tint = aTint.rgb*aTint.rgb*2.; vT = vec4(tint, aTint.a*aTint.a*64.); vL = int(aPos.w+.5); vSeed = aNrm.w*.5+.5;
#ifdef COPIES
  float id = floor(aI); int i = int(id); vec4 a = row(i, 0), b = row(i, 1), c = row(i, 2), d = row(i, 3); float age = fract(id*.61803);
#ifdef SHAPES
  int sh = int(d.x+.5), vi = gl_VertexID; vec4 s0 = texelFetch(uSP, ivec2(vi, sh*3), 0), s1 = texelFetch(uSP, ivec2(vi, sh*3+1), 0), s2 = texelFetch(uSP, ivec2(vi, sh*3+2), 0); p = s0.xyz; n = s1.xyz; vL = int(s0.w+.5); ub = vec2(0.); ud = s2.xy; vT.rgb = vec3(s2.zw, s2.z); vO = p; vI = vec4(float(sh), d.y, age, 0.); ud += vec2(age*7.3, 0.)*step(.5, float(vL != LFOOT)); ud.y += age*5.1*step(.5, float(vL != LFOOT));
#endif
#ifdef SWAY
  { float h = max(p.z, 0.); vec2 g = a.w*vec2(.13, .19)+b.w*vec2(.17, -.11); float w = sin(uTime*1.1+g.x+p.x*.5)+.5*sin(uTime*2.3+g.y+p.y*1.1); p.xy += vec2(.7, .4)*w*min(h*h*.00022, .035)*SWAY; p.xy += vec2(sin(uTime*3.1+p.z*2.+p.y*5.), cos(uTime*2.7+p.x*5.))*min(h*.0016, .008)*SWAY; }
#endif
  vec4 q = vec4(p, 1.); vec3 P = vec3(dot(a, q), dot(b, q), dot(c, q)), N = normalize(vec3(dot(a.xyz, n), dot(b.xyz, n), dot(c.xyz, n))); vec3 e = vec3(0.); vec2 so = vec2(0.); int f = int(d.w+.5);
#ifdef CUBE
  { float l = aJ.w*255./255.*float(LEVELS-1); int l0 = int(l), l1 = min(l0+1, LEVELS-1); float t = l-float(l0); vec3 m = N*N; ivec3 k = ivec3(N.x < 0. ? 1 : 0, N.y < 0. ? 3 : 2, N.z < 0. ? 5 : 4); for (int j = 0; j < 3; j++){ part(place4(f+l0*6+k[j]), m[j]*(1.-t), e, so); if (l1 > l0) part(place4(f+l1*6+k[j]), m[j]*t, e, so); } }
  vX = vec4(aX.xy*3., d.z, so.y);
#else
  { vec3 w = vec3(aX.zw, max(1.-aX.z-aX.w, 0.)); ivec3 k = ivec3(aJ.xyz*255.+.5); for (int j = 0; j < 3; j++) part(place4(f+k[j]), w[j], e, so); } vX = vec4(aX.xy*3., d.z, so.y);
#endif
  vE = unlog(e); vS = vec2(so.x, age); vP = P; vN = N; vQ = P-cameraPosition; vSeed = fract(vSeed+age*3.7);
#ifdef FADE
  vF = fract(aI);
#endif
#else
  vP = p; vN = n; vQ = mat3(M)*aPos.xyz+(M[3].xyz-cameraPosition); vE = unlog(aE.rgb); vS = vec2(aE.a, 0.); vX = vec4(aX.xy*3., aX.zw);
#endif
  vUV = ub+ud; vR = ud; gl_Position = projectionMatrix*(viewMatrix*vec4(vP, 1.));
}`;
// the same shapes for the shadow pictures
export const VSHADOW = /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec3 uSunD; in vec4 aPos;
#ifdef COPIES` + COPY + /* glsl */`
#endif
#ifdef SHAPES
uniform sampler2D uSP;
#endif
#ifdef CUT
in vec2 aUV; out vec2 vUV; flat out int vL;
#endif
void main(){ mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz;
#ifdef COPIES
  int i = int(floor(aI)); vec4 a = row(i, 0), b = row(i, 1), c = row(i, 2);
#ifdef SHAPES
  p = texelFetch(uSP, ivec2(gl_VertexID, int(row(i, 3).x+.5)*3), 0).xyz;
#endif
  vec4 q = vec4(p, 1.); p = vec3(dot(a, q), dot(b, q), dot(c, q));
#endif
#ifdef CUT
  vUV = vec2(M[0].w, M[1].w)+aUV*M[2].w; vL = int(aPos.w+.5);
#endif
  gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.)); }`;
export const FSHADOW = /* glsl */`
#ifdef CUT
uniform sampler2DArray uLeaf; uniform vec4 uKind[NKIND*2]; in vec2 vUV; flat in int vL; out vec4 o; void main(){ if (uKind[vL*2].w > .5 && texture(uLeaf, vec3(vUV, uKind[vL*2].x)).a < .4) discard; o = vec4(1.); }
#else
out vec4 o; void main(){ o = vec4(1.); }
#endif`;

// ---------------------------------------------------------------- light, sky, shadow, mist
export const LIGHT = /* glsl */`
uniform vec3 cameraPosition; uniform float uTime, uDay, uLamp; uniform vec3 uSun, uSunD; uniform sampler2D uSky; uniform vec4 uMist; uniform vec3 uAir, uMistC; uniform vec2 uWet; uniform sampler3D uN3;
#ifdef SHADOW
uniform sampler2DShadow uSM; uniform mat4 uSMat[3]; uniform vec4 uSMi;
#endif
const float SKYH = 96./180.;
vec3 skyAt(vec3 d, float lod){ vec2 u = vec2(atan(d.y, d.x)/TAU, acos(clamp(d.z, -1., 1.))/PI/SKYH); return textureLod(uSky, vec2(u.x, min(u.y, .995)), lod).rgb; }
#ifdef SHADOW
float smTap(vec3 q, float r, float a){ vec2 px = uSMi.xy*r; float s = 0.; mat2 m = mat2(cos(a), sin(a), -sin(a), cos(a));
#if QUALITY > 1
  const int K = 10;
#elif QUALITY > 0
  const int K = 6;
#else
  const int K = 4;
#endif
  for (int i = 0; i < K; i++){ float t = (float(i)+.5)/float(K), g = float(i)*2.39996; s += texture(uSM, vec3(q.xy+m*vec2(cos(g), sin(g))*sqrt(t)*px, q.z)); } return s/float(K); }
#endif
// share of the sun that arrives: near from the shadow pictures, far from the bake
float sunAt(vec3 P, vec3 N, float baked, float leaf){
  float s = baked;
#ifdef SHADOW
  float a = ign(gl_FragCoord.xy)*TAU, nl = sat(dot(N, uSunD)); vec3 off = N*(.006+.022*(1.-nl))+uSunD*.004;
  for (int c = 0; c < NCAS; c++){ vec3 q = (uSMat[c]*vec4(P+off*(c == 0 ? 1. : c == 1 ? 3.5 : 9.)*(1.-leaf*.4), 1.)).xyz; vec2 u = vec2(q.x*float(NCAS)-float(c), q.y), e = min(u, 1.-u); float in_ = min(e.x, e.y); if (in_ > .006 && q.z > 0. && q.z < 1.){ float v = smTap(q, c == 0 ? 2.2 : c == 1 ? 1.8 : 1.5, a); s = c == NCAS-1 ? mix(baked, v, smoothstep(.006, .10, in_)) : v; break; } }
#endif
  return s;
}
float mistAmount(vec3 a, vec3 d, float L){ float H = uMist.y, h0 = max(a.z-uMist.x, -20.)/H, k = d.z/H; float x = abs(k*L) < 1e-3 ? L : (1.-exp(-clamp(k*L, -40., 60.)))/k; return uMist.z*exp(-h0)*x; }
// mist and far air: what is taken away, what is added
vec3 veil(vec3 col, vec3 P){
  vec3 d = P-cameraPosition; float L = length(d); d /= max(L, 1e-3); float m = mistAmount(cameraPosition, d, L); vec3 ext = uAir*L+m; vec3 T = exp(-ext); float mu = dot(d, uSunD), g = .72, hg = (1.-g*g)/pow(1.+g*g-2.*g*mu, 1.5)*.25/PI;
  vec3 mist = uMistC+uSun*hg*uMist.w, air = skyAt(normalize(vec3(d.xy+1e-5, .07)), 4.)*.55+uMistC*.3; float w = m/max(m+uAir.g*L, 1e-6); vec3 c = col*T+mix(air, mist, w)*(1.-T); return any(isnan(c)) || any(isinf(c)) ? vec3(.02) : max(c, 0.); }
vec3 fresnel(vec3 f0, float c, float rough){ return f0+(max(vec3(1.-rough), f0)-f0)*pow(1.-c, 5.); }
float ggx(float nh, float a){ float a2 = a*a, d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float vis(float nl, float nv, float a){ float k = a*.5+.05; return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)); }
vec3 sunSpec(vec3 N, vec3 V, float rough, vec3 f0){ float nl = sat(dot(N, uSunD)); if (nl <= 0.) return vec3(0.); vec3 H = normalize(uSunD+V); float a = max(rough*rough, .004); return uSun*nl*min(ggx(sat(dot(N, H)), a), 300.)*vis(nl, max(dot(N, V), .03), a)*fresnel(f0, sat(dot(V, H)), 0.); }
// what a smooth surface mirrors: the sky where the place is open, lit surroundings elsewhere (E = baked light there)
vec3 refl(vec3 R, float rough, float open, vec3 E){ float up = smoothstep(.02-rough*.5, .30+rough*.6, R.z+(open-.55)*1.1); return mix(E/PI*.9, skyAt(normalize(vec3(R.xy, max(R.z, .015))), 1.+rough*6.), up*smoothstep(.02, .5, open)); }
vec4 n3(vec3 p){ return texture(uN3, p*.25); }
float ramp(float v, float a, float b){ float t = sat((v-a)/(b-a)); return t*t*(3.-2.*t); }
float lin(float v, float a, float b){ return sat((v-a)/(b-a)); }
#ifdef SSR
uniform sampler2D uPrev, uPrevZ; uniform mat4 uPrevVP; uniform vec2 uPrevNF;
// wet stone mirrors what the last picture showed there
vec4 mirror(vec3 P, vec3 R, float rough, float j){
  float t = .12+.10*j, st = .22; vec3 hit = vec3(0.); float al = 0.; for (int i = 0; i < SSR; i++){ vec3 q = P+R*t; vec4 c = uPrevVP*vec4(q, 1.); if (c.w <= 0.) break; vec2 u = c.xy/c.w*.5+.5; if (min(u.x, u.y) < 0. || max(u.x, u.y) > 1.) break; float z = textureLod(uPrevZ, u, 0.).r*2.-1., d = 2.*uPrevNF.x*uPrevNF.y/(uPrevNF.y+uPrevNF.x-z*(uPrevNF.y-uPrevNF.x)); float df = c.w-d; if (df > 0. && df < .25+t*.35){ vec2 e = smoothstep(vec2(0.), vec2(.09), min(u, 1.-u)); hit = textureLod(uPrev, u, 0.).rgb; al = e.x*e.y; break; } t += st; st *= 1.27; }
  return vec4(min(hit, vec3(40.)), al*sat(1.25-rough*2.2)); }
#endif
`;

// ---------------------------------------------------------------- built things: layers of colour, height, normal, roughness, hollows; macro, rain marks, moss, wet as in render/mats.py
export const SOLID = /* glsl */`
uniform sampler2DArray uA, uN; uniform vec4 uLay[NLAY*3];
in vec3 vP, vQ, vN, vE; in vec2 vUV, vR, vS; in vec4 vT, vX; flat in int vL; flat in float vSeed; out vec4 oC;
#ifdef SHAPES
uniform sampler2D uDonor, uHonou, uStrip; uniform vec2 uTexts; flat in vec4 vI; in vec3 vO;
// brushed letters on the posts: front 奉 and 納, back the day and the giver. returns how much ink
float letters(vec3 o){
  int sh = int(vI.x+.5); vec4 a = texelFetch(uStrip, ivec2(0, sh), 0), b = texelFetch(uStrip, ivec2(1, sh), 0); bool left = o.x < 0.; vec4 px = left ? b : a; float cx = mix(px.x, px.z, (o.z-px.y)/(px.w-px.y)); vec2 v = vec2(o.x-cx, o.y); float an = atan(v.x, abs(v.y)); bool front = o.y < 0.; if (abs(an) > 1.3) return 0.;
  int k = 2+2*(front ? (left ? 1 : 0) : (left ? 2 : 3)); vec4 s = texelFetch(uStrip, ivec2(k, sh), 0), r = texelFetch(uStrip, ivec2(k+1, sh), 0); if (s.z <= 0.) return 0.; vec2 q = vec2(an/s.z*.5+.5, (o.z-s.x)/(s.y-s.x)); if (min(q.x, q.y) < 0. || max(q.x, q.y) > 1.) return 0.; vec2 w = r.zw-r.xy, u = r.xy+w*q, dx = vec2(dFdx(an)/s.z*.5, dFdx(o.z)/(s.y-s.x))*w, dy = vec2(dFdy(an)/s.z*.5, dFdy(o.z)/(s.y-s.x))*w;
  if (front) return textureGrad(uHonou, u, dx, dy).r; float n = vI.y; vec2 c = vec2(mod(n, uTexts.x), floor(n/uTexts.x+.01)); return textureGrad(uDonor, (u+c)/uTexts, dx/uTexts, dy/uTexts).r; }
#endif
void main(){
  vec3 Ng = normalize(vN), D = -vQ; float dist = length(D); vec3 V = D/dist; vec4 l0 = uLay[vL*3], l1 = uLay[vL*3+1], l2 = uLay[vL*3+2]; vec2 uv = vUV*l0.xy, dx = dFdx(vR)*l0.xy, dy = dFdy(vR)*l0.xy; float lay = float(vL);
  vec4 b0 = n3(vP*.55), m0 = n3(vP*3.1); float big = b0.x, mid = m0.y, fine = n3(vP*19.).z; vec4 A = textureGrad(uA, vec3(uv, lay), dx, dy), B = textureGrad(uN, vec3(uv, lay), dx, dy);
#if QUALITY > 0
  if (l0.z > .5){ mat2 r = mat2(-.3233, .9463, -.9463, -.3233)*.83; float k = ramp(n3(vP*1.3).w, .44, .56); vec4 a2 = textureGrad(uA, vec3(r*uv+vec2(.37, .61), lay), r*dx, r*dy); A = mix(A, a2, k); }      // second look at the picture, turned: no visible repeat
#endif
  vec3 alb = A.rgb*vT.rgb; float hgt = A.a, metal = l0.w, rough = B.z, ao = B.w; float v = ((big-.5)*.5+(mid-.5)*.28)*l1.w; alb *= 1.+clamp(v, -.3, .3); alb = mix(alb, alb*(1.+vec3(.10, 0., -.10)*(vSeed-.5)*l2.y), 1.); rough = sat(rough+(mid-.5)*.32);
#ifdef SHAPES
  float ink = vL == LSHU0 || vL == LSHU1 || vL == LSHU2 ? letters(vO) : 0.; alb = mix(alb, vec3(.013, .012, .012), ink*.96); rough = mix(rough, .28, ink*.8);
#endif
  if (l1.z > 0.){ float run = ramp(texture(uN3, vec3(vP.xy*2.8, vP.z*.22)).w, .50, .74), d = run*(1.-lin(abs(Ng.z), .3, .9))*vX.y*l1.z; alb = mix(alb, vec3(.055, .048, .038), sat(d)); rough = mix(rough, .85, sat(d)); }      // dust and rain marks run down upright faces
  float mk = 0.; if (l1.y > 0. && vX.x > .01){ float t = lin(Ng.z, -.2, .9)*.55+mid*.75+big*.55-hgt*.35; mk = sat(ramp(t, 1.0, 1.25)*vX.x*l1.y); vec3 mc = mix(vec3(.030, .045, .010), vec3(.095, .125, .026), ramp(fine, .35, .65)); alb = mix(alb, mc, mk); rough = mix(rough, .95, mk); metal *= 1.-mk; }
  float wet = mix(uWet.x, uWet.y, smoothstep(62., 104., vP.x)), film = 0.; if (wet > 0.){ float w = sat(ramp(Ng.z, -.35, .55)*wet*(1.-vX.z)); vec3 wc = alb*.49/(1.-.475*min(alb, vec3(1.))); alb = mix(alb, wc, w*l1.x); film = w*mix(.45, 1., ramp(mid, .30, .62)); rough = mix(rough, .07+rough*.30*l1.x, film); }
  vec2 n2 = B.xy*2.-1.; vec3 q0 = dFdx(vQ), q1 = dFdy(vQ); vec2 t0 = dFdx(vR), t1 = dFdy(vR); vec3 T = q0*t1.y-q1*t0.y, Bt = q1*t0.x-q0*t1.x; float mx = max(dot(T, T), dot(Bt, Bt)), iv = mx > 0. ? inversesqrt(mx) : 0.; if (t0.x*t1.y-t0.y*t1.x < 0.) iv = -iv;
  n2 *= 1.-.45*film; vec3 nt = vec3(n2, sqrt(max(1.-dot(n2, n2), .05))); vec3 N = normalize(mat3(T*iv, Bt*iv, Ng)*nt); if (mx <= 0. || any(isnan(N))) N = Ng; if (dist < 9. && mk > .02){ vec3 g = n3(vP*19.+.13).xyz-.5; N = normalize(N+g*.9*mk*smoothstep(9., 3., dist)); }
  if (dot(N, V) < .02) N = normalize(N+V*(.03-dot(N, V)));
  float nv = max(dot(N, V), .02); vec3 f0 = mix(vec3(l2.w), alb, metal), dif = alb*(1.-metal); float sh = dot(Ng, uSunD) > -.02 ? sunAt(vP, Ng, vS.x, 0.)*uDay : 0.;
  vec3 E = vE*ao*clamp(1.+(dot(N, Ng)-1.)*1.4+(N.z-Ng.z)*.35, .35, 1.5); vec3 L = uSun*sat(dot(N, uSunD))*sh*mix(1., ao, .5); vec3 col = dif*(E+L)/PI+alb*vT.w*uLamp;
  vec3 R = reflect(-V, N); if (dot(R, Ng) < 0.) R = normalize(R-1.05*dot(R, Ng)*Ng); vec3 rf = refl(R, rough, vX.w, vE);
#ifdef SSR
  if (film > .12 && Ng.z > .75 && rough < .5){ vec4 s = mirror(vP+Ng*.01, normalize(mix(R, reflect(-V, Ng), .5)), rough, ign(gl_FragCoord.xy)); rf = mix(rf, s.rgb, s.a); }
#endif
  col += rf*fresnel(f0, nv, rough)*mix(1., ao, .8)*sat(1.5-rough*1.1); if (sh > 0.) col += sunSpec(N, V, max(rough, .10), f0)*sh*ao;
  if (l2.x > 0.){ float F = (.04+.96*pow(1.-nv, 5.))*l2.x; col = col*(1.-F)+refl(reflect(-V, Ng), .1, vX.w, vE)*F; }
  oC = vec4(min(veil(col, vP), vec3(200.)), 1.);
}`;

// printed sheets: cloth, boards, lantern papers
export const SIGN = /* glsl */`
uniform sampler2DArray uSheet; uniform vec4 uSh[4];
in vec3 vP, vQ, vN, vE; in vec2 vUV, vR, vS; in vec4 vT, vX; flat in int vL; flat in float vSeed; out vec4 oC;
void main(){ vec3 N = normalize(vN), D = -vQ; float dist = length(D); vec3 V = D/dist; vec4 t = texture(uSheet, vec3(vUV, float(vL))); if (uSh[vL].x > .5){ float a = sat((t.a-.5)/max(fwidth(t.a), .02)+.5); if (a < .5) discard; } if (dot(N, V) < 0.) N = -N;
  vec3 alb = t.rgb*vT.rgb; float rough = uSh[vL].y, sh = sunAt(vP, N, vS.x, 0.)*uDay, nl = dot(N, uSunD); vec3 col = alb*(vE+uSun*(sat(nl)+sat(-nl)*.18)*sh)/PI+alb*vT.w*uLamp+refl(reflect(-V, N), rough, vX.w, vE)*(.03+.4*pow(1.-sat(dot(N, V)), 5.)); if (nl > 0.) col += sunSpec(N, V, max(rough, .3), vec3(.04))*sh; oC = vec4(min(veil(col, vP), vec3(200.)), 1.); }`;

// ---------------------------------------------------------------- leaves: light from the front, light shining through
export const LEAF = /* glsl */`
uniform sampler2DArray uLeaf; uniform vec4 uKind[NKIND*2];
in vec3 vP, vQ, vN, vE; in vec2 vUV, vR, vS; in vec4 vT, vX; flat in int vL; flat in float vSeed; out vec4 oC;
#ifdef FADE
flat in float vF;
#endif
void main(){
  vec4 k0 = uKind[vL*2], k1 = uKind[vL*2+1]; vec2 dx = dFdx(vUV), dy = dFdy(vUV); vec4 t = textureGrad(uLeaf, vec3(vUV, k0.x), dx, dy); float a = 1.;
  if (k0.w > .5){ float px = max(length(dx), length(dy))*1024.; a = t.a*(1.+max(0., log2(max(px, 1.)))*.22); a = sat((a-.42)/max(fwidth(a), .04)+.5); if (a < .04) discard; }
#ifdef FADE
  { float j = ign(gl_FragCoord.xy+3.); if (vF > .5 ? j > (vF-.5)*2.1 : vF > .001 && j < vF*2.1) discard; }
#endif
#ifdef NOA2C
  if (a < .5) discard; a = 1.;
#endif
  vec3 N = normalize(vN), D = -vQ; float dist = length(D); vec3 V = D/dist, alb = t.rgb*vT.rgb; float age = vS.y; alb *= mix(.82, 1.18, fract(age*7.3))*(1.+vec3(.14, 0., -.1)*(age-.5)); float tr = k0.z;
  float sh = sunAt(vP, N, vS.x, 1.)*uDay, nl = dot(N, uSunD), into = sat(dot(-V, uSunD)); vec3 S = uSun*sh, thru = alb*k1.rgb;
  vec3 col = alb*(1.-tr)*(S*sat((nl+.25)/1.25)+vE)/PI+thru*tr*(S*(sat(.35-.65*nl)+.9*pow(into, 5.))+vE*.8)/PI; float nv = abs(dot(N, V)), wet = mix(uWet.x, uWet.y, smoothstep(62., 104., vP.x))*(1.-vX.z), rough = mix(k0.y, .3, wet*.5);
  col += refl(reflect(-V, N*sign(dot(N, V))), rough, vX.w, vE)*(.015+.22*pow(1.-nv, 5.))*sat(1.2-rough); if (nl > 0.) col += k0.w > .5 ? sunSpec(N, V, max(rough, .60), vec3(.04))*sh*.30*(.4+1.2*smoothstep(.05, .2, lum(t.rgb)*3.)) : sunSpec(N, V, max(rough, .30), vec3(.04))*sh*.6;      // the normals of twig pictures are those of the whole crown: their gloss is spread over many leaves
  oC = vec4(min(veil(col, vP), vec3(200.)), a);
}`;

// ---------------------------------------------------------------- forest floor: three layers weighed by tint, their heights decide at the border
export const LAND = /* glsl */`
uniform sampler2DArray uA, uN; uniform vec4 uLay[NLAY*3];
in vec3 vP, vQ, vN, vE; in vec2 vUV, vR, vS; in vec4 vT, vX; flat in int vL; flat in float vSeed; out vec4 oC;
void main(){
  vec3 Ng = normalize(vN), D = -vQ; float dist = length(D); vec3 V = D/dist; float mid = n3(vP*2.2).x, big = n3(vP*.35).y; vec2 p = vP.xy, px = dFdx(vQ.xy), py = dFdy(vQ.xy); vec3 C = vec3(0.); vec4 B = vec4(.5, .5, .9, 1.); float best = -9.; ivec3 ls = ivec3(LLITTER, LSOIL, LMOSS);
  for (int i = 0; i < 3; i++){ int l = ls[i]; float an = .5*float(i), cs = cos(an), sn = sin(an); mat2 r = mat2(cs, -sn, sn, cs); vec2 s = uLay[l*3].xy, u = r*(p*s); vec4 a = textureGrad(uA, vec3(u, l), r*(px*s), r*(py*s)), n = textureGrad(uN, vec3(u, l), r*(px*s), r*(py*s)); n.xy = (transpose(r)*(n.xy*2.-1.))*.5+.5; float v = vT[i]*1.6+a.a*.5+(i == 1 ? big : mid)*.55; if (i == 0){ C = a.rgb; B = n; best = v; } else { float k = ramp(v-best, -.07, .07); C = mix(C, a.rgb, k); B = mix(B, n, k); best = max(best, v); } }
  C *= mix(.78, 1.18, lin(big, .3, .7)); float wet = mix(uWet.x, uWet.y, smoothstep(62., 104., vP.x)), rough = B.z*(1.-.45*wet); C = mix(vec3(lum(C)), C, 1.+.12*wet)*(1.-.40*wet);
  vec2 n2 = (B.xy*2.-1.)*smoothstep(70., 20., dist); vec3 N = normalize(Ng+vec3(n2, 0.)); float sh = sunAt(vP, Ng, vS.x, 0.)*uDay; vec3 E = vE*B.w*clamp(1.+(N.z-Ng.z)*.5+dot(N.xy, Ng.xy)*.2, .5, 1.3); vec3 col = C*(E+uSun*sat(dot(N, uSunD))*sh*mix(1., B.w, .5))/PI;
  col += refl(reflect(-V, N), rough, vX.w, vE)*fresnel(vec3(.04), max(dot(N, V), .02), rough)*B.w*sat(1.1-rough)*.7; if (sh > 0.) col += sunSpec(N, V, max(rough, .25), vec3(.03))*sh*.5; oC = vec4(min(veil(col, vP), vec3(200.)), 1.);
}`;

export const SKYV = `in vec2 position; out vec2 u; void main(){ u = position; gl_Position = vec4(position, .999999, 1.); }`;
export const SKYF = /* glsl */`
in vec2 u; uniform mat4 uInvVP; out vec4 oC;
void main(){ vec4 a = uInvVP*vec4(u, 1., 1.); vec3 d = normalize(a.xyz/a.w-cameraPosition); vec3 c = d.z > -.09 ? skyAt(d, 0.) : skyAt(normalize(vec3(d.xy, .1)), 4.)*vec3(.16, .15, .12); float mu = dot(d, uSunD); c += uSun*uDay*(smoothstep(.99995, .99998, mu)*400.+exp((mu-1.)*900.)*.9);
  float m = mistAmount(cameraPosition, d, 900.), T = exp(-m); vec3 mist = uMistC+uSun*(.4816/pow(1.5184-1.44*mu, 1.5)*.25/PI)*uMist.w; c = c*T+mist*(1.-T); oC = vec4(min(c, vec3(200.)), 1.); }`;
