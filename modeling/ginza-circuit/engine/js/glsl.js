// Shader text. World axes: x east, y north, z up, metres. Light unit: 1 = 100 cd/m2.
// Light comes from two baked sets (sky and lamps) that are scaled by uSkyK and uLampK, so the hour can slide from dusk to night.

export const HEAD = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp usampler2D; precision highp sampler2DShadow;
#define PI 3.14159265
#define TAU 6.2831853
float sat(float x){ return clamp(x, 0., 1.); }
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
vec3 ok(vec3 c){ return vec3(c.x > 0. ? min(c.x, 64.) : 0., c.y > 0. ? min(c.y, 64.) : 0., c.z > 0. ? min(c.z, 64.) : 0.); }      // nothing negative, endless or undefined leaves a shader
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec3 rgbm(vec4 c){ return c.rgb*c.a*16.; }
`;

export const VERT = /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix;
uniform vec3 uSkyK, uLampK; uniform float uTime;
in vec4 aPos, aNrm, aTint, aL0, aL1; in vec2 aUV;
#ifdef INST
in vec4 iA, iB; in uvec4 iL0, iL1, iL2;
vec3 um(uint u){ return vec3(float(u & 255u), float((u >> 8) & 255u), float((u >> 16) & 255u))*float(u >> 24)*(16./65025.); }
#endif
out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vT; out vec3 vE; out vec3 vS; out vec2 vLM; out vec2 vZ; flat out ivec2 vL; flat out float vSeed;
void main(){
  mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz, n = aNrm.xyz;      // the unused last row carries the uv range
  vUV = vec2(M[0].w, M[1].w)+aUV*M[2].w; vT = vec4(aTint.rgb*aTint.rgb*2., aTint.a*aTint.a*64.); vSeed = aNrm.w*.5+.5;
  int l = int(aPos.w+.5); vL = ivec2(l & 1023, l >> 15); vLM = vec2(0.); vZ = vec2(1.);
#ifdef GLASS
  vZ = vec2(aL0.x+aL0.y*256., aL0.z+aL0.w*256.)*2.55;
#endif
#ifdef INST
  float c = cos(iA.w), s = sin(iA.w); mat3 R = mat3(c, s, 0., -s, c, 0., 0., 0., 1.); vT.rgb *= iB.yzw; vec3 q = p; p = iA.xyz+R*(p*iB.x); n = R*n; vL.y = 0;
#ifdef LEAF
  float sw = sin(uTime*1.3+iA.x*.7+iA.y)*.5+sin(uTime*2.9+p.x*1.3+p.y*1.7+p.z)*.5; p.xy += vec2(.8, .6)*sw*.012*smoothstep(1.5, 8., q.z)*(vL.x == 0 ? 1. : .0);
#endif
  vec3 k = n*n, a, b, a2, b2; bvec3 g = greaterThan(n, vec3(0.));
  vec3 sx0 = um(iL0.x), sx1 = um(iL0.y), sy0 = um(iL0.z), sy1 = um(iL0.w), sz0 = um(iL1.x), sz1 = um(iL1.y), lx0 = um(iL1.z), lx1 = um(iL1.w), ly0 = um(iL2.x), ly1 = um(iL2.y), lz0 = um(iL2.z), lz1 = um(iL2.w);
  a = k.x*(g.x ? sx0 : sx1)+k.y*(g.y ? sy0 : sy1)+k.z*(g.z ? sz0 : sz1); b = k.x*(g.x ? lx0 : lx1)+k.y*(g.y ? ly0 : ly1)+k.z*(g.z ? lz0 : lz1);
#ifdef LEAF
  {      // how open the crown is toward the six sides (made by pack.py), turned with the tree
    float c2 = c*c, s2 = s*s; vec4 t = aL0; float xp = c2*(c > 0. ? t.x : t.y)+s2*(s > 0. ? t.w : t.z), xm = c2*(c > 0. ? t.y : t.x)+s2*(s > 0. ? t.z : t.w), yp = s2*(s > 0. ? t.x : t.y)+c2*(c > 0. ? t.z : t.w), ym = s2*(s > 0. ? t.y : t.x)+c2*(c > 0. ? t.w : t.z), zp = aL1.x, zm = aL1.y; vLM = vec2(aL1.z, aL1.w);
    sx0 *= xp; sx1 *= xm; sy0 *= yp; sy1 *= ym; sz0 *= zp; sz1 *= zm; lx0 *= xp; lx1 *= xm; ly0 *= yp; ly1 *= ym; lz0 *= zp; lz1 *= zm; a = k.x*(g.x ? sx0 : sx1)+k.y*(g.y ? sy0 : sy1)+k.z*(g.z ? sz0 : sz1); b = k.x*(g.x ? lx0 : lx1)+k.y*(g.y ? ly0 : ly1)+k.z*(g.z ? lz0 : lz1);
  }
  a2 = k.x*(g.x ? sx1 : sx0)+k.y*(g.y ? sy1 : sy0)+k.z*(g.z ? sz1 : sz0); b2 = k.x*(g.x ? lx1 : lx0)+k.y*(g.y ? ly1 : ly0)+k.z*(g.z ? lz1 : lz0); a = mix(a, a2, .3)+(sx0+sx1+sy0+sy1+sz0+sz1)*.02; b = mix(b, b2, .26)+(lx0+lx1+ly0+ly1+lz0+lz1)*.02;
#endif
#else
  vec3 a = vec3(0.), b = vec3(0.);
#ifndef GLASS
  if (vL.y == 1) vLM = vec2(aL0.x+aL0.y*256., aL0.z+aL0.w*256.)*(255./65535.); else { a = aL0.rgb*aL0.a*16.; b = aL1.rgb*aL1.a*16.; }
#endif
#endif
  vS = a*uSkyK; vE = b*uLampK; vP = p; vN = n; gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.));
}`;

// light, reflections, haze: shared by everything that is lit
export const LIGHT = /* glsl */`
uniform vec3 cameraPosition; uniform vec3 uSkyK, uLampK; uniform float uTime, uWetness;
uniform sampler2DArray uEnv; uniform sampler2D uEnvPos; uniform usampler2D uEnvMap; uniform vec4 uEnvGrid; uniform int uEnvN, uEnvCam; uniform float uFog;
uniform sampler2D uNoise;
vec3 envAt(int i, vec3 P, vec3 R, float lod){
  vec4 a = texelFetch(uEnvPos, ivec2(i, 0), 0), b = texelFetch(uEnvPos, ivec2(i, 1), 0); vec2 n = vec2(-b.w, b.z); vec3 q = P-a.xyz; float d = dot(R.xy, n), o = dot(q.xy, n);
  float k = d > 0. ? (b.x-o)/max(d, 1e-3) : (b.y+o)/max(-d, 1e-3); k = clamp(k, 1.5, 70.); if (R.z < -.01) k = min(k, max((P.z-a.w)/-R.z, .3)); vec3 v = q+R*k;
  return textureLod(uEnv, vec3(atan(v.y, v.x)/TAU, acos(clamp(v.z/length(v), -1., 1.))/PI, float(i)), lod).rgb;
}
void envPick(vec3 P, out int i, out int j, out float t){      // the two panoramas along the lap on both sides of P
  ivec2 c = clamp(ivec2((P.xy-uEnvGrid.xy)*uEnvGrid.z), ivec2(0), textureSize(uEnvMap, 0)-1); i = int(texelFetch(uEnvMap, c, 0).r); int a = (i+uEnvN-1)%uEnvN, b = (i+1)%uEnvN; vec2 p = texelFetch(uEnvPos, ivec2(i, 0), 0).xy, d = texelFetch(uEnvPos, ivec2(b, 0), 0).xy-p; t = dot(P.xy-p, d)/dot(d, d); j = b;
  if (t < 0.){ d = texelFetch(uEnvPos, ivec2(a, 0), 0).xy-p; t = dot(P.xy-p, d)/dot(d, d); j = a; } t = clamp(t, 0., 1.);
}
vec3 envSpec(vec3 P, vec3 R, float rough){ int i, j; float t; envPick(P, i, j, t); float l = rough*6.;
#if QUALITY > 0
  return mix(envAt(i, P, R, l), envAt(j, P, R, l), t);
#else
  return envAt(t > .5 ? j : i, P, R, l);
#endif
}
vec4 haze(vec3 P){      // thicker near the street, takes its colour from the street lights in that direction
  vec3 d = P-cameraPosition; float L = length(d); d /= L; float h = max(cameraPosition.z-3., 0.), k = d.z*.045; float x = abs(k*L) < 1e-3 ? L : (1.-exp(-k*L))/k; float f = 1.-exp(-uFog*(L*.35+x*exp(-h*.045)*.65)); vec3 r = normalize(vec3(d.xy, d.z*.6+.05));
  vec2 az = vec2(atan(r.y, r.x)/TAU, float(uEnvCam)); vec3 q = textureLod(uEnv, vec3(az.x, .47, az.y), 5.).rgb, t = textureLod(uEnv, vec3(az.x, .3, az.y), 5.4).rgb;      // street glow below, sky above
  float up = 1.-exp(-max(P.z-3., 0.)*mix(.035, .012, sat(L/500.))); return vec4(mix(q*vec3(.95, .84, .7), t*vec3(.72, .86, 1.1)+vec3(.012, .018, .03)*uSkyK, up), sat(f));
}
vec3 fresnel(vec3 f0, float c, float rough){ return f0+(max(vec3(1.-rough), f0)-f0)*pow(1.-c, 5.); }
`;

export const LAMPS = /* glsl */`
uniform sampler2D uLampT; uniform usampler2D uLampG; uniform vec4 uLampGrid; uniform float uLampOn;
uniform vec4 uHead[2]; uniform vec3 uHeadD, uHeadC; 
#ifdef SHADOW
uniform sampler2DShadow uHeadS;
#endif
 uniform mat4 uHeadM; uniform float uHeadOn;
float ggx(float nh, float a){ float a2 = a*a, d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float vis(float nl, float nv, float a){ float k = a*.5+.05; return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k)); }
vec3 lamps(vec3 P, vec3 N, vec3 V, float rough, vec3 f0, out vec3 dom){      // highlights of the nearest lamps (their diffuse light is baked), dom = where most lamp light comes from
  vec3 s = vec3(0.); dom = vec3(0.); float w = 0.; ivec2 g = ivec2((P.xy-uLampGrid.xy)*uLampGrid.z), z = textureSize(uLampG, 0)/ivec2(1, 2); if (any(lessThan(g, ivec2(0))) || any(greaterThanEqual(g, z)) || uLampOn < .5) return s;
  uvec4 A = texelFetch(uLampG, ivec2(g.x, g.y*2), 0), B = texelFetch(uLampG, ivec2(g.x, g.y*2+1), 0); float a0 = max(rough*rough, .002), nv = max(dot(N, V), .02);
  for (int i = 0; i < NLAMP; i++){
    uint id = i < 4 ? A[i] : B[i-4]; if (id == 65535u) break; ivec2 t = ivec2(int(id & 1023u), int(id >> 10)*3); vec4 p = texelFetch(uLampT, t, 0), c = texelFetch(uLampT, t+ivec2(0, 1), 0), d = texelFetch(uLampT, t+ivec2(0, 2), 0);
    vec3 L = p.xyz-P; float r2 = max(dot(L, L), .04), r = sqrt(r2); L /= r; float e = c.w/(4.*PI*r2); if (d.w > -.99) e *= smoothstep(d.w, d.w+.12, dot(-L, d.xyz)); e *= sat(1.6-r/28.); float nl = dot(N, L); dom += L*e; w += e; if (nl <= 0.) continue;
    float a = min(a0+p.w/(3.*r), 1.); vec3 H = normalize(L+V); float nh = sat(dot(N, H)), q = a0/a; s += c.rgb*e*nl*ggx(nh, a)*q*q*vis(nl, nv, a)*fresnel(f0, sat(dot(V, H)), 0.);
  }
  dom = w > 0. ? dom/w : dom; return min(s*uLampK, vec3(60.));
}
float beam(vec3 d){ vec3 f = uHeadD, r = normalize(cross(f, vec3(0., 0., 1.))), u = cross(r, f); float x = dot(d, r), y = dot(d, u), z = dot(d, f); if (z <= 0.) return 0.; x /= z; y /= z; float core = exp(-x*x*9.-(y+.045)*(y+.045)*260.)*1.5, wide = exp(-x*x*2.2-(y+.1)*(y+.1)*42.)*.42, cut = 1.-smoothstep(-.02, .025, y-max(-x, 0.)*.12); return (core+wide)*mix(.045, 1., cut); }
vec3 head(vec3 P, vec3 N, vec3 V, vec3 alb, float rough, vec3 f0){      // the driven car's head lamps
  if (uHeadOn < .01) return vec3(0.); vec3 s = vec3(0.); vec4 q = uHeadM*vec4(P, 1.); q.xyz /= q.w; float sh = 1.;
#ifdef SHADOW
  if (q.w > 0. && all(lessThan(abs(q.xy-.5), vec2(.5))) && q.z < 1.){ sh = 0.; vec2 e = 1.2/vec2(textureSize(uHeadS, 0)); for (int i = 0; i < 4; i++) sh += texture(uHeadS, vec3(q.xy+vec2(i&1, i>>1)*e*2.-e, q.z-.0006)); sh *= .25; }
#endif
  if (sh <= 0.) return s; float a0 = max(rough*rough, .004), nv = max(dot(N, V), .02);
  for (int i = 0; i < 2; i++){ vec3 L = uHead[i].xyz-P; float r2 = dot(L, L), r = sqrt(r2); L /= r; float e = beam(-L)/r2, nl = sat(dot(N, L)); float a = min(a0+.09/(3.*r), 1.); vec3 H = normalize(L+V); float k = a0/a; s += e*nl*(alb/PI+ggx(sat(dot(N, H)), a)*k*k*vis(nl, nv, a)*fresnel(f0, sat(dot(V, H)), 0.)); }
  return s*uHeadC*sh*uHeadOn;
}
`;

export const SOLID = /* glsl */`
uniform sampler2DArray uA, uN; uniform vec4 uLay[NLAY*2]; uniform sampler2D uLmS, uLmL; uniform vec2 uLmG;
uniform sampler2D uWet; uniform vec4 uWetR; uniform float uPuddle;
uniform sampler2D uMir; uniform mat4 uMirVP; uniform vec3 uMirK; uniform vec4 uMirPlane;
uniform mat4 uCarInv; uniform vec4 uCarBox; uniform vec4 uLit;
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec3 vS; in vec2 vLM; flat in ivec2 vL; flat in float vSeed;
out vec4 oC;
vec3 mirror(vec3 P, vec3 R, float rough, float nv){      // picture of the street seen in the wet road; rough film smears it up and down
  float a = rough*rough, spread = a*1.35+.0015; vec3 s = vec3(0.); float w = 0., lod = max(log2(max(spread*(.09+nv*.9), 1e-4)*uMirK.y)+.4, 0.); int n = spread < .01 ? 1 : MTAP;
  for (int i = 0; i < n; i++){ float x = n == 1 ? 0. : (float(i)+.5)/float(n)*2.-1.; vec3 r = normalize(R+vec3(0., 0., x*spread*2.2)); r.z = max(r.z, .004); float g = exp(-x*x*2.2); vec4 c = uMirVP*vec4(P+r*uMirK.x, 1.); if (c.w <= 0.) continue; vec2 u = c.xy/c.w*.5+.5; vec2 e = min(u, 1.-u); g *= smoothstep(-.02, .06, min(e.x, e.y))+1e-4; s += textureLod(uMir, clamp(u, .002, .998), n == 1 ? 0. : max(lod, log2(spread*4.4/float(n)*uMirK.y*.5))).rgb*g; w += g; }
  return s/max(w, 1e-4);
}
#if defined(ROAD) && !defined(MIRROR)
uniform highp sampler2D uTrack; uniform sampler2D uGrain; uniform float uLen;
vec4 track(vec2 p){      // place on the lap: s, d, distance from the racing line, how hard cars brake here
  vec2 u = (p-uWetR.xy)*.5-.5, f = fract(u); ivec2 i = ivec2(floor(u)); vec4 a = texelFetch(uTrack, i, 0), b = texelFetch(uTrack, i+ivec2(1, 0), 0), c = texelFetch(uTrack, i+ivec2(0, 1), 0), d = texelFetch(uTrack, i+ivec2(1, 1), 0); if (max(max(a.y, b.y), max(c.y, d.y)) > 500.) return vec4(0., 999., 999., 0.);
  b.x += uLen*round((a.x-b.x)/uLen); c.x += uLen*round((a.x-c.x)/uLen); d.x += uLen*round((a.x-d.x)/uLen); return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float seam(float x, float w, float px){ float q = max(w, px*.7); return exp(-x*x/(q*q))*w/q; }      // a thin line that never falls between two pixels
// repairs, joints, tyre marks: x = paler or darker stone, y = bitumen on top, z = rubber, w = new asphalt
vec4 street(vec4 T, vec4 m0, vec4 m1){
  float S = T.x, D = T.y, X = T.z, B = T.w; vec4 o = vec4(1., 0., 0., 0.); float px = max(length(vec2(dFdx(D), dFdy(D))), 1e-4), ps = max(length(vec2(dFdx(S), dFdy(S))), 1e-4);
  float L = floor(D/3.4+.5); vec2 id = vec2(floor(S/17.+hash(vec2(L, 3.1))), L); float h = hash(id*1.31+7.7), a = hash(id+3.3), b = hash(id+9.1), c = hash(id+21.7);
  if (h < .34){ vec2 q = vec2(fract(S/17.+hash(vec2(L, 3.1)))*17., (D/3.4+.5-L)*3.4); vec2 lo = vec2(1.+a*7., .06+.5*step(.6, b)), hi = vec2(16.-b*6., 3.34-1.5*step(.5, c)); vec2 e = min(q-lo, hi-q); float k = min(e.x+(m1.x-.5)*.05, e.y+(m1.y-.5)*.04), p = max(px, ps*.4); float in_ = smoothstep(-p, p+.01, k); o.x *= mix(1., h < .19 ? .58 : 1.45, in_); o.w = in_*step(h, .19); o.y = max(o.y, seam(k, .035, p)*.9); }
  float J = 3.4*(floor(D/3.4)+.5); o.y = max(o.y, seam(D-J+(m0.w-.5)*.12, .02, px)*.7*step(.35, hash(vec2(floor(S/43.), J))));      // joints between the lanes
  float C = floor(S/19.), x = hash(vec2(C, 5.)); if (x > .45) o.y = max(o.y, seam(fract(S/19.)*19.-4.-x*9.+(m0.x-.5)*1.2+(m1.x-.5)*.25, .03, ps)*.9);      // cracks filled with tar, across and along
  float M = floor(S/37.), y = hash(vec2(M, 8.)); if (y > .4){ float t = fract(S/37.); o.y = max(o.y, seam(D-(y-.7)*17.-(m0.y-.5)*5.-(m1.z-.5)*.35, .032, px)*.9*smoothstep(0., .04, t)*smoothstep(1., .9, t)); }
  float wh = exp(-pow((abs(X)-.8)/.27, 2.)), br = exp(-X*X/3.4), z = (wh*.6+br*.32)*(.42+.58*B)*(.55+.9*m0.z)*(.75+.5*texture(uNoise, vec2(S*.011, D*1.7)).x);      // rubber on the line
  for (int k = 0; k < 3; k++){ float l = 26.+7.*float(k), n = floor(S/l), r = hash(vec2(n, 31.+float(k))), t = fract(S/l), q = hash(vec2(n, 57.+float(k))); if (r > mix(.34, .95, B)) continue; float e = X-(q-.5)*3.4-sin(t*2.6+q*6.)*.35*(1.-B), w = abs(abs(e)-.8); z = max(z, seam(max(w-.075, 0.), .05, px)*smoothstep(q*.4, q*.4+.1, t)*smoothstep(.98, .72+.2*r, t)*(.45+.55*texture(uNoise, vec2(S*.03, D*4.3)).y)*1.15); }
  o.z = sat(z); return o;
}
#endif
void main(){
  vec3 Ng = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; vec4 l0 = uLay[vL.x*2], l1 = uLay[vL.x*2+1]; vec2 uv = vUV*l0.xy, dx = dFdx(uv), dy = dFdy(uv); float lay = float(vL.x);
#ifdef MIRROR
  if (dot(uMirPlane, vec4(vP, 1.)) < -.02) discard;
#endif
  // colour + height, normal + roughness + occlusion; surfaces without a pattern are shifted patch by patch so that nothing repeats
  vec4 A, B;
#if QUALITY > 0 && !defined(MIRROR)
  if (l1.y > .5){ vec2 ps = abs(Ng.z) > .7 ? vP.xy : vec2(vUV.x, vP.z); float k = textureLod(uNoise, ps*.021+vSeed, 0.).x*8., f = fract(k), i = floor(k); vec2 o0 = sin(vec2(3., 7.)*i), o1 = sin(vec2(3., 7.)*(i+1.)); vec4 a0 = textureGrad(uA, vec3(uv+o0, lay), dx, dy), a1 = textureGrad(uA, vec3(uv+o1, lay), dx, dy); f = smoothstep(.2, .8, f-.1*dot(a0.rgb-a1.rgb, vec3(1.))); A = mix(a0, a1, f); B = mix(textureGrad(uN, vec3(uv+o0, lay), dx, dy), textureGrad(uN, vec3(uv+o1, lay), dx, dy), f); }
  else
#endif
  { A = textureGrad(uA, vec3(uv, lay), dx, dy); B = textureGrad(uN, vec3(uv, lay), dx, dy); }
  if (l1.w > .5){ float k = smoothstep(.005, .018, max(length(dx), length(dy))); if (k > 0.){ A = mix(A, textureLod(uA, vec3(uv, lay), 12.), k); B = mix(B, textureLod(uN, vec3(uv, lay), 12.), k); B.xy = mix(B.xy, vec2(.5), k); B.z = max(B.z, .42*k); } }      // fine holes and slats: only their mean colour from afar, no shimmer
  if (B.z < .34){ vec4 q = textureGrad(uN, vec3(uv, lay), max(abs(dx), vec2(.03)), max(abs(dy), vec2(.03))); q.xy = mix(vec2(.5), q.xy, .5); B = mix(q, B, smoothstep(.2, .34, B.z)); }      // glass and polish: the blocks of the jpg would show in a lamp's image
  vec3 alb = A.rgb*vT.rgb, emi = alb*vT.w*uLampK; float hgt = A.a, metal = l0.w, rough = B.z, ao = B.w; vec2 n2 = B.xy*2.-1.;
  float glz = 0.; vec3 Es, El; if (vL.y == 1){ vec3 a = texture(uLmS, vLM).rgb, b = texture(uLmL, vLM).rgb; Es = a*a*uLmG.x*uSkyK; El = b*b*uLmG.y*uLampK; } else { Es = vS; El = vE; }
  if (l1.z > .5){      // distant houses: every window has its own lamp
    vec2 c = floor(uv*4.); float id = vSeed*91.7, r = hash(c+id), fl = hash(vec2(c.y, id)), q = hash(c.yx+id*1.7), home = step(.62, fract(id*3.17)), run = 3.+floor(9.*hash(vec2(id, c.y*.37)));      // offices: whole stretches of a floor share lamps; homes: every window for itself
    float g = hash(vec2(floor((c.x+fl*17.)/run), c.y)+id); float on = mix(q > .93 ? step(r, .5) : step(g, mix(uLit.x, uLit.y, fl)), step(r, uLit.x*1.05), home); float t = mix(g, q, home); vec3 tone = mix(vec3(1., .72, .42), vec3(.9, .96, 1.), smoothstep(.25, .6, mix(fl*.55+t*.45, t*.42, home))); vec2 w = fract(uv*4.); float blind = q < .3 ? .45+.4*step(w.y, .5) : 1., in_ = .55+.45*w.y+.3*hash(floor(uv*24.)+id); float far = smoothstep(2., .3, length(vec2(length(dx), length(dy)))*4.); tone *= mix(1., in_*blind, far);
    glz = hgt; vec3 win = tone*(.2+1.05*t*t)*mix(mix(.36, .2, home), on, smoothstep(3., .8, length(dy)*4.)); emi += win*hgt*uLampK*uLit.z*(r > .85 ? .6 : 1.); rough = mix(rough, .1, hgt); alb *= 1.-.75*hgt; hgt = 0.;
  }
#ifdef MIRROR
  vec3 col = alb*(Es+El)*mix(1., ao, .7)*(1.-metal*.7)+emi; if (metal > .5 || rough < .2) col += envSpec(vP, reflect(-V, Ng), max(rough, .15))*mix(vec3(.05), alb, metal); vec4 hz = haze(vP); oC = vec4(min(ok(mix(col, hz.rgb, hz.a)), vec3(24.)), 1.); return;
#else
  // bump
  if (metal > .5 && Ng.z > .9 && abs(dot(uMirPlane, vec4(vP, 1.))) < .12){ metal = .25; alb *= .42; rough = max(rough, .42); }      // iron covers and gratings in the road
  float fade = 1.; vec3 q0 = dFdx(vP), q1 = dFdy(vP); vec2 t0 = dFdx(vUV), t1 = dFdy(vUV); vec3 T = q0*t1.y-q1*t0.y, Bt = q1*t0.x-q0*t1.x; float mx = max(dot(T, T), dot(Bt, Bt)); vec3 N = Ng; float iv = mx > 0. ? inversesqrt(mx) : 0., dt = t0.x*t1.y-t0.y*t1.x; if (dt < 0.) iv = -iv;
  vec3 nt = vec3(n2, sqrt(max(1.-dot(n2, n2), .05))); float up = smoothstep(.55, .9, Ng.z);
  // broad unevenness: tone, dust, wear
  vec2 pw = abs(Ng.z) > .7 ? vP.xy : vec2(dot(vP.xy, vec2(-Ng.y, Ng.x)), vP.z); vec4 m0 = texture(uNoise, pw*.043+vSeed*3.1), m1 = texture(uNoise, pw*.31+vSeed*7.7); float mac = (m0.y-.5)*.34+(m1.x-.5)*.2; alb *= 1.+mac*(1.-metal*.6); rough = sat(rough*(1.+(m1.z-.5)*.35));
  // rain
  vec4 wt = texture(uWet, (vP.xy-uWetR.xy)*uWetR.zw); float gr = 0., roof = wt.g*step(vP.z, 9.), film = 0., damp = 0., por = l0.z, wet = uWetness;
  if (up > .01){
    vec4 st = vec4(1., 0., 0., 0.); float line = 0., grit = 0.;
#ifdef ROAD
    if (vL.x == LASPH || vL.x == LASPHN || por > .7){ vec4 T = track(vP.xy); if (T.y < 13. && T.y > -13.){ st = street(T, m0, m1); line = exp(-T.z*T.z/5.); } grit = 1.; }
#endif
    damp = wet*(1.-.6*roof)*up; float lv = wt.r+(m0.z-.5)*.22+(m1.y-.5)*.13-roof*.5; float lev = (lv-(.87-uPuddle*.74))*3.2; film = sat(smoothstep(0., .42, lev+(.55-hgt)*.55))*step(.02, wet)*up; float dry = grit*(1.-film)*smoothstep(.18, .95, (m0.w-.5)*1.5+(m1.x-.5)*.5+line*.42+(.5-lv)*.9+.28-uPuddle*.3-st.w*.25); damp *= 1.-.62*dry; float thin = smoothstep(.25, .9, damp+(.5-hgt)*.35+(m1.w-.5)*.3);
    alb *= st.x; alb = mix(alb, vec3(.022, .021, .02), max(st.y*.92, st.z*.8)); float por0 = smoothstep(.3, .7, por); por *= 1.-max(st.y, max(st.z*.6, st.w*.3)); hgt = mix(hgt, .5, st.y);
    rough = mix(rough, mix(mix(.36, .13, thin), mix(.46, .25, thin), por0)+(hgt-.5)*.12, damp); rough = mix(rough, .17, st.y*damp*.8); rough = mix(rough, rough*.82, st.z*damp); rough = mix(rough, .035, film); nt.xy *= mix(1., .55, damp)*(1.-film); alb *= mix(1., mix(1., .42, por), damp); alb *= 1.-.25*film;
    vec2 rp = vP.xy*1.7; float rt = uTime*.6; vec2 rip = (texture(uNoise, rp*.21+vec2(rt*.05, rt*.03)).xy+texture(uNoise, rp*.17-vec2(rt*.04, -rt*.05)).zw-1.)*.012*film; nt.xy += rip;
#ifdef ROAD
    if (grit > 0. && dist < 60.){      // single wet stones; their picture stays two pixels wide, so that the road keeps its grain into the distance
      vec2 g0 = dFdx(vP.xy), g1 = dFdy(vP.xy); float sh = min(length(g0), length(g1)), lg = max(log2(max(sh*1.25, .0045)/.0045), 0.), fl = floor(lg), f = fract(lg), t = exp2(-fl)/(.0045*256.); vec4 a = textureGrad(uGrain, vP.xy*t, g0*t*.3, g1*t*.3)-.5;
#if QUALITY > 0
      vec4 b = textureGrad(uGrain, vP.xy*t*.5+.37, g0*t*.15, g1*t*.15)-.5; a = mix(a, b, f)/sqrt(f*f+(1.-f)*(1.-f));
#endif
      gr = damp*(1.-film)*(1.-st.y*.8)*(1.-st.z*.45)*smoothstep(60., 9., dist); nt.xy += a.xy*GRAIN*gr; alb *= 1.+a.z*.55*gr*(1.-st.y); rough = clamp(rough*(1.+a.w*.5*gr)-.05*gr, .04, 1.);
    }
#endif
  } else {      // walls: dirt that ran down, damp streaks, splashes at the foot
    float st = texture(uNoise, vec2(pw.x*.55+vSeed, pw.y*.018)).x*.6+texture(uNoise, vec2(pw.x*1.9, pw.y*.05+vSeed)).y*.4, foot = exp(-max(dot(uMirPlane, vec4(vP, 1.))-.12, 0.)*2.2)*step(abs(Ng.z), .5); float run = smoothstep(.56, .78, st)*(1.-metal*.5);
    alb *= 1.-.26*run*(1.-foot)-.22*foot*m1.y; damp = wet*sat(run*.75+foot*.8)*(1.-roof); alb *= mix(1., mix(1., .55, por), damp); rough = mix(rough, rough*.5+.03, damp);
  }
  N = normalize(mat3(T*iv, Bt*iv, Ng)*nt); if (dot(N, N) < .5 || mx <= 0.) N = Ng; float nv = max(dot(N, V), .015);
  vec3 f0 = mix(vec3(.04), alb, metal); f0 = mix(f0, max(f0, vec3(.022)), damp); if (film > 0.) f0 = mix(f0, vec3(.021), film); f0 = mix(f0, vec3(.12, .13, .145), glz); vec3 dif = alb*(1.-metal);
  // baked light, tilted a little by the bumps
  vec3 dom; vec3 sp = lamps(vP, N, V, max(rough*(1.-.35*gr), .06), f0, dom); Es *= clamp(1.+(N.z-Ng.z)*.6, .5, 1.5); El *= clamp(1.+dot(N-Ng, dom)*1.1, .35, 1.8); float occ = mix(1., ao, 1.-film*.8);
  vec3 ca = (uCarInv*vec4(vP, 1.)).xyz; float cs = 1.; if (uCarBox.w > .5){ vec2 e = max(abs(ca.xy)-uCarBox.xy, 0.); float o = exp(-dot(e, e)*7.)*exp(-max(ca.z, 0.)*5.); vec2 ii = sat2(1.-abs(ca.xy)/uCarBox.xy); cs = 1.-o*(.55+.4*smoothstep(0., .5, min(ii.x, ii.y))); }
  vec3 E = (Es+El)*occ*cs; vec3 col = dif*E;
  vec3 R = reflect(-V, N); if (dot(R, Ng) < 0.) R = normalize(R-1.05*dot(R, Ng)*Ng); vec3 F = fresnel(f0, nv, rough); vec3 rf = envSpec(vP, R, rough);
  // what the room above cannot see it cannot reflect: compare baked light with the open street
  float open = sat(lum(Es+El)*2.6/max(lum(textureLod(uEnv, vec3(.25, .3, float(uEnvCam)), 8.).rgb), .02)+.25); rf *= mix(open, 1., max(film*.5, glz*.8))*mix(1., ao, .6*(1.-film));
#if MTAP > 0
  float mw = up*step(.5, uMirK.z)*smoothstep(.75, .25, abs(dot(uMirPlane, vec4(vP, 1.))))*smoothstep(.9, .975, Ng.z); if (mw > .001){ vec3 Rm = reflect(-V, normalize(vec3(N.xy*mix(.6, 1., film), N.z))); rf = mix(rf, mirror(vP, Rm, rough*(1.-.16*gr), nv), mw); }
#endif
  col += rf*F*cs+sp*occ+head(vP, N, V, dif, max(rough, .1), f0)+emi;
  vec4 hz = haze(vP); oC = vec4(ok(mix(col, hz.rgb, hz.a)), 1.);
#endif
}`.replace('#if defined(ROAD)', 'vec2 sat2(vec2 v){ return clamp(v, 0., 1.); }\n#if defined(ROAD)');

export const GLASS = /* glsl */`
uniform sampler2D uRoom0, uRoom1, uRoomZ; uniform sampler2D uRoomT; uniform vec4 uMirPlane;
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec3 vS; in vec2 vZ; flat in ivec2 vL; flat in float vSeed;
out vec4 oC;
vec2 drops(vec2 p, float dist){      // rain on the pane, seen from close by: tilt of the water surface
  if (dist > 3.2) return vec2(0.); vec2 o = vec2(0.); for (int k = 0; k < 2; k++){ vec2 q = p*(k == 0 ? 34. : 70.), i = floor(q), f = fract(q)-.5; float h = hash(i+vSeed*3.+float(k)*7.), g = hash(i*1.7+4.3); if (h > .16) continue; vec2 c = (vec2(g, fract(g*17.))-.5)*.5; float R = .1+.17*fract(h*91.); vec2 d = (f-c)/R; d.y *= .85; float l = dot(d, d); if (l < 1.) o = d*sqrt(l); } return o*smoothstep(3.2, 1.8, dist);
}
vec2 wrap(vec2 q){ return vec2(clamp(1.-abs(1.-mod(q.x, 2.)), .003, .997), clamp(q.y, .003, .997)); }      // a wide shop goes on as its mirror picture
vec2 room(vec2 u, vec3 r, vec2 S, float dep, float cam, vec4 rc, float side, bool relief, float dist){      // where in the picture of the room the ray ends
  vec3 o = vec3(u*S, 0.), tt = vec3(r.x > 0. ? (S.x*(1.+side)-o.x)/r.x : (-S.x*side-o.x)/min(r.x, -1e-4), r.y > 0. ? (S.y-o.y)/max(r.y, 1e-4) : -o.y/min(r.y, -1e-4), dep/r.z); float t = min(tt.x, min(tt.y, tt.z)); vec3 h = o+r*t; vec2 q0 = u, q1 = (h.xy-S*.5)*cam/(cam+h.z)/S+.5;
#if QUALITY > 0 && defined(RELIEF) && !defined(MIRROR)
  if (relief){      // things stand in front of the back wall. r = depth, g = least depth within 9 texels: long steps where nothing is near, then short ones
    vec2 X = vec2(textureSize(uRoomZ, 0)), px = (rc.zw-rc.xy)*X; float L = max(length((q1-q0)*px), 1.), fs = 1.5*clamp(dist/9., 1., 3.)/L, cs = 7./L, a = 1./cam, b = 1./(cam+h.z) , s = 0., p = 0., zs = dep; bool beh = false;
#define RZ(x) texelFetch(uRoomZ, ivec2(mix(rc.xy, rc.zw, wrap(mix(q0, q1, x)))*X), 0).rgb
#define RP(x) (1./mix(a, b, x)-cam)
    for (int i = 0; i < 84; i++){
      float e = s+cs; if (e < 1.){ vec3 g = RZ(s+cs*.5)*dep; if (beh ? (RP(s) > g.b+.05 && g.b < dep*.9) : RP(e) < g.g+.02){ s = e; continue; } }
      p = s; s += fs; fs *= 1.03; if (s >= 1.) break; zs = RZ(s).r*dep; if (RP(s)-zs-.03 <= 0.){ beh = false; continue; } bool wall = zs > dep*.95; if (beh && !wall) continue;
      for (int n = 0; n < 5; n++){ float m = (p+s)*.5; if (RP(m) > RZ(m).r*dep+.03) s = m; else p = m; } if (wall) break;
      zs = RZ(s).r*dep; if (RP(s)-zs < .13){ s = min(s+.7/L, 1.); break; } beh = true;      // far behind the edge of a thing: the view goes on to what stands behind it
    }
    s = min(s, 1.); q1 = mix(q0, q1, s);
  }
#endif
  return wrap(q1);
}
void main(){
  vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist;
#ifdef MIRROR
  if (dot(uMirPlane, vec4(vP, 1.)) < -.02) discard;
#endif
  vec3 T = normalize(cross(vec3(0., 0., 1.), N)), U = cross(N, T); vec2 S = max(vZ, vec2(.2));
#ifndef PANE
  vec4 rc = texelFetch(uRoomT, ivec2(vL.x, 0), 0), rp = texelFetch(uRoomT, ivec2(vL.x, 1), 0), rq = texelFetch(uRoomT, ivec2(vL.x, 2), 0);
  // the room: walk the view ray into a box behind the pane and look up the picture that was taken from the front
  float nv0 = dot(V, N); vec3 r = vec3(vec2(dot(-V, T), dot(-V, U))*mix(1., .8, smoothstep(.64, .3, nv0)), max(nv0, .05)); float dep = rp.z*S.y/max(rp.y, .5), cam = rp.w*S.y/max(rp.y, .5); vec2 Sr = vec2(max(S.x, rp.x*S.y/max(rp.y, .5)), S.y), sc = S/Sr, ru = (vUV-.5)*sc+.5; ru.x += (fract(vSeed*7.31)-.5)*(1.-sc.x)*.7; vec2 gx = dFdx(vUV)*sc*(rc.zw-rc.xy), gy = dFdy(vUV)*sc*(rc.zw-rc.xy), dr = vec2(0.);      // a narrow pane shows a part of the room, not all of it squeezed
#ifndef MIRROR
  dr = drops(vUV*S, dist);
#endif
  vec3 c = vec3(0.); vec2 vu = ru-dr*.05/Sr;
#if QUALITY > 0 && defined(RELIEF) && !defined(MIRROR)
  vec2 jx = dFdx(vUV)*sc, jy = dFdy(vUV)*sc; int K = dist < 14. && rq.w < .5 ? (QUALITY > 1 ? 4 : 2) : 1;      // several rays for a smooth edge close by
  for (int k = 0; k < K; k++){ vec2 u = vu; if (K == 2) u += (jx*.25+jy*.25)*(k == 0 ? 1. : -1.); else if (K == 4) u += jx*(k == 0 ? -.125 : k == 1 ? .375 : k == 2 ? -.375 : .125)+jy*(k == 0 ? -.375 : k == 1 ? -.125 : k == 2 ? .125 : .375); vec2 uv = mix(rc.xy, rc.zw, room(clamp(u, 0., 1.), r, Sr, dep, cam, rc, rq.x, dist < 45. && rq.w < .5, dist)); c += rq.w < .5 ? textureGrad(uRoom0, uv, gx, gy).rgb : textureGrad(uRoom1, uv, gx, gy).rgb; } c /= float(K);
#else
  { vec2 uv = mix(rc.xy, rc.zw, room(vu, r, Sr, dep, cam, rc, rq.x, false, dist)); c = rq.w < .5 ? textureGrad(uRoom0, uv, gx, gy).rgb : textureGrad(uRoom1, uv, gx, gy).rgb; }
#endif
  { float cl = smoothstep(.55, 1., c.g)*.75; c = lin(c); c = mix(c, vec3(1.04, .985, .9)*lum(c), cl); } c *= rq.y*vT.rgb*uLampK; { float l = lum(c), k = max(l-.3, 0.), e = (min(l, .3)+k/(1.+k*mix(.3, ROOMK, smoothstep(4., 22., dist))))/max(l, 1e-4); c *= e*mix(1., pow(clamp(l*e, .05, 1.6)/.75, .3), smoothstep(26., 8., dist)); }
#else
  vec3 c = vec3(0.);
#endif
  float id = hash(floor(vP.xy*.37)+vSeed*17.+floor(vP.z*.31));
#ifdef MIRROR
  oC = vec4(min(ok(mix(c+envSpec(vP, reflect(-V, N), .1)*.12, haze(vP).rgb, haze(vP).a)), vec3(24.)), 1.); return;
#else
  vec2 w = (texture(uNoise, vUV*S*.035+id).xy-.5)*.018+(vec2(id, fract(id*7.3))-.5)*.008; vec2 wd = w+drops(vUV*S, dist)*.3; vec3 n = normalize(N+T*wd.x+U*wd.y); vec3 R = reflect(-V, n); float nv = sat(dot(n, V)); float F = .045+.955*pow(1.-nv, 5.); F = min(F*1.75, 1.); vec3 rf = envSpec(vP, R, .02);
  float dirt = texture(uNoise, vUV*S*.21+id).z*.6+texture(uNoise, vUV*S*vec2(1.3, .06)).x*.4; dirt = smoothstep(.45, .95, dirt)*.05+.012; vec3 veil = textureLod(uEnv, vec3(atan(N.y, N.x)/TAU, .45, float(uEnvCam)), 6.).rgb; vec2 ed = min(vUV, 1.-vUV)*S; float rim = smoothstep(.0, .035, min(ed.x, ed.y));
  vec3 dom; vec3 col = c*(1.-F)*.88*mix(.35, 1., rim)+rf*F+veil*dirt+lamps(vP, n, V, .05, vec3(.05), dom)*.5+head(vP, N, V, vec3(.01), .08, vec3(.05)); vec4 hz = haze(vP); oC = vec4(ok(mix(col, hz.rgb, hz.a)), 1.);
#ifdef PANE
  oC.a = clamp(F+dirt+.1*(1.-rim)+.06, 0., 1.);      // what is behind shows through the rest
#endif
#endif
}`;

export const SIGN = /* glsl */`
uniform sampler2D uSheet[NSHEET]; uniform vec4 uMirPlane; uniform sampler2D uLmS, uLmL; uniform vec2 uLmG;
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec3 vS; in vec2 vLM; flat in ivec2 vL; flat in float vSeed;
out vec4 oC;
vec4 sheet(int i, vec2 uv, vec2 dx, vec2 dy){ SHEETS return vec4(.6, .6, .6, 1.); }
void main(){
#ifdef MIRROR
  if (dot(uMirPlane, vec4(vP, 1.)) < -.02) discard;
#endif
  vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; vec4 t = sheet(vL.x, vUV, dFdx(vUV), dFdy(vUV)); vec3 Es, El; if (vL.y == 1){ vec3 a = texture(uLmS, vLM).rgb, b = texture(uLmL, vLM).rgb; Es = a*a*uLmG.x*uSkyK; El = b*b*uLmG.y*uLampK; } else { Es = vS; El = vE; }
  vec3 alb = t.rgb*vT.rgb; float g = vT.w; float un = 1.+(texture(uNoise, vP.xz*.4+vP.yx*.4+vSeed).x-.5)*.22; vec3 col = alb*(Es+El)*(g > .05 ? .6 : 1.)+alb*g*un*mix(uLampK, vec3(1.), 0.);
#ifndef MIRROR
  vec3 dom; float nv = sat(dot(N, V)); col += envSpec(vP, reflect(-V, N), .16)*(.04+.7*pow(1.-nv, 5.))+lamps(vP, N, V, .2, vec3(.04), dom)*.7+head(vP, N, V, alb, .25, vec3(.05));
#endif
  vec4 hz = haze(vP); oC = vec4(ok(mix(col, hz.rgb, hz.a)), 1.);
}`;

export const LEAF = /* glsl */`
uniform sampler2D uSheet[NSHEET]; uniform vec4 uCover[NSHEET]; uniform vec4 uMirPlane; uniform sampler2D uLmS, uLmL; uniform vec2 uLmG;
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vT; in vec3 vE; in vec3 vS; in vec2 vLM; flat in ivec2 vL; flat in float vSeed;
out vec4 oC;
vec4 sheet(int i, vec2 uv, vec2 dx, vec2 dy){ SHEETS return vec4(.2, .3, .1, 1.); }
vec4 cover(int i){ COVERS return vec4(-1.); }
void main(){
#ifdef MIRROR
  if (dot(uMirPlane, vec4(vP, 1.)) < -.02) discard;
#endif
  vec4 cv = cover(vL.x); if (cv.x >= 0. && !gl_FrontFacing) discard;      // the wire mesh has faces for both sides, leaves have not
  vec2 dx = dFdx(vUV), dy = dFdy(vUV); vec4 t = sheet(vL.x, vUV, dx, dy); float px = max(length(dx*cv.y), length(dy*cv.y)), a;
  if (cv.x >= 0.){ float sharp = sat((t.a-.5)/max(fwidth(t.a), .02)+.5); a = mix(sharp, cv.x, smoothstep(.6, 3., px)); } else { a = t.a*(1.+max(0., log2(max(px, 1.)))*.22); a = sat((a-.45)/max(fwidth(a), .02)+.5); }
#ifdef DITHER
  float dn = fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (a < dn*.98+.01) discard; a = 1.;
#endif
  if (a < .02) discard; vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; if (!gl_FrontFacing) N = -N; vec3 alb = t.rgb*vT.rgb; 
#ifdef INST
  float open = vLM.x; alb *= mix(vec3(.74, .66, .6), vec3(1.2, 1.24, 1.15), vLM.y)*(cv.x >= 0. ? 1. : .72+.56*hash(floor(vUV*37.)+vSeed));
#else
  float open = 1.;
#endif
  vec3 E = vS+vE; if (vL.y == 1){ vec3 a_ = texture(uLmS, vLM).rgb, b = texture(uLmL, vLM).rgb; E = a_*a_*uLmG.x*uSkyK+b*b*uLmG.y*uLampK; }
  vec3 col = alb*E*(cv.x >= 0. ? 1. : 1.25)+alb*vT.w*uLampK;
#ifndef MIRROR
  vec3 dom; float nv = sat(dot(N, V)); vec3 sp = lamps(vP, N, V, .38, vec3(.04), dom); col += sp*.6*open*open+alb*alb*1.6*lum(E)*pow(max(dot(-V, dom), 0.), 3.)*open+envSpec(vP, reflect(-V, N), .45)*(.03+.25*pow(1.-nv, 5.))*(.15+.85*sat(lum(E)*2.))*open+head(vP, N, V, alb*1.4, .4, vec3(.04));
#endif
  vec4 hz = haze(vP); oC = vec4(ok(mix(col, hz.rgb, hz.a)), a);
}`;

export const SHADOWV = /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec4 aPos;
#ifdef INST
in vec4 iA, iB;
#endif
void main(){ mat4 M = modelMatrix; vec3 p = mat3(M)*aPos.xyz+M[3].xyz;
#ifdef INST
  float c = cos(iA.w), s = sin(iA.w); p = iA.xyz+mat3(c, s, 0., -s, c, 0., 0., 0., 1.)*(p*iB.x);
#endif
  gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.)); }`;
export const SHADOWF = `void main(){}`;

export const SKYV = /* glsl */`in vec2 position; uniform mat4 uInvVP; out vec3 vD; void main(){ vec4 a = uInvVP*vec4(position, 1., 1.), b = uInvVP*vec4(position, -1., 1.); vD = a.xyz/a.w-b.xyz/b.w; gl_Position = vec4(position, 1., 1.); }`;
export const SKYF = /* glsl */`
uniform sampler2D uSky; uniform vec3 uSkyG; in vec3 vD; out vec4 oC;
void main(){ vec3 d = normalize(vD); vec2 u = vec2(atan(d.y, d.x)/TAU, .5+asin(clamp(d.z, -1., 1.))/PI); vec2 gx = dFdx(u); gx.x -= round(gx.x); vec2 gy = dFdy(u); gy.x -= round(gy.x); vec3 c = textureGrad(uSky, u, gx, gy).rgb; c = (uSkyG.y > .5 ? lin(c) : c*c)*uSkyG.x*uSkyK; vec3 hz = haze(cameraPosition+d*1400.).rgb; float f = exp(-max(d.z, 0.)*11.)*.75; oC = vec4(ok(mix(c, hz, f)+hz*.05), 1.); }`;

// soft glare round lamps
export const HALOV = /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 cameraPosition; uniform vec3 uLampK; uniform float uPx, uHalo; uniform vec4 uMirPlane;
in vec2 position; in vec4 iP, iC, iD; out vec2 vQ; out vec3 vC;
void main(){ vec3 d = cameraPosition-iP.xyz; float L = length(d); d /= L; float f = iD.w > -.99 ? smoothstep(iD.w-.35, iD.w+.1, dot(d, iD.xyz)) : 1.; float pw = iC.w; float R = clamp(sqrt(pw)*.05+iP.w*3., .25, 1.5)*(1.+L*.009); R = max(R, L*uPx*4.); vec4 p = viewMatrix*vec4(iP.xyz+d*min(iP.w+.25, L*.5), 1.); p.xy += position*R; gl_Position = projectionMatrix*p; vQ = position;
  float I = pw/(4.*PI)/(R*R); vC = iC.rgb*uLampK*min(I, 40.)*.055*f*smoothstep(260., 140., L)*uHalo*smoothstep(.6, 2.5, L);
#ifdef MIRROR
  if (dot(uMirPlane, vec4(iP.xyz, 1.)) < 0.) gl_Position = vec4(2., 2., 2., 1.); vC *= 1.6;
#endif
}`;
export const HALOF = /* glsl */`in vec2 vQ; in vec3 vC; out vec4 oC; void main(){ float r = length(vQ); if (r > 1.) discard; float g = exp(-r*r*26.)*3.2+exp(-r*5.2)*.55; g *= 1.-smoothstep(.55, 1., r); oC = vec4(ok(vC*g), 0.); }`;

// damp air lit by the flood lamps: a faint cone below each of them
export const SHAFTV = /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 cameraPosition, uLampK; uniform float uHalo; in vec2 position; in vec4 iP, iC, iD; out vec2 vQ; out vec3 vC; out vec3 vW;
void main(){ float y = position.y*.5+.5, len = 13.; vec3 d = normalize(iD.xyz), e = cameraPosition-iP.xyz, s = normalize(cross(d, e)); float t = min(sqrt(max(1.-iD.w*iD.w, 0.))/max(iD.w, .2), .9), L = length(e); vec3 p = iP.xyz+d*y*len+s*position.x*(iP.w+.12+y*len*t); vQ = vec2(position.x, y); vW = p; float side = length(cross(d, e/L)); vC = iC.rgb*uLampK*min(iC.w/(4.*PI)/50., 3.)*.011*side*uHalo*smoothstep(1.5, 9., L)*smoothstep(170., 70., L); gl_Position = projectionMatrix*(viewMatrix*vec4(p, 1.)); }`;
export const SHAFTF = /* glsl */`
uniform sampler2D uNoise; uniform float uTime; in vec2 vQ; in vec3 vC; in vec3 vW; out vec4 oC;
void main(){ float x = 1.-vQ.x*vQ.x, y = vQ.y; float n = texture(uNoise, vW.xz*.021+vW.yy*.013+vec2(uTime*.004, 0.)).x*.7+texture(uNoise, vW.xz*.07+vW.yz*.03-vec2(uTime*.007, 0.)).y*.3; oC = vec4(ok(vC*x*x*exp(-y*2.6)*(1.-smoothstep(.7, 1., y))*smoothstep(0., .05, y)*(.45+1.1*n)), 0.); }`;

// spray, drips and splashes: small lit cards
export const PARTV = /* glsl */`
uniform mat4 viewMatrix, projectionMatrix; uniform vec3 cameraPosition; in vec2 position; in vec4 iP, iV, iC; out vec2 vQ; out vec4 vC; out vec3 vW; flat out float vK;
void main(){ vQ = position; vC = iC; vK = iV.w; vec3 p = iP.xyz; vec4 q;
  if (iV.w > .5 && iV.w < 1.5){ vec3 r = normalize(cross(vec3(0., 0., 1.), cameraPosition-p)); p += r*position.x*iP.w*.07+vec3(0., 0., 1.)*position.y*iP.w; q = viewMatrix*vec4(p, 1.); }
  else if (iV.w > 1.5) { p.xy += position*iP.w; q = viewMatrix*vec4(p, 1.); }
  else { q = viewMatrix*vec4(p, 1.); float c = cos(iV.x), s = sin(iV.x); q.xy += mat2(c, s, -s, c)*position*iP.w; }
  vW = p; gl_Position = projectionMatrix*q; }`;
export const PARTF = /* glsl */`
uniform sampler2D uNoise; in vec2 vQ; in vec4 vC; in vec3 vW; flat in float vK; out vec4 oC;
void main(){ float r = length(vQ), a; if (vK < .5){ float n = texture(uNoise, vQ*.16+vC.w*3.1+vW.xy*.02).x*.6+texture(uNoise, vQ*.43+vC.w).y*.4; a = smoothstep(1., .1, r)*smoothstep(.25, .8, n)*vC.w; } else if (vK < 1.5) a = (1.-vQ.y*vQ.y)*(1.-abs(vQ.x))*vC.w; else { a = smoothstep(.16, 0., abs(r-.8))*vC.w; } if (a < .004) discard; oC = vec4(ok(vC.rgb*a), a > 0. ? min(a, 1.) : 0.); }`;

export const CARV = /* glsl */`
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform mat3 uRot; uniform vec4 uUV; uniform vec3 uCube[12]; uniform vec3 uSkyK, uLampK;
in vec4 aPos, aNrm, aTint, aL0; in vec2 aUV; out vec3 vP; out vec3 vN; out vec3 vO; out vec2 vUV; out vec3 vT; out vec4 vM; out vec3 vE;
void main(){ vec3 p = aPos.xyz; vP = (modelMatrix*vec4(p, 1.)).xyz; vO = p; vN = uRot*aNrm.xyz; vUV = uUV.xy+aUV*uUV.z; vT = aTint.rgb*aTint.rgb*2.; vM = aL0; vec3 k = vN*vN; bvec3 g = greaterThan(vN, vec3(0.));
  vE = (k.x*(g.x ? uCube[0] : uCube[1])+k.y*(g.y ? uCube[2] : uCube[3])+k.z*(g.z ? uCube[4] : uCube[5]))*uSkyK+(k.x*(g.x ? uCube[6] : uCube[7])+k.y*(g.y ? uCube[8] : uCube[9])+k.z*(g.z ? uCube[10] : uCube[11]))*uLampK; gl_Position = projectionMatrix*(viewMatrix*vec4(vP, 1.)); }`;
export const CARF = /* glsl */`
uniform sampler2D uPaint; uniform vec4 uCarL; uniform vec4 uMirPlane; uniform vec3 uCarScale, uCarBase; uniform float uGround;
in vec3 vP; in vec3 vN; in vec3 vO; in vec2 vUV; in vec3 vT; in vec4 vM; in vec3 vE; out vec4 oC;
vec2 drops(vec2 p, float px, out float m){      // beads of rain; they melt into the paint before they get smaller than the pixels
  vec2 n = vec2(0.); m = 0.; for (int i = 0; i < 3; i++){ float s = i == 0 ? 26. : i == 1 ? 48. : 90.; float k = smoothstep(.34, .12, px*s); if (k <= 0.) continue; vec2 q = p*s, c = floor(q); float h = hash(c+float(i)*17.); vec2 o = vec2(hash(c+3.1), hash(c+7.7))*.5+.25, d = fract(q)-o; float r = mix(.08, .3, h*h), l = length(d); if (h > .62 && l < r){ n += d/r*(.35+.65*l/r)*k; m = max(m, k); } } return n; }
void main(){
#ifdef MIRROR
  if (dot(uMirPlane, vec4(vP, 1.)) < -.02) discard;
#endif
  vec3 N = normalize(vN), D = cameraPosition-vP; float dist = length(D); vec3 V = D/dist; float mt = floor(vM.z*255./30.+.5), rough = vM.x, metal = vM.y, a = 1., coat = 0.; vec3 alb = vT, emi = vec3(0.); if (dot(N, V) < 0.) N = normalize(N-1.05*dot(N, V)*V);
  if (mt == 1.){ alb = lin(texture(uPaint, vUV).rgb); rough = .42; coat = 1.; }
  else if (mt == 5.){ vec2 w = fract(vUV*8.); alb = vec3(.012+.018*step(.5, fract((floor(vUV.x*8.)+floor(vUV.y*8.))*.5))); rough = .3; coat = .7; }
  else if (mt == 6.){ vec2 w = abs(fract(vUV*6.)-.5); alb = vec3(.02)*step(.25, max(w.x, w.y)); rough = .6; }
  else if (mt == 3.){ emi = vec3(1., .95, .86)*uCarL.x*(8.+50.*pow(sat(dot(N, V)), 6.)); alb = vec3(.5); coat = .6; rough = .15; }
  else if (mt == 4.){ emi = vec3(1., .028, .016)*(uCarL.y*3.2+uCarL.z*24.); alb = vec3(.16, .004, .006); coat = 1.; }
  else if (mt == 2.){ a = max(vM.w, .3); coat = 1.; rough = .1; alb *= .4; }
  float gy = max(vP.z-uGround, 0.), sh = mix(.3, 1., smoothstep(0., .5, gy+max(N.z, 0.)*.6)); vec3 lp = uCarBase+vO*uCarScale; if ((mt == 0. || mt == 5.) && abs(lp.y) < .78 && lp.x > -1.15 && lp.x < 1.05 && lp.z > .16 && lp.z < 1.16) sh *= .28+.25*smoothstep(.5, 1.1, lp.z)*sat(N.z);      // inside the cabin
  vec3 E = vE*sh; vec3 f0 = mix(vec3(.04), alb, metal), dif = alb*(1.-metal);
#ifndef MIRROR
  float grime = texture(uNoise, vO.xz*.00005+vO.yy*.00003).x; if (mt < 2.) dif *= 1.-.28*smoothstep(.45, 0., gy)*(.5+grime); float dm = 0.; vec3 Nc = N;
  if ((mt == 1. || mt == 2. || mt == 5.) && dist < 14.){ vec3 o = vO*uCarScale; float px = length(fwidth(o))*.7; vec3 an = abs(N); vec2 q = an.z > .55 ? o.xy : an.x > an.y ? o.yz : o.xz; vec2 d = drops(q, px, dm)*step(.3, texture(uNoise, q*.9).y); vec3 t1 = normalize(cross(N, vec3(.31, .52, .8))), t2 = cross(N, t1); Nc = normalize(N+(t1*d.x+t2*d.y)*.55); }
  vec3 dom; vec3 sp = lamps(vP, N, V, max(rough, .2), f0, dom); vec3 col = dif*E; float nv = sat(dot(N, V)); if (coat < 1.) col += envSpec(vP, reflect(-V, N), rough)*fresnel(f0, nv, rough)*(1.-coat)*sh+sp*(1.-coat);
  if (coat > 0.){ float nc = sat(dot(Nc, V)), F = .045+.955*pow(1.-nc, 5.); if (mt == 2.) F *= 1.3; vec3 R = reflect(-V, Nc); vec3 dd; float under = smoothstep(-.35, .05, R.z+gy*.1); col = col*(1.-F*coat)+(envSpec(vP, R, .03)*mix(.25, 1., under)*F+lamps(vP, Nc, V, .07, vec3(.045), dd))*coat; a = max(a, F); }
  col += emi;
#else
  vec3 col = dif*E+emi+envSpec(vP, reflect(-V, N), .2)*.06; if (mt == 2.) a = 1.;
#endif
  vec4 hz = haze(vP); oC = vec4(ok(mix(col, hz.rgb, hz.a)), a);
}`;
