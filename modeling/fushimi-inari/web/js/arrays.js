// Pictures on the graphics card: surface layers as texture arrays (small ones first, full size later), soft noise in space, small data textures.
import * as THREE from 'three';
const VS = `#version 300 es
out vec2 u; void main(){ u = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(u*2.-1., 0., 1.); }`;
function program(gl, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; precision highp sampler2D;\n' + fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.error(gl.getProgramInfoLog(p)); const c = {}; return { p, u: n => n in c ? c[n] : (c[n] = gl.getUniformLocation(p, n)) };
}
function wrap(r, tex) { const t = new THREE.DataArrayTexture(), p = r.properties.get(t); p.__webglTexture = tex; p.__webglInit = true; return t; }      // hand a finished array to three.js
export class Layers {      // one array of n square pictures; srgb: colours are stored with the curve; cut: keep the cover of leaves in the small versions
  constructor(r, n, size, { srgb = true, repeat = true, aniso = 8 } = {}) {
    const gl = this.gl = r.getContext(); this.r = r; this.n = n; this.size = size; this.srgb = srgb; const lv = this.lv = Math.floor(Math.log2(size)) + 1, an = gl.getExtension('EXT_texture_filter_anisotropic'), T = gl.TEXTURE_2D_ARRAY, t = this.t = gl.createTexture(); r.resetState(); gl.bindTexture(T, t); gl.texStorage3D(T, lv, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, size, size, n); gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(T, k, repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE); if (an && aniso > 1) gl.texParameterf(T, an.TEXTURE_MAX_ANISOTROPY_EXT, aniso);
    this.tex = wrap(r, t); this.fb = gl.createFramebuffer(); this.pr = program(gl, `uniform sampler2D s; uniform float l; uniform vec4 f; in vec2 u; out vec4 o; void main(){ o = f.a > 0. ? f : textureLod(s, u, l); }`); r.resetState();
  }
  draw(i, f) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.bindVertexArray(null); for (const k of [gl.BLEND, gl.DEPTH_TEST, gl.CULL_FACE, gl.SCISSOR_TEST, gl.STENCIL_TEST]) gl.disable(k); gl.colorMask(true, true, true, true); gl.depthMask(false); for (let l = 0; l < this.lv; l++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, this.t, l, i); const s = this.size >> l; gl.viewport(0, 0, s, s); f(l); gl.drawArrays(gl.TRIANGLES, 0, 3); } gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.depthMask(true); }
  fill(i, c) { const gl = this.gl, p = this.pr; this.r.resetState(); gl.useProgram(p.p); gl.uniform4fv(p.u('f'), c); this.draw(i, () => {}); this.r.resetState(); }
  set(i, im) {
    const gl = this.gl, p = this.pr; this.r.resetState(); gl.activeTexture(gl.TEXTURE0); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, this.srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.useProgram(p.p); gl.uniform1i(p.u('s'), 0); gl.uniform4f(p.u('f'), 0, 0, 0, 0); this.draw(i, l => gl.uniform1f(p.u('l'), Math.max(0, Math.log2(im.width / this.size) + l))); gl.deleteTexture(t); this.r.resetState(); if (im.close) im.close();
  }
  free() { this.gl.deleteTexture(this.t); this.r.properties.remove(this.tex); }
}
export function noise3(n = 64) {      // four soft wrapping noises in space, mean .5, spread as the studio's noise has it
  const N = n * n * n, out = new Uint8Array(N * 4); let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, f = new Float32Array(N);
  for (let c = 0; c < 4; c++) { f.fill(0); for (let o = 0, m = 8, a = 1; o < 3; o++, m *= 2, a *= .55) { const g = new Float32Array(m * m * m); for (let i = 0; i < g.length; i++) g[i] = rnd() - .5; const s = m / n, I = [], W = []; for (let i = 0; i < n; i++) { const u = i * s, k = Math.floor(u), t = u - k; I.push([k, (k + 1) % m]); W.push(t * t * (3 - 2 * t)); }
      for (let z = 0, q = 0; z < n; z++) for (let y = 0; y < n; y++) { const z0 = I[z][0] * m * m, z1 = I[z][1] * m * m, y0 = I[y][0] * m, y1 = I[y][1] * m, wz = W[z], wy = W[y]; for (let x = 0; x < n; x++, q++) { const a0 = I[x][0], a1 = I[x][1], w = W[x], p = (i) => g[i + a0] * (1 - w) + g[i + a1] * w; f[q] += a * ((p(z0 + y0) * (1 - wy) + p(z0 + y1) * wy) * (1 - wz) + (p(z1 + y0) * (1 - wy) + p(z1 + y1) * wy) * wz); } } }
    let s = 0; for (const v of f) s += v * v; s = Math.sqrt(s / N); for (let i = 0; i < N; i++) out[i * 4 + c] = Math.max(0, Math.min(255, 127.5 + f[i] / s * 34)); }
  const t = new THREE.Data3DTexture(out, n, n, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
export function data(arr, w, h, fmt, type, internal, linear) { const t = new THREE.DataTexture(arr, w, h, fmt, type); if (internal) t.internalFormat = internal; t.minFilter = t.magFilter = linear ? THREE.LinearFilter : THREE.NearestFilter; t.generateMipmaps = false; t.unpackAlignment = 1; t.needsUpdate = true; return t; }
