// Texture arrays filled on the graphics card: the surface layers and the street panoramas (blurred step by step for rough surfaces).
import * as THREE from 'three';
import { HEAD } from './glsl.js';
import { decode } from './data.js';

const VS = `#version 300 es
out vec2 u; void main(){ u = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(u*2.-1., 0., 1.); }`;
function program(gl, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\n' + HEAD + fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(p)); const c = {}; return { p, u: n => n in c ? c[n] : (c[n] = gl.getUniformLocation(p, n)) };
}
function wrap(r, tex) { const t = new THREE.DataArrayTexture(), p = r.properties.get(t); p.__webglTexture = tex; p.__webglInit = true; return t; }      // hand a finished array to three.js

export class Layers {      // A = colour + height (window mask on distant houses), N = normal xy + roughness + occlusion
  constructor(r, n, size) {
    const gl = this.gl = r.getContext(); this.r = r; this.n = n; this.size = size; const lv = Math.log2(size) + 1; this.lv = lv; const an = gl.getExtension('EXT_texture_filter_anisotropic');
    const mk = f => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, lv, f, size, size, n); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.REPEAT); if (an) gl.texParameterf(gl.TEXTURE_2D_ARRAY, an.TEXTURE_MAX_ANISOTROPY_EXT, size > 512 ? 8 : 4); return t; };
    this.a = mk(gl.SRGB8_ALPHA8); this.b = mk(gl.RGBA8); this.A = wrap(r, this.a); this.N = wrap(r, this.b); this.fb = gl.createFramebuffer(); this.pr = program(gl, `uniform sampler2D s0, s1; uniform float l0, l1; uniform int mode; uniform vec4 flat_; in vec2 u; out vec4 o;
      void main(){ vec4 a = textureLod(s0, u, l0), m = textureLod(s1, u, l1); if (mode == 0) o = vec4(a.rgb, m.g); else if (mode == 2) o = vec4(a.rgb, m.b); else if (mode == 3) o = flat_; else { vec2 n = a.xy; o = vec4(n, a.z, m.r); } }`); r.resetState();
  }
  fill(i, col) { const gl = this.gl, p = this.pr; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, null); gl.useProgram(p.p); gl.uniform1i(p.u('mode'), 3); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); this.state(); for (const [t, c] of [[this.a, [...col, .5]], [this.b, [.5, .5, .7, 1]]]) { gl.uniform4fv(p.u('flat_'), c); this.draw(t, i, () => {}); } gl.bindFramebuffer(gl.FRAMEBUFFER, null); this.r.resetState(); }
  state() { const gl = this.gl; gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.STENCIL_TEST); gl.colorMask(true, true, true, true); gl.depthMask(false); }
  draw(t, i, f) { const gl = this.gl; for (let l = 0; l < this.lv; l++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t, l, i); const s = this.size >> l; gl.viewport(0, 0, s, s); f(l); gl.drawArrays(gl.TRIANGLES, 0, 3); } }
  set(i, a, n, m, far) {
    const gl = this.gl, p = this.pr, tx = []; this.r.resetState(); gl.activeTexture(gl.TEXTURE0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    for (const [im, f] of [[a, gl.SRGB8_ALPHA8], [n, gl.RGBA8], [m, gl.RGBA8]]) { if (!im) { tx.push(null); continue; } const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, f, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); tx.push(t); }
    gl.useProgram(p.p); gl.uniform1i(p.u('s0'), 0); gl.uniform1i(p.u('s1'), 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tx[2]); gl.activeTexture(gl.TEXTURE0); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); this.state();
    const lm = Math.log2(m.width / this.size); if (a) { gl.bindTexture(gl.TEXTURE_2D, tx[0]); gl.uniform1i(p.u('mode'), far ? 2 : 0); this.draw(this.a, i, l => { gl.uniform1f(p.u('l0'), Math.max(0, Math.log2(a.width / this.size) + l)); gl.uniform1f(p.u('l1'), Math.max(0, lm + l)); }); }
    gl.bindTexture(gl.TEXTURE_2D, tx[1]); gl.uniform1i(p.u('mode'), 1); this.draw(this.b, i, l => { gl.uniform1f(p.u('l0'), Math.max(0, Math.log2(n.width / this.size) + l)); gl.uniform1f(p.u('l1'), Math.max(0, lm + l)); });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.depthMask(true); tx.forEach(t => t && gl.deleteTexture(t)); this.r.resetState(); [a, n, m].forEach(x => x && x.close && x.close());
  }
}

export class Env {      // panoramas: sky part and lamp part are mixed for the chosen hour, then blurred for rough surfaces
  constructor(r, list, gs, gl_, w) {
    const gl = this.gl = r.getContext(); this.r = r; this.list = list; this.gs = gs; this.gk = gl_; this.w = w; this.h = w / 2; this.lv = Math.log2(w) + 1; this.blobs = [];
    const t = this.t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, this.lv, gl.R11F_G11F_B10F, w, this.h, list.length); const P = (a, b) => gl.texParameteri(gl.TEXTURE_2D_ARRAY, a, b); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR); P(gl.TEXTURE_WRAP_S, gl.REPEAT); P(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); this.T = wrap(r, t);
    const m = this.m = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, m); gl.texStorage2D(gl.TEXTURE_2D, this.lv, gl.RGBA16F, w, this.h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); this.fb = gl.createFramebuffer();
    this.mix = program(gl, `uniform sampler2D s0, s1; uniform vec3 ks, kl; in vec2 u; out vec4 o; void main(){ vec3 a = texture(s0, u).rgb, b = texture(s1, u).rgb; o = vec4(a*a*ks+b*b*kl, 1.); }`);
    this.blur = program(gl, `uniform sampler2D s0; uniform float rough, lod, w; in vec2 u; out vec4 o; float ri(uint b){ b = (b << 16u) | (b >> 16u); b = ((b & 0x55555555u) << 1u) | ((b & 0xAAAAAAAAu) >> 1u); b = ((b & 0x33333333u) << 2u) | ((b & 0xCCCCCCCCu) >> 2u); b = ((b & 0x0F0F0F0Fu) << 4u) | ((b & 0xF0F0F0F0u) >> 4u); b = ((b & 0x00FF00FFu) << 8u) | ((b & 0xFF00FF00u) >> 8u); return float(b)*2.3283064365386963e-10; }
      void main(){ if (rough <= 0.){ o = vec4(textureLod(s0, u, lod).rgb, 1.); return; } float ph = u.x*TAU, th = u.y*PI; vec3 N = vec3(cos(ph)*sin(th), sin(ph)*sin(th), cos(th)), X = normalize(cross(abs(N.z) < .9 ? vec3(0., 0., 1.) : vec3(1., 0., 0.), N)), Y = cross(N, X), s = vec3(0.); float a = rough*rough, W = 0.; const int K = 28;
        for (int i = 0; i < K; i++){ float e = (float(i)+.5)/float(K), f = ri(uint(i))*TAU, c = sqrt((1.-e)/(1.+(a*a-1.)*e)), sn = sqrt(1.-c*c); vec3 H = X*cos(f)*sn+Y*sin(f)*sn+N*c, L = 2.*c*H-N; float nl = dot(N, L); if (nl <= 0.) continue; float d = c*c*(a*a-1.)+1.; float pdf = a*a/(PI*d*d)*.25; float om = 1./(float(K)*pdf+1e-4), px = TAU*PI/(w*w*.5)*max(sin(acos(clamp(L.z, -1., 1.))), .1); float l = max(.5*log2(om/px)+1., 0.);
          s += min(textureLod(s0, vec2(atan(L.y, L.x)/TAU, acos(clamp(L.z, -1., 1.))/PI), l).rgb, vec3(60.))*nl; W += nl; } o = vec4(s/max(W, 1e-3), 1.); }`); r.resetState();
  }
  async load(i, ld, black) { const e = this.list[i]; this.blobs[i] = [await ld.blob(e.sky), e.lamp ? await ld.blob(e.lamp) : null]; }
  async make(i, ks, kl) {
    if (!this.blobs[i]) return; const b = await Promise.all(this.blobs[i].map(x => x ? decode(x, 0, false) : null)); const gl = this.gl; this.r.resetState(); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); const tx = b.map((im, k) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t); if (im) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; });
    gl.bindVertexArray(null); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.depthMask(false); gl.colorMask(true, true, true, true); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); let p = this.mix; gl.useProgram(p.p); gl.uniform1i(p.u('s0'), 0); gl.uniform1i(p.u('s1'), 1); gl.uniform3fv(p.u('ks'), ks.map(x => x * this.gs)); gl.uniform3fv(p.u('kl'), kl.map(x => x * this.gk));
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.m, 0); gl.viewport(0, 0, this.w, this.h); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.m); gl.generateMipmap(gl.TEXTURE_2D);
    p = this.blur; gl.useProgram(p.p); gl.uniform1i(p.u('s0'), 0); gl.uniform1f(p.u('w'), this.w); for (let l = 0; l < this.lv; l++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, this.t, l, i); gl.viewport(0, 0, Math.max(1, this.w >> l), Math.max(1, this.h >> l)); gl.uniform1f(p.u('rough'), l <= 6 ? l / 6 : 0); gl.uniform1f(p.u('lod'), l); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.depthMask(true); tx.forEach(t => gl.deleteTexture(t)); this.r.resetState(); b.forEach(x => x && x.close && x.close());
  }
  async all(ks, kl, tick) { const id = this.job = (this.job || 0) + 1; for (let i = 0; i < this.list.length; i++) { if (id !== this.job) return false; await this.make(i, ks, kl); if (tick) tick(i); } return true; }
}
export function noise(size = 256) {      // four soft wrapping noises in one picture
  const out = new Uint8Array(size * size * 4); let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let c = 0; c < 4; c++) { const f = new Float32Array(size * size); for (let o = 0, n = 4 << (c > 1 ? 1 : 0), a = 1; o < 5 && n <= size / 2; o++, n *= 2, a *= .52) { const g = new Float32Array(n * n); for (let i = 0; i < n * n; i++) g[i] = rnd() - .5; const st = size / n; for (let y = 0; y < size; y++) { const v = y / st, j = Math.floor(v), t = v - j, ty = t * t * (3 - 2 * t), j1 = (j + 1) % n; for (let x = 0; x < size; x++) { const u = x / st, i = Math.floor(u), q = u - i, tx = q * q * (3 - 2 * q), i1 = (i + 1) % n; f[y * size + x] += a * ((g[j * n + i] * (1 - tx) + g[j * n + i1] * tx) * (1 - ty) + (g[j1 * n + i] * (1 - tx) + g[j1 * n + i1] * tx) * ty); } } }
    let s = 0; for (const v of f) s += v * v; s = Math.sqrt(s / f.length); for (let i = 0; i < f.length; i++) out[i * 4 + c] = Math.max(0, Math.min(255, 127.5 + f[i] / s * 46)); }
  const t = new THREE.DataTexture(out, size, size, THREE.RGBAFormat, THREE.UnsignedByteType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export function grain(size = 256) {      // stones of the road: tilt x, tilt y, tone, gloss; every cell a stone about one and a half texels wide
  let seed = 991; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, N = size * size, f = [0, 1, 2, 3].map(() => { const a = new Float32Array(N); for (let i = 0; i < N; i++) a[i] = rnd() + rnd() + rnd() - 1.5; return a; }), out = new Uint8Array(N * 4), m = size - 1;
  for (let c = 0; c < 4; c++) { const a = f[c]; for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const g = (i, j) => a[((y + j) & m) * size + ((x + i) & m)], v = g(0, 0) * .5 + (g(1, 0) + g(-1, 0) + g(0, 1) + g(0, -1)) * .16; out[(y * size + x) * 4 + c] = Math.max(0, Math.min(255, 127.5 + v * 150)); } }
  const t = new THREE.DataTexture(out, size, size, THREE.RGBAFormat, THREE.UnsignedByteType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
